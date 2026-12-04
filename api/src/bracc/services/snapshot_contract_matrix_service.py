import json
import logging
from pathlib import Path
from typing import Any

from bracc.config import settings
from bracc.services.snapshot_core_service import get_snapshots_dir
from bracc.services.snapshot_pagination_service import (
    infer_contract_dataset,
    infer_contract_year,
)

logger = logging.getLogger(__name__)


def _safe_fmt_currency(val: Any) -> str:
    if val is None or val == "":
        return ""
    try:
        f = float(val)
        return f"R$ {f:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except (ValueError, TypeError):
        return str(val)


def _format_date_br(d_val: Any) -> str:
    if not d_val:
        return ""
    s = str(d_val).strip()
    if "/" in s:
        return s
    parts = s.split("T")[0].split("-")
    if len(parts) == 3 and len(parts[0]) == 4:
        return f"{parts[2]}/{parts[1]}/{parts[0]}"
    return s


def format_contract_anomaly_highlight(
    cat_id: str,
    row: dict[str, Any],
    count: int = 1,
    contract_val: float = 0.0,
    contract_date: str | None = None,
) -> str:
    """Gera síntese factual pericial direta com os dados concretos do nó do grafo."""
    parts: list[str] = []

    # 1. Outliers de Preço e Discrepância Estatística
    if cat_id in ("outliers_preco_compras", "discrepancia_preco"):
        val = row.get("valor_contrato") or contract_val
        val_str = _safe_fmt_currency(val)
        if val_str:
            parts.append(f"Valor homologado no nó: {val_str}")
        parts.append("Discrepância estatística extrema de preço identificada (alto vulto com dispersão anômala frente à mediana da amostra)")

    # 2. Sobrepreço e Aditivos
    elif row.get("percentual_sobrepreco") or row.get("acrescimento_percentual"):
        pct = row.get("percentual_sobrepreco") or row.get("acrescimento_percentual")
        parts.append(f"Sobrepreço/Acréscimo: +{pct}%")
        dif_str = _safe_fmt_currency(row.get("diferenca_absoluta"))
        if dif_str:
            parts.append(f"Diferença apurada: {dif_str}")

    # 3. Jogo de Planilha em Aditivos / Expansão
    if row.get("percentual_expansao"):
        parts.append(f"Expansão por Aditivos: +{row['percentual_expansao']}%")
        if row.get("valor_edital") and row.get("valor_contrato_executado"):
            ed_fmt = _safe_fmt_currency(row.get("valor_edital"))
            ex_fmt = _safe_fmt_currency(row.get("valor_contrato_executado"))
            parts.append(f"Edital: {ed_fmt} → Executado: {ex_fmt}")

    # 4. Salto Quântico
    if row.get("multiplicador_salto"):
        mult = row.get("multiplicador_salto")
        dias = row.get("dias_entre_contratos")
        ini_fmt = _safe_fmt_currency(row.get("valor_inicial"))
        dias_txt = f" em {dias} dias" if dias else ""
        cur_fmt = _safe_fmt_currency(contract_val)
        try:
            m_num = float(mult)
            parts.append(f"Salto de {m_num:,.0f}x{dias_txt} (de {ini_fmt} para {cur_fmt})".replace(",", "."))
        except (ValueError, TypeError):
            parts.append(f"Salto quântico{dias_txt} (de {ini_fmt} para {cur_fmt})")

    # 5. Desclassificação de Menor Preço
    if row.get("percentual_acima_estimativa"):
        parts.append(f"Acima da estimativa de referência: +{row['percentual_acima_estimativa']}%")
        sc_fmt = _safe_fmt_currency(row.get("sobrecusto_estimado"))
        if sc_fmt:
            parts.append(f"Sobrecusto apurado: {sc_fmt}")

    # 6. Extrapolação de Teto / Modalidade
    if row.get("teto_lei_vigente"):
        teto_fmt = _safe_fmt_currency(row.get("teto_lei_vigente"))
        parts.append(f"Extrapolação de teto legal ({teto_fmt})")
        irr_fmt = _safe_fmt_currency(row.get("valor_irregular"))
        if irr_fmt:
            parts.append(f"Valor contratado: {irr_fmt}")

    # 7. Triangulação de Emendas Parlamentares
    if row.get("codigo_emenda") or row.get("autor_emenda"):
        aut = row.get("autor_emenda") or "Autor não identificado"
        cod = row.get("codigo_emenda")
        em_fmt = _safe_fmt_currency(row.get("valor_emenda"))
        em_txt = f" ({em_fmt})" if em_fmt else ""
        parts.append(f"Emenda Parlamentar nº {cod or 'S/N'}: {aut}{em_txt}")

    # 8. Capital Social Irrisório
    if row.get("razao_contrato_capital") or row.get("razao_alavancagem_patrimonial"):
        rz = row.get("razao_contrato_capital") or row.get("razao_alavancagem_patrimonial")
        cap_fmt = _safe_fmt_currency(row.get("capital_social")) or "irrisório"
        try:
            rz_num = float(rz)
            parts.append(f"Contrato é {rz_num:,.0f}x superior ao Capital Social ({cap_fmt})".replace(",", "."))
        except (ValueError, TypeError):
            parts.append(f"Contrato desproporcional ao Capital Social ({cap_fmt})")

    # 9. Cronologia Temporal / Assinatura Retroativa
    if "dias_entre_edital_e_contrato" in row:
        d = row["dias_entre_edital_e_contrato"]
        if isinstance(d, (int, float)) and d < 0:
            parts.append(f"Contrato assinado {abs(int(d))} dias ANTES da publicação do edital")
        elif isinstance(d, (int, float)):
            parts.append(f"Intervalo edital-contrato: {int(d)} dias")
    elif row.get("dias_de_vida_empresa"):
        d = row["dias_de_vida_empresa"]
        parts.append(f"Empresa recém-criada: contratada com apenas {d} dias de abertura")

    # 10. Sanções, Inidoneidade e Bloqueio Administrativo (CEIS / CNEP / CEPIM)
    punicao = row.get("punicao") or row.get("tipo_sancao") or row.get("detalhe_sancao")
    dt_ass = _format_date_br(row.get("data_assinatura") or contract_date)
    dt_ini = _format_date_br(row.get("data_inicio_punicao"))
    dt_fim = _format_date_br(row.get("data_fim_punicao"))

    if cat_id in ("inidoneidade", "sancao_cnep", "sancao_cepim", "emenda_fornecedor_sancionado") or punicao or dt_ini or dt_fim:
        pun_label = f"'{punicao}'" if punicao else (str(row.get("motivo_sancao") or "Sanção Impeditiva")[:90])

        bloq_vigencia = ""
        if dt_ini and dt_fim:
            bloq_vigencia = f"bloqueio vigente de {dt_ini} a {dt_fim}"
        elif dt_ini:
            bloq_vigencia = f"bloqueio ativo a partir de {dt_ini}"
        elif dt_fim:
            bloq_vigencia = f"bloqueio com término em {dt_fim}"

        if dt_ass and bloq_vigencia:
            parts.append(
                f"Contrato assinado em {dt_ass} DURANTE O PERÍODO EM QUE A EMPRESA ESTAVA BLOQUEADA ({bloq_vigencia}) • Sanção: {pun_label}"
            )
        elif dt_ass:
            parts.append(
                f"Contrato assinado em {dt_ass} com empresa bloqueada/sancionada no cadastro oficial • Sanção: {pun_label}"
            )
        elif bloq_vigencia:
            parts.append(
                f"Empresa sob sanção impeditiva de licitar ({bloq_vigencia}) • Sanção: {pun_label}"
            )
        elif punicao:
            parts.append(f"Sanção impeditiva vigente: {pun_label}")

        if row.get("lei_enquadramento") or row.get("fundamentacao_legal"):
            lei = row.get("lei_enquadramento") or row.get("fundamentacao_legal")
            parts.append(f"Enquadramento: {lei}")
        if row.get("orgao_sancionador"):
            parts.append(f"Órgão sancionador: {row['orgao_sancionador']}")

    # 11. PEP e Servidores
    if row.get("nome_pep"):
        parts.append(f"Sócio PEP: {row['nome_pep']} ({row.get('funcao_pep', 'Agente Político')})")
    elif row.get("nome_servidor"):
        parts.append(f"Servidor: {row['nome_servidor']} ({row.get('cargo_servidor', 'Servidor')})")

    # 12. Dispensas Fracionadas e Recorrência
    if row.get("qtd_dispensas_fornecedor") or row.get("total_dispensas_ano"):
        qtd = row.get("qtd_dispensas_fornecedor") or row.get("total_dispensas_ano")
        tot_fmt = _safe_fmt_currency(row.get("valor_acumulado_fornecedor") or row.get("valor_acumulado_ano"))
        tot_txt = f" ({tot_fmt})" if tot_fmt else ""
        parts.append(f"Recorrência: {qtd} dispensas no mesmo exercício{tot_txt}")

    # 13. Proposta Limite sem Desconto
    if row.get("percentual_do_estimado"):
        parts.append(f"Proposta em {row['percentual_do_estimado']}% do estimado (sem desconto)")

    # 14. Lei de Benford
    if row.get("primeiro_digito"):
        parts.append(f"Lei de Benford: primeiro dígito '{row['primeiro_digito']}' com distorção estatística")

    # 15. Acordo de Leniência
    if row.get("situacao_leniencia"):
        parts.append(f"Acordo de Leniência: {row['situacao_leniencia']}")

    if parts:
        return " • ".join(parts)

    if count > 1:
        return f"{count} ocorrências apuradas nos cruzamentos deste certame"
    return "Apontamento normativo/estatístico identificado na base oficial"


