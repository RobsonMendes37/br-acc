"""Exportação em streaming CSV direto do índice SQLite com proteção anti-CSV-injection e LGPD."""

from __future__ import annotations

import csv
import io
import json
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any

from bracc.services.matrix_index.builder import ensure_matrices_db
from bracc.services.matrix_index.common import (
    CONTRACT_SORT_SQL,
    VENDOR_SORT_SQL,
    normalize_digits,
    open_ro,
)
from bracc.services.matrix_index.queries import _build_contract_where, _build_vendor_where

if TYPE_CHECKING:
    from collections.abc import Iterator


def _format_doc_lgpd(raw: str | None) -> str:
    s = str(raw or "").strip()
    digits = normalize_digits(s)
    if len(digits) == 14:
        return f"{digits[:2]}.{digits[2:5]}.{digits[5:8]}/{digits[8:12]}-{digits[12:]}"
    if len(digits) == 11:
        return f"***.{digits[3:6]}.{digits[6:9]}-**"
    return s


def _sanitize_csv_val(val: Any) -> str:
    s = "" if val is None else str(val)
    if s and s[0] in ("=", "+", "-", "@"):
        return f"'{s}"
    return s


def _csv_line(values: list[Any], delimiter: str) -> str:
    buf = io.StringIO()
    writer = csv.writer(buf, delimiter=delimiter, lineterminator="\r\n")
    writer.writerow([_sanitize_csv_val(v) for v in values])
    return buf.getvalue()


def _select_columns(
    default_cols: list[tuple[str, str]],
    columns: list[str] | None,
) -> list[tuple[str, str]]:
    if not columns:
        return default_cols
    wanted = set(columns)
    filtered = [c for c in default_cols if c[0] in wanted]
    return filtered or default_cols


def _build_csv_header(
    col_defs: list[tuple[str, str]],
    sep: str,
    audit_note: str | None,
) -> bytes:
    ts = datetime.now(UTC).isoformat()
    header_lines = [
        f"# BR-ACC Audit • Auditoria Forense • Emissao: {ts} • LGPD: CPFs Mascarados\r\n"
    ]
    if audit_note and audit_note.strip():
        clean_note = audit_note.strip().replace("\r", " ").replace("\n", " ")
        header_lines.append(f"# Nota Processual: {clean_note}\r\n")
    header_lines.append(_csv_line([label for _, label in col_defs], sep))
    return ("\ufeff" + "".join(header_lines)).encode("utf-8")


def stream_vendors_csv(
    *,
    version: str = "atual",
    search: str | None = None,
    family: str = "ALL",
    risks: list[str] | None = None,
    datasets: list[str] | None = None,
    category: str = "ALL",
    year: str = "ALL",
    sort: str = "score_desc",
    delimiter: str = ";",
    audit_note: str | None = None,
    columns: list[str] | None = None,
    max_rows: int = 50000,
) -> Iterator[bytes]:
    """Transmite CSV UTF-8 BOM de fornecedores filtrados em lotes de 500 linhas."""
    db_path = ensure_matrices_db(version)
    where_sql, params, _ = _build_vendor_where(
        search=search,
        family=family,
        risks=risks,
        datasets=datasets,
        category=category,
        year=year,
    )
    order_sql = VENDOR_SORT_SQL.get(sort, VENDOR_SORT_SQL["score_desc"])
    sep = "," if delimiter == "," else ";"

    col_defs = _select_columns(
        [
            ("cnpj", "CNPJ/CPF"),
            ("nome", "Fornecedor"),
            ("scoreRisco", "Score"),
            ("nivelRisco", "Severidade"),
            ("totalContratosUnicos", "Contratos"),
            ("valorTotalSobRisco", "Volume sob Risco"),
            ("tipologias", "Tipologias"),
        ],
        columns,
    )
    yield _build_csv_header(col_defs, sep, audit_note)

    conn = open_ro(db_path)
    try:
        cursor = conn.execute(
            f"""
            SELECT cnpj, nome, score_risco, nivel_risco, total_contratos_unicos,
                   valor_total_sob_risco, anomalias_json
            FROM vendors
            {where_sql}
            ORDER BY {order_sql}
            LIMIT ?
            """,
            (*params, max(1, min(int(max_rows), 100000))),
        )
        while True:
            batch = cursor.fetchmany(500)
            if not batch:
                break
            chunk: list[str] = []
            for r in batch:
                anomalias = json.loads(r["anomalias_json"])
                row_map = {
                    "cnpj": _format_doc_lgpd(r["cnpj"]),
                    "nome": r["nome"],
                    "scoreRisco": r["score_risco"],
                    "nivelRisco": r["nivel_risco"],
                    "totalContratosUnicos": r["total_contratos_unicos"],
                    "valorTotalSobRisco": r["valor_total_sob_risco"],
                    "tipologias": " | ".join(str(a.get("categoryName") or "") for a in anomalias),
                }
                chunk.append(_csv_line([row_map[k] for k, _ in col_defs], sep))
            yield "".join(chunk).encode("utf-8")
    finally:
        conn.close()


