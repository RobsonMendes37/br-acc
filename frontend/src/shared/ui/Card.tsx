import type { ReactNode } from "react";

export function Card({
  children,
  className = "",
}: {
  children: ReactNode;
  className?: string;
}) {
  return (
    <div
      className={`rounded-xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 shadow-xs ring-1 ring-slate-900/[0.04] ${className}`}
    >
      {children}
    </div>
  );
}

export function KpiCard({
  label,
  value,
  subtext,
  accent,
}: {
  label: string;
  value: string | number;
  subtext?: string;
  accent?: ReactNode;
}) {
  return (
    <Card className="p-4 flex flex-col justify-between gap-2">
      <div className="flex items-center justify-between gap-2">
        <span className="text-[11px] font-bold uppercase tracking-wider text-slate-600 dark:text-slate-400">
          {label}
        </span>
        {accent}
      </div>
      <div className="font-mono text-2xl font-extrabold text-slate-900 dark:text-white tabular-nums">
        {value}
      </div>
      {subtext && <span className="text-xs text-slate-600 dark:text-slate-400">{subtext}</span>}
    </Card>
  );
}
