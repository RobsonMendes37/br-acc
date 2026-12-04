import asyncio
import csv
import io
import json
import logging
import math
import re
import time
from collections.abc import AsyncGenerator
from typing import Any, Literal

from bracc.services.neo4j_service import CypherLoader
from bracc.services.snapshot_core_service import (
    CATEGORY_QUERY_MAP,
    get_direct_session,
    get_snapshot_manifest,
    get_snapshots_dir,
)
from bracc.services.tcc_query_service import (
    DEFAULT_SORTS,
    SORT_WHITELISTS,
    sanitize_props,
)

logger = logging.getLogger(__name__)


def build_query_components(
    query_name: str,
    *,
    ano: int | None = None,
    min_value: float | None = None,
    search: str | None = None,
    order_by: str | None = None,
    order_dir: str = "desc",
    limit: int = 2500,
    offset: int = 0,
) -> tuple[str, str, dict[str, Any]]:
    raw_cypher = CypherLoader.load(query_name)
    base_cypher = re.split(r"\s+ORDER BY\s+", raw_cypher, flags=re.IGNORECASE)[0].strip()

    whitelist = SORT_WHITELISTS.get(query_name, {})
    col = whitelist.get(order_by.lower()) if order_by else None

    if col:
        dir_clause = "ASC" if order_dir.lower() == "asc" else "DESC"
        order_clause = f"ORDER BY {col} {dir_clause}"
    else:
        order_clause = f"ORDER BY {DEFAULT_SORTS.get(query_name, '1')}"

    params: dict[str, Any] = {
        "min_value": min_value,
        "max_value": None,
        "ano": ano,
        "offset": offset,
        "limit": limit,
        "min_empresas": 2,
        "min_jaccard": 0.5,
    }

    if search and search.strip():
        search_term = search.strip()
        params["search"] = search_term

        parts = re.split(r"\s+RETURN\s+", base_cypher, flags=re.IGNORECASE)
        ret_clause = parts[-1].strip() if len(parts) > 1 else ""
        cols = [c.strip().split()[-1] for c in ret_clause.split(",")]
        search_cols = [
            c for c in cols
            if not c.startswith("id_no_")
            and not any(x in c for x in ("valor", "dias", "duracao", "horas", "count", "total_contratos", "total_empresas", "percentual"))
        ]
        if search_cols:
            conds = [f'toLower(coalesce(toString({c}), "")) CONTAINS toLower($search)' for c in search_cols]
            where_search = " OR ".join(conds)
            data_query = f"CALL () {{\n{base_cypher}\n}}\nWITH *\nWHERE {where_search}\nRETURN *\n{order_clause}\nSKIP $offset\nLIMIT $limit"
            count_query = f"CALL () {{\n{base_cypher}\n}}\nWITH *\nWHERE {where_search}\nRETURN count(*) AS total_count"
        else:
            data_query = f"{base_cypher}\n{order_clause}\nSKIP $offset\nLIMIT $limit"
            count_query = f"CALL () {{\n{base_cypher}\n}}\nRETURN count(*) AS total_count"
    else:
        data_query = f"{base_cypher}\n{order_clause}\nSKIP $offset\nLIMIT $limit"
        count_query = f"CALL () {{\n{base_cypher}\n}}\nRETURN count(*) AS total_count"

    return data_query, count_query, params


# Cache em memória para consultas filtradas (TTL 300 segundos, máx 50 entradas)
_filtered_query_cache: dict[str, tuple[float, list[dict[str, Any]], int]] = {}


async def execute_category_query_full(
    cat_id: str,
    *,
    ano: int | None = None,
    min_value: float | None = None,
    search: str | None = None,
    order_by: str | None = None,
    order_dir: str = "desc",
    limit: int = 2500,
    offset: int = 0,
    timeout: float = 45.0,
) -> tuple[list[dict[str, Any]], int]:
    """Executa a query de anomalia contra o Neo4j verificando todas as linhas do grafo com contagem exata."""
    query_name = CATEGORY_QUERY_MAP.get(cat_id)
    if not query_name:
        return [], 0

    cache_key = f"{cat_id}:{ano}:{min_value}:{search}:{order_by}:{order_dir}"
    now = time.time()
    if cache_key in _filtered_query_cache:
        cached_time, cached_records, cached_count = _filtered_query_cache[cache_key]
        if now - cached_time < 300.0:
            return cached_records, cached_count

    data_query, count_query, params = build_query_components(
        query_name,
        ano=ano,
        min_value=min_value,
        search=search,
        order_by=order_by,
        order_dir=order_dir,
        limit=limit,
        offset=offset,
    )

    async with get_direct_session() as s1, get_direct_session() as s2:
        async def _run_count():
            try:
                res = await s1.run(count_query, params, timeout=timeout)
                rec = await res.single()
                if rec and rec.get("total_count") is not None:
                    return int(rec["total_count"])
            except Exception as e:
                logger.warning("Falha ao calcular total_count filtrado de %s: %s", cat_id, e)
            return 0

        async def _run_data():
            res = await s2.run(data_query, params, timeout=timeout)
            records = [sanitize_props(dict(r)) async for r in res]
            return records

        count_task = asyncio.create_task(_run_count())
        data_task = asyncio.create_task(_run_data())

        records, total_count = await asyncio.gather(data_task, count_task)
        if total_count == 0 and records:
            total_count = len(records)

    # Limpeza simples de cache se passar de 50 entradas
    if len(_filtered_query_cache) > 50:
        _filtered_query_cache.clear()

    _filtered_query_cache[cache_key] = (now, records, total_count)
    return records, total_count


