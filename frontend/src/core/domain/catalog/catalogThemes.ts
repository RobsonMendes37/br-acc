/**
 * @file catalogThemes.ts
 * @description Cores semânticas por trilha e definição dos 6 Macro-Temas normativos (90 regras).
 */
import type { MacroTheme } from "../trilhasTypes";

export const CATEGORY_SOLID_COLORS: Record<string, { bg: string; text: string }> = {
  // Sanções e Impedimentos (7)
  inidoneidade: { bg: "#991b1b", text: "#ffffff" },
  sancao_cnep: { bg: "#b91c1c", text: "#ffffff" },
  sancao_cepim: { bg: "#c2410c", text: "#ffffff" },
  acordo_leniencia: { bg: "#b45309", text: "#ffffff" },
  pep_socio_contratado: { bg: "#dc2626", text: "#ffffff" },
  servidor_punido_socio: { bg: "#be123c", text: "#ffffff" },
  servidor_federal_socio: { bg: "#b91c1c", text: "#ffffff" },
  doacao_eleitoral: { bg: "#ea580c", text: "#ffffff" },

  // Redes Societárias e Vínculos (6)
  conluio_societario: { bg: "#dc2626", text: "#ffffff" },
  empresa_bebe: { bg: "#0284c7", text: "#ffffff" },
  capital_irrisorio: { bg: "#d97706", text: "#ffffff" },
  endereco_compartilhado: { bg: "#b45309", text: "#ffffff" },
  dependencia: { bg: "#047857", text: "#ffffff" },
  concentracao: { bg: "#0f766e", text: "#ffffff" },

  // Prazos e Cronologia (5)
  cronologia: { bg: "#be123c", text: "#ffffff" },
  relampago: { bg: "#0369a1", text: "#ffffff" },
  publicacao_fim_de_semana: { bg: "#d97706", text: "#ffffff" },
  vigencia_retroativa: { bg: "#e11d48", text: "#ffffff" },
  vigencia: { bg: "#0891b2", text: "#ffffff" },

  // Aditivos e Planilhas (5)
  sobrepreco: { bg: "#b45309", text: "#ffffff" },
  estouro_aditivos: { bg: "#c2410c", text: "#ffffff" },
  aditivo_precoce: { bg: "#0284c7", text: "#ffffff" },
  jogo_planilha_aditivos: { bg: "#dc2626", text: "#ffffff" },
  objeto_generico: { bg: "#475569", text: "#ffffff" },

  // Dispensas e Fracionamento (8)
  modalidade: { bg: "#c2410c", text: "#ffffff" },
  fracionamento: { bg: "#b45309", text: "#ffffff" },
  recorrencia: { bg: "#0f766e", text: "#ffffff" },
  emergencia: { bg: "#dc2626", text: "#ffffff" },
  inexigibilidade: { bg: "#d97706", text: "#ffffff" },
  doador_dispensa: { bg: "#be123c", text: "#ffffff" },
  concentracao_orgao_fornecedor: { bg: "#047857", text: "#ffffff" },
  carona_srp: { bg: "#0891b2", text: "#ffffff" },

  // Competitividade e Certames (7)
  licitante_unico: { bg: "#0369a1", text: "#ffffff" },
  cover_bidding: { bg: "#dc2626", text: "#ffffff" },
  proposta_limite_sem_desconto: { bg: "#d97706", text: "#ffffff" },
  desclassificacao_menor_preco: { bg: "#dc2626", text: "#ffffff" },
  lances_padronizados: { bg: "#b91c1c", text: "#ffffff" },
  triangulacao_emendas: { bg: "#be123c", text: "#ffffff" },
  homologacao_sem_contrato: { bg: "#64748b", text: "#ffffff" },

  // Modelos Científicos de Grafos (Filtros 46, 47, 48)
  rotacao_temporal_carrossel: { bg: "#0891b2", text: "#ffffff" },
  hiperconcentracao_orgao: { bg: "#b45309", text: "#ffffff" },
  conluio_cla_familiar: { bg: "#dc2626", text: "#ffffff" },
  operador_central: { bg: "#0d9488", text: "#ffffff" },
  cartel_comunidades: { bg: "#be123c", text: "#ffffff" },
  empresas_espelho: { bg: "#0284c7", text: "#ffffff" },
  conflito_interesses_doacao: { bg: "#ea580c", text: "#ffffff" },
  candidato_socio_contratado: { bg: "#b45309", text: "#ffffff" },
  socio_filiado_partido: { bg: "#047857", text: "#ffffff" },
  triangulo_doador_contratado: { bg: "#dc2626", text: "#ffffff" },
  ciclos_financeiros: { bg: "#047857", text: "#ffffff" },
  outliers_preco_compras: { bg: "#c2410c", text: "#ffffff" },

  // Lote 1: Valores, Limiares e Porte Empresarial (Filtros 49, 50, 51, 52)
  lei_benford_contratos: { bg: "#b45309", text: "#ffffff" },
  mei_acima_teto: { bg: "#dc2626", text: "#ffffff" },
  salto_quantico_contratos: { bg: "#0284c7", text: "#ffffff" },
  contrato_sem_edital_competitivo: { bg: "#be123c", text: "#ffffff" },

  // Lote 2 & 3: Prazos, Fracionamento e Inexigibilidade (Filtros 53, 54, 55, 56)
  morosidade_julgamento: { bg: "#0284c7", text: "#ffffff" },
  fracionamento_mesmo_dia: { bg: "#b45309", text: "#ffffff" },
  desconto_predatorio_inexequivel: { bg: "#dc2626", text: "#ffffff" },
  inexigibilidade_recorrente: { bg: "#c2410c", text: "#ffffff" },
  captura_orcamentaria: { bg: "#0d9488", text: "#ffffff" },
  discrepancia_orcamento_municipal: { bg: "#0284c7", text: "#ffffff" },
  emenda_fornecedor_sancionado: { bg: "#b91c1c", text: "#ffffff" },
  conluio_propostas_socios_comuns: { bg: "#dc2626", text: "#ffffff" },
  servidor_contratado_proprio_orgao: { bg: "#dc2626", text: "#ffffff" },
  autoridade_confianca_socia: { bg: "#dc2626", text: "#ffffff" },
  servidor_laranja_baixa_renda: { bg: "#dc2626", text: "#ffffff" },
  servidor_afastado_contratado: { bg: "#dc2626", text: "#ffffff" },
  // Novas Tipologias (Colunas Órfãs e Ciência de Redes 71-80)
  fornecedor_situacao_inapta_baixada: { bg: "#991b1b", text: "#ffffff" },
  conflito_lotacao_estrita_siape: { bg: "#dc2626", text: "#ffffff" },
  estouro_aditivos_vultoso: { bg: "#c2410c", text: "#ffffff" },
  incompatibilidade_cnae_objeto: { bg: "#059669", text: "#ffffff" },
  servidor_funcao_confianca_fornecedor: { bg: "#b91c1c", text: "#ffffff" },
  distancia_geografica_pnae_perecivel: { bg: "#0891b2", text: "#ffffff" },
  desconto_predatorio_proposta_pncp: { bg: "#ea580c", text: "#ffffff" },
  capital_social_irrisorio_vultoso: { bg: "#d97706", text: "#ffffff" },
  vigencia_efemera_alto_valor: { bg: "#be123c", text: "#ffffff" },
  colusao_cartel_cluster_louvain: { bg: "#0369a1", text: "#ffffff" },
  // Tipologias do 2º Escalão (Expansão 81-85)
  atraso_publicacao_pncp: { bg: "#0284c7", text: "#ffffff" },
  servidor_afastado_atividade_empresarial: { bg: "#dc2626", text: "#ffffff" },
  triade_conluio_triangulo_licitatorio: { bg: "#b45309", text: "#ffffff" },
  operador_ponte_betweenness_centrality: { bg: "#0d9488", text: "#ffffff" },
  servidor_baixa_renda_socio_milionario: { bg: "#dc2626", text: "#ffffff" },
  // Expansão Competitividade PNCP via ENVIOU_PROPOSTA (87-90)
  licitante_unico_competitivo: { bg: "#0d9488", text: "#ffffff" },
  cancelamento_concorrente_edital: { bg: "#dc2626", text: "#ffffff" },
  co_vencedor_recorrente_competitivo: { bg: "#0369a1", text: "#ffffff" },
  proposta_no_teto_competitivo: { bg: "#d97706", text: "#ffffff" },
};

