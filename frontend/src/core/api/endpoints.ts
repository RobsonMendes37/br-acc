import { apiFetch, apiFetchBlob } from "./httpClient";
import type {
  AIAuditChatResponse,
  AIAuditReportResponse,
  Annotation,
  BaselineMetrics,
  BatchDiagnosticItem,
  CguLakehouseDossierSummary,
  CguLakehouseTargetItem,
  DatasetHistoryItem,
  DatasetStatusResponse,
  DatasetSyncStatus,
  EntityDetail,
  EntityDiagnosticResponse,
  ExposureResponse,
  FutureTrailsResponse,
  GraphData,
  GraphRAGChatTurn,
  Investigation,
  PatternInfo,
  PatternResult,
  SearchResponse,
  StatsResponse,
  Tag,
  TimelineEvent,
} from "./types";
import type {
  ContractRiskProfile,
  ContractRiskResponse,
  SnapshotJobStatus,
  SnapshotSummary,
  TrailRow,
  VendorRiskProfile,
} from "../domain/trilhasTypes";

export function searchEntities(query: string, type?: string, page = 1, size = 20) {
  const params = new URLSearchParams({ q: query, page: String(page), size: String(size) });
  if (type && type !== "all") params.set("type", type);
  return apiFetch<SearchResponse>(`/api/v1/search?${params}`);
}

export const getEntity = (id: string) => apiFetch<EntityDetail>(`/api/v1/entity/${encodeURIComponent(id)}`);
export const getEntityByElementId = (id: string) =>
  apiFetch<EntityDetail>(`/api/v1/entity/by-element-id/${encodeURIComponent(id)}`);

export function getGraphData(entityId: string, depth = 1, types?: string[], signal?: AbortSignal) {
  const params = new URLSearchParams({ depth: String(depth) });
  if (types?.length) params.set("entity_types", types.join(","));
  return apiFetch<GraphData>(`/api/v1/graph/${encodeURIComponent(entityId)}?${params}`, { signal });
}

export const getEntityExposure = (entityId: string) =>
  apiFetch<ExposureResponse>(`/api/v1/entity/${encodeURIComponent(entityId)}/exposure`);

export const getEntityTimeline = (entityId: string, cursor?: string, limit = 50) => {
  const params = new URLSearchParams({ limit: String(limit) });
  if (cursor) params.set("cursor", cursor);
  return apiFetch<{ entity_id: string; events: TimelineEvent[]; total: number; next_cursor: string | null }>(
    `/api/v1/entity/${encodeURIComponent(entityId)}/timeline?${params}`,
  );
};

export const getEntityDiagnostic = (entityId: string, includeCgu = true) =>
  apiFetch<EntityDiagnosticResponse>(
    `/api/v1/tcc/diagnostico/${encodeURIComponent(entityId)}?include_cgu=${includeCgu ? "true" : "false"}`,
  );

export const getFutureTrails = (incluirCypher = false) =>
  apiFetch<FutureTrailsResponse>(
    `/api/v1/tcc/trilhas-futuras?incluir_cypher=${incluirCypher ? "true" : "false"}`,
  );

export function getCguLakehouseTargets(params?: {
  limit?: number;
  offset?: number;
  uf?: string;
  year?: number;
  prompt_version?: string;
}) {
  const qs = new URLSearchParams();
  if (params?.limit) qs.set("limit", String(params.limit));
  if (params?.offset) qs.set("offset", String(params.offset));
  if (params?.uf) qs.set("uf", params.uf);
  if (params?.year) qs.set("year", String(params.year));
  if (params?.prompt_version) qs.set("prompt_version", params.prompt_version);
  const suffix = qs.toString() ? `?${qs.toString()}` : "";
  return apiFetch<{
    data: CguLakehouseTargetItem[];
    count: number;
    summary?: { total: number; confirmed_both: number; only_cgu: number };
  }>(`/api/v1/tcc/cgu-lakehouse/targets${suffix}`);
}

