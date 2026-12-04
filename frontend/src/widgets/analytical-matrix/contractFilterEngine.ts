/**
 * @file contractFilterEngine.ts
 * @description Tipos e regras puras de compatibilidade temporal de fontes públicas
 * e faixas de valor para a tela `AnalyticalMatrixPage`.
 */

export type ValueRangeKey = "10m_plus" | "1m_10m" | "200k_1m" | "under_200k";
export type SortOption = "score_desc" | "value_desc" | "date_desc" | "anomalies_desc";

export const CANONICAL_DATASETS = ["PNCP", "Compras.gov.br", "Portal da Transparência"];

export const VALUE_RANGE_OPTIONS: Array<{ value: ValueRangeKey; label: string }> = [
  { value: "10m_plus", label: "Acima de R$ 10 Milhões" },
  { value: "1m_10m", label: "R$ 1 Mi a R$ 10 Mi" },
  { value: "200k_1m", label: "R$ 200 mil a R$ 1 Mi" },
  { value: "under_200k", label: "Até R$ 200 mil" },
];

export const DATASET_YEAR_RULES: Record<
  string,
  { minYear?: number; maxYear?: number; allowOlder: boolean }
> = {
  PNCP: { minYear: 2021, allowOlder: false },
  "Compras.gov.br": { maxYear: 2022, allowOlder: true },
  "Portal da Transparência": { allowOlder: true },
};

/** Verifica se determinado ano (ou período anterior a 2020) é compatível com as bases selecionadas. */
export function isYearAllowedForDatasets(
  year: number | "older",
  datasets: string[],
): boolean {
  if (datasets.length === 0) return true;
  return datasets.some((ds) => {
    const rule = DATASET_YEAR_RULES[ds];
    if (!rule) return true;
    if (year === "older") return rule.allowOlder;
    if (rule.minYear && year < rule.minYear) return false;
    if (rule.maxYear && year > rule.maxYear) return false;
    return true;
  });
}
