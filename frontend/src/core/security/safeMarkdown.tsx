import { Fragment, type ReactNode } from "react";

export type EvidenceFamily = "CTR" | "TRILHA" | "SANC" | "CGU" | "SOC" | "ED";

export interface EvidenceTagMeta {
  family: EvidenceFamily;
  shortLabel: string;
  title: string;
  badgeClass: string;
  legendDotClass: string;
}

export const EVIDENCE_TAG_ORDER: readonly EvidenceFamily[] = ["CTR", "TRILHA", "SANC", "CGU", "SOC", "ED"];

export const EVIDENCE_TAG_STYLES: Record<EvidenceFamily, EvidenceTagMeta> = {
  CTR: {
    family: "CTR",
    shortLabel: "Contratos",
    title: "Evidência contratual no subgrafo Neo4j",
    badgeClass:
      "border-sky-200 bg-sky-50 text-sky-800 dark:border-sky-800 dark:bg-sky-950/60 dark:text-sky-200",
    legendDotClass: "bg-sky-500",
  },
  TRILHA: {
    family: "TRILHA",
    shortLabel: "Trilhas",
    title: "Trilha de auditoria acionada no grafo",
    badgeClass:
      "border-amber-300 bg-amber-50 text-amber-900 dark:border-amber-800 dark:bg-amber-950/60 dark:text-amber-200",
    legendDotClass: "bg-amber-500",
  },
  SANC: {
    family: "SANC",
    shortLabel: "Sanções",
    title: "Registro sancionatório oficial (CGU)",
    badgeClass:
      "border-rose-300 bg-rose-50 text-rose-800 dark:border-rose-800 dark:bg-rose-950/60 dark:text-rose-200",
    legendDotClass: "bg-rose-500",
  },
  CGU: {
    family: "CGU",
    shortLabel: "Relatórios CGU",
    title: "Apontamento verificado no Lakehouse CGU",
    badgeClass:
      "border-orange-300 bg-orange-50 text-orange-900 dark:border-orange-800 dark:bg-orange-950/60 dark:text-orange-200",
    legendDotClass: "bg-orange-500",
  },
  SOC: {
    family: "SOC",
    shortLabel: "Sócios (QSA)",
    title: "Vínculo societário (QSA/RFB com LGPD)",
    badgeClass:
      "border-teal-300 bg-teal-50 text-teal-900 dark:border-teal-800 dark:bg-teal-950/60 dark:text-teal-200",
    legendDotClass: "bg-teal-500",
  },
  ED: {
    family: "ED",
    shortLabel: "Editais",
    title: "Edital ou certame no subgrafo Neo4j",
    badgeClass:
      "border-slate-300 bg-slate-100 text-slate-800 dark:border-slate-600 dark:bg-slate-800 dark:text-slate-200",
    legendDotClass: "bg-slate-500",
  },
};

export interface ReportSectionSummary {
  id: string;
  title: string;
  numBadge: string | null;
}

const SECTION_BADGE_CLASSES: Record<string, string> = {
  "1": "border-sky-200 bg-sky-50 text-sky-800 dark:border-sky-800 dark:bg-sky-950/70 dark:text-sky-200",
  "2": "border-rose-200 bg-rose-50 text-rose-800 dark:border-rose-800 dark:bg-rose-950/70 dark:text-rose-200",
  "3": "border-amber-200 bg-amber-50 text-amber-900 dark:border-amber-800 dark:bg-amber-950/70 dark:text-amber-200",
  "4": "border-orange-200 bg-orange-50 text-orange-900 dark:border-orange-800 dark:bg-orange-950/70 dark:text-orange-200",
  "5": "border-teal-200 bg-teal-50 text-teal-900 dark:border-teal-800 dark:bg-teal-950/70 dark:text-teal-200",
};

const EVIDENCE_TAG_REGEX = /\[(CTR|TRILHA|SANC|CGU|SOC|ED)-\d+\]/g;
const INLINE_HIGHLIGHT_REGEX =
  /(\[(?:CTR|TRILHA|SANC|CGU|SOC|ED)-\d+\]|R\$\s?[\d.,]+(?:\s?(?:mil|milh(?:ão|ões)|bilh(?:ão|ões)))?)/g;

