import re
from typing import Any, Literal
from neo4j import AsyncSession

from bracc.services.neo4j_service import CypherLoader, sanitize_props
from bracc.services.tcc_query_whitelists_advanced import (
    DEFAULT_SORTS,
    SORT_WHITELISTS_ADVANCED,
)
from bracc.services.tcc_query_whitelists_core import SORT_WHITELISTS_CORE

# Mapeamento seguro de campos aceitos para ordenação por tipologia (anti-injeção)
SORT_WHITELISTS: dict[str, dict[str, str]] = {
    **SORT_WHITELISTS_CORE,
    **SORT_WHITELISTS_ADVANCED,
}


async def execute_filtered_tcc_query(
    session: AsyncSession,
    query_name: str,
    *,
    order_by: str | None = None,
    order_dir: Literal["asc", "desc"] = "desc",
    min_value: float | None = None,
    max_value: float | None = None,
    ano: int | None = None,
    limit: int = 500,
    offset: int = 0,
    timeout: float = 30,
    **extra_params: Any,
) -> list[dict[str, Any]]:
    """Executa consultas de anomalia TCC aplicando ordenação dinâmica e filtros de valor e ano."""
    raw_cypher = CypherLoader.load(query_name)

    # Remove o ORDER BY fixo e clausulas de paginação originais
    base_cypher = re.split(r"\s+ORDER BY\s+", raw_cypher, flags=re.IGNORECASE)[0].strip()

    whitelist = SORT_WHITELISTS.get(query_name, {})
    col = whitelist.get(order_by.lower()) if order_by else None

    if col:
        dir_clause = "ASC" if order_dir.lower() == "asc" else "DESC"
        order_clause = f"ORDER BY {col} {dir_clause}"
    else:
        order_clause = f"ORDER BY {DEFAULT_SORTS.get(query_name, '1')}"

    full_query = f"{base_cypher}\n{order_clause}\nSKIP $offset\nLIMIT $limit"

    params: dict[str, Any] = {
        "min_value": min_value,
        "max_value": max_value,
        "ano": ano,
        "offset": offset,
        "limit": limit,
        **extra_params,
    }

    result = await session.run(full_query, params, timeout=timeout)
    records = [record async for record in result]
    return [sanitize_props(dict(r)) for r in records]


__all__ = [
    "CypherLoader",
    "DEFAULT_SORTS",
    "SORT_WHITELISTS",
    "SORT_WHITELISTS_ADVANCED",
    "SORT_WHITELISTS_CORE",
    "execute_filtered_tcc_query",
    "sanitize_props",
]
