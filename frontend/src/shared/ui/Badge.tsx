import type { ReactNode } from "react";

export type RiskLevel = "critico" | "alto" | "medio" | "atencao" | "limpo" | "neutro";

const RISK_CONFIG: Record<
  RiskLevel,
  { dotCls: string; defaultLabel: string; badgeCls: string }
> = {
  critico: {
    dotCls: "bg-red-600 dark:bg-red-400",
    defaultLabel: "Crítico",
    badgeCls:
      "bg-red-500/10 text-red-700 border-transparent dark:bg-red-500/15 dark:text-red-300",
  },
  alto: {
    dotCls: "bg-orange-500 dark:bg-orange-400",
    defaultLabel: "Alto",
    badgeCls:
      "bg-white text-slate-800 border-slate-200 dark:bg-slate-900 dark:text-slate-100 dark:border-slate-700",
  },
  medio: {
    dotCls: "bg-amber-500 dark:bg-amber-400",
    defaultLabel: "Médio",
    badgeCls:
      "bg-white text-slate-800 border-slate-200 dark:bg-slate-900 dark:text-slate-100 dark:border-slate-700",
  },
  atencao: {
    dotCls: "bg-sky-600 dark:bg-sky-400",
    defaultLabel: "Em Análise",
    badgeCls:
      "bg-slate-50 text-slate-700 border-slate-200/90 dark:bg-slate-800/80 dark:text-slate-200 dark:border-slate-700",
  },
  limpo: {
    dotCls: "bg-emerald-500 dark:bg-emerald-400",
    defaultLabel: "Regular",
    badgeCls:
      "bg-white text-slate-800 border-slate-200 dark:bg-slate-900 dark:text-slate-100 dark:border-slate-700",
  },
  neutro: {
    dotCls: "bg-slate-400 dark:bg-slate-500",
    defaultLabel: "Info",
    badgeCls:
      "bg-slate-100 text-slate-600 border-transparent dark:bg-slate-800 dark:text-slate-300",
  },
};

export function mapRiskLabel(nivel?: string | null): RiskLevel {
  const n = (nivel ?? "").toUpperCase();
  if (n.includes("CRIT") || n.includes("CRÍT")) return "critico";
  if (n.includes("ALT")) return "alto";
  if (n.includes("MED") || n.includes("MÉD")) return "medio";
  if (n.includes("LIMP") || n.includes("REG") || n.includes("ATIV")) return "limpo";
  return "atencao";
}

export function RiskBadge({
  level,
  children,
  className = "",
}: {
  level: RiskLevel;
  children?: ReactNode;
  className?: string;
}) {
  const cfg = RISK_CONFIG[level];
  return (
    <span
      className={`inline-flex items-center gap-1.5 px-2 py-0.5 rounded-md border text-[11px] font-semibold whitespace-nowrap ${cfg.badgeCls} ${className}`}
    >
      <span aria-hidden="true" className={`h-1.5 w-1.5 rounded-full shrink-0 ${cfg.dotCls}`} />
      <span>{children ?? cfg.defaultLabel}</span>
    </span>
  );
}
