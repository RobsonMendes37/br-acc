export interface SourceAttribution {
  database: string;
  record_id?: string | null;
  extracted_at?: string | null;
}

export interface SearchResult {
  id: string;
  name: string;
  type: string;
  document?: string | null;
  properties?: Record<string, string | number | boolean | null>;
  sources: SourceAttribution[];
  score: number;
  exposure_tier?: string;
}

export interface SearchResponse {
  results: SearchResult[];
  total: number;
  page: number;
  size: number;
}

export interface EntityDetail {
  id: string;
  type: string;
  properties: Record<string, string | number | boolean | null>;
  sources: SourceAttribution[];
  is_pep: boolean;
}

export interface GraphNode {
  id: string;
  label: string;
  type: string;
  document_id?: string | null;
  properties: Record<string, unknown>;
  sources: SourceAttribution[];
}

export interface GraphEdge {
  id: string;
  source: string;
  target: string;
  type: string;
  properties: Record<string, unknown>;
  confidence: number;
  sources: SourceAttribution[];
}

export interface GraphData {
  nodes: GraphNode[];
  edges: GraphEdge[];
  center_id?: string;
}

export interface AnomalyItem {
  id: string;
  tipo: string;
  titulo: string;
  gravidade: "CRITICA" | "ALTA" | "MEDIA";
  explicacao_fato: string;
  fundamentacao_legal: string;
  nos_envolvidos: string[];
  detalhes?: Record<string, unknown>;
}

export interface CguLakehouseFinding {
  report_id: number;
  cnpj: string;
  entity_name?: string | null;
  prompt_version?: string | null;
  entity_role_llm: string;
  cgu_status: string;
  typologies: string[];
  damage_brl: number;
  literal_quote: string;
  quote_verified: boolean;
  confidence: number;
  judge_rationale?: string | null;
  bracc_aligned_trails: string[];
  title: string;
  audited_unit: string;
  uf: string;
  published_year?: number | null;
  published_date?: string | null;
}

export interface CguLakehouseDossierSummary {
  queried_cnpj?: string | null;
  entity_name?: string | null;
  confirmed_targets_count: number;
  total_judgments_count: number;
  v53_targets_count: number;
  max_damage_brl: number;
  bracc_aligned_trails: string[];
  has_confirmed_cgu_finding: boolean;
  confirmed_findings: CguLakehouseFinding[];
}

export interface CguLakehouseTargetItem {
  report_id: number;
  cnpj: string;
  entity_name?: string | null;
  prompt_version?: string | null;
  entity_role_llm: string;
  typologies: string[];
  bracc_aligned_trails: string[];
  cgu_status: string;
  damage_brl: number;
  literal_quote: string;
  quote_verified: boolean;
  confidence: number;
  title?: string | null;
  audited_unit?: string | null;
  uf?: string | null;
  published_date?: string | null;
  published_year?: number | null;
  in_bracc_graph: boolean;
  bracc_node_id?: string | null;
  match_status: "CONFIRMADO_AMBOS" | "SOMENTE_CGU";
}

export interface HybridMlFactor {
  feature: string;
  label: string;
  valor: number;
  contribuicao_logit: number;
}

export interface EntityDiagnosticResponse {
  target_id: string;
  target_labels: string[];
  target_name: string;
  total_anomalias: number;
  score_risco: "CRITICO" | "ALTO" | "MEDIO" | "BAIXO";
  score_ponderado?: number;
  score_risco_calibrado?: "CRITICO" | "ALTO" | "MEDIO" | "BAIXO";
  score_detalhes?: Record<string, number>;
  score_hibrido_ml?: number | null;
  score_hibrido_ml_calibrado?: number | null;
  score_ensemble?: number | null;
  ml_top_fatores?: HybridMlFactor[];
  score_operacional_com_cgu?: number | null;
  cgu_lakehouse?: CguLakehouseDossierSummary | null;
  anomalias: AnomalyItem[];
  anomalous_node_ids: string[];
}

export interface PatternInfo {
  id: string;
  name_pt: string;
  name_en: string;
  description_pt: string;
  description_en: string;
}

export interface PatternResult {
  pattern_id: string;
  pattern_name: string;
  description: string;
  data: Record<string, unknown>;
  entity_ids: string[];
  sources: { database: string }[];
}

export interface BaselineMetrics {
  company_name: string;
  company_cnpj: string;
  company_id: string;
  contract_count: number;
  total_value: number;
  peer_count: number;
  peer_avg_contracts: number;
  peer_avg_value: number;
  contract_ratio: number;
  value_ratio: number;
  comparison_dimension: string;
  comparison_key: string;
}

export interface Investigation {
  id: string;
  title: string;
  description: string;
  created_at: string;
  updated_at: string;
  entity_ids: string[];
  share_token: string | null;
  share_expires_at: string | null;
}

export interface Annotation {
  id: string;
  entity_id: string;
  investigation_id: string;
  text: string;
  created_at: string;
}

