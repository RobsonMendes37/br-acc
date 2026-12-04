import re
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Query
from neo4j import AsyncSession
from starlette.requests import Request

from bracc.dependencies import get_session
from bracc.middleware.rate_limit import limiter
from bracc.models.entity import SourceAttribution
from bracc.models.search import SearchResponse, SearchResult
from bracc.services.neo4j_service import execute_query, execute_query_single, sanitize_props
from bracc.services.public_guard import (
    has_person_labels,
    infer_exposure_tier,
    sanitize_public_properties,
    should_hide_person_entities,
)

router = APIRouter(prefix="/api/v1", tags=["search"])

_LUCENE_SPECIAL = re.compile(r'([+\-&|!(){}[\]^"~*?:\\/])')

_CORPORATE_STOPWORDS = frozenset(
    {
        "ltda",
        "me",
        "epp",
        "ei",
        "eireli",
        "sa",
        "slu",
        "cia",
        "de",
        "da",
        "do",
        "das",
        "dos",
        "e",
        "em",
        "para",
        "com",
        "comercio",
        "servicos",
        "servico",
        "industria",
        "empresa",
    }
)

TYPE_LABEL_ALIASES: dict[str, list[str]] = {
    "company": ["fornecedor", "company"],
    "fornecedor": ["fornecedor", "company"],
    "contract": ["contrato", "contract"],
    "contrato": ["contrato", "contract"],
    "edital": ["edital", "municipalbid"],
}


def _escape_lucene(query: str) -> str:
    """Escape Lucene special characters so user input is treated as literals."""
    return _LUCENE_SPECIAL.sub(r"\\\1", query)


def _prefix_last_and(tokens: list[str]) -> str:
    """Keep leading tokens exact and expand the trailing token as exact-boost OR prefix."""
    parts = list(tokens[:-1])
    last = tokens[-1]
    parts.append(f"({last}^10 OR {last}*)" if len(last) >= 2 else last)
    return " AND ".join(parts)


def _build_lucene_query_plan(raw: str) -> list[str]:
    """Build hybrid Lucene queries: Exact + Prefix (search-as-you-type) -> Core AND -> Fuzzy -> OR."""
    cleaned = raw.strip()
    if re.fullmatch(r"[\d.\-/ ]+", cleaned):
        digits = re.sub(r"\D", "", cleaned)
        if 3 <= len(digits) <= 14:
            plan = [f"{digits}^50 OR {digits}*"]
            if len(digits) >= 8:
                plan.append(f"{digits}~1")
            return plan

    tokens = re.findall(r"[^\W_]+", cleaned.lower())
    if not tokens:
        return [_escape_lucene(cleaned)]

    escaped_tokens = [_escape_lucene(t) for t in tokens]
    if len(escaped_tokens) == 1:
        t = escaped_tokens[0]
        plan = [f"{t}^50 OR {t}*"] if len(tokens[0]) >= 2 else [t]
        if len(tokens[0]) >= 4:
            plan.append(f"{t}~1")
        return plan

    plan = []
    phrase = " ".join(escaped_tokens)
    # Tier 1: Exact adjacent phrase boost + strict ALL-token AND with prefix on trailing word
    plan.append(f'"{phrase}"^50 OR ({_prefix_last_and(escaped_tokens)})')

    # Tier 2: Core distinctive AND with prefixLast, dropping stopwords and single-char initials
    core_tokens = [
        _escape_lucene(t)
        for t in tokens
        if len(t) >= 2 and t not in _CORPORATE_STOPWORDS
    ]
    if core_tokens and core_tokens != escaped_tokens:
        if len(core_tokens) >= 2:
            core_phrase = " ".join(core_tokens)
            plan.append(f'"{core_phrase}"^20 OR ({_prefix_last_and(core_tokens)})')
        else:
            plan.append(f"{core_tokens[0]}^20 OR {core_tokens[0]}*")

    # Tier 3a: Fuzzy typo fallback keeping all tokens (preserves initials like V F)
    if any(len(t) >= 4 for t in escaped_tokens):
        plan.append(" AND ".join(f"{t}~1" if len(t) >= 4 else t for t in escaped_tokens))

    # Tier 3b: Fuzzy typo fallback on core distinctive terms (drops stopwords/initials)
    fuzzy_base = core_tokens or escaped_tokens
    if core_tokens and core_tokens != escaped_tokens and any(len(t) >= 4 for t in core_tokens):
        plan.append(" AND ".join(f"{t}~1" if len(t) >= 4 else t for t in core_tokens))

    # Tier 4: Broad OR fallback on distinctive terms only if all stricter tiers return 0 hits
    if len(fuzzy_base) >= 2:
        plan.append(" OR ".join(fuzzy_base))

    return list(dict.fromkeys(plan))


def _normalize_lucene_query(raw: str) -> str:
    """Return highest-priority Lucene query (kept for backwards compatibility)."""
    return _build_lucene_query_plan(raw)[0]


