/**
 * @file designTokens.ts
 * @description Fonte única de verdade (Single Source of Truth) para tokens de cores,
 * paletas de séries gráficas, cores cartográficas (IBGE/Leaflet), vértices do grafo 2D
 * e utilitários de estilo monocromático Big Tech do frontend BR-ACC Audit.
 *
 * Guia de Manutenção:
 * - Nunca utilize códigos hexadecimais soltos em páginas ou gráficos; importe deste módulo.
 * - Cores roxas/violeta/índigo são estritamente proibidas pela auditoria arquitetural (`zero-legacy-audit.test.ts`).
 */

/** Cores semânticas institucionais e de superfície (compatíveis com light/dark mode). */
export const SEMANTIC_COLORS = {
  brandSky: "#0284c7",
  brandSkyHover: "#0369a1",
  brandSkyLight: "#38bdf8",
  tealPrimary: "#0d9488",
  tealDark: "#0f766e",
  slateInkLight: "#0f172a",
  slateInkDark: "#f8fafc",
  slateSecondaryLight: "#334155",
  slateSecondaryDark: "#cbd5e1",
  slateMuted: "#64748b",
  slateBorderStrong: "#475569",
  slateSubtle: "#94a3b8",
  borderLight: "#e2e8f0",
  borderDark: "#334155",
  canvasLight: "#f8fafc",
  canvasDark: "#0f172a",
  white: "#ffffff",
} as const;

/** Cores semânticas de severidade pericial e risco. */
export const RISK_COLORS = {
  critico: "#dc2626",
  criticoDark: "#991b1b",
  roseAlert: "#be123c",
  alto: "#ea580c",
  altoDark: "#c2410c",
  medio: "#d97706",
  amberHighlight: "#f59e0b",
  amberSurfaceLight: "#fef3c7",
  baixo: "#0d9488",
  limpo: "#0284c7",
  neutro: "#64748b",
} as const;

/** Paleta padronizada para decomposição de score e gráficos multi-série. */
export const SCORE_SLICE_PALETTE = [
  RISK_COLORS.critico,
  RISK_COLORS.alto,
  RISK_COLORS.medio,
  SEMANTIC_COLORS.brandSky,
  SEMANTIC_COLORS.tealPrimary,
  SEMANTIC_COLORS.slateBorderStrong,
] as const;

/** Paleta padronizada para distribuição de macro-temas das 90 trilhas. */
export const TRAIL_THEME_PALETTE = [
  SEMANTIC_COLORS.brandSky,
  RISK_COLORS.critico,
  RISK_COLORS.alto,
  "#ca8a04",
  SEMANTIC_COLORS.tealPrimary,
  SEMANTIC_COLORS.tealDark,
  SEMANTIC_COLORS.slateBorderStrong,
] as const;

/** Tokens cartográficos para o mapa vetorial do Brasil (IBGE / Leaflet). */
export const GEO_MAP_TOKENS = {
  territoryFillLight: "#dbeafe",
  territoryFillDark: "#1e3a5f",
  borderOffline: "#64748b",
  borderOnline: "#475569",
  stateActiveFill: "#38bdf8",
  stateHighConcentrationFill: "#ea580c",
  stateSelectedFill: "#0284c7",
  stateSelectedBorder: "#0369a1",
  citySelectedBorder: "#991b1b",
  cityHighBorder: "#c2410c",
} as const;

/** Cores de entidades para o Grafo 2D Investigativo (padrão Neo4j Bloom / Linkurious). */
export const GRAPH_NODE_COLORS = {
  company: "#2563eb",
  person: "#0d9488",
  contract: "#d97706",
  orgao: "#475569",
  sanction: "#be123c",
  other: "#64748b",
} as const;

/**
 * Retorna as classes Tailwind padronizadas para botões/pílulas de filtro com estado ativo monocromático.
 * Centraliza o padrão visual Big Tech (`bg-slate-900 text-white` no modo claro e invertido no escuro).
 */
export function getMonochromePillClass(active: boolean): string {
  return active
    ? "border-slate-900 bg-slate-900 text-white dark:border-white dark:bg-white dark:text-slate-950"
    : "border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-slate-700 dark:text-slate-300 hover:bg-slate-50 dark:hover:bg-slate-800";
}

/**
 * Retorna as classes Tailwind padronizadas para controles segmentados internos (ex.: barras de modo de gráfico).
 */
export function getSegmentedItemClass(active: boolean): string {
  return active
    ? "bg-slate-900 text-white dark:bg-white dark:text-slate-950 shadow-2xs"
    : "text-slate-600 dark:text-slate-300 hover:text-slate-900 dark:hover:text-white hover:bg-slate-100 dark:hover:bg-slate-800";
}