export const getCguLakehouseCompany = (cnpj: string) =>
  apiFetch<CguLakehouseDossierSummary & { found: boolean }>(
    `/api/v1/tcc/cgu-lakehouse/company/${encodeURIComponent(cnpj)}`,
  );

export const getBatchDiagnostics = (entityIds: string[]) =>
  apiFetch<Record<string, BatchDiagnosticItem>>("/api/v1/tcc/diagnostico/batch", {
    method: "POST",
    body: JSON.stringify({ entity_ids: entityIds.slice(0, 50) }),
  });

export const getAIAuditReport = (
  entityId: string,
  context?: Record<string, unknown>,
  modeloPreferido?: string,
) => {
  const payload =
    modeloPreferido && modeloPreferido !== "auto"
      ? { ...(context ?? {}), modelo_preferido: modeloPreferido }
      : context;
  return apiFetch<AIAuditReportResponse>(`/api/v1/tcc/auditor-virtual/${encodeURIComponent(entityId)}`, {
    method: "POST",
    ...(payload ? { body: JSON.stringify(payload) } : {}),
  });
};

export const postAIAuditChat = (payload: {
  entity_id: string;
  question: string;
  history?: GraphRAGChatTurn[];
  modelo_preferido?: string;
  context?: Record<string, unknown>;
}) =>
  apiFetch<AIAuditChatResponse>("/api/v1/tcc/auditor-virtual/chat", {
    method: "POST",
    body: JSON.stringify(payload),
  });

export interface VendorsFacets {
  availableDatasets: string[];
  availableYears: number[];
  detectedCategories: Array<[string, string]>;
  topEntityRef?: string;
}

export interface VendorsDashboardPayload {
  summary: {
    totalVendors: number;
    criticalCount: number;
    totalValueUnderRisk: number;
    avgAnomaliesPerVendor?: string;
  };
  globalSummary?: {
    totalVendors: number;
    criticalCount: number;
    totalValueUnderRisk: number;
    avgAnomaliesPerVendor?: string;
  };
  total: number;
  totalUnfiltered?: number;
  facets?: VendorsFacets;
  topEntityRef?: string;
}

export interface VendorsPaginatedPayload extends VendorsDashboardPayload {
  items: VendorRiskProfile[];
  page: number;
  page_size: number;
  total_pages: number;
}

export interface ContractsFacets {
  availableDatasets: string[];
  availableYears: number[];
  detectedCategories: Array<[string, string]>;
  showOlderOption?: boolean;
}

export interface ContractsDashboardPayload {
  summary: {
    totalContracts: number;
    criticalCount: number;
    totalValueUnderRisk: number;
    avgAnomaliesPerContract?: string;
  };
  globalSummary?: {
    totalContracts: number;
    criticalCount: number;
    totalValueUnderRisk: number;
    avgAnomaliesPerContract?: string;
  };
  total: number;
  totalUnfiltered?: number;
  facets?: ContractsFacets;
}

export interface ContractsPaginatedPayload extends ContractsDashboardPayload {
  items: ContractRiskProfile[];
  page: number;
  page_size: number;
  total_pages: number;
}

export interface VendorQueryParams {
  page?: number;
  page_size?: number;
  search?: string;
  family?: string;
  risks?: string[];
  datasets?: string[];
  category?: string;
  year?: string;
  sort?: string;
  include_facets?: boolean;
}

export interface ContractQueryParams {
  page?: number;
  page_size?: number;
  search?: string;
  risk?: string;
  datasets?: string[];
  year?: string;
  category?: string;
  value_ranges?: string[];
  sort?: string;
  include_facets?: boolean;
}

function buildVendorSearchParams(params: VendorQueryParams = {}): URLSearchParams {
  const qs = new URLSearchParams();
  if (params.page) qs.set("page", String(params.page));
  if (params.page_size) qs.set("page_size", String(params.page_size));
  if (params.search?.trim()) qs.set("search", params.search.trim());
  if (params.family && params.family !== "ALL") qs.set("family", params.family);
  if (params.risks?.length) qs.set("risks", params.risks.join(","));
  if (params.datasets?.length) qs.set("datasets", params.datasets.join(","));
  if (params.category && params.category !== "ALL") qs.set("category", params.category);
  if (params.year && params.year !== "ALL") qs.set("year", params.year);
  if (params.sort) qs.set("sort", params.sort);
  if (params.include_facets) qs.set("include_facets", "true");
  return qs;
}

