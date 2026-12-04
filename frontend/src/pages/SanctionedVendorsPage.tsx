/**
 * @file SanctionedVendorsPage.tsx
 * @description Matriz de Fornecedores Auditados com paginação e filtragem 100% server-side sobre toda a base,
 * decomposição proporcional de score, fundamentação legal em 1 clique e exportação CSV em streaming.
 */
import { useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router";
import { Building2, Calculator, Check, Copy, Download, RefreshCw, Search, X } from "lucide-react";
import {
  exportVendorsCsvBlob,
  getVendorDetail,
  getVendorsPaginated,
} from "@/core/api/endpoints";
import { CATEGORY_BY_ID, getCategoryConfigOrFallback } from "@/core/domain/trilhasCatalog";
import { CATEGORY_WEIGHTS } from "@/core/domain/scoreFormula";
import type { AnomalyCategoryConfig, VendorRiskProfile } from "@/core/domain/trilhasTypes";
import { useAuditDataStore } from "@/core/domain/useAuditDataStore";
import { useAuditorProfileStore } from "@/core/domain/useAuditorProfileStore";
import { useToastStore } from "@/core/domain/useToastStore";
import { downloadBlobFile } from "@/core/domain/csvExporter";
import { formatCnpjCpf, formatCurrency } from "@/core/security/lgpdMask";
import { useDebouncedValue, useServerPaginatedList } from "@/shared/hooks/useServerPaginatedList";
import {
  ActiveFilterChips,
  Button,
  Card,
  DataTable,
  FilterModalTrigger,
  KpiCard,
  PageHeader,
  PaginationBar,
  RiskBadge,
  StateFeedback,
  TypologyChip,
  getMonochromePillClass,
  mapRiskLabel,
  type ActiveFilterChipItem,
  type DataColumn,
} from "@/shared/ui";
import { ForensicCsvExportModal } from "@/widgets/inspection-drawer/ForensicCsvExportModal";
import { LegalBasisModal } from "@/widgets/trails/LegalBasisModal";
import {
  CANONICAL_DATASETS,
  FAMILY_FILTERS,
  type FamilyFilter,
  type VendorSortOption,
} from "@/widgets/vendors/vendorFilterEngine";
import { VendorEvidenceModal, VendorFiltersModal, VendorScoreFormulaModal } from "@/widgets/vendors/VendorModals";

export function SanctionedVendorsPage() {
  const navigate = useNavigate();
  const { vendorsFacets, vendorsSummary, vendorsTotal, loadDashboards } = useAuditDataStore();
  const { density } = useAuditorProfileStore();
  const { pushToast } = useToastStore();

  const [search, setSearch] = useState("");
  const debouncedSearch = useDebouncedValue(search, 300);
  const [family, setFamily] = useState<FamilyFilter>("ALL");
  const [selectedRisks, setSelectedRisks] = useState<string[]>([]);
  const [selectedDatasets, setSelectedDatasets] = useState<string[]>([]);
  const [categoryFilter, setCategoryFilter] = useState("ALL");
  const [yearFilter, setYearFilter] = useState("ALL");
  const [sortOption, setSortOption] = useState<VendorSortOption>("score_desc");
  const [filtersOpen, setFiltersOpen] = useState(false);
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(25);

  const [copiedCnpj, setCopiedCnpj] = useState<string | null>(null);
  const [exportOpen, setExportOpen] = useState(false);
  const [formulaOpen, setFormulaOpen] = useState(false);
  const [evidenceVendor, setEvidenceVendor] = useState<VendorRiskProfile | null>(null);
  const [inspectedCategory, setInspectedCategory] = useState<{
    config: AnomalyCategoryConfig;
    vendorName?: string;
    highlightText?: string;
    count?: number;
  } | null>(null);

  useEffect(() => {
    void loadDashboards(false);
  }, [loadDashboards]);

  const queryParams = useMemo(
    () => ({
      page,
      page_size: pageSize,
      search: debouncedSearch.trim() || undefined,
      family,
      risks: selectedRisks,
      datasets: selectedDatasets,
      category: categoryFilter,
      year: yearFilter,
      sort: sortOption,
    }),
    [page, pageSize, debouncedSearch, family, selectedRisks, selectedDatasets, categoryFilter, yearFilter, sortOption],
  );

  const { data, loading, error, refresh } = useServerPaginatedList({
    params: queryParams,
    fetcher: getVendorsPaginated,
    errorFallback: "Falha ao consultar fornecedores auditados.",
  });

  const rows = (data?.items ?? []) as VendorRiskProfile[];
  const total = Number(data?.total ?? 0) || 0;
  const totalPages = Math.max(1, Number(data?.total_pages ?? 1) || 1);
  const summary = data?.summary ?? null;
  const effectiveFacets = data?.facets ?? vendorsFacets;
  const availableDatasets = effectiveFacets?.availableDatasets?.length
    ? effectiveFacets.availableDatasets
    : CANONICAL_DATASETS;
  const availableYears = effectiveFacets?.availableYears ?? [];
  const detectedCategories = effectiveFacets?.detectedCategories ?? [];

  const hasActiveFilters =
    Boolean(search.trim()) ||
    family !== "ALL" ||
    selectedRisks.length > 0 ||
    selectedDatasets.length > 0 ||
    categoryFilter !== "ALL" ||
    yearFilter !== "ALL";
  const modalFilterCount =
    selectedRisks.length +
    selectedDatasets.length +
    (categoryFilter !== "ALL" ? 1 : 0) +
    (yearFilter !== "ALL" ? 1 : 0);
  const hasAnyFilterOrSort = hasActiveFilters || sortOption !== "score_desc";

  const clearAllFilters = () => {
    setSearch("");
    setFamily("ALL");
    setSelectedRisks([]);
    setSelectedDatasets([]);
    setCategoryFilter("ALL");
    setYearFilter("ALL");
    setSortOption("score_desc");
    setPage(1);
  };

  const handleRefresh = () => {
    refresh();
    void loadDashboards(true);
  };

  const toggleRisk = (risk: string) => {
    setSelectedRisks((prev) => (prev.includes(risk) ? prev.filter((r) => r !== risk) : [...prev, risk]));
    setPage(1);
  };
  const toggleDataset = (ds: string) => {
    setSelectedDatasets((prev) => (prev.includes(ds) ? prev.filter((d) => d !== ds) : [...prev, ds]));
    setPage(1);
  };

  const selectedCategoryName =
    categoryFilter === "ALL"
      ? null
      : (detectedCategories.find(([id]) => id === categoryFilter)?.[1] ??
        CATEGORY_BY_ID.get(categoryFilter)?.name ??
        categoryFilter);

  const activeChips: ActiveFilterChipItem[] = [
    ...selectedRisks.map((risk) => ({
      key: `risk-${risk}`,
      label: `Risco: ${risk}`,
      onRemove: () => toggleRisk(risk),
    })),
    ...selectedDatasets.map((ds) => ({
      key: `ds-${ds}`,
      label: `Fonte: ${ds}`,
      onRemove: () => toggleDataset(ds),
    })),
    ...(selectedCategoryName
      ? [
          {
            key: "cat",
            label: `Tipologia: ${selectedCategoryName}`,
            onRemove: () => {
              setCategoryFilter("ALL");
              setPage(1);
            },
          },
        ]
      : []),
    ...(yearFilter !== "ALL"
      ? [
          {
            key: "year",
            label: `Ano: ${yearFilter === "older" ? "Anteriores a 2020" : yearFilter}`,
            onRemove: () => {
              setYearFilter("ALL");
              setPage(1);
            },
          },
        ]
      : []),
  ];

  const handleOpenEvidence = (vendor: VendorRiskProfile) => {
    setEvidenceVendor(vendor);
    void getVendorDetail({ cnpj: vendor.cnpj, nodeId: vendor.nodeId })
      .then((full) => {
        setEvidenceVendor((curr) =>
          curr && (curr.cnpj === full.cnpj || curr.nodeId === full.nodeId) ? full : curr,
        );
      })
      .catch(() => undefined);
  };

  const columns: DataColumn<VendorRiskProfile>[] = [
    {
      key: "nome",
      header: "Fornecedor / CNPJ",
      render: (v) => (
        <div>
          <div className="font-bold text-slate-900 dark:text-white">{v.nome}</div>
          <div className="flex items-center gap-1.5 font-mono text-[11px] text-slate-500">
            <span>{formatCnpjCpf(v.cnpj)}</span>
            {v.cnpj && (
              <button
                type="button"
                aria-label={`Copiar CNPJ de ${v.nome}`}
                title="Copiar CNPJ"
                onClick={(e) => {
                  e.stopPropagation();
                  navigator.clipboard?.writeText(v.cnpj);
                  setCopiedCnpj(v.cnpj);
                  pushToast("info", "CNPJ copiado para a área de transferência.");
                  setTimeout(() => setCopiedCnpj(null), 1500);
                }}
                className="p-0.5 rounded hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-400 hover:text-slate-700 dark:hover:text-slate-200 cursor-pointer transition-colors"
              >
                {copiedCnpj === v.cnpj ? <Check size={11} className="text-emerald-600" /> : <Copy size={11} />}
              </button>
            )}
          </div>
        </div>
      ),
    },
    {
      key: "tipologias",
      header: "Tipologias & Indícios (passe o mouse ou clique)",
      render: (v) => (
        <div className="flex flex-wrap gap-1.5 max-w-md">
          {v.anomalias.slice(0, 4).map((a) => {
            const cat = CATEGORY_BY_ID.get(a.categoryId);
            return (
              <TypologyChip
                key={a.categoryId}
                label={a.categoryName}
                weight={CATEGORY_WEIGHTS[a.categoryId] ?? 15}
                summary={cat?.shortSummary ?? "Indicador calculado pelo motor multi-critério sobre contratos e QSA."}
                legalBasis={cat?.legalBasis ?? "Lei nº 14.133/2021 • TCU"}
                onClick={(e) => {
                  e.stopPropagation();
                  setInspectedCategory({
                    config: getCategoryConfigOrFallback(a.categoryId, a.categoryName),
                    vendorName: v.nome,
                    highlightText: a.highlightText,
                    count: a.count,
                  });
                }}
              />
            );
          })}
          {v.anomalias.length > 4 && (
            <span className="px-1.5 py-0.5 rounded bg-slate-100 dark:bg-slate-800 font-mono text-[10px] font-bold text-slate-600">
              +{v.anomalias.length - 4}
            </span>
          )}
        </div>
      ),
    },
    {
      key: "contratos",
      header: "Contratos",
      align: "right",
      render: (v) => (
        <div className="font-mono">
          <div className="font-bold tabular-nums">{v.totalContratosUnicos}</div>
          <div className="text-[10px] text-slate-500">{v.totalOcorrencias} ocorr.</div>
        </div>
      ),
    },
    {
      key: "valor",
      header: "Volume sob Risco",
      align: "right",
      render: (v) => <span className="font-mono font-bold tabular-nums">{formatCurrency(v.valorTotalSobRisco)}</span>,
    },
    {
      key: "score",
      header: "Score & Severidade",
      render: (v) => (
        <RiskBadge level={mapRiskLabel(v.nivelRisco)}>
          {v.nivelRisco} • {v.scoreRisco}/100
        </RiskBadge>
      ),
    },
    {
      key: "acoes",
      header: "Ações",
      align: "right",
      render: (v) => (
        <Button
          size="sm"
          variant="outline"
          onClick={(e) => {
            e.stopPropagation();
            navigate(`/app/empresa/${encodeURIComponent(v.nodeId ?? v.cnpj)}`);
          }}
        >
          <Building2 size={13} />
          <span>Ver empresa</span>
        </Button>
      ),
    },
  ];

  const safePage = Math.min(page, totalPages);
  const kpiTotalVendors = summary?.totalVendors ?? (hasActiveFilters ? total : vendorsTotal || total);
  const kpiCriticalCount = summary?.criticalCount ?? (hasActiveFilters ? 0 : vendorsSummary?.criticalCount ?? 0);
  const kpiTotalVolume =
    summary?.totalValueUnderRisk ?? (hasActiveFilters ? 0 : vendorsSummary?.totalValueUnderRisk ?? 0);

  return (
    <div className="w-full px-4 sm:px-6 py-5 sm:py-6 space-y-4">
      <PageHeader
        title="Fornecedores Auditados"
        subtitle="Exibe fornecedores com pelo menos 1 irregularidade identificada nas trilhas de auditoria (para pesquisar toda a base do grafo, use a Busca de Entidades)."
        actions={
          <>
            <Button variant="outline" size="sm" onClick={handleRefresh} disabled={loading}>
              <RefreshCw size={13} className={loading ? "animate-spin" : ""} />
              <span>Atualizar</span>
            </Button>
            <Button variant="outline" size="sm" onClick={() => setExportOpen(true)}>
              <Download size={13} />
              <span>Exportar CSV</span>
            </Button>
            <Button variant="outline" size="sm" onClick={() => setFormulaOpen(true)}>
              <Calculator size={13} />
              <span>Fórmula do Score</span>
            </Button>
          </>
        }
      />

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <KpiCard
          label="Total de Fornecedores"
          value={kpiTotalVendors.toLocaleString("pt-BR")}
          accent={<RiskBadge level="atencao">Auditados</RiskBadge>}
          subtext="Com ao menos 1 irregularidade detectada"
        />
        <KpiCard
          label="Risco Crítico"
          value={kpiCriticalCount.toLocaleString("pt-BR")}
          accent={<RiskBadge level="critico">Prioridade</RiskBadge>}
        />
        <KpiCard
          label="Montante Associado"
          value={formatCurrency(kpiTotalVolume)}
          accent={<RiskBadge level="alto">Exposição</RiskBadge>}
        />
      </div>

      <Card className="p-4 space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div
            role="group"
            aria-label="Filtrar fornecedores por família de irregularidade"
            className="flex flex-wrap gap-1.5"
          >
            {FAMILY_FILTERS.map((f) => (
              <button
                key={f.id}
                type="button"
                onClick={() => {
                  setFamily(f.id);
                  setPage(1);
                }}
                className={`h-8 px-3 rounded-md border text-xs font-bold cursor-pointer transition-colors ${getMonochromePillClass(family === f.id)}`}
              >
                {f.label}
              </button>
            ))}
          </div>
          {hasAnyFilterOrSort && (
            <Button variant="ghost" size="sm" onClick={clearAllFilters}>
              <X size={13} />
              <span>Limpar filtros</span>
            </Button>
          )}
        </div>
        <div className="flex items-center gap-2.5">
          <div className="relative flex-1 flex items-center">
            <Search size={14} className="absolute left-3 text-slate-400" />
            <input
              value={search}
              onChange={(e) => {
                setSearch(e.target.value);
                setPage(1);
              }}
              placeholder="Buscar fornecedor por razão social, CNPJ ou tipologia..."
              className="w-full h-9 pl-9 pr-3 rounded-md border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-950 text-xs"
            />
          </div>
          <FilterModalTrigger activeCount={modalFilterCount} onClick={() => setFiltersOpen(true)} />
        </div>
        <ActiveFilterChips chips={activeChips} />
      </Card>

      {loading && rows.length === 0 ? (
        <StateFeedback state="loading" />
      ) : error && rows.length === 0 ? (
        <StateFeedback state="error" description={error} onRetry={handleRefresh} />
      ) : rows.length === 0 ? (
        <StateFeedback state="empty" onClearFilters={clearAllFilters} />
      ) : (
        <div className={`space-y-3 transition-opacity ${loading ? "opacity-75" : ""}`}>
          <DataTable
            columns={columns}
            rows={rows}
            density={density}
            rowKey={(v) => v.cnpj || v.nome}
            onRowClick={handleOpenEvidence}
          />
          <PaginationBar
            page={safePage}
            pageSize={pageSize}
            totalItems={total}
            onPageChange={setPage}
            onPageSizeChange={(sz) => {
              setPageSize(sz);
              setPage(1);
            }}
            itemLabel="fornecedores"
          />
        </div>
      )}

      <LegalBasisModal
        category={inspectedCategory?.config ?? null}
        weightPoints={inspectedCategory ? CATEGORY_WEIGHTS[inspectedCategory.config.id] ?? 15 : undefined}
        entityContext={
          inspectedCategory?.vendorName
            ? {
                label: inspectedCategory.vendorName,
                highlightText: inspectedCategory.highlightText,
                count: inspectedCategory.count,
              }
            : undefined
        }
        onClose={() => setInspectedCategory(null)}
        onExploreTrail={(id) => navigate(`/app/trilhas/${encodeURIComponent(id)}`)}
      />
      <VendorScoreFormulaModal open={formulaOpen} onClose={() => setFormulaOpen(false)} />
      <VendorEvidenceModal
        vendor={evidenceVendor}
        onClose={() => setEvidenceVendor(null)}
        onOpenDossier={(v) => navigate(`/app/empresa/${encodeURIComponent(v.nodeId ?? v.cnpj)}`)}
      />
      <VendorFiltersModal
        open={filtersOpen}
        onClose={() => setFiltersOpen(false)}
        activeCount={hasAnyFilterOrSort ? Math.max(1, modalFilterCount) : 0}
        onClear={clearAllFilters}
        selectedRisks={selectedRisks}
        onToggleRisk={toggleRisk}
        availableDatasets={availableDatasets}
        selectedDatasets={selectedDatasets}
        onToggleDataset={toggleDataset}
        categoryFilter={categoryFilter}
        onCategoryChange={(cat) => {
          setCategoryFilter(cat);
          setPage(1);
        }}
        detectedCategories={detectedCategories}
        yearFilter={yearFilter}
        onYearChange={(yr) => {
          setYearFilter(yr);
          setPage(1);
        }}
        availableYears={availableYears}
        sortOption={sortOption}
        onSortChange={(s) => {
          setSortOption(s);
          setPage(1);
        }}
      />
      <ForensicCsvExportModal
        open={exportOpen}
        onClose={() => setExportOpen(false)}
        defaultFilename="fornecedores_auditados.csv"
        totalRecords={total}
        availableColumns={[
          { key: "cnpj", label: "CNPJ/CPF Fornecedor" },
          { key: "nome", label: "Razão Social" },
          { key: "scoreRisco", label: "Score de Risco" },
          { key: "nivelRisco", label: "Nível" },
          { key: "totalContratosUnicos", label: "Contratos Únicos" },
          { key: "valorTotalSobRisco", label: "Volume sob Risco (R$)" },
        ]}
        onConfirm={({ filename, delimiter, selectedKeys, auditNote }) => {
          void (async () => {
            try {
              const blob = await exportVendorsCsvBlob({
                ...queryParams,
                delimiter,
                filename,
                auditNote,
                columns: selectedKeys,
              });
              downloadBlobFile(blob, filename);
              pushToast("info", "Exportação CSV concluída.");
            } catch {
              pushToast("error", "Falha ao exportar planilha CSV de fornecedores.");
            }
          })();
        }}
      />
    </div>
  );
}
