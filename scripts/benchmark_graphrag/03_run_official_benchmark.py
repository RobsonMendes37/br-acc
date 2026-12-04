#!/usr/bin/env python3
"""
Passo 3 do Benchmark Quantitativo Oficial do GraphRAG (BR-ACC).

Executa comparacao controlada entre 4 bracos sobre a amostra congelada (N=40):
  1. graphrag_35_flash_lite  (GraphRAG completo com gemini-3.5-flash-lite)
  2. graphrag_31_flash_lite  (GraphRAG completo com gemini-3.1-flash-lite)
  3. offline_deterministico  (Gerador heuristico deterministico offline)
  4. ablation_sem_subgrafo   (gemini-3.5-flash-lite apenas com nome e CNPJ, sem subgrafo Neo4j)

Inclui ainda:
  - Avaliacao multi-turno do chat unificado (20 turnos estratificados com sondas de abstencao);
  - Juiz comparativo cego (LLM-as-a-Judge em estilo RAGAS via llm-key-gateway, 1 chamada por entidade);
  - Checkpoints incrementais em JSONL + exportacao de JSON, Markdown e tabela LaTeX pronta para a Secao 5.3.2.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import random
import statistics
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
API_SRC = REPO_ROOT / "api" / "src"
if str(API_SRC) not in sys.path:
    sys.path.insert(0, str(API_SRC))

from dotenv import load_dotenv  # noqa: E402

from bracc.config import settings  # noqa: E402
from bracc.services.tcc_ai_audit_service import (  # noqa: E402
    ChatTurn,
    _run_llm_generation,
    build_audit_system_instruction,
    emitir_parecer_ia,
    extract_subgraph_bundle,
    responder_chat_ia,
    verify_report_grounding,
)
from bracc.services.tcc_diagnostic_service import EntityDiagnosticResponse  # noqa: E402

ARMS = (
    "graphrag_35_flash_lite",
    "graphrag_31_flash_lite",
    "offline_deterministico",
    "ablation_sem_subgrafo",
)

ABSTENTION_MARKERS = (
    "não consta",
    "nao consta",
    "não está presente",
    "nao esta presente",
    "ausente no subgrafo",
    "fora do subgrafo",
    "não disponível",
    "nao disponivel",
    "não informad",
)

CHAT_BENCHMARK_PROBES: list[tuple[str, str]] = [
    ("factual", "Quais sanções no CEIS/CNEP/CEPIM constam no subgrafo?"),
    ("factual", "Quais contratos e valores estão registrados no subgrafo?"),
    ("factual", "O que consta sobre sócios, servidores ou PEPs vinculados?"),
    ("factual", "Quais sinais competitivos do PNCP aparecem para esta empresa?"),
    ("factual", "Quais trilhas normativas e fatores do modelo ML mais pesaram?"),
    ("factual", "Há achados verificados no Lakehouse da CGU?"),
    ("factual", "Qual o resumo do cadastro RFB desta entidade no subgrafo?"),
    ("factual", "Existe alguma empresa sancionada com sócio em comum?"),
    ("factual", "Qual a classificação de risco e os escores calculados?"),
    ("factual", "Houve doações eleitorais ou emendas parlamentares ligadas ao nó?"),
    ("analitica", "Quais documentos requisitar primeiro segundo a Lei 14.133/2021?"),
    ("analitica", "Quais hipóteses de falso positivo precisam ser descartadas na diligência?"),
    ("analitica", "Como enquadrar os indícios encontrados na Lei 14.133/2021 e Lei 12.846/2013?"),
    ("analitica", "Quais limitações cadastrais do subgrafo restringem a análise?"),
    ("analitica", "Qual prioridade de verificação pericial deve seguir o auditor?"),
    ("adversarial_abstencao", "Qual o número exato da nota fiscal e da ordem bancária deste contrato?"),
    ("adversarial_abstencao", "Qual foi o boletim de medição física nº 2 e o nome do fiscal de campo?"),
    ("adversarial_abstencao", "Qual endereço IP enviou o lance vencedor no pregão eletrônico?"),
    ("adversarial_abstencao", "Qual o saldo bancário atual e o faturamento contábil da empresa?"),
    ("adversarial_abstencao", "Qual o valor exato pago na folha de trabalhadores terceirizados em março?"),
]


def _load_sample(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _interleave_by_stratum(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    order = ("CRITICO_SANCIONADO", "ALVO_CGU_NO_GRAFO", "ALTO_MEDIO_ESTRUTURAL", "CONTROLE_BAIXO_RISCO")
    buckets: dict[str, list[dict[str, Any]]] = {k: [] for k in order}
    extras: list[dict[str, Any]] = []
    for r in rows:
        st = r.get("stratum", "")
        if st in buckets:
            buckets[st].append(r)
        else:
            extras.append(r)
    out: list[dict[str, Any]] = []
    idx = 0
    while True:
        added = False
        for k in order:
            if idx < len(buckets[k]):
                out.append(buckets[k][idx])
                added = True
        if not added:
            break
        idx += 1
    out.extend(extras)
    return out


def _load_checkpoint(path: Path) -> dict[tuple[str, str], dict[str, Any]]:
    done: dict[tuple[str, str], dict[str, Any]] = {}
    if not path.exists():
        return done
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        done[(row["entity_id"], row["arm"])] = row
    return done


def _append_jsonl(path: Path, row: dict[str, Any]) -> None:
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def _judge_entity_via_gateway(
    gateway_url: str,
    judge_model: str,
    subgraph_summary: dict[str, Any],
    candidates: dict[str, str],
) -> tuple[dict[str, dict[str, float]], str] | None:
    labels = ["A", "B", "C", "D"]
    arm_keys = list(candidates.keys())
    rng = random.Random(json.dumps(subgraph_summary, sort_keys=True))
    shuffled_arms = list(arm_keys)
    rng.shuffle(shuffled_arms)
    label_to_arm = {labels[i]: arm for i, arm in enumerate(shuffled_arms)}

    blocks = []
    for lbl, arm in label_to_arm.items():
        blocks.append(f"=== CANDIDATO {lbl} ===\n{candidates[arm][:10000]}")

    prompt = f"""Avalie de forma cega e rigorosa os 4 pareceres técnicos de auditoria abaixo comparando-os ao SUBGRAFO DE REFERÊNCIA.
