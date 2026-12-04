"""
TCC BR-ACC Audit: Serviço Especializado de Diagnóstico de Anomalias, Rede Societária e Explicabilidade.

Implementa a avaliação determinística das trilhas de integridade pública
(Lei 14.133/2021, Lei 8.666/1993, CF/88 Art. 37, CEIS/CNEP/CEPIM e Acórdãos TCU),
sinais societários/cadastrais on-demand (1-2 saltos no grafo) e calibração
estatística v2 anti-viés de volume.
"""

from __future__ import annotations

import datetime
import logging
import math
import re
from typing import Any, Literal

from pydantic import BaseModel, Field

from bracc.services.isencoes_service import is_institutional_exempt
from bracc.services.tcc_hybrid_ml_service import (
    extract_structural_feature_vector,
    predict_hybrid_ml_bundle,
    predict_hybrid_ml_risk,
    summarize_bidding_signals,
)

logger = logging.getLogger(__name__)

TETO_DISPENSA_LEI_14133 = 108040.82  # Referência base Decreto 11.871/2023

_COMPETITIVE_KEYWORDS = ("preg", "concorr", "tomada de pre", "convite")
_NON_COMPETITIVE_KEYWORDS = ("dispensa", "inexigibilidade", "credenciamento")
_CARONA_KEYWORDS = ("ades", "carona")

_BIDDING_TRAILS = {
    "LICITANTE_UNICO_COMPETITIVO",
    "CANCELAMENTO_CONCORRENTE_EDITAL",
    "CO_VENCEDOR_RECORRENTE_COMPETITIVO",
    "PROPOSTA_NO_TETO_COMPETITIVO",
    "licitante_unico_competitivo",
    "cancelamento_concorrente_edital",
    "co_vencedor_recorrente_competitivo",
    "proposta_no_teto_competitivo",
}

_SANCTION_TRAILS = {
    "INIDONEIDADE_CEIS",
    "inidoneidade",
    "SANCAO_HISTORICA_CGU",
    "sancao_cnep",
    "sancao_cepim",
    "emenda_fornecedor_sancionado",
    "ACORDO_LENIENCIA",
    "acordo_leniencia",
}
_PRICE_TRAILS = {
    "SOBREPRECO",
    "ADITIVO_EXCESSIVO",
    "outliers_preco_compras",
    "jogo_planilha_aditivos",
    "estouro_aditivos",
}
_CARTEL_TRAILS = {
    "cartel_comunidades",
    "colusao_cartel_cluster_louvain",
    "conluio_propostas_socios_comuns",
    "cover_bidding",
    "triade_conluio_triangulo_licitatorio",
    "conluio_societario",
    "empresas_espelho",
}
_ELECTORAL_TRAILS = {
    "conflito_interesses_doacao",
    "triangulo_doador_contratado",
    "candidato_contratou_fornecedor_campanha",
    "candidato_socio_contratado",
    "ciclos_financeiros",
}
_DEP_TRAILS = {
    "DEPENDENCIA_MUNICIPAL",
    "concentracao",
    "hiperconcentracao_orgao",
    "concentracao_orgao_fornecedor",
}
_SOCIETARIO_WEIGHTS: dict[str, float] = {
    "CONLUIO_PROPOSTAS_SOCIOS_COMUNS": 28.0,
    "FRAUDE_BENEFICIO_ME_EPP": 26.0,
    "FORNECEDOR_INAPTO_BAIXADO": 24.0,
    "SOCIO_EMPRESA_SANCIONADA": 24.0,
    "INCOMPATIBILIDADE_CNAE": 24.0,
    "SOCIO_SERVIDOR_PEP": 22.0,
    "servidor_federal_socio": 22.0,
    "pep_socio_contratado": 22.0,
    "servidor_punido_socio": 22.0,
    "servidor_contratado_proprio_orgao": 22.0,
    "autoridade_confianca_socia": 22.0,
    "DOADOR_ELEITORAL_CONTRATADO": 18.0,
    "candidato_socio_contratado": 18.0,
    "EMPRESA_BEBE": 14.0,
    "CLUSTER_COLUSAO_GDS": 4.0,
}
_SCORABLE_SNAPSHOT_TRAILS = {
    "inidoneidade",
    "sancao_cnep",
    "sancao_cepim",
    "acordo_leniencia",
    "emenda_fornecedor_sancionado",
    "conluio_propostas_socios_comuns",
    "cover_bidding",
    "conluio_societario",
    "empresas_espelho",
    "servidor_federal_socio",
    "pep_socio_contratado",
    "servidor_punido_socio",
    "servidor_contratado_proprio_orgao",
    "autoridade_confianca_socia",
    "candidato_socio_contratado",
    "conflito_interesses_doacao",
    "triangulo_doador_contratado",
    "candidato_contratou_fornecedor_campanha",
    "ciclos_financeiros",
    "licitante_unico_competitivo",
    "cancelamento_concorrente_edital",
    "co_vencedor_recorrente_competitivo",
    "proposta_no_teto_competitivo",
}
_INFORMATIVE_ONLY_TRAILS = {
    "EMENDA_PARLAMENTAR_ALVO",
    "ENDERECO_COMPARTILHADO",
    "CAPITAL_SOCIAL_IRRISORIO",
    "capital_irrisorio",
}
_ME_EPP_SUFFIX_RE = re.compile(r"(?:\bME\b|\bEPP\b|MICROEMPRESA)$", re.IGNORECASE)
_INAPTA_SITUACOES = {"BAIXADA", "INAPTA", "SUSPENSA", "NULA"}

# Regras CNAE x Objeto espelhando os 6 setores de tcc_incompatibilidade_cnae_objeto.cypher
_CNAE_OBJECT_MISMATCHES: tuple[tuple[tuple[str, ...], tuple[str, ...], tuple[str, ...], str], ...] = (
    (
        ("4751", "6201", "6202", "6203", "6204", "6209", "9511"),
        ("medicamento", "farmac", "material penso", "insumo hospitalar", "merenda", "pavimentacao", "pavimentação"),
        ("software", "tic", "licen", "plataforma", "sistema", "computador", "informática", "informatica", "desenvolvimento"),
        "TI / Informática fornecendo Medicamentos, Merenda ou Obras",
    ),
    (
        ("4120", "4211", "4212", "4213", "4221", "4299"),
        ("merenda", "alimentacao", "alimentação", "refeicao", "refeição", "hortifruti", "medicamento", "software"),
        ("reforma", "obra", "engenharia", "construc", "construç", "pavimenta"),
        "Construção Civil fornecendo Merenda, Medicamentos ou Software",
    ),
    (
        ("7020", "6920", "7311", "8230", "8599"),
        ("pavimentacao", "pavimentação", "asfalto", "drenagem", "medicamento", "combustivel", "combustível"),
        ("curso", "treinamento", "consultoria", "capacita", "evento", "assessoria", "auditoria"),
        "Consultoria/Ensino/Eventos executando Obras, Medicamentos ou Combustível",
    ),
    (
        ("4511", "4520", "4530", "4541", "4731"),
        ("medicamento", "hospitalar", "merenda", "hortifruti", "embarca", "nautic", "náutic", "software"),
        ("veicul", "veícul", "pecas", "peças", "automot", "combustiv", "combustív", "frota", "pneu", "oficina"),
        "Setor Automotivo/Posto contratado para Saúde, Alimentos ou Embarcações",
    ),
    (
        ("4711", "4712", "4721", "5611", "5620"),
        ("pavimentacao", "pavimentação", "asfalto", "engenharia", "software", "tomografo", "equipamento medico"),
        ("aliment", "merenda", "refeic", "refeiç", "genero", "gênero", "coffee"),
        "Comércio Alimentício/Restaurante contratado para Obras, TI ou Alta Complexidade Médica",
    ),
    (
        ("4761", "4781", "4754"),
        ("medicamento", "pavimentacao", "pavimentação", "asfalto", "terraplenagem"),
        ("papelaria", "expediente", "didatic", "didátic", "uniforme", "vestuar", "vestuár", "mobiliar", "mobiliár"),
        "Papelaria/Vestuário/Móveis contratado para Medicamentos ou Engenharia Pesada",
    ),
)


def parse_date(val: Any) -> datetime.date | None:
    """Extrai objeto date de strings ISO, datas parciais ou datetime."""
    if not val:
        return None
    if isinstance(val, datetime.datetime):
        return val.date()
    if isinstance(val, datetime.date):
        return val
    val_str = str(val).strip()
    if len(val_str) >= 10:
        try:
            return datetime.date.fromisoformat(val_str[:10])
        except ValueError:
            pass
    return None


def format_date_br(d: datetime.date | None) -> str:
    """Formata data no padrão brasileiro DD/MM/AAAA."""
    if not d:
        return "N/D"
    return f"{d.day:02d}/{d.month:02d}/{d.year}"


def format_brl(val: float | int | None) -> str:
    """Formata valor monetário no padrão Real Brasileiro."""
    if val is None:
        return "R$ 0,00"
    try:
        val_float = float(val)
        formatted = f"{val_float:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        return f"R$ {formatted}"
    except (ValueError, TypeError):
        return f"R$ {val}"


def _teto_dispensa_por_ano(ano: int | None) -> float:
    """Retorna teto legal de dispensa por valor (Lei 8.666 / Lei 14.133 / Decretos)."""
    if ano is None:
        return TETO_DISPENSA_LEI_14133
    if ano <= 2018:
        return 15000.00
    if ano <= 2020:
        return 33000.00
    if ano == 2021:
        return 100000.00
    if ano == 2022:
        return 108041.15
    if ano == 2023:
        return 114416.65
    if ano == 2024:
        return 119812.02
    if ano == 2025:
        return 125000.00
    return 130000.00


def _is_carona_ou_adesao(c_props: dict[str, Any] | None, e_props: dict[str, Any] | None) -> bool:
    obj = f"{(c_props or {}).get('objeto') or ''} {(e_props or {}).get('objeto') or ''}".lower()
    return any(k in obj for k in _CARONA_KEYWORDS)


def _is_competitive_modality(mod_str: str, allow_empty: bool = False) -> bool:
    low = (mod_str or "").strip().lower()
    if not low:
        return allow_empty
    if any(k in low for k in _NON_COMPETITIVE_KEYWORDS):
        return False
    return any(k in low for k in _COMPETITIVE_KEYWORDS)


def _extract_organ_key_and_label(c_props: dict[str, Any]) -> tuple[str | None, str]:
    raw_cnpj = str(c_props.get("orgao_cnpj") or "").strip()
    raw_nome = str(c_props.get("orgao_nome") or "").strip()
    raw_ug = str(c_props.get("ug_codigo") or "").strip()
    key = raw_cnpj or raw_nome or raw_ug or None
    label = raw_nome or raw_cnpj or raw_ug or "Órgão Público"
    return key, label


class AnomalyItem(BaseModel):
    id: str
    tipo: str
    titulo: str
    gravidade: Literal["CRITICA", "ALTA", "MEDIA"]
    explicacao_fato: str
    fundamentacao_legal: str
    nos_envolvidos: list[str]
    detalhes: dict[str, Any] = Field(default_factory=dict)