function buildContractSearchParams(params: ContractQueryParams = {}): URLSearchParams {
  const qs = new URLSearchParams();
  if (params.page) qs.set("page", String(params.page));
  if (params.page_size) qs.set("page_size", String(params.page_size));
  if (params.search?.trim()) qs.set("search", params.search.trim());
  if (params.risk && params.risk !== "ALL") qs.set("risk", params.risk);
  if (params.datasets?.length) qs.set("datasets", params.datasets.join(","));
  if (params.year && params.year !== "ALL") qs.set("year", params.year);
  if (params.category && params.category !== "ALL") qs.set("category", params.category);
  if (params.value_ranges?.length) qs.set("value_ranges", params.value_ranges.join(","));
  if (params.sort) qs.set("sort", params.sort);
  if (params.include_facets) qs.set("include_facets", "true");
  return qs;
}

export const getSnapshotSummary = () => apiFetch<SnapshotSummary>("/api/v1/tcc/snapshots/resumo");

export const getVendorsDashboard = (params?: VendorQueryParams, signal?: AbortSignal) => {
  const qs = buildVendorSearchParams(params);
  const suffix = qs.toString() ? `?${qs.toString()}` : "";
  return apiFetch<VendorsDashboardPayload>(`/api/v1/tcc/snapshots/fornecedores/dashboard${suffix}`, { signal });
};

export const getVendorsPaginated = (params: VendorQueryParams = {}, signal?: AbortSignal) => {
  const qs = buildVendorSearchParams({ page: 1, page_size: 25, ...params });
  return apiFetch<VendorsPaginatedPayload>(`/api/v1/tcc/snapshots/fornecedores?${qs.toString()}`, { signal });
};

export const getVendorDetail = (params: { cnpj?: string; nodeId?: string }) => {
  const qs = new URLSearchParams();
  if (params.cnpj) qs.set("cnpj", params.cnpj);
  if (params.nodeId) qs.set("node_id", params.nodeId);
  return apiFetch<VendorRiskProfile>(`/api/v1/tcc/snapshots/fornecedores/detalhe?${qs.toString()}`);
};

export const exportVendorsCsvBlob = (
  params: VendorQueryParams & { delimiter?: ";" | ","; filename?: string; auditNote?: string; columns?: string[] },
) => {
  const qs = buildVendorSearchParams(params);
  if (params.delimiter) qs.set("delimiter", params.delimiter);
  if (params.filename) qs.set("filename", params.filename);
  if (params.auditNote) qs.set("audit_note", params.auditNote);
  if (params.columns?.length) qs.set("columns", params.columns.join(","));
  return apiFetchBlob(`/api/v1/tcc/snapshots/fornecedores/export?${qs.toString()}`);
};

export const getContractsDashboard = (params?: ContractQueryParams, signal?: AbortSignal) => {
  const qs = buildContractSearchParams(params);
  const suffix = qs.toString() ? `?${qs.toString()}` : "";
  return apiFetch<ContractsDashboardPayload>(`/api/v1/tcc/snapshots/contratos/dashboard${suffix}`, { signal });
};

export const getContractsPaginated = (params: ContractQueryParams = {}, signal?: AbortSignal) => {
  const qs = buildContractSearchParams({ page: 1, page_size: 25, ...params });
  return apiFetch<ContractsPaginatedPayload>(`/api/v1/tcc/snapshots/contratos?${qs.toString()}`, { signal });
};

export const getContractDetail = (contractId: string) =>
  apiFetch<ContractRiskProfile>(`/api/v1/tcc/snapshots/contratos/detalhe?id=${encodeURIComponent(contractId)}`);

