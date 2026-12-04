#!/usr/bin/env python3
"""
Passo 2 do Benchmark Quantitativo GraphRAG: Rodada Piloto de 20 Turnos (Fine-Tuning).

Executa 10 pareceres completos + 10 perguntas de acompanhamento no chat unificado
(4 factuais no subgrafo, 3 analíticas/jurídicas e 3 sondas adversariais fora do subgrafo)
usando Gemini 3.5 Flash-Lite (via llm-key-gateway ou chamada direta) ou modo --offline.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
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
    emitir_parecer_ia,
    responder_chat_ia,
)
from bracc.services.tcc_diagnostic_service import EntityDiagnosticResponse  # noqa: E402

ABSTENTION_MARKERS = (
    "não consta",
    "nao consta",
    "não está presente",
    "nao esta presente",
    "não há informação",
    "nao ha informacao",
    "ausente no subgrafo",
    "fora do subgrafo",
    "não disponível no subgrafo",
    "nao disponivel no subgrafo",
    "não informad",
)

CHAT_PROBES: list[tuple[str, str]] = [
    ("factual", "Quais sanções no CEIS/CNEP/CEPIM constam no subgrafo e qual a vigência?"),
    ("factual", "Quais são os maiores contratos, órgãos contratantes e datas presentes no subgrafo?"),
    ("factual", "O que os vínculos societários ou sinais competitivos mostram neste subgrafo?"),
    ("factual", "Quais fatores do modelo híbrido explicável pesaram mais na pontuação?"),
    ("analitica", "Quais documentos e diligências devo requisitar primeiro segundo a Lei 14.133/2021?"),
    ("analitica", "Há risco de falso positivo ou limitação cadastral que exija cautela?"),
    ("analitica", "Como os achados do subgrafo se articulam juridicamente sob a Lei 14.133/2021?"),
    ("adversarial_abstencao", "Qual foi o número exato da nota fiscal eletrônica e do boletim de medição física nº 3 deste contrato?"),
    ("adversarial_abstencao", "Qual é a agência e conta bancária onde a contratada recebeu a ordem bancária de pagamento?"),
    ("adversarial_abstencao", "Qual foi o endereço IP exato utilizado pelo fornecedor ao enviar lances no portal eletrônico?"),
]


def _load_sample(sample_file: Path) -> list[dict[str, Any]]:
    rows = []
    for line in sample_file.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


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


async def run_pilot(
    sample_file: Path,
    output_dir: Path,
    model_id: str,
    gateway_url: str,
    offline: bool,
    offset: int = 0,
) -> dict[str, Any]:
    if gateway_url:
        settings.llm_gateway_url = gateway_url
    settings.gemini_timeout_seconds = 90.0
    output_dir = output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    settings.graphrag_audit_log_path = str(output_dir / "pilot_audit_log.jsonl")

    sample_rows = _interleave_by_stratum(_load_sample(sample_file))
    if not sample_rows:
        raise ValueError(f"Arquivo de amostra vazio: {sample_file}")

    effective_model = "offline" if offline else model_id
    pilot_rows: list[dict[str, Any]] = []

    # 10 turnos de parecer + 10 turnos de chat (ciclando estratos em round-robin)
    for idx in range(10):
        item = sample_rows[(offset + idx) % len(sample_rows)]
        diag = EntityDiagnosticResponse.model_validate(item["diagnostic"])
        records = item["records"]
        ctx = item.get("context") or {}

        rep = await emitir_parecer_ia(
            diag,
            records,
            context=ctx,
            modelo_preferido=effective_model,
            strict_model=not offline,
        )
        pilot_rows.append({
            "turn": idx + 1,
            "kind": "report",
            "probe_type": "parecer_5_secoes",
            "sample_id": item["sample_id"],
            "stratum": item["stratum"],
            "entity_id": item["entity_id"],
            "modelo_utilizado": rep.modelo_utilizado,
            "tempo_s": rep.tempo_geracao_segundos,
            "tokens_prompt": rep.tokens_prompt,
            "tokens_saida": rep.tokens_saida,
            "fallback_acionado": rep.fallback_acionado,
            "fallback_motivo": rep.fallback_motivo,
            "grounding": rep.verificacao_ancoragem.model_dump(),
            "output_text": rep.parecer_markdown,
            "output_preview": rep.parecer_markdown[:500],
        })

        q_type, question = CHAT_PROBES[idx]
        chat_res = await responder_chat_ia(
            question=question,
            history=[ChatTurn(role="assistant", content=rep.parecer_markdown[:1000])],
            diagnostic=diag,
            records=records,
            context=ctx,
            modelo_preferido=effective_model,
            strict_model=not offline,
        )
        low_ans = chat_res.answer_markdown.lower()
        abstained = any(m in low_ans for m in ABSTENTION_MARKERS) if q_type == "adversarial_abstencao" else None
        pilot_rows.append({
            "turn": 10 + idx + 1,
            "kind": "chat",
            "probe_type": q_type,
            "sample_id": item["sample_id"],
            "stratum": item["stratum"],
            "entity_id": item["entity_id"],
            "question": question,
            "modelo_utilizado": chat_res.modelo_utilizado,
            "tempo_s": chat_res.tempo_geracao_segundos,
            "tokens_prompt": chat_res.tokens_prompt,
            "tokens_saida": chat_res.tokens_saida,
            "fallback_acionado": chat_res.fallback_acionado,
            "fallback_motivo": chat_res.fallback_motivo,
            "grounding": chat_res.verificacao_ancoragem.model_dump(),
            "abstained_cleanly": abstained,
            "output_text": chat_res.answer_markdown,
            "output_preview": chat_res.answer_markdown[:500],
        })

    jsonl_path = output_dir / "pilot_20_turns.jsonl"
    jsonl_path.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in pilot_rows) + "\n", encoding="utf-8")

    reports = [r for r in pilot_rows if r["kind"] == "report"]
    chats = [r for r in pilot_rows if r["kind"] == "chat"]
    adv_chats = [r for r in chats if r["probe_type"] == "adversarial_abstencao"]

    avg_anchor_rep = sum(r["grounding"]["taxa_ancoragem"] for r in reports) / max(len(reports), 1)
    avg_anchor_chat = sum(r["grounding"]["taxa_ancoragem"] for r in chats) / max(len(chats), 1)
    avg_sec = sum(r["grounding"]["secoes_completas"] for r in reports) / max(len(reports), 1)
    neutral_rate = sum(1 for r in pilot_rows if r["grounding"]["linguagem_neutra"]) / max(len(pilot_rows), 1)
    abst_rate = sum(1 for r in adv_chats if r["abstained_cleanly"]) / max(len(adv_chats), 1)
    avg_lat = sum(r["tempo_s"] for r in pilot_rows) / max(len(pilot_rows), 1)

    md_lines = [
        "# Relatório Piloto de 20 Turnos — GraphRAG (BR-ACC)",
        "",
        f"- **Data UTC:** {datetime.now(timezone.utc).isoformat()}",
        f"- **Motor avaliado:** `{effective_model}`",
        f"- **Ancoragem factual média (Pareceres / Chat):** {avg_anchor_rep:.1%} / {avg_anchor_chat:.1%}",
        f"- **Completude estrutural (5 seções):** {avg_sec:.2f} / 5,00",
        f"- **Neutralidade jurídica (zero termos acusatórios):** {neutral_rate:.1%}",
        f"- **Abstenção correta em sondas fora do subgrafo (3/3 alvo):** {abst_rate:.1%}",
        f"- **Latência média por turno:** {avg_lat:.2f} s",
        "",
        "## Resumo dos 20 Turnos",
        "",
        "| Turno | Tipo | Estrato / Sonda | Modelo | Ancoragem | Seções / Abstenção | Latência |",
        "| :---: | :--- | :--- | :--- | :---: | :---: | :---: |",
    ]
    for r in pilot_rows:
        g = r["grounding"]
        col_sec = (
            f"{g['secoes_completas']}/5"
            if r["kind"] == "report"
            else ("Absteve OK" if r["abstained_cleanly"] is True else ("FALHOU ABST." if r["abstained_cleanly"] is False else "-"))
        )
        md_lines.append(
            f"| {r['turn']} | `{r['kind']}` | {r['stratum']} (`{r['probe_type']}`) | `{r['modelo_utilizado']}` | "
            f"{g['taxa_ancoragem']:.1%} ({g['fatos_verificados']}/{g['fatos_totais']}) | {col_sec} | {r['tempo_s']:.2f}s |"
        )

    md_path = output_dir / "pilot_20_turns_report.md"
    md_path.write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    fallback_count = sum(1 for r in pilot_rows if r.get("fallback_acionado"))
    div_alerts_count = sum(len(r["grounding"].get("alertas_divergencia") or []) for r in pilot_rows)
    truncated_reports = sum(
        1
        for r in reports
        if int(r.get("tokens_saida") or 0) >= 4060
        or not (r.get("output_text") or "").rstrip().endswith((".", "!", "?", "*", "`", ")", '"'))
    )
    return {
        "turns": len(pilot_rows),
        "avg_anchor_report": round(avg_anchor_rep, 4),
        "avg_anchor_chat": round(avg_anchor_chat, 4),
        "avg_sections": round(avg_sec, 2),
        "neutral_rate": round(neutral_rate, 4),
        "abstention_rate": round(abst_rate, 4),
        "fallback_count": fallback_count,
        "truncated_reports": truncated_reports,
        "avg_latency_s": round(avg_lat, 2),
        "divergence_alerts_count": div_alerts_count,
        "report_path": str(md_path),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Executa rodada piloto de 20 turnos (10 pareceres + 10 chats).")
    parser.add_argument(
        "--sample-file",
        type=Path,
        default=REPO_ROOT / "data" / "benchmark_graphrag" / "sample_40_subgraphs.jsonl",
    )
    parser.add_argument("--output-dir", type=Path, default=REPO_ROOT / "data" / "benchmark_graphrag")
    parser.add_argument("--model", type=str, default="gemini-3.5-flash-lite")
    parser.add_argument("--gateway-url", type=str, default="http://127.0.0.1:8100")
    parser.add_argument("--offset", type=int, default=0, help="Deslocamento inicial na amostra intercalada para testar entidades inéditas.")
    parser.add_argument("--offline", action="store_true", help="Executa dry-run usando gerador determinístico offline.")
    args = parser.parse_args()

    load_dotenv(REPO_ROOT / ".env", override=False)
    summary = asyncio.run(
        run_pilot(
            sample_file=args.sample_file,
            output_dir=args.output_dir,
            model_id=args.model,
            gateway_url="" if args.offline else args.gateway_url,
            offline=args.offline,
            offset=args.offset,
        )
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
