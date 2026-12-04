"""Consultas paginadas, dashboards agregados e detalhes sob demanda do `matrices.db`."""

from __future__ import annotations

import json
import math
import re
from typing import TYPE_CHECKING, Any

from bracc.services.matrix_index.builder import ensure_matrices_db
from bracc.services.matrix_index.common import (
    CANONICAL_DATASETS,
    CONTRACT_SORT_SQL,
    VALUE_RANGE_SQL,
    VENDOR_SORT_SQL,
    escape_like,
    normalize_digits,
    open_ro,
    read_meta,
    resolve_version_dir,
)

if TYPE_CHECKING:
    import sqlite3

_VENDOR_LIST_COLS = (
    "cnpj, nome, node_id, score_risco, nivel_risco, total_contratos_unicos, "
    "total_ocorrencias, valor_total_sob_risco, dataset, datasets_json, "
    "data_ultimo_contrato, ano, anomalias_json, flag_outlier_extremo"
)

_CONTRACT_LIST_COLS = (
    "id_contrato, orgao_nome, orgao_cnpj, fornecedor_nome, fornecedor_cnpj, "
    "valor_contrato, data_assinatura, ano, dataset, objeto, score_risco, "
    "nivel_risco, total_tipologias, anomalias_json, node_id, "
    "flag_outlier_extremo, motivo_outlier"
)


def _vendor_row_to_dict(
    row: sqlite3.Row,
    *,
    anomalias_override: list[dict[str, Any]] | None = None,
    include_contracts_ids: bool = False,
) -> dict[str, Any]:
    anomalias = (
        anomalias_override
        if anomalias_override is not None
        else json.loads(row["anomalias_json"])
    )
    contracts_ids = json.loads(row["contratos_ids_json"]) if include_contracts_ids else []
    return {
        "cnpj": row["cnpj"],
        "nome": row["nome"],
        "nodeId": row["node_id"],
        "scoreRisco": row["score_risco"],
        "nivelRisco": row["nivel_risco"],
        "totalContratosUnicos": row["total_contratos_unicos"],
        "totalOcorrencias": row["total_ocorrencias"],
        "valorTotalSobRisco": row["valor_total_sob_risco"],
        "contratosIds": contracts_ids,
        "dataset": row["dataset"],
        "datasets": json.loads(row["datasets_json"]),
        "dataUltimoContrato": row["data_ultimo_contrato"],
        "ano": row["ano"],
        "anomalias": anomalias,
        "flagOutlierExtremo": bool(row["flag_outlier_extremo"]),
    }


