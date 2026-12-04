"""Construtor em lotes de baixa memória do índice SQLite `matrices.db`."""

from __future__ import annotations

import gc
import json
import logging
import os
import sqlite3
import threading
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any

from bracc.services.matrix_index.common import (
    BUILD_LOCK,
    CANONICAL_DATASETS,
    extract_year_from_str,
    normalize_digits,
    ordered_datasets,
    resolve_version_dir,
    strip_anomaly_items,
    vendor_families_for_category,
)
from bracc.services.snapshot_contract_matrix_service import build_contract_risk_dataset
from bracc.services.snapshot_vendor_matrix_service import build_vendor_risk_dataset

if TYPE_CHECKING:
    from pathlib import Path

logger = logging.getLogger(__name__)

_SCHEMA_SQL = """
CREATE TABLE meta (
    key TEXT PRIMARY KEY,
    value_json TEXT NOT NULL
);

CREATE TABLE vendors (
    vendor_key TEXT PRIMARY KEY,
    cnpj TEXT NOT NULL,
    cnpj_digits TEXT NOT NULL,
    nome TEXT NOT NULL,
    node_id TEXT,
    score_risco INTEGER NOT NULL,
    nivel_risco TEXT NOT NULL,
    total_contratos_unicos INTEGER NOT NULL,
    total_ocorrencias INTEGER NOT NULL,
    valor_total_sob_risco REAL NOT NULL,
    dataset TEXT NOT NULL,
    datasets_json TEXT NOT NULL,
    data_ultimo_contrato TEXT,
    ano INTEGER,
    flag_outlier_extremo INTEGER NOT NULL DEFAULT 0,
    contratos_ids_json TEXT NOT NULL,
    anomalias_json TEXT NOT NULL,
    search_text TEXT NOT NULL,
    categories_pipe TEXT NOT NULL,
    families_pipe TEXT NOT NULL,
    datasets_pipe TEXT NOT NULL,
    years_pipe TEXT NOT NULL,
    has_older_year INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE vendor_details (
    vendor_key TEXT PRIMARY KEY,
    anomalias_full_json TEXT NOT NULL
);

CREATE TABLE contracts (
    id_contrato TEXT PRIMARY KEY,
    orgao_nome TEXT NOT NULL,
    orgao_cnpj TEXT NOT NULL,
    fornecedor_nome TEXT NOT NULL,
    fornecedor_cnpj TEXT NOT NULL,
    valor_contrato REAL NOT NULL,
    data_assinatura TEXT,
    ano INTEGER,
    dataset TEXT NOT NULL,
    objeto TEXT,
    score_risco INTEGER NOT NULL,
    nivel_risco TEXT NOT NULL,
    total_tipologias INTEGER NOT NULL,
    anomalias_json TEXT NOT NULL,
    node_id TEXT,
    flag_outlier_extremo INTEGER NOT NULL DEFAULT 0,
    motivo_outlier TEXT,
    search_text TEXT NOT NULL,
    categories_pipe TEXT NOT NULL
);

CREATE TABLE contract_details (
    id_contrato TEXT PRIMARY KEY,
    anomalias_full_json TEXT NOT NULL
);
"""

_INDEXES_SQL = """
CREATE INDEX idx_vendors_score ON vendors(score_risco DESC, valor_total_sob_risco DESC);
CREATE INDEX idx_vendors_val ON vendors(valor_total_sob_risco DESC, score_risco DESC);
CREATE INDEX idx_vendors_ctr ON vendors(total_contratos_unicos DESC, score_risco DESC);
CREATE INDEX idx_vendors_occ ON vendors(total_ocorrencias DESC, score_risco DESC);
CREATE INDEX idx_vendors_risk ON vendors(nivel_risco);
CREATE INDEX idx_vendors_cnpj ON vendors(cnpj_digits);
CREATE INDEX idx_vendors_node ON vendors(node_id);

CREATE INDEX idx_contracts_score
    ON contracts(score_risco DESC, total_tipologias DESC, valor_contrato DESC);
CREATE INDEX idx_contracts_val ON contracts(valor_contrato DESC, score_risco DESC);
CREATE INDEX idx_contracts_date ON contracts(data_assinatura DESC, score_risco DESC);
CREATE INDEX idx_contracts_anom ON contracts(total_tipologias DESC, score_risco DESC);
CREATE INDEX idx_contracts_risk ON contracts(nivel_risco);
CREATE INDEX idx_contracts_ds ON contracts(dataset);
CREATE INDEX idx_contracts_ano ON contracts(ano);
"""


