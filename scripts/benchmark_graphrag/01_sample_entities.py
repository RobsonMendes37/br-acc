#!/usr/bin/env python3
"""
Passo 1 do Benchmark Quantitativo GraphRAG (BR-ACC).

Extrai amostra estratificada (padrao N=40, seed=42) de fornecedores reais no Neo4j
(e opcionais no Lakehouse CGU), congelando o subgrafo de 2 saltos e o diagnostico
deterministico em JSONL com manifesto SHA-256 para avaliacao reprodutivel.

Modos:
  - Padrao: conecta no Neo4j configurado em br-acc/.env
  - --synthetic-demo: gera amostra sintetica estratificada para validar o pipeline offline
"""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import os
import random
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
API_SRC = REPO_ROOT / "api" / "src"
if str(API_SRC) not in sys.path:
    sys.path.insert(0, str(API_SRC))

from dotenv import load_dotenv  # noqa: E402
from neo4j import AsyncGraphDatabase  # noqa: E402

from bracc.config import settings  # noqa: E402
from bracc.services.cgu_lakehouse_client import fetch_company_cgu_dossier  # noqa: E402
from bracc.services.neo4j_service import execute_query  # noqa: E402
from bracc.services.tcc_ai_audit_service import extract_subgraph_bundle  # noqa: E402
from bracc.services.tcc_diagnostic_service import diagnose_neighborhood  # noqa: E402


def _json_safe(obj: Any) -> Any:
    if obj is None or isinstance(obj, (bool, int, float, str)):
        return obj
    if isinstance(obj, dict):
        return {str(k): _json_safe(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple, set)):
        return [_json_safe(v) for v in obj]
    if hasattr(obj, "isoformat"):
        return obj.isoformat()
    if hasattr(obj, "items"):
        return {str(k): _json_safe(v) for k, v in obj.items()}
    return str(obj)


def _build_synthetic_demo_rows(per_stratum: int = 2) -> list[dict[str, Any]]:
    strata_defs = [
        ("CRITICO_SANCIONADO", "CRITICO", True, True, 85.0),
        ("ALVO_CGU_NO_GRAFO", "ALTO", False, True, 68.0),
        ("ALTO_MEDIO_ESTRUTURAL", "MEDIO", False, False, 42.0),
        ("CONTROLE_BAIXO_RISCO", "BAIXO", False, False, 5.0),
    ]
    rows: list[dict[str, Any]] = []
    seq = 1
    for stratum, tier, has_sanc, has_cgu, score_v3 in strata_defs:
        for idx in range(1, per_stratum + 1):
            cnpj = f"{10 + seq:02d}3456780001{10 + seq:02d}"
            nome = f"EMPRESA DEMO {stratum[:6]} {idx} LTDA"
            records: list[dict[str, Any]] = [
                {
                    "center_id": f"4:demo:{seq}",
                    "center_labels": ["Fornecedor"],
                    "center_props": {
                        "cnpj": cnpj,
                        "nome": nome,
                        "capital_social": 100000.0 * idx,
                        "cnae_principal": "4120400",
                        "data_abertura": "2020-05-10",
                        "situacao_cadastral": "ATIVA",
                        "uf": "CE",
                    },
                    "network_signals": {
                        "n_socios": 1,
                        "socios": [
                            {
                                "id": f"4:pers:{seq}",
                                "nome": f"SOCIO DEMO {seq}",
                                "cpf_mascarado": "***.456.789-**",
                                "doc_key": f"SOCIO DEMO {seq}_456789",
                            }
                        ],
                        "public_agent_partners": [],
                        "shared_sanctioned_firms": [],
                        "empresa_doacoes_count": 0,
                        "partner_doacoes_count": 0,
                        "emendas_count": 0,
                        "emendas_valor": 0.0,
                    },
                    "bidding_signals": {
                        "n_editais_propostas": 4 if tier != "BAIXO" else 2,
                        "n_comp_editais": 3 if tier != "BAIXO" else 2,
                        "n_single_winner_comp": 2 if tier in ("CRITICO", "ALTO") else 0,
                        "n_other_cancelled_comp": 1 if tier == "MEDIO" else 0,
                        "n_ceiling_hug_comp": 1 if tier != "BAIXO" else 0,
                        "max_co_comp": 2 if tier in ("CRITICO", "ALTO") else 0,
                    },
                    "c_id": f"4:ctr:{seq}",
                    "c_props": {
                        "id": f"CTR-DEMO-{seq:03d}/2024",
                        "numero": f"{seq:03d}/2024",
                        "valor_final": 450000.0 * idx if tier != "BAIXO" else 28000.0,
                        "data_assinatura": "2024-04-15",
                        "orgao_nome": "Prefeitura Municipal de Demo",
                        "orgao_cnpj": "07598634000137",
                        "objeto": "Prestação de serviços técnicos e engenharia",
                    },
                    "f_id": f"4:demo:{seq}",
                    "f_props": {"cnpj": cnpj, "nome": nome},
                    "e_id": f"4:ed:{seq}",
                    "e_props": {
                        "id": f"ED-DEMO-{seq:03d}/2024",
                        "modalidade": "Pregão Eletrônico",
                        "data_publicacao": "2024-04-20" if stratum == "ALTO_MEDIO_ESTRUTURAL" else "2024-03-01",
                        "valor_estimado": 300000.0 * idx if tier != "BAIXO" else 30000.0,
                    },
                    "sancoes": (
                        [
                            {
                                "id": f"4:sanc:{seq}",
                                "id_sancao": f"CEIS-DEMO-{seq}",
                                "origem": "CEIS",
                                "tipo": "Impedimento de Licitar",
                                "orgao_sancionador": "CGU",
                                "data_inicio": "2023-10-01",
                                "data_fim": "2025-10-01",
                            }
                        ]
                        if has_sanc
                        else []
                    ),
                }
            ]
            diag = diagnose_neighborhood(records)
            if score_v3 > diag.score_ponderado:
                diag.score_ponderado = score_v3
            ctx: dict[str, Any] = {}
            if has_cgu:
                ctx["cgu_lakehouse"] = {
                    "has_confirmed_cgu_finding": True,
                    "confirmed_targets_count": 1,
                    "confirmed_findings": [
                        {
                            "report_id": 900000 + seq,
                            "typologies": ["DIRECIONAMENTO_EDITAL"],
                            "entity_role_llm": "ALVO_ACHADO",
                            "uf": "CE",
                            "published_year": 2024,
                            "audited_unit": "Municipio Demo",
                            "damage_brl": 120000.0,
                            "quote_verified": True,
                            "literal_quote": f"A empresa {nome} apresentou proposta vencedora em certame com restricao a competitividade.",
                        }
                    ],
                }
                diag.cgu_lakehouse = ctx["cgu_lakehouse"]

            bundle = extract_subgraph_bundle(diag, records, context=ctx)
            rows.append({
                "sample_id": f"SMP-{seq:03d}",
                "stratum": stratum,
                "entity_id": cnpj,
                "cnpj": cnpj,
                "target_name": nome,
                "diagnostic": _json_safe(diag.model_dump()),
                "records": _json_safe(records),
                "context": _json_safe(ctx),
                "contexto_subgrafo": _json_safe(bundle["contexto_subgrafo"]),
            })
            seq += 1
    return rows