export const exportContractsCsvBlob = (
  params: ContractQueryParams & { delimiter?: ";" | ","; filename?: string; auditNote?: string; columns?: string[] },
) => {
  const qs = buildContractSearchParams(params);
  if (params.delimiter) qs.set("delimiter", params.delimiter);
  if (params.filename) qs.set("filename", params.filename);
  if (params.auditNote) qs.set("audit_note", params.auditNote);
  if (params.columns?.length) qs.set("columns", params.columns.join(","));
  return apiFetchBlob(`/api/v1/tcc/snapshots/contratos/export?${qs.toString()}`);
};

export const getVendorSnapshot = () =>
  apiFetch<{
    items?: Array<Record<string, unknown>>;
    vendors?: Array<Record<string, unknown>>;
    total?: number;
    summary?: {
      totalVendors?: number;
      criticalCount?: number;
      totalValueUnderRisk?: number;
      avgAnomaliesPerVendor?: string;
    };
  }>("/api/v1/tcc/snapshots/fornecedores?page=1&page_size=25");

export const getContractSnapshot = () =>
  apiFetch<ContractRiskResponse>("/api/v1/tcc/snapshots/contratos?page=1&page_size=25");
export const getTrailRows = (trailId: string) =>
  apiFetch<{ items: TrailRow[]; total: number; total_unfiltered?: number }>(
    `/api/v1/tcc/snapshots/${encodeURIComponent(trailId)}?page_size=500`,
  );
export const triggerSnapshotRecalc = () => apiFetch<void>("/api/v1/tcc/snapshots/atualizar", { method: "POST" });
export const getSnapshotJobStatus = () => apiFetch<SnapshotJobStatus>("/api/v1/tcc/snapshots/status");

export const listPatterns = () => apiFetch<{ patterns: PatternInfo[] }>("/api/v1/patterns/");
export const getEntityPatterns = (entityId: string, lang = "pt") =>
  apiFetch<{ entity_id: string | null; patterns: PatternResult[]; total: number }>(
    `/api/v1/patterns/${encodeURIComponent(entityId)}?lang=${lang}`,
  );
export const getBaseline = (entityId: string) =>
  apiFetch<{ entity_id: string; comparisons: BaselineMetrics[]; total: number }>(
    `/api/v1/baseline/${encodeURIComponent(entityId)}`,
  );

export const getStats = () => apiFetch<StatsResponse>("/api/v1/meta/stats");
export const getHealthStatus = () => apiFetch<{ status: string }>("/api/v1/meta/health");

export const listInvestigations = (page = 1, size = 50) =>
  apiFetch<{ investigations: Investigation[]; total: number }>(`/api/v1/investigations/?page=${page}&size=${size}`);
export const getInvestigation = (id: string) => apiFetch<Investigation>(`/api/v1/investigations/${encodeURIComponent(id)}`);
export const createInvestigation = (title: string, description = "") =>
  apiFetch<Investigation>("/api/v1/investigations/", {
    method: "POST",
    body: JSON.stringify({ title, description }),
  });
export const updateInvestigation = (id: string, data: { title?: string; description?: string }) =>
  apiFetch<Investigation>(`/api/v1/investigations/${encodeURIComponent(id)}`, {
    method: "PATCH",
    body: JSON.stringify(data),
  });
export const deleteInvestigation = (id: string) =>
  apiFetch<void>(`/api/v1/investigations/${encodeURIComponent(id)}`, { method: "DELETE" });
export const addEntityToInvestigation = (investigationId: string, entityId: string) =>
  apiFetch<void>(`/api/v1/investigations/${encodeURIComponent(investigationId)}/entities/${encodeURIComponent(entityId)}`, {
    method: "POST",
  });
export const removeEntityFromInvestigation = (investigationId: string, entityId: string) =>
  apiFetch<void>(`/api/v1/investigations/${encodeURIComponent(investigationId)}/entities/${encodeURIComponent(entityId)}`, {
    method: "DELETE",
  });