def _insert_contracts(
    conn: sqlite3.Connection,
    target_dir: Path,
    batch_size: int = 500,
) -> tuple[
    dict[str, Any],
    int,
    str,
    dict[str, tuple[set[str], set[int]]],
    dict[str, Any],
]:
    contracts_summary, contracts_list = build_contract_risk_dataset(target_dir)
    first_contract_ref = ""
    if contracts_list:
        first_contract_ref = str(
            contracts_list[0].get("nodeId") or contracts_list[0].get("fornecedorCnpj") or ""
        )

    c_datasets_found: set[str] = set(CANONICAL_DATASETS)
    c_years_found: set[int] = set()
    c_cats_map: dict[str, str] = {}
    c_has_older = False
    contract_meta_by_cnpj: dict[str, tuple[set[str], set[int]]] = {}
    contract_batch: list[tuple[Any, ...]] = []
    contract_detail_batch: list[tuple[str, str]] = []
    seen_contract_ids: set[str] = set()
    contract_count = 0

    def flush_contracts() -> None:
        if not contract_batch:
            return
        conn.executemany(
            """
            INSERT INTO contracts (
                id_contrato, orgao_nome, orgao_cnpj, fornecedor_nome, fornecedor_cnpj,
                valor_contrato, data_assinatura, ano, dataset, objeto,
                score_risco, nivel_risco, total_tipologias, anomalias_json,
                node_id, flag_outlier_extremo, motivo_outlier, search_text, categories_pipe
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            contract_batch,
        )
        conn.executemany(
            "INSERT INTO contract_details (id_contrato, anomalias_full_json) VALUES (?, ?)",
            contract_detail_batch,
        )
        contract_batch.clear()
        contract_detail_batch.clear()

    for c in contracts_list:
        cid_c = str(c.get("idContrato") or "").strip()
        if not cid_c or cid_c in seen_contract_ids:
            continue
        seen_contract_ids.add(cid_c)

        ds = str(c.get("dataset") or "PNCP")
        c_datasets_found.add(ds)
        yr_c = extract_year_from_str(c.get("ano"))
        if yr_c is not None:
            if yr_c >= 2020:
                c_years_found.add(yr_c)
            else:
                c_has_older = True

        f_cnpj = str(c.get("fornecedorCnpj") or "")
        f_digits = normalize_digits(f_cnpj)
        if f_digits:
            entry = contract_meta_by_cnpj.get(f_digits)
            if entry is None:
                entry = (set(), set())
                contract_meta_by_cnpj[f_digits] = entry
            if ds:
                entry[0].add(ds)
            yr_meta = yr_c or extract_year_from_str(c.get("dataAssinatura"))
            if yr_meta:
                entry[1].add(yr_meta)

        anomalias_full = c.get("anomalias") or []
        anomalias_light = strip_anomaly_items(anomalias_full)

        cat_ids: list[str] = []
        cat_names: list[str] = []
        for a in anomalias_full:
            cat_id = str(a.get("categoryId") or "")
            cname = str(a.get("categoryName") or "")
            if cat_id:
                cat_ids.append(cat_id)
                if cat_id not in c_cats_map:
                    c_cats_map[cat_id] = cname or cat_id
            if cname:
                cat_names.append(cname)

        o_cnpj = str(c.get("orgaoCnpj") or "")
        search_text = " ".join(
            part
            for part in (
                cid_c.lower(),
                str(c.get("fornecedorNome") or "").lower(),
                f_cnpj.lower(),
                f_digits,
                str(c.get("orgaoNome") or "").lower(),
                o_cnpj.lower(),
                normalize_digits(o_cnpj),
                str(c.get("objeto") or "").lower(),
                " ".join(cat_names).lower(),
            )
            if part
        )
        categories_pipe = f"|{'|'.join(sorted(set(cat_ids)))}|" if cat_ids else ""

        contract_batch.append(
            (
                cid_c,
                str(c.get("orgaoNome") or "Órgão Desconhecido"),
                o_cnpj,
                str(c.get("fornecedorNome") or "Fornecedor Desconhecido"),
                f_cnpj,
                float(c.get("valorContrato") or 0.0),
                c.get("dataAssinatura"),
                yr_c,
                ds,
                c.get("objeto"),
                int(c.get("scoreRisco") or 0),
                str(c.get("nivelRisco") or "BAIXO"),
                int(c.get("totalTipologias") or len(anomalias_light)),
                json.dumps(anomalias_light, ensure_ascii=False),
                c.get("nodeId"),
                1 if c.get("flagOutlierExtremo") else 0,
                c.get("motivoOutlier"),
                search_text,
                categories_pipe,
            )
        )
        contract_detail_batch.append((cid_c, json.dumps(anomalias_full, ensure_ascii=False)))
        contract_count += 1
        if len(contract_batch) >= batch_size:
            flush_contracts()

    flush_contracts()
    contracts_facets = {
        "availableDatasets": ordered_datasets(c_datasets_found),
        "availableYears": sorted(c_years_found, reverse=True),
        "detectedCategories": sorted(c_cats_map.items(), key=lambda x: x[1].lower()),
        "showOlderOption": c_has_older,
    }
    return (
        contracts_summary,
        contract_count,
        first_contract_ref,
        contract_meta_by_cnpj,
        contracts_facets,
    )


def _insert_vendors(
    conn: sqlite3.Connection,
    target_dir: Path,
    contract_meta_by_cnpj: dict[str, tuple[set[str], set[int]]],
    first_contract_ref: str,
    batch_size: int = 500,
) -> tuple[dict[str, Any], int, dict[str, Any]]:
    vendors_summary, vendors_list = build_vendor_risk_dataset(target_dir)
    first_vendor_ref = ""
    if vendors_list:
        first_vendor_ref = str(
            vendors_list[0].get("nodeId") or vendors_list[0].get("cnpj") or ""
        )

    v_datasets_found: set[str] = set(CANONICAL_DATASETS)
    v_years_found: set[int] = set()
    v_cats_map: dict[str, str] = {}
    vendor_batch: list[tuple[Any, ...]] = []
    vendor_detail_batch: list[tuple[str, str]] = []
    seen_vendor_keys: set[str] = set()
    vendor_count = 0

    def flush_vendors() -> None:
        if not vendor_batch:
            return
        conn.executemany(
            """
            INSERT INTO vendors (
                vendor_key, cnpj, cnpj_digits, nome, node_id, score_risco, nivel_risco,
                total_contratos_unicos, total_ocorrencias, valor_total_sob_risco,
                dataset, datasets_json, data_ultimo_contrato, ano, flag_outlier_extremo,
                contratos_ids_json, anomalias_json, search_text,
                categories_pipe, families_pipe, datasets_pipe, years_pipe, has_older_year
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            vendor_batch,
        )
        conn.executemany(
            "INSERT INTO vendor_details (vendor_key, anomalias_full_json) VALUES (?, ?)",
            vendor_detail_batch,
        )
        vendor_batch.clear()
        vendor_detail_batch.clear()

    for v in vendors_list:
        cnpj = str(v.get("cnpj") or "")
        nome = str(v.get("nome") or "")
        v_key = cnpj or nome
        if not v_key or v_key in seen_vendor_keys:
            continue
        seen_vendor_keys.add(v_key)

        cnpj_digits = normalize_digits(cnpj)
        meta_ds, meta_yrs = contract_meta_by_cnpj.get(cnpj_digits, (set(), set()))
        all_ds = set(meta_ds)
        if v.get("dataset"):
            all_ds.add(str(v["dataset"]))
        for ds in v.get("datasets") or []:
            if ds:
                all_ds.add(str(ds))
        v_datasets_found.update(all_ds)

        all_yrs = set(meta_yrs)
        yr_v = extract_year_from_str(v.get("ano")) or extract_year_from_str(
            v.get("dataUltimoContrato")
        )
        if yr_v:
            all_yrs.add(yr_v)

        anomalias_full = v.get("anomalias") or []
        for a in anomalias_full:
            for item in a.get("items") or []:
                if not isinstance(item, dict):
                    continue
                yr_item = extract_year_from_str(
                    item.get("ano_referencia")
                ) or extract_year_from_str(item.get("data_assinatura"))
                if yr_item:
                    all_yrs.add(yr_item)

        for y in all_yrs:
            if y >= 2020:
                v_years_found.add(y)
        has_older = 1 if any(y < 2020 for y in all_yrs) else 0

        anomalias_light = strip_anomaly_items(anomalias_full)

        cat_ids: list[str] = []
        cat_names: list[str] = []
        fams: set[str] = set()
        for a in anomalias_full:
            cid = str(a.get("categoryId") or "")
            cname = str(a.get("categoryName") or "")
            if cid:
                cat_ids.append(cid)
                if cid not in v_cats_map:
                    v_cats_map[cid] = cname or cid
                fams.update(vendor_families_for_category(cid))
            if cname:
                cat_names.append(cname)

        search_text = " ".join(
            part
            for part in (
                nome.lower(),
                cnpj.lower(),
                cnpj_digits,
                " ".join(cat_names).lower(),
            )
            if part
        )

        categories_pipe = f"|{'|'.join(sorted(set(cat_ids)))}|" if cat_ids else ""
        families_pipe = f"|{'|'.join(sorted(fams))}|" if fams else ""
        datasets_pipe = f"|{'|'.join(sorted(all_ds))}|" if all_ds else ""
        years_pipe = f"|{'|'.join(str(y) for y in sorted(all_yrs))}|" if all_yrs else ""

        vendor_batch.append(
            (
                v_key,
                cnpj,
                cnpj_digits,
                nome,
                v.get("nodeId"),
                int(v.get("scoreRisco") or 0),
                str(v.get("nivelRisco") or "MÉDIO"),
                int(v.get("totalContratosUnicos") or 1),
                int(v.get("totalOcorrencias") or 0),
                float(v.get("valorTotalSobRisco") or 0.0),
                str(v.get("dataset") or "Compras.gov.br"),
                json.dumps(sorted(all_ds), ensure_ascii=False),
                v.get("dataUltimoContrato"),
                v.get("ano"),
                1 if v.get("flagOutlierExtremo") else 0,
                json.dumps(v.get("contratosIds") or [], ensure_ascii=False),
                json.dumps(anomalias_light, ensure_ascii=False),
                search_text,
                categories_pipe,
                families_pipe,
                datasets_pipe,
                years_pipe,
                has_older,
            )
        )
        vendor_detail_batch.append((v_key, json.dumps(anomalias_full, ensure_ascii=False)))
        vendor_count += 1
        if len(vendor_batch) >= batch_size:
            flush_vendors()

    flush_vendors()
    vendors_facets = {
        "availableDatasets": ordered_datasets(v_datasets_found),
        "availableYears": sorted(v_years_found, reverse=True),
        "detectedCategories": sorted(v_cats_map.items(), key=lambda x: x[1].lower()),
        "topEntityRef": first_vendor_ref or first_contract_ref,
    }
    return vendors_summary, vendor_count, vendors_facets


def build_and_save_matrices_db(target_dir: Path) -> Path:
    """Consolida 100% dos fornecedores e contratos em `matrices.db` em lotes de baixa memória."""
    target_dir.mkdir(parents=True, exist_ok=True)
    db_path = target_dir / "matrices.db"
    tmp_path = target_dir / f"matrices.db.tmp.{os.getpid()}.{threading.get_ident()}"
    if tmp_path.exists():
        tmp_path.unlink(missing_ok=True)

    conn = sqlite3.connect(str(tmp_path), timeout=30.0)
    try:
        conn.execute("PRAGMA journal_mode = OFF;")
        conn.execute("PRAGMA synchronous = OFF;")
        conn.execute("PRAGMA temp_store = MEMORY;")
        conn.executescript(_SCHEMA_SQL)

        (
            contracts_summary,
            contract_count,
            first_contract_ref,
            contract_meta_by_cnpj,
            contracts_facets,
        ) = _insert_contracts(conn, target_dir)
        gc.collect()

        vendors_summary, vendor_count, vendors_facets = _insert_vendors(
            conn,
            target_dir,
            contract_meta_by_cnpj,
            first_contract_ref,
        )
        del contract_meta_by_cnpj
        gc.collect()

        conn.executemany(
            "INSERT INTO meta (key, value_json) VALUES (?, ?)",
            [
                ("vendors_summary", json.dumps(vendors_summary, ensure_ascii=False)),
                ("vendors_facets", json.dumps(vendors_facets, ensure_ascii=False)),
                ("contracts_summary", json.dumps(contracts_summary, ensure_ascii=False)),
                ("contracts_facets", json.dumps(contracts_facets, ensure_ascii=False)),
                ("built_at", json.dumps(datetime.now(UTC).isoformat(), ensure_ascii=False)),
            ],
        )
        conn.executescript(_INDEXES_SQL)
        conn.commit()
    except Exception:
        conn.close()
        tmp_path.unlink(missing_ok=True)
        raise
    else:
        conn.close()

    os.replace(tmp_path, db_path)
    logger.info(
        "matrices.db gerado em %s (%d fornecedores, %d contratos)",
        db_path,
        vendor_count,
        contract_count,
    )
    return db_path


def ensure_matrices_db(version: str = "atual") -> Path:
    """Garante `matrices.db` atualizado para a versão solicitada."""
    v_dir = resolve_version_dir(version)
    db_path = v_dir / "matrices.db"
    manifest_path = v_dir / "manifest.json"

    def _needs_rebuild() -> bool:
        if not db_path.exists():
            return True
        if manifest_path.exists():
            try:
                return db_path.stat().st_mtime_ns < manifest_path.stat().st_mtime_ns
            except OSError:
                return True
        return False

    if not _needs_rebuild():
        return db_path

    with BUILD_LOCK:
        if _needs_rebuild():
            return build_and_save_matrices_db(v_dir)
    return db_path
