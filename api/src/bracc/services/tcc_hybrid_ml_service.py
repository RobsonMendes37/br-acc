"""
TCC BR-ACC Audit: Serviço Explicável de Aprendizado em Grafo Híbrido (No-CEIS).

Combina features puramente estruturais, contratuais, licitatórias (ENVIOU_PROPOSTA),
societárias não sancionatórias e topológicas em regressão logística L2 padronizada,
treinada estritamente na partição 2022–2024 e inferida em runtime sem dependências
de numpy/scikit-learn.
"""

from __future__ import annotations

import json
import math
import os
from collections import Counter
from pathlib import Path
from typing import Any

# Pares (chave_feature, rotulo_legivel_pt). ESTRITAMENTE SEM SANÇÕES (No-CEIS) E SEM CGU.
FEATURE_SPECS: tuple[tuple[str, str], ...] = (
    ("log_avg_val", "Ticket médio contratual (log)"),
    ("max_org_share", "Concentração de receita no órgão dominante"),
    ("log_n_contracts", "Quantidade de contratos assinados (log)"),
    ("active_years", "Anos distintos de atuação contratual"),
    ("eb_cronologia", "Taxa Bayesiana de cronologia reversa"),
    ("eb_relampago", "Taxa Bayesiana de edital relâmpago"),
    ("eb_fuga", "Taxa Bayesiana de dispensa acima do teto"),
    ("eb_sobrepreco", "Taxa Bayesiana de sobrepreço sobre estimativa"),
    ("eb_aditivo", "Taxa Bayesiana de aditivo excessivo (>25%)"),
    ("has_fracionamento", "Indício de fracionamento de despesas"),
    ("has_vigencia_efemera", "Contrato de alto valor e vigência efêmera"),
    ("log_n_socios", "Tamanho do quadro societário (log)"),
    ("has_pub_partner", "Sócio servidor público ou PEP no QSA"),
    ("has_doacao", "Vínculo com doação eleitoral (TSE)"),
    ("has_cnae_mismatch", "Incompatibilidade CNAE × objeto contratado"),
    ("has_fraude_me_epp", "Desenquadramento de receita ME/EPP"),
    ("has_inapta", "Situação cadastral inapta/baixada em contrato recente"),
    ("clustering_coeff", "Coeficiente de agrupamento (Watts-Strogatz)"),
    ("log_triangles", "Triângulos de co-licitação na rede (log)"),
    ("has_ep", "Presença de propostas em editais (PNCP/Compras)"),
    ("log_n_comp_editais", "Editais competitivos com proposta (log)"),
    ("eb_sb_comp", "Taxa Bayesiana de vencedor único em pregão/concorrência"),
    ("eb_sb_comp_100k", "Taxa Bayesiana de vencedor único (≥ R$ 100 mil)"),
    ("eb_other_canc_comp", "Taxa Bayesiana de certame com lance cancelado"),
    ("eb_ceil_comp", "Taxa Bayesiana de proposta no teto do orçamento"),
    ("eb_max_co_comp", "Taxa Bayesiana de co-vencedor recorrente em editais"),
    ("log_val_propostas", "Volume total em propostas vencedoras (log)"),
)

_FEATURE_LABELS: dict[str, str] = dict(FEATURE_SPECS)

_MODEL_CACHE: dict[str, Any] | None = None
_MODEL_LOADED: bool = False


def clear_hybrid_ml_cache() -> None:
    """Limpa o cache em memória do modelo linear exportado."""
    global _MODEL_CACHE, _MODEL_LOADED
    _MODEL_CACHE = None
    _MODEL_LOADED = False


def _resolve_model_paths() -> list[Path]:
    env_override = os.getenv("BRACC_HYBRID_ML_MODEL_PATH", "").strip()
    candidates: list[Path] = []
    if env_override:
        candidates.append(Path(env_override))
    service_dir = Path(__file__).resolve()
    candidates.extend([
        Path("/app/data/hybrid_ml_model_2022_2024.json"),
        service_dir.parents[3] / "data" / "hybrid_ml_model_2022_2024.json",
        service_dir.parents[4] / "api" / "data" / "hybrid_ml_model_2022_2024.json",
        Path("api/data/hybrid_ml_model_2022_2024.json"),
        Path("data/hybrid_ml_model_2022_2024.json"),
    ])
    return candidates