class EntityDiagnosticResponse(BaseModel):
    target_id: str
    target_labels: list[str]
    target_name: str
    total_anomalias: int
    score_risco: Literal["CRITICO", "ALTO", "MEDIO", "BAIXO"]
    score_ponderado: float = 0.0
    score_risco_calibrado: Literal["CRITICO", "ALTO", "MEDIO", "BAIXO"] = "BAIXO"
    score_detalhes: dict[str, float] = Field(default_factory=dict)
    score_hibrido_ml: float | None = None
    score_hibrido_ml_calibrado: float | None = None
    score_ensemble: float | None = None
    ml_top_fatores: list[dict[str, Any]] = Field(default_factory=list)
    score_operacional_com_cgu: float | None = None
    cgu_lakehouse: dict[str, Any] | None = None
    anomalias: list[AnomalyItem]
    anomalous_node_ids: list[str]


class BatchDiagnosticItem(BaseModel):
    target_id: str
    total_anomalias: int
    score_risco: Literal["CRITICO", "ALTO", "MEDIO", "BAIXO"]
    score_ponderado: float = 0.0
    score_risco_calibrado: Literal["CRITICO", "ALTO", "MEDIO", "BAIXO"] = "BAIXO"
    tags: list[str]
    anomalias_resumo: list[dict[str, str]]


def check_cronologia_reversa(
    c_id: str | None,
    c_props: dict[str, Any],
    e_id: str | None,
    e_props: dict[str, Any],
    f_id: str | None = None,
) -> AnomalyItem | None:
    """Regra 1: Contrato assinado antes da publicação do edital (exclui inexigibilidade/carona)."""
    if not c_props or not e_props:
        return None

    mod = str(e_props.get("modalidade") or "").strip()
    if "inexigibilidade" in mod.lower() or _is_carona_ou_adesao(c_props, e_props):
        return None

    dt_ass = parse_date(c_props.get("data_assinatura"))
    dt_pub = parse_date(e_props.get("data_publicacao"))
    if not dt_ass or not dt_pub:
        return None

    delta_days = (dt_ass - dt_pub).days
    if delta_days < 0 and delta_days >= -365:
        contrato_id = c_props.get("id") or (c_id.split(":")[-1] if c_id else "N/D")
        involved = [x for x in [c_id, e_id, f_id] if x]
        return AnomalyItem(
            id=f"CRONOLOGIA_REVERSA_{contrato_id}",
            tipo="CRONOLOGIA_REVERSA",
            titulo="Cronologia Reversa (Assinatura Anterior à Publicação)",
            gravidade="CRITICA",
            explicacao_fato=(
                f"O contrato {contrato_id} foi assinado em {format_date_br(dt_ass)}, "
                f"exatamente {abs(delta_days)} dia(s) antes da publicação oficial do edital em {format_date_br(dt_pub)}."
            ),
            fundamentacao_legal=(
                "CF/88 Art. 37, XXI e Lei 14.133/2021 Arts. 54 e 89 (ou Lei 8.666/93 Art. 61): "
                "Nulidade absoluta do instrumento contratual celebrado sem a prévia e obrigatória "
                "publicidade oficial do procedimento licitatório."
            ),
            nos_envolvidos=involved,
            detalhes={
                "data_assinatura": format_date_br(dt_ass),
                "data_publicacao": format_date_br(dt_pub),
                "dias_antecedencia": abs(delta_days),
                "modalidade": mod or "N/D",
                "competitiva": _is_competitive_modality(mod, allow_empty=False),
            },
        )
    return None


def check_edital_relampago(
    c_id: str | None,
    c_props: dict[str, Any],
    e_id: str | None,
    e_props: dict[str, Any],
    f_id: str | None = None,
) -> AnomalyItem | None:
    """Regra 2: Prazo ínfimo (0-3 dias) estritamente em certames competitivos (exclui dispensa/inexig./carona)."""
    if not c_props or not e_props:
        return None

    mod = str(e_props.get("modalidade") or "").strip()
    if not _is_competitive_modality(mod, allow_empty=True) or _is_carona_ou_adesao(c_props, e_props):
        return None

    dt_ass = parse_date(c_props.get("data_assinatura"))
    dt_pub = parse_date(e_props.get("data_publicacao"))
    if not dt_ass or not dt_pub:
        return None

    delta_days = (dt_ass - dt_pub).days
    if 0 <= delta_days <= 3:
        contrato_id = c_props.get("id") or (c_id.split(":")[-1] if c_id else "N/D")
        involved = [x for x in [c_id, e_id, f_id] if x]
        return AnomalyItem(
            id=f"EDITAL_RELAMPAGO_{contrato_id}",
            tipo="EDITAL_RELAMPAGO",
            titulo=f"Edital Relâmpago (Formalizado em {delta_days} dia(s))",
            gravidade="ALTA",
            explicacao_fato=(
                f"O contrato {contrato_id} foi celebrado em apenas {delta_days} dia(s) após a publicação "
                f"do edital ({format_date_br(dt_pub)} a {format_date_br(dt_ass)}), impossibilitando "
                f"o prazo legal de impugnação, recurso e ampla concorrência."
            ),
            fundamentacao_legal=(
                "Lei 14.133/2021 Art. 55, Lei 8.666/93 Art. 21, § 2º e Acórdão TCU nº 2.032/2021-Plenário: "
                "Supressão indevida dos prazos legais mínimos de publicidade e prejuízo à ampla concorrência."
            ),
            nos_envolvidos=involved,
            detalhes={
                "data_assinatura": format_date_br(dt_ass),
                "data_publicacao": format_date_br(dt_pub),
                "dias_prazo": delta_days,
                "modalidade": mod or "N/D",
            },
        )
    return None


def check_sobrepreco(
    c_id: str | None,
    c_props: dict[str, Any],
    e_id: str | None,
    e_props: dict[str, Any],
) -> AnomalyItem | None:
    """Regra 3: Valor final executado excede valor estimado em mais de 25%."""
    if not c_props or not e_props:
        return None

    try:
        val_final = float(c_props.get("valor_final") or 0)
        val_est = float(e_props.get("valor_estimado") or 0)
    except (ValueError, TypeError):
        return None

    if val_est > 0 and val_final > (val_est * 1.25):
        ratio = ((val_final - val_est) / val_est) * 100
        contrato_id = c_props.get("id") or (c_id.split(":")[-1] if c_id else "N/D")
        involved = [x for x in [c_id, e_id] if x]
        return AnomalyItem(
            id=f"SOBREPRECO_{contrato_id}",
            tipo="SOBREPRECO",
            titulo=f"Sobrepreço / Excesso sobre Estimativa (+{ratio:.1f}%)",
            gravidade="CRITICA",
            explicacao_fato=(
                f"O valor contratado de {format_brl(val_final)} superou em +{ratio:.1f}% "
                f"o valor estimado oficial ({format_brl(val_est)}), extrapolando o limite legal de 25%."
            ),
            fundamentacao_legal=(
                "Lei 14.133/2021 Art. 6º, LVI, Arts. 23 e 124 a 130, Lei 8.666/93 Art. 65 §1º e Acórdão TCU nº 2.622/2013-Plenário: "
                "Sobrepreço e limite máximo de 25% para acréscimos contratuais sobre o valor inicial estimado."
            ),
            nos_envolvidos=involved,
            detalhes={
                "valor_final": val_final,
                "valor_estimado": val_est,
                "acrescimo_percentual": round(ratio, 2),
            },
        )
    return None


def check_fuga_modalidade(
    c_id: str | None,
    c_props: dict[str, Any],
    e_id: str | None,
    e_props: dict[str, Any],
    f_props: dict[str, Any] | None = None,
) -> AnomalyItem | None:
    """Regra 4: Dispensa por valor acima do teto legal do exercício (exclui Inexigibilidade e isentas)."""
    if not e_props:
        return None

    modalidade = str(e_props.get("modalidade") or "").lower()
    if "dispensa" not in modalidade or "inexigibilidade" in modalidade:
        return None

    if f_props:
        cnpj = str(f_props.get("cnpj") or "").strip()
        nome = str(f_props.get("nome") or f_props.get("razao_social") or "").strip()
        if is_institutional_exempt(cnpj or None, nome or None):
            return None

    try:
        val_final = float(c_props.get("valor_final") or 0) if c_props else 0.0
        val_est = float(e_props.get("valor_estimado") or 0)
    except (ValueError, TypeError):
        return None

    dt_ref = parse_date((c_props or {}).get("data_assinatura")) or parse_date(e_props.get("data_publicacao"))
    ano = dt_ref.year if dt_ref else None
    teto_vigente = _teto_dispensa_por_ano(ano)

    val_avaliar = val_final if val_final > 0 else val_est
    if val_avaliar > teto_vigente:
        contrato_id = (c_props.get("id") if c_props else None) or (e_props.get("id") if e_props else "N/D")
        involved = [x for x in [c_id, e_id] if x]
        return AnomalyItem(
            id=f"FUGA_MODALIDADE_{contrato_id}",
            tipo="FUGA_MODALIDADE",
            titulo="Fuga de Modalidade / Dispensa Acima do Teto",
            gravidade="ALTA",
            explicacao_fato=(
                f"Contratação por dispensa ({e_props.get('modalidade', 'Dispensa')}) no montante de {format_brl(val_avaliar)}, "
                f"ultrapassando o teto normativo de {format_brl(teto_vigente)}."
            ),
            fundamentacao_legal=(
                "Lei 14.133/2021 Art. 75, I e II c/c Decreto Federal 11.871/2023 (atualizado pelos Decretos 12.343/2024 e 12.807/2025): "
                "Veda o fracionamento de despesa e contratações diretas fora dos limites monetários legais."
            ),
            nos_envolvidos=involved,
            detalhes={
                "modalidade": e_props.get("modalidade"),
                "valor_irregular": val_avaliar,
                "teto_lei": teto_vigente,
                "ano_referencia": ano,
            },
        )
    return None


