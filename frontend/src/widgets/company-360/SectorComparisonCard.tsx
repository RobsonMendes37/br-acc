import { useCallback, useEffect, useState } from "react";
import { Activity, RefreshCw } from "lucide-react";
import { getBaseline } from "@/core/api/endpoints";
import type { BaselineMetrics } from "@/core/api/types";
import { formatCurrency } from "@/core/security/lgpdMask";
import { Button, Card, RiskBadge } from "@/shared/ui";

/** Compara quantidade e volume financeiro dos contratos da empresa com a média do mesmo setor e UF. */
export function SectorComparisonCard({
  entityId,
  entityName,
  cnpj,
}: {
  entityId: string;
  entityName: string;
  cnpj?: string;
}) {
  const [items, setItems] = useState<BaselineMetrics[]>([]);
  const [loading, setLoading] = useState(false);
  const [unavailable, setUnavailable] = useState(false);

  const target = entityId || cnpj || "";

  const fetchComparison = useCallback(async (lookup: string, isCancelled?: () => boolean) => {
    if (!lookup) return;
    setLoading(true);
    setUnavailable(false);
    try {
      const res = await getBaseline(lookup);
      if (isCancelled?.()) return;
      setItems(res.comparisons ?? []);
    } catch {
      if (isCancelled?.()) return;
      setItems([]);
      setUnavailable(true);
    } finally {
      if (!isCancelled?.()) {
        setLoading(false);
      }
    }
  }, []);

  useEffect(() => {
    let cancelled = false;
    void fetchComparison(target, () => cancelled);
    return () => {
      cancelled = true;
    };
  }, [target, fetchComparison]);

  return (
    <Card className="p-5 space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-200 dark:border-slate-800 pb-3">
        <div>
          <h3 className="text-sm font-extrabold flex items-center gap-2 text-slate-900 dark:text-white">
            <Activity size={15} className="text-slate-700 dark:text-slate-200" />
            <span>Comparação com Empresas do Mesmo Setor</span>
          </h3>
          <p className="text-xs text-slate-600 dark:text-slate-400 mt-0.5">
            Compara a quantidade e o valor dos contratos de {entityName} com a média do mesmo ramo e estado.
          </p>
        </div>

        <Button
          size="sm"
          variant="outline"
          onClick={() => void fetchComparison(target)}
          disabled={loading || !target}
        >
          <RefreshCw size={13} className={loading ? "animate-spin" : ""} />
          <span>Atualizar</span>
        </Button>
      </div>

      {loading && items.length === 0 ? (
        <div className="py-4 text-xs text-slate-500 dark:text-slate-400">
          Comparando com empresas do mesmo setor...
        </div>
      ) : unavailable || items.length === 0 ? (
        <div className="p-3 rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 text-xs text-slate-600 dark:text-slate-400">
          Sem amostra setorial suficiente na base para comparar esta empresa com pares do mesmo ramo e UF.
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
          {items.map((b) => (
            <div
              key={`${b.comparison_dimension}-${b.comparison_key}`}
              className="p-3.5 rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 space-y-2 text-xs"
            >
              <div className="flex items-start justify-between gap-2">
                <div>
                  <div className="text-[10px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400">
                    Setor / UF
                  </div>
                  <div className="font-bold text-slate-900 dark:text-white">
                    {b.comparison_dimension}: {b.comparison_key}
                  </div>
                </div>
                <RiskBadge level={b.value_ratio >= 2 ? "critico" : "atencao"}>
                  {b.value_ratio.toFixed(1)}x média
                </RiskBadge>
              </div>
              <div className="space-y-1 border-t border-slate-200 dark:border-slate-800 pt-2">
                <div className="flex items-center justify-between text-[11px]">
                  <span className="text-slate-600 dark:text-slate-400">Empresa</span>
                  <strong className="font-mono text-slate-900 dark:text-white tabular-nums">
                    {formatCurrency(b.total_value)}
                  </strong>
                </div>
                <div className="flex items-center justify-between text-[11px]">
                  <span className="text-slate-600 dark:text-slate-400">Média do setor</span>
                  <span className="font-mono text-slate-700 dark:text-slate-300 tabular-nums">
                    {formatCurrency(b.peer_avg_value)}
                  </span>
                </div>
              </div>
              <div className="text-[10px] text-slate-500 dark:text-slate-400">
                Contratos: {b.contract_count} ({b.peer_count} pares comparados)
              </div>
            </div>
          ))}
        </div>
      )}
    </Card>
  );
}