async def _sample_from_neo4j(per_stratum: int, seed: int) -> list[dict[str, Any]]:
    rng = random.Random(seed)
    uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    user = os.getenv("NEO4J_USER", "neo4j")
    password = os.getenv("NEO4J_PASSWORD", "changeme")
    pool_limit = max(per_stratum * 6, 40)

    driver = AsyncGraphDatabase.driver(uri, auth=(user, password))
    selected: list[dict[str, Any]] = []
    used_cnpjs: set[str] = set()

    queries = {
        "CRITICO_SANCIONADO": """
            MATCH (f:Fornecedor)-[:POSSUI_SANCAO|POSSUI_SANCAO_CNEP|POSSUI_SANCAO_CEPIM]->(s)
            MATCH (f)-[:ASSINOU]->(c:Contrato)
            WHERE f.cnpj IS NOT NULL AND size(f.cnpj) = 14
              AND NOT f.cnpj STARTS WITH '000000'
              AND coalesce(c.flag_outlier_extremo, false) = false
            WITH f, count(DISTINCT c) AS n_c LIMIT $lim
            RETURN f.cnpj AS cnpj
        """,
        "ALVO_CGU_NO_GRAFO": """
            MATCH (f:Fornecedor)-[:ASSINOU]->(c:Contrato)
            WHERE f.cnpj IS NOT NULL AND size(f.cnpj) = 14
            RETURN f.cnpj AS cnpj LIMIT $lim
        """,
        "ALTO_MEDIO_ESTRUTURAL": """
            MATCH (f:Fornecedor)-[:ASSINOU]->(c:Contrato)-[:GERADO_POR]->(e:Edital)
            WHERE f.cnpj IS NOT NULL AND size(f.cnpj) = 14
              AND NOT f.cnpj STARTS WITH '000000'
              AND f.capital_social IS NOT NULL
              AND NOT (f)-[:POSSUI_SANCAO|POSSUI_SANCAO_CNEP|POSSUI_SANCAO_CEPIM]->()
              AND (
                (c.data_assinatura IS NOT NULL AND e.data_publicacao IS NOT NULL AND c.data_assinatura < e.data_publicacao)
                OR (e.valor_estimado > 0 AND c.valor_final > e.valor_estimado * 1.25)
              )
            WITH DISTINCT f LIMIT 150
            RETURN f.cnpj AS cnpj
        """,
        "CONTROLE_BAIXO_RISCO": """
            MATCH (f:Fornecedor)-[:ASSINOU]->(c:Contrato)
            WHERE f.cnpj IS NOT NULL AND size(f.cnpj) = 14
              AND NOT f.cnpj STARTS WITH '000000'
              AND f.capital_social IS NOT NULL
              AND NOT (f)-[:POSSUI_SANCAO|POSSUI_SANCAO_CNEP|POSSUI_SANCAO_CEPIM]->()
              AND coalesce(c.valor_final, 0.0) > 1000 AND coalesce(c.valor_final, 0.0) < 100000
            WITH DISTINCT f LIMIT 400
            MATCH (f)-[:ASSINOU]->(c2:Contrato)
            WITH f, count(DISTINCT c2) AS nc WHERE nc >= 1 AND nc <= 5
            RETURN f.cnpj AS cnpj
        """,
    }

    try:
        lakehouse_url = os.getenv("CGU_LAKEHOUSE_URL", "http://127.0.0.1:8200").rstrip("/")
        settings.cgu_lakehouse_url = lakehouse_url

        async with driver.session(database=os.getenv("NEO4J_DATABASE", "neo4j")) as session:
            # Tenta buscar alvos reais confirmados no Lakehouse CGU primeiro
            cgu_candidates: list[str] = []
            try:
                import urllib.request

                with urllib.request.urlopen(f"{lakehouse_url}/api/v1/llm/targets?limit=250", timeout=8.0) as resp:
                    if resp.status == 200:
                        payload = json.loads(resp.read().decode("utf-8"))
                        raw_items = payload.get("data") or payload.get("items") or []
                        seen_cand: set[str] = set()
                        for it in raw_items:
                            raw_cnpj = it.get("cnpj") if isinstance(it, dict) else None
                            digits = "".join(ch for ch in str(raw_cnpj or "") if ch.isdigit())
                            if len(digits) == 14 and digits not in seen_cand:
                                seen_cand.add(digits)
                                cgu_candidates.append(digits)
            except Exception as exc:
                print(f"[WARN] Falha ao consultar CGU Lakehouse ({lakehouse_url}): {exc}")
                cgu_candidates = []

            print(f"[INFO] CGU Lakehouse: {len(cgu_candidates)} CNPJs candidatos obtidos de {lakehouse_url}/api/v1/llm/targets")

            async def _fetch_candidate_cnpjs(stratum: str) -> list[str]:
                if stratum == "ALVO_CGU_NO_GRAFO" and cgu_candidates:
                    res = await session.run(
                        "UNWIND $cnpjs AS c MATCH (f:Fornecedor {cnpj: c})-[:ASSINOU]->(:Contrato) RETURN DISTINCT f.cnpj AS cnpj",
                        cnpjs=cgu_candidates,
                    )
                    items = [str(r["cnpj"]) async for r in res if r.get("cnpj")]
                    print(f"[INFO] CGU x Neo4j: {len(items)}/{len(cgu_candidates)} CNPJs CGU encontrados com contratos no Neo4j")
                    rng.shuffle(items)
                    return items
                res = await session.run(queries[stratum], lim=pool_limit)
                items = [str(r["cnpj"]) async for r in res if r.get("cnpj")]
                rng.shuffle(items)
                return items

            seq = 1
            for stratum in ("CRITICO_SANCIONADO", "ALVO_CGU_NO_GRAFO", "ALTO_MEDIO_ESTRUTURAL", "CONTROLE_BAIXO_RISCO"):
                candidates = await _fetch_candidate_cnpjs(stratum)
                taken = 0
                for cnpj in candidates:
                    if taken >= per_stratum:
                        break
                    if cnpj in used_cnpjs:
                        continue
                    recs = await execute_query(session, "tcc_diagnostico_entidade", {"entity_id": cnpj}, timeout=15)
                    dict_recs = [_json_safe(dict(r)) for r in recs]
                    if not dict_recs:
                        continue
                    diag = diagnose_neighborhood(dict_recs)
                    ctx: dict[str, Any] = {}
                    cgu_info = await fetch_company_cgu_dossier(cnpj)
                    if cgu_info:
                        ctx["cgu_lakehouse"] = _json_safe(cgu_info)
                        diag.cgu_lakehouse = ctx["cgu_lakehouse"]
                    if stratum == "ALVO_CGU_NO_GRAFO" and cgu_candidates:
                        if not (cgu_info and cgu_info.get("has_confirmed_cgu_finding")):
                            continue
                    if stratum == "ALTO_MEDIO_ESTRUTURAL":
                        if not (diag.score_risco in ("ALTO", "MEDIO") or len(diag.anomalias) >= 1):
                            continue
                    if stratum == "CONTROLE_BAIXO_RISCO" and (diag.score_risco != "BAIXO" or cgu_info):
                        continue

                    bundle = extract_subgraph_bundle(diag, dict_recs, context=ctx)
                    used_cnpjs.add(cnpj)
                    taken += 1
                    selected.append({
                        "sample_id": f"SMP-{seq:03d}",
                        "stratum": stratum,
                        "entity_id": cnpj,
                        "cnpj": cnpj,
                        "target_name": bundle["cadastro"]["nome"],
                        "diagnostic": _json_safe(diag.model_dump()),
                        "records": dict_recs,
                        "context": ctx,
                        "contexto_subgrafo": _json_safe(bundle["contexto_subgrafo"]),
                    })
                    seq += 1
    finally:
        await driver.close()

    return selected


