/**
 * @file VendorModals.tsx
 * @description Modais especializados da tela de Fornecedores Auditados:
 * - `VendorScoreFormulaModal`: Explicação algorítmica da equação de score (0–100) e pesos por família.
 * - `VendorEvidenceModal`: Decomposição proporcional do score do fornecedor e evidências por tipologia.
 * - `VendorFiltersModal`: Janela modal de filtros avançados multi-seleção e ordenação.
 */
import { useMemo } from "react";
import { Calculator } from "lucide-react";
import { CATEGORY_BY_ID } from "@/core/domain/trilhasCatalog";
import {
  CATEGORY_WEIGHTS,
  SCORE_WEIGHT_TIERS,
  computeVendorScoreBreakdown,
} from "@/core/domain/scoreFormula";
import type { VendorRiskProfile } from "@/core/domain/trilhasTypes";
import { formatCnpjCpf } from "@/core/security/lgpdMask";
import { Button, FilterModal, Modal } from "@/shared/ui";
import {
  RISK_OPTIONS,
  type VendorSortOption,
} from "./vendorFilterEngine";

/** Modal de transparência algorítmica explicando a fórmula do score (0–100). */
export function VendorScoreFormulaModal({
  open,
  onClose,
}: {
  open: boolean;
  onClose: () => void;
}) {
  return (
    <Modal
      open={open}
      onClose={onClose}
      maxWidth="xl"
      icon={<Calculator size={18} className="text-sky-600" />}
      title="Transparência Algorítmica — Fórmula Completa do Score (0–100)"
      subtitle="Triagem heurística na listagem (0–100) e Ensemble Híbrido (v3 + Regressão Logística L2) no Perfil da Empresa"
      footer={<Button onClick={onClose}>Fechar explicação</Button>}
    >
      <div className="space-y-4 text-xs">
        <div className="p-3 rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 font-mono text-[11px] text-slate-800 dark:text-slate-200">
          <strong>Equação da Listagem (Triagem Heurística):</strong> Score = min(100, max(15, Σ Peso(Tipologia_i) + Bônus_Reincidência + Bônus_Materialidade))
        </div>

        <div className="space-y-2">
          <div className="font-extrabold text-slate-900 dark:text-white">
            1. Pesos Base por Família de Filtro / Tipologia
          </div>
          <div className="divide-y divide-slate-100 dark:divide-slate-800 border border-slate-200 dark:border-slate-700 rounded-lg overflow-hidden">
            {SCORE_WEIGHT_TIERS.map((row) => (
              <div key={row.tier} className="p-3 bg-white dark:bg-slate-900 space-y-1">
                <div className="flex items-center justify-between gap-2">
                  <span className="font-bold text-slate-900 dark:text-white">{row.tier}</span>
                  <span className="font-mono font-extrabold text-sky-700 dark:text-sky-400">
                    {row.points}
                  </span>
                </div>
                <p className="text-[11px] text-slate-600 dark:text-slate-400">{row.description}</p>
                <div className="font-mono text-[10px] text-slate-500">Exemplos: {row.examples}</div>
              </div>
            ))}
          </div>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          <div className="p-3 rounded-lg border border-slate-200 dark:border-slate-700 space-y-1">
            <div className="font-extrabold text-slate-900 dark:text-white">
              2. Bônus de Reincidência (até +20 pts)
            </div>
            <p className="text-slate-600 dark:text-slate-400">
              Cada ocorrência adicional além da primeira soma{" "}
              <strong className="font-mono">+6 pontos</strong>, limitado ao teto de{" "}
              <strong className="font-mono">+20 pontos</strong>.
            </p>
          </div>
          <div className="p-3 rounded-lg border border-slate-200 dark:border-slate-700 space-y-1">
            <div className="font-extrabold text-slate-900 dark:text-white">
              3. Materialidade Financeira (até +15 pts)
            </div>
            <p className="text-slate-600 dark:text-slate-400">
              Volume sob risco ≥ R$ 50 mil (<strong className="font-mono">+5 pts</strong>), ≥ R$ 200 mil (
              <strong className="font-mono">+10 pts</strong>) ou ≥ R$ 1 milhão (
              <strong className="font-mono">+15 pts</strong>).
            </p>
          </div>
        </div>

        <div className="p-3 rounded-lg border border-sky-200 dark:border-sky-900/60 bg-sky-50/70 dark:bg-sky-950/30 space-y-1.5">
          <div className="font-extrabold text-slate-900 dark:text-white">
            4. Priorização Híbrida no Perfil da Empresa (Heurística v3 + Regressão Logística L2)
          </div>
          <p className="text-slate-600 dark:text-slate-300">
            Ao abrir o <strong>Perfil da Empresa</strong>, o backend extrai 27 features estruturais,
            licitatórias e topológicas do grafo Neo4j (<em>No-CEIS</em>, sem rótulos CGU) e combina os
            dois motores via{" "}
            <strong className="font-mono">Ensemble = min(100, 0,5 · Score_v3 + 0,5 · Score_L2_LogReg)</strong>
            , com calibração analítica de <strong>Elkan (2001)</strong> e explicação dos{" "}
            <strong>Top 5 fatores em log-odds</strong>.
          </p>
        </div>
      </div>
    </Modal>
  );
}

