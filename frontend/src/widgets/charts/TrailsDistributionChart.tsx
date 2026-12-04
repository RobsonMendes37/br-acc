import { useMemo, useState } from "react";
import { useNavigate } from "react-router";
import { ArrowUpRight, BarChart2, Layers, PieChart, Star } from "lucide-react";
import { CATEGORIES, MACRO_THEMES } from "@/core/domain/trilhasCatalog";
import { useAuditorProfileStore } from "@/core/domain/useAuditorProfileStore";
import {
  Card,
  RISK_COLORS,
  SEMANTIC_COLORS,
  TRAIL_THEME_PALETTE,
  getSegmentedItemClass,
} from "@/shared/ui";

/** Gráfico interativo de distribuição de trilhas com alternância entre Favoritas e Catálogo Geral (90). */
export function TrailsDistributionChart({
  counts,
  compact = false,
}: {
  counts: Record<string, number>;
  compact?: boolean;
}) {
  const navigate = useNavigate();
  const { favoriteTrailIds, trailViewScope, setTrailViewScope, toggleFavoriteTrail } =
    useAuditorProfileStore();

  const [chartMode, setChartMode] = useState<"bars" | "themes">("bars");
  const [hoveredId, setHoveredId] = useState<string | null>(null);

  const scopedTrails = useMemo(() => {
    const favSet = new Set(favoriteTrailIds);
    const base =
      trailViewScope === "favorites"
        ? CATEGORIES.filter((c) => favSet.has(c.id))
        : CATEGORIES;

    return [...base]
      .map((cat) => ({
        cat,
        count: counts[cat.id] || 0,
        isFav: favSet.has(cat.id),
      }))
      .sort((a, b) => b.count - a.count || Number(b.isFav) - Number(a.isFav));
  }, [counts, favoriteTrailIds, trailViewScope]);

  const topItems = scopedTrails.slice(0, compact ? 7 : 10);
  const totalInScope = scopedTrails.reduce((sum, item) => sum + item.count, 0);
  const maxItemCount = Math.max(...topItems.map((i) => i.count), 1);

  const themeSlices = useMemo(() => {
    const activeThemes = MACRO_THEMES.filter((t) => t.id !== "all");
    const scopedIds = new Set(scopedTrails.map((s) => s.cat.id));
    const slices = activeThemes
      .map((t, idx) => {
        const matching = t.categories.filter((cid) => scopedIds.has(cid));
        const occ = matching.reduce((acc, cid) => acc + (counts[cid] || 0), 0);
        return {
          id: t.id,
          name: t.name,
          rulesCount: matching.length,
          occurrences: occ,
          color: TRAIL_THEME_PALETTE[idx % TRAIL_THEME_PALETTE.length]!,
        };
      })
      .filter((s) => s.rulesCount > 0);
    const total = slices.reduce((acc, s) => acc + s.occurrences, 0);
    return { slices, total };
  }, [scopedTrails, counts]);

  return (
    <Card className="overflow-hidden border-slate-300 dark:border-slate-700">
      {/* Header Barra de Controle Unificada */}
      <div className="px-5 py-3.5 border-b border-slate-200 dark:border-slate-800 bg-slate-50/70 dark:bg-slate-900/70 flex flex-wrap items-center justify-between gap-3">
        <div className="space-y-0.5">
          <h2 className="text-sm font-extrabold text-slate-900 dark:text-white tracking-tight">
            Trilhas de Auditoria
          </h2>
          <p className="text-[11px] text-slate-600 dark:text-slate-400">
            Visualize as ocorrências nas suas trilhas favoritadas (★) ou em todas as regras.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          {/* Switcher Favoritas vs Todas */}
          <div
            role="group"
            aria-label="Escopo de exibição do gráfico de trilhas"
            className="inline-flex items-center p-0.5 rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-950"
          >
            <button
              type="button"
              onClick={() => setTrailViewScope("favorites")}
              className={`h-8 px-3 rounded-md text-xs font-bold inline-flex items-center gap-1.5 cursor-pointer transition-colors ${getSegmentedItemClass(
                trailViewScope === "favorites",
              )}`}
            >
              <Star
                size={13}
                className={trailViewScope === "favorites" ? "fill-amber-300 text-amber-300" : "text-amber-500"}
              />
              <span>Favoritas ({favoriteTrailIds.length})</span>
            </button>

            <button
              type="button"
              onClick={() => setTrailViewScope("all")}
              className={`h-8 px-3 rounded-md text-xs font-bold inline-flex items-center gap-1.5 cursor-pointer transition-colors ${getSegmentedItemClass(
                trailViewScope === "all",
              )}`}
            >
              <Layers size={13} />
              <span>Todas ({CATEGORIES.length})</span>
            </button>
          </div>

          {/* Switcher Tipo de Gráfico */}
          <div
            role="group"
            aria-label="Modo de visualização gráfica"
            className="inline-flex items-center p-0.5 rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-950"
          >
            <button
              type="button"
              onClick={() => setChartMode("bars")}
              className={`h-8 px-2.5 rounded-md text-xs font-semibold inline-flex items-center gap-1 cursor-pointer transition-colors ${getSegmentedItemClass(
                chartMode === "bars",
              )}`}
            >
              <BarChart2 size={13} />
              <span>Ranking</span>
            </button>
            <button
              type="button"
              onClick={() => setChartMode("themes")}
              className={`h-8 px-2.5 rounded-md text-xs font-semibold inline-flex items-center gap-1 cursor-pointer transition-colors ${getSegmentedItemClass(
                chartMode === "themes",
              )}`}
            >
              <PieChart size={13} />
              <span>Temas</span>
            </button>
          </div>
        </div>
      </div>

      {/* Corpo do Gráfico */}
      <div className="p-5">
        {scopedTrails.length === 0 ? (
          <div className="py-8 text-center space-y-2">
            <p className="text-xs font-semibold text-slate-600 dark:text-slate-400">
              Nenhuma trilha favoritada no momento.
            </p>
            <button
              type="button"
              onClick={() => setTrailViewScope("all")}
              className="text-xs font-bold text-sky-700 hover:underline cursor-pointer"
            >
              Exibir todas as {CATEGORIES.length} trilhas para marcar estrelas →
            </button>
          </div>
        ) : chartMode === "bars" ? (
          <div className="space-y-2.5">
            {topItems.map(({ cat, count, isFav }, idx) => {
              const barPct =
                totalInScope > 0 ? Math.max(4, Math.round((count / maxItemCount) * 100)) : Math.max(12, 92 - idx * 8);
              const sharePct = totalInScope > 0 ? Math.round((count / totalInScope) * 100) : 0;
              const isHigh = idx < 2 && count > 0;
              const isHovered = hoveredId === cat.id;

              return (
                <div
                  key={cat.id}
                  onMouseEnter={() => setHoveredId(cat.id)}
                  onMouseLeave={() => setHoveredId(null)}
                  className={`group rounded-lg border px-3 py-2.5 transition-colors ${
                    isHovered
                      ? "border-sky-400 bg-sky-50/50 dark:bg-sky-950/30"
                      : "border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900"
                  }`}
                >
                  <div className="flex items-center justify-between gap-2 mb-1.5">
                    <div className="flex items-center gap-2 min-w-0">
                      <button
                        type="button"
                        onClick={() => toggleFavoriteTrail(cat.id)}
                        aria-label={isFav ? `Remover ${cat.name} dos favoritos` : `Favoritar ${cat.name}`}
                        className="h-6 w-6 rounded border border-slate-200 dark:border-slate-700 hover:border-amber-400 inline-flex items-center justify-center shrink-0 cursor-pointer bg-slate-50 dark:bg-slate-950"
                      >
                        <Star
                          size={12}
                          className={isFav ? "fill-amber-400 text-amber-500" : "text-slate-400"}
                        />
                      </button>

                      <button
                        type="button"
                        onClick={() => navigate(`/app/trilhas/${encodeURIComponent(cat.id)}`)}
                        className="min-w-0 text-left flex items-center gap-2 cursor-pointer"
                      >
                        <span className="font-mono text-[10px] font-bold px-1.5 py-0.5 rounded bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300 shrink-0">
                          {cat.tag}
                        </span>
                        <span className="text-xs font-bold text-slate-900 dark:text-white truncate group-hover:text-sky-700">
                          {cat.name}
                        </span>
                      </button>
                    </div>

                    <div className="flex items-center gap-2.5 shrink-0">
                      {totalInScope > 0 && (
                        <span className="font-mono text-[11px] text-slate-500 hidden sm:inline tabular-nums">
                          {sharePct}%
                        </span>
                      )}
                      <span className="font-mono text-xs font-extrabold text-slate-900 dark:text-white tabular-nums">
                        {count.toLocaleString("pt-BR")}
                      </span>
                      <button
                        type="button"
                        onClick={() => navigate(`/app/trilhas/${encodeURIComponent(cat.id)}`)}
                        aria-label={`Abrir ${cat.name}`}
                        className="text-slate-400 hover:text-sky-600 cursor-pointer"
                      >
                        <ArrowUpRight size={14} />
                      </button>
                    </div>
                  </div>

                  {/* Barra vetorial SVG-style com alto contraste */}
                  <div className="h-2.5 w-full rounded-full bg-slate-100 dark:bg-slate-800 overflow-hidden">
                    <div
                      className="h-full rounded-full transition-all duration-300"
                      style={{
                        width: `${barPct}%`,
                        backgroundColor:
                          count === 0
                            ? SEMANTIC_COLORS.slateSubtle
                            : isHigh
                              ? RISK_COLORS.critico
                              : SEMANTIC_COLORS.brandSky,
                      }}
                    />
                  </div>
                </div>
              );
            })}
          </div>
        ) : (
          /* Visualização Proporcional por Macro-Tema em SVG Donut + Legenda */
          <div className="grid grid-cols-1 md:grid-cols-12 gap-6 items-center">
            <div className="md:col-span-5 flex items-center justify-center">
              <svg viewBox="0 0 180 180" className="w-44 h-44" role="img" aria-label="Composição por macro-tema">
                <circle cx="90" cy="90" r="64" fill="none" stroke={SEMANTIC_COLORS.borderLight} strokeWidth="22" />
                {(() => {
                  const circumference = 2 * Math.PI * 64;
                  let offset = 0;
                  const denom = themeSlices.total > 0 ? themeSlices.total : scopedTrails.length || 1;
                  return themeSlices.slices.map((slice) => {
                    const val = themeSlices.total > 0 ? slice.occurrences : slice.rulesCount;
                    const segLen = (val / denom) * circumference;
                    const el = (
                      <circle
                        key={slice.id}
                        cx="90"
                        cy="90"
                        r="64"
                        fill="none"
                        stroke={slice.color}
                        strokeWidth="22"
                        strokeDasharray={`${segLen} ${circumference}`}
                        strokeDashoffset={-offset}
                        transform="rotate(-90 90 90)"
                      />
                    );
                    offset += segLen;
                    return el;
                  });
                })()}
                <text x="90" y="86" textAnchor="middle" className="fill-slate-900 dark:fill-white font-mono text-lg font-extrabold">
                  {themeSlices.total > 0 ? themeSlices.total.toLocaleString("pt-BR") : scopedTrails.length}
                </text>
                <text x="90" y="103" textAnchor="middle" className="fill-slate-500 text-[10px] font-semibold">
                  {themeSlices.total > 0 ? "ocorrências" : "regras no escopo"}
                </text>
              </svg>
            </div>

            <div className="md:col-span-7 space-y-2">
              {themeSlices.slices.map((s) => (
                <div
                  key={s.id}
                  className="flex items-center justify-between gap-3 px-3 py-2 rounded-md border border-slate-200 dark:border-slate-800 text-xs"
                >
                  <div className="flex items-center gap-2 min-w-0">
                    <span className="h-3 w-3 rounded-sm shrink-0" style={{ backgroundColor: s.color }} />
                    <span className="font-bold text-slate-800 dark:text-slate-100 truncate">{s.name}</span>
                  </div>
                  <div className="font-mono text-xs font-bold text-slate-700 dark:text-slate-300 shrink-0 tabular-nums">
                    {s.rulesCount} regras • {s.occurrences.toLocaleString("pt-BR")}
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </Card>
  );
}
