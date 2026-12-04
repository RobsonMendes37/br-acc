import { create } from "zustand";
import { apiFetch } from "@/core/api/httpClient";
import {
  getContractSnapshot,
  getContractsDashboard,
  getSnapshotJobStatus,
  getSnapshotSummary,
  getTrailRows,
  getVendorSnapshot,
  getVendorsDashboard,
  listAuditCases,
  listPatterns,
  triggerSnapshotRecalc,
  type AuditCaseRecord,
  type ContractsFacets,
  type VendorsFacets,
} from "@/core/api/endpoints";
import type {
  EntityDetail,
  EntityDiagnosticResponse,
  ExposureResponse,
  GraphData,
  PatternInfo,
  TimelineEvent,
} from "@/core/api/types";
import { CATEGORIES, CATEGORY_BY_ID } from "./trilhasCatalog";
import { buildVendorRiskProfiles } from "./riskEngine";
import type {
  ContractRiskProfile,
  ContractRiskResponse,
  SnapshotJobStatus,
  TrailRow,
  VendorRiskProfile,
} from "./trilhasTypes";

export interface VendorRiskSummary {
  totalVendors: number;
  criticalCount: number;
  totalValueUnderRisk: number;
}

export const CACHE_TTL_MS = 5 * 60 * 1000;

export interface CachedEntityEntry {
  entity: EntityDetail;
  graph: GraphData | null;
  diagnostic: EntityDiagnosticResponse | null;
  exposure: ExposureResponse | null;
  timeline: TimelineEvent[];
  loadedAt: number;
}

export interface CachedGraphEntry {
  data: GraphData;
  loadedAt: number;
}

interface AuditDataState {
  counts: Record<string, number>;
  trailRows: Record<string, TrailRow[]>;
  contracts: ContractRiskProfile[];
  contractsTotal: number;
  contractsSummary: ContractRiskResponse["summary"] | null;
  contractsFacets: ContractsFacets | null;
  vendors: VendorRiskProfile[];
  vendorsTotal: number;
  vendorsSummary: VendorRiskSummary | null;
  vendorsFacets: VendorsFacets | null;
  topEntityRef: string;
  cases: AuditCaseRecord[];
  patterns: PatternInfo[];
  patternsUnavailable: boolean;
  entityCache: Record<string, CachedEntityEntry>;
  graphCache: Record<string, CachedGraphEntry>;
  snapshotDate: string | null;
  systemMode: string | null;
  jobStatus: SnapshotJobStatus | null;
  summaryLoadedAt: number | null;
  dashboardsLoadedAt: number | null;
  matricesLoadedAt: number | null;
  casesLoadedAt: number | null;
  patternsLoadedAt: number | null;
  loadingSummary: boolean;
  loadingDashboards: boolean;
  loadingTrail: boolean;
  loadingMatrices: boolean;
  loadingCases: boolean;
  loadingPatterns: boolean;
  error: string | null;
  loadSummary: (force?: boolean) => Promise<void>;
  loadDashboards: (force?: boolean) => Promise<void>;
  loadTrailRows: (trailId: string, force?: boolean) => Promise<void>;
  loadMatrices: (force?: boolean) => Promise<void>;
  loadCases: (force?: boolean) => Promise<void>;
  loadPatterns: (force?: boolean) => Promise<void>;
  setEntityCacheEntry: (entityId: string, entry: Omit<CachedEntityEntry, "loadedAt">) => void;
  setGraphCacheEntry: (cacheKey: string, data: GraphData) => void;
  upsertCase: (record: AuditCaseRecord) => void;
  removeCase: (caseId: string) => void;
  recalculateSnapshots: () => Promise<void>;
  invalidateCache: () => void;
}

function isFresh(loadedAt: number | null): boolean {
  return loadedAt !== null && Date.now() - loadedAt < CACHE_TTL_MS;
}

/**
 * Store global de dados de auditoria (Zustand) com cache SPA de 5 minutos (`CACHE_TTL_MS`).
 *
 * Distinção de cardinalidade importante:
 * - `vendorsTotal` e `contractsTotal` refletem o universo integral indexado pelo snapshot no backend.
 * - `vendors` e `contracts` contêm as fatias superiores ordenadas por criticidade/risco para renderização imediata.
 */