def check_inidoneidade(
    c_id: str | None,
    c_props: dict[str, Any],
    f_id: str | None,
    f_props: dict[str, Any],
    sancoes: list[dict[str, Any]],
) -> list[AnomalyItem]:
    """Regra 5: Fornecedor contratado durante a vigência de sanção CEIS."""
    anomalies: list[AnomalyItem] = []
    if not c_props or not sancoes:
        return anomalies

    dt_ass = parse_date(c_props.get("data_assinatura"))
    if not dt_ass:
        return anomalies

    contrato_id = c_props.get("id") or (c_id.split(":")[-1] if c_id else "N/D")
    for s in sancoes:
        if not s:
            continue
        origem = str(s.get("origem") or "CEIS").upper()
        if origem not in ("CEIS", ""):
            continue
        dt_ini = parse_date(s.get("data_inicio"))
        dt_fim = parse_date(s.get("data_fim"))
        if dt_ini and dt_ini <= dt_ass and (dt_fim is None or dt_fim >= dt_ass):
            involved = [x for x in [f_id, c_id, s.get("id")] if x]
            tipo_sancao = s.get("tipo") or "Impedimento de Licitar/Contratar"
            anomalies.append(
                AnomalyItem(
                    id=f"INIDONEIDADE_{contrato_id}_{s.get('id_sancao', 'ceis')}",
                    tipo="INIDONEIDADE_CEIS",
                    titulo="Contratação de Fornecedor Impedido / Sancionado (CEIS)",
                    gravidade="CRITICA",
                    explicacao_fato=(
                        f"Fornecedor contratado em {format_date_br(dt_ass)} (Contrato {contrato_id}) "
                        f"enquanto constava com sanção ativa no CEIS/CNEP ('{tipo_sancao}') "
                        f"com vigência de {format_date_br(dt_ini)} a {format_date_br(dt_fim) if dt_fim else 'indeterminada'}."
                    ),
                    fundamentacao_legal=(
                        "Lei 14.133/2021 Art. 156, IV e Lei 12.846/2013 (Lei Anticorrupção): "
                        "Proibição absoluta de contratar com o Poder Público durante a eficácia da sanção punitiva."
                    ),
                    nos_envolvidos=involved,
                    detalhes={
                        "tipo_sancao": tipo_sancao,
                        "data_assinatura": format_date_br(dt_ass),
                        "vigencia_sancao_inicio": format_date_br(dt_ini),
                        "vigencia_sancao_fim": format_date_br(dt_fim) if dt_fim else "Vigente",
                    },
                )
            )
    return anomalies


def check_sancoes_estendidas(
    f_id: str | None,
    f_props: dict[str, Any],
    sancoes: list[dict[str, Any]],
    matched_ceis_ids: set[str],
) -> list[AnomalyItem]:
    """Detecta sanções CNEP/CEPIM/Acordo de Leniência ou CEIS histórico fora da vigência contratual."""
    anomalies: list[AnomalyItem] = []
    if not sancoes:
        return anomalies

    seen_sanc_keys: set[str] = set()
    nome = (f_props or {}).get("nome") or (f_props or {}).get("cnpj") or "Fornecedor"
    for idx, s in enumerate(sancoes):
        if not s:
            continue
        s_node_id = str(s.get("id") or s.get("id_sancao") or idx)
        if s_node_id in matched_ceis_ids:
            continue
        origem = str(s.get("origem") or "CEIS").upper()
        key = f"{origem}_{s_node_id}"
        if key in seen_sanc_keys:
            continue
        seen_sanc_keys.add(key)

        tipo_sancao = s.get("tipo") or f"Apontamento {origem}"
        dt_ini = parse_date(s.get("data_inicio"))
        dt_fim = parse_date(s.get("data_fim"))
        involved = [x for x in [f_id, s.get("id")] if x]

        if origem == "CNEP":
            anom_tipo = "sancao_cnep"
            titulo = "Empresa Sancionada no CNEP (Lei Anticorrupção)"
            gravidade: Literal["CRITICA", "ALTA", "MEDIA"] = "CRITICA"
            legal = "Lei 12.846/2013 Art. 22 (CNEP): Punição por ato lesivo à Administração Pública."
        elif origem == "CEPIM":
            anom_tipo = "sancao_cepim"
            titulo = "Entidade Privada Impedida (CEPIM)"
            gravidade = "ALTA"
            legal = (
                "Lei 13.019/2014 Arts. 39 e 73, Decreto 11.531/2023 Art. 28 e "
                "Portaria Conjunta MGI/MF/CGU nº 33/2023: Impedimento em convênios e parcerias."
            )
        elif origem == "LENIENCIA":
            anom_tipo = "ACORDO_LENIENCIA"
            titulo = "Registro de Acordo de Leniência (CGU)"
            gravidade = "ALTA"
            legal = "Lei 12.846/2013 Art. 16: Admissão de ilícitos em Acordo de Leniência."
        else:
            anom_tipo = "SANCAO_HISTORICA_CGU"
            titulo = "Histórico de Sanção Administrativa no CEIS"
            gravidade = "ALTA"
            legal = "Lei 14.133/2021 Art. 156: Histórico punitivo nos cadastros oficiais da CGU."

        anomalies.append(
            AnomalyItem(
                id=f"SANCAO_{origem}_{s_node_id}",
                tipo=anom_tipo,
                titulo=titulo,
                gravidade=gravidade,
                explicacao_fato=(
                    f"O fornecedor {nome} possui registro em {origem} ('{tipo_sancao}')"
                    + (f" com início em {format_date_br(dt_ini)}" if dt_ini else "")
                    + (f" e término em {format_date_br(dt_fim)}." if dt_fim else ".")
                ),
                fundamentacao_legal=legal,
                nos_envolvidos=involved,
                detalhes={
                    "origem": origem,
                    "tipo_sancao": tipo_sancao,
                    "data_inicio": format_date_br(dt_ini),
                    "data_fim": format_date_br(dt_fim) if dt_fim else "Indeterminada",
                },
            )
        )
    return anomalies


def check_dependencia_municipal(
    f_id: str | None,
    f_props: dict[str, Any],
    contratos: list[tuple[str | None, dict[str, Any]]],
) -> AnomalyItem | None:
    """Regra 6: Concentração real >= 75% de receita e >= 2 contratos (>= R$ 100k) no mesmo órgão comprador."""
    if not f_props or len(contratos) < 2:
        return None

    total_val = 0.0
    by_org_val: dict[str, float] = {}
    by_org_cnt: dict[str, int] = {}
    by_org_cids: dict[str, list[str]] = {}
    by_org_label: dict[str, str] = {}
    any_organ_key = False

    for c_id, c_props in contratos:
        try:
            val = float(c_props.get("valor_final") or 0.0)
        except (ValueError, TypeError):
            val = 0.0
        total_val += val
        org_key, org_lbl = _extract_organ_key_and_label(c_props)
        if org_key is not None:
            any_organ_key = True
        else:
            org_key = "__SINGLE_FALLBACK__"
        by_org_val[org_key] = by_org_val.get(org_key, 0.0) + val
        by_org_cnt[org_key] = by_org_cnt.get(org_key, 0) + 1
        by_org_label.setdefault(org_key, org_lbl)
        if c_id:
            by_org_cids.setdefault(org_key, []).append(c_id)

    if total_val <= 0:
        return None

    dom_key = max(by_org_val, key=lambda k: (by_org_val[k], by_org_cnt.get(k, 0)))
    dom_val = by_org_val[dom_key]
    dom_cnt = by_org_cnt[dom_key]
    dom_share = dom_val / total_val

    if any_organ_key:
        if dom_cnt < 2 or dom_val < 100000.0 or dom_share < 0.75:
            return None
        distinct_orgaos = len([k for k in by_org_val if k != "__SINGLE_FALLBACK__"])
    else:
        if total_val < 100000.0:
            return None
        distinct_orgaos = 1

    pct_str = f"{dom_share * 100:.1f}%"
    dom_label = by_org_label[dom_key]
    dom_cids = by_org_cids.get(dom_key) or [c_id for c_id, _ in contratos if c_id]
    involved_clean = [x for x in ([f_id] + dom_cids[:20]) if x]
    nome = f_props.get("nome") or f_props.get("cnpj") or "Fornecedor"
    return AnomalyItem(
        id=f"DEPENDENCIA_MUNICIPAL_{f_props.get('cnpj', f_id)}",
        tipo="DEPENDENCIA_MUNICIPAL",
        titulo="Dependência Econômica / Concentração em Órgão",
        gravidade="MEDIA",
        explicacao_fato=(
            f"O fornecedor {nome} concentra {pct_str} de sua receita contratada "
            f"({dom_cnt} contratos somando {format_brl(dom_val)} de {format_brl(total_val)}) "
            f"no comprador dominante '{dom_label}'."
        ),
        fundamentacao_legal=(
            "Acórdãos TCU nº 2.622/2015 e nº 80/2020 - Plenário: Indício de dependência orçamentária "
            "concentrada em órgão único e risco de favorecimento reiterado."
        ),
        nos_envolvidos=involved_clean,
        detalhes={
            "total_contratos": dom_cnt,
            "valor_total_acumulado": dom_val,
            "valor_global_fornecedor": total_val,
            "taxa_concentracao": pct_str,
            "proporcao_concentracao": round(dom_share, 4),
            "orgaos_distintos": distinct_orgaos,
            "orgao_dominante": dom_label,
        },
    )


def check_fracionamento_despesa(
    f_id: str | None,
    f_props: dict[str, Any],
    contratos_editais: list[tuple[str | None, dict[str, Any], dict[str, Any]]],
) -> list[AnomalyItem]:
    """Detecta múltiplas dispensas no mesmo órgão e exercício cuja soma ultrapassa o teto legal."""
    anomalies: list[AnomalyItem] = []
    if not f_props:
        return anomalies

    grupos: dict[tuple[str, int], dict[str, Any]] = {}
    for c_id, c_props, e_props in contratos_editais:
        mod = str((e_props or {}).get("modalidade") or "").lower()
        if "dispensa" not in mod or "inexigibilidade" in mod:
            continue
        org_key, org_label = _extract_organ_key_and_label(c_props)
        if not org_key:
            continue
        dt_ref = parse_date(c_props.get("data_assinatura")) or parse_date((e_props or {}).get("data_publicacao"))
        if not dt_ref:
            continue
        try:
            val = float(c_props.get("valor_final") or (e_props or {}).get("valor_estimado") or 0.0)
        except (ValueError, TypeError):
            val = 0.0
        g = grupos.setdefault((org_key, dt_ref.year), {"label": org_label, "cnt": 0, "sum": 0.0, "cids": []})
        g["cnt"] += 1
        g["sum"] += val
        if c_id:
            g["cids"].append(c_id)

    for (org_key, ano), info in grupos.items():
        teto = _teto_dispensa_por_ano(ano)
        if info["cnt"] >= 2 and info["sum"] > teto:
            involved = [x for x in ([f_id] + info["cids"][:10]) if x]
            anomalies.append(
                AnomalyItem(
                    id=f"FRACIONAMENTO_{f_props.get('cnpj', f_id)}_{ano}_{org_key[:16]}",
                    tipo="FRACIONAMENTO_DESPESA",
                    titulo=f"Fracionamento de Despesa em Dispensas ({ano})",
                    gravidade="ALTA",
                    explicacao_fato=(
                        f"Identificadas {info['cnt']} dispensas de licitação no órgão '{info['label']}' "
                        f"no exercício de {ano}, somando {format_brl(info['sum'])} acima do teto anual de {format_brl(teto)}."
                    ),
                    fundamentacao_legal=(
                        "Lei 14.133/2021 Art. 75 §1º (Lei 8.666/93 Art. 23 §5º): "
                        "Vedação ao fracionamento de despesas de mesma natureza para fugir à licitação."
                    ),
                    nos_envolvidos=involved,
                    detalhes={
                        "orgao": info["label"],
                        "ano": ano,
                        "quantidade_dispensas": info["cnt"],
                        "valor_acumulado": round(info["sum"], 2),
                        "teto_anual": teto,
                    },
                )
            )
    return anomalies