def stream_contracts_csv(
    *,
    version: str = "atual",
    search: str | None = None,
    risk: str = "ALL",
    datasets: list[str] | None = None,
    year: str = "ALL",
    category: str = "ALL",
    value_ranges: list[str] | None = None,
    sort: str = "score_desc",
    delimiter: str = ";",
    audit_note: str | None = None,
    columns: list[str] | None = None,
    max_rows: int = 50000,
) -> Iterator[bytes]:
    """Transmite CSV UTF-8 BOM de contratos filtrados em lotes de 500 linhas."""
    db_path = ensure_matrices_db(version)
    where_sql, params, _ = _build_contract_where(
        search=search,
        risk=risk,
        datasets=datasets,
        year=year,
        category=category,
        value_ranges=value_ranges,
    )
    order_sql = CONTRACT_SORT_SQL.get(sort, CONTRACT_SORT_SQL["score_desc"])
    sep = "," if delimiter == "," else ";"

    col_defs = _select_columns(
        [
            ("idContrato", "Contrato/Edital"),
            ("fornecedorCnpj", "CNPJ"),
            ("fornecedorNome", "Fornecedor"),
            ("orgaoNome", "Orgao Contratante"),
            ("dataset", "Fonte"),
            ("dataAssinatura", "Data"),
            ("valorContrato", "Valor"),
            ("scoreRisco", "Score"),
            ("nivelRisco", "Severidade"),
        ],
        columns,
    )
    yield _build_csv_header(col_defs, sep, audit_note)

    conn = open_ro(db_path)
    try:
        cursor = conn.execute(
            f"""
            SELECT id_contrato, fornecedor_cnpj, fornecedor_nome, orgao_nome, dataset,
                   data_assinatura, valor_contrato, score_risco, nivel_risco
            FROM contracts
            {where_sql}
            ORDER BY {order_sql}
            LIMIT ?
            """,
            (*params, max(1, min(int(max_rows), 100000))),
        )
        while True:
            batch = cursor.fetchmany(500)
            if not batch:
                break
            chunk: list[str] = []
            for r in batch:
                row_map = {
                    "idContrato": r["id_contrato"],
                    "fornecedorCnpj": _format_doc_lgpd(r["fornecedor_cnpj"]),
                    "fornecedorNome": r["fornecedor_nome"],
                    "orgaoNome": r["orgao_nome"],
                    "dataset": r["dataset"],
                    "dataAssinatura": r["data_assinatura"] or "",
                    "valorContrato": r["valor_contrato"],
                    "scoreRisco": r["score_risco"],
                    "nivelRisco": r["nivel_risco"],
                }
                chunk.append(_csv_line([row_map[k] for k, _ in col_defs], sep))
            yield "".join(chunk).encode("utf-8")
    finally:
        conn.close()
