import { useEffect, useMemo, useState } from "react";
import { useNavigate, useParams, useSearchParams } from "react-router";
import { RefreshCw, Search } from "lucide-react";
import {
  getEntityByElementId,
  getEntityDiagnostic,
  getEntityExposure,
  getEntityTimeline,
  getGraphData,
  saveAuditCase,
  searchEntities,
} from "@/core/api/endpoints";
import type {
  EntityDetail,
  EntityDiagnosticResponse,
  ExposureResponse,
  GraphData,
  SearchResult,
  TimelineEvent,
} from "@/core/api/types";
import { CACHE_TTL_MS, useAuditDataStore } from "@/core/domain/useAuditDataStore";
import { useToastStore } from "@/core/domain/useToastStore";
import { formatCnpjCpf, formatCurrency, formatDatePtBr } from "@/core/security/lgpdMask";
import { Button, Card, StateFeedback } from "@/shared/ui";
import { CompanyHeader360 } from "@/widgets/company-360/CompanyHeader360";
import { RevenueEvolutionChart, type RevenuePoint } from "@/widgets/company-360/RevenueEvolutionChart";
import { SectorComparisonCard } from "@/widgets/company-360/SectorComparisonCard";
import {
  MunicipalGeoMap,
  type GeoContractRecord,
  type GeoLocationStat,
} from "@/widgets/company-360/MunicipalGeoMap";
import {
  CguLakehouseTab,
  ContractsTab,
  CorporateTimelineTab,
  QsaPartnersTab,
  type QsaPartner,
} from "@/widgets/company-360/QsaAndContractsTabs";

type DossierTab = "evolucao" | "mapa" | "qsa" | "contratos" | "timeline" | "cgu";

const TABS: Array<{ id: DossierTab; label: string }> = [
  { id: "evolucao", label: "1. Evolução" },
  { id: "mapa", label: "2. Mapa" },
  { id: "qsa", label: "3. Quadro Societário" },
  { id: "contratos", label: "4. Contratos" },
  { id: "timeline", label: "5. Linha do tempo" },
  { id: "cgu", label: "6. Relatórios CGU" },
];