def check_aditivo_excessivo(
    c_id: str | None,
    c_props: dict[str, Any],
    f_id: str | None = None,
) -> AnomalyItem | None:
    """Detecta extrapolação > 25% entre valor_inicial e valor_final, filtrando comodato/credenciamento e extremos >10x."""
    if not c_props:
        return None
    obj = str(c_props.get("objeto") or "").lower()
    if "comodato" in obj or "credenciamento" in obj:
        return None
    try:
        val_ini = float(c_props.get("valor_inicial") or 0.0)
        val_fin = float(c_props.get("valor_final") or 0.0)
    except (ValueError, TypeError):
        return None

    if val_ini >= 5000.0 and (val_ini * 1.25) < val_fin <= (val_ini * 10.0):
        pct = ((val_fin - val_ini) / val_ini) * 100.0
        contrato_id = c_props.get("id") or (c_id.split(":")[-1] if c_id else "N/D")
        involved = [x for x in [c_id, f_id] if x]
        return AnomalyItem(
            id=f"ADITIVO_EXCESSIVO_{contrato_id}",
            tipo="ADITIVO_EXCESSIVO",
            titulo=f"Acréscimo Contratual Acima de 25% (+{pct:.1f}%)",
            gravidade="CRITICA",
            explicacao_fato=(
                f"O contrato {contrato_id} saltou de {format_brl(val_ini)} para {format_brl(val_fin)} "
                f"(+{pct:.1f}%), extrapolando o limite legal de aditamento contratual."
            ),
            fundamentacao_legal=(
                "Lei 14.133/2021 Art. 125 e Lei 8.666/93 Art. 65 §1º: "
                "Acrescimos limitados a 25% do valor inicial atualizado do contrato."
            ),
            nos_envolvidos=involved,
            detalhes={
                "valor_inicial": val_ini,
                "valor_final": val_fin,
                "percentual_expansao": round(pct, 2),
            },
        )
    return None


def check_vigencia_efemera_alto_valor(
    c_id: str | None,
    c_props: dict[str, Any],
    f_id: str | None = None,
) -> AnomalyItem | None:
    """Detecta contrato de alto vulto (>= R$ 200k) com prazo de vigência efêmero (<= 30 dias)."""
    if not c_props:
        return None
    try:
        val_fin = float(c_props.get("valor_final") or 0.0)
    except (ValueError, TypeError):
        return None
    if val_fin < 200000.0:
        return None

    dt_ini = parse_date(c_props.get("data_vigencia_inicio"))
    dt_fim = parse_date(c_props.get("data_vigencia_fim"))
    if not dt_ini or not dt_fim:
        return None

    dias = (dt_fim - dt_ini).days
    if 0 <= dias <= 30:
        contrato_id = c_props.get("id") or (c_id.split(":")[-1] if c_id else "N/D")
        involved = [x for x in [c_id, f_id] if x]
        return AnomalyItem(
            id=f"VIGENCIA_EFEMERA_{contrato_id}",
            tipo="VIGENCIA_EFEMERA_ALTO_VALOR",
            titulo=f"Contrato de Alto Valor com Vigência Efêmera ({dias} dias)",
            gravidade="ALTA",
            explicacao_fato=(
                f"Contrato {contrato_id} no valor de {format_brl(val_fin)} possui vigência total "
                f"de apenas {dias} dia(s) ({format_date_br(dt_ini)} a {format_date_br(dt_fim)}), "
                f"padrão compatível com reconhecimento atípico de despesa ou fracionamento urgente."
            ),
            fundamentacao_legal=(
                "Lei 14.133/2021 Arts. 105-106 e Lei 4.320/1964 Arts. 62-63: Exigência de "
                "compatibilidade entre prazo de execução física e desembolso vultoso."
            ),
            nos_envolvidos=involved,
            detalhes={
                "valor_final": val_fin,
                "dias_vigencia": dias,
                "data_vigencia_inicio": format_date_br(dt_ini),
                "data_vigencia_fim": format_date_br(dt_fim),
            },
        )
    return None


def check_fraude_me_epp(
    f_id: str | None,
    f_props: dict[str, Any],
    contratos: list[tuple[str | None, dict[str, Any]]],
) -> AnomalyItem | None:
    """Detecta ME/EPP cujo faturamento contratado público num ano supera R$ 4,8 milhões (LC 123/2006)."""
    if not f_props or not contratos:
        return None
    nome = str(f_props.get("nome") or f_props.get("razao_social") or "").strip()
    if not nome or not _ME_EPP_SUFFIX_RE.search(nome):
        return None

    val_por_ano: dict[int, float] = {}
    cids_por_ano: dict[int, list[str]] = {}
    for c_id, cp in contratos:
        dt_ref = parse_date(cp.get("data_assinatura")) or parse_date(cp.get("data_vigencia_inicio"))
        if not dt_ref:
            continue
        try:
            val = float(cp.get("valor_final") or 0.0)
        except (ValueError, TypeError):
            val = 0.0
        val_por_ano[dt_ref.year] = val_por_ano.get(dt_ref.year, 0.0) + val
        if c_id:
            cids_por_ano.setdefault(dt_ref.year, []).append(c_id)

    anos_acima = [(yr, tot) for yr, tot in val_por_ano.items() if tot > 4_800_000.0]
    if not anos_acima:
        return None

    ano_pico, val_pico = max(anos_acima, key=lambda x: x[1])
    cnpj = str(f_props.get("cnpj") or f_id or "fornecedor")
    involved = [x for x in ([f_id] + cids_por_ano.get(ano_pico, [])[:10]) if x]
    return AnomalyItem(
        id=f"FRAUDE_ME_EPP_{cnpj}",
        tipo="FRAUDE_BENEFICIO_ME_EPP",
        titulo=f"Desenquadramento ME/EPP — Receita Pública > R$ 4,8 Mi ({ano_pico})",
        gravidade="CRITICA",
        explicacao_fato=(
            f"O fornecedor '{nome}' ostenta enquadramento ME/EPP, mas contratou {format_brl(val_pico)} "
            f"em {ano_pico}, extrapolando o teto anual da LC 123/2006 (R$ 4.800.000,00)."
        ),
        fundamentacao_legal=(
            "LC 123/2006 Art. 3º II e Art. 48; Lei 14.133/2021 Art. 4º §2º; Acórdãos TCU nº 1.782/2012 e nº 1.488/2022-Plenário: "
            "Uso indevido de tratamento diferenciado ME/EPP após superação do teto legal de receita."
        ),
        nos_envolvidos=involved,
        detalhes={"ano_pico": ano_pico, "valor_ano_pico": round(val_pico, 2), "teto_lc123": 4800000.0},
    )


def check_situacao_cadastral_inapta(
    f_id: str | None,
    f_props: dict[str, Any],
    contratos: list[tuple[str | None, dict[str, Any]]],
) -> AnomalyItem | None:
    """Detecta empresa contratada em período recente (>= 2023) com situação cadastral RFB baixada/inapta/suspensa."""
    if not f_props or not contratos:
        return None
    sit = str(f_props.get("situacao_cadastral") or "").strip().upper()
    if sit not in _INAPTA_SITUACOES:
        return None

    recent_cids: list[str] = []
    recent_years: list[int] = []
    for c_id, cp in contratos:
        dt_ref = parse_date(cp.get("data_assinatura")) or parse_date(cp.get("data_vigencia_inicio"))
        if dt_ref and dt_ref.year >= 2023:
            recent_years.append(dt_ref.year)
            if c_id:
                recent_cids.append(c_id)
    if not recent_years:
        return None

    cnpj = str(f_props.get("cnpj") or f_id or "fornecedor")
    nome = f_props.get("nome") or f_props.get("razao_social") or cnpj
    return AnomalyItem(
        id=f"FORNECEDOR_INAPTO_{cnpj}",
        tipo="FORNECEDOR_INAPTO_BAIXADO",
        titulo=f"Contratação Recente com Situação RFB '{sit}'",
        gravidade="CRITICA",
        explicacao_fato=(
            f"Fornecedor {nome} figura com situação cadastral '{sit}' na Receita Federal, "
            f"mas celebrou {len(recent_years)} contrato(s) entre {min(recent_years)} e {max(recent_years)}."
        ),
        fundamentacao_legal=(
            "Lei 14.133/2021 Art. 68, I e Acórdão TCU nº 1.793/2011-Plenário: "
            "Impedimento de habilitação jurídica e regularidade fiscal de pessoa jurídica inapta ou baixada."
        ),
        nos_envolvidos=[x for x in ([f_id] + recent_cids[:10]) if x],
        detalhes={"situacao_cadastral": sit, "contratos_recentes": len(recent_years)},
    )


def _check_cnae_mismatch(
    f_id: str | None,
    f_props: dict[str, Any],
    contratos: list[tuple[str | None, dict[str, Any]]],
) -> AnomalyItem | None:
    cnae = str(f_props.get("cnae_principal") or "").strip()
    if not cnae:
        return None
    for prefixes, need_words, excl_words, label in _CNAE_OBJECT_MISMATCHES:
        if not any(cnae.startswith(px) for px in prefixes):
            continue
        for c_id, c_props in contratos:
            obj = str(c_props.get("objeto") or "").lower()
            if any(w in obj for w in need_words) and not any(ex in obj for ex in excl_words):
                return AnomalyItem(
                    id=f"INCOMPATIBILIDADE_CNAE_{f_props.get('cnpj', f_id)}",
                    tipo="INCOMPATIBILIDADE_CNAE",
                    titulo=f"Desvio de Ramo CNAE × Objeto ({label})",
                    gravidade="ALTA",
                    explicacao_fato=(
                        f"Empresa com CNAE principal '{cnae}' contratada para objeto incompatível ('{str(c_props.get('objeto'))[:90]}')."
                    ),
                    fundamentacao_legal=(
                        "Lei 14.133/2021 Arts. 66 e 67 IV e Acórdãos TCU nº 642/2014 e nº 1.203/2011-Plenário: "
                        "Exigência de pertinência entre objeto social/CNAE e objeto licitado."
                    ),
                    nos_envolvidos=[x for x in [f_id, c_id] if x],
                    detalhes={"cnae_principal": cnae, "tipo_desvio": label},
                )
    return None