def _contract_row_to_dict(
    row: sqlite3.Row,
    *,
    anomalias_override: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    anomalias = (
        anomalias_override
        if anomalias_override is not None
        else json.loads(row["anomalias_json"])
    )
    return {
        "idContrato": row["id_contrato"],
        "orgaoNome": row["orgao_nome"],
        "orgaoCnpj": row["orgao_cnpj"],
        "fornecedorNome": row["fornecedor_nome"],
        "fornecedorCnpj": row["fornecedor_cnpj"],
        "valorContrato": row["valor_contrato"],
        "dataAssinatura": row["data_assinatura"],
        "ano": row["ano"],
        "dataset": row["dataset"],
        "objeto": row["objeto"],
        "scoreRisco": row["score_risco"],
        "nivelRisco": row["nivel_risco"],
        "totalTipologias": row["total_tipologias"],
        "anomalias": anomalias,
        "nodeId": row["node_id"],
        "flagOutlierExtremo": bool(row["flag_outlier_extremo"]),
        "motivoOutlier": row["motivo_outlier"],
    }


def _append_token_search_clauses(
    clauses: list[str],
    params: list[Any],
    search: str | None,
    *,
    digit_column: str | None = None,
) -> None:
    q = (search or "").strip().lower()
    if not q:
        return
    for tok in q.split():
        tok_clean = re.sub(r"[.\-/]", "", tok)
        if tok_clean and tok_clean != tok and tok_clean.isdigit():
            if digit_column:
                clauses.append(
                    f"(search_text LIKE ? ESCAPE '\\' OR {digit_column} LIKE ? ESCAPE '\\')"
                )
            else:
                clauses.append(
                    "(search_text LIKE ? ESCAPE '\\' OR search_text LIKE ? ESCAPE '\\')"
                )
            params.append(f"%{escape_like(tok)}%")
            params.append(f"%{escape_like(tok_clean)}%")
        else:
            clauses.append("search_text LIKE ? ESCAPE '\\'")
            params.append(f"%{escape_like(tok)}%")


def _build_vendor_where(
    *,
    search: str | None = None,
    family: str = "ALL",
    risks: list[str] | None = None,
    datasets: list[str] | None = None,
    category: str = "ALL",
    year: str = "ALL",
) -> tuple[str, list[Any], bool]:
    clauses: list[str] = []
    params: list[Any] = []

    fam = (family or "ALL").strip().upper()
    if fam and fam != "ALL":
        clauses.append("families_pipe LIKE ? ESCAPE '\\'")
        params.append(f"%|{escape_like(fam)}|%")

    clean_risks = [r.strip() for r in (risks or []) if r and r.strip()]
    if clean_risks:
        placeholders = ", ".join("?" for _ in clean_risks)
        clauses.append(f"nivel_risco IN ({placeholders})")
        params.extend(clean_risks)

    clean_datasets = [d.strip() for d in (datasets or []) if d and d.strip()]
    if clean_datasets:
        ds_or = " OR ".join("datasets_pipe LIKE ? ESCAPE '\\'" for _ in clean_datasets)
        clauses.append(f"({ds_or})")
        params.extend(f"%|{escape_like(d)}|%" for d in clean_datasets)

    cat = (category or "ALL").strip()
    if cat and cat != "ALL":
        clauses.append("categories_pipe LIKE ? ESCAPE '\\'")
        params.append(f"%|{escape_like(cat)}|%")

    yr = (year or "ALL").strip()
    if yr and yr != "ALL":
        if yr == "older":
            clauses.append("has_older_year = 1")
        else:
            clauses.append("years_pipe LIKE ? ESCAPE '\\'")
            params.append(f"%|{escape_like(yr)}|%")

    _append_token_search_clauses(clauses, params, search, digit_column="cnpj_digits")

    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    return where_sql, params, bool(clauses)


def _build_contract_where(
    *,
    search: str | None = None,
    risk: str = "ALL",
    datasets: list[str] | None = None,
    year: str = "ALL",
    category: str = "ALL",
    value_ranges: list[str] | None = None,
) -> tuple[str, list[Any], bool]:
    clauses: list[str] = []
    params: list[Any] = []

    rk = (risk or "ALL").strip()
    if rk and rk != "ALL":
        clauses.append("nivel_risco = ?")
        params.append(rk)

    clean_datasets = [d.strip() for d in (datasets or []) if d and d.strip()]
    if clean_datasets:
        placeholders = ", ".join("?" for _ in clean_datasets)
        clauses.append(f"dataset IN ({placeholders})")
        params.extend(clean_datasets)

    yr = (year or "ALL").strip()
    if yr and yr != "ALL":
        if yr == "older":
            clauses.append("ano IS NOT NULL AND ano < 2020")
        elif yr.isdigit():
            clauses.append("ano = ?")
            params.append(int(yr))

    cat = (category or "ALL").strip()
    if cat and cat != "ALL":
        clauses.append("categories_pipe LIKE ? ESCAPE '\\'")
        params.append(f"%|{escape_like(cat)}|%")

    clean_ranges = [
        r.strip() for r in (value_ranges or []) if r and r.strip() in VALUE_RANGE_SQL
    ]
    if clean_ranges:
        range_sql = " OR ".join(VALUE_RANGE_SQL[r] for r in clean_ranges)
        clauses.append(f"({range_sql})")

    _append_token_search_clauses(clauses, params, search)

    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    return where_sql, params, bool(clauses)


def _compute_vendors_agg(
    conn: sqlite3.Connection,
    meta: dict[str, Any],
    where_sql: str,
    params: list[Any],
    has_filters: bool,
) -> tuple[dict[str, Any], dict[str, Any]]:
    global_summary = meta.get("vendors_summary") or {
        "totalVendors": 0,
        "criticalCount": 0,
        "totalValueUnderRisk": 0.0,
        "avgAnomaliesPerVendor": "0.0",
    }
    if not has_filters:
        return dict(global_summary), dict(global_summary)

    row = conn.execute(
        f"""
        SELECT
            COUNT(*) AS cnt,
            COALESCE(SUM(CASE WHEN nivel_risco = 'CRÍTICO' THEN 1 ELSE 0 END), 0) AS crit,
            COALESCE(ROUND(SUM(valor_total_sob_risco), 2), 0.0) AS val,
            COALESCE(SUM(total_ocorrencias), 0) AS occs
        FROM vendors
        {where_sql}
        """,
        params,
    ).fetchone()
    cnt = int(row["cnt"] or 0)
    filtered_summary = {
        "totalVendors": cnt,
        "criticalCount": int(row["crit"] or 0),
        "totalValueUnderRisk": float(row["val"] or 0.0),
        "avgAnomaliesPerVendor": f"{int(row['occs'] or 0) / cnt:.1f}" if cnt > 0 else "0.0",
    }
    return filtered_summary, dict(global_summary)


def _compute_contracts_agg(
    conn: sqlite3.Connection,
    meta: dict[str, Any],
    where_sql: str,
    params: list[Any],
    has_filters: bool,
) -> tuple[dict[str, Any], dict[str, Any]]:
    global_summary = meta.get("contracts_summary") or {
        "totalContracts": 0,
        "criticalCount": 0,
        "totalValueUnderRisk": 0.0,
        "avgAnomaliesPerContract": "0.0",
    }
    if not has_filters:
        return dict(global_summary), dict(global_summary)

    row = conn.execute(
        f"""
        SELECT
            COUNT(*) AS cnt,
            COALESCE(SUM(CASE WHEN nivel_risco = 'CRÍTICO' THEN 1 ELSE 0 END), 0) AS crit,
            COALESCE(
                ROUND(SUM(CASE WHEN flag_outlier_extremo = 0 THEN valor_contrato ELSE 0.0 END), 2),
                0.0
            ) AS val,
            COALESCE(SUM(total_tipologias), 0) AS tips
        FROM contracts
        {where_sql}
        """,
        params,
    ).fetchone()
    cnt = int(row["cnt"] or 0)
    filtered_summary = {
        "totalContracts": cnt,
        "criticalCount": int(row["crit"] or 0),
        "totalValueUnderRisk": float(row["val"] or 0.0),
        "avgAnomaliesPerContract": f"{int(row['tips'] or 0) / cnt:.2f}" if cnt > 0 else "0.0",
    }
    return filtered_summary, dict(global_summary)


def _default_vendors_facets(meta: dict[str, Any]) -> dict[str, Any]:
    return meta.get("vendors_facets") or {
        "availableDatasets": CANONICAL_DATASETS,
        "availableYears": [],
        "detectedCategories": [],
        "topEntityRef": "",
    }


def _default_contracts_facets(meta: dict[str, Any]) -> dict[str, Any]:
    return meta.get("contracts_facets") or {
        "availableDatasets": CANONICAL_DATASETS,
        "availableYears": [],
        "detectedCategories": [],
        "showOlderOption": False,
    }


def get_vendors_dashboard(
    *,
    version: str = "atual",
    search: str | None = None,
    family: str = "ALL",
    risks: list[str] | None = None,
    datasets: list[str] | None = None,
    category: str = "ALL",
    year: str = "ALL",
) -> dict[str, Any]:
    """Retorna KPIs reais, facetas e referência principal para o dashboard de fornecedores."""
    db_path = ensure_matrices_db(version)
    where_sql, params, has_filters = _build_vendor_where(
        search=search,
        family=family,
        risks=risks,
        datasets=datasets,
        category=category,
        year=year,
    )
    conn = open_ro(db_path)
    try:
        meta = read_meta(conn)
        summary, global_summary = _compute_vendors_agg(
            conn, meta, where_sql, params, has_filters
        )
        facets = _default_vendors_facets(meta)
        return {
            "summary": summary,
            "globalSummary": global_summary,
            "total": summary["totalVendors"],
            "totalUnfiltered": global_summary["totalVendors"],
            "facets": facets,
            "topEntityRef": facets.get("topEntityRef") or "",
        }
    finally:
        conn.close()


def query_vendors_paginated(
    *,
    version: str = "atual",
    page: int = 1,
    page_size: int = 25,
    search: str | None = None,
    family: str = "ALL",
    risks: list[str] | None = None,
    datasets: list[str] | None = None,
    category: str = "ALL",
    year: str = "ALL",
    sort: str = "score_desc",
    include_facets: bool = False,
) -> dict[str, Any]:
    """Consulta paginada server-side de fornecedores com projeção enxuta de colunas."""
    db_path = ensure_matrices_db(version)
    where_sql, params, has_filters = _build_vendor_where(
        search=search,
        family=family,
        risks=risks,
        datasets=datasets,
        category=category,
        year=year,
    )
    order_sql = VENDOR_SORT_SQL.get(sort, VENDOR_SORT_SQL["score_desc"])
    safe_page_size = max(1, min(int(page_size), 200))

    conn = open_ro(db_path)
    try:
        meta = read_meta(conn)
        summary, global_summary = _compute_vendors_agg(
            conn, meta, where_sql, params, has_filters
        )
        total = int(summary["totalVendors"])
        total_pages = max(1, math.ceil(total / safe_page_size)) if total > 0 else 1
        safe_page = max(1, min(int(page), total_pages))
        offset = (safe_page - 1) * safe_page_size

        rows = conn.execute(
            f"""
            SELECT {_VENDOR_LIST_COLS}
            FROM vendors
            {where_sql}
            ORDER BY {order_sql}
            LIMIT ? OFFSET ?
            """,
            (*params, safe_page_size, offset),
        ).fetchall()
        items = [_vendor_row_to_dict(r, include_contracts_ids=False) for r in rows]
        return {
            "items": items,
            "total": total,
            "totalUnfiltered": int(global_summary["totalVendors"]),
            "page": safe_page,
            "page_size": safe_page_size,
            "total_pages": total_pages,
            "summary": summary,
            "globalSummary": global_summary,
            "facets": _default_vendors_facets(meta) if include_facets else None,
        }
    finally:
        conn.close()


def get_vendor_detail(
    *,
    cnpj: str | None = None,
    node_id: str | None = None,
    version: str = "atual",
) -> dict[str, Any] | None:
    """Retorna o perfil completo de um fornecedor com contratosIds e amostras completas."""
    db_path = ensure_matrices_db(version)
    clean_digits = normalize_digits(cnpj)
    clean_node = str(node_id or "").strip()
    if not clean_digits and not clean_node and not (cnpj or "").strip():
        return None

    conn = open_ro(db_path)
    try:
        row = None
        if clean_digits:
            row = conn.execute(
                "SELECT * FROM vendors WHERE cnpj_digits = ? LIMIT 1", (clean_digits,)
            ).fetchone()
        if row is None and clean_node:
            row = conn.execute(
                "SELECT * FROM vendors WHERE node_id = ? LIMIT 1", (clean_node,)
            ).fetchone()
        if row is None and cnpj:
            row = conn.execute(
                "SELECT * FROM vendors WHERE vendor_key = ? LIMIT 1", (str(cnpj).strip(),)
            ).fetchone()
        if row is None:
            return None

        detail = conn.execute(
            "SELECT anomalias_full_json FROM vendor_details WHERE vendor_key = ?",
            (row["vendor_key"],),
        ).fetchone()
        anomalias_full = json.loads(detail["anomalias_full_json"]) if detail else None
        return _vendor_row_to_dict(
            row,
            anomalias_override=anomalias_full,
            include_contracts_ids=True,
        )
    finally:
        conn.close()


def find_vendor_risk_entry_sqlite(
    cnpj: str | None,
    node_id: str | None = None,
    version: str = "atual",
) -> dict[str, Any] | None:
    """Busca rápida em O(log N) no índice SQLite já construído, sem acionar build."""
    v_dir = resolve_version_dir(version)
    if not (v_dir / "matrices.db").exists():
        return None
    return get_vendor_detail(cnpj=cnpj, node_id=node_id, version=version)


def get_contracts_dashboard(
    *,
    version: str = "atual",
    search: str | None = None,
    risk: str = "ALL",
    datasets: list[str] | None = None,
    year: str = "ALL",
    category: str = "ALL",
    value_ranges: list[str] | None = None,
) -> dict[str, Any]:
    """Retorna KPIs reais e facetas para o dashboard de editais e contratos."""
    db_path = ensure_matrices_db(version)
    where_sql, params, has_filters = _build_contract_where(
        search=search,
        risk=risk,
        datasets=datasets,
        year=year,
        category=category,
        value_ranges=value_ranges,
    )
    conn = open_ro(db_path)
    try:
        meta = read_meta(conn)
        summary, global_summary = _compute_contracts_agg(
            conn, meta, where_sql, params, has_filters
        )
        return {
            "summary": summary,
            "globalSummary": global_summary,
            "total": summary["totalContracts"],
            "totalUnfiltered": global_summary["totalContracts"],
            "facets": _default_contracts_facets(meta),
        }
    finally:
        conn.close()


def query_contracts_paginated(
    *,
    version: str = "atual",
    page: int = 1,
    page_size: int = 25,
    search: str | None = None,
    risk: str = "ALL",
    datasets: list[str] | None = None,
    year: str = "ALL",
    category: str = "ALL",
    value_ranges: list[str] | None = None,
    sort: str = "score_desc",
    include_facets: bool = False,
) -> dict[str, Any]:
    """Consulta paginada server-side de contratos com projeção enxuta de colunas."""
    db_path = ensure_matrices_db(version)
    where_sql, params, has_filters = _build_contract_where(
        search=search,
        risk=risk,
        datasets=datasets,
        year=year,
        category=category,
        value_ranges=value_ranges,
    )
    order_sql = CONTRACT_SORT_SQL.get(sort, CONTRACT_SORT_SQL["score_desc"])
    safe_page_size = max(1, min(int(page_size), 200))

    conn = open_ro(db_path)
    try:
        meta = read_meta(conn)
        summary, global_summary = _compute_contracts_agg(
            conn, meta, where_sql, params, has_filters
        )
        total = int(summary["totalContracts"])
        total_pages = max(1, math.ceil(total / safe_page_size)) if total > 0 else 1
        safe_page = max(1, min(int(page), total_pages))
        offset = (safe_page - 1) * safe_page_size

        rows = conn.execute(
            f"""
            SELECT {_CONTRACT_LIST_COLS}
            FROM contracts
            {where_sql}
            ORDER BY {order_sql}
            LIMIT ? OFFSET ?
            """,
            (*params, safe_page_size, offset),
        ).fetchall()
        items = [_contract_row_to_dict(r) for r in rows]
        return {
            "items": items,
            "total": total,
            "totalUnfiltered": int(global_summary["totalContracts"]),
            "page": safe_page,
            "page_size": safe_page_size,
            "total_pages": total_pages,
            "summary": summary,
            "globalSummary": global_summary,
            "facets": _default_contracts_facets(meta) if include_facets else None,
        }
    finally:
        conn.close()


def get_contract_detail(
    *,
    contract_id: str,
    version: str = "atual",
) -> dict[str, Any] | None:
    """Retorna o perfil completo de um contrato com amostras de evidências sob demanda."""
    cid_clean = str(contract_id or "").strip()
    if not cid_clean:
        return None
    db_path = ensure_matrices_db(version)
    conn = open_ro(db_path)
    try:
        row = conn.execute(
            "SELECT * FROM contracts WHERE id_contrato = ? LIMIT 1", (cid_clean,)
        ).fetchone()
        if row is None:
            row = conn.execute(
                "SELECT * FROM contracts WHERE id_contrato LIKE ? ESCAPE '\\' LIMIT 1",
                (f"%{escape_like(cid_clean)}%",),
            ).fetchone()
        if row is None:
            return None
        detail = conn.execute(
            "SELECT anomalias_full_json FROM contract_details WHERE id_contrato = ?",
            (row["id_contrato"],),
        ).fetchone()
        anomalias_full = json.loads(detail["anomalias_full_json"]) if detail else None
        return _contract_row_to_dict(row, anomalias_override=anomalias_full)
    finally:
        conn.close()


def find_contract_risk_entry_sqlite(
    contract_id: str | None,
    version: str = "atual",
) -> dict[str, Any] | None:
    """Busca rápida em O(log N) de contrato no índice SQLite já construído."""
    v_dir = resolve_version_dir(version)
    if not (v_dir / "matrices.db").exists() or not contract_id:
        return None
    return get_contract_detail(contract_id=str(contract_id), version=version)
