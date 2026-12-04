import type { ReactNode } from "react";
import type { TableDensity } from "@/core/domain/useAuditorProfileStore";

export function DensitySwitch({
  value,
  onChange,
}: {
  value: TableDensity;
  onChange: (next: TableDensity) => void;
}) {
  return (
    <div
      role="group"
      aria-label="Densidade da tabela"
      className="inline-flex items-center p-0.5 rounded-md border border-slate-300 dark:border-slate-700 bg-slate-100 dark:bg-slate-800"
    >
      <button
        type="button"
        onClick={() => onChange("compact")}
        className={`h-7 px-2.5 rounded text-[11px] font-semibold cursor-pointer transition-colors ${
          value === "compact"
            ? "bg-white dark:bg-slate-900 text-slate-900 dark:text-white border border-slate-300 dark:border-slate-600 shadow-2xs"
            : "text-slate-600 dark:text-slate-300 hover:text-slate-900"
        }`}
      >
        36px
      </button>
      <button
        type="button"
        onClick={() => onChange("comfortable")}
        className={`h-7 px-2.5 rounded text-[11px] font-semibold cursor-pointer transition-colors ${
          value === "comfortable"
            ? "bg-white dark:bg-slate-900 text-slate-900 dark:text-white border border-slate-300 dark:border-slate-600 shadow-2xs"
            : "text-slate-600 dark:text-slate-300 hover:text-slate-900"
        }`}
      >
        48px
      </button>
    </div>
  );
}

export interface DataColumn<T> {
  key: string;
  header: string;
  align?: "left" | "right";
  render: (row: T) => ReactNode;
}

/** Tabela analítica limpa com bordas #CBD5E1 definidas e zero sticky left-0 sobreposto. */
export function DataTable<T>({
  columns,
  rows,
  rowKey,
  selectedKey,
  onRowClick,
  density = "compact",
}: {
  columns: DataColumn<T>[];
  rows: T[];
  rowKey: (row: T) => string;
  selectedKey?: string | null;
  onRowClick?: (row: T) => void;
  density?: TableDensity;
}) {
  const cellPad = density === "compact" ? "py-2 px-3.5" : "py-3.5 px-4";

  return (
    <div className="w-full overflow-x-auto rounded-xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 shadow-xs ring-1 ring-slate-900/[0.04]">
      <table className="w-full border-collapse text-left text-xs">
        <thead className="bg-slate-100/85 dark:bg-slate-800/80 border-b border-slate-200 dark:border-slate-700">
          <tr>
            {columns.map((col) => (
              <th
                key={col.key}
                className={`py-2.5 px-3.5 text-[11px] font-bold uppercase tracking-wider text-slate-700 dark:text-slate-300 whitespace-nowrap ${
                  col.align === "right" ? "text-right" : "text-left"
                }`}
              >
                {col.header}
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-slate-100 dark:divide-slate-800/70">
          {rows.map((row) => {
            const key = rowKey(row);
            const active = selectedKey === key;
            return (
              <tr
                key={key}
                data-active={active}
                onClick={() => onRowClick?.(row)}
                className={`transition-colors duration-100 ${onRowClick ? "cursor-pointer" : ""} ${
                  active
                    ? "bg-slate-100 dark:bg-slate-800 shadow-[inset_3px_0_0_#0284c7]"
                    : "even:bg-slate-50/45 dark:even:bg-slate-900/40 hover:bg-slate-100/95 dark:hover:bg-slate-800/80 hover:shadow-[inset_2px_0_0_#0f172a] dark:hover:shadow-[inset_2px_0_0_#94a3b8]"
                }`}
              >
                {columns.map((col) => (
                  <td
                    key={col.key}
                    className={`${cellPad} text-slate-800 dark:text-slate-100 align-middle ${
                      col.align === "right" ? "text-right" : "text-left"
                    }`}
                  >
                    {col.render(row)}
                  </td>
                ))}
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