/** Modal de evidências acumuladas e decomposição proporcional do score de um fornecedor. */
export function VendorEvidenceModal({
  vendor,
  onClose,
  onOpenDossier,
}: {
  vendor: VendorRiskProfile | null;
  onClose: () => void;
  onOpenDossier: (vendor: VendorRiskProfile) => void;
}) {
  const breakdown = useMemo(
    () => (vendor ? computeVendorScoreBreakdown(vendor) : null),
    [vendor],
  );

  return (
    <Modal
      open={Boolean(vendor)}
      onClose={onClose}
      maxWidth="lg"
      title={`Evidências & Decomposição do Score — ${vendor?.nome ?? ""}`}
      subtitle={`CNPJ: ${formatCnpjCpf(vendor?.cnpj)} • Score Final: ${vendor?.scoreRisco ?? 0}/100 (${vendor?.nivelRisco ?? ""})`}
      footer={
        vendor && (
          <Button onClick={() => onOpenDossier(vendor)}>
            Ver empresa
          </Button>
        )
      }
    >
      {vendor && breakdown && (
        <div className="space-y-4 text-xs">
          <div className="p-3.5 rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 space-y-2.5">
            <div className="flex items-center justify-between font-bold">
              <span>Proporção de Cada Filtro no Score ({breakdown.cappedScore}/100)</span>
              <span className="font-mono text-[11px] text-slate-500">
                Soma bruta: {breakdown.rawTotal} pts
              </span>
            </div>
            <p className="text-[11px] text-slate-500 dark:text-slate-400">
              Score de triagem heurística na listagem. Ao abrir o <strong>Perfil da Empresa</strong>, é calculado o{" "}
              <strong>Ensemble Híbrido (Motor v3 + Regressão Logística L2)</strong> com fatores explicativos em log-odds.
            </p>
            <div className="h-3 w-full rounded-full bg-slate-200 dark:bg-slate-800 overflow-hidden flex">
              {breakdown.items.map((item) => (
                <div
                  key={item.key}
                  style={{ width: `${Math.max(item.sharePct, 5)}%`, backgroundColor: item.color }}
                  title={`${item.label}: +${item.points} pts (${item.sharePct}%)`}
                />
              ))}
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-1.5 pt-1">
              {breakdown.items.map((item) => (
                <div key={item.key} className="flex items-center justify-between gap-2 text-[11px]">
                  <span className="flex items-center gap-1.5 truncate">
                    <span
                      className="h-2.5 w-2.5 rounded-xs shrink-0"
                      style={{ backgroundColor: item.color }}
                    />
                    <span className="truncate font-semibold">{item.label}</span>
                  </span>
                  <span className="font-mono font-bold shrink-0">
                    +{item.points} pts ({item.sharePct}%)
                  </span>
                </div>
              ))}
            </div>
          </div>

          <div className="space-y-2">
            {vendor.anomalias.map((a) => {
              const cat = CATEGORY_BY_ID.get(a.categoryId);
              const weight = CATEGORY_WEIGHTS[a.categoryId] ?? 15;
              return (
                <div
                  key={a.categoryId}
                  className="p-3 rounded-lg border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 space-y-1"
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-extrabold text-slate-900 dark:text-white">
                      {a.categoryName}
                    </span>
                    <span className="font-mono text-[11px] font-bold text-sky-700">
                      +{weight} pts • {a.count} ocorr.
                    </span>
                  </div>
                  {cat && (
                    <p className="text-[11px] text-slate-600 dark:text-slate-300">
                      {cat.shortSummary}
                    </p>
                  )}
                  {a.highlightText && (
                    <div className="font-mono text-[11px] text-slate-500">{a.highlightText}</div>
                  )}
                  {cat && <div className="font-mono text-[10px] text-sky-700">{cat.legalBasis}</div>}
                </div>
              );
            })}
          </div>
        </div>
      )}
    </Modal>
  );
}