export const MACRO_THEMES: MacroTheme[] = [
  {
    id: "all",
    name: "Todas as Tipologias",
    badge: "90 Regras",
    color: "#0284c7",
    categories: [],
  },
  {
    id: "sancoes",
    name: "Sanções e Impedimentos",
    badge: "18 Tipologias",
    color: "#dc2626",
    categories: [
      "inidoneidade",
      "sancao_cnep",
      "sancao_cepim",
      "acordo_leniencia",
      "pep_socio_contratado",
      "servidor_punido_socio",
      "servidor_federal_socio",
      "doacao_eleitoral",
      "emenda_fornecedor_sancionado",
      "servidor_contratado_proprio_orgao",
      "autoridade_confianca_socia",
      "servidor_afastado_contratado",
      "servidor_gerencia_empresa",
      "pep_violacao_quarentena",
      "fornecedor_situacao_inapta_baixada",
      "conflito_lotacao_estrita_siape",
      "servidor_funcao_confianca_fornecedor",
      "servidor_afastado_atividade_empresarial",
    ],
  },
  {
    id: "societario",
    name: "Redes Societárias e Vínculos",
    badge: "22 Tipologias",
    color: "#059669",
    categories: [
      "conluio_societario",
      "empresa_bebe",
      "capital_irrisorio",
      "endereco_compartilhado",
      "dependencia",
      "concentracao",
      "operador_central",
      "empresas_espelho",
      "conflito_interesses_doacao",
      "conluio_cla_familiar",
      "candidato_socio_contratado",
      "socio_filiado_partido",
      "triangulo_doador_contratado",
      "ciclos_financeiros",
      "mei_acima_teto",
      "salto_quantico_contratos",
      "servidor_laranja_baixa_renda",
      "candidato_contratou_fornecedor_campanha",
      "fraude_beneficio_me_epp",
      "incompatibilidade_cnae_objeto",
      "capital_social_irrisorio_vultoso",
      "servidor_baixa_renda_socio_milionario",
    ],
  },
  {
    id: "prazos",
    name: "Prazos e Cronologia",
    badge: "8 Tipologias",
    color: "#0284c7",
    categories: [
      "cronologia",
      "relampago",
      "publicacao_fim_de_semana",
      "vigencia_retroativa",
      "vigencia",
      "morosidade_julgamento",
      "vigencia_efemera_alto_valor",
      "atraso_publicacao_pncp",
    ],
  },
  {
    id: "aditivos",
    name: "Aditivos e Planilhas",
    badge: "8 Tipologias",
    color: "#ea580c",
    categories: [
      "sobrepreco",
      "estouro_aditivos",
      "aditivo_precoce",
      "jogo_planilha_aditivos",
      "objeto_generico",
      "outliers_preco_compras",
      "discrepancia_orcamento_municipal",
      "estouro_aditivos_vultoso",
    ],
  },
  {
    id: "dispensas",
    name: "Dispensas e Fracionamento",
    badge: "13 Tipologias",
    color: "#d97706",
    categories: [
      "modalidade",
      "fracionamento",
      "recorrencia",
      "emergencia",
      "inexigibilidade",
      "doador_dispensa",
      "concentracao_orgao_fornecedor",
      "carona_srp",
      "hiperconcentracao_orgao",
      "lei_benford_contratos",
      "fracionamento_mesmo_dia",
      "inexigibilidade_recorrente",
      "captura_orcamentaria",
    ],
  },
  {
    id: "competitividade",
    name: "Competitividade e Certames",
    badge: "21 Tipologias",
    color: "#0d9488",
    categories: [
      "licitante_unico",
      "cover_bidding",
      "proposta_limite_sem_desconto",
      "desclassificacao_menor_preco",
      "lances_padronizados",
      "triangulacao_emendas",
      "homologacao_sem_contrato",
      "cartel_comunidades",
      "rotacao_temporal_carrossel",
      "contrato_sem_edital_competitivo",
      "desconto_predatorio_inexequivel",
      "conluio_propostas_socios_comuns",
      "distancia_geografica_pnae_perecivel",
      "desconto_predatorio_proposta_pncp",
      "colusao_cartel_cluster_louvain",
      "triade_conluio_triangulo_licitatorio",
      "operador_ponte_betweenness_centrality",
      "licitante_unico_competitivo",
      "cancelamento_concorrente_edital",
      "co_vencedor_recorrente_competitivo",
      "proposta_no_teto_competitivo",
    ],
  },
];

export const CATEGORY_THEME_MAP: Record<string, MacroTheme> = {};
for (const theme of MACRO_THEMES) {
  if (theme.id === "all") continue;
  for (const catId of theme.categories) {
    CATEGORY_THEME_MAP[catId] = theme;
  }
}

export function getCategoryTheme(categoryId: string): MacroTheme | undefined {
  return CATEGORY_THEME_MAP[categoryId];
}