export function CompanyDossier360Page() {
  const { entityId = "" } = useParams<{ entityId: string }>();
  const [searchParams, setSearchParams] = useSearchParams();
  const navigate = useNavigate();
  const { pushToast } = useToastStore();
  const { vendors, contracts, entityCache, loadMatrices, setEntityCacheEntry, upsertCase } = useAuditDataStore();

  const initialTab = (searchParams.get("tab") as DossierTab) || "evolucao";
  const [activeTab, setActiveTab] = useState<DossierTab>(initialTab);
  const [loading, setLoading] = useState(Boolean(entityId));
  const [error, setError] = useState<string | null>(null);
  const [entity, setEntity] = useState<EntityDetail | null>(null);
  const [graph, setGraph] = useState<GraphData | null>(null);
  const [diagnostic, setDiagnostic] = useState<EntityDiagnosticResponse | null>(null);
  const [exposure, setExposure] = useState<ExposureResponse | null>(null);
  const [timeline, setTimeline] = useState<TimelineEvent[]>([]);
  const [quickQuery, setQuickQuery] = useState("");
  const [searchResults, setSearchResults] = useState<SearchResult[]>([]);

  useEffect(() => {
    loadMatrices(false);
  }, [loadMatrices]);

  const realCandidates = useMemo(() => {
    const items: Array<{ id: string; label: string }> = [];
    for (const v of vendors.slice(0, 12)) {
      const id = v.nodeId || v.cnpj;
      if (id) items.push({ id, label: `${v.nome} (${v.cnpj || id})` });
    }
    if (items.length === 0) {
      for (const c of contracts.slice(0, 8)) {
        const id = c.nodeId || c.fornecedorCnpj;
        if (id) items.push({ id, label: `${c.fornecedorNome} (${c.fornecedorCnpj})` });
      }
    }
    return items;
  }, [vendors, contracts]);

  const effectiveEntityId = entityId || realCandidates[0]?.id || "";

  const loadAll = async (targetId = effectiveEntityId, force = false) => {
    if (!targetId) {
      setLoading(false);
      return;
    }

    const cached = entityCache[targetId];
    if (!force && cached && Date.now() - cached.loadedAt < CACHE_TTL_MS) {
      setEntity(cached.entity);
      setGraph(cached.graph);
      setDiagnostic(cached.diagnostic);
      setExposure(cached.exposure);
      setTimeline(cached.timeline);
      setError(null);
      setLoading(false);
      return;
    }

    setLoading(true);
    setError(null);
    try {
      const [ent, gr, diag, exp, tl] = await Promise.allSettled([
        getEntityByElementId(targetId),
        getGraphData(targetId, 2),
        getEntityDiagnostic(targetId),
        getEntityExposure(targetId),
        getEntityTimeline(targetId),
      ]);
      const nextDiag = diag.status === "fulfilled" ? diag.value : null;
      if (ent.status === "fulfilled") {
        const nextEntity = ent.value;
        const nextGraph = gr.status === "fulfilled" ? gr.value : null;
        const nextExp = exp.status === "fulfilled" ? exp.value : null;
        const nextTl = tl.status === "fulfilled" ? tl.value.events ?? [] : [];

        setEntity(nextEntity);
        setGraph(nextGraph);
        setDiagnostic(nextDiag);
        setExposure(nextExp);
        setTimeline(nextTl);
        setEntityCacheEntry(targetId, {
          entity: nextEntity,
          graph: nextGraph,
          diagnostic: nextDiag,
          exposure: nextExp,
          timeline: nextTl,
        });
      } else if (nextDiag && nextDiag.cgu_lakehouse) {
        const synthEntity: EntityDetail = {
          id: nextDiag.target_id || targetId,
          type: "Fornecedor (CGU Lakehouse)",
          properties: {
            nome: nextDiag.target_name || `Fornecedor ${targetId}`,
            cnpj: nextDiag.target_id || targetId,
            origem: "Lakehouse CGU — Auditoria Municipal/Transferências",
          },
          sources: [{ database: "CGU Lakehouse" }],
          is_pep: false,
        };
        setEntity(synthEntity);
        setGraph(null);
        setDiagnostic(nextDiag);
        setExposure(null);
        setTimeline([]);
        if (!searchParams.get("tab")) {
          setActiveTab("cgu");
        }
      } else {
        setError("Entidade não localizada na base consultada.");
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (effectiveEntityId) {
      loadAll(effectiveEntityId, false);
    } else {
      setLoading(false);
    }
  }, [effectiveEntityId]); // eslint-disable-line react-hooks/exhaustive-deps

  const handleQuickSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    const q = quickQuery.trim();
    if (!q) return;
    try {
      const res = await searchEntities(q, undefined, 1, 6);
      if (res.results?.length === 1) {
        setSearchResults([]);
        navigate(`/app/empresa/${encodeURIComponent(res.results[0]!.id)}`);
      } else {
        setSearchResults(res.results ?? []);
      }
    } catch {
      setSearchResults([]);
    }
  };

  const derived = useMemo(() => {
    const nodes = graph?.nodes ?? [];
    const graphContracts = nodes.filter((n) => n.type === "contract" || n.type === "contrato");
    const byYear = new Map<number, number>();
    const byGeo = new Map<string, GeoLocationStat>();
    const records: GeoContractRecord[] = [];
    let totalRev = 0;

    for (const c of graphContracts) {
      const p = c.properties ?? {};
      const val = Number(p.valor_final ?? p.valor_contrato ?? p.valor ?? 0) || 0;
      totalRev += val;
      const dt = String(p.data_assinatura ?? p.data_publicacao ?? "");
      const yr = Number(dt.slice(0, 4));
      if (yr >= 2010 && yr <= 2030) byYear.set(yr, (byYear.get(yr) ?? 0) + val);

      const mun = String(p.municipio ?? "Órgão Federal").trim();
      const uf = String(p.uf ?? "DF").trim();
      records.push({ id: c.id, label: String(p.objeto ?? c.label ?? c.id), municipality: mun, uf, amount: val, date: dt.slice(0, 10) });

      const key = `${mun}-${uf}`;
      const prev = byGeo.get(key) ?? { municipality: mun, uf, amount: 0, count: 0 };
      prev.amount += val;
      prev.count += 1;
      byGeo.set(key, prev);
    }

    const degreeByNode = new Map<string, number>();
    for (const edge of graph?.edges ?? []) {
      degreeByNode.set(edge.source, (degreeByNode.get(edge.source) ?? 0) + 1);
      if (edge.target !== edge.source) {
        degreeByNode.set(edge.target, (degreeByNode.get(edge.target) ?? 0) + 1);
      }
    }

    const partners: QsaPartner[] = nodes
      .filter((n) => n.type === "person" || n.type === "servidor")
      .map((n) => ({
        id: n.id,
        name: n.label || n.id,
        role: String((n.properties ?? {}).qualificacao ?? "Sócio / Administrador"),
        document: n.document_id ?? undefined,
        sharedCompanies: degreeByNode.get(n.id) ?? 0,
      }));

    return {
      series: Array.from(byYear.entries()).map(([year, amount]): RevenuePoint => ({ year, amount })),
      geo: Array.from(byGeo.values()),
      contracts: records,
      partners,
      totalRev,
    };
  }, [graph]);

  return (
    <div className="w-full px-4 sm:px-6 py-5 sm:py-6 space-y-5">
      {/* Barra de Seleção Rápida de Empresa Real & Busca */}
      <Card className="p-3.5 space-y-2 no-print">
        <div className="flex flex-wrap items-center gap-2">
          {realCandidates.length > 0 && (
            <select
              aria-label="Selecionar empresa auditada"
              value={effectiveEntityId}
              onChange={(e) => navigate(`/app/empresa/${encodeURIComponent(e.target.value)}`)}
              className="h-8 px-2.5 rounded-md border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 text-xs font-semibold max-w-xs"
            >
              {realCandidates.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.label}
                </option>
              ))}
            </select>
          )}

          <form onSubmit={handleQuickSearch} className="flex-1 min-w-[220px] flex items-center gap-1.5">
            <div className="relative flex-1 flex items-center">
              <Search size={13} className="absolute left-2.5 text-slate-400" />
              <input
                value={quickQuery}
                onChange={(e) => setQuickQuery(e.target.value)}
                placeholder="Buscar razão social ou CNPJ para abrir Perfil da Empresa..."
                className="w-full h-8 pl-8 pr-2.5 rounded-md border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-950 text-xs"
              />
            </div>
            <Button type="submit" size="sm" variant="outline">
              Pesquisar
            </Button>
          </form>

          {effectiveEntityId && (
            <Button size="sm" variant="outline" onClick={() => loadAll(effectiveEntityId, true)}>
              <RefreshCw size={13} />
              <span>Atualizar</span>
            </Button>
          )}
        </div>

        {searchResults.length > 0 && (
          <div className="flex flex-wrap gap-1.5 pt-1">
            {searchResults.map((r) => (
              <button
                key={r.id}
                type="button"
                onClick={() => {
                  setSearchResults([]);
                  navigate(`/app/empresa/${encodeURIComponent(r.id)}`);
                }}
                className="px-2.5 py-1 rounded-md border border-slate-200 dark:border-slate-700 bg-slate-100 dark:bg-slate-800 text-xs font-semibold text-slate-800 dark:text-slate-100 hover:bg-slate-200 dark:hover:bg-slate-700 cursor-pointer"
              >
                {r.name} ({r.document ?? r.type})
              </button>
            ))}
          </div>
        )}
      </Card>

      {loading ? (
        <StateFeedback state="loading" />
      ) : !entity || error ? (
        <div className="space-y-3">
          <StateFeedback
            state="error"
            title="Perfil indisponível para o identificador informado"
            description={error ?? "Selecione uma empresa sincronizada abaixo para abrir o perfil completo."}
            onRetry={effectiveEntityId ? () => loadAll(effectiveEntityId, true) : undefined}
          />
          {realCandidates.length > 0 && (
            <div className="flex flex-wrap gap-2 justify-center">
              {realCandidates.slice(0, 6).map((c) => (
                <Button
                  key={c.id}
                  size="sm"
                  variant="outline"
                  onClick={() => navigate(`/app/empresa/${encodeURIComponent(c.id)}`)}
                >
                  Abrir {c.label}
                </Button>
              ))}
            </div>
          )}
        </div>
      ) : (
        <>
          {(() => {
            const name = String(entity.properties.nome ?? entity.properties.razao_social ?? entity.id);
            const doc = String(entity.properties.cnpj ?? entity.properties.cpf ?? entity.id);
            const rawExposure = Number(exposure?.exposure_index ?? 0);
            const exposureScore = Number.isFinite(rawExposure)
              ? Math.max(0, Math.min(100, Math.round(rawExposure)))
              : 0;
            const rawDiagnosticScore =
              diagnostic?.score_operacional_com_cgu ?? diagnostic?.score_ponderado;
            const diagnosticScore =
              rawDiagnosticScore != null && Number.isFinite(Number(rawDiagnosticScore))
                ? Math.max(0, Math.min(100, Math.round(Number(rawDiagnosticScore))))
                : null;
            const hasHybridMl = diagnostic?.score_hibrido_ml != null;
            const hybridSummary = hasHybridMl
              ? (() => {
                  const heuristicScore = Number(diagnostic?.score_ponderado ?? 0);
                  const mlScore = Number(diagnostic?.score_hibrido_ml ?? 0);
                  const ensembleScore =
                    diagnostic?.score_ensemble != null
                      ? Number(diagnostic.score_ensemble)
                      : Math.min(100, Math.round(((heuristicScore + mlScore) / 2) * 10) / 10);
                  return {
                    heuristicScore,
                    mlScore,
                    mlCalibrated: diagnostic?.score_hibrido_ml_calibrado ?? null,
                    ensembleScore,
                  };
                })()
              : null;
            const score =
              hybridSummary != null
                ? Math.max(0, Math.min(100, Math.round(hybridSummary.ensembleScore)))
                : diagnosticScore != null
                  ? Math.max(exposureScore, diagnosticScore)
                  : exposureScore;
            return (
              <>
                <CompanyHeader360
                  entityId={entity.id}
                  name={name}
                  document={doc}
                  cnae={String(entity.properties.cnae_principal ?? "Não informado")}
                  capitalSocial={Number(entity.properties.capital_social ?? 0) || 0}
                  riskLevel={
                    diagnostic?.score_risco === "CRITICO" || score >= 75
                      ? "critico"
                      : score >= 45
                        ? "alto"
                        : "atencao"
                  }
                  riskScore={score}
                  hybridSummary={hybridSummary}
                  totalRevenue={derived.totalRev}
                  contractCount={derived.contracts.length}
                  onOpenGraph={() => navigate(`/app/grafo/${encodeURIComponent(entity.id)}`)}
                  onPrint={() => window.print()}
                  onCreateDossier={async () => {
                    const saved = await saveAuditCase({
                      id: `case_${entity.id}`,
                      target_id: entity.id,
                      target_name: name,
                      target_type: "FORNECEDOR",
                      status: "EM_ANALISE",
                      score_risco: "CRÍTICO",
                      valor_sob_risco: derived.totalRev,
                      trilhas_detectadas: ["Perfil da Empresa"],
                    }).catch(() => null);
                    if (saved) upsertCase(saved);
                    pushToast("success", `Dossiê criado para ${name}.`);
                    navigate("/app/investigations");
                  }}
                />

                <div
                  role="tablist"
                  aria-label="Módulos do Perfil da Empresa"
                  className="no-print flex flex-wrap gap-1 border-b border-slate-200 dark:border-slate-800"
                >
                  {TABS.map((t) => (
                    <button
                      key={t.id}
                      type="button"
                      role="tab"
                      aria-selected={activeTab === t.id}
                      onClick={() => {
                        setActiveTab(t.id);
                        setSearchParams({ tab: t.id });
                      }}
                      className={`-mb-px pb-2.5 pt-1 px-3 border-b-2 text-xs cursor-pointer transition-colors ${
                        activeTab === t.id
                          ? "border-slate-900 dark:border-white text-slate-950 dark:text-white font-bold"
                          : "border-transparent text-slate-500 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white font-semibold"
                      }`}
                    >
                      {t.label}
                    </button>
                  ))}
                </div>

                <div role="tabpanel" className="print:hidden space-y-5">
                  {activeTab === "evolucao" && (
                    <div className="space-y-5">
                      <RevenueEvolutionChart series={derived.series} />
                      <SectorComparisonCard entityId={entity.id} entityName={name} cnpj={doc} />
                    </div>
                  )}
                  {activeTab === "mapa" && (
                    <MunicipalGeoMap locations={derived.geo} contracts={derived.contracts} />
                  )}
                  {activeTab === "qsa" && (
                    <QsaPartnersTab
                      partners={derived.partners}
                      onSelectPartner={(pid) => navigate(`/app/grafo/${encodeURIComponent(pid)}`)}
                    />
                  )}
                  {activeTab === "contratos" && <ContractsTab contracts={derived.contracts} />}
                  {activeTab === "timeline" && <CorporateTimelineTab events={timeline} />}
                  {activeTab === "cgu" && (
                    <CguLakehouseTab
                      entityId={entity.id}
                      entityName={name}
                      diagnostic={diagnostic}
                      onNodeClick={(nid) => navigate(`/app/empresa/${encodeURIComponent(nid)}`)}
                    />
                  )}
                </div>

                {/* Versão consolidada completa para Impressão / Salvar PDF */}
                <section aria-label="Relatório consolidado para impressão" className="hidden print:block space-y-4 text-xs pt-2">
                  <div className="border-b border-slate-300 pb-2 flex items-center justify-between">
                    <div>
                      <div className="font-bold uppercase text-[10px] text-slate-500">
                        BR-ACC Audit • Perfil da Empresa (LGPD Mascarado)
                      </div>
                      <div className="font-mono text-[11px]">Entidade: {name} ({formatCnpjCpf(doc)})</div>
                    </div>
                    <div className="font-mono text-[10px] text-slate-500">
                      Emitido em {new Date().toLocaleString("pt-BR")}
                    </div>
                  </div>

                  <div className="p-3 rounded border border-slate-300 space-y-1.5 print-break-avoid">
                    <div className="font-extrabold">1. Quadro Societário e Vínculos ({derived.partners.length})</div>
                    {derived.partners.length === 0 ? (
                      <p className="text-slate-600">Sem sócios vinculados no subgrafo imediato.</p>
                    ) : (
                      <ul className="space-y-1">
                        {derived.partners.map((p) => (
                          <li key={p.id} className="font-mono text-[11px]">
                            • {p.name} — {p.role} {p.document ? `(${formatCnpjCpf(p.document)})` : ""}
                          </li>
                        ))}
                      </ul>
                    )}
                  </div>

                  <div className="p-3 rounded border border-slate-300 space-y-1.5 print-break-avoid">
                    <div className="font-extrabold">2. Contratos e Atuação Municipal ({derived.contracts.length})</div>
                    {derived.contracts.length === 0 ? (
                      <p className="text-slate-600">Sem contratos vinculados no subgrafo imediato.</p>
                    ) : (
                      <div className="divide-y divide-slate-200">
                        {derived.contracts.map((c) => (
                          <div key={c.id} className="py-1 flex justify-between gap-4">
                            <span>
                              {c.label} ({c.municipality}/{c.uf} {c.date ? `• ${formatDatePtBr(c.date)}` : ""})
                            </span>
                            <span className="font-mono font-bold">{formatCurrency(c.amount)}</span>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>

                  <div className="p-3 rounded border border-slate-300 space-y-1.5 print-break-avoid">
                    <div className="font-extrabold">
                      3. Constatações CGU e Indícios ({diagnostic?.anomalias.length ?? 0})
                    </div>
                    {(diagnostic?.anomalias ?? []).length === 0 ? (
                      <p className="text-slate-600">Nenhuma ocorrência crítica de CGU vinculada no subgrafo imediato.</p>
                    ) : (
                      <div className="space-y-1.5">
                        {diagnostic!.anomalias.map((a) => (
                          <div key={a.id} className="border-l-2 border-slate-900 pl-2">
                            <div className="font-bold">{a.titulo}</div>
                            <div>{a.explicacao_fato}</div>
                            <div className="font-mono text-[10px] text-slate-600">{a.fundamentacao_legal}</div>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                </section>
              </>
            );
          })()}
        </>
      )}
    </div>
  );
}