def check_network_and_cadastral_signals(
    f_id: str | None,
    f_props: dict[str, Any],
    contratos: list[tuple[str | None, dict[str, Any]]],
    network_signals: dict[str, Any],
) -> list[AnomalyItem]:
    """Avalia sinais societários/políticos/cadastrais on-demand a partir do subgrafo 1-2 saltos."""
    anomalies: list[AnomalyItem] = []
    if not f_props:
        return anomalies

    cnpj = str(f_props.get("cnpj") or f_id or "fornecedor")
    total_val = 0.0
    min_dt_ass: datetime.date | None = None
    for _, cp in contratos:
        try:
            total_val += float(cp.get("valor_final") or 0.0)
        except (ValueError, TypeError):
            pass
        da = parse_date(cp.get("data_assinatura"))
        if da and (min_dt_ass is None or da < min_dt_ass):
            min_dt_ass = da

    cobid_cnt = int(network_signals.get("cobid_shared_partner_count") or 0)
    if cobid_cnt >= 1:
        cobid_cnpjs = network_signals.get("cobid_cnpjs") or []
        anomalies.append(
            AnomalyItem(
                id=f"CONLUIO_PROPOSTAS_SOCIOS_{cnpj}",
                tipo="CONLUIO_PROPOSTAS_SOCIOS_COMUNS",
                titulo=f"Co-Licitação com Sócio em Comum ({cobid_cnt} certame(s))",
                gravidade="CRITICA",
                explicacao_fato=(
                    f"Empresas com sócio administrador em comum apresentaram propostas concorrentes no(s) mesmo(s) "
                    f"{cobid_cnt} edital(is) (ex.: {', '.join(cobid_cnpjs[:3])})."
                ),
                fundamentacao_legal="Lei 14.133/2021 Art. 14 IV e Acórdãos TCU nº 1.793/2011 e nº 1.798/2024-Plenário.",
                nos_envolvidos=[x for x in [f_id] if x],
                detalhes={"editais_co_disputados": cobid_cnt, "cnpjs_relacionados": cobid_cnpjs},
            )
        )

    sanc_firms = network_signals.get("shared_sanctioned_firms") or []
    if sanc_firms:
        nomes_ex = ", ".join(str(x.get("nome") or x.get("cnpj")) for x in sanc_firms[:3])
        anomalies.append(
            AnomalyItem(
                id=f"SOCIO_EMPRESA_SANCIONADA_{cnpj}",
                tipo="SOCIO_EMPRESA_SANCIONADA",
                titulo=f"Sócio Comum com Empresa Sancionada ({len(sanc_firms)})",
                gravidade="CRITICA",
                explicacao_fato=f"O quadro societário compartilha sócio com empresa punida no CEIS/CNEP/CEPIM: {nomes_ex}.",
                fundamentacao_legal="Acórdãos TCU nº 495/2013 e nº 1.986/2013-Plenário (Efeito Carona / Blindagem Societária).",
                nos_envolvidos=[x for x in [f_id] if x],
                detalhes={"empresas_sancionadas_ligadas": sanc_firms[:5]},
            )
        )

    pub_partners = network_signals.get("public_agent_partners") or []
    if pub_partners:
        ex = ", ".join(f"{p.get('nome', 'Sócio')} ({p.get('tipo', 'Agente')})" for p in pub_partners[:3])
        anomalies.append(
            AnomalyItem(
                id=f"SOCIO_SERVIDOR_PEP_{cnpj}",
                tipo="SOCIO_SERVIDOR_PEP",
                titulo="Sócio Servidor Público, Punido CEAF ou PEP",
                gravidade="CRITICA",
                explicacao_fato=f"Presença de agente público, servidor punido ou PEP no QSA: {ex}.",
                fundamentacao_legal="Lei 14.133/2021 Art. 9º §1º e Lei 12.813/2013 (Conflito de Interesses).",
                nos_envolvidos=[x for x in [f_id] if x],
                detalhes={"agentes_no_qsa": pub_partners[:5]},
            )
        )

    try:
        cap_soc = float(f_props.get("capital_social")) if f_props.get("capital_social") is not None else None
    except (ValueError, TypeError):
        cap_soc = None
    if cap_soc is not None and 0.0 < cap_soc <= 50000.0 and total_val >= 500000.0 and (total_val / cap_soc) >= 20.0:
        ratio = total_val / cap_soc
        anomalies.append(
            AnomalyItem(
                id=f"CAPITAL_IRRISORIO_{cnpj}",
                tipo="CAPITAL_SOCIAL_IRRISORIO",
                titulo=f"Capital Social Desproporcional ({ratio:.0f}x)",
                gravidade="ALTA",
                explicacao_fato=(
                    f"Capital social registrado de {format_brl(cap_soc)} diante de contratos que somam {format_brl(total_val)} ({ratio:.1f}x)."
                ),
                fundamentacao_legal="Lei 14.133/2021 Art. 69 §4º e Súmula TCU nº 275.",
                nos_envolvidos=[x for x in [f_id] if x],
                detalhes={"capital_social": cap_soc, "total_contratado": total_val, "razao": round(ratio, 1)},
            )
        )

    dt_ab = parse_date(f_props.get("data_abertura"))
    if dt_ab and min_dt_ass and 0 <= (min_dt_ass - dt_ab).days <= 180 and total_val >= 100000.0:
        idade_dias = (min_dt_ass - dt_ab).days
        anomalies.append(
            AnomalyItem(
                id=f"EMPRESA_BEBE_{cnpj}",
                tipo="EMPRESA_BEBE",
                titulo=f"Empresa Recém-Aberta Contratada ({idade_dias} dias)",
                gravidade="ALTA",
                explicacao_fato=(
                    f"Empresa constituída em {format_date_br(dt_ab)} obteve contrato após apenas {idade_dias} dia(s) de existência."
                ),
                fundamentacao_legal="Lei 14.133/2021 Art. 67 e Acórdãos TCU nº 642/2014 e nº 1.831/2014-Plenário.",
                nos_envolvidos=[x for x in [f_id] if x],
                detalhes={"data_abertura": format_date_br(dt_ab), "dias_de_vida": idade_dias},
            )
        )

    cnae_anom = _check_cnae_mismatch(f_id, f_props, contratos)
    if cnae_anom:
        anomalies.append(cnae_anom)

    try:
        clu = float(f_props.get("clustering_coefficient") or 0.0)
        tri = int(f_props.get("triangles_count") or 0)
    except (ValueError, TypeError):
        clu, tri = 0.0, 0
    if clu >= 0.40 and tri >= 10:
        anomalies.append(
            AnomalyItem(
                id=f"CLUSTER_COLUSAO_GDS_{cnpj}",
                tipo="CLUSTER_COLUSAO_GDS",
                titulo=f"Cluster de Colusão em Rede GDS ({tri} triângulos)",
                gravidade="ALTA",
                explicacao_fato=(
                    f"Métrica de grafo pré-computada (GDS) aponta {tri} triângulos licitatórios "
                    f"com coeficiente de clusterização {clu:.2f}, compatível com rede fechada de concorrentes."
                ),
                fundamentacao_legal=(
                    "Art. 337-F do Código Penal e Acórdãos TCU nº 80/2020 e nº 1.798/2024-Plenário: "
                    "Topologia de rede fechada (clique/clusterização elevada) entre licitantes."
                ),
                nos_envolvidos=[x for x in [f_id] if x],
                detalhes={"clustering_coefficient": round(clu, 4), "triangles_count": tri},
            )
        )

    same_addr_cnt = int(network_signals.get("same_address_firms_count") or 0)
    if same_addr_cnt >= 1:
        anomalies.append(
            AnomalyItem(
                id=f"ENDERECO_COMPARTILHADO_{cnpj}",
                tipo="ENDERECO_COMPARTILHADO",
                titulo=f"Endereço Físico Compartilhado ({same_addr_cnt} empresa(s))",
                gravidade="MEDIA",
                explicacao_fato=f"O mesmo logradouro/CEP é compartilhado por {same_addr_cnt} outro(s) CNPJ(s) distinto(s).",
                fundamentacao_legal="Acórdão TCU 1.793/2011-Plenário (Sede compartilhada / empresa de fachada).",
                nos_envolvidos=[x for x in [f_id] if x],
                detalhes={"cnpjs_mesmo_endereco": network_signals.get("same_address_cnpjs") or []},
            )
        )

    emendas_cnt = int(network_signals.get("emendas_count") or 0)
    if emendas_cnt >= 1:
        emendas_val = float(network_signals.get("emendas_valor") or 0.0)
        anomalies.append(
            AnomalyItem(
                id=f"EMENDA_PARLAMENTAR_{cnpj}",
                tipo="EMENDA_PARLAMENTAR_ALVO",
                titulo=f"Destinatária Direta de Emenda Parlamentar ({emendas_cnt}x)",
                gravidade="MEDIA",
                explicacao_fato=(
                    f"Fornecedor vinculado a {emendas_cnt} registro(s) de emenda parlamentar "
                    f"(volume registrado: {format_brl(emendas_val)})."
                ),
                fundamentacao_legal="Rastreabilidade de Emendas Individuais e de Bancada (ADPF 854 / CGU).",
                nos_envolvidos=[x for x in [f_id] if x],
                detalhes={"emendas_count": emendas_cnt, "emendas_valor": emendas_val},
            )
        )

    emp_doa = int(network_signals.get("empresa_doacoes_count") or 0)
    par_doa = int(network_signals.get("partner_doacoes_count") or 0)
    if emp_doa > 0 or (par_doa > 0 and total_val >= 250000.0):
        anomalies.append(
            AnomalyItem(
                id=f"DOADOR_ELEITORAL_{cnpj}",
                tipo="DOADOR_ELEITORAL_CONTRATADO",
                titulo="Vínculo com Doação Eleitoral (TSE)",
                gravidade="MEDIA",
                explicacao_fato=(
                    f"Identificada(s) {emp_doa} doação(ões) pela empresa e {par_doa} por sócio(s) em prestação de contas TSE."
                ),
                fundamentacao_legal="CF/88 Art. 37, Lei 9.504/1997 Art. 73, STF ADI 4.650 e Acórdão TCU nº 80/2020-Plenário (Risco de conflito/retribuição eleitoral).",
                nos_envolvidos=[x for x in [f_id] if x],
                detalhes={"empresa_doacoes": emp_doa, "socio_doacoes": par_doa},
            )
        )

    return anomalies