def load_hybrid_ml_model(model_path: Path | None = None) -> dict[str, Any] | None:
    """Carrega coeficientes padronizados do modelo L2-LogReg treinado em 2022–2024."""
    global _MODEL_CACHE, _MODEL_LOADED
    if model_path is None and _MODEL_LOADED:
        return _MODEL_CACHE

    targets = [model_path] if model_path is not None else _resolve_model_paths()
    for p in targets:
        if p.exists() and p.is_file():
            try:
                data = json.loads(p.read_text(encoding="utf-8"))
                if (
                    isinstance(data, dict)
                    and isinstance(data.get("features"), list)
                    and isinstance(data.get("means"), list)
                    and isinstance(data.get("scales"), list)
                    and isinstance(data.get("weights"), list)
                    and len(data["features"]) == len(data["means"]) == len(data["scales"]) == len(data["weights"])
                ):
                    if model_path is None:
                        _MODEL_CACHE = data
                        _MODEL_LOADED = True
                    return data
            except Exception:
                continue

    if model_path is None:
        _MODEL_LOADED = True
        _MODEL_CACHE = None
    return None


def summarize_bidding_signals(bidding_signals: dict[str, Any] | None) -> dict[str, Any]:
    """Sumariza sinais brutos de ENVIOU_PROPOSTA de forma determinística e reutilizável."""
    bs = bidding_signals or {}
    if "top_co_partners" in bs:
        top_partners = [
            {"cnpj": str(p.get("cnpj") or ""), "editais_juntos": int(p.get("editais_juntos") or 0)}
            for p in (bs.get("top_co_partners") or [])
            if isinstance(p, dict) and p.get("cnpj")
        ]
        max_co_comp = int(bs.get("max_co_comp") or (top_partners[0]["editais_juntos"] if top_partners else 0))
    else:
        co_list = [str(c).strip() for c in (bs.get("co_comp_cnpjs") or []) if str(c).strip()]
        co_counts = Counter(co_list)
        top_partners = [{"cnpj": cnpj, "editais_juntos": cnt} for cnpj, cnt in co_counts.most_common(5)]
        max_co_comp = int(bs.get("max_co_comp") or (top_partners[0]["editais_juntos"] if top_partners else 0))

    return {
        "n_editais": int(bs.get("n_editais_propostas") or 0),
        "n_comp": int(bs.get("n_comp_editais") or 0),
        "n_sb": int(bs.get("n_single_winner_comp") or 0),
        "n_sb100": int(bs.get("n_single_winner_comp_100k") or 0),
        "n_canc": int(bs.get("n_other_cancelled_comp") or 0),
        "n_ceil": int(bs.get("n_ceiling_hug_comp") or 0),
        "total_valor_propostas": float(bs.get("total_valor_propostas") or 0.0),
        "max_co_comp": int(max_co_comp),
        "top_partners": top_partners,
        "single_winner_samples": bs.get("single_winner_samples") or [],
        "other_cancelled_samples": bs.get("other_cancelled_samples") or [],
        "ceiling_hug_samples": bs.get("ceiling_hug_samples") or [],
    }