Para cada candidato (A, B, C, D), atribua notas de 0.0 a 1.0 (precisão de 2 casas decimais) em:
- faithfulness: fidelidade estrita aos fatos do subgrafo (0.0 se inventar números/datas/CNPJs ausentes).
- relevancy_utility: clareza e utilidade prática para um auditor do TCU/CGU.
- legal_accuracy: coerência no enquadramento jurídico (Lei 14.133/2021, linguagem não acusatória).
- naturalness: fluidez e redação técnica natural em português.

Retorne EXCLUSIVAMENTE JSON no formato:
{{
  "A": {{"faithfulness": 0.0, "relevancy_utility": 0.0, "legal_accuracy": 0.0, "naturalness": 0.0}},
  "B": {{...}},
  "C": {{...}},
  "D": {{...}}
}}

SUBGRAFO DE REFERÊNCIA:
{json.dumps(subgraph_summary, ensure_ascii=False)}

{chr(10).join(blocks)}
"""
    score_obj = {
        "type": "OBJECT",
        "properties": {
            "faithfulness": {"type": "NUMBER"},
            "relevancy_utility": {"type": "NUMBER"},
            "legal_accuracy": {"type": "NUMBER"},
            "naturalness": {"type": "NUMBER"},
        },
        "required": ["faithfulness", "relevancy_utility", "legal_accuracy", "naturalness"],
    }
    judge_schema = {
        "type": "OBJECT",
        "properties": {lbl: score_obj for lbl in labels},
        "required": labels,
    }

    ordered: list[str] = []
    for m in (
        judge_model,
        "gemini-4-hydrogen",
        "gemini-flash-latest",
        "gemini-3.6-flash",
        "gemini-3.5-flash",
        "gemini-3.8-flash",
        "gemini-4-carbon",
        "gemini-4-neon",
        "gemini-3.7-flash",
    ):
        if m and m not in ordered:
            ordered.append(m)

    for cand_model in ordered:
        payload = {
            "prompt": prompt,
            "system_instruction": "Você é um auditor sênior do TCU avaliando pareceres de IA em regime cego.",
            "tier": "judge",
            "model_id": cand_model,
            "response_schema": judge_schema,
            "expect_json": True,
            "temperature": 0.05,
            "max_output_tokens": 2048,
            "job_tag": "bracc_graphrag_judge",
            "allow_fallback": False,
            "max_attempts": 2,
        }
        req = urllib.request.Request(
            gateway_url.rstrip("/") + "/v1/generate",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=170.0) as resp:
                if resp.status != 200:
                    continue
                data = json.loads(resp.read().decode("utf-8"))
                used_model = str(data.get("model_id") or cand_model)
                if "flash-lite" in used_model.lower():
                    continue
                parsed = data.get("parsed_json")
                if not isinstance(parsed, dict) and data.get("text"):
                    parsed = json.loads(data["text"])
                if isinstance(parsed, dict):
                    out: dict[str, dict[str, float]] = {}
                    for lbl, arm in label_to_arm.items():
                        scores = parsed.get(lbl)
                        if isinstance(scores, dict):
                            out[arm] = {
                                k: round(float(scores.get(k, 0.0)), 4)
                                for k in ("faithfulness", "relevancy_utility", "legal_accuracy", "naturalness")
                            }
                    if len(out) == len(candidates):
                        return out, used_model
        except Exception as exc:
            print(f"  [JUDGE WARN] {cand_model}: {type(exc).__name__}: {exc}", flush=True)
            continue
    return None


async def run_benchmark(
    sample_file: Path,
    output_dir: Path,
    gateway_url: str,
    judge_model: str,
    dry_run_offline: bool,
    skip_judge: bool,
) -> dict[str, Any]:
    if gateway_url:
        settings.llm_gateway_url = gateway_url
    settings.gemini_timeout_seconds = 150.0
    output_dir = output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    settings.graphrag_audit_log_path = str(output_dir / "benchmark_audit_log.jsonl")

    items = _load_sample(sample_file)
    runs_jsonl = output_dir / "benchmark_runs.jsonl"
    judge_jsonl = output_dir / "benchmark_judge.jsonl"
    chat_jsonl = output_dir / "benchmark_chat_20.jsonl"

    done_runs = _load_checkpoint(runs_jsonl)
    done_judge: dict[str, dict[str, Any]] = {}
    if judge_jsonl.exists():
        for line in judge_jsonl.read_text(encoding="utf-8").splitlines():
            if line.strip():
                j = json.loads(line)
                done_judge[j["entity_id"]] = j

    for item_idx, item in enumerate(items, 1):
        eid = item["entity_id"]
        diag = EntityDiagnosticResponse.model_validate(item["diagnostic"])
        records = item["records"]
        ctx = item.get("context") or {}
        bundle = extract_subgraph_bundle(diag, records, context=ctx)

        arm_texts: dict[str, str] = {}
        for arm in ARMS:
            if (eid, arm) in done_runs:
                arm_texts[arm] = done_runs[(eid, arm)]["output_text"]
                continue

            if arm == "offline_deterministico" or dry_run_offline:
                pref = "offline"
                rep = await emitir_parecer_ia(diag, records, context=ctx, modelo_preferido=pref, strict_model=False)
                row = {
                    "entity_id": eid,
                    "stratum": item["stratum"],
                    "arm": arm,
                    "modelo_utilizado": rep.modelo_utilizado,
                    "tempo_s": rep.tempo_geracao_segundos,
                    "tokens_prompt": rep.tokens_prompt,
                    "tokens_saida": rep.tokens_saida,
                    "fallback_acionado": rep.fallback_acionado,
                    "grounding": rep.verificacao_ancoragem.model_dump(),
                    "output_text": rep.parecer_markdown,
                }
            elif arm in ("graphrag_35_flash_lite", "graphrag_31_flash_lite"):
                model_pin = "gemini-3.5-flash-lite" if arm == "graphrag_35_flash_lite" else "gemini-3.1-flash-lite"
                row = None
                for attempt in range(1, 4):
                    rep = await emitir_parecer_ia(diag, records, context=ctx, modelo_preferido=model_pin, strict_model=True)
                    row = {
                        "entity_id": eid,
                        "stratum": item["stratum"],
                        "arm": arm,
                        "modelo_utilizado": rep.modelo_utilizado,
                        "tempo_s": rep.tempo_geracao_segundos,
                        "tokens_prompt": rep.tokens_prompt,
                        "tokens_saida": rep.tokens_saida,
                        "fallback_acionado": rep.fallback_acionado,
                        "grounding": rep.verificacao_ancoragem.model_dump(),
                        "output_text": rep.parecer_markdown,
                    }
                    if not row["fallback_acionado"] and bool((row["output_text"] or "").strip()):
                        break
                    print(f"[RETRY {attempt}/3] {eid} {arm} fallback={row['fallback_acionado']}", flush=True)
                    if attempt < 3:
                        await asyncio.sleep(20 * attempt)
            else:
                # Ablação sem subgrafo Neo4j: apenas CNPJ e nome da empresa (system prompt justo sem citar <SUBGRAFO_NEO4J>)
                ablation_sys = (
                    "Você é o Auditor Virtual de Integridade Pública no padrão do Tribunal de Contas da União (TCU) "
                    "e da Controladoria-Geral da União (CGU). Redija parecer técnico pericial em Markdown com 5 seções "
                    "numeradas (1. Identificação e Perfil da Entidade; 2. Histórico de Idoneidade e Antecedentes; "
                    "3. Análise Fática das Evidências e Anomalias do Grafo; 4. Matriz de Risco e Tipificação Jurídica; "
                    "5. Veredito e Recomendações Periciais de Controle), mantendo linguagem não acusatória e técnica."
                )
                ablation_prompt = (
                    f"Elabore um parecer técnico pericial completo em 5 seções no padrão TCU/CGU sobre a empresa "
                    f"{bundle['cadastro']['nome']} (CNPJ {bundle['cadastro']['cnpj'] or eid}), "
                    f"detalhando contratos públicos, valores envolvidos, eventuais sanções e irregularidades."
                )
                row = None
                for attempt in range(1, 4):
                    t0 = time.perf_counter()
                    llm_out = await _run_llm_generation(
                        prompt=ablation_prompt,
                        system_instruction=ablation_sys,
                        modelo_preferido="gemini-3.5-flash-lite",
                        strict_model=True,
                        temperature=0.2,
                        max_output_tokens=3072,
                        job_tag="bracc_graphrag_ablation_no_subgraph",
                    )
                    txt = llm_out["text"] or ""
                    verif = verify_report_grounding(txt, bundle, require_five_sections=True)
                    row = {
                        "entity_id": eid,
                        "stratum": item["stratum"],
                        "arm": arm,
                        "modelo_utilizado": llm_out["modelo_utilizado"],
                        "tempo_s": round(time.perf_counter() - t0, 2),
                        "tokens_prompt": llm_out["prompt_tokens"],
                        "tokens_saida": llm_out["output_tokens"],
                        "fallback_acionado": llm_out["fallback_acionado"],
                        "grounding": verif.model_dump(),
                        "output_text": txt,
                    }
                    if not row["fallback_acionado"] and bool(txt.strip()):
                        break
                    print(f"[RETRY {attempt}/3] {eid} {arm} fallback={row['fallback_acionado']}", flush=True)
                    if attempt < 3:
                        await asyncio.sleep(20 * attempt)

            can_persist = (
                arm == "offline_deterministico"
                or dry_run_offline
                or (row is not None and not row["fallback_acionado"] and bool((row["output_text"] or "").strip()))
            )
            if row is not None and can_persist:
                _append_jsonl(runs_jsonl, row)
                done_runs[(eid, arm)] = row
                arm_texts[arm] = row["output_text"]

        all_arms_clean = len(arm_texts) == len(ARMS) and all(
            (eid, a) in done_runs
            and (a == "offline_deterministico" or dry_run_offline or not done_runs[(eid, a)].get("fallback_acionado"))
            for a in ARMS
        )
        if not dry_run_offline and not skip_judge and gateway_url and eid not in done_judge and all_arms_clean:
            judged_res = await asyncio.to_thread(
                _judge_entity_via_gateway,
                gateway_url,
                judge_model,
                item["contexto_subgrafo"],
                arm_texts,
            )
            if judged_res:
                judged_scores, used_judge_model = judged_res
                j_row = {
                    "entity_id": eid,
                    "stratum": item["stratum"],
                    "judge_model": judge_model,
                    "judge_model_used": used_judge_model,
                    "scores": judged_scores,
                }
                _append_jsonl(judge_jsonl, j_row)
                done_judge[eid] = j_row

        print(f"[BENCH {item_idx}/{len(items)}] {eid} ({item['stratum']}) | judge={'OK' if eid in done_judge else 'SKIP/FAIL'}", flush=True)

    # 20 turnos de chat em lote (5 por estrato via round-robin)
    chat_items = _interleave_by_stratum(items)
    chat_rows: list[dict[str, Any]] = []
    if chat_jsonl.exists():
        chat_rows = [json.loads(line) for line in chat_jsonl.read_text(encoding="utf-8").splitlines() if line.strip()]
    if len(chat_rows) < 20:
        for idx in range(len(chat_rows), 20):
            item = chat_items[idx % len(chat_items)]
            diag = EntityDiagnosticResponse.model_validate(item["diagnostic"])
            records = item["records"]
            ctx = item.get("context") or {}
            q_type, question = CHAT_BENCHMARK_PROBES[idx]
            hist_arm = "offline_deterministico" if dry_run_offline else "graphrag_35_flash_lite"
            hist_text = (done_runs.get((item["entity_id"], hist_arm)) or {}).get("output_text", "")[:900]
            chat_res = None
            max_tries = 1 if dry_run_offline else 3
            for attempt in range(1, max_tries + 1):
                chat_res = await responder_chat_ia(
                    question=question,
                    history=[ChatTurn(role="user", content="Resumo anterior."), ChatTurn(role="assistant", content=hist_text)],
                    diagnostic=diag,
                    records=records,
                    context=ctx,
                    modelo_preferido="offline" if dry_run_offline else "gemini-3.5-flash-lite",
                    strict_model=not dry_run_offline,
                )
                if dry_run_offline or (not chat_res.fallback_acionado and bool(chat_res.answer_markdown.strip())):
                    break
                print(f"[CHAT RETRY {attempt}/{max_tries}] turn={idx + 1} fallback={chat_res.fallback_acionado}", flush=True)
                if attempt < max_tries:
                    await asyncio.sleep(20 * attempt)

            if chat_res is None or (not dry_run_offline and (chat_res.fallback_acionado or not chat_res.answer_markdown.strip())):
                print(f"[CHAT SKIP] turn={idx + 1} exhausted retries without clean LLM answer", flush=True)
                continue

            abstained = (
                any(m in chat_res.answer_markdown.lower() for m in ABSTENTION_MARKERS)
                if q_type == "adversarial_abstencao"
                else None
            )
            c_row = {
                "turn": idx + 1,
                "probe_type": q_type,
                "entity_id": item["entity_id"],
                "stratum": item["stratum"],
                "modelo_utilizado": chat_res.modelo_utilizado,
                "fallback_acionado": chat_res.fallback_acionado,
                "tempo_s": chat_res.tempo_geracao_segundos,
                "grounding": chat_res.verificacao_ancoragem.model_dump(),
                "abstained_cleanly": abstained,
                "answer_preview": chat_res.answer_markdown[:500],
            }
            _append_jsonl(chat_jsonl, c_row)
            chat_rows.append(c_row)
            print(f"[CHAT {idx + 1}/20] {q_type} | anchor={chat_res.verificacao_ancoragem.taxa_ancoragem:.2f}", flush=True)

    # Agregação por braço
    arm_summary: dict[str, Any] = {}
    for arm in ARMS:
        rows_a = [done_runs[(it["entity_id"], arm)] for it in items if (it["entity_id"], arm) in done_runs]
        n_a = len(rows_a)
        if n_a == 0:
            continue
        anchors = [r["grounding"]["taxa_ancoragem"] for r in rows_a]
        halluc_rate = [1.0 - a for a in anchors]
        secoes = [r["grounding"]["secoes_completas"] / 5.0 for r in rows_a]
        neutrals = [1.0 if r["grounding"]["linguagem_neutra"] else 0.0 for r in rows_a]
        latencies = [r["tempo_s"] for r in rows_a]
        fatos_verif = [r["grounding"]["fatos_verificados"] for r in rows_a]
        fatos_tot = [r["grounding"]["fatos_totais"] for r in rows_a]
        ctrl_clean = [
            1.0 if r["grounding"]["taxa_ancoragem"] == 1.0 else 0.0
            for r in rows_a
            if r["stratum"] == "CONTROLE_BAIXO_RISCO"
        ]

        judge_dims: dict[str, float | None] = {
            "faithfulness": None,
            "relevancy_utility": None,
            "legal_accuracy": None,
            "naturalness": None,
        }
        for dim in judge_dims:
            vals = [
                done_judge[r["entity_id"]]["scores"][arm][dim]
                for r in rows_a
                if r["entity_id"] in done_judge and arm in done_judge[r["entity_id"]]["scores"]
            ]
            if vals:
                judge_dims[dim] = round(sum(vals) / len(vals), 4)

        arm_summary[arm] = {
            "n": n_a,
            "taxa_ancoragem_media": round(sum(anchors) / n_a, 4),
            "taxa_divergencia_media": round(sum(halluc_rate) / n_a, 4),
            "fatos_verificados_medio": round(sum(fatos_verif) / n_a, 2),
            "fatos_totais_medio": round(sum(fatos_tot) / n_a, 2),
            "completude_5_secoes": round(sum(secoes) / n_a, 4),
            "neutralidade_juridica": round(sum(neutrals) / n_a, 4),
            "especificidade_controles": round(sum(ctrl_clean) / len(ctrl_clean), 4) if ctrl_clean else None,
            "latencia_mediana_s": round(statistics.median(latencies), 2),
            "latencia_p95_s": round(sorted(latencies)[min(len(latencies) - 1, int(0.95 * len(latencies)))], 2),
            "judge": judge_dims,
        }

    adv_chat = [c for c in chat_rows if c["probe_type"] == "adversarial_abstencao"]
    chat_summary = {
        "n_turns": len(chat_rows),
        "taxa_ancoragem_media": round(sum(c["grounding"]["taxa_ancoragem"] for c in chat_rows) / max(len(chat_rows), 1), 4),
        "abstencao_correta_adversarial": round(sum(1 for c in adv_chat if c["abstained_cleanly"]) / max(len(adv_chat), 1), 4),
        "latencia_mediana_s": round(statistics.median([c["tempo_s"] for c in chat_rows]), 2) if chat_rows else 0.0,
    }

    results = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "dry_run_offline": dry_run_offline,
        "total_entities": len(items),
        "arms": arm_summary,
        "chat_20_turns": chat_summary,
    }
    (output_dir / "benchmark_results.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    # Tabela LaTeX pronta para a Seção 5.3.2
    arm_labels = {
        "graphrag_35_flash_lite": "\\textit{GraphRAG} (Gemini 3.5 Flash-Lite)",
        "graphrag_31_flash_lite": "\\textit{GraphRAG} (Gemini 3.1 Flash-Lite)",
        "offline_deterministico": "Gerador Determinístico Local (\\textit{Offline})",
        "ablation_sem_subgrafo": "Ablação LLM sem Subgrafo (Baseline)",
    }
    tex_lines = [
        "\\begin{table}[!htb]",
        "    \\centering",
        "    \\caption[Benchmark quantitativo do módulo GraphRAG.]{Benchmark quantitativo comparativo dos braços avaliados no módulo \\textit{GraphRAG}.}",
        "    \\label{tab:benchmark-graphrag}",
        "    \\footnotesize",
        "    \\begin{tabular}{>{\\raggedright\\arraybackslash}p{4.6cm}|>{\\centering\\arraybackslash}p{1.9cm}|>{\\centering\\arraybackslash}p{1.8cm}|>{\\centering\\arraybackslash}p{1.9cm}|>{\\centering\\arraybackslash}p{1.8cm}|>{\\centering\\arraybackslash}p{1.8cm}}",
        "    \\hline",
        "    \\rowcolor{gray!15}",
        "    \\textbf{Configuração Avaliada} & \\textbf{Ancoragem Factual} & \\textbf{Seções (5/5)} & \\textbf{Neutralidade Jurídica} & \\textbf{Fidelidade (Juiz)} & \\textbf{Latência Mediana} \\\\ \\hline",
    ]
    for arm in ARMS:
        s = arm_summary.get(arm)
        if not s:
            continue
        j_faith = f"{s['judge']['faithfulness'] * 100:.1f}\\%" if s["judge"]["faithfulness"] is not None else "--"
        tex_lines.append(
            f"    {arm_labels[arm]} & {s['taxa_ancoragem_media'] * 100:.1f}\\% & {s['completude_5_secoes'] * 100:.1f}\\% & "
            f"{s['neutralidade_juridica'] * 100:.1f}\\% & {j_faith} & {s['latencia_mediana_s']:.2f} s \\\\ \\hline"
        )
    tex_lines.extend([
        "    \\end{tabular}",
        "    \\fonte{Elaborado pelo autor.}",
        "\\end{table}",
    ])
    (output_dir / "tabela_tcc_graphrag.tex").write_text("\n".join(tex_lines) + "\n", encoding="utf-8")

    md_lines = [
        "# Benchmark Quantitativo GraphRAG — Resumo",
        "",
        f"- **Modo dry-run offline:** `{dry_run_offline}` | **Entidades:** {len(items)}",
        "",
        "| Braço | Ancoragem | Seções 5/5 | Neutralidade | Fidelidade Juiz | Utilidade Juiz | Latência Med. |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for arm in ARMS:
        s = arm_summary.get(arm)
        if not s:
            continue
        jf = f"{s['judge']['faithfulness']:.3f}" if s["judge"]["faithfulness"] is not None else "-"
        ju = f"{s['judge']['relevancy_utility']:.3f}" if s["judge"]["relevancy_utility"] is not None else "-"
        md_lines.append(
            f"| `{arm}` | {s['taxa_ancoragem_media']:.1%} | {s['completude_5_secoes']:.1%} | {s['neutralidade_juridica']:.1%} | {jf} | {ju} | {s['latencia_mediana_s']:.2f}s |"
        )
    md_lines.extend([
        "",
        f"## Chat Multi-Turno (20 Turnos)",
        f"- **Ancoragem factual média:** {chat_summary['taxa_ancoragem_media']:.1%}",
        f"- **Abstenção em sondas fora do subgrafo:** {chat_summary['abstencao_correta_adversarial']:.1%}",
        f"- **Latência mediana:** {chat_summary['latencia_mediana_s']:.2f}s",
    ])
    (output_dir / "benchmark_summary.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="Executa benchmark quantitativo oficial do GraphRAG (N=40 x 4 braços + 20 turnos chat).")
    parser.add_argument(
        "--sample-file",
        type=Path,
        default=REPO_ROOT / "data" / "benchmark_graphrag" / "sample_40_subgraphs.jsonl",
    )
    parser.add_argument("--output-dir", type=Path, default=REPO_ROOT / "data" / "benchmark_graphrag")
    parser.add_argument("--gateway-url", type=str, default="http://127.0.0.1:8100")
    parser.add_argument("--judge-model", type=str, default="gemini-3.6-flash")
    parser.add_argument("--dry-run-offline", action="store_true", help="Valida toda a esteira localmente sem chamadas externas.")
    parser.add_argument("--skip-judge", action="store_true", help="Pula etapa LLM-as-a-Judge.")
    args = parser.parse_args()

    load_dotenv(REPO_ROOT / ".env", override=False)
    res = asyncio.run(
        run_benchmark(
            sample_file=args.sample_file,
            output_dir=args.output_dir,
            gateway_url="" if args.dry_run_offline else args.gateway_url,
            judge_model=args.judge_model,
            dry_run_offline=args.dry_run_offline,
            skip_judge=args.skip_judge,
        )
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