/** Extrai as famílias de tags de evidência presentes no texto em ordem canônica. */
export function extractEvidenceFamilies(content: string): EvidenceFamily[] {
  const found = new Set<EvidenceFamily>();
  for (const match of content.matchAll(EVIDENCE_TAG_REGEX)) {
    const family = match[1] as EvidenceFamily;
    if (family in EVIDENCE_TAG_STYLES) {
      found.add(family);
    }
  }
  return EVIDENCE_TAG_ORDER.filter((f) => found.has(f));
}

function makeSectionId(title: string, idx: number): string {
  const slug = title
    .toLowerCase()
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-|-$/g, "")
    .slice(0, 40);
  return `graphrag-sec-${idx + 1}-${slug || "secao"}`;
}

function parseSectionNumber(title: string): string | null {
  const match = title.match(/^(\d+)\.\s+/);
  return match?.[1] ?? null;
}

/** Lista os cabeçalhos ### do parecer para navegação rápida entre seções. */
export function extractReportSections(content: string): ReportSectionSummary[] {
  const sections: ReportSectionSummary[] = [];
  for (const line of content.split("\n")) {
    const trimmed = line.trim();
    if (trimmed.startsWith("### ")) {
      const title = trimmed.slice(4).trim();
      sections.push({
        id: makeSectionId(title, sections.length),
        title,
        numBadge: parseSectionNumber(title),
      });
    }
  }
  return sections;
}

function renderEvidenceAndCurrency(text: string, keyPrefix: string): ReactNode[] {
  const parts = text.split(INLINE_HIGHLIGHT_REGEX);
  return parts
    .filter((part) => part.length > 0)
    .map((part, idx) => {
      const tagMatch = part.match(/^\[(CTR|TRILHA|SANC|CGU|SOC|ED)-(\d+)\]$/);
      if (tagMatch) {
        const family = tagMatch[1] as EvidenceFamily;
        const meta = EVIDENCE_TAG_STYLES[family];
        return (
          <span
            key={`${keyPrefix}-tag-${idx}`}
            data-evidence-tag={family}
            title={meta.title}
            className={`inline-flex items-center align-baseline mx-0.5 px-1.5 py-px rounded border font-mono text-[11px] font-bold tracking-tight leading-tight ${meta.badgeClass}`}
          >
            {part}
          </span>
        );
      }
      if (/^R\$\s?[\d.,]+/.test(part)) {
        return (
          <span
            key={`${keyPrefix}-brl-${idx}`}
            className="font-mono font-semibold text-slate-900 dark:text-slate-100 tabular-nums"
          >
            {part}
          </span>
        );
      }
      return part;
    });
}

function renderInlineTokens(text: string, keyPrefix = "md"): ReactNode[] {
  const parts = text.split(/(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)/g);
  return parts.map((part, idx) => {
    if (part.startsWith("**") && part.endsWith("**") && part.length > 4) {
      return (
        <strong key={`${keyPrefix}-b-${idx}`} className="font-bold text-slate-900 dark:text-white">
          {renderEvidenceAndCurrency(part.slice(2, -2), `${keyPrefix}-bi-${idx}`)}
        </strong>
      );
    }
    if (part.startsWith("*") && part.endsWith("*") && part.length > 2) {
      return (
        <em key={`${keyPrefix}-em-${idx}`}>
          {renderEvidenceAndCurrency(part.slice(1, -1), `${keyPrefix}-ei-${idx}`)}
        </em>
      );
    }
    if (part.startsWith("`") && part.endsWith("`") && part.length > 2) {
      return (
        <code
          key={`${keyPrefix}-c-${idx}`}
          className="px-1.5 py-0.5 rounded bg-slate-100 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 font-mono text-[11px] text-slate-800 dark:text-slate-200"
        >
          {part.slice(1, -1)}
        </code>
      );
    }
    return <Fragment key={`${keyPrefix}-t-${idx}`}>{renderEvidenceAndCurrency(part, `${keyPrefix}-ti-${idx}`)}</Fragment>;
  });
}

function isTableRow(line: string): boolean {
  const t = line.trim();
  return t.startsWith("|") && t.endsWith("|") && t.length > 2;
}

function isTableSeparator(line: string): boolean {
  const t = line.trim();
  if (!isTableRow(t)) return false;
  const cells = t
    .slice(1, -1)
    .split("|")
    .map((c) => c.trim());
  return cells.length > 0 && cells.every((c) => /^:?-{2,}:?$/.test(c));
}

