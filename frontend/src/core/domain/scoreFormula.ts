import { SCORE_SLICE_PALETTE } from "@/shared/theme/designTokens";
import type { VendorRiskProfile } from "./trilhasTypes";

/** Pesos reais extraídos do motor de agregação de fornecedores em snapshot_service.py (0–100). */
export const CATEGORY_WEIGHTS: Record<string, number> = {
  inidoneidade: 45,
  sancao_cnep: 45,
  emenda_fornecedor_sancionado: 45,
  pep_socio_contratado: 40,
  conluio_societario: 40,
  cover_bidding: 40,
  candidato_socio_contratado: 40,
  cartel_comunidades: 40,
  servidor_contratado_proprio_orgao: 40,
  servidor_punido_socio: 35,
  sancao_cepim: 35,
  lances_padronizados: 35,
  conluio_propostas_socios_comuns: 35,
  conluio_cla_familiar: 35,
  autoridade_confianca_socia: 35,
  triade_conluio_triangulo_licitatorio: 35,
  colusao_cartel_cluster_louvain: 35,
  co_vencedor_recorrente_competitivo: 35,
  sobrepreco: 30,
  jogo_planilha_aditivos: 30,
  desclassificacao_menor_preco: 30,
  triangulacao_emendas: 30,
  doador_dispensa: 30,
  triangulo_doador_contratado: 30,
  ciclos_financeiros: 30,
  captura_orcamentaria: 30,
  servidor_laranja_baixa_renda: 30,
  cancelamento_concorrente_edital: 32,
  servidor_federal_socio: 25,
  modalidade: 25,
  estouro_aditivos: 25,
  empresa_bebe: 25,
  capital_irrisorio: 25,
  endereco_compartilhado: 25,
  mei_acima_teto: 25,
  desconto_predatorio_inexequivel: 25,
  empresas_espelho: 25,
  servidor_afastado_contratado: 25,
  socio_filiado_partido: 25,
  desconto_predatorio_proposta_pncp: 25,
  incompatibilidade_cnae_objeto: 25,
  licitante_unico_competitivo: 28,
  proposta_no_teto_competitivo: 24,
  concentracao: 22,
  concentracao_orgao_fornecedor: 22,
  fracionamento: 22,
  recorrencia: 22,
  acordo_leniencia: 22,
  hiperconcentracao_orgao: 22,
  rotacao_temporal_carrossel: 22,
  salto_quantico_contratos: 22,
  fracionamento_mesmo_dia: 22,
  inexigibilidade_recorrente: 22,
  discrepancia_orcamento_municipal: 22,
  distancia_geografica_pnae_perecivel: 22,
  cronologia: 20,
  inexigibilidade: 20,
  emergencia: 20,
  licitante_unico: 20,
  doacao_eleitoral: 20,
  lei_benford_contratos: 20,
  contrato_sem_edital_competitivo: 20,
  outliers_preco_compras: 20,
  relampago: 18,
  vigencia: 18,
  aditivo_precoce: 18,
  carona_srp: 18,
  vigencia_retroativa: 18,
  morosidade_julgamento: 18,
  dependencia: 15,
  publicacao_fim_de_semana: 15,
  proposta_limite_sem_desconto: 15,
  homologacao_sem_contrato: 15,
  objeto_generico: 15,
};

export const SCORE_WEIGHT_TIERS: Array<{
  tier: string;
  points: string;
  description: string;
  examples: string;
}> = [
  {
    tier: "Sanções Diretas e Impedimentos Legais",
    points: "+45 pts",
    description: "Impedimento formal de contratar com a Administração Pública ou fraude sancionada.",
    examples: "Inidoneidade CEIS (+45), CNEP (+45), Emenda a Sancionado (+45), CEPIM (+35)",
  },
  {
    tier: "Conluio Societário & Conflito de Interesses",
    points: "+35 a +40 pts",
    description: "Vínculos ocultos em QSA, agentes públicos, PEP ou coordenação de cartel em grafos.",
    examples: "PEP Sócio (+40), Conluio Societário (+40), Cover Bidding (+40), Cluster Louvain (+35)",
  },
  {
    tier: "Sobrepreço, Captura Orçamentária & Laranjas",
    points: "+30 pts",
    description: "Distorção grave de preços, direcionamento orçamentário ou sócio incompatível.",
    examples: "Sobrepreço (+30), Captura Orçamentária (+30), Jogo de Planilha (+30), Laranja SIAPE (+30)",
  },
  {
    tier: "Capacidade Operacional, Aditivos & Modalidades",
    points: "+22 a +25 pts",
    description: "Empresa sem lastro, estouro legal de aditivos (>25%), fracionamento ou salto abrupto.",
    examples: "Empresa Bebê (+25), Capital Irrisório (+25), MEI Acima do Teto (+25), Salto Quântico (+22)",
  },
  {
    tier: "Competitividade, Cronologia & Sinais Estatísticos",
    points: "+15 a +20 pts",
    description: "Licitante único no certame, outlier estatístico de preço, prazos exíguos ou cronologia reversa.",
    examples: "Licitante Único (+20), Outlier Preço Compras (+20), Cronologia Reversa (+20), Relâmpago (+18)",
  },
];

export interface ScoreBreakdownItem {
  key: string;
  label: string;
  points: number;
  sharePct: number;
  color: string;
}

/** Decompõe proporcionalmente a composição do Score (0–100) de um fornecedor pelas suas tipologias e multiplicadores. */
export function computeVendorScoreBreakdown(vendor: VendorRiskProfile): {
  rawTotal: number;
  cappedScore: number;
  items: ScoreBreakdownItem[];
} {
  const parts: Array<{ key: string; label: string; points: number }> = [];

  for (const a of vendor.anomalias) {
    const w = CATEGORY_WEIGHTS[a.categoryId] ?? 15;
    parts.push({ key: a.categoryId, label: a.categoryName, points: w });
  }

  const recurrencePts =
    vendor.totalOcorrencias > 1 ? Math.min(20, (vendor.totalOcorrencias - 1) * 6) : 0;
  if (recurrencePts > 0) {
    parts.push({
      key: "_reincidencia",
      label: `Bônus Reincidência (${vendor.totalOcorrencias} ocorr.)`,
      points: recurrencePts,
    });
  }

  const val = vendor.valorTotalSobRisco || 0;
  const materialityPts = val >= 1_000_000 ? 15 : val >= 200_000 ? 10 : val >= 50_000 ? 5 : 0;
  if (materialityPts > 0) {
    parts.push({
      key: "_materialidade",
      label: "Bônus Materialidade Financeira",
      points: materialityPts,
    });
  }

  const rawTotal = parts.reduce((acc, p) => acc + p.points, 0) || vendor.scoreRisco || 1;
  const items: ScoreBreakdownItem[] = parts.map((p, idx) => ({
    ...p,
    sharePct: Math.round((p.points / rawTotal) * 100),
    color: SCORE_SLICE_PALETTE[idx % SCORE_SLICE_PALETTE.length]!,
  }));

  return {
    rawTotal,
    cappedScore: Math.min(100, vendor.scoreRisco),
    items,
  };
}
