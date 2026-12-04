/**
 * @file ContractFiltersModal.tsx
 * @description Janela modal de filtros avançados e ordenação de editais e contratos
 * para a tela `AnalyticalMatrixPage`.
 */
import { CATEGORY_WEIGHTS } from "@/core/domain/scoreFormula";
import { FilterModal } from "@/shared/ui";
import {
  VALUE_RANGE_OPTIONS,
  type SortOption,
  type ValueRangeKey,
} from "./contractFilterEngine";

export interface ContractFiltersModalProps {
  open: boolean;
  onClose: () => void;
  activeCount: number;
  onClear: () => void;
  availableDatasets: string[];
  selectedDatasets: string[];
  onToggleDataset: (ds: string) => void;
  selectedValueRanges: ValueRangeKey[];
  onToggleValueRange: (range: ValueRangeKey) => void;
  yearFilter: string;
  onYearChange: (year: string) => void;
  availableYears: number[];
  showOlderOption: boolean;
  categoryFilter: string;
  onCategoryChange: (catId: string) => void;
  detectedCategories: Array<[string, string]>;
  sortOption: SortOption;
  onSortChange: (sort: SortOption) => void;
}

/** Janela modal reutilizável para combinação de filtros de fontes, faixas de valor, ano, tipologia e ordenação. */
export function ContractFiltersModal({
  open,
  onClose,
  activeCount,
  onClear,
  availableDatasets,
  selectedDatasets,
  onToggleDataset,
  selectedValueRanges,
  onToggleValueRange,
  yearFilter,
  onYearChange,
  availableYears,
  showOlderOption,
  categoryFilter,
  onCategoryChange,
  detectedCategories,
  sortOption,
  onSortChange,
}: ContractFiltersModalProps) {
  return (
    <FilterModal
      open={open}
      onClose={onClose}
      title="Filtros de Editais e Contratos"
      subtitle="Combine fontes públicas, faixas de valor, ano de referência, tipologia e ordenação."
      activeCount={activeCount}
      onClear={onClear}
    >
      <div className="space-y-2">
        <div className="text-[11px] font-bold uppercase tracking-wider text-slate-600 dark:text-slate-400">
          Fontes de dados
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-2">
          {availableDatasets.map((ds) => {
            const checked = selectedDatasets.includes(ds);
            return (
              <label
                key={ds}
                className={`flex items-center gap-2 px-3 py-2 rounded-lg border cursor-pointer transition-colors ${
                  checked
                    ? "border-slate-900 bg-slate-100 dark:border-white dark:bg-slate-800 text-slate-900 dark:text-white font-semibold"
                    : "border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-950 text-slate-700 dark:text-slate-300"
                }`}
              >
                <input
                  type="checkbox"
                  checked={checked}
                  onChange={() => onToggleDataset(ds)}
                  className="h-3.5 w-3.5 accent-slate-900 dark:accent-white"
                />
                <span className="truncate">{ds}</span>
              </label>
            );
          })}
        </div>
      </div>

      <div className="space-y-2">
        <div className="text-[11px] font-bold uppercase tracking-wider text-slate-600 dark:text-slate-400">
          Faixas de valor
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
          {VALUE_RANGE_OPTIONS.map((opt) => {
            const checked = selectedValueRanges.includes(opt.value);
            return (
              <label
                key={opt.value}
                className={`flex items-center gap-2 px-3 py-2 rounded-lg border cursor-pointer transition-colors ${
                  checked
                    ? "border-slate-900 bg-slate-100 dark:border-white dark:bg-slate-800 text-slate-900 dark:text-white font-semibold"
                    : "border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-950 text-slate-700 dark:text-slate-300"
                }`}
              >
                <input
                  type="checkbox"
                  checked={checked}
                  onChange={() => onToggleValueRange(opt.value)}
                  className="h-3.5 w-3.5 accent-slate-900 dark:accent-white"
                />
                <span>{opt.label}</span>
              </label>
            );
          })}
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
        <div className="space-y-1.5">
          <label
            htmlFor="matrix-year-filter"
            className="block text-[11px] font-bold uppercase tracking-wider text-slate-600 dark:text-slate-400"
          >
            Ano de referência
          </label>
          <select
            id="matrix-year-filter"
            aria-label="Filtrar por ano"
            value={yearFilter}
            onChange={(e) => onYearChange(e.target.value)}
            className="w-full h-9 px-3 rounded-md border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-950 text-xs font-semibold"
          >
            <option value="ALL">Todos os Anos</option>
            {availableYears.map((y) => (
              <option key={y} value={String(y)}>
                {y}
              </option>
            ))}
            {showOlderOption && <option value="older">Anteriores a 2020</option>}
          </select>
        </div>

        <div className="space-y-1.5">
          <label
            htmlFor="matrix-category-filter"
            className="block text-[11px] font-bold uppercase tracking-wider text-slate-600 dark:text-slate-400"
          >
            Tipologia específica
          </label>
          <select
            id="matrix-category-filter"
            aria-label="Filtrar por tipologia ou filtro"
            value={categoryFilter}
            onChange={(e) => onCategoryChange(e.target.value)}
            className="w-full h-9 px-3 rounded-md border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-950 text-xs font-semibold"
          >
            <option value="ALL">Todas as Tipologias ({detectedCategories.length || 90})</option>
            {detectedCategories.map(([id, name]) => (
              <option key={id} value={id}>
                {name} (+{CATEGORY_WEIGHTS[id] ?? 15} pts)
              </option>
            ))}
          </select>
        </div>
      </div>

      <div className="space-y-1.5">
        <label
          htmlFor="matrix-sort-option"
          className="block text-[11px] font-bold uppercase tracking-wider text-slate-600 dark:text-slate-400"
        >
          Ordenação
        </label>
        <select
          id="matrix-sort-option"
          aria-label="Ordenar editais e contratos"
          value={sortOption}
          onChange={(e) => onSortChange(e.target.value as SortOption)}
          className="w-full h-9 px-3 rounded-md border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-950 text-xs font-semibold"
        >
          <option value="score_desc">Maior Score de Risco</option>
          <option value="value_desc">Maior Valor (R$)</option>
          <option value="date_desc">Mais Recente</option>
          <option value="anomalies_desc">Mais Filtros Disparados</option>
        </select>
      </div>
    </FilterModal>
  );
}