def check_bidding_signals(
    f_id: str | None,
    f_props: dict[str, Any],
    bidding_signals: dict[str, Any] | None,
) -> list[AnomalyItem]:
    """Avalia as 4 trilhas de competitividade e cartel sobre arestas ENVIOU_PROPOSTA."""
    if not f_props or not bidding_signals:
        return []

    cnpj = str(f_props.get("cnpj") or f_id or "").strip()
    nome = str(f_props.get("nome") or f_props.get("razao_social") or "").strip()
    if is_institutional_exempt(cnpj or None, nome or None):
        return []

    bid = summarize_bidding_signals(bidding_signals)
    n_comp = bid["n_comp"]
    if n_comp <= 0:
        return []

    anomalies: list[AnomalyItem] = []
    entity_key = cnpj or str(f_id or "fornecedor")
    involved = [x for x in [f_id] if x]

    # 1. Vencedor único recorrente em pregões/concorrências (Single Bidding)
    n_sb = bid["n_sb"]
    n_sb100 = bid["n_sb100"]
    sb_raw_rate = n_sb / n_comp
    if n_sb100 >= 1 or (n_sb >= 2 and n_comp >= 2 and sb_raw_rate >= 0.35):
        eb_rate = n_sb / (n_comp + 2.0)
        gravidade: Literal["CRITICA", "ALTA", "MEDIA"] = (
            "CRITICA" if (n_sb100 >= 2 or sb_raw_rate >= 0.50) else "ALTA"
        )
        anomalies.append(
            AnomalyItem(
                id=f"LICITANTE_UNICO_COMP_{entity_key}",
                tipo="LICITANTE_UNICO_COMPETITIVO",
                titulo=f"Vencedor Único em Certames Competitivos ({n_sb}/{n_comp})",
                gravidade=gravidade,
                explicacao_fato=(
                    f"Em {n_sb} de {n_comp} pregões/concorrências analisados (taxa Bayesiana {eb_rate * 100:.1f}%), "
                    f"incluindo {n_sb100} acima de R$ 100 mil, não houve registro de outro participante nas propostas."
                ),
                fundamentacao_legal=(
                    "Arts. 5º e 11, II da Lei 14.133/2021, Acórdãos TCU nº 7.289/2022-1ª Câmara e nº 1.466/2025-Plenário e "
                    "indicador DIGIWHIST CRI (Single Bidding)."
                ),
                nos_envolvidos=involved,
                detalhes={
                    "n_single_winner_comp": n_sb,
                    "n_single_winner_comp_100k": n_sb100,
                    "n_comp_editais": n_comp,
                    "taxa_eb": round(eb_rate, 4),
                    "amostras": bid["single_winner_samples"],
                },
            )
        )

    # 2. Cancelamento/inabilitação de concorrente no mesmo edital competitivo
    n_canc = bid["n_canc"]
    if n_canc >= 1:
        eb_canc = n_canc / (n_comp + 2.0)
        anomalies.append(
            AnomalyItem(
                id=f"CANCELAMENTO_CONCORRENTE_{entity_key}",
                tipo="CANCELAMENTO_CONCORRENTE_EDITAL",
                titulo=f"Cancelamento de Concorrente(s) em Pregão/Concorrência ({n_canc})",
                gravidade="CRITICA" if n_canc >= 3 else "ALTA",
                explicacao_fato=(
                    f"Identificado(s) {n_canc} edital(is) competitivo(s) (taxa Bayesiana {eb_canc * 100:.1f}%) "
                    f"com proposta(s) de concorrente(s) cancelada(s) em certame vencido ou disputado pelo fornecedor."
                ),
                fundamentacao_legal=(
                    "Art. 59 da Lei 14.133/2021, Art. 337-F do Código Penal e Acórdãos TCU nº 754/2015 e nº 1.204/2024-Plenário "
                    "(desclassificação atípica ou afastamento de menor lance)."
                ),
                nos_envolvidos=involved,
                detalhes={
                    "n_other_cancelled_comp": n_canc,
                    "n_comp_editais": n_comp,
                    "taxa_eb": round(eb_canc, 4),
                    "amostras": bid["other_cancelled_samples"],
                },
            )
        )

    # 3. Co-vencedor recorrente em editais competitivos distintos (mesma dupla sem raiz igual)
    max_co = bid["max_co_comp"]
    top_partners = bid["top_partners"]
    if max_co >= 3 and top_partners:
        top_cnpj = top_partners[0]["cnpj"]
        eb_co = max_co / (n_comp + 3.0)
        anomalies.append(
            AnomalyItem(
                id=f"CO_VENCEDOR_RECORRENTE_{entity_key}",
                tipo="CO_VENCEDOR_RECORRENTE_COMPETITIVO",
                titulo=f"Co-Vencedor Recorrente em Pregões/Concorrências ({max_co} editais)",
                gravidade="CRITICA" if max_co >= 5 else "ALTA",
                explicacao_fato=(
                    f"O mesmo CNPJ externo ({top_cnpj}) figurou em itens do mesmo edital competitivo em "
                    f"{max_co} certame(s) (taxa Bayesiana {eb_co * 100:.1f}%), sugerindo divisão de lotes ou rotação."
                ),
                fundamentacao_legal=(
                    "Art. 337-F do Código Penal, Lei 12.529/2011 Art. 36, Acórdãos TCU nº 80/2020 e nº 1.798/2024-Plenário, "
                    "Guia de Combate a Cartéis em Licitações do CADE (2020/2024) e Diretrizes OCDE sobre Bid Rigging (2025)."
                ),
                nos_envolvidos=involved,
                detalhes={
                    "max_co_comp": max_co,
                    "n_comp_editais": n_comp,
                    "taxa_eb": round(eb_co, 4),
                    "parceiros_frequentes": top_partners,
                },
            )
        )

    # 4. Proposta aderente ao teto estimado em pregão/concorrência (98.5% a 102%)
    n_ceil = bid["n_ceil"]
    if n_ceil >= 1:
        eb_ceil = n_ceil / (n_comp + 2.0)
        anomalies.append(
            AnomalyItem(
                id=f"PROPOSTA_TETO_{entity_key}",
                tipo="PROPOSTA_NO_TETO_COMPETITIVO",
                titulo=f"Proposta Aderente ao Teto Estimado em Certame ({n_ceil})",
                gravidade="ALTA",
                explicacao_fato=(
                    f"Detectado(s) {n_ceil} pregão(ões)/concorrência(s) cujo somatório proposto situou-se "
                    f"entre 98,5% e 102% do orçamento estimado oficial (sem desconto efetivo)."
                ),
                fundamentacao_legal=(
                    "Arts. 11, III e 23 da Lei 14.133/2021, Acórdãos TCU nº 2.704/2021 e nº 2.468/2025-Plenário e "
                    "Diretrizes OCDE sobre Bid Rigging (2025)."
                ),
                nos_envolvidos=involved,
                detalhes={
                    "n_ceiling_hug_comp": n_ceil,
                    "n_comp_editais": n_comp,
                    "taxa_eb": round(eb_ceil, 4),
                    "amostras": bid["ceiling_hug_samples"],
                },
            )
        )

    return anomalies


def to_props_dict(val: Any) -> dict[str, Any]:
    """Converte propriedades de nós/registros do Neo4j de forma segura em dicionário."""
    if not val:
        return {}
    if isinstance(val, dict):
        return {k: (v.isoformat() if hasattr(v, "isoformat") else v) for k, v in val.items()}
    if hasattr(val, "items"):
        return dict(val)
    return {}


