/**
 * @file trilhasCatalog.ts
 * @description Ponto central de acesso ao catálogo das 90 trilhas de auditoria,
 * macro-temas normativos e índice O(1) (`CATEGORY_BY_ID`).
 *
 * Estrutura modularizada em `./catalog/`:
 * - `catalogThemes.ts`: Paleta sólida por tipologia e agrupamento nos 6 macro-temas.
 * - `catalogPart1Categories.ts`: Regras 1 a 32 (cronologia, aditivos, dispensas, competitividade).
 * - `catalogPart2Categories.ts`: Regras 32.1 a 90 (conluio, ciência de redes, QSA, servidores, sanções, propostas PNCP).
 */
import { SEMANTIC_COLORS } from "@/shared/theme/designTokens";
import type { AnomalyCategoryConfig } from "./trilhasTypes";
import { CATEGORY_SOLID_COLORS, CATEGORY_THEME_MAP, MACRO_THEMES, getCategoryTheme } from "./catalog/catalogThemes";
import { RAW_CATEGORIES_PART_1 } from "./catalog/catalogPart1Categories";
import { RAW_CATEGORIES_PART_2 } from "./catalog/catalogPart2Categories";

export { CATEGORY_SOLID_COLORS, CATEGORY_THEME_MAP, MACRO_THEMES, getCategoryTheme };

const RAW_CATEGORIES: AnomalyCategoryConfig[] = [
  ...RAW_CATEGORIES_PART_1,
  ...RAW_CATEGORIES_PART_2,
];

export const CATEGORIES: AnomalyCategoryConfig[] = RAW_CATEGORIES.map((cat) => {
  const theme = CATEGORY_THEME_MAP[cat.id];
  return {
    ...cat,
    accentColor: theme?.color || cat.accentColor || SEMANTIC_COLORS.brandSky,
  };
});

/** Índice em memória O(1) de todas as 90 trilhas por ID (evita buscas lineares `CATEGORIES.find`). */
export const CATEGORY_BY_ID: ReadonlyMap<string, AnomalyCategoryConfig> = new Map(
  CATEGORIES.map((cat) => [cat.id, cat]),
);

/**
 * Busca a configuração normativa de uma trilha em O(1) ou constrói um objeto padrão seguro.
 */
export function getCategoryConfigOrFallback(
  categoryId: string,
  fallbackName: string,
): AnomalyCategoryConfig {
  return (
    CATEGORY_BY_ID.get(categoryId) ?? {
      id: categoryId,
      endpoint: "",
      name: fallbackName,
      tag: categoryId.toUpperCase(),
      shortSummary: "Tipologia auditada sobre contratos, editais e quadro societário públicos.",
      legalBasis: "Lei nº 14.133/2021 • Jurisprudência TCU",
      fullLaw: "Lei nº 14.133/2021 (Nova Lei de Licitações e Contratos Administrativos)",
      detailedDescription:
        "Indicador calculado pelo cruzamento de contratos, editais, quadro societário (QSA) e cadastros restritivos.",
      graphCriterion: "Cruzamento multi-aresta Fornecedor → Contrato → Órgão Público.",
      controlGuidance: "Solicitar processo administrativo, propostas comerciais e justificativa de preços.",
      legalSources: [
        {
          label: "Lei nº 14.133/2021 (Planalto)",
          kind: "lei",
          url: "https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm",
        },
        {
          label: "Pesquisa Integrada TCU",
          kind: "acordao",
          url: "https://pesquisa.apps.tcu.gov.br/",
        },
      ],
      accentColor: SEMANTIC_COLORS.brandSky,
    }
  );
}
