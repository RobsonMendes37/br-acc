import { AlertTriangle, Cpu, Inbox, RefreshCw, SlidersHorizontal } from "lucide-react";
import { Button } from "./Button";

export function StateFeedback({
  state,
  title,
  description,
  onRetry,
  onClearFilters,
}: {
  state: "loading" | "error" | "empty" | "offline-ia";
  title?: string;
  description?: string;
  onRetry?: () => void;
  onClearFilters?: () => void;
}) {
  if (state === "loading") {
    return (
      <div
        role="status"
        aria-label="Carregando dados"
        className="rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 p-5 space-y-3"
      >
        <div className="h-4 w-52 rounded bg-slate-200 dark:bg-slate-800 animate-pulse" />
        {[1, 2, 3, 4].map((row) => (
          <div key={row} className="grid grid-cols-12 gap-3 py-2 border-t border-slate-200 dark:border-slate-800">
            <div className="col-span-3 h-4 rounded bg-slate-200 dark:bg-slate-800 animate-pulse" />
            <div className="col-span-5 h-4 rounded bg-slate-200/80 dark:bg-slate-800 animate-pulse" />
            <div className="col-span-2 h-4 rounded bg-slate-200 dark:bg-slate-800 animate-pulse" />
            <div className="col-span-2 h-4 rounded bg-slate-200/80 dark:bg-slate-800 animate-pulse" />
          </div>
        ))}
      </div>
    );
  }

  if (state === "error") {
    return (
      <div
        role="alert"
        className="rounded-lg border border-slate-200 dark:border-slate-700 border-l-4 border-l-red-600 bg-white dark:bg-slate-900 p-6 text-center space-y-3 shadow-2xs"
      >
        <div className="mx-auto h-10 w-10 rounded-full bg-red-500/10 text-red-600 dark:text-red-400 flex items-center justify-center">
          <AlertTriangle size={19} />
        </div>
        <div className="space-y-1 max-w-md mx-auto">
          <h3 className="text-sm font-bold text-slate-900 dark:text-white">
            {title ?? "Falha de comunicação com o serviço analítico"}
          </h3>
          <p className="text-xs text-slate-700 dark:text-slate-300">
            {description ?? "Não foi possível obter os dados das trilhas de auditoria no Neo4j/API."}
          </p>
        </div>
        {onRetry && (
          <Button variant="outline" size="sm" onClick={onRetry}>
            <RefreshCw size={13} />
            <span>Tentar novamente</span>
          </Button>
        )}
      </div>
    );
  }

  if (state === "offline-ia") {
    return (
      <div
        role="status"
        className="rounded-lg border border-slate-200 dark:border-slate-700 border-l-4 border-l-amber-500 bg-slate-50 dark:bg-slate-900 p-3.5 space-y-1"
      >
        <div className="flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-slate-900 dark:text-white">
          <Cpu size={14} className="text-amber-600 dark:text-amber-400" />
          <span>{title ?? "Modo Determinístico TCU (IA Offline)"}</span>
        </div>
        <p className="text-xs text-slate-700 dark:text-slate-300 leading-relaxed">
          {description ??
            "O provedor generativo externo está indisponível. O parecer abaixo usa regras determinísticas locais e jurisprudência do TCU."}
        </p>
      </div>
    );
  }

  return (
    <div className="rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 p-8 text-center space-y-3">
      <div className="mx-auto h-10 w-10 rounded-full bg-slate-100 dark:bg-slate-800 text-slate-500 flex items-center justify-center">
        <Inbox size={19} />
      </div>
      <div className="space-y-1 max-w-md mx-auto">
        <h3 className="text-sm font-bold text-slate-900 dark:text-white">
          {title ?? "Nenhum registro encontrado"}
        </h3>
        <p className="text-xs text-slate-600 dark:text-slate-400">
          {description ?? "Ajuste os filtros aplicados para visualizar os achados disponíveis."}
        </p>
      </div>
      {onClearFilters && (
        <Button variant="outline" size="sm" onClick={onClearFilters}>
          <SlidersHorizontal size={13} />
          <span>Limpar filtros</span>
        </Button>
      )}
    </div>
  );
}