def compute_weighted_risk_score(
    anomalies: list[AnomalyItem],
    context_metrics: dict[str, Any] | None = None,
) -> tuple[float, Literal["CRITICO", "ALTO", "MEDIO", "BAIXO"], dict[str, float]]:
    """
    Calcula Score Ponderado Composto v3 (0-100) calibrado via Matriz MRC (CGU/TCU)
    e taxas Empirical Bayes (DIGIWHIST CRI) sem viés de volume:
    - Aplica isenção institucional (bancos/estatais/universidades) quando sem sanções.
    - Zera peso de atributos espúrios/viesados de cobertura (EMENDA_PARLAMENTAR_ALVO,
      ENDERECO_COMPARTILHADO, CAPITAL_SOCIAL_IRRISORIO) mantendo-os no dossiê explicativo.
    - Substitui materialidade bruta por ticket médio x concentração (MRC).
    - Isola falhas puramente procedimentais (teto <= 12.0 quando sem lastro substantivo).
    """
    ctx = context_metrics or {}
    n_contracts = int(ctx.get("total_contracts") or 0)
    n_dates = int(ctx.get("total_contracts_with_dates") or 0)
    n_comp_dates = int(ctx.get("total_competitive_contracts_with_dates") or 0)
    total_val = float(ctx.get("total_value") or 0.0)
    max_org_share = float(ctx.get("max_org_share") or 0.0)

    counts: dict[str, int] = {}
    dispensa_fuga_count = 0
    inexig_fuga_count = 0
    max_sobrepreco_pct = 0.0

    for a in anomalies:
        if n_contracts > 0 and a.id.startswith("TRILHA_") and a.tipo not in _SCORABLE_SNAPSHOT_TRAILS:
            continue
        counts[a.tipo] = counts.get(a.tipo, 0) + 1
        det = a.detalhes or {}
        if a.tipo == "FUGA_MODALIDADE":
            mod = str(det.get("modalidade") or "").lower()
            if "inexigibilidade" in mod:
                inexig_fuga_count += 1
            else:
                dispensa_fuga_count += 1
        elif a.tipo in ("SOBREPRECO", "ADITIVO_EXCESSIVO"):
            try:
                pct = float(det.get("acrescimo_percentual") or det.get("percentual_expansao") or 0.0)
                if pct > max_sobrepreco_pct:
                    max_sobrepreco_pct = pct
            except (ValueError, TypeError):
                pass

    active_sanc = sum(
        counts.get(k, 0)
        for k in ("INIDONEIDADE_CEIS", "inidoneidade", "sancao_cnep", "sancao_cepim", "emenda_fornecedor_sancionado")
    )
    hist_sanc = (
        counts.get("SANCAO_HISTORICA_CGU", 0)
        + counts.get("ACORDO_LENIENCIA", 0)
        + counts.get("acordo_leniencia", 0)
    )

    if ctx.get("is_institutional_exempt") and active_sanc == 0 and hist_sanc == 0:
        return 0.0, "BAIXO", {"isencao_institucional": 0.0}

    avg_val = (total_val / n_contracts) if n_contracts > 0 else 0.0
    if not anomalies and not (n_contracts > 0 and avg_val > 25000.0):
        return 0.0, "BAIXO", {}

    score = 0.0
    breakdown: dict[str, float] = {}
    substantive_axes = 0

    # 1. Sanções oficiais
    pts_sanc = 0.0
    if active_sanc > 0:
        base_act = 36.0 if n_contracts > 0 else 40.0
        pts_sanc = min(60.0, base_act + (active_sanc - 1) * 5.0 + (4.0 if hist_sanc > 0 else 0.0))
        substantive_axes += 1
    elif hist_sanc > 0:
        pts_sanc = min(38.0, 24.0 + (hist_sanc - 1) * 5.0)
        substantive_axes += 1
    if pts_sanc:
        score += pts_sanc
        breakdown["sancoes"] = pts_sanc

    # 2. Sinais societários, cadastrais e idoneidade de sócios de alta especificidade
    pts_soc = 0.0
    for k, w in _SOCIETARIO_WEIGHTS.items():
        if counts.get(k, 0) > 0:
            pts_soc += w
            if w >= 14.0:
                substantive_axes += 1
    pts_soc = min(45.0, pts_soc)
    if pts_soc:
        score += pts_soc
        breakdown["societario_cadastral"] = pts_soc

    # 3. Sobrepreço e Aditivos > 25% (normalizados por taxa no contexto de contratos)
    n_sp_all = sum(counts.get(k, 0) for k in _PRICE_TRAILS)
    n_sp_overest = (
        counts.get("SOBREPRECO", 0)
        + counts.get("outliers_preco_compras", 0)
        + counts.get("jogo_planilha_aditivos", 0)
    )
    pts_sp = 0.0
    if n_sp_all > 0:
        if n_contracts > 0:
            if n_sp_overest > 0:
                rate_sp = n_sp_overest / (n_contracts + 2.0)
                pts_sp = min(14.0, round(4.0 + 28.0 * rate_sp, 1))
                substantive_axes += 1
            else:
                rate_adit = n_sp_all / (n_contracts + 2.0)
                pts_sp = min(8.0, round(2.0 + 16.0 * rate_adit, 1))
        else:
            pts_sp = min(45.0, 22.0 + (n_sp_all - 1) * 4.0 + (8.0 if max_sobrepreco_pct >= 50.0 else 0.0))
            substantive_axes += 1
    if pts_sp:
        score += pts_sp
        breakdown["sobrepreco_aditivos"] = pts_sp

    # 4. Cartel / Colusão (snapshots)
    n_cartel = sum(counts.get(k, 0) for k in _CARTEL_TRAILS)
    pts_cartel = min(40.0, 26.0 + (n_cartel - 1) * 7.0) if n_cartel > 0 else 0.0
    if pts_cartel:
        score += pts_cartel
        breakdown["cartel_conluio"] = pts_cartel
        substantive_axes += 1

    # 4b. Competitividade em Licitações (ENVIOU_PROPOSTA) normalizada por taxas Empirical Bayes
    pts_bid = 0.0
    b_ctx = ctx.get("bidding_signals") if isinstance(ctx.get("bidding_signals"), dict) else None
    n_comp_ed = int((b_ctx or {}).get("n_comp_editais") or 0)
    if (counts.get("LICITANTE_UNICO_COMPETITIVO", 0) + counts.get("licitante_unico_competitivo", 0)) > 0:
        if b_ctx and n_comp_ed > 0:
            sb = int(b_ctx.get("n_single_winner_comp") or 0)
            sb100 = int(b_ctx.get("n_single_winner_comp_100k") or 0)
            pts_bid += min(
                18.0,
                round(6.0 + 28.0 * (sb100 / (n_comp_ed + 2.0)) + 10.0 * (sb / (n_comp_ed + 2.0)), 1),
            )
        else:
            pts_bid += 12.0
    if (counts.get("CANCELAMENTO_CONCORRENTE_EDITAL", 0) + counts.get("cancelamento_concorrente_edital", 0)) > 0:
        if b_ctx and n_comp_ed > 0:
            nc = int(b_ctx.get("n_other_cancelled_comp") or 0)
            pts_bid += min(12.0, round(4.0 + 24.0 * (nc / (n_comp_ed + 2.0)), 1))
        else:
            pts_bid += 8.0
    if (counts.get("CO_VENCEDOR_RECORRENTE_COMPETITIVO", 0) + counts.get("co_vencedor_recorrente_competitivo", 0)) > 0:
        if b_ctx and n_comp_ed > 0:
            bs_sum = summarize_bidding_signals(b_ctx)
            pts_bid += min(14.0, round(5.0 + 24.0 * (bs_sum["max_co_comp"] / (n_comp_ed + 3.0)), 1))
        else:
            pts_bid += 10.0
    if (counts.get("PROPOSTA_NO_TETO_COMPETITIVO", 0) + counts.get("proposta_no_teto_competitivo", 0)) > 0:
        if b_ctx and n_comp_ed > 0:
            nce = int(b_ctx.get("n_ceiling_hug_comp") or 0)
            pts_bid += min(10.0, round(4.0 + 20.0 * (nce / (n_comp_ed + 2.0)), 1))
        else:
            pts_bid += 7.0
    pts_bid = min(32.0, round(pts_bid, 1))
    if pts_bid:
        score += pts_bid
        breakdown["competitividade_propostas"] = pts_bid
        if pts_bid >= 6.0:
            substantive_axes += 1

    # 5. Conflito eleitoral / ciclos (snapshots)
    n_elec = sum(counts.get(k, 0) for k in _ELECTORAL_TRAILS)
    pts_elec = min(35.0, 20.0 + (n_elec - 1) * 6.0) if n_elec > 0 else 0.0
    if pts_elec:
        score += pts_elec
        breakdown["conflito_ciclos"] = pts_elec
        substantive_axes += 1

    # 6. Fracionamento de despesa e Vigência efêmera de alto valor
    n_frac = counts.get("FRACIONAMENTO_DESPESA", 0)
    pts_frac = min(24.0, 16.0 + (n_frac - 1) * 4.0) if n_frac > 0 else 0.0
    if pts_frac:
        score += pts_frac
        breakdown["fracionamento"] = pts_frac
        substantive_axes += 1

    n_short = counts.get("VIGENCIA_EFEMERA_ALTO_VALOR", 0)
    pts_short = 0.0
    if n_short > 0:
        if n_contracts > 0:
            pts_short = min(16.0, round(4.0 + 32.0 * (n_short / (n_contracts + 2.0)), 1))
        else:
            pts_short = min(16.0, 10.0 + (n_short - 1) * 3.0)
        score += pts_short
        breakdown["vigencia_efemera"] = pts_short
        substantive_axes += 1

    # 7. Fuga de modalidade (Dispensa apenas, normalizada por taxa)
    pts_fuga = 0.0
    if dispensa_fuga_count > 0:
        if n_contracts > 0:
            rate_fuga = dispensa_fuga_count / (n_contracts + 2.0)
            pts_fuga = min(14.0, round(22.0 * rate_fuga, 1))
        elif dispensa_fuga_count >= 10:
            pts_fuga = 20.0
        elif dispensa_fuga_count >= 3:
            pts_fuga = 12.0
        else:
            pts_fuga = 4.0
    elif inexig_fuga_count >= 5:
        pts_fuga = 5.0
    if pts_fuga:
        score += pts_fuga
        breakdown["fuga_dispensa"] = pts_fuga

    # 8. Concentração em órgão (quando sem contexto MRC direto, ou embutida na MRC quando n_contracts > 0)
    n_dep = sum(counts.get(k, 0) for k in _DEP_TRAILS)
    pts_dep = 6.0 if (n_dep > 0 and n_contracts == 0) else 0.0
    if pts_dep:
        score += pts_dep
        breakdown["concentracao"] = pts_dep

    # 9. Outras trilhas do snapshot (excluindo as puramente informativas)
    covered = (
        _SANCTION_TRAILS
        | _PRICE_TRAILS
        | _CARTEL_TRAILS
        | _BIDDING_TRAILS
        | _ELECTORAL_TRAILS
        | _DEP_TRAILS
        | set(_SOCIETARIO_WEIGHTS.keys())
        | _INFORMATIVE_ONLY_TRAILS
        | {
            "CRONOLOGIA_REVERSA",
            "EDITAL_RELAMPAGO",
            "FUGA_MODALIDADE",
            "FRACIONAMENTO_DESPESA",
            "VIGENCIA_EFEMERA_ALTO_VALOR",
        }
    )
    other_trails = [k for k in counts if k not in covered]
    pts_other = min(24.0, len(other_trails) * 6.0) if other_trails else 0.0
    if pts_other:
        score += pts_other
        breakdown["outras_trilhas"] = pts_other
        substantive_axes += len(other_trails)

    # 10. Trilhas procedimentais (Cronologia / Relâmpago) por taxa Empirical Bayes + teto de isolamento
    n_cron = counts.get("CRONOLOGIA_REVERSA", 0)
    n_rel = counts.get("EDITAL_RELAMPAGO", 0)
    if n_dates > 0:
        pts_cron = min(14.0, round(21.0 * (n_cron / (n_dates + 2.0)), 1)) if n_cron > 0 else 0.0
    else:
        pts_cron = 7.0 if n_cron == 1 else (10.0 if n_cron == 2 else (14.0 if n_cron >= 3 else 0.0))

    denom_rel = n_comp_dates if n_comp_dates > 0 else n_dates
    if denom_rel > 0:
        pts_rel = min(12.0, round(18.0 * (n_rel / (denom_rel + 2.0)), 1)) if n_rel > 0 else 0.0
    else:
        pts_rel = 5.0 if n_rel == 1 else (8.0 if n_rel == 2 else (11.0 if n_rel >= 3 else 0.0))

    has_substantive = bool(
        pts_sanc
        or pts_soc >= 8.0
        or pts_sp
        or pts_cartel
        or pts_bid >= 6.0
        or pts_elec
        or pts_frac
        or pts_short
        or pts_dep
        or pts_other
        or (n_contracts == 0 and pts_fuga >= 10.0)
    )
    if not has_substantive and (pts_cron + pts_rel) > 12.0:
        scale = 12.0 / max(1e-6, pts_cron + pts_rel)
        pts_cron = round(pts_cron * scale, 1)
        pts_rel = round(pts_rel * scale, 1)

    if pts_cron:
        score += pts_cron
        breakdown["cronologia_reversa"] = pts_cron
    if pts_rel:
        score += pts_rel
        breakdown["edital_relampago"] = pts_rel

    # 11. Matriz MRC (Materialidade por ticket médio x Concentração institucional, sem viés de volume)
    if n_contracts > 0 and avg_val > 25000.0:
        log_t = max(0.0, math.log10(avg_val) - 4.4)
        conc_mult = 0.65 + 0.35 * min(1.0, max(0.0, max_org_share))
        pts_mrc = min(14.0, round(log_t * 5.0 * conc_mult, 1))
        if pts_mrc > 0:
            score += pts_mrc
            breakdown["materialidade_mrc"] = pts_mrc

    # 12. Bônus de convergência multi-eixo (exige lastro substantivo real)
    if n_contracts > 0:
        if has_substantive and substantive_axes >= 2:
            score += 10.0
            breakdown["convergencia"] = 10.0
    else:
        substantive_types = len(
            [
                k
                for k in counts
                if k not in ("CRONOLOGIA_REVERSA", "EDITAL_RELAMPAGO", "FUGA_MODALIDADE")
                and k not in _INFORMATIVE_ONLY_TRAILS
            ]
        )
        if has_substantive and substantive_types >= 5:
            score += 14.0
            breakdown["convergencia"] = 14.0
        elif has_substantive and substantive_types >= 3:
            score += 8.0
            breakdown["convergencia"] = 8.0

    score = min(100.0, round(score, 1))
    tier: Literal["CRITICO", "ALTO", "MEDIO", "BAIXO"]
    if score >= 55.0:
        tier = "CRITICO"
    elif score >= 35.0:
        tier = "ALTO"
    elif score >= 15.0:
        tier = "MEDIO"
    else:
        tier = "BAIXO"

    return score, tier, breakdown


