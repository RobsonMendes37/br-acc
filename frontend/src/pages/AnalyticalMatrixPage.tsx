/**
 * @file AnalyticalMatrixPage.tsx
 * @description Matriz Analítica de Editais e Contratos Auditados com paginação e filtragem 100% server-side,
 * gaveta lateral de inspeção (560px), fundamentação legal (Lei 14.133 / TCU) e exportação CSV em streaming.
 */
import { useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router";
import { Download, RefreshCw, Search, X } from "lucide-react";
import {
  exportContractsCsvBlob,
  getContractsPaginated,
} from "@/core/api/endpoints";
import { CATEGORIES, CATEGORY_BY_ID, getCategoryConfigOrFallback } from "@/core/domain/trilhasCatalog";
import { CATEGORY_WEIGHTS } from "@/core/domain/scoreFormula";
import type { AnomalyCategoryConfig, ContractRiskProfile, TrailRow } from "@/core/domain/trilhasTypes";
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
import {
  CANONICAL_DATASETS,
  VALUE_RANGE_OPTIONS,
  isYearAllowedForDatasets,
  type SortOption,
  type ValueRangeKey,
} from "@/widgets/analytical-matrix/contractFilterEngine";
import { ContractFiltersModal } from "@/widgets/analytical-matrix/ContractFiltersModal";
import { ForensicCsvExportModal } from "@/widgets/inspection-drawer/ForensicCsvExportModal";
import { InspectionDrawer560 } from "@/widgets/inspection-drawer/InspectionDrawer560";
import { LegalBasisModal } from "@/widgets/trails/LegalBasisModal";

export function AnalyticalMatrixPage() {
  const navigate = useNavigate();
  const { contractsFacets, contractsSummary, contractsTotal, loadDashboards } = useAuditDataStore();
  const { density } = useAuditorProfileStore();
  const { pushToast } = useToastStore();

  const [search, setSearch] = useState("");
  const debouncedSearch = useDebouncedValue(search, 300);
  const [riskFilter, setRiskFilter] = useState("ALL");
  const [categoryFilter, setCategoryFilter] = useState("ALL");
  const [selectedDatasets, setSelectedDatasets] = useState<string[]>([]);
  const [yearFilter, setYearFilter] = useState("ALL");
  const [selectedValueRanges, setSelectedValueRanges] = useState<ValueRangeKey[]>([]);
  const [sortOption, setSortOption] = useState<SortOption>("score_desc");
  const [filtersOpen, setFiltersOpen] = useState(false);
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(25);

  const [selectedContract, setSelectedContract] = useState<ContractRiskProfile | null>(null);
  const [exportOpen, setExportOpen] = useState(false);
  const [inspectedCategory, setInspectedCategory] = useState<{
    config: AnomalyCategoryConfig;
    contractId?: string;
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
      risk: riskFilter,
      datasets: selectedDatasets,
      year: yearFilter,
      category: categoryFilter,
      value_ranges: selectedValueRanges,
      sort: sortOption,
    }),
    [page, pageSize, debouncedSearch, riskFilter, selectedDatasets, yearFilter, categoryFilter, selectedValueRanges, sortOption],
  );

  const { data, loading, error, refresh } = useServerPaginatedList({
    params: queryParams,
    fetcher: getContractsPaginated,
    errorFallback: "Falha ao consultar editais e contratos auditados.",
  });

  const rows = (data?.items ?? []) as ContractRiskProfile[];
  const total = Number(data?.total ?? 0) || 0;
  const totalPages = Math.max(1, Number(data?.total_pages ?? 1) || 1);
  const summary = data?.summary ?? null;
  const effectiveFacets = data?.facets ?? contractsFacets;
  const availableDatasets = effectiveFacets?.availableDatasets?.length
    ? effectiveFacets.availableDatasets
    : CANONICAL_DATASETS;
  const detectedCategories = effectiveFacets?.detectedCategories ?? [];

  const availableYears = useMemo(
    () =>
      (effectiveFacets?.availableYears ?? [])
        .filter((y) => y >= 2020 && isYearAllowedForDatasets(y, selectedDatasets))
        .sort((a, b) => b - a),
    [effectiveFacets, selectedDatasets],
  );
  const showOlderOption = useMemo(
    () => isYearAllowedForDatasets("older", selectedDatasets),
    [selectedDatasets],
  );

  const safePage = Math.min(page, totalPages);

  const hasActiveFilters =
    Boolean(search.trim()) ||
    riskFilter !== "ALL" ||
    categoryFilter !== "ALL" ||
    selectedDatasets.length > 0 ||
    yearFilter !== "ALL" ||
    selectedValueRanges.length > 0;
  const modalFilterCount =
    selectedDatasets.length +
    selectedValueRanges.length +
    (yearFilter !== "ALL" ? 1 : 0) +
    (categoryFilter !== "ALL" ? 1 : 0);
  const hasAnyFilterOrSort = hasActiveFilters || sortOption !== "score_desc";

  const clearAllFilters = () => {
    setSearch("");
    setRiskFilter("ALL");
    setCategoryFilter("ALL");
    setSelectedDatasets([]);
    setYearFilter("ALL");
    setSelectedValueRanges([]);
    setSortOption("score_desc");
    setPage(1);
  };

  const handleRefresh = () => {
    refresh();
    void loadDashboards(true);
  };

  const toggleDataset = (ds: string) => {
    const next = selectedDatasets.includes(ds)
      ? selectedDatasets.filter((d) => d !== ds)
      : [...selectedDatasets, ds];
    setSelectedDatasets(next);
    setPage(1);
    if (yearFilter !== "ALL") {
      const targetYear = yearFilter === "older" ? "older" : Number(yearFilter);
      if ((targetYear === "older" || !Number.isNaN(targetYear)) && !isYearAllowedForDatasets(targetYear, next)) {
        setYearFilter("ALL");
      }
    }
  };

  const toggleValueRange = (range: ValueRangeKey) => {
    setSelectedValueRanges((prev) => (prev.includes(range) ? prev.filter((r) => r !== range) : [...prev, range]));
    setPage(1);
  };

  const selectedCategoryName =
    categoryFilter === "ALL"
      ? null
      : (detectedCategories.find(([id]) => id === categoryFilter)?.[1] ??
        CATEGORY_BY_ID.get(categoryFilter)?.name ??
        categoryFilter);

  const activeChips: ActiveFilterChipItem[] = [
    ...selectedDatasets.map((ds) => ({
      key: `ds-${ds}`,
      label: `Fonte: ${ds}`,
      onRemove: () => toggleDataset(ds),
    })),
    ...selectedValueRanges.map((range) => {
      const label = VALUE_RANGE_OPTIONS.find((opt) => opt.value === range)?.label ?? range;
      return {
        key: `val-${range}`,
        label: `Valor: ${label}`,
        onRemove: () => toggleValueRange(range),
      };
    }),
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
  ];

  const columns: DataColumn<ContractRiskProfile>[] = [
    {
      key: "contrato",
      header: "Edital / Contrato & Base",
      render: (c) => (
        <div className="space-y-0.5 max-w-[230px]">
          <div className="font-mono font-bold text-slate-900 dark:text-white truncate">{c.idContrato}</div>
          <div className="text-[10px] font-semibold text-slate-500">
            {c.dataset || "PNCP"} • {c.dataAssinatura || c.ano || "S/D"}
          </div>
          {c.objeto && (
            <div className="text-[11px] text-slate-600 dark:text-slate-400 truncate" title={c.objeto}>
              {c.objeto}
            </div>
          )}
        </div>
      ),
    },
    {
      key: "fornecedor",
      header: "Fornecedor / Órgão Contratante",
      render: (c) => (
        <div className="min-w-[180px]">
          <div className="font-bold text-slate-900 dark:text-white">{c.fornecedorNome}</div>
          <div className="font-mono text-[11px] text-slate-500">
            {formatCnpjCpf(c.fornecedorCnpj)} • {c.orgaoNome}
          </div>
        </div>
      ),
    },
    {
      key: "tipologias",
      header: "Filtros Disparados (passe o mouse ou clique)",
      render: (c) => (
        <div className="flex flex-wrap gap-1.5 max-w-sm">
          {c.anomalias.slice(0, 3).map((a) => {
            const cat = CATEGORY_BY_ID.get(a.categoryId);
            return (
              <TypologyChip
                key={a.categoryId}
                label={a.categoryName}
                weight={CATEGORY_WEIGHTS[a.categoryId] ?? 15}
                summary={cat?.shortSummary ?? "Indicador calculado pelo motor multi-critério sobre contratos, editais e QSA."}
                legalBasis={cat?.legalBasis ?? "Lei nº 14.133/2021 • TCU"}
                onClick={(e) => {
                  e.stopPropagation();
                  setInspectedCategory({
                    config: getCategoryConfigOrFallback(a.categoryId, a.categoryName),
                    contractId: c.idContrato,
                    highlightText: a.highlightText,
                    count: a.count,
                  });
                }}
              />
            );
          })}
          {c.anomalias.length > 3 && (
            <span className="px-1.5 py-0.5 rounded bg-slate-100 dark:bg-slate-800 font-mono text-[10px] font-bold text-slate-600">
              +{c.anomalias.length - 3}
            </span>
          )}
        </div>
      ),
    },
    {
      key: "valor",
      header: "Valor",
      align: "right",
      render: (c) => <span className="font-mono font-bold tabular-nums">{formatCurrency(c.valorContrato)}</span>,
    },
    {
      key: "sev",
      header: "Severidade",
      render: (c) => (
        <RiskBadge level={mapRiskLabel(c.nivelRisco)}>
          {c.nivelRisco} • {c.scoreRisco}/100
        </RiskBadge>
      ),
    },
  ];

  const drawerRow: TrailRow | null = selectedContract
    ? {
        id_contrato: selectedContract.idContrato,
        nome_fornecedor: selectedContract.fornecedorNome,
        cnpj_fornecedor: selectedContract.fornecedorCnpj,
        orgao_nome: selectedContract.orgaoNome,
        valor_contrato: selectedContract.valorContrato,
        data_assinatura: selectedContract.dataAssinatura ?? undefined,
        objeto_contrato: selectedContract.objeto ?? undefined,
        id_no_fornecedor: selectedContract.nodeId ?? selectedContract.fornecedorCnpj,
      }
    : null;
  const drawerTrail =
    (selectedContract?.anomalias[0]?.categoryId
      ? CATEGORY_BY_ID.get(selectedContract.anomalias[0].categoryId)
      : undefined) ?? CATEGORIES[0]!;

  const kpiTotalContracts = summary?.totalContracts ?? (hasActiveFilters ? total : contractsTotal || total);
  const kpiCriticalCount = summary?.criticalCount ?? (hasActiveFilters ? 0 : contractsSummary?.criticalCount ?? 0);
  const kpiTotalValue =
    summary?.totalValueUnderRisk ?? (hasActiveFilters ? 0 : contractsSummary?.totalValueUnderRisk ?? 0);

  return (
    <div className="h-full flex min-h-0">
      <div className="flex-1 min-w-0 overflow-y-auto px-4 sm:px-6 py-5 sm:py-6 space-y-4">
        <PageHeader
          title="Editais e Contratos Auditados"
          subtitle="Exibe editais e contratos com pelo menos 1 irregularidade identificada nas trilhas de auditoria (para pesquisar toda a base do grafo, use a Busca de Entidades)."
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
            </>
          }
        />

        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          <KpiCard
            label="Editais e Contratos"
            value={kpiTotalContracts.toLocaleString("pt-BR")}
            accent={<RiskBadge level="atencao">Auditados</RiskBadge>}
            subtext="Com ao menos 1 irregularidade detectada"
          />
          <KpiCard
            label="Contratos Críticos (≥ 70)"
            value={kpiCriticalCount.toLocaleString("pt-BR")}
            accent={<RiskBadge level="critico">Prioridade</RiskBadge>}
          />
          <KpiCard
            label="Montante sob Análise"
            value={formatCurrency(kpiTotalValue)}
            accent={<RiskBadge level="alto">Materialidade</RiskBadge>}
          />
        </div>

        <Card className="p-4 space-y-3">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div
              role="group"
              aria-label="Filtrar editais e contratos por nível de risco"
              className="flex flex-wrap gap-1.5"
            >
              {[
                { id: "ALL", label: "Todos" },
                { id: "CRÍTICO", label: "Crítico (≥ 70)" },
                { id: "ALTO", label: "Alto (40–69)" },
                { id: "MÉDIO", label: "Médio" },
                { id: "BAIXO", label: "Baixo" },
              ].map((item) => (
                <button
                  key={item.id}
                  type="button"
                  onClick={() => {
                    setRiskFilter(item.id);
                    setPage(1);
                  }}
                  className={`h-8 px-3 rounded-md border text-xs font-bold cursor-pointer transition-colors ${getMonochromePillClass(riskFilter === item.id)}`}
                >
                  {item.label}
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
                placeholder="Buscar contrato, fornecedor, edital, CNPJ, órgão ou objeto..."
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
              rowKey={(c) => c.idContrato}
              selectedKey={selectedContract?.idContrato ?? null}
              onRowClick={setSelectedContract}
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
              itemLabel="editais e contratos"
            />
          </div>
        )}
      </div>

      <ContractFiltersModal
        open={filtersOpen}
        onClose={() => setFiltersOpen(false)}
        activeCount={hasAnyFilterOrSort ? Math.max(1, modalFilterCount) : 0}
        onClear={clearAllFilters}
        availableDatasets={availableDatasets}
        selectedDatasets={selectedDatasets}
        onToggleDataset={toggleDataset}
        selectedValueRanges={selectedValueRanges}
        onToggleValueRange={toggleValueRange}
        yearFilter={yearFilter}
        onYearChange={(yr) => {
          setYearFilter(yr);
          setPage(1);
        }}
        availableYears={availableYears}
        showOlderOption={showOlderOption}
        categoryFilter={categoryFilter}
        onCategoryChange={(cat) => {
          setCategoryFilter(cat);
          setPage(1);
        }}
        detectedCategories={detectedCategories}
        sortOption={sortOption}
        onSortChange={(s) => {
          setSortOption(s);
          setPage(1);
        }}
      />
      <InspectionDrawer560
        open={Boolean(selectedContract)}
        onClose={() => setSelectedContract(null)}
        row={drawerRow}
        trail={drawerTrail}
      />
      <LegalBasisModal
        category={inspectedCategory?.config ?? null}
        weightPoints={inspectedCategory ? CATEGORY_WEIGHTS[inspectedCategory.config.id] ?? 15 : undefined}
        entityContext={
          inspectedCategory?.contractId
            ? {
                label: `Contrato / Edital ${inspectedCategory.contractId}`,
                highlightText: inspectedCategory.highlightText,
                count: inspectedCategory.count,
              }
            : undefined
        }
        onClose={() => setInspectedCategory(null)}
        onExploreTrail={(id) => navigate(`/app/trilhas/${encodeURIComponent(id)}`)}
      />

      <ForensicCsvExportModal
        open={exportOpen}
        onClose={() => setExportOpen(false)}
        defaultFilename="editais_contratos_auditados.csv"
        totalRecords={total}
        availableColumns={[
          { key: "idContrato", label: "ID Contrato / Edital" },
          { key: "fornecedorCnpj", label: "CNPJ/CPF Fornecedor" },
          { key: "fornecedorNome", label: "Fornecedor" },
          { key: "valorContrato", label: "Valor (R$)" },
        ]}
        onConfirm={({ filename, delimiter, selectedKeys, auditNote }) => {
          void (async () => {
            try {
              const blob = await exportContractsCsvBlob({
                ...queryParams,
                delimiter,
                filename,
                auditNote,
                columns: selectedKeys,
              });
              downloadBlobFile(blob, filename);
              pushToast("info", "Exportação CSV concluída.");
            } catch {
              pushToast("error", "Falha ao exportar planilha CSV de contratos.");
            }
          })();
        }}
      />
    </div>
  );
}