def build_contract_risk_dataset(target_dir: Path) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Consolida os registros das tipologias em uma matriz completa de contratos sem truncamento."""
    unique_files = [
        f for f in target_dir.glob("*.json")
        if not f.name.endswith("manifest.json")
        and not f.name.endswith("fornecedores_risco.json")
        and not f.name.endswith("contratos_risco.json")
    ]

    category_names = {
        "inidoneidade": "Declaração de Inidoneidade (CEIS)",
        "sancao_cnep": "Sanções CNEP (Lei Anticorrupção)",
        "sancao_cepim": "Entidades Impedidas (CEPIM)",
        "acordo_leniencia": "Acordo de Leniência (CGU)",
        "pep_socio_contratado": "Pessoa Politicamente Exposta (PEP)",
        "servidor_punido_socio": "Servidor Expulso / Punido Sócio",
        "doacao_eleitoral": "Doador Eleitoral Contratado",
        "conluio_societario": "Conluio Societário e Mesmos Sócios",
        "empresa_bebe": "Empresas Recém-Criadas (Bebe)",
        "capital_irrisorio": "Capital Social Irrisório",
        "endereco_compartilhado": "Endereço Comercial Compartilhado",
        "dependencia": "Dependência Financeira Excessiva",
        "concentracao": "Concentração Extrema de Contratos",
        "cronologia": "Inversão Cronológica de Atos",
        "relampago": "Contratação Relâmpago",
        "publicacao_fim_de_semana": "Publicação em Fim de Semana/Feriado",
        "vigencia_retroativa": "Vigência Retroativa de Contrato",
        "vigencia": "Extrapolação de Prazo Máximo",
        "sobrepreco": "Sobrepreço e Aditamento Excessivo",
        "estouro_aditivos": "Estouro dos Limites de Aditamento",
        "aditivo_precoce": "Aditivo em Menos de 90 Dias",
        "jogo_planilha_aditivos": "Jogo de Planilha em Aditivos",
        "objeto_generico": "Objeto Contratual Genérico",
        "modalidade": "Dispensa/Inexigibilidade Acima do Teto",
        "fracionamento": "Fracionamento Ilegal de Despesa",
        "recorrencia": "Dispensas Fracionadas e Repetitivas",
        "emergencia": "Emergência Fabricada ou Vultosa",
        "inexigibilidade": "Inexigibilidade Indevida de Licitação",
        "doador_dispensa": "Doador de Campanha Favorecido em Dispensa",
        "concentracao_orgao_fornecedor": "Hiperconcentração Fornecedor-Órgão",
        "carona_srp": "Carona Ilegal em Ata de SRP",
        "licitante_unico": "Licitante Único em Certame",
        "cover_bidding": "Propostas de Cobertura (Cover Bidding)",
        "proposta_limite_sem_desconto": "Proposta sem Desconto (100% Edital)",
        "desclassificacao_menor_preco": "Desclassificação em Massa do Menor Preço",
        "lances_padronizados": "Lances Padronizados e Espelhados",
        "triangulacao_emendas": "Triangulação com Emendas Parlamentares",
        "homologacao_sem_contrato": "Homologação sem Contrato Formalizado",
        "rotacao_temporal_carrossel": "Carrossel e Rotação Temporal",
        "hiperconcentracao_orgao": "Hiperconcentração em Órgão Único",
        "conluio_cla_familiar": "Conluio por Clã Familiar",
        "lei_benford_contratos": "Inconformidade com Lei de Benford",
        "mei_acima_teto": "MEI com Faturamento Acima do Teto",
        "salto_quantico_contratos": "Salto Quântico Contratual",
        "contrato_sem_edital_competitivo": "Contrato sem Edital Competitivo",
        "morosidade_julgamento": "Morosidade Anormal em Julgamento",
        "fracionamento_mesmo_dia": "Fracionamento no Mesmo Dia/Mês",
        "desconto_predatorio_inexequivel": "Desconto Predatório Inexequível",
        "inexigibilidade_recorrente": "Inexigibilidade Recorrente",
        "servidor_federal_socio": "Servidor Público Federal Ativo (SIAPE)",
        "candidato_socio_contratado": "Candidato a Cargo Político Sócio (TSE)",
        "discrepancia_orcamento_municipal": "Discrepância per Capita Municipal (IBGE)",
        "emenda_fornecedor_sancionado": "Emenda Parlamentar a Sancionado",
        "conluio_propostas_socios_comuns": "Conluio em Lances por Sócio Comum",
        "servidor_contratado_proprio_orgao": "Servidor Fornecedor do Próprio Órgão (SIAPE)",
        "autoridade_confianca_socia": "Autoridade em Função de Confiança Sócia (SIAPE)",
        "servidor_laranja_baixa_renda": "Servidor de Baixa Renda Sócio Milionário - Laranja (SIAPE)",
        "servidor_afastado_contratado": "Servidor Afastado/Licenciado com Fornecedor (SIAPE)",
        "incompatibilidade_cnae_objeto": "Desvio de Ramo entre CNAE e Objeto Contratado",
        "distancia_geografica_pnae_perecivel": "Incompatibilidade Logística PNAE Perecível",
        "desconto_predatorio_proposta_pncp": "Desconto Predatório Anômalo em Item Licitatório",
        "colusao_cartel_cluster_louvain": "Colusão Concorrencial em Cluster Louvain",
        "triade_conluio_triangulo_licitatorio": "Conluio Triádico Watts-Strogatz",
        "outliers_preco_compras": "Discrepância Estatística de Preço (Outlier)",
        "licitante_unico_competitivo": "Licitante Único Recorrente em Certames Competitivos",
        "cancelamento_concorrente_edital": "Cancelamento de Concorrente em Certame Competitivo",
        "co_vencedor_recorrente_competitivo": "Co-Vencedor / Parceiro Recorrente em Editais Competitivos",
        "proposta_no_teto_competitivo": "Proposta Aderente ao Teto Estimado em Certame",
    }

    category_weights = {
        "inidoneidade": 45, "sancao_cnep": 45, "emenda_fornecedor_sancionado": 45,
        "pep_socio_contratado": 40, "conluio_societario": 40, "cover_bidding": 40, "candidato_socio_contratado": 40, "cartel_comunidades": 40, "servidor_contratado_proprio_orgao": 40,
        "servidor_punido_socio": 35, "sancao_cepim": 35, "lances_padronizados": 35, "conluio_propostas_socios_comuns": 35, "conluio_cla_familiar": 35, "autoridade_confianca_socia": 35,
        "triade_conluio_triangulo_licitatorio": 35, "colusao_cartel_cluster_louvain": 35, "co_vencedor_recorrente_competitivo": 35,
        "sobrepreco": 30, "jogo_planilha_aditivos": 30, "desclassificacao_menor_preco": 30, "triangulacao_emendas": 30, "doador_dispensa": 30, "triangulo_doador_contratado": 30, "ciclos_financeiros": 30, "captura_orcamentaria": 30, "servidor_laranja_baixa_renda": 30, "cancelamento_concorrente_edital": 32,
        "servidor_federal_socio": 25, "modalidade": 25, "estouro_aditivos": 25, "empresa_bebe": 25, "capital_irrisorio": 25, "endereco_compartilhado": 25, "mei_acima_teto": 25, "desconto_predatorio_inexequivel": 25, "empresas_espelho": 25, "servidor_afastado_contratado": 25,
        "desconto_predatorio_proposta_pncp": 25, "incompatibilidade_cnae_objeto": 25, "licitante_unico_competitivo": 28, "proposta_no_teto_competitivo": 24,
        "concentracao": 22, "concentracao_orgao_fornecedor": 22, "fracionamento": 22, "recorrencia": 22, "acordo_leniencia": 22, "hiperconcentracao_orgao": 22, "rotacao_temporal_carrossel": 22, "salto_quantico_contratos": 22, "fracionamento_mesmo_dia": 22, "inexigibilidade_recorrente": 22, "discrepancia_orcamento_municipal": 22,
        "distancia_geografica_pnae_perecivel": 22,
        "cronologia": 20, "inexigibilidade": 20, "emergencia": 20, "licitante_unico": 20, "doacao_eleitoral": 20, "lei_benford_contratos": 20, "contrato_sem_edital_competitivo": 20, "outliers_preco_compras": 20,
        "relampago": 18, "vigencia": 18, "aditivo_precoce": 18, "carona_srp": 18, "vigencia_retroativa": 18, "morosidade_julgamento": 18,
        "dependencia": 15, "publicacao_fim_de_semana": 15, "proposta_limite_sem_desconto": 15, "homologacao_sem_contrato": 15, "objeto_generico": 15,
    }

    macro_colors = {
        "inidoneidade": "#dc2626", "sancao_cnep": "#dc2626", "sancao_cepim": "#dc2626",
        "acordo_leniencia": "#dc2626", "pep_socio_contratado": "#dc2626", "servidor_punido_socio": "#dc2626", "doacao_eleitoral": "#dc2626",
        "servidor_federal_socio": "#dc2626", "emenda_fornecedor_sancionado": "#dc2626", "conluio_propostas_socios_comuns": "#dc2626",
        "servidor_contratado_proprio_orgao": "#dc2626", "autoridade_confianca_socia": "#dc2626",
        "servidor_laranja_baixa_renda": "#dc2626", "servidor_afastado_contratado": "#dc2626",
        "conluio_societario": "#059669", "empresa_bebe": "#059669", "capital_irrisorio": "#059669", "endereco_compartilhado": "#059669",
        "dependencia": "#059669", "concentracao": "#059669", "operador_central": "#059669", "empresas_espelho": "#059669",
        "conflito_interesses_doacao": "#059669", "conluio_cla_familiar": "#059669", "candidato_socio_contratado": "#059669",
        "mei_acima_teto": "#059669", "salto_quantico_contratos": "#059669",
        "cronologia": "#0284c7", "relampago": "#0284c7", "publicacao_fim_de_semana": "#0284c7", "vigencia_retroativa": "#0284c7",
        "vigencia": "#0284c7", "morosidade_julgamento": "#0284c7", "discrepancia_orcamento_municipal": "#0284c7",
        "sobrepreco": "#ea580c", "estouro_aditivos": "#ea580c", "aditivo_precoce": "#ea580c", "jogo_planilha_aditivos": "#ea580c", "objeto_generico": "#ea580c",
        "modalidade": "#d97706", "fracionamento": "#d97706", "recorrencia": "#d97706", "emergencia": "#d97706", "inexigibilidade": "#d97706",
        "doador_dispensa": "#d97706", "concentracao_orgao_fornecedor": "#d97706", "carona_srp": "#d97706", "hiperconcentracao_orgao": "#d97706",
        "lei_benford_contratos": "#d97706", "fracionamento_mesmo_dia": "#d97706", "inexigibilidade_recorrente": "#d97706",
        "licitante_unico": "#2563eb", "cover_bidding": "#2563eb", "proposta_limite_sem_desconto": "#2563eb",
        "desclassificacao_menor_preco": "#2563eb", "lances_padronizados": "#2563eb", "triangulacao_emendas": "#2563eb",
        "homologacao_sem_contrato": "#2563eb", "desconto_predatorio_inexequivel": "#2563eb",
        "incompatibilidade_cnae_objeto": "#059669", "distancia_geografica_pnae_perecivel": "#0891b2",
        "desconto_predatorio_proposta_pncp": "#ea580c", "colusao_cartel_cluster_louvain": "#7c3aed",
        "triade_conluio_triangulo_licitatorio": "#7c3aed",
        "licitante_unico_competitivo": "#0d9488", "cancelamento_concorrente_edital": "#dc2626",
        "co_vencedor_recorrente_competitivo": "#0369a1", "proposta_no_teto_competitivo": "#d97706",
        "rotacao_temporal_carrossel": "#0891b2", "cartel_comunidades": "#0891b2", "ciclos_financeiros": "#0891b2", "outliers_preco_compras": "#0891b2",
    }

    contract_map: dict[str, Any] = {}

    for f in unique_files:
        cat_id = f.stem
        try:
            with open(f, "r", encoding="utf-8") as fp:
                records = json.load(fp)
                if not isinstance(records, list):
                    continue
                for row in records:
                    cid = str(
                        row.get("id_contrato")
                        or row.get("contrato_id")
                        or row.get("id_contrato_amostra")
                        or row.get("id_contrato_inicial")
                        or ""
                    ).strip()
                    if not cid:
                        continue

                    val = float(
                        row.get("valor_contrato")
                        or row.get("valor_contratado")
                        or row.get("valor_final")
                        or row.get("valor_executado")
                        or row.get("valor_irregular")
                        or row.get("valor")
                        or 0.0
                    )
                    outlier_limit = settings.outlier_threshold_value
                    if outlier_limit is not None and val >= (outlier_limit * 10 if outlier_limit < 1_000_000_000_000.0 else outlier_limit * 2):
                        continue

                    is_outlier = (
                        row.get("flag_outlier_extremo") is True
                        or (outlier_limit is not None and val >= outlier_limit)
                    )

                    if cid not in contract_map:
                        contract_map[cid] = {
                            "idContrato": cid,
                            "orgaoNome": str(row.get("orgao_nome") or row.get("nome_orgao") or row.get("orgao_contratante") or "").strip(),
                            "orgaoCnpj": str(row.get("orgao_cnpj") or "").strip(),
                            "fornecedorNome": str(row.get("nome_fornecedor") or row.get("fornecedor_nome") or row.get("nome_fornecedor_vencedor") or row.get("fornecedor_a") or "").strip(),
                            "fornecedorCnpj": str(row.get("cnpj_fornecedor") or row.get("cnpj") or row.get("cnpj_vencedor") or row.get("cnpj_a") or "").strip(),
                            "valorContrato": val,
                            "dataAssinatura": str(row.get("data_assinatura") or row.get("data_contrato") or row.get("data_inicio_vigencia") or "").strip(),
                            "objeto": str(row.get("objeto_contrato") or row.get("objeto") or "").strip(),
                            "nodeId": str(row.get("id_no_contrato") or ""),
                            "dataset": infer_contract_dataset(cid, row),
                            "ano": infer_contract_year(str(row.get("data_assinatura") or row.get("data_contrato") or ""), cid),
                            "anomaliasMap": {},
                            "flagOutlierExtremo": is_outlier,
                            "motivoOutlier": "Inconsistência de preenchimento na fonte pública (> R$ 1 Bi)" if is_outlier else None,
                        }

                    c = contract_map[cid]
                    if is_outlier:
                        c["flagOutlierExtremo"] = True
                        c["motivoOutlier"] = "Inconsistência de preenchimento na fonte pública (> R$ 1 Bi)"
                    if not c["orgaoNome"] and (row.get("orgao_nome") or row.get("nome_orgao")):
                        c["orgaoNome"] = str(row.get("orgao_nome") or row.get("nome_orgao")).strip()
                    if not c["orgaoCnpj"] and row.get("orgao_cnpj"):
                        c["orgaoCnpj"] = str(row.get("orgao_cnpj")).strip()
                    if not c["fornecedorNome"] and (row.get("nome_fornecedor") or row.get("fornecedor_nome")):
                        c["fornecedorNome"] = str(row.get("nome_fornecedor") or row.get("fornecedor_nome")).strip()
                    if not c["fornecedorCnpj"] and (row.get("cnpj_fornecedor") or row.get("cnpj")):
                        c["fornecedorCnpj"] = str(row.get("cnpj_fornecedor") or row.get("cnpj")).strip()
                    if not c["dataAssinatura"] and (row.get("data_assinatura") or row.get("data_contrato")):
                        c["dataAssinatura"] = str(row.get("data_assinatura") or row.get("data_contrato")).strip()
                    if not c["objeto"] and (row.get("objeto_contrato") or row.get("objeto")):
                        c["objeto"] = str(row.get("objeto_contrato") or row.get("objeto")).strip()
                    if not c["nodeId"] and row.get("id_no_contrato"):
                        c["nodeId"] = str(row.get("id_no_contrato")).strip()
                    if val > c["valorContrato"]:
                        c["valorContrato"] = val

                    if cat_id not in c["anomaliasMap"]:
                        c["anomaliasMap"][cat_id] = {"count": 0, "sample": []}
                    c["anomaliasMap"][cat_id]["count"] += 1
                    if len(c["anomaliasMap"][cat_id]["sample"]) < 5:
                        c["anomaliasMap"][cat_id]["sample"].append(row)
        except Exception as e:
            logger.warning("Falha ao ler snapshot %s para matriz de contratos: %s", f, e)

    compiled_list: list[dict[str, Any]] = []
    total_val_risk = 0.0
    crit_cnt = 0
    total_tipologias_sum = 0
    by_dataset: dict[str, int] = {}
    by_year: dict[str, int] = {}

    for c in contract_map.values():
        val = c["valorContrato"]
        is_outlier = c.get("flagOutlierExtremo", False)
        if not is_outlier:
            total_val_risk += val
        d_set = c["dataset"]
        by_dataset[d_set] = by_dataset.get(d_set, 0) + 1
        yr = str(c["ano"] or "Outros")
        by_year[yr] = by_year.get(yr, 0) + 1

        base_score = 0
        has_sanction = False
        anomalias_list: list[dict[str, Any]] = []

        for cat_id, info in c["anomaliasMap"].items():
            w = category_weights.get(cat_id, 15)
            base_score += w
            if cat_id in ("inidoneidade", "sancao_cnep", "sancao_cepim", "emenda_fornecedor_sancionado"):
                has_sanction = True

            first_row: dict[str, Any] = info["sample"][0] if info["sample"] else {}
            if not first_row.get("data_assinatura") and c.get("dataAssinatura"):
                first_row["data_assinatura"] = c.get("dataAssinatura")
            highlight = format_contract_anomaly_highlight(
                cat_id, first_row, info["count"], val, contract_date=c.get("dataAssinatura")
            )

            anomalias_list.append({
                "categoryId": cat_id,
                "categoryName": category_names.get(cat_id, cat_id.replace("_", " ").title()),
                "accentColor": macro_colors.get(cat_id, "#0284c7"),
                "count": info["count"],
                "highlightText": highlight,
                "items": info["sample"],
            })

        n_tips = len(anomalias_list)
        total_tipologias_sum += n_tips
        if n_tips >= 4:
            base_score += 30
        elif n_tips == 3:
            base_score += 20
        elif n_tips == 2:
            base_score += 10

        if val >= 50_000_000:
            base_score += 20
        elif val >= 10_000_000:
            base_score += 15
        elif val >= 1_000_000:
            base_score += 10
        elif val >= 200_000:
            base_score += 5

        score = min(100, max(15, round(base_score)))
        if score >= 70 or has_sanction:
            nivel = "CRÍTICO"
            crit_cnt += 1
        elif score >= 45:
            nivel = "ALTO"
        elif score >= 25:
            nivel = "MÉDIO"
        else:
            nivel = "BAIXO"

        compiled_list.append({
            "idContrato": c["idContrato"],
            "orgaoNome": c["orgaoNome"] or "Órgão Desconhecido",
            "orgaoCnpj": c["orgaoCnpj"] or "",
            "fornecedorNome": c["fornecedorNome"] or "Fornecedor Desconhecido",
            "fornecedorCnpj": c["fornecedorCnpj"] or "",
            "valorContrato": round(val, 2),
            "dataAssinatura": c["dataAssinatura"] or None,
            "ano": c["ano"],
            "dataset": c["dataset"],
            "objeto": c["objeto"] or None,
            "scoreRisco": score,
            "nivelRisco": nivel,
            "totalTipologias": len(anomalias_list),
            "anomalias": anomalias_list,
            "nodeId": c["nodeId"] if c["nodeId"] else None,
            "flagOutlierExtremo": is_outlier,
            "motivoOutlier": c.get("motivoOutlier"),
        })

    compiled_list.sort(key=lambda x: (x["scoreRisco"], x["totalTipologias"], x["valorContrato"]), reverse=True)

    summary = {
        "totalContracts": len(compiled_list),
        "criticalCount": crit_cnt,
        "totalValueUnderRisk": round(total_val_risk, 2),
        "avgAnomaliesPerContract": f"{total_tipologias_sum / len(compiled_list):.2f}" if compiled_list else "0.0",
        "totalByDataset": by_dataset,
        "totalByYear": by_year,
    }
    return summary, compiled_list


def compute_and_save_contract_risk_snapshot(target_dir: Path) -> dict[str, Any]:
    """Consolida os registros das 90 tipologias em uma matriz de risco unificada de contratos."""
    summary, compiled_list = build_contract_risk_dataset(target_dir)

    # Garante inclusão estratificada para que NENHUM exercício/ano cadastrado (ex: 2026, 2025, 2023...)
    # fique com listagem zerada ao filtrar no painel
    top_per_year: dict[str, int] = {}
    selected_contracts: list[dict[str, Any]] = []
    selected_ids: set[str] = set()

    for c in compiled_list:
        yr = str(c["ano"] or "Outros")
        curr = top_per_year.get(yr, 0)
        if curr < 500:
            top_per_year[yr] = curr + 1
            selected_contracts.append(c)
            selected_ids.add(c["idContrato"])

    for c in compiled_list:
        if c["idContrato"] not in selected_ids:
            selected_contracts.append(c)
            selected_ids.add(c["idContrato"])
            if len(selected_contracts) >= 5000:
                break

    selected_contracts.sort(key=lambda x: (x["scoreRisco"], x["totalTipologias"], x["valorContrato"]), reverse=True)

    payload = {
        "summary": summary,
        "total": len(compiled_list),
        "contracts": selected_contracts,
    }

    out_file = target_dir / "contratos_risco.json"
    with open(out_file, "w", encoding="utf-8") as fp:
        json.dump(payload, fp, ensure_ascii=False)

    return payload


_CONTRACT_SNAPSHOT_CACHE: dict[
    str,
    tuple[int, dict[str, Any], dict[str, dict[str, Any]]],
] = {}


def _build_contract_index(loaded: dict[str, Any]) -> dict[str, dict[str, Any]]:
    by_id: dict[str, dict[str, Any]] = {}
    for contract in loaded.get("contracts", []):
        if not isinstance(contract, dict):
            continue
        cid = str(contract.get("idContrato") or "").strip()
        if cid and cid not in by_id:
            by_id[cid] = contract
    return by_id


def get_consolidated_contract_risk(version: str = "atual") -> dict[str, Any]:
    """Retorna a matriz consolidada de contratos de risco com cache em memória por mtime."""
    base_dir = get_snapshots_dir()
    v_dir = base_dir / version
    if not v_dir.exists():
        v_dir = base_dir / "atual"

    contract_file = v_dir / "contratos_risco.json"
    if contract_file.exists():
        cache_key = str(contract_file)
        try:
            mtime_ns = contract_file.stat().st_mtime_ns
            cached = _CONTRACT_SNAPSHOT_CACHE.get(cache_key)
            if cached and cached[0] == mtime_ns:
                return cached[1]
            with open(contract_file, "r", encoding="utf-8") as fp:
                loaded = json.load(fp)
                if isinstance(loaded, dict):
                    by_id = _build_contract_index(loaded)
                    _CONTRACT_SNAPSHOT_CACHE[cache_key] = (mtime_ns, loaded, by_id)
                    return loaded
        except Exception as e:
            logger.warning("Erro ao ler %s, recalculando: %s", contract_file, e)

    return compute_and_save_contract_risk_snapshot(v_dir)


def find_contract_risk_entry(
    contract_id: str | None,
    version: str = "atual",
) -> dict[str, Any] | None:
    """Busca rápida de contrato na matriz consolidada (SQLite completo + fallback JSON)."""
    cid_clean = str(contract_id or "").strip()
    if not cid_clean:
        return None
    try:
        from bracc.services.snapshot_matrix_index_service import find_contract_risk_entry_sqlite

        sqlite_hit = find_contract_risk_entry_sqlite(cid_clean, version=version)
        if sqlite_hit is not None:
            return sqlite_hit
    except Exception as e:
        logger.debug("Fallback JSON para find_contract_risk_entry: %s", e)

    loaded = get_consolidated_contract_risk(version=version)
    base_dir = get_snapshots_dir()
    v_dir = base_dir / version
    if not v_dir.exists():
        v_dir = base_dir / "atual"
    contract_file = v_dir / "contratos_risco.json"
    cached = _CONTRACT_SNAPSHOT_CACHE.get(str(contract_file))
    by_id = cached[2] if cached else _build_contract_index(loaded)
    if cid_clean in by_id:
        return by_id[cid_clean]
    for key, item in by_id.items():
        if cid_clean in key:
            return item
    return None