def _extract_name(node: Any, labels: list[str]) -> str:
    props = dict(node)
    entity_type = labels[0].lower() if labels else ""
    if entity_type in ("company", "fornecedor"):
        return str(
            props.get(
                "nome",
                props.get("razao_social", props.get("name", props.get("nome_fantasia", props.get("cnpj", "")))),
            )
        )
    if entity_type in ("orgaopublico", "publicoffice"):
        return str(props.get("nome", props.get("org", props.get("name", props.get("cnpj", "")))))
    if entity_type in ("person", "partner"):
        return str(props.get("name", props.get("nome", props.get("id", ""))))
    if entity_type in ("contract", "contrato"):
        objeto = str(props.get("objeto") or "").strip()
        if objeto:
            return (objeto[:110] + "...") if len(objeto) > 110 else objeto
        return f"Contrato {props.get('id', '')}" + (
            f" - R$ {props.get('valor_final', '')}" if props.get("valor_final") else ""
        )
    if entity_type == "edital":
        objeto = str(props.get("objeto") or "").strip()
        return (objeto[:120] + "...") if len(objeto) > 120 else (objeto or f"Edital {props.get('id', '')}")
    if entity_type in ("sancao_ceis", "sanction"):
        return str(props.get("tipo_sancao", f"Sanção {props.get('id', '')}"))
    if entity_type in ("amendment", "convenio"):
        return str(props.get("object", props.get("function", props.get("name", ""))))
    if entity_type == "embargo":
        return str(props.get("infraction", props.get("name", "")))
    return str(props.get("nome", props.get("name", props.get("id", ""))))


@router.get("/search", response_model=SearchResponse)
@limiter.limit("120/minute")
async def search_entities(
    request: Request,
    session: Annotated[AsyncSession, Depends(get_session)],
    q: Annotated[str, Query(min_length=2, max_length=200)],
    entity_type: Annotated[str | None, Query(alias="type")] = None,
    page: Annotated[int, Query(ge=1)] = 1,
    size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> SearchResponse:
    skip = (page - 1) * size
    raw_query = q.strip()
    digits_query = re.sub(r"\D", "", raw_query)
    type_filter = entity_type.lower().strip() if entity_type else None
    hide_person_entities = should_hide_person_entities()

    if type_filter in ("person", "partner", "socio"):
        if hide_person_entities:
            return SearchResponse(results=[], total=0, page=page, size=size)
        person_params = {
            "raw_query": raw_query,
            "digits_query": digits_query,
            "skip": skip,
            "limit": size,
            "hide_person_entities": hide_person_entities,
        }
        records = await execute_query(session, "search_person", person_params)
        total_record = await execute_query_single(session, "search_person_count", person_params)
    elif type_filter in ("orgao", "orgaopublico", "publicoffice"):
        orgao_params = {
            "raw_query": raw_query,
            "digits_query": digits_query,
            "skip": skip,
            "limit": size,
        }
        records = await execute_query(session, "search_orgao", orgao_params)
        total_record = await execute_query_single(session, "search_orgao_count", orgao_params)
    else:
        query_plan = _build_lucene_query_plan(raw_query)
        entity_types = None if (not type_filter or type_filter == "all") else TYPE_LABEL_ALIASES.get(type_filter, [type_filter])
        window_limit = skip + size + 250
        records = []
        total_record = None
        for candidate_query in query_plan:
            records = await execute_query(
                session,
                "search",
                {
                    "query": candidate_query,
                    "entity_types": entity_types,
                    "raw_query": raw_query,
                    "digits_query": digits_query,
                    "window_limit": window_limit,
                    "skip": skip,
                    "limit": size,
                    "hide_person_entities": hide_person_entities,
                },
            )
            total_record = await execute_query_single(
                session,
                "search_count",
                {
                    "query": candidate_query,
                    "entity_types": entity_types,
                    "hide_person_entities": hide_person_entities,
                },
            )
            if records:
                break
            candidate_total = (
                int(total_record["total"])
                if total_record and total_record["total"] is not None
                else 0
            )
            if candidate_total > 0:
                break

    total = int(total_record["total"]) if total_record and total_record["total"] is not None else 0

    results: list[SearchResult] = []
    for record in records:
        node = record["node"]
        props = dict(node)
        labels = record["node_labels"]
        if hide_person_entities and has_person_labels(labels):
            continue
        source_val = props.pop("source", None)
        sources: list[SourceAttribution] = []
        if isinstance(source_val, str):
            sources = [SourceAttribution(database=source_val)]
        elif isinstance(source_val, list):
            sources = [SourceAttribution(database=s) for s in source_val]

        doc_id = record["document_id"]
        document = str(doc_id) if doc_id and not str(doc_id).startswith("4:") else None

        results.append(
            SearchResult(
                id=record["node_id"],
                type=labels[0].lower() if labels else "unknown",
                name=_extract_name(node, labels),
                score=record["score"],
                document=document,
                properties=sanitize_public_properties(sanitize_props(props)),
                sources=sources,
                exposure_tier=infer_exposure_tier(labels),
            )
        )

    return SearchResponse(
        results=results,
        total=total,
        page=page,
        size=size,
    )
