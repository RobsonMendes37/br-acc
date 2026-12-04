import { readdirSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";

function collectSourceFiles(dir: string): string[] {
  const out: string[] = [];
  for (const name of readdirSync(dir)) {
    if (name === "__tests__") continue;
    const full = join(dir, name);
    if (statSync(full).isDirectory()) {
      out.push(...collectSourceFiles(full));
    } else if (full.endsWith(".ts") || full.endsWith(".tsx") || full.endsWith(".css")) {
      out.push(full);
    }
  }
  return out;
}

describe("Zero-Legacy & Purple Ban Automated Architecture Audit", () => {
  it("contains zero references to banned legacy patterns, colors or unsafe APIs", () => {
    const files = collectSourceFiles(join(process.cwd(), "src"));
    const forbidden = [
      "Teto Outlier",
      "OutlierThreshold",
      "Motor de Anomalias",
      "Motor de Auditoria",
      "window.confirm",
      "dangerouslySetInnerHTML",
      "bg-purple-",
      "bg-violet-",
      "bg-indigo-",
      "#9333ea",
      "#7c3aed",
      "#8b5cf6",
    ];

    const violations: string[] = [];
    for (const file of files) {
      const content = readFileSync(file, "utf8");
      for (const term of forbidden) {
        if (content.includes(term)) {
          violations.push(`${file} -> ${term}`);
        }
      }
    }

    expect(violations).toEqual([]);
  });

  it("maintains uniform left-rail horizontal padding (px-4 sm:px-6) relative to the sidebar on every /app page", () => {
    const appPages = [
      "ExecutiveDashboardPage.tsx",
      "UnifiedSearchPage.tsx",
      "AuditorProfilePage.tsx",
      "AuditTrailsCatalogPage.tsx",
      "AuditTrailDetailPage.tsx",
      "AnalyticalMatrixPage.tsx",
      "SanctionedVendorsPage.tsx",
      "CompanyDossier360Page.tsx",
      "GraphConluioExplorerPage.tsx",
      "CguReportsComparatorPage.tsx",
      "StructuralPatternsPage.tsx",
      "InvestigationsKanbanPage.tsx",
      "DossierInteriorPage.tsx",
      "WatchlistAlertsPage.tsx",
    ];
    const pagesDir = join(process.cwd(), "src", "pages");

    for (const file of appPages) {
      const content = readFileSync(join(pagesDir, file), "utf8");
      expect(content, `${file} must align to px-4 sm:px-6`).toContain("px-4 sm:px-6");
      expect(content, `${file} must not center via mx-auto inside AppShell`).not.toContain("mx-auto");
    }
  });
});