function parseTableCells(line: string): string[] {
  return line
    .trim()
    .slice(1, -1)
    .split("|")
    .map((c) => c.trim());
}

function renderBlocks(lines: string[], keyPrefix: string): ReactNode[] {
  const nodes: ReactNode[] = [];
  let i = 0;

  while (i < lines.length) {
    const trimmed = (lines[i] ?? "").trim();

    if (!trimmed) {
      i += 1;
      continue;
    }

    if (trimmed === "---") {
      nodes.push(<hr key={`${keyPrefix}-hr-${i}`} className="my-2 border-slate-200 dark:border-slate-700" />);
      i += 1;
      continue;
    }

    if (trimmed.startsWith("#### ")) {
      nodes.push(
        <h5
          key={`${keyPrefix}-h5-${i}`}
          className="pt-1.5 text-[11px] font-bold uppercase tracking-wider text-slate-800 dark:text-slate-200"
        >
          {renderInlineTokens(trimmed.slice(5).trim(), `${keyPrefix}-h5t-${i}`)}
        </h5>,
      );
      i += 1;
      continue;
    }

    if (trimmed.startsWith("### ")) {
      nodes.push(
        <h4
          key={`${keyPrefix}-h4-${i}`}
          className="pt-2 text-xs font-extrabold uppercase tracking-wider text-slate-900 dark:text-white"
        >
          {trimmed.slice(4).trim()}
        </h4>,
      );
      i += 1;
      continue;
    }

    if (trimmed.startsWith("## ")) {
      nodes.push(
        <h3
          key={`${keyPrefix}-h3-${i}`}
          className="pt-2 text-[13px] font-extrabold tracking-tight text-slate-900 dark:text-white"
        >
          {trimmed.slice(3).trim()}
        </h3>,
      );
      i += 1;
      continue;
    }

    const nextLine = lines[i + 1] ?? "";
    if (isTableRow(trimmed) && i + 1 < lines.length && isTableSeparator(nextLine)) {
      const headers = parseTableCells(trimmed);
      const rows: string[][] = [];
      let j = i + 2;
      while (j < lines.length) {
        const rowLine = lines[j] ?? "";
        if (!isTableRow(rowLine)) break;
        rows.push(parseTableCells(rowLine));
        j += 1;
      }
      nodes.push(
        <div
          key={`${keyPrefix}-tbl-${i}`}
          className="overflow-x-auto rounded-md border border-slate-200 dark:border-slate-700"
        >
          <table className="w-full border-collapse text-[11px]">
            <thead>
              <tr className="bg-slate-100/90 dark:bg-slate-800/80 border-b border-slate-200 dark:border-slate-700">
                {headers.map((h, hIdx) => (
                  <th
                    key={hIdx}
                    className="px-2.5 py-1.5 text-left font-bold text-slate-800 dark:text-slate-100 whitespace-nowrap"
                  >
                    {renderInlineTokens(h, `${keyPrefix}-th-${i}-${hIdx}`)}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200 dark:divide-slate-800">
              {rows.map((row, rIdx) => (
                <tr key={rIdx} className="bg-white dark:bg-slate-900/80">
                  {headers.map((_, cIdx) => (
                    <td key={cIdx} className="px-2.5 py-1.5 text-slate-700 dark:text-slate-300 align-top">
                      {renderInlineTokens(row[cIdx] ?? "", `${keyPrefix}-td-${i}-${rIdx}-${cIdx}`)}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>,
      );
      i = j;
      continue;
    }

    if (trimmed.startsWith("- ") || trimmed.startsWith("* ")) {
      const items: string[] = [];
      let j = i;
      while (j < lines.length) {
        const t = (lines[j] ?? "").trim();
        if (t.startsWith("- ") || t.startsWith("* ")) {
          items.push(t.slice(2));
          j += 1;
        } else {
          break;
        }
      }
      nodes.push(
        <ul
          key={`${keyPrefix}-ul-${i}`}
          className="space-y-1.5 pl-4 list-disc marker:text-slate-400 dark:marker:text-slate-500"
        >
          {items.map((item, itemIdx) => (
            <li key={itemIdx}>{renderInlineTokens(item, `${keyPrefix}-uli-${i}-${itemIdx}`)}</li>
          ))}
        </ul>,
      );
      i = j;
      continue;
    }

    if (/^\d+\.\s+/.test(trimmed)) {
      const items: string[] = [];
      let j = i;
      while (j < lines.length) {
        const t = (lines[j] ?? "").trim();
        if (!/^\d+\.\s+/.test(t)) break;
        items.push(t.replace(/^\d+\.\s+/, ""));
        j += 1;
      }
      nodes.push(
        <ol
          key={`${keyPrefix}-ol-${i}`}
          className="space-y-1.5 pl-5 list-decimal marker:font-mono marker:font-bold marker:text-slate-500"
        >
          {items.map((item, itemIdx) => (
            <li key={itemIdx}>{renderInlineTokens(item, `${keyPrefix}-oli-${i}-${itemIdx}`)}</li>
          ))}
        </ol>,
      );
      i = j;
      continue;
    }

    nodes.push(<p key={`${keyPrefix}-p-${i}`}>{renderInlineTokens(trimmed, `${keyPrefix}-pt-${i}`)}</p>);
    i += 1;
  }

  return nodes;
}

interface ParsedSection {
  id: string;
  title: string;
  numBadge: string | null;
  bodyLines: string[];
}

function splitReportIntoSections(content: string): { preambleLines: string[]; sections: ParsedSection[] } {
  const lines = content.split("\n");
  const preambleLines: string[] = [];
  const sections: ParsedSection[] = [];
  let current: ParsedSection | null = null;

  for (const line of lines) {
    const trimmed = line.trim();
    if (trimmed.startsWith("### ")) {
      const title = trimmed.slice(4).trim();
      current = {
        id: makeSectionId(title, sections.length),
        title,
        numBadge: parseSectionNumber(title),
        bodyLines: [],
      };
      sections.push(current);
    } else if (current) {
      current.bodyLines.push(line);
    } else {
      preambleLines.push(line);
    }
  }

  return { preambleLines, sections };
}

/** Renderizador Markdown em JSX puro (proteção estrita contra XSS sem injeção HTML). */
export function SafeMarkdown({
  content,
  variant = "default",
}: {
  content: string;
  variant?: "default" | "report" | "chat";
}) {
  if (variant === "report") {
    const { preambleLines, sections } = splitReportIntoSections(content);
    if (sections.length > 0) {
      const hasPreamble = preambleLines.some((l) => l.trim().length > 0);
      return (
        <div className="space-y-3 text-[13px] text-slate-700 dark:text-slate-300 leading-[1.68]">
          {hasPreamble && (
            <div className="px-1 space-y-2">{renderBlocks(preambleLines, "preamble")}</div>
          )}
          {sections.map((sec, idx) => {
            const badgeCls =
              (sec.numBadge && SECTION_BADGE_CLASSES[sec.numBadge]) ||
              "border-slate-300 bg-slate-100 text-slate-700 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200";
            return (
              <section
                key={sec.id}
                id={sec.id}
                data-report-section={idx + 1}
                className="rounded-lg border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900/95 shadow-2xs overflow-hidden"
              >
                <div className="px-3.5 py-2.5 bg-slate-50/90 dark:bg-slate-800/60 border-b border-slate-200/80 dark:border-slate-700/80 flex items-center gap-2.5">
                  <span
                    aria-hidden="true"
                    className={`inline-flex items-center justify-center min-w-5 h-5 px-1.5 rounded border font-mono text-[10px] font-extrabold shrink-0 ${badgeCls}`}
                  >
                    {sec.numBadge ?? idx + 1}
                  </span>
                  <h4 className="text-[12px] font-extrabold tracking-tight text-slate-900 dark:text-white">
                    {sec.title}
                  </h4>
                </div>
                <div className="px-4 py-3 space-y-2.5">
                  {renderBlocks(sec.bodyLines, `sec-${idx}`)}
                </div>
              </section>
            );
          })}
        </div>
      );
    }
  }

  const containerClass =
    variant === "chat"
      ? "space-y-2 text-[13px] text-slate-700 dark:text-slate-200 leading-relaxed"
      : "space-y-2 text-xs text-slate-700 dark:text-slate-300 leading-relaxed";

  return <div className={containerClass}>{renderBlocks(content.split("\n"), "md")}</div>;
}
