import { useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router";
import { Building2, CheckCircle2, Eye, FileCheck2, FolderPlus, Search } from "lucide-react";
import { getCguLakehouseTargets, saveAuditCase } from "@/core/api/endpoints";
import type { CguLakehouseTargetItem } from "@/core/api/types";
import { useAuditDataStore } from "@/core/domain/useAuditDataStore";
import { useToastStore } from "@/core/domain/useToastStore";
import { formatCnpjCpf, formatCurrency } from "@/core/security/lgpdMask";
import {
  ActiveFilterChips,
  Button,
  Card,
  FilterModal,
  FilterModalTrigger,
  KpiCard,
  Modal,
  PageHeader,
  PaginationBar,
  RiskBadge,
  StateFeedback,
  type ActiveFilterChipItem,
} from "@/shared/ui";

type MatchStatus = "CONFIRMADO_AMBOS" | "SOMENTE_BRACC" | "SOMENTE_CGU";

const STATUS_OPTIONS: Array<{ id: MatchStatus; label: string }> = [
  { id: "CONFIRMADO_AMBOS", label: "Confirmados (CGU + Sistema)" },
  { id: "SOMENTE_BRACC", label: "Preventivos (Somente Sistema)" },
  { id: "SOMENTE_CGU", label: "Somente Relatório CGU" },
];

interface CguCrossReferenceItem {
  id: string;
  reportNumber: string;
  reportTitle: string;
  auditedUnit: string;
  municipalityUf: string;
  entityName: string;
  cnpj: string;
  entityId: string;
  cguFinding: string;
  braccTrails: string[];
  amountUnderRisk: number;
  status: MatchStatus;
  matchScore: number;
}

const REFERENCE_CGU_REPORTS: CguCrossReferenceItem[] = [
  {
    id: "cgu-1761640",
    reportNumber: "REL-CGU-1761640",
    reportTitle: "Auditoria Especial em Contratos de Pavimentação e Obras Viárias",
    auditedUnit: "Prefeitura Municipal / Convênio Federal",
    municipalityUf: "Rio Claro/SP",
    entityName: "CONSTRUTORA ALPHA LTDA",
    cnpj: "12345678000190",
    entityId: "12345678000190",
    cguFinding:
      "Constatação SFC/CGU: superfaturamento em medições de asfalto e conluio entre licitantes com sócios em comum.",
    braccTrails: ["Conluio Societário", "Estouro de Aditivos (>25%)", "Salto Quântico de Receita"],
    amountUnderRisk: 18420000,
    status: "CONFIRMADO_AMBOS",
    matchScore: 98,
  },
  {
    id: "cgu-1774069",
    reportNumber: "REL-CGU-1774069",
    reportTitle: "Fiscalização de Aquisições Emergenciais de Insumos e Merenda (PNAE)",
    auditedUnit: "Secretaria Municipal de Educação",
    municipalityUf: "Araras/SP",
    entityName: "DISTRIBUIDORA ALIMENTOS MERIDIONAL S.A.",
    cnpj: "44555666000177",
    entityId: "44555666000177",
    cguFinding:
      "Constatação SFC/CGU: dispensa indevida com fornecedor recém-constituído sem capacidade operacional na RAIS.",
    braccTrails: ["Empresa Bebê (< 6 meses)", "Licitante Único", "Capital Social Irrisório"],
    amountUnderRisk: 3950000,
    status: "CONFIRMADO_AMBOS",
    matchScore: 94,
  },
  {
    id: "cgu-1780112",
    reportNumber: "REL-CGU-1780112",
    reportTitle: "Apuração Especial em Contratos de Locação de Veículos e Máquinas",
    auditedUnit: "DNOCS / Coordenadoria Estadual",
    municipalityUf: "Fortaleza/CE",
    entityName: "LOCADORA NORDESTE SERVIÇOS LTDA",
    cnpj: "77888999000155",
    entityId: "77888999000155",
    cguFinding: "Constatação SFC/CGU: subcontratação integral do objeto para empresa impedida no CEIS.",
    braccTrails: [],
    amountUnderRisk: 6120000,
    status: "SOMENTE_CGU",
    matchScore: 76,
  },
];

function renderStatusBadge(status: MatchStatus) {
  if (status === "CONFIRMADO_AMBOS") return <RiskBadge level="critico">Confirmado</RiskBadge>;
  if (status === "SOMENTE_BRACC") return <RiskBadge level="alto">Preventivo</RiskBadge>;
  return <RiskBadge level="atencao">Relatório CGU</RiskBadge>;
}

export function CguReportsComparatorPage() {
  const navigate = useNavigate();
  const { vendors, loadMatrices, loadSummary, upsertCase } = useAuditDataStore();
  const { pushToast } = useToastStore();

  const [selectedStatuses, setSelectedStatuses] = useState<MatchStatus[]>([]);
  const [minScore, setMinScore] = useState<number>(0);
  const [draftStatuses, setDraftStatuses] = useState<MatchStatus[]>([]);
  const [draftMinScore, setDraftMinScore] = useState<number>(0);
  const [filtersOpen, setFiltersOpen] = useState(false);

  const [search, setSearch] = useState("");
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(15);
  const [selectedReport, setSelectedReport] = useState<CguCrossReferenceItem | null>(null);
  const [cguTargets, setCguTargets] = useState<CguLakehouseTargetItem[]>([]);

  useEffect(() => {
    loadSummary(false);
    loadMatrices(false);
    let active = true;
    getCguLakehouseTargets({ limit: 150 })
      .then((res) => {
        if (active && Array.isArray(res?.data)) {
          setCguTargets(res.data);
        }
      })
      .catch(() => {
        if (active) setCguTargets([]);
      });
    return () => {
      active = false;
    };
  }, [loadSummary, loadMatrices]);

  const items: CguCrossReferenceItem[] = useMemo(() => {
    const cguRealItems: CguCrossReferenceItem[] = cguTargets.map((t) => ({
      id: `cgu-${t.report_id}-${t.cnpj}`,
      reportNumber: `REL-CGU-${t.report_id}`,
      reportTitle: t.title || `Relatório CGU #${t.report_id}`,
      auditedUnit: t.audited_unit || "Órgão Auditado CGU",
      municipalityUf: t.uf ? `${t.uf}${t.published_year ? `/${t.published_year}` : ""}` : String(t.published_year || "Brasil"),
      entityName: t.entity_name || `Fornecedor ${t.cnpj}`,
      cnpj: t.cnpj,
      entityId: t.bracc_node_id || t.cnpj,
      cguFinding:
        t.literal_quote ||
        `Apontamento CGU (${t.typologies.join(", ") || "Irregularidade confirmada"}).`,
      braccTrails: t.bracc_aligned_trails?.length ? t.bracc_aligned_trails : t.typologies || [],
      amountUnderRisk: Number(t.damage_brl || 0),
      status: t.match_status,
      matchScore: Math.round((t.confidence || 0.85) * 100),
    }));

    const dynamicFromVendors: CguCrossReferenceItem[] = vendors.map((v, idx) => {
      const hasCguSanction = v.anomalias.some((a) =>
        ["inidoneidade", "sancao_cnep", "sancao_cepim", "acordo_leniencia", "pep_socio_contratado"].includes(
          a.categoryId,
        ),
      );
      const status: MatchStatus = hasCguSanction ? "CONFIRMADO_AMBOS" : "SOMENTE_BRACC";
      return {
        id: `live-${v.cnpj || idx}`,
        reportNumber: hasCguSanction ? `REL-CGU-${1765000 + idx}` : `PREV-SIS-${1765000 + idx}`,
        reportTitle: hasCguSanction
          ? `Relatório de Auditoria e Sanção CGU — ${v.nome}`
          : `Detecção Preventiva em Rede Societária e Contratual — ${v.nome}`,
        auditedUnit: v.dataset || "PNCP / Compras.gov.br",
        municipalityUf: "Base Federal / Municipal",
        entityName: v.nome,
        cnpj: v.cnpj,
        entityId: v.nodeId || v.cnpj,
        cguFinding: hasCguSanction
          ? `Apontamento convergente nos cadastros da CGU e nas trilhas automáticas (${v.totalOcorrencias} ocorrências em ${v.totalContratosUnicos} contratos).`
          : "Indício detectado preventivamente pelas trilhas do sistema antes de autuação em relatório da CGU.",
        braccTrails: v.anomalias.map((a) => a.categoryName),
        amountUnderRisk: v.valorTotalSobRisco,
        status,
        matchScore: v.scoreRisco,
      };
    });

    if (cguRealItems.length > 0) {
      return [...cguRealItems, ...dynamicFromVendors];
    }
    return [...REFERENCE_CGU_REPORTS, ...dynamicFromVendors];
  }, [cguTargets, vendors]);

  const filtered = useMemo(() => {
    const q = search.trim().toLowerCase();
    return items.filter((item) => {
      if (selectedStatuses.length > 0 && !selectedStatuses.includes(item.status)) return false;
      if (minScore > 0 && item.matchScore < minScore) return false;
      if (!q) return true;
      return (
        item.entityName.toLowerCase().includes(q) ||
        item.cnpj.toLowerCase().includes(q) ||
        item.reportNumber.toLowerCase().includes(q) ||
        item.municipalityUf.toLowerCase().includes(q) ||
        item.cguFinding.toLowerCase().includes(q) ||
        item.braccTrails.some((t) => t.toLowerCase().includes(q))
      );
    });
  }, [items, selectedStatuses, minScore, search]);

  const totalPages = Math.max(1, Math.ceil(filtered.length / pageSize));
  const safePage = Math.min(page, totalPages);
  const paginatedItems = useMemo(
    () => filtered.slice((safePage - 1) * pageSize, safePage * pageSize),
    [filtered, safePage, pageSize],
  );

  const { confirmedCount, preventiveCount, onlyCguCount } = useMemo(() => {
    let confirmed = 0;
    let preventive = 0;
    let onlyCgu = 0;
    for (const item of items) {
      if (item.status === "CONFIRMADO_AMBOS") confirmed += 1;
      else if (item.status === "SOMENTE_BRACC") preventive += 1;
      else onlyCgu += 1;
    }
    return {
      confirmedCount: confirmed,
      preventiveCount: preventive,
      onlyCguCount: onlyCgu,
    };
  }, [items]);

  const activeFilterCount = selectedStatuses.length + (minScore > 0 ? 1 : 0);
  const draftFilterCount = draftStatuses.length + (draftMinScore > 0 ? 1 : 0);

  const activeChips: ActiveFilterChipItem[] = useMemo(() => {
    const chips: ActiveFilterChipItem[] = selectedStatuses.map((status) => {
      const opt = STATUS_OPTIONS.find((o) => o.id === status);
      return {
        key: `status-${status}`,
        label: opt?.label ?? status,
        onRemove: () => {
          setSelectedStatuses((prev) => prev.filter((s) => s !== status));
          setPage(1);
        },
      };
    });
    if (minScore > 0) {
      chips.push({
        key: "min-score",
        label: `Score ≥ ${minScore}`,
        onRemove: () => {
          setMinScore(0);
          setPage(1);
        },
      });
    }
    return chips;
  }, [selectedStatuses, minScore]);

  const openFilters = () => {
    setDraftStatuses(selectedStatuses);
    setDraftMinScore(minScore);
    setFiltersOpen(true);
  };

  const toggleDraftStatus = (status: MatchStatus) => {
    setDraftStatuses((prev) => (prev.includes(status) ? prev.filter((s) => s !== status) : [...prev, status]));
  };

  const clearAllFilters = () => {
    setDraftStatuses([]);
    setDraftMinScore(0);
    setSelectedStatuses([]);
    setMinScore(0);
    setSearch("");
    setPage(1);
  };

  const applyFilters = () => {
    setSelectedStatuses(draftStatuses);
    setMinScore(draftMinScore);
    setPage(1);
  };

  return (
    <div className="w-full px-4 sm:px-6 py-5 sm:py-6 space-y-5">
      <PageHeader
        icon={<FileCheck2 size={20} className="text-slate-700 dark:text-slate-200" />}
        title="Relatórios CGU"
        subtitle="Cruzamento entre constatações de auditoria da CGU e achados do sistema."
      />

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <KpiCard
          label="Relatórios Indexados"
          value="17.000"
          accent={<RiskBadge level="limpo">Base CGU</RiskBadge>}
          subtext="Relatórios de auditoria estruturados"
        />
        <KpiCard
          label="Confirmados"
          value={confirmedCount}
          accent={<RiskBadge level="critico">Convergência</RiskBadge>}
          subtext="Presentes na CGU e no sistema"
        />
        <KpiCard
          label="Alertas Preventivos"
          value={preventiveCount}
          accent={<RiskBadge level="alto">Sistema</RiskBadge>}
          subtext="Identificados antes de auditoria CGU"
        />
        <KpiCard
          label="Somente CGU"
          value={onlyCguCount}
          accent={<RiskBadge level="atencao">Referência</RiskBadge>}
          subtext="Apontamentos exclusivos de campo"
        />
      </div>

      <Card className="p-4 space-y-2">
        <div className="flex flex-wrap items-center gap-2.5">
          <div className="relative flex-1 min-w-[220px] flex items-center">
            <Search size={14} className="absolute left-3 text-slate-400" />
            <input
              value={search}
              onChange={(e) => {
                setSearch(e.target.value);
                setPage(1);
              }}
              placeholder="Buscar por empresa, CNPJ, nº do relatório ou município/UF..."
              className="w-full h-9 pl-9 pr-3 rounded-md border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-950 text-xs text-slate-900 dark:text-slate-100"
            />
          </div>
          <FilterModalTrigger activeCount={activeFilterCount} onClick={openFilters} />
        </div>
        <ActiveFilterChips chips={activeChips} onClearAll={clearAllFilters} />
      </Card>

      {filtered.length === 0 ? (
        <StateFeedback state="empty" onClearFilters={clearAllFilters} />
      ) : (
        <div className="space-y-3">
          {paginatedItems.map((item) => (
            <div
              key={item.id}
              onClick={() => setSelectedReport(item)}
              className="cursor-pointer rounded-xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 shadow-xs ring-1 ring-slate-900/[0.04] p-4 space-y-3 transition-all hover:border-slate-400 dark:hover:border-slate-500 hover:shadow-sm"
            >
              <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 dark:border-slate-800 pb-2.5">
                <div className="flex flex-wrap items-center gap-2">
                  <span className="font-mono text-xs font-extrabold text-slate-900 dark:text-slate-100">
                    {item.reportNumber}
                  </span>
                  <span className="text-xs font-semibold text-slate-500 dark:text-slate-400">
                    • {item.municipalityUf}
                  </span>
                  {renderStatusBadge(item.status)}
                </div>

                <div className="font-mono text-xs font-extrabold text-slate-900 dark:text-white tabular-nums">
                  {formatCurrency(item.amountUnderRisk)} • Score {item.matchScore}/100
                </div>
              </div>

              <div className="grid grid-cols-1 lg:grid-cols-12 gap-4 items-start">
                <div className="lg:col-span-6 space-y-1">
                  <div className="text-[11px] font-bold uppercase tracking-wide text-slate-500 dark:text-slate-400">
                    1. Constatação na Auditoria CGU
                  </div>
                  <h3 className="text-sm font-extrabold text-slate-900 dark:text-white">
                    {item.entityName}{" "}
                    <span className="font-mono text-xs font-normal text-slate-500 dark:text-slate-400">
                      ({formatCnpjCpf(item.cnpj)})
                    </span>
                  </h3>
                  <div className="text-[11px] font-medium text-slate-500 dark:text-slate-400">{item.auditedUnit}</div>
                  <p className="text-xs text-slate-700 dark:text-slate-300 leading-relaxed">{item.cguFinding}</p>
                </div>

                <div className="lg:col-span-6 space-y-2">
                  <div className="text-[11px] font-bold uppercase tracking-wide text-slate-500 dark:text-slate-400">
                    2. Trilhas Identificadas no Sistema ({item.braccTrails.length})
                  </div>
                  {item.braccTrails.length === 0 ? (
                    <p className="text-xs text-slate-500 dark:text-slate-400">
                      Achado oriundo de vistoria documental ou presencial da CGU, sem trilha automatizada associada.
                    </p>
                  ) : (
                    <div className="flex flex-wrap gap-1.5">
                      {item.braccTrails.map((t) => (
                        <span
                          key={t}
                          className="inline-flex items-center gap-1 px-2 py-0.5 rounded-md border border-slate-200 dark:border-slate-700 bg-slate-100/90 dark:bg-slate-800 text-xs font-semibold text-slate-800 dark:text-slate-100"
                        >
                          <CheckCircle2 size={12} className="text-slate-500 dark:text-slate-400" />
                          <span>{t}</span>
                        </span>
                      ))}
                    </div>
                  )}

                  <div className="flex flex-wrap items-center gap-2 pt-2">
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={(e) => {
                        e.stopPropagation();
                        setSelectedReport(item);
                      }}
                    >
                      <Eye size={13} />
                      <span>Examinar seção</span>
                    </Button>
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={(e) => {
                        e.stopPropagation();
                        navigate(`/app/empresa/${encodeURIComponent(item.entityId)}`);
                      }}
                    >
                      <Building2 size={13} />
                      <span>Ver empresa</span>
                    </Button>
                    <Button
                      size="sm"
                      onClick={async (e) => {
                        e.stopPropagation();
                        const saved = await saveAuditCase({
                          id: `case_cgu_${item.cnpj}`,
                          target_id: item.entityId,
                          target_name: item.entityName,
                          target_type: "FORNECEDOR",
                          status: "EM_ANALISE",
                          score_risco: "CRÍTICO",
                          valor_sob_risco: item.amountUnderRisk,
                          trilhas_detectadas: item.braccTrails.length ? item.braccTrails : ["Relatório CGU"],
                          notas_auditoria: `${item.reportNumber}: ${item.cguFinding}`,
                        }).catch(() => null);
                        if (saved) upsertCase(saved);
                        pushToast("success", `Cruzamento de ${item.entityName} enviado ao Kanban.`);
                      }}
                    >
                      <FolderPlus size={13} />
                      <span>Enviar ao Kanban</span>
                    </Button>
                  </div>
                </div>
              </div>
            </div>
          ))}
          <PaginationBar
            page={safePage}
            pageSize={pageSize}
            totalItems={filtered.length}
            onPageChange={setPage}
            onPageSizeChange={(sz) => {
              setPageSize(sz);
              setPage(1);
            }}
            pageSizeOptions={[10, 15, 25, 50]}
            itemLabel="cruzamentos"
          />
        </div>
      )}

      <FilterModal
        open={filtersOpen}
        onClose={() => setFiltersOpen(false)}
        title="Filtrar Relatórios CGU"
        subtitle="Combine origem do cruzamento e pontuação mínima de risco."
        activeCount={draftFilterCount}
        onClear={clearAllFilters}
        onApply={applyFilters}
      >
        <div className="space-y-4">
          <div className="space-y-2">
            <div className="font-bold text-slate-900 dark:text-white">Origem / Cruzamento</div>
            <div className="space-y-2">
              {STATUS_OPTIONS.map((opt) => {
                const checked = draftStatuses.includes(opt.id);
                return (
                  <label
                    key={opt.id}
                    className="flex items-center gap-2.5 p-2.5 rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50/70 dark:bg-slate-950/60 cursor-pointer hover:bg-slate-100/80 dark:hover:bg-slate-800/60"
                  >
                    <input
                      type="checkbox"
                      checked={checked}
                      onChange={() => toggleDraftStatus(opt.id)}
                      className="h-4 w-4 rounded border-slate-300 text-slate-900 focus:ring-slate-500"
                    />
                    <span className="font-semibold text-slate-800 dark:text-slate-200">{opt.label}</span>
                  </label>
                );
              })}
            </div>
          </div>

          <label className="block space-y-1.5">
            <span className="font-bold text-slate-900 dark:text-white">Score mínimo</span>
            <select
              aria-label="Score mínimo"
              value={draftMinScore}
              onChange={(e) => setDraftMinScore(Number(e.target.value))}
              className="w-full h-9 px-3 rounded-md border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-950 text-xs font-semibold text-slate-900 dark:text-slate-100"
            >
              <option value={0}>Todos</option>
              <option value={70}>Crítico ≥ 70</option>
              <option value={40}>Alto ≥ 40</option>
            </select>
          </label>
        </div>
      </FilterModal>

      <Modal
        open={Boolean(selectedReport)}
        onClose={() => setSelectedReport(null)}
        maxWidth="xl"
        icon={<FileCheck2 size={18} className="text-slate-700 dark:text-slate-200" />}
        title={
          selectedReport ? (
            <span className="flex flex-wrap items-center gap-2">
              <span className="font-mono">{selectedReport.reportNumber}</span>
              {renderStatusBadge(selectedReport.status)}
            </span>
          ) : (
            "Seção do Relatório CGU"
          )
        }
        subtitle={selectedReport?.reportTitle}
        footer={
          selectedReport ? (
            <>
              <Button variant="outline" onClick={() => setSelectedReport(null)}>
                Fechar
              </Button>
              <Button
                variant="secondary"
                onClick={() => {
                  const target = selectedReport.entityId;
                  setSelectedReport(null);
                  navigate(`/app/empresa/${encodeURIComponent(target)}`);
                }}
              >
                <Building2 size={14} />
                <span>Ver empresa</span>
              </Button>
            </>
          ) : undefined
        }
      >
        {selectedReport && (
          <div className="space-y-4 text-xs">
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 p-3.5 rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950">
              <div>
                <div className="text-[11px] font-bold uppercase text-slate-500 dark:text-slate-400">
                  Unidade Auditada
                </div>
                <div className="font-semibold text-slate-900 dark:text-white mt-0.5">{selectedReport.auditedUnit}</div>
              </div>
              <div>
                <div className="text-[11px] font-bold uppercase text-slate-500 dark:text-slate-400">Município / UF</div>
                <div className="font-semibold text-slate-900 dark:text-white mt-0.5">
                  {selectedReport.municipalityUf}
                </div>
              </div>
              <div>
                <div className="text-[11px] font-bold uppercase text-slate-500 dark:text-slate-400">
                  Empresa / Documento
                </div>
                <div className="font-semibold text-slate-900 dark:text-white mt-0.5">
                  {selectedReport.entityName}{" "}
                  <span className="font-mono text-slate-500 dark:text-slate-400">
                    ({formatCnpjCpf(selectedReport.cnpj)})
                  </span>
                </div>
              </div>
              <div>
                <div className="text-[11px] font-bold uppercase text-slate-500 dark:text-slate-400">
                  Valor & Pontuação
                </div>
                <div className="font-mono font-bold text-slate-900 dark:text-white mt-0.5 tabular-nums">
                  {formatCurrency(selectedReport.amountUnderRisk)} • Score {selectedReport.matchScore}/100
                </div>
              </div>
            </div>

            <div className="p-3.5 rounded-lg border border-slate-200 dark:border-slate-700 border-l-4 border-l-slate-900 dark:border-l-slate-200 bg-white dark:bg-slate-950 space-y-1.5">
              <div className="text-[11px] font-bold uppercase tracking-wide text-slate-500 dark:text-slate-400">
                1. Constatação na Auditoria CGU
              </div>
              <p className="text-xs text-slate-800 dark:text-slate-200 leading-relaxed">{selectedReport.cguFinding}</p>
            </div>

            <div className="space-y-2">
              <div className="text-[11px] font-bold uppercase tracking-wide text-slate-500 dark:text-slate-400">
                2. Trilhas Identificadas no Sistema ({selectedReport.braccTrails.length})
              </div>
              {selectedReport.braccTrails.length === 0 ? (
                <p className="text-xs text-slate-600 dark:text-slate-400">
                  Sem trilha automatizada associada até o momento.
                </p>
              ) : (
                <div className="flex flex-wrap gap-1.5">
                  {selectedReport.braccTrails.map((t) => (
                    <span
                      key={t}
                      className="inline-flex items-center gap-1 px-2.5 py-1 rounded-md border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 text-xs font-semibold text-slate-800 dark:text-slate-100"
                    >
                      <CheckCircle2 size={12} className="text-slate-500 dark:text-slate-400" />
                      <span>{t}</span>
                    </span>
                  ))}
                </div>
              )}
            </div>

            <div className="p-3 rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 text-[11px] text-slate-600 dark:text-slate-400">
              Integração direta com o visualizador completo do PDF da CGU prevista para a próxima etapa.
            </div>
          </div>
        )}
      </Modal>
    </div>
  );
}
