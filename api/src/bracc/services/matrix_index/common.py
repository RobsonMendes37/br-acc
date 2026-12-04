"""Utilitários compartilhados, constantes SQL e conexões para o índice `matrices.db`."""

from __future__ import annotations

import json
import re
import sqlite3
import threading
from typing import TYPE_CHECKING, Any

from bracc.services import snapshot_core_service

if TYPE_CHECKING:
    from pathlib import Path

BUILD_LOCK = threading.Lock()
CANONICAL_DATASETS = ["PNCP", "Compras.gov.br", "Portal da Transparência"]

VENDOR_SORT_SQL: dict[str, str] = {
    "score_desc": "score_risco DESC, valor_total_sob_risco DESC, nome ASC",
    "value_desc": "valor_total_sob_risco DESC, score_risco DESC, nome ASC",
    "contracts_desc": "total_contratos_unicos DESC, score_risco DESC, nome ASC",
    "occurrences_desc": "total_ocorrencias DESC, score_risco DESC, nome ASC",
}

CONTRACT_SORT_SQL: dict[str, str] = {
    "score_desc": "score_risco DESC, total_tipologias DESC, valor_contrato DESC, id_contrato ASC",
    "value_desc": "valor_contrato DESC, score_risco DESC, id_contrato ASC",
    "date_desc": "COALESCE(data_assinatura, '') DESC, score_risco DESC, id_contrato ASC",
    "anomalies_desc": (
        "total_tipologias DESC, score_risco DESC, valor_contrato DESC, id_contrato ASC"
    ),
}

VALUE_RANGE_SQL: dict[str, str] = {
    "10m_plus": "valor_contrato >= 10000000",
    "1m_10m": "(valor_contrato >= 1000000 AND valor_contrato < 10000000)",
    "200k_1m": "(valor_contrato >= 200000 AND valor_contrato < 1000000)",
    "under_200k": "valor_contrato < 200000",
}


def resolve_version_dir(version: str = "atual") -> Path:
    """Resolve o diretório da versão do snapshot respeitando monkeypatches de teste."""
    base_dir = snapshot_core_service.get_snapshots_dir()
    v_dir = base_dir / version
    if not v_dir.exists():
        v_dir = base_dir / "atual"
    v_dir.mkdir(parents=True, exist_ok=True)
    return v_dir


def open_ro(db_path: Path) -> sqlite3.Connection:
    """Abre conexão SQLite somente leitura com row_factory dict-like."""
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True, timeout=30.0)
    conn.row_factory = sqlite3.Row
    return conn


def read_meta(conn: sqlite3.Connection) -> dict[str, Any]:
    """Lê todos os metadados pré-computados da tabela `meta`."""
    out: dict[str, Any] = {}
    for row in conn.execute("SELECT key, value_json FROM meta"):
        out[row["key"]] = json.loads(row["value_json"])
    return out


def normalize_digits(raw: str | None) -> str:
    """Remove caracteres não numéricos de CNPJs, CPFs e documentos."""
    return re.sub(r"\D", "", str(raw or ""))


def escape_like(term: str) -> str:
    """Escapa metacaracteres `%`, `_` e `\\` para cláusulas LIKE SQLite."""
    return term.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def vendor_families_for_category(cat_id: str) -> list[str]:
    """Mapeia o identificador de tipologia para suas famílias temáticas."""
    fams: list[str] = []
    if cat_id in (
        "inidoneidade",
        "sancao_cnep",
        "sancao_cepim",
        "emenda_fornecedor_sancionado",
        "acordo_leniencia",
    ):
        fams.append("SANCOES")
    if any(
        k in cat_id
        for k in ("licitante_unico", "conluio", "cover_bidding", "cartel", "lances")
    ):
        fams.append("CONLUIO")
    if any(
        k in cat_id
        for k in ("captura", "concentracao", "dependencia", "orcamento", "emenda")
    ):
        fams.append("ORCAMENTO")
    if any(
        k in cat_id
        for k in ("preco", "sobrepreco", "aditivo", "planilha", "fracionamento")
    ):
        fams.append("PRECO")
    if any(
        k in cat_id
        for k in ("servidor", "pep", "socio", "bebe", "capital", "mei")
    ):
        fams.append("SOCIETARIO")
    return fams


def strip_anomaly_items(anomalias: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Remove amostras pesadas de ocorrências mantendo metadados de tipologia."""
    return [
        {
            "categoryId": a.get("categoryId", ""),
            "categoryName": a.get("categoryName", ""),
            "accentColor": a.get("accentColor", "#0284c7"),
            "count": int(a.get("count") or 0),
            "highlightText": a.get("highlightText") or "",
            "items": [],
        }
        for a in anomalias
    ]


def extract_year_from_str(raw: Any) -> int | None:
    """Extrai o ano (1990–2100) a partir de inteiro ou string ISO."""
    if isinstance(raw, int) and 1990 <= raw <= 2100:
        return raw
    if isinstance(raw, str) and len(raw) >= 4 and raw[:4].isdigit():
        yr = int(raw[:4])
        if 1990 <= yr <= 2100:
            return yr
    return None


def ordered_datasets(found: set[str]) -> list[str]:
    """Ordena fontes públicas mantendo as bases canônicas na frente."""
    ordered = list(CANONICAL_DATASETS)
    for ds in sorted(found):
        if ds and ds not in ordered:
            ordered.append(ds)
    return ordered
