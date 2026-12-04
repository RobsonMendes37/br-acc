import type { ReactNode } from "react";

/** Cabeçalho padrão das telas internas com ações alinhadas em linha única no desktop. */
export function PageHeader({
  title,
  subtitle,
  icon,
  actions,
}: {
  title: ReactNode;
  subtitle?: ReactNode;
  icon?: ReactNode;
  actions?: ReactNode;
}) {
  return (
    <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
      <div className="min-w-0 space-y-0.5">
        <h1 className="text-xl font-extrabold text-slate-900 dark:text-white tracking-tight flex items-center gap-2">
          {icon}
          <span>{title}</span>
        </h1>
        {subtitle && (
          <p className="text-xs text-slate-600 dark:text-slate-400 leading-relaxed">{subtitle}</p>
        )}
      </div>

      {actions && (
        <div className="flex items-center gap-2 shrink-0 flex-wrap sm:flex-nowrap">{actions}</div>
      )}
    </div>
  );
}