export interface VendorFiltersModalProps {
  open: boolean;
  onClose: () => void;
  activeCount: number;
  onClear: () => void;
  selectedRisks: string[];
  onToggleRisk: (risk: string) => void;
  availableDatasets: string[];
  selectedDatasets: string[];
  onToggleDataset: (ds: string) => void;
  categoryFilter: string;
  onCategoryChange: (catId: string) => void;
  detectedCategories: Array<[string, string]>;
  yearFilter: string;
  onYearChange: (year: string) => void;
  availableYears: number[];
  sortOption: VendorSortOption;
  onSortChange: (sort: VendorSortOption) => void;
}

/** Janela modal de filtros avançados e ordenação de fornecedores. */
export function VendorFiltersModal({
  open,
  onClose,
  activeCount,
  onClear,
  selectedRisks,
  onToggleRisk,
  availableDatasets,
  selectedDatasets,
  onToggleDataset,
  categoryFilter,
  onCategoryChange,
  detectedCategories,
  yearFilter,
  onYearChange,
  availableYears,
  sortOption,
  onSortChange,
}: VendorFiltersModalProps) {
  return (
    <FilterModal
      open={open}
      onClose={onClose}
      title="Filtros de Fornecedores"
      subtitle="Combine múltiplos níveis de risco, fontes públicas, tipologias, ano e ordenação."
      activeCount={activeCount}
      onClear={onClear}
    >
      <div className="space-y-2">
        <div className="text-[11px] font-bold uppercase tracking-wider text-slate-600 dark:text-slate-400">
          Nível de risco
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-2">
          {RISK_OPTIONS.map((opt) => {
            const checked = selectedRisks.includes(opt.value);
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
                  onChange={() => onToggleRisk(opt.value)}
                  className="h-3.5 w-3.5 accent-slate-900 dark:accent-white"
                />
                <span>{opt.label}</span>
              </label>
            );
          })}
        </div>
      </div>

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

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
        <div className="space-y-1.5">
          <label
            htmlFor="vendor-category-filter"
            className="block text-[11px] font-bold uppercase tracking-wider text-slate-600 dark:text-slate-400"
          >
            Tipologia específica
          </label>
          <select
            id="vendor-category-filter"
            aria-label="Filtrar por tipologia específica"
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

        <div className="space-y-1.5">
          <label
            htmlFor="vendor-year-filter"
            className="block text-[11px] font-bold uppercase tracking-wider text-slate-600 dark:text-slate-400"
          >
            Ano de referência
          </label>
          <select
            id="vendor-year-filter"
            aria-label="Filtrar fornecedores por ano"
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
            <option value="older">Anteriores a 2020</option>
          </select>
        </div>
      </div>

      <div className="space-y-1.5">
        <label
          htmlFor="vendor-sort-option"
          className="block text-[11px] font-bold uppercase tracking-wider text-slate-600 dark:text-slate-400"
        >
          Ordenação
        </label>
        <select
          id="vendor-sort-option"
          aria-label="Ordenar fornecedores"
          value={sortOption}
          onChange={(e) => onSortChange(e.target.value as VendorSortOption)}
          className="w-full h-9 px-3 rounded-md border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-950 text-xs font-semibold"
        >
          <option value="score_desc">Maior Score de Risco</option>
          <option value="value_desc">Maior Volume sob Risco (R$)</option>
          <option value="contracts_desc">Mais Contratos Únicos</option>
          <option value="occurrences_desc">Mais Ocorrências</option>
        </select>
      </div>
    </FilterModal>
  );
}