def diagnose_neighborhood(records: list[dict[str, Any]]) -> EntityDiagnosticResponse:
    """Avalia a vizinhança retornada pelo Neo4j e monta o dossiê determinístico da entidade."""
    if not records:
        return EntityDiagnosticResponse(
            target_id="",
            target_labels=[],
            target_name="",
            total_anomalias=0,
            score_risco="BAIXO",
            anomalias=[],
            anomalous_node_ids=[],
        )

    first = records[0]
    center_id = first.get("center_id") or ""
    center_labels = first.get("center_labels") or []
    center_props = to_props_dict(first.get("center_props"))
    network_signals = to_props_dict(first.get("network_signals"))
    bidding_signals = to_props_dict(first.get("bidding_signals"))

    center_name = (
        center_props.get("nome")
        or center_props.get("razao_social")
        or center_props.get("id")
        or center_props.get("cnpj")
        or center_id
    )

    detected_anomalies: list[AnomalyItem] = []
    seen_anomaly_ids: set[str] = set()
    anomalous_node_ids: set[str] = set()

    fornecedores_contratos: dict[str, list[tuple[str | None, dict[str, Any]]]] = {}
    fornecedores_contratos_editais: dict[str, list[tuple[str | None, dict[str, Any], dict[str, Any]]]] = {}
    fornecedores_props: dict[str, dict[str, Any]] = {}
    fornecedores_sancoes: dict[str, list[dict[str, Any]]] = {}
    matched_ceis_ids: set[str] = set()

    seen_contracts_metrics: set[str] = set()
    total_contracts = 0
    total_contracts_with_dates = 0
    total_competitive_dates = 0
    total_value = 0.0
    by_org_val: dict[str, float] = {}
    active_years: set[int] = set()

    def _add(anom: AnomalyItem | None) -> None:
        if anom and anom.id not in seen_anomaly_ids:
            seen_anomaly_ids.add(anom.id)
            detected_anomalies.append(anom)
            anomalous_node_ids.update(anom.nos_envolvidos)

    for row in records:
        c_id = row.get("c_id")
        c_props = to_props_dict(row.get("c_props"))
        if c_props.get("flag_outlier_extremo") is True or float(c_props.get("valor_final") or 0) >= 1_000_000_000.0:
            continue

        f_id = row.get("f_id")
        f_props = to_props_dict(row.get("f_props"))
        e_id = row.get("e_id")
        e_props = to_props_dict(row.get("e_props"))
        sancoes = row.get("sancoes") or []

        if f_id:
            fornecedores_props.setdefault(f_id, f_props)
            if sancoes:
                fornecedores_sancoes.setdefault(f_id, []).extend(sancoes)

        if c_id:
            c_metric_key = str(c_props.get("id") or c_id)
            if c_metric_key not in seen_contracts_metrics:
                seen_contracts_metrics.add(c_metric_key)
                total_contracts += 1
                val = float(c_props.get("valor_final") or 0.0)
                total_value += val
                org_key, _ = _extract_organ_key_and_label(c_props)
                if org_key:
                    by_org_val[org_key] = by_org_val.get(org_key, 0.0) + val
                da = parse_date(c_props.get("data_assinatura"))
                dp = parse_date(e_props.get("data_publicacao"))
                if da:
                    active_years.add(da.year)
                elif dp:
                    active_years.add(dp.year)
                if da and dp:
                    total_contracts_with_dates += 1
                    mod = str(e_props.get("modalidade") or "")
                    if _is_competitive_modality(mod, allow_empty=False) and not _is_carona_ou_adesao(c_props, e_props):
                        total_competitive_dates += 1

            if f_id:
                fornecedores_contratos.setdefault(f_id, []).append((c_id, c_props))
                fornecedores_contratos_editais.setdefault(f_id, []).append((c_id, c_props, e_props))

        _add(check_cronologia_reversa(c_id, c_props, e_id, e_props, f_id))
        _add(check_edital_relampago(c_id, c_props, e_id, e_props, f_id))
        _add(check_sobrepreco(c_id, c_props, e_id, e_props))
        _add(check_aditivo_excessivo(c_id, c_props, f_id))
        _add(check_vigencia_efemera_alto_valor(c_id, c_props, f_id))
        _add(check_fuga_modalidade(c_id, c_props, e_id, e_props, f_props=f_props))

        for anom_inid in check_inidoneidade(c_id, c_props, f_id, f_props, sancoes):
            _add(anom_inid)
            for s in sancoes:
                if s and s.get("id"):
                    matched_ceis_ids.add(str(s["id"]))

    # Garante avaliação de todos os fornecedores detectados (mesmo com 0 contratos)
    if "Fornecedor" in center_labels and center_id and center_id not in fornecedores_props:
        fornecedores_props[center_id] = center_props
        for s_row in records:
            if s_row.get("sancoes"):
                fornecedores_sancoes.setdefault(center_id, []).extend(s_row["sancoes"])
    for f_key in fornecedores_props:
        fornecedores_contratos.setdefault(f_key, [])

    for f_id, c_list in fornecedores_contratos.items():
        fp = fornecedores_props.get(f_id, {})
        _add(check_dependencia_municipal(f_id, fp, c_list))
        _add(check_fraude_me_epp(f_id, fp, c_list))
        _add(check_situacao_cadastral_inapta(f_id, fp, c_list))
        for anom_frac in check_fracionamento_despesa(f_id, fp, fornecedores_contratos_editais.get(f_id, [])):
            _add(anom_frac)
        for anom_s in check_sancoes_estendidas(f_id, fp, fornecedores_sancoes.get(f_id, []), matched_ceis_ids):
            _add(anom_s)
        if f_id == center_id:
            for anom_net in check_network_and_cadastral_signals(f_id, fp, c_list, network_signals or {}):
                _add(anom_net)
            for anom_bid in check_bidding_signals(f_id, fp, bidding_signals or {}):
                _add(anom_bid)

    # Enriquecimento O(1) via matriz de snapshots em cache (Top 3.000)
    try:
        from bracc.services.snapshot_service import (
            find_contract_risk_entry,
            find_vendor_risk_entry,
        )

        clean_center = str(center_id or "").strip()
        digits_center = "".join(ch for ch in clean_center if ch.isdigit())
        props_cnpj = "".join(ch for ch in str(center_props.get("cnpj") or "") if ch.isdigit())
        target_cnpj = digits_center if len(digits_center) == 14 else props_cnpj

        if target_cnpj or "Fornecedor" in center_labels:
            v_entry = find_vendor_risk_entry(target_cnpj, clean_center, version="atual")
            if v_entry:
                for anom in v_entry.get("anomalias", []):
                    cat_id = str(anom.get("categoryId") or "TRILHA")
                    cat_name = str(anom.get("categoryName") or cat_id)
                    anom_key = f"TRILHA_{cat_id}_{clean_center}"
                    _add(
                        AnomalyItem(
                            id=anom_key,
                            tipo=cat_id,
                            titulo=cat_name,
                            gravidade="ALTA" if anom.get("count", 0) > 3 else "MEDIA",
                            explicacao_fato=str(anom.get("highlightText") or f"Identificado na trilha {cat_name}"),
                            fundamentacao_legal="Normas de Auditoria Contínua e Lei 14.133/2021",
                            nos_envolvidos=[clean_center] if clean_center else [],
                            detalhes={"trail": cat_id, "count": anom.get("count", 1)},
                        )
                    )

        cid_clean = str(center_props.get("id") or "")
        if "Contrato" in center_labels or cid_clean:
            c_entry = find_contract_risk_entry(cid_clean or clean_center, version="atual")
            if c_entry:
                for anom in c_entry.get("anomalias", []):
                    cat_id = str(anom.get("categoryId") or "TRILHA")
                    cat_name = str(anom.get("categoryName") or cat_id)
                    anom_key = f"TRILHA_CONTRATO_{cat_id}_{cid_clean or clean_center}"
                    _add(
                        AnomalyItem(
                            id=anom_key,
                            tipo=cat_id,
                            titulo=cat_name,
                            gravidade="ALTA",
                            explicacao_fato=str(anom.get("highlightText") or f"Contrato apontado na trilha {cat_name}"),
                            fundamentacao_legal="Normas de Auditoria Contínua e Lei 14.133/2021",
                            nos_envolvidos=[clean_center] if clean_center else [],
                            detalhes={"trail": cat_id, "count": anom.get("count", 1)},
                        )
                    )
    except Exception as exc:
        logger.debug("Snapshot enrichment ignorado na vizinhança: %s", exc)

    has_critica = any(a.gravidade == "CRITICA" for a in detected_anomalies)
    has_alta = any(a.gravidade == "ALTA" for a in detected_anomalies)
    has_media = any(a.gravidade == "MEDIA" for a in detected_anomalies)
    if has_critica:
        score_risco: Literal["CRITICO", "ALTO", "MEDIO", "BAIXO"] = "CRITICO"
    elif has_alta:
        score_risco = "ALTO"
    elif has_media:
        score_risco = "MEDIO"
    else:
        score_risco = "BAIXO"

    max_org_val = max(by_org_val.values()) if by_org_val else 0.0
    max_org_share = (max_org_val / total_value) if total_value > 0 else 0.0
    center_cnpj = "".join(ch for ch in str(center_props.get("cnpj") or "") if ch.isdigit())
    context_metrics = {
        "total_contracts": total_contracts,
        "total_contracts_with_dates": total_contracts_with_dates,
        "total_competitive_contracts_with_dates": total_competitive_dates,
        "total_value": total_value,
        "max_org_value": max_org_val,
        "max_org_share": max_org_share,
        "active_years": len(active_years),
        "is_institutional_exempt": is_institutional_exempt(center_cnpj or None, str(center_name)),
        "bidding_signals": bidding_signals,
    }

    score_ponderado, score_risco_calibrado, score_detalhes = compute_weighted_risk_score(
        detected_anomalies, context_metrics=context_metrics
    )

    score_hibrido_ml: float | None = None
    score_hibrido_ml_calibrado: float | None = None
    score_ensemble: float | None = None
    ml_top_fatores: list[dict[str, Any]] = []
    if (
        "Fornecedor" in center_labels
        and not context_metrics["is_institutional_exempt"]
        and (total_contracts > 0 or int(bidding_signals.get("n_editais_propostas") or 0) > 0)
    ):
        center_fp = fornecedores_props.get(center_id) or center_props
        ml_feats = extract_structural_feature_vector(
            detected_anomalies,
            context_metrics=context_metrics,
            network_signals=network_signals,
            bidding_signals=bidding_signals,
            f_props=center_fp,
        )
        score_hibrido_ml, score_hibrido_ml_calibrado, ml_top_fatores = predict_hybrid_ml_bundle(ml_feats)
        if score_hibrido_ml is not None:
            score_ensemble = min(100.0, round(0.5 * score_ponderado + 0.5 * score_hibrido_ml, 1))

    return EntityDiagnosticResponse(
        target_id=center_id,
        target_labels=center_labels,
        target_name=str(center_name),
        total_anomalias=len(detected_anomalies),
        score_risco=score_risco,
        score_ponderado=score_ponderado,
        score_risco_calibrado=score_risco_calibrado,
        score_detalhes=score_detalhes,
        score_hibrido_ml=score_hibrido_ml,
        score_hibrido_ml_calibrado=score_hibrido_ml_calibrado,
        score_ensemble=score_ensemble,
        ml_top_fatores=ml_top_fatores,
        anomalias=detected_anomalies,
        anomalous_node_ids=list(anomalous_node_ids),
    )


def build_batch_summary(records: list[dict[str, Any]]) -> dict[str, BatchDiagnosticItem]:
    """Agrupa registros por target_id e calcula diagnóstico resumido para busca."""
    by_target: dict[str, list[dict[str, Any]]] = {}
    for r in records:
        tid = str(r.get("target_id") or "")
        if tid:
            by_target.setdefault(tid, []).append(r)

    result: dict[str, BatchDiagnosticItem] = {}
    for tid, t_records in by_target.items():
        diag = diagnose_neighborhood(t_records)
        tags = [a.titulo.split("(")[0].strip() for a in diag.anomalias]
        resumos = [{"tipo": a.tipo, "titulo": a.titulo, "gravidade": a.gravidade} for a in diag.anomalias]
        result[tid] = BatchDiagnosticItem(
            target_id=tid,
            total_anomalias=diag.total_anomalias,
            score_risco=diag.score_risco,
            score_ponderado=diag.score_ponderado,
            score_risco_calibrado=diag.score_risco_calibrado,
            tags=tags[:3],
            anomalias_resumo=resumos,
        )
    return result