async def get_snapshot_records_paginated(
    cat_id: str,
    *,
    page: int = 1,
    page_size: int = 15,
    search: str | None = None,
    min_value: float | None = None,
    ano: int | None = None,
    order_by: str | None = None,
    order_dir: Literal["asc", "desc"] = "desc",
    version: Literal["atual", "hist_1", "hist_2"] = "atual",
) -> dict[str, Any]:
    """Retorna registros de anomalia. Se houver filtros, consulta o Neo4j avaliando todas as linhas; se não, lê do snapshot."""
    has_active_filters = bool(search or ano or min_value is not None)

    # 1. Se HÁ filtros ativos, consulta o grafo Neo4j avaliando 100% dos dados
    if has_active_filters:
        try:
            records, real_filtered_count = await execute_category_query_full(
                cat_id,
                ano=ano,
                min_value=min_value,
                search=search,
                order_by=order_by,
                order_dir=order_dir,
                limit=2500,
                offset=0,
            )

            manifest = get_snapshot_manifest(version)
            cat_meta = manifest.get("tipologias", {}).get(cat_id, {}) if manifest else {}
            total_unfiltered = cat_meta.get("count", len(records))

            total_items = len(records)
            total_pages = max(1, math.ceil(total_items / page_size)) if total_items > 0 else 0
            safe_page = max(1, min(page, total_pages)) if total_pages > 0 else 1
            offset = (safe_page - 1) * page_size
            items = records[offset : offset + page_size]

            return {
                "category_id": cat_id,
                "total": real_filtered_count,
                "total_unfiltered": total_unfiltered,
                "page": safe_page,
                "page_size": page_size,
                "total_pages": total_pages,
                "items": items,
                "source": "neo4j_full_database",
            }
        except Exception as e:
            logger.warning("Falha na consulta filtrada em Neo4j para %s (%s). Usando fallback local.", cat_id, e)

    # 2. Se NÃO há filtros ativos (ou fallback de erro), lê instantaneamente do snapshot em disco
    base_dir = get_snapshots_dir()
    cat_file = base_dir / version / f"{cat_id}.json"

    if not cat_file.exists():
        try:
            records, real_count = await execute_category_query_full(
                cat_id,
                ano=ano,
                min_value=min_value,
                search=search,
                order_by=order_by,
                order_dir=order_dir,
                limit=2500,
                offset=0,
            )
            total_items = len(records)
            total_pages = max(1, math.ceil(total_items / page_size)) if total_items > 0 else 0
            safe_page = max(1, min(page, total_pages)) if total_pages > 0 else 1
            offset = (safe_page - 1) * page_size
            items = records[offset : offset + page_size]
            return {
                "category_id": cat_id,
                "total": real_count,
                "total_unfiltered": total_items,
                "page": safe_page,
                "page_size": page_size,
                "total_pages": total_pages,
                "items": items,
                "source": "neo4j_live_fallback",
            }
        except Exception as e:
            logger.warning("Falha ao carregar sob demanda para %s (%s). Retornando vazio.", cat_id, e)
            return {
                "category_id": cat_id,
                "total": 0,
                "total_unfiltered": 0,
                "page": page,
                "page_size": page_size,
                "total_pages": 0,
                "items": [],
                "source": "empty",
            }

    with open(cat_file, "r", encoding="utf-8") as f:
        records: list[dict[str, Any]] = json.load(f)

    total_unfiltered = len(records)
    filtered = records

    # Filtro textual (nome do fornecedor, cnpj, contrato, edital)
    if search:
        s_lower = search.strip().lower()
        filtered = [
            r for r in filtered
            if s_lower in str(r.get("nome_fornecedor", "")).lower()
            or s_lower in str(r.get("cnpj_fornecedor", "")).lower()
            or s_lower in str(r.get("id_contrato", "")).lower()
            or s_lower in str(r.get("id_edital", "")).lower()
            or s_lower in str(r.get("objeto_contrato", "")).lower()
        ]

    # Filtro de ano
    if ano:
        ano_str = str(ano)
        filtered = [
            r for r in filtered
            if str(r.get("data_assinatura", "")).startswith(ano_str)
            or str(r.get("data_publicacao", "")).startswith(ano_str)
        ]

    # Filtro de valor mínimo
    if min_value is not None:
        def extract_val(r: dict[str, Any]) -> float:
            for k in ("valor_contrato", "valor_irregular", "valor_total_contratado", "valor_total_acumulado", "valor_executado"):
                if k in r and r[k] is not None:
                    try:
                        return float(r[k])
                    except (ValueError, TypeError):
                        pass
            return 0.0

        filtered = [r for r in filtered if extract_val(r) >= min_value]

    # Ordenação em memória
    if order_by:
        reverse = (order_dir == "desc")
        def sort_key(r: dict[str, Any]) -> Any:
            val = r.get(order_by)
            if val is None:
                return -float("inf") if reverse else float("inf")
            try:
                return float(val)
            except (ValueError, TypeError):
                return str(val).lower()

        try:
            filtered.sort(key=sort_key, reverse=reverse)
        except Exception:
            pass

    # Paginação
    manifest = get_snapshot_manifest(version)
    cat_meta = manifest.get("tipologias", {}).get(cat_id, {}) if manifest else {}
    real_total = cat_meta.get("count", total_unfiltered)
    displayed_total = len(filtered) if has_active_filters else real_total

    total_items = len(filtered)
    total_pages = max(1, math.ceil(total_items / page_size)) if total_items > 0 else 0
    safe_page = max(1, min(page, total_pages)) if total_pages > 0 else 1
    offset = (safe_page - 1) * page_size
    items = filtered[offset : offset + page_size]

    return {
        "category_id": cat_id,
        "total": displayed_total,
        "total_unfiltered": real_total,
        "page": safe_page,
        "page_size": page_size,
        "total_pages": total_pages,
        "items": items,
        "source": "snapshot",
    }