export const listAnnotations = (invId: string) =>
  apiFetch<Annotation[]>(`/api/v1/investigations/${encodeURIComponent(invId)}/annotations`);
export const createAnnotation = (invId: string, entityId: string, text: string) =>
  apiFetch<Annotation>(`/api/v1/investigations/${encodeURIComponent(invId)}/annotations`, {
    method: "POST",
    body: JSON.stringify({ entity_id: entityId, text }),
  });
export const deleteAnnotation = (invId: string, annotationId: string) =>
  apiFetch<void>(`/api/v1/investigations/${encodeURIComponent(invId)}/annotations/${encodeURIComponent(annotationId)}`, {
    method: "DELETE",
  });
export const listTags = (invId: string) =>
  apiFetch<Tag[]>(`/api/v1/investigations/${encodeURIComponent(invId)}/tags`);
export const createTag = (invId: string, name: string, color = "#0284c7") =>
  apiFetch<Tag>(`/api/v1/investigations/${encodeURIComponent(invId)}/tags`, {
    method: "POST",
    body: JSON.stringify({ name, color }),
  });
export const deleteTag = (invId: string, tagId: string) =>
  apiFetch<void>(`/api/v1/investigations/${encodeURIComponent(invId)}/tags/${encodeURIComponent(tagId)}`, {
    method: "DELETE",
  });
export const generateShareLink = (invId: string) =>
  apiFetch<{ share_token: string; share_expires_at: string }>(`/api/v1/investigations/${encodeURIComponent(invId)}/share`, {
    method: "POST",
  });
export const getSharedInvestigation = (token: string) =>
  apiFetch<Investigation>(`/api/v1/shared/${encodeURIComponent(token)}`);
export const exportInvestigationJson = (invId: string) =>
  apiFetchBlob(`/api/v1/investigations/${encodeURIComponent(invId)}/export`);
export const exportInvestigationPdf = (invId: string, lang = "pt") =>
  apiFetchBlob(`/api/v1/investigations/${encodeURIComponent(invId)}/export/pdf?lang=${lang}`);

export interface AuditCaseRecord {
  id: string;
  target_id: string;
  target_name: string;
  target_type: "FORNECEDOR" | "CONTRATO" | "EDITAL";
  status: "EM_ANALISE" | "CONFIRMADO" | "DESCARTADO" | "TRIAGEM" | "EVIDENCIAS_JUNTADAS";
  score_risco: string;
  valor_sob_risco: number;
  trilhas_detectadas: string[];
  notas_auditoria: string;
  created_at: string;
  updated_at: string;
}

export const listAuditCases = () => apiFetch<AuditCaseRecord[]>("/api/v1/tcc/audit-cases");
export const saveAuditCase = (payload: Partial<AuditCaseRecord>) =>
  apiFetch<AuditCaseRecord>("/api/v1/tcc/audit-cases", {
    method: "POST",
    body: JSON.stringify(payload),
  });
export const deleteAuditCase = (caseId: string) =>
  apiFetch<void>(`/api/v1/tcc/audit-cases/${encodeURIComponent(caseId)}`, { method: "DELETE" });

export const dataSyncService = {
  getStatus: () => apiFetch<DatasetStatusResponse>("/api/v1/tcc/datasets/status"),
  getHistory: async () => {
    const res = await apiFetch<{ history: DatasetHistoryItem[] }>("/api/v1/tcc/datasets/history");
    return res?.history ?? [];
  },
  getSyncStatus: () => apiFetch<DatasetSyncStatus>("/api/v1/tcc/datasets/sync-status"),
  startSync: (payload: {
    scope: "recent_30d" | "quarter_90d" | "full" | "missing_only" | "missing_months";
    datasets: string[];
    auto_generate_snapshots: boolean;
  }) => apiFetch<void>("/api/v1/tcc/datasets/sync", { method: "POST", body: JSON.stringify(payload) }),
  cancelSync: () => apiFetch<void>("/api/v1/tcc/datasets/cancel", { method: "POST" }),
};