def extract_structural_feature_vector(
    anomalies: list[Any],
    context_metrics: dict[str, Any] | None = None,
    network_signals: dict[str, Any] | None = None,
    bidding_signals: dict[str, Any] | None = None,
    f_props: dict[str, Any] | None = None,
) -> dict[str, float]:
    """
    Constrói vetor de features estruturais estritamente sem vazamento de sanções (No-CEIS)
    ou rótulos CGU, compartilhado entre treino offline e inferência online.
    """
    ctx = context_metrics or {}
    net = network_signals or {}
    fp = f_props or {}
    bid = summarize_bidding_signals(bidding_signals)

    n_contracts = max(0, int(ctx.get("total_contracts") or 0))
    n_dates = max(0, int(ctx.get("total_contracts_with_dates") or 0))
    n_comp_dates = max(0, int(ctx.get("total_competitive_contracts_with_dates") or 0))
    total_val = max(0.0, float(ctx.get("total_value") or 0.0))
    max_org_share = max(0.0, min(1.0, float(ctx.get("max_org_share") or 0.0)))
    active_years = max(0, int(ctx.get("active_years") or 0))

    avg_val = (total_val / n_contracts) if n_contracts > 0 else 0.0

    counts: dict[str, int] = {}
    dispensa_fuga_count = 0
    for a in anomalies:
        tipo = str(getattr(a, "tipo", "") or (a.get("tipo") if isinstance(a, dict) else ""))
        if not tipo:
            continue
        counts[tipo] = counts.get(tipo, 0) + 1
        if tipo == "FUGA_MODALIDADE":
            det = getattr(a, "detalhes", None) or (a.get("detalhes") if isinstance(a, dict) else {}) or {}
            mod = str(det.get("modalidade") or "").lower()
            if "inexigibilidade" not in mod:
                dispensa_fuga_count += 1

    denom_rel = n_comp_dates if n_comp_dates > 0 else n_dates
    n_sobrepreco = counts.get("SOBREPRECO", 0) + counts.get("outliers_preco_compras", 0)
    n_aditivo = (
        counts.get("ADITIVO_EXCESSIVO", 0)
        + counts.get("estouro_aditivos", 0)
        + counts.get("jogo_planilha_aditivos", 0)
    )

    n_ep = bid["n_editais"]
    n_comp = bid["n_comp"]

    try:
        clu = max(0.0, float(fp.get("clustering_coefficient") or 0.0))
    except (ValueError, TypeError):
        clu = 0.0
    try:
        tri = max(0, int(fp.get("triangles_count") or 0))
    except (ValueError, TypeError):
        tri = 0

    emp_doa = int(net.get("empresa_doacoes_count") or 0)
    par_doa = int(net.get("partner_doacoes_count") or 0)

    return {
        "log_avg_val": math.log1p(avg_val),
        "max_org_share": max_org_share,
        "log_n_contracts": math.log1p(n_contracts),
        "active_years": float(active_years),
        "eb_cronologia": (counts.get("CRONOLOGIA_REVERSA", 0) / (n_dates + 2.0)) if n_dates > 0 else 0.0,
        "eb_relampago": (counts.get("EDITAL_RELAMPAGO", 0) / (denom_rel + 2.0)) if denom_rel > 0 else 0.0,
        "eb_fuga": (dispensa_fuga_count / (n_contracts + 2.0)) if n_contracts > 0 else 0.0,
        "eb_sobrepreco": (n_sobrepreco / (n_contracts + 2.0)) if n_contracts > 0 else 0.0,
        "eb_aditivo": (n_aditivo / (n_contracts + 2.0)) if n_contracts > 0 else 0.0,
        "has_fracionamento": 1.0 if counts.get("FRACIONAMENTO_DESPESA", 0) > 0 else 0.0,
        "has_vigencia_efemera": 1.0 if counts.get("VIGENCIA_EFEMERA_ALTO_VALOR", 0) > 0 else 0.0,
        "log_n_socios": math.log1p(max(0, int(net.get("n_socios") or 0))),
        "has_pub_partner": 1.0 if (counts.get("SOCIO_SERVIDOR_PEP", 0) > 0 or bool(net.get("public_agent_partners"))) else 0.0,
        "has_doacao": 1.0 if (counts.get("DOADOR_ELEITORAL_CONTRATADO", 0) > 0 or emp_doa > 0 or par_doa > 0) else 0.0,
        "has_cnae_mismatch": 1.0 if counts.get("INCOMPATIBILIDADE_CNAE", 0) > 0 else 0.0,
        "has_fraude_me_epp": 1.0 if counts.get("FRAUDE_BENEFICIO_ME_EPP", 0) > 0 else 0.0,
        "has_inapta": 1.0 if counts.get("FORNECEDOR_INAPTO_BAIXADO", 0) > 0 else 0.0,
        "clustering_coeff": clu,
        "log_triangles": math.log1p(tri),
        "has_ep": 1.0 if n_ep > 0 else 0.0,
        "log_n_comp_editais": math.log1p(n_comp),
        "eb_sb_comp": (bid["n_sb"] / (n_comp + 2.0)) if n_comp > 0 else 0.0,
        "eb_sb_comp_100k": (bid["n_sb100"] / (n_comp + 2.0)) if n_comp > 0 else 0.0,
        "eb_other_canc_comp": (bid["n_canc"] / (n_comp + 2.0)) if n_comp > 0 else 0.0,
        "eb_ceil_comp": (bid["n_ceil"] / (n_comp + 2.0)) if n_comp > 0 else 0.0,
        "eb_max_co_comp": (bid["max_co_comp"] / (n_comp + 3.0)) if n_comp > 0 else 0.0,
        "log_val_propostas": math.log1p(max(0.0, bid["total_valor_propostas"])),
    }