async def stream_category_csv(
    cat_id: str,
    *,
    ano: int | None = None,
    min_value: float | None = None,
    search: str | None = None,
    order_by: str | None = None,
    order_dir: str = "desc",
    max_rows: int = 50000,
    version: str = "atual",
) -> AsyncGenerator[str, None]:
    """Gera streaming de CSV com UTF-8 BOM diretamente do Neo4j ou snapshot em disco."""
    # 1. UTF-8 BOM para compatibilidade com Microsoft Excel e LibreOffice
    yield "\ufeff"

    has_active_filters = bool(search or ano or min_value is not None)
    query_name = CATEGORY_QUERY_MAP.get(cat_id)

    # Se há filtros e query mapeada, consulta diretamente o Neo4j avaliando TODAS as linhas
    if has_active_filters and query_name:
        try:
            data_query, _, params = build_query_components(
                query_name,
                ano=ano,
                min_value=min_value,
                search=search,
                order_by=order_by,
                order_dir=order_dir,
                limit=max_rows,
                offset=0,
            )
            async with get_direct_session() as session:
                res = await session.run(data_query, params, timeout=90.0)
                keys = [k for k in res.keys() if not k.startswith("id_no_") and k != "contratos_amostra"]

                out = io.StringIO()
                writer = csv.writer(out, quoting=csv.QUOTE_MINIMAL)
                writer.writerow(keys)
                yield out.getvalue()
                out.seek(0)
                out.truncate(0)

                count = 0
                async for record in res:
                    row_dict = sanitize_props(dict(record))
                    writer.writerow([row_dict.get(k) for k in keys])
                    yield out.getvalue()
                    out.seek(0)
                    out.truncate(0)
                    count += 1
                    if count >= max_rows:
                        break
            return
        except Exception as e:
            logger.error("Falha no streaming direto de Neo4j para export CSV (%s): %s", cat_id, e)

    # Se não há filtros (ou fallback), lê do arquivo snapshot em disco
    base_dir = get_snapshots_dir()
    cat_file = base_dir / version / f"{cat_id}.json"

    if cat_file.exists():
        try:
            with open(cat_file, "r", encoding="utf-8") as f:
                records: list[dict[str, Any]] = json.load(f)

            if records:
                keys = [k for k in records[0].keys() if not k.startswith("id_no_") and k != "contratos_amostra"]
                out = io.StringIO()
                writer = csv.writer(out, quoting=csv.QUOTE_MINIMAL)
                writer.writerow(keys)
                yield out.getvalue()
                out.seek(0)
                out.truncate(0)

                for r in records[:max_rows]:
                    writer.writerow([r.get(k) for k in keys])
                    yield out.getvalue()
                    out.seek(0)
                    out.truncate(0)
                return
        except Exception as e:
            logger.error("Erro ao ler snapshot para export CSV (%s): %s", cat_id, e)

    yield "mensagem\nNenhum registro encontrado para os critérios selecionados.\n"


def infer_contract_dataset(cid: str, row: dict[str, Any]) -> str:
    if row.get("dataset"):
        return str(row["dataset"])
    if cid.startswith("TRANSP-") or "transparencia" in str(row.get("origem", "")).lower():
        return "Portal da Transparência"
    if "-2-" in cid or (len(cid) > 14 and cid[:14].isdigit()):
        return "PNCP"
    return "Compras.gov.br"


def infer_contract_year(data_ass: str, cid: str) -> int | None:
    m = re.search(r"(201\d|202\d)", data_ass or "")
    if m:
        return int(m.group(1))
    if "/" in cid:
        parts = cid.split("/")
        if len(parts[-1]) == 4 and parts[-1].isdigit():
            return int(parts[-1])
    return None