export interface Tag {
  id: string;
  investigation_id: string;
  name: string;
  color: string;
}

export interface ExposureFactor {
  name: string;
  value: number;
  percentile: number;
  weight: number;
  sources: string[];
}

export interface ExposureResponse {
  entity_id: string;
  /** Índice de exposição na escala 0–100 (conforme backend score_service.py / intelligence_provider.py). */
  exposure_index: number;
  factors: ExposureFactor[];
  peer_group: string;
  peer_count: number;
  sources: SourceAttribution[];
}

export interface TimelineEvent {
  id: string;
  date: string;
  label: string;
  entity_type: string;
  properties: Record<string, unknown>;
  sources: SourceAttribution[];
}

export interface BatchDiagnosticItem {
  target_id: string;
  total_anomalias: number;
  score_risco: "CRITICO" | "ALTO" | "MEDIO" | "BAIXO";
  score_ponderado?: number;
  score_risco_calibrado?: "CRITICO" | "ALTO" | "MEDIO" | "BAIXO";
  tags: string[];
  anomalias_resumo: Array<Record<string, string>>;
}

export interface GroundingVerification {
  fatos_verificados: number;
  fatos_totais: number;
  taxa_ancoragem: number;
  secoes_completas: number;
  linguagem_neutra: boolean;
  alertas_divergencia: string[];
  termos_acusatorios: string[];
}

export interface GraphRAGChatTurn {
  role: "user" | "assistant";
  content: string;
}

export interface AIAuditReportResponse {
  target_id: string;
  target_name: string;
  target_labels: string[];
  score_risco: "CRITICO" | "ALTO" | "MEDIO" | "BAIXO";
  total_anomalias_grafo: number;
  parecer_markdown: string;
  modelo_utilizado: string;
  data_emissao: string;
  tempo_geracao_segundos: number;
  nos_citados?: Array<{ id: string; label: string; nome: string; tipo: string }>;
  request_id?: string;
  verificacao_ancoragem?: GroundingVerification;
  contexto_subgrafo?: Record<string, unknown>;
  perguntas_sugeridas?: string[];
  tokens_prompt?: number;
  tokens_saida?: number;
  via_gateway?: boolean;
  fallback_acionado?: boolean;
  fallback_motivo?: string | null;
}

export interface AIAuditChatResponse {
  target_id: string;
  target_name: string;
  question: string;
  answer_markdown: string;
  modelo_utilizado: string;
  data_emissao: string;
  tempo_geracao_segundos: number;
  request_id?: string;
  verificacao_ancoragem?: GroundingVerification;
  nos_citados?: Array<{ id: string; label: string; nome: string; tipo: string }>;
  perguntas_sugeridas?: string[];
  tokens_prompt?: number;
  tokens_saida?: number;
  via_gateway?: boolean;
  fallback_acionado?: boolean;
  fallback_motivo?: string | null;
}

export interface DatasetItem {
  id: string;
  name: string;
  description: string;
  category: string;
  resumable: boolean;
  periodicity: string;
  files_count: number;
  size_mb?: number;
  size_formatted: string;
  last_modified: string | null;
  status: "SINCRONIZADO" | "PENDENTE_DOWNLOAD";
  sha256_hash?: string | null;
  missing_months_count?: number;
}

export interface DatasetStatusResponse {
  datasets: DatasetItem[];
  total_datasets: number;
  downloaded_count: number;
  missing_count: number;
  total_disk_formatted: string;
  sync_in_progress: boolean;
  last_checkpoint_hash?: string | null;
  last_sync_timestamp?: string | null;
}

export interface DatasetSyncStatus {
  running: boolean;
  stage: string;
  percentage: number;
  current_dataset: string | null;
  records_downloaded: number;
  completed_at: string | null;
  error: string | null;
  log: string[];
}

export interface StatsResponse {
  total_nodes: number;
  total_relationships: number;
  person_count: number;
  company_count: number;
  contract_count: number;
  sanction_count: number;
  data_sources: number;
}

export interface DatasetHistoryItem {
  id: string;
  timestamp: string;
  scope_label: string;
  status: "SUCESSO" | "ERRO" | "PARCIAL";
  datasets: string[];
  records_downloaded: number;
  duration_sec: number;
  checkpoint_hash: string;
}

export interface FutureTrailItem {
  id: string;
  codigo: string;
  arquivo_cypher: string;
  titulo: string;
  status: string;
  prevalencia_cgu_v22: string;
  exemplos_relatorios_cgu: string[];
  fundamentacao_legal: string;
  mecanismo_cgu: string;
  fontes_necessarias: string[];
  limitacao_atual_bracc: string;
  cypher_blueprint?: string;
}

export interface FutureTrailsResponse {
  versao: string;
  status: string;
  origem_empirica?: string;
  total: number;
  trilhas: FutureTrailItem[];
}
