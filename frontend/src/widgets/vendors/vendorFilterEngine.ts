/**
 * @file vendorFilterEngine.ts
 * @description Tipos de domínio, famílias temáticas e constantes canônicas
 * da matriz server-side de fornecedores auditados (`SanctionedVendorsPage`).
 */

export type FamilyFilter = "ALL" | "SANCOES" | "CONLUIO" | "ORCAMENTO" | "PRECO" | "SOCIETARIO";
export type VendorSortOption = "score_desc" | "value_desc" | "contracts_desc" | "occurrences_desc";

export const CANONICAL_DATASETS = ["PNCP", "Compras.gov.br", "Portal da Transparência"];

export const RISK_OPTIONS: Array<{ value: string; label: string }> = [
  { value: "CRÍTICO", label: "Crítico (≥ 70)" },
  { value: "ALTO", label: "Alto (40–69)" },
  { value: "MÉDIO", label: "Médio (< 40)" },
];

export const FAMILY_FILTERS: Array<{
  id: FamilyFilter;
  label: string;
}> = [
  { id: "ALL", label: "Todos os Fornecedores" },
  { id: "SANCOES", label: "Sanções CEIS / CNEP / CEPIM" },
  { id: "CONLUIO", label: "Licitante Único & Conluio" },
  { id: "ORCAMENTO", label: "Captura Orçamentária & Concentração" },
  { id: "PRECO", label: "Preços, Outliers & Aditivos" },
  { id: "SOCIETARIO", label: "QSA, Laranjas & Servidores" },
];
