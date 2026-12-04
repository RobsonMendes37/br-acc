export interface SnapshotJobStatus {
  running: boolean;
  progress: number;
  total: number;
  current_category: string | null;
  percentage: number;
  started_at: string | null;
  completed_at: string | null;
  duration_sec: number | null;
  error: string | null;
}

export interface SnapshotSummary {
  status: "ready" | "empty";
  job_running: boolean;
  job_status: SnapshotJobStatus;
  counts: Record<string, number>;
  flags_atualizado: Record<string, boolean>;
  hashes: Record<string, string>;
  gerado_em: string | null;
  duracao_total_seg: number | null;
  total_tipologias?: number;
  tipologias_ok?: number;
  mode?: string;
}

export interface TrailRow {
  id_contrato?: string;
  id_edital?: string;
  nome_fornecedor?: string;
  cnpj_fornecedor?: string;
  orgao_nome?: string;
  nome_orgao?: string;
  punicao?: string;
  data_assinatura?: string;
  data_publicacao?: string;
  dias_entre_edital_e_contrato?: number;
  valor_contrato?: number;
  valor_orcado?: number;
  valor_executado?: number;
  acrescimento_percentual?: number;
  ano_referencia?: number;
  valor_irregular?: number;
  total_contratos?: number;
  valor_total_acumulado?: number;
  taxa_concentracao?: string;
  objeto?: string;
  objeto_contrato?: string;
  id_no_contrato?: string;
  id_no_fornecedor?: string;
  id_no_edital?: string;
  [key: string]: unknown;
}

export interface LegalSourceLink {
  label: string;
  kind: "lei" | "sumula" | "acordao" | "norma" | "guia";
  url: string;
}

export interface AnomalyCategoryConfig {
  id: string;
  endpoint: string;
  name: string;
  tag: string;
  shortSummary: string;
  legalBasis: string;
  fullLaw: string;
  detailedDescription: string;
  graphCriterion: string;
  controlGuidance: string;
  legalSources?: LegalSourceLink[];
  accentColor: string;
}

export interface MacroTheme {
  id: string;
  name: string;
  badge: string;
  color: string;
  categories: string[];
}

export interface ContractRiskProfile {
  idContrato: string;
  orgaoNome: string;
  orgaoCnpj: string;
  fornecedorNome: string;
  fornecedorCnpj: string;
  valorContrato: number;
  dataAssinatura?: string | null;
  ano?: number | null;
  dataset: string;
  objeto?: string | null;
  scoreRisco: number;
  nivelRisco: "CRÍTICO" | "ALTO" | "MÉDIO" | "BAIXO";
  totalTipologias: number;
  anomalias: Array<{
    categoryId: string;
    categoryName: string;
    accentColor: string;
    count: number;
    highlightText?: string;
    items?: TrailRow[];
  }>;
  nodeId?: string | null;
}

export interface ContractRiskResponse {
  summary: {
    totalContracts: number;
    criticalCount: number;
    totalValueUnderRisk: number;
    avgAnomaliesPerContract: string;
  };
  total: number;
  items?: ContractRiskProfile[];
  contracts?: ContractRiskProfile[];
}

export interface VendorRiskProfile {
  cnpj: string;
  nome: string;
  nodeId?: string;
  totalOcorrencias: number;
  totalContratosUnicos: number;
  valorTotalSobRisco: number;
  scoreRisco: number;
  nivelRisco: "CRÍTICO" | "ALTO" | "MÉDIO";
  contratosIds?: string[];
  dataset?: string;
  anomalias: Array<{
    categoryId: string;
    categoryName: string;
    accentColor: string;
    count: number;
    highlightText?: string;
    items: TrailRow[];
  }>;
}