export const useAuditDataStore = create<AuditDataState>((set, get) => ({
  counts: {},
  trailRows: {},
  contracts: [],
  contractsTotal: 0,
  contractsSummary: null,
  contractsFacets: null,
  vendors: [],
  vendorsTotal: 0,
  vendorsSummary: null,
  vendorsFacets: null,
  topEntityRef: "",
  cases: [],
  patterns: [],
  patternsUnavailable: false,
  entityCache: {},
  graphCache: {},
  snapshotDate: null,
  systemMode: null,
  jobStatus: null,
  summaryLoadedAt: null,
  dashboardsLoadedAt: null,
  matricesLoadedAt: null,
  casesLoadedAt: null,
  patternsLoadedAt: null,
  loadingSummary: false,
  loadingDashboards: false,
  loadingTrail: false,
  loadingMatrices: false,
  loadingCases: false,
  loadingPatterns: false,
  error: null,

  loadSummary: async (force = false) => {
    const state = get();
    if (!force && (state.loadingSummary || (isFresh(state.summaryLoadedAt) && Object.keys(state.counts).length > 0))) {
      return;
    }
    set({ loadingSummary: true, error: null });
    try {
      const summary = await getSnapshotSummary();
      set({
        counts: summary.counts ?? {},
        snapshotDate: summary.gerado_em,
        systemMode: summary.mode ?? null,
        jobStatus: summary.job_status ?? null,
        summaryLoadedAt: Date.now(),
        loadingSummary: false,
      });
    } catch (err) {
      set({
        loadingSummary: false,
        error: err instanceof Error ? err.message : "Falha ao consultar resumo das 90 trilhas.",
      });
    }
  },

  loadDashboards: async (force = false) => {
    const state = get();
    if (
      !force &&
      (state.loadingDashboards ||
        (isFresh(state.dashboardsLoadedAt) && (state.vendorsTotal > 0 || state.contractsTotal > 0)))
    ) {
      return;
    }
    set({ loadingDashboards: true });
    try {
      const [cRes, vRes] = await Promise.allSettled([getContractsDashboard(), getVendorsDashboard()]);
      const cPayload = cRes.status === "fulfilled" ? cRes.value : null;
      const vPayload = vRes.status === "fulfilled" ? vRes.value : null;

      const rawCSum = cPayload?.summary;
      const contractsSummary: ContractRiskResponse["summary"] | null = rawCSum
        ? {
            totalContracts: Number(rawCSum.totalContracts ?? cPayload?.total ?? 0) || 0,
            criticalCount: Number(rawCSum.criticalCount ?? 0) || 0,
            totalValueUnderRisk: Number(rawCSum.totalValueUnderRisk ?? 0) || 0,
            avgAnomaliesPerContract: String(rawCSum.avgAnomaliesPerContract ?? "0.0"),
          }
        : state.contractsSummary;
      const contractsTotal = Number(cPayload?.total ?? contractsSummary?.totalContracts ?? state.contractsTotal) || 0;

      const rawVSum = vPayload?.summary;
      const vendorsSummary: VendorRiskSummary | null = rawVSum
        ? {
            totalVendors: Number(rawVSum.totalVendors ?? vPayload?.total ?? 0) || 0,
            criticalCount: Number(rawVSum.criticalCount ?? 0) || 0,
            totalValueUnderRisk: Number(rawVSum.totalValueUnderRisk ?? 0) || 0,
          }
        : state.vendorsSummary;
      const vendorsTotal = Number(vPayload?.total ?? vendorsSummary?.totalVendors ?? state.vendorsTotal) || 0;

      set({
        contractsTotal,
        contractsSummary,
        contractsFacets: cPayload?.facets ?? state.contractsFacets,
        vendorsTotal,
        vendorsSummary,
        vendorsFacets: vPayload?.facets ?? state.vendorsFacets,
        topEntityRef: vPayload?.topEntityRef || vPayload?.facets?.topEntityRef || state.topEntityRef,
        dashboardsLoadedAt: Date.now(),
        loadingDashboards: false,
      });
    } catch {
      set({ loadingDashboards: false });
    }
  },

  loadTrailRows: async (trailId, force = false) => {
    if (!force && get().trailRows[trailId]?.length) return;
    set({ loadingTrail: true, error: null });
    try {
      const snap = await getTrailRows(trailId);
      set((s) => ({
        trailRows: { ...s.trailRows, [trailId]: snap.items ?? [] },
        counts: { ...s.counts, [trailId]: snap.total_unfiltered ?? snap.total ?? snap.items?.length ?? 0 },
        loadingTrail: false,
      }));
      return;
    } catch {
      const config = CATEGORY_BY_ID.get(trailId);
      if (!config) {
        set({ loadingTrail: false, error: "Trilha de auditoria não localizada." });
        return;
      }
      try {
        const direct = await apiFetch<TrailRow[]>(config.endpoint);
        set((s) => ({
          trailRows: { ...s.trailRows, [trailId]: direct ?? [] },
          loadingTrail: false,
        }));
      } catch (err) {
        set({
          loadingTrail: false,
          error: err instanceof Error ? err.message : "Falha ao consultar ocorrências da trilha.",
        });
      }
    }
  },

  loadMatrices: async (force = false) => {
    const state = get();
    if (
      !force &&
      (state.loadingMatrices || (isFresh(state.matricesLoadedAt) && (state.contracts.length > 0 || state.vendors.length > 0)))
    ) {
      return;
    }
    set({ loadingMatrices: true, error: null });
    try {
      const [cRes, vRes] = await Promise.allSettled([getContractSnapshot(), getVendorSnapshot()]);
      const contractPayload = cRes.status === "fulfilled" ? cRes.value : null;
      const contracts = contractPayload?.items ?? contractPayload?.contracts ?? [];
      const contractsSummary = contractPayload?.summary ?? null;
      const contractsTotal = contractPayload?.total ?? contractsSummary?.totalContracts ?? contracts.length;

      const vendorPayload = vRes.status === "fulfilled" ? vRes.value : null;
      const vendorItems = vendorPayload?.items ?? vendorPayload?.vendors;
      const rawVendors =
        vendorPayload && Array.isArray(vendorItems) && vendorItems.length > 0
          ? (vendorItems as unknown as VendorRiskProfile[])
          : buildVendorRiskProfiles(get().trailRows, CATEGORIES);
      const rawVSum = vendorPayload?.summary;
      const vendorsSummary: VendorRiskSummary | null = rawVSum
        ? {
            totalVendors: Number(rawVSum.totalVendors ?? vendorPayload?.total ?? rawVendors.length) || 0,
            criticalCount: Number(rawVSum.criticalCount ?? 0) || 0,
            totalValueUnderRisk: Number(rawVSum.totalValueUnderRisk ?? 0) || 0,
          }
        : null;
      const vendorsTotal = Number(vendorPayload?.total ?? vendorsSummary?.totalVendors ?? rawVendors.length) || 0;

      set({
        contracts,
        contractsTotal,
        contractsSummary,
        vendors: rawVendors,
        vendorsTotal,
        vendorsSummary,
        matricesLoadedAt: Date.now(),
        loadingMatrices: false,
      });
    } catch (err) {
      set({
        loadingMatrices: false,
        error: err instanceof Error ? err.message : "Falha ao carregar matriz analítica.",
      });
    }
  },

  loadCases: async (force = false) => {
    const state = get();
    if (!force && (state.loadingCases || isFresh(state.casesLoadedAt))) {
      return;
    }
    set({ loadingCases: true });
    try {
      const res = await listAuditCases();
      set({
        cases: Array.isArray(res) ? res : [],
        casesLoadedAt: Date.now(),
        loadingCases: false,
      });
    } catch {
      set({ loadingCases: false });
    }
  },

  loadPatterns: async (force = false) => {
    const state = get();
    if (!force && (state.loadingPatterns || isFresh(state.patternsLoadedAt))) {
      return;
    }
    set({ loadingPatterns: true });
    try {
      const res = await listPatterns();
      set({
        patterns: res.patterns ?? [],
        patternsUnavailable: false,
        patternsLoadedAt: Date.now(),
        loadingPatterns: false,
      });
    } catch {
      set({
        patternsUnavailable: true,
        patternsLoadedAt: Date.now(),
        loadingPatterns: false,
      });
    }
  },

  setEntityCacheEntry: (entityId, entry) =>
    set((s) => ({
      entityCache: {
        ...s.entityCache,
        [entityId]: { ...entry, loadedAt: Date.now() },
      },
    })),

  setGraphCacheEntry: (cacheKey, data) =>
    set((s) => ({
      graphCache: {
        ...s.graphCache,
        [cacheKey]: { data, loadedAt: Date.now() },
      },
    })),

  upsertCase: (record) =>
    set((s) => {
      const exists = s.cases.some((c) => c.id === record.id);
      return {
        cases: exists ? s.cases.map((c) => (c.id === record.id ? record : c)) : [record, ...s.cases],
        casesLoadedAt: Date.now(),
      };
    }),

  removeCase: (caseId) =>
    set((s) => ({
      cases: s.cases.filter((c) => c.id !== caseId),
      casesLoadedAt: Date.now(),
    })),

  recalculateSnapshots: async () => {
    await triggerSnapshotRecalc();
    const status = await getSnapshotJobStatus();
    set({
      jobStatus: status,
      summaryLoadedAt: null,
      dashboardsLoadedAt: null,
      matricesLoadedAt: null,
    });
  },

  invalidateCache: () =>
    set({
      summaryLoadedAt: null,
      dashboardsLoadedAt: null,
      matricesLoadedAt: null,
      casesLoadedAt: null,
      patternsLoadedAt: null,
      entityCache: {},
      graphCache: {},
      trailRows: {},
    }),
}));
