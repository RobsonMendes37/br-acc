"""Cliente HTTP leve (stdlib + cache TTL) para consumir a API do CGU Audit Lakehouse."""

from __future__ import annotations

import asyncio
import json
import logging
import re
import time
import urllib.parse
import urllib.request
from typing import Any

from bracc.config import settings

logger = logging.getLogger(__name__)

_CACHE_TTL_S = 60.0
_COMPANY_CACHE: dict[str, tuple[float, dict[str, Any] | None]] = {}
_TARGETS_CACHE: dict[tuple[Any, ...], tuple[float, dict[str, Any]]] = {}
_CONFIRMED_ROLES = {"ALVO_IRREGULARIDADE_CONFIRMADA", "PARTICIPANTE_CONLUIO_COTACAO"}


def extract_cnpj_digits(raw: str | None) -> str | None:
    """Extrai 14 dígitos numéricos caso o identificador represente um CNPJ válido em formato."""
    digits = re.sub(r"\D", "", str(raw or ""))
    return digits if len(digits) == 14 else None


def clear_cgu_cache() -> None:
    """Limpa o cache em memória (útil para testes unitários)."""
    _COMPANY_CACHE.clear()
    _TARGETS_CACHE.clear()


def _http_get_json_sync(url: str, timeout_s: float) -> tuple[int, Any]:
    req = urllib.request.Request(url, headers={"Accept": "application/json"}, method="GET")
    with urllib.request.urlopen(req, timeout=timeout_s) as resp:
        status = int(getattr(resp, "status", 200))
        raw = resp.read().decode("utf-8")
        return status, json.loads(raw)


def summarize_cgu_dossier(raw_dossier: dict[str, Any] | None) -> dict[str, Any] | None:
    """Converte o dossiê híbrido da API CGU em resumo compacto com citações verificadas."""
    if not raw_dossier or not isinstance(raw_dossier, dict):
        return None

    judgments = raw_dossier.get("llm_judgments") or []
    confirmed: list[dict[str, Any]] = []
    other_judgments: list[dict[str, Any]] = []
    seen_confirmed: set[tuple[Any, str]] = set()
    best_name: str | None = None
    all_trails: set[str] = set()
    max_damage = 0.0

    for j in judgments:
        role = str(j.get("entity_role_llm") or "")
        status = str(j.get("cgu_status") or "")
        rid = j.get("report_id")
        cnpj_j = str(j.get("cnpj") or raw_dossier.get("queried_cnpj") or "")
        if j.get("entity_name") and not best_name and role != "ORGAO_PUBLICO":
            best_name = str(j["entity_name"])

        item = {
            "report_id": rid,
            "cnpj": cnpj_j,
            "entity_name": j.get("entity_name"),
            "prompt_version": j.get("prompt_version"),
            "entity_role_llm": role,
            "cgu_status": status,
            "typologies": j.get("typologies") or [],
            "damage_brl": float(j.get("damage_brl") or 0.0),
            "literal_quote": j.get("literal_quote") or "",
            "quote_verified": bool(j.get("quote_verified")),
            "confidence": float(j.get("confidence") or 0.0),
            "judge_rationale": j.get("judge_rationale") or "",
            "bracc_aligned_trails": j.get("bracc_aligned_trails") or [],
            "title": j.get("title") or "",
            "audited_unit": j.get("audited_unit") or "",
            "uf": j.get("uf") or "",
            "published_year": j.get("published_year"),
            "published_date": j.get("published_date") or "",
        }
        if role in _CONFIRMED_ROLES and status == "CONFIRMADA":
            dedup_key = (rid, cnpj_j)
            if dedup_key not in seen_confirmed:
                seen_confirmed.add(dedup_key)
                confirmed.append(item)
                all_trails.update(item["bracc_aligned_trails"])
                max_damage = max(max_damage, item["damage_brl"])
        else:
            other_judgments.append(item)

    v53_targets = [
        {
            "report_id": v.get("report_id"),
            "cnpj": v.get("cnpj"),
            "entity_name": v.get("v53_entity_name"),
            "infraction_category": v.get("v53_infraction_category"),
            "evidence_snippet": v.get("v53_evidence_snippet") or "",
            "title": v.get("title") or "",
            "audited_unit": v.get("audited_unit") or "",
            "uf": v.get("uf") or "",
            "published_year": v.get("published_year"),
        }
        for v in (raw_dossier.get("deterministic_v53") or [])
        if v.get("v53_role") == "ALVO_ACHADO"
    ]
    if not best_name and v53_targets:
        best_name = v53_targets[0].get("entity_name")

    if not confirmed and not other_judgments and not v53_targets:
        return None

    return {
        "queried_cnpj": raw_dossier.get("queried_cnpj"),
        "entity_name": best_name,
        "confirmed_targets_count": len(confirmed),
        "total_judgments_count": len(judgments),
        "v53_targets_count": len(v53_targets),
        "max_damage_brl": round(max_damage, 2),
        "bracc_aligned_trails": sorted(all_trails),
        "has_confirmed_cgu_finding": len(confirmed) > 0,
        "confirmed_findings": confirmed[:10],
        "other_judgments": other_judgments[:5],
        "v53_targets": v53_targets[:5],
    }