def main() -> None:
    parser = argparse.ArgumentParser(description="Amostragem estratificada no Neo4j para Benchmark GraphRAG.")
    parser.add_argument("--per-stratum", type=int, default=10, help="Entidades por estrato (default: 10 -> N=40).")
    parser.add_argument("--seed", type=int, default=42, help="Semente aleatória fixa.")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=REPO_ROOT / "data" / "benchmark_graphrag",
        help="Diretório de saída dos arquivos congelados.",
    )
    parser.add_argument("--synthetic-demo", action="store_true", help="Gera amostra sintética local sem Neo4j.")
    args = parser.parse_args()

    load_dotenv(REPO_ROOT / ".env", override=False)
    args.output_dir.mkdir(parents=True, exist_ok=True)

    if args.synthetic_demo:
        rows = _build_synthetic_demo_rows(per_stratum=min(args.per_stratum, 2))
    else:
        rows = asyncio.run(_sample_from_neo4j(per_stratum=args.per_stratum, seed=args.seed))

    out_jsonl = args.output_dir / f"sample_{len(rows)}_subgraphs.jsonl"
    if not args.synthetic_demo and args.per_stratum == 10:
        out_jsonl = args.output_dir / "sample_40_subgraphs.jsonl"

    content = "\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + ("\n" if rows else "")
    out_jsonl.write_text(content, encoding="utf-8")

    sha = hashlib.sha256(content.encode("utf-8")).hexdigest()
    strata_counts: dict[str, int] = {}
    for r in rows:
        strata_counts[r["stratum"]] = strata_counts.get(r["stratum"], 0) + 1

    manifest = {
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "seed": args.seed,
        "synthetic_demo": args.synthetic_demo,
        "total_entities": len(rows),
        "strata_counts": strata_counts,
        "sample_file": str(out_jsonl),
        "sha256": sha,
    }
    manifest_path = args.output_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[OK] {len(rows)} entidades salvas em {out_jsonl} (SHA-256: {sha[:16]}...)")

    # Resumo por estrato
    for st in ("CRITICO_SANCIONADO", "ALVO_CGU_NO_GRAFO", "ALTO_MEDIO_ESTRUTURAL", "CONTROLE_BAIXO_RISCO"):
        st_rows = [r for r in rows if r["stratum"] == st]
        if not st_rows:
            print(f"  - {st}: 0 entidades")
            continue
        n = len(st_rows)
        avg_ctr = sum(r["contexto_subgrafo"].get("total_contratos_no_subgrafo", 0) for r in st_rows) / n
        avg_sanc = sum(len(r["contexto_subgrafo"].get("sancoes") or []) for r in st_rows) / n
        avg_soc = sum(len(r["contexto_subgrafo"].get("socios") or []) for r in st_rows) / n
        avg_tr = sum(r["contexto_subgrafo"].get("total_trilhas", 0) for r in st_rows) / n
        avg_cgu = sum(r["contexto_subgrafo"].get("total_achados_cgu", 0) for r in st_rows) / n
        print(
            f"  - {st}: n={n} | médias: contratos={avg_ctr:.1f}, sanções={avg_sanc:.1f}, "
            f"sócios={avg_soc:.1f}, trilhas={avg_tr:.1f}, cgu={avg_cgu:.1f}"
        )


if __name__ == "__main__":
    main()