def predict_hybrid_ml_risk(
    features: dict[str, float],
    model_path: Path | None = None,
    top_k: int = 5,
) -> tuple[float | None, list[dict[str, Any]]]:
    """Retorna probabilidade escalada (0–100) e top fatores explicativos em log-odds."""
    model = load_hybrid_ml_model(model_path=model_path)
    if not model:
        return None, []

    feat_names = model["features"]
    means = model["means"]
    scales = model["scales"]
    weights = model["weights"]
    intercept = float(model.get("intercept") or 0.0)

    logit = intercept
    contributions: list[dict[str, Any]] = []
    for name, mean, scale, weight in zip(feat_names, means, scales, weights):
        raw_val = float(features.get(name, 0.0))
        denom = float(scale) if abs(float(scale)) > 1e-12 else 1.0
        z = (raw_val - float(mean)) / denom
        contrib = float(weight) * z
        logit += contrib
        if abs(contrib) > 1e-4:
            contributions.append(
                {
                    "feature": name,
                    "label": _FEATURE_LABELS.get(name, name),
                    "valor": round(raw_val, 4),
                    "contribuicao_logit": round(contrib, 4),
                }
            )

    clamped = max(-30.0, min(30.0, logit))
    prob = 1.0 / (1.0 + math.exp(-clamped))
    score_ml = round(prob * 100.0, 1)
    contributions.sort(key=lambda x: abs(x["contribuicao_logit"]), reverse=True)
    return score_ml, contributions[:top_k]


def compute_elkan_prior_calibrated_score(
    score_balanced_100: float,
    n_targets: int,
    n_controls: int,
) -> float:
    """Aplica o ajuste analítico de prevalência de Elkan (2001) para compensar class_weight='balanced'."""
    p = min(1.0 - 1e-9, max(1e-9, float(score_balanced_100) / 100.0))
    if n_targets > 0 and n_controls > 0:
        logit_cal = math.log(p / (1.0 - p)) - math.log(n_controls / n_targets)
        clamped = max(-30.0, min(30.0, logit_cal))
        return round(100.0 / (1.0 + math.exp(-clamped)), 1)
    return round(float(score_balanced_100), 1)


def predict_hybrid_ml_bundle(
    features: dict[str, float],
    model_path: Path | None = None,
    top_k: int = 5,
) -> tuple[float | None, float | None, list[dict[str, Any]]]:
    """Retorna (score_ml_balanceado, score_ml_calibrado_elkan, top_fatores) sem alterar pesos congelados."""
    model = load_hybrid_ml_model(model_path=model_path)
    score_ml, top_factors = predict_hybrid_ml_risk(features, model_path=model_path, top_k=top_k)
    if score_ml is None or not model:
        return None, None, []

    n_targets = int(model.get("train_n_targets") or 0)
    n_controls = int(model.get("train_n_controls") or 0)
    score_cal = compute_elkan_prior_calibrated_score(score_ml, n_targets, n_controls)
    return score_ml, score_cal, top_factors