async def fetch_company_cgu_dossier(
    cnpj: str,
    prompt_version: str | None = None,
) -> dict[str, Any] | None:
    """Consulta o dossiê híbrido do CGU Lakehouse para um CNPJ com cache e fallback silencioso."""
    digits = extract_cnpj_digits(cnpj)
    base_url = (settings.cgu_lakehouse_url or "").strip().rstrip("/")
    if not digits or not base_url:
        return None

    cache_key = f"{digits}:{prompt_version or 'all'}"
    now = time.monotonic()
    cached = _COMPANY_CACHE.get(cache_key)
    if cached and (now - cached[0]) < _CACHE_TTL_S:
        return cached[1]

    url = f"{base_url}/api/v1/llm/company/{digits}"
    if prompt_version:
        url = f"{url}?{urllib.parse.urlencode({'prompt_version': prompt_version})}"
    try:
        status, payload = await asyncio.to_thread(
            _http_get_json_sync, url, float(settings.cgu_lakehouse_timeout_seconds)
        )
        if status != 200:
            _COMPANY_CACHE[cache_key] = (now, None)
            return None
        summary = summarize_cgu_dossier(payload)
        _COMPANY_CACHE[cache_key] = (now, summary)
        return summary
    except Exception as exc:
        logger.debug("CGU Lakehouse indisponível para %s: %s", digits, exc)
        return None


async def fetch_cgu_confirmed_targets(
    *,
    limit: int = 100,
    offset: int = 0,
    uf: str | None = None,
    year: int | None = None,
    prompt_version: str | None = None,
) -> dict[str, Any]:
    """Lista alvos confirmados da CGU no Lakehouse com cache curto e fallback vazio."""
    base_url = (settings.cgu_lakehouse_url or "").strip().rstrip("/")
    if not base_url:
        return {"data": [], "count": 0, "limit": limit, "offset": offset}

    cache_key = (limit, offset, uf, year, prompt_version)
    now = time.monotonic()
    cached = _TARGETS_CACHE.get(cache_key)
    if cached and (now - cached[0]) < _CACHE_TTL_S:
        return cached[1]

    params: dict[str, Any] = {"limit": limit, "offset": offset}
    if uf:
        params["uf"] = uf.upper()
    if year is not None:
        params["year"] = year
    if prompt_version:
        params["prompt_version"] = prompt_version

    url = f"{base_url}/api/v1/llm/targets?{urllib.parse.urlencode(params)}"
    try:
        status, data = await asyncio.to_thread(
            _http_get_json_sync, url, float(settings.cgu_lakehouse_timeout_seconds)
        )
        if status != 200:
            return {"data": [], "count": 0, "limit": limit, "offset": offset}
        _TARGETS_CACHE[cache_key] = (now, data)
        return data
    except Exception as exc:
        logger.debug("Falha ao consultar alvos no CGU Lakehouse: %s", exc)
        return {"data": [], "count": 0, "limit": limit, "offset": offset}
