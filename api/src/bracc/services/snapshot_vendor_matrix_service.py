import json
import logging
from pathlib import Path
from typing import Any

from bracc.config import settings
from bracc.services.isencoes_service import is_institutional_exempt
from bracc.services.snapshot_core_service import get_snapshots_dir
from bracc.services.snapshot_pagination_service import (
    infer_contract_dataset,
    infer_contract_year,
)

logger = logging.getLogger(__name__)


def build_vendor_risk_dataset(target_dir: Path) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Consolida os registros das tipologias em uma matriz completa de fornecedores sem truncamento."""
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
        "socio_filiado_partido": "Sócio com Filiação Partidária Ativa (TSE)",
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
        "licitante_unico_competitivo": "Licitante Único Recorrente em Certames Competitivos",
        "cancelamento_concorrente_edital": "Cancelamento de Concorrente em Certame Competitivo",
        "co_vencedor_recorrente_competitivo": "Co-Vencedor / Parceiro Recorrente em Editais Competitivos",
        "proposta_no_teto_competitivo": "Proposta Aderente ao Teto Estimado em Certame",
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
        "socio_filiado_partido": "#059669",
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

    category_weights = {
        "inidoneidade": 45, "sancao_cnep": 45, "emenda_fornecedor_sancionado": 45,
        "pep_socio_contratado": 40, "conluio_societario": 40, "cover_bidding": 40, "candidato_socio_contratado": 40, "cartel_comunidades": 40, "servidor_contratado_proprio_orgao": 40,
        "servidor_punido_socio": 35, "sancao_cepim": 35, "lances_padronizados": 35, "conluio_propostas_socios_comuns": 35, "conluio_cla_familiar": 35, "autoridade_confianca_socia": 35,
        "triade_conluio_triangulo_licitatorio": 35, "colusao_cartel_cluster_louvain": 35, "co_vencedor_recorrente_competitivo": 35,
        "sobrepreco": 30, "jogo_planilha_aditivos": 30, "desclassificacao_menor_preco": 30, "triangulacao_emendas": 30, "doador_dispensa": 30, "triangulo_doador_contratado": 30, "ciclos_financeiros": 30, "captura_orcamentaria": 30, "servidor_laranja_baixa_renda": 30, "cancelamento_concorrente_edital": 32,
        "servidor_federal_socio": 25, "modalidade": 25, "estouro_aditivos": 25, "empresa_bebe": 25, "capital_irrisorio": 25, "endereco_compartilhado": 25, "mei_acima_teto": 25, "desconto_predatorio_inexequivel": 25, "empresas_espelho": 25, "servidor_afastado_contratado": 25,
        "socio_filiado_partido": 25,
        "desconto_predatorio_proposta_pncp": 25, "incompatibilidade_cnae_objeto": 25, "licitante_unico_competitivo": 28, "proposta_no_teto_competitivo": 24,
        "concentracao": 22, "concentracao_orgao_fornecedor": 22, "fracionamento": 22, "recorrencia": 22, "acordo_leniencia": 22, "hiperconcentracao_orgao": 22, "rotacao_temporal_carrossel": 22, "salto_quantico_contratos": 22, "fracionamento_mesmo_dia": 22, "inexigibilidade_recorrente": 22, "discrepancia_orcamento_municipal": 22,
        "distancia_geografica_pnae_perecivel": 22,
        "cronologia": 20, "inexigibilidade": 20, "emergencia": 20, "licitante_unico": 20, "doacao_eleitoral": 20, "lei_benford_contratos": 20, "contrato_sem_edital_competitivo": 20, "outliers_preco_compras": 20,
        "relampago": 18, "vigencia": 18, "aditivo_precoce": 18, "carona_srp": 18, "vigencia_retroativa": 18, "morosidade_julgamento": 18,
        "dependencia": 15, "publicacao_fim_de_semana": 15, "proposta_limite_sem_desconto": 15, "homologacao_sem_contrato": 15, "objeto_generico": 15,
    }

    vendor_map: dict[str, Any] = {}
    contract_values: dict[str, float] = {}
    outlier_limit = settings.outlier_threshold_value

    for f in unique_files:
        cat_id = f.stem
        try:
            with open(f, "r", encoding="utf-8") as fp:
                records = json.load(fp)
                if not isinstance(records, list):
                    continue
                for row in records:
                    vendors_in_row = []
                    if row.get("cnpj_empresa_1") or row.get("cnpj_empresa_2"):
                        if row.get("cnpj_empresa_1") or row.get("nome_empresa_1"):
                            vendors_in_row.append({
                                "cnpj": str(row.get("cnpj_empresa_1") or "").strip(),
                                "nome": str(row.get("nome_empresa_1") or "").strip(),
                                "node_id": str(row.get("id_no_empresa_1") or ""),
                                "val": float(row.get("valor_proposta_1") or 0.0),
                            })
                        if row.get("cnpj_empresa_2") or row.get("nome_empresa_2"):
                            vendors_in_row.append({
                                "cnpj": str(row.get("cnpj_empresa_2") or "").strip(),
                                "nome": str(row.get("nome_empresa_2") or "").strip(),
                                "node_id": str(row.get("id_no_empresa_2") or ""),
                                "val": float(row.get("valor_proposta_2") or 0.0),
                            })
                    else:
                        cnpj = str(row.get("cnpj_fornecedor") or row.get("cnpj") or row.get("cnpj_a") or row.get("cnpj_vencedor") or "").strip()
                        raw_nome = str(row.get("nome_fornecedor") or row.get("fornecedor_nome") or row.get("empresa_a") or row.get("fornecedor_a") or row.get("nome_fornecedor_vencedor") or "").strip()
                        nome = raw_nome
                        if nome.lower() in ("fornecedor", "fornecedor desconhecido", "empresa"):
                            nome = ""
                        elif cnpj and nome.lower() == f"fornecedor {cnpj.lower()}":
                            nome = ""
                        elif nome.lower().startswith("fornecedor ") and any(c.isdigit() for c in nome):
                            nome = ""

                        node_id = str(row.get("id_no_fornecedor") or "")
                        val = float(
                            row.get("valor_contrato")
                            or row.get("valor_executado")
                            or row.get("valor_irregular")
                            or row.get("valor_repassado")
                            or row.get("valor_fornecedor")
                            or row.get("valor_total_contratos")
                            or row.get("valor_total_acumulado")
                            or row.get("valor_acumulado_orgao")
                            or row.get("valor_total_contratado")
                            or row.get("total_recebido")
                            or row.get("valor_homologado")
                            or row.get("valor_executado_aditado")
                            or row.get("valor_dispensa")
                            or row.get("valor_adesao")
                            or row.get("valor_estimado")
                            or row.get("valor_a")
                            or row.get("valor_doacao")
                            or row.get("valor_cotas_declaradas")
                            or row.get("valor")
                            or 0.0
                        )
                        vendors_in_row.append({
                            "cnpj": cnpj,
                            "nome": nome,
                            "node_id": node_id,
                            "val": val,
                        })

                    for v_info in vendors_in_row:
                        cnpj = str(v_info["cnpj"])
                        nome = str(v_info["nome"])
                        node_id = str(v_info["node_id"])
                        val = float(v_info["val"])
                        key = cnpj or nome
                        if not key:
                            continue
                        if is_institutional_exempt(cnpj, nome):
                            continue
                        if key not in vendor_map:
                            vendor_map[key] = {
                                "cnpj": cnpj,
                                "nome": nome,
                                "nodeId": node_id,
                                "totalOcorrencias": 0,
                                "anomaliasMap": {},
                                "contratos": set(),
                                "totalSemIdValor": 0.0,
                                "seenSemIdKeys": set(),
                                "datasets": set(),
                                "datas": [],
                                "anos": set(),
                                "hasOutlier": False,
                            }
                        v = vendor_map[key]
                        if not v["nodeId"] and node_id:
                            v["nodeId"] = node_id
                        if nome and not v["nome"]:
                            v["nome"] = nome
                        v["totalOcorrencias"] += 1
                        if cat_id not in v["anomaliasMap"]:
                            v["anomaliasMap"][cat_id] = {"count": 0, "sample": []}
                        v["anomaliasMap"][cat_id]["count"] += 1
                        if len(v["anomaliasMap"][cat_id]["sample"]) < 25:
                            v["anomaliasMap"][cat_id]["sample"].append(row)

                        cid = str(row.get("id_contrato") or row.get("contrato_id") or row.get("codigo_emenda") or row.get("id_edital") or "").strip()
                        ds = infer_contract_dataset(cid, row)
                        if ds:
                            v["datasets"].add(ds)

                        dt = str(row.get("data_assinatura") or row.get("data_contrato") or row.get("data_inicio_vigencia") or row.get("data_publicacao") or "").strip()
                        if dt:
                            v["datas"].append(dt)
                            y = infer_contract_year(dt, cid)
                            if y:
                                v["anos"].add(y)
                        elif cid:
                            y = infer_contract_year("", cid)
                            if y:
                                v["anos"].add(y)

                        # Detecção de outliers com base na chave centralizada de configuração
                        is_row_outlier = (
                            row.get("flag_outlier_extremo") is True
                            or (outlier_limit is not None and val >= outlier_limit)
                        )
                        if is_row_outlier:
                            v["hasOutlier"] = True

                        # Em anomalias topológicas/comunitárias (Louvain, redes de co-licitação, etc.),
                        # o valor retornado é o volume estimado coletivo de editais, e não pagamentos
                        # exclusivos ao fornecedor. Não deve inflar repetidamente o valor financeiro direto.
                        is_cluster_metric = cat_id in (
                            "colusao_cartel_cluster_louvain",
                            "cartel_comunidades",
                            "triade_conluio_triangulo_licitatorio",
                            "rotacao_temporal_carrossel",
                        )

                        if not is_row_outlier and not is_cluster_metric:
                            if cid:
                                v["contratos"].add(cid)
                                if cid not in contract_values or contract_values[cid] < val:
                                    contract_values[cid] = val
                            else:
                                sem_id_key = f"{cat_id}:{row.get('orgao_cnpj')}:{dt}"
                                if sem_id_key not in v["seenSemIdKeys"]:
                                    v["seenSemIdKeys"].add(sem_id_key)
                                    v["totalSemIdValor"] += val
                        elif cid and not is_row_outlier:
                            v["contratos"].add(cid)
        except Exception as e:
            logger.warning("Falha ao ler snapshot %s para agregacao de fornecedores: %s", f, e)

    compiled_list = []
    critical_cnt = 0
    total_occs_all = 0
    unique_vendor_contracts: set[str] = set()

    for v in vendor_map.values():
        val_tot = v["totalSemIdValor"]
        for cid in v["contratos"]:
            val_tot += contract_values.get(cid, 0.0)

        if outlier_limit is not None and val_tot >= outlier_limit:
            v["hasOutlier"] = True

        if not v.get("hasOutlier"):
            unique_vendor_contracts.update(v["contratos"])

        total_occs_all += v["totalOcorrencias"]

        base_score = 0
        anomalias_list = []
        has_sanction = False

        for cat_id, info in v["anomaliasMap"].items():
            w = category_weights.get(cat_id, 15)
            base_score += w
            if cat_id in ("inidoneidade", "sancao_cnep", "sancao_cepim", "emenda_fornecedor_sancionado"):
                has_sanction = True

            # Síntese factual de evidência
            sample_rows = info["sample"]
            evidencias_text = ""
            if sample_rows:
                first_row = sample_rows[0]
                num_c = first_row.get("numero_contrato") or first_row.get("id_contrato") or first_row.get("contrato_id")
                val_c = first_row.get("valor_contrato") or first_row.get("valor_irregular") or first_row.get("valor")
                obj_c = first_row.get("objeto") or first_row.get("descricao")

                parts = []
                if num_c:
                    parts.append(f"Contrato nº {num_c}")
                if val_c and isinstance(val_c, (int, float)) and val_c > 0 and val_c <= 50_000_000_000:
                    parts.append(f"R$ {val_c:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
                if obj_c:
                    parts.append(f"Objeto: {str(obj_c)[:85]}...")

                if parts:
                    evidencias_text = " • ".join(parts)

            if not evidencias_text:
                if info["count"] > 1:
                    evidencias_text = f"{info['count']} ocorrências identificadas nos registros contratuais"
                else:
                    evidencias_text = "Apontamento identificado em registro licitatório/contratual auditado"

            anomalias_list.append({
                "categoryId": cat_id,
                "categoryName": category_names.get(cat_id, cat_id.replace("_", " ").title()),
                "accentColor": macro_colors.get(cat_id, "#0284c7"),
                "count": info["count"],
                "highlightText": evidencias_text,
                "items": info["sample"],
            })

        if v["totalOcorrencias"] > 1:
            base_score += min(20, (v["totalOcorrencias"] - 1) * 6)
        if val_tot >= 1000000:
            base_score += 15
        elif val_tot >= 200000:
            base_score += 10
        elif val_tot >= 50000:
            base_score += 5

        score = min(100, max(15, round(base_score)))
        if score >= 70 or has_sanction:
            nivel = "CRÍTICO"
            critical_cnt += 1
        elif score >= 40:
            nivel = "ALTO"
        else:
            nivel = "MÉDIO"

        primary_dataset = "Compras.gov.br"
        if "PNCP" in v["datasets"]:
            primary_dataset = "PNCP"
        elif "Portal da Transparência" in v["datasets"]:
            primary_dataset = "Portal da Transparência"
        elif v["datasets"]:
            primary_dataset = next(iter(v["datasets"]))

        latest_date = None
        if v["datas"]:
            try:
                sorted_dates = sorted(v["datas"], reverse=True)
                latest_date = sorted_dates[0]
            except Exception:
                latest_date = v["datas"][0]

        latest_year = max(v["anos"]) if v["anos"] else (infer_contract_year(latest_date or "", "") if latest_date else None)

        compiled_list.append({
            "cnpj": v["cnpj"],
            "nome": v["nome"],
            "nodeId": v["nodeId"] if v["nodeId"] else None,
            "scoreRisco": score,
            "nivelRisco": nivel,
            "totalContratosUnicos": max(len(v["contratos"]), 1),
            "totalOcorrencias": v["totalOcorrencias"],
            "valorTotalSobRisco": round(val_tot, 2),
            "contratosIds": list(v["contratos"])[:50],
            "dataset": primary_dataset,
            "datasets": sorted(list(v["datasets"])),
            "dataUltimoContrato": latest_date,
            "ano": latest_year,
            "anomalias": anomalias_list,
            "flagOutlierExtremo": v.get("hasOutlier", False),
        })

    compiled_list.sort(key=lambda x: (x["scoreRisco"], x["valorTotalSobRisco"]), reverse=True)

    total_val_all = sum(
        contract_values[cid]
        for cid in unique_vendor_contracts
        if cid in contract_values and (outlier_limit is None or contract_values[cid] < outlier_limit)
    )

    summary = {
        "totalVendors": len(compiled_list),
        "criticalCount": critical_cnt,
        "totalValueUnderRisk": round(total_val_all, 2),
        "avgAnomaliesPerVendor": f"{total_occs_all / len(compiled_list):.1f}" if compiled_list else "0.0",
    }
    return summary, compiled_list


def compute_and_save_vendor_risk_snapshot(target_dir: Path) -> dict[str, Any]:
    """Consolida os registros das 90 tipologias em uma matriz de risco unificada de fornecedores."""
    summary, compiled_list = build_vendor_risk_dataset(target_dir)

    payload = {
        "summary": summary,
        "total": len(compiled_list),
        "vendors": compiled_list[:3000],
    }

    out_file = target_dir / "fornecedores_risco.json"
    with open(out_file, "w", encoding="utf-8") as fp:
        json.dump(payload, fp, ensure_ascii=False)

    return payload


_VENDOR_SNAPSHOT_CACHE: dict[
    str,
    tuple[int, dict[str, Any], dict[str, dict[str, Any]], dict[str, dict[str, Any]]],
] = {}


def _build_vendor_indexes(
    loaded: dict[str, Any],
) -> tuple[dict[str, dict[str, Any]], dict[str, dict[str, Any]]]:
    by_cnpj: dict[str, dict[str, Any]] = {}
    by_node_id: dict[str, dict[str, Any]] = {}
    for vendor in loaded.get("vendors", []):
        if not isinstance(vendor, dict):
            continue
        v_cnpj = "".join(ch for ch in str(vendor.get("cnpj") or "") if ch.isdigit())
        v_node = str(vendor.get("nodeId") or "").strip()
        if v_cnpj and v_cnpj not in by_cnpj:
            by_cnpj[v_cnpj] = vendor
        if v_node and v_node not in by_node_id:
            by_node_id[v_node] = vendor
    return by_cnpj, by_node_id


def get_consolidated_vendor_risk(version: str = "atual") -> dict[str, Any]:
    """Retorna a matriz consolidada de fornecedores de risco com cache em memória por mtime."""
    base_dir = get_snapshots_dir()
    v_dir = base_dir / version
    if not v_dir.exists():
        # Fallback para atual se a versão solicitada não existir
        v_dir = base_dir / "atual"

    vendor_file = v_dir / "fornecedores_risco.json"
    if vendor_file.exists():
        cache_key = str(vendor_file)
        try:
            mtime_ns = vendor_file.stat().st_mtime_ns
            cached = _VENDOR_SNAPSHOT_CACHE.get(cache_key)
            if cached and cached[0] == mtime_ns:
                return cached[1]
            with open(vendor_file, "r", encoding="utf-8") as fp:
                loaded = json.load(fp)
                if isinstance(loaded, dict):
                    by_cnpj, by_node = _build_vendor_indexes(loaded)
                    _VENDOR_SNAPSHOT_CACHE[cache_key] = (mtime_ns, loaded, by_cnpj, by_node)
                    return loaded
        except Exception as e:
            logger.warning("Erro ao ler %s, recalculando: %s", vendor_file, e)

    # Se ainda não existe, gera instantaneamente e salva
    return compute_and_save_vendor_risk_snapshot(v_dir)


def find_vendor_risk_entry(
    cnpj: str | None,
    node_id: str | None = None,
    version: str = "atual",
) -> dict[str, Any] | None:
    """Busca O(1) de fornecedor na matriz consolidada de risco (SQLite completo + fallback JSON)."""
    try:
        from bracc.services.snapshot_matrix_index_service import find_vendor_risk_entry_sqlite

        sqlite_hit = find_vendor_risk_entry_sqlite(cnpj=cnpj, node_id=node_id, version=version)
        if sqlite_hit is not None:
            return sqlite_hit
    except Exception as e:
        logger.debug("Fallback JSON para find_vendor_risk_entry: %s", e)

    loaded = get_consolidated_vendor_risk(version=version)
    base_dir = get_snapshots_dir()
    v_dir = base_dir / version
    if not v_dir.exists():
        v_dir = base_dir / "atual"
    vendor_file = v_dir / "fornecedores_risco.json"
    cached = _VENDOR_SNAPSHOT_CACHE.get(str(vendor_file))
    if cached:
        by_cnpj, by_node = cached[2], cached[3]
    else:
        by_cnpj, by_node = _build_vendor_indexes(loaded)
    clean_cnpj = "".join(ch for ch in str(cnpj or "") if ch.isdigit())
    if clean_cnpj and clean_cnpj in by_cnpj:
        return by_cnpj[clean_cnpj]
    clean_node = str(node_id or "").strip()
    if clean_node and clean_node in by_node:
        return by_node[clean_node]
    return None
