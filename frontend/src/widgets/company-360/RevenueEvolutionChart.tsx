import { useState } from "react";
import { Activity, BarChart2, TrendingUp } from "lucide-react";
import { formatCurrency } from "@/core/security/lgpdMask";
import {
  Card,
  RISK_COLORS,
  RiskBadge,
  SEMANTIC_COLORS,
  getSegmentedItemClass,
} from "@/shared/ui";

export interface RevenuePoint {
  year: number;
  amount: number;
}

type RevenueViewMode = "area" | "bars" | "cumulative";

const ELECTION_YEARS = new Set([2018, 2020, 2022, 2024, 2026]);

function formatCompactBrl(value: number): string {
  if (value >= 1_000_000_000) return `R$ ${(value / 1_000_000_000).toFixed(1).replace(".", ",")}B`;
  if (value >= 1_000_000) return `R$ ${(value / 1_000_000).toFixed(1).replace(".", ",")}M`;
  if (value >= 1_000) return `R$ ${Math.round(value / 1_000)}k`;
  return `R$ ${Math.round(value)}`;
}

function buildSmoothStepPath(pts: Array<{ x: number; y: number }>): string {
  if (pts.length < 2) return "";
  const commands = [`M ${pts[0]!.x.toFixed(1)},${pts[0]!.y.toFixed(1)}`];
  for (let i = 1; i < pts.length; i++) {
    const prev = pts[i - 1]!;
    const curr = pts[i]!;
    const midX = ((prev.x + curr.x) / 2).toFixed(1);
    commands.push(
      `C ${midX},${prev.y.toFixed(1)} ${midX},${curr.y.toFixed(1)} ${curr.x.toFixed(1)},${curr.y.toFixed(1)}`,
    );
  }
  return commands.join(" ");
}

export function RevenueEvolutionChart({ series }: { series: RevenuePoint[] }) {
  const ordered = [...series].sort((a, b) => a.year - b.year);
  const [selectedYear, setSelectedYear] = useState<number | null>(null);
  const [viewMode, setViewMode] = useState<RevenueViewMode>("area");

  const totalAccumulated = ordered.reduce((acc, p) => acc + p.amount, 0);
  const avgAnnual = ordered.length > 0 ? totalAccumulated / ordered.length : 0;
  const peakPoint = ordered.reduce<RevenuePoint | null>(
    (best, p) => (!best || p.amount > best.amount ? p : best),
    null,
  );

  let jumpYear: number | null = null;
  let jumpPct = 0;
  let maxYoyPct: number | null = null;
  let runningCumulative = 0;

  const enriched = ordered.map((d, idx) => {
    runningCumulative += d.amount;
    const prevAmount = idx > 0 ? ordered[idx - 1]!.amount : null;
    const yoyPct =
      prevAmount !== null && prevAmount > 0
        ? Math.round(((d.amount - prevAmount) / prevAmount) * 100)
        : null;
    if (yoyPct !== null) {
      if (maxYoyPct === null || yoyPct > maxYoyPct) maxYoyPct = yoyPct;
      if (!jumpYear && prevAmount !== null && prevAmount > 0 && (d.amount - prevAmount) / prevAmount >= 4) {
        jumpYear = d.year;
        jumpPct = yoyPct;
      }
    }
    const sharePct = totalAccumulated > 0 ? (d.amount / totalAccumulated) * 100 : 0;
    return {
      ...d,
      cumulativeAmount: runningCumulative,
      yoyPct,
      sharePct,
      election: ELECTION_YEARS.has(d.year),
    };
  });

  const chartMaxVal =
    viewMode === "cumulative"
      ? Math.max(totalAccumulated, 1)
      : Math.max(...ordered.map((d) => d.amount), 1);

  const W = 960;
  const H = 360;
  const padL = 88;
  const padR = 36;
  const padT = 36;
  const padB = 42;
  const plotW = W - padL - padR;
  const plotH = H - padT - padB;
  const yZero = padT + plotH;

  const points = enriched.map((d, idx) => {
    const plotVal = viewMode === "cumulative" ? d.cumulativeAmount : d.amount;
    return {
      ...d,
      plotVal,
      x: enriched.length === 1 ? padL + plotW / 2 : padL + (idx / (enriched.length - 1)) * plotW,
      y: yZero - (plotVal / chartMaxVal) * plotH,
    };
  });

  const polyline = points.map((p) => `${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(" ");
  const areaPath =
    points.length >= 2
      ? `M ${points[0]!.x.toFixed(1)},${yZero} L ${points.map((p) => `${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(" L ")} L ${points[points.length - 1]!.x.toFixed(1)},${yZero} Z`
      : "";

  const cumulativeLinePath = viewMode === "cumulative" ? buildSmoothStepPath(points) : "";
  const cumulativeAreaPath =
    viewMode === "cumulative" && points.length >= 2 && cumulativeLinePath
      ? `${cumulativeLinePath} L ${points[points.length - 1]!.x.toFixed(1)},${yZero} L ${points[0]!.x.toFixed(1)},${yZero} Z`
      : "";

  const avgY = yZero - (avgAnnual / chartMaxVal) * plotH;

  const activeIdx = selectedYear !== null ? points.findIndex((p) => p.year === selectedYear) : -1;
  const activePt = activeIdx >= 0 ? points[activeIdx] : null;
  const yoyPct = activePt ? activePt.yoyPct : null;

  return (
    <Card className="overflow-hidden border-slate-200 dark:border-slate-700">
      <div className="px-5 py-3.5 border-b border-slate-200 dark:border-slate-800 bg-slate-50/80 dark:bg-slate-900/70 flex flex-wrap items-center justify-between gap-2">
        <div>
          <h3 className="text-sm font-extrabold flex items-center gap-2 text-slate-900 dark:text-white">
            <TrendingUp size={15} className="text-slate-700 dark:text-slate-200" />
            <span>Evolução Histórica de Receita</span>
          </h3>
          <p className="text-[11px] text-slate-600 dark:text-slate-400">
            Receita contratada por exercício, com destaque para anos eleitorais.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          {jumpYear && (
            <RiskBadge level="critico">
              Salto Quântico em {jumpYear} (+{jumpPct}%)
            </RiskBadge>
          )}
          <div
            role="group"
            aria-label="Modo de visualização da série"
            className="inline-flex items-center p-0.5 rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-100 dark:bg-slate-800"
          >
            {(
              [
                { id: "area", label: "Linha", icon: TrendingUp },
                { id: "bars", label: "Barras", icon: BarChart2 },
                { id: "cumulative", label: "Acumulado", icon: Activity },
              ] as const
            ).map(({ id, label, icon: Icon }) => {
              const active = viewMode === id;
              return (
                <button
                  key={id}
                  type="button"
                  aria-pressed={active}
                  onClick={() => setViewMode(id)}
                  className={`h-7 px-2.5 rounded-md text-[11px] font-bold inline-flex items-center gap-1 cursor-pointer transition-colors ${getSegmentedItemClass(
                    active,
                  )}`}
                >
                  <Icon size={12} />
                  <span>{label}</span>
                </button>
              );
            })}
          </div>
        </div>
      </div>

      <div className="p-5 space-y-4">
        {/* Faixa de Resumo KPI Executivo do Histórico */}
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-3">
          <div className="p-3 rounded-lg border border-slate-200 dark:border-slate-800 bg-slate-50/70 dark:bg-slate-950/60">
            <div className="text-[10px] font-bold uppercase tracking-wider text-slate-500">Total Acumulado</div>
            <div className="font-mono text-sm sm:text-base font-extrabold text-slate-900 dark:text-white tabular-nums mt-0.5">
              {formatCurrency(totalAccumulated)}
            </div>
          </div>
          <div className="p-3 rounded-lg border border-slate-200 dark:border-slate-800 bg-slate-50/70 dark:bg-slate-950/60">
            <div className="text-[10px] font-bold uppercase tracking-wider text-slate-500">
              Pico Anual {peakPoint ? `(${peakPoint.year})` : ""}
            </div>
            <div className="font-mono text-sm sm:text-base font-extrabold text-slate-900 dark:text-white tabular-nums mt-0.5">
              {peakPoint ? formatCurrency(peakPoint.amount) : "—"}
            </div>
          </div>
          <div className="p-3 rounded-lg border border-slate-200 dark:border-slate-800 bg-slate-50/70 dark:bg-slate-950/60">
            <div className="text-[10px] font-bold uppercase tracking-wider text-slate-500">Média Anual</div>
            <div className="font-mono text-sm sm:text-base font-extrabold text-slate-900 dark:text-white tabular-nums mt-0.5">
              {formatCurrency(avgAnnual)}
            </div>
          </div>
          <div className="p-3 rounded-lg border border-slate-200 dark:border-slate-800 bg-slate-50/70 dark:bg-slate-950/60">
            <div className="text-[10px] font-bold uppercase tracking-wider text-slate-500">Maior Variação YoY</div>
            <div
              className={`font-mono text-sm sm:text-base font-extrabold tabular-nums mt-0.5 ${
                (maxYoyPct ?? 0) >= 400 ? "text-red-600" : "text-slate-900 dark:text-white"
              }`}
            >
              {maxYoyPct !== null ? `${maxYoyPct >= 0 ? "+" : ""}${maxYoyPct}%` : "Base 1 ano"}
            </div>
          </div>
        </div>

        {points.length === 0 ? (
          <div className="h-72 flex items-center justify-center text-xs text-slate-500">
            Sem registros anuais suficientes para série temporal.
          </div>
        ) : (
          <svg
            viewBox={`0 0 ${W} ${H}`}
            className="w-full h-80 sm:h-96 overflow-visible"
            role="img"
            aria-label="Série anual de receita"
          >
            <defs>
              <linearGradient id="braccRevArea" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor={SEMANTIC_COLORS.brandSky} stopOpacity="0.28" />
                <stop offset="100%" stopColor={SEMANTIC_COLORS.brandSky} stopOpacity="0.02" />
              </linearGradient>
              <linearGradient id="braccRevCumulative" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor={SEMANTIC_COLORS.tealDark} stopOpacity="0.24" />
                <stop offset="100%" stopColor={SEMANTIC_COLORS.tealDark} stopOpacity="0.02" />
              </linearGradient>
            </defs>

            {/* Grades horizontais ancoradas em R$ 0 */}
            {[0, 0.25, 0.5, 0.75, 1].map((r) => {
              const gy = yZero - r * plotH;
              return (
                <g key={r}>
                  <line
                    x1={padL}
                    y1={gy}
                    x2={W - padR}
                    y2={gy}
                    stroke={r === 0 ? SEMANTIC_COLORS.slateBorderStrong : SEMANTIC_COLORS.borderLight}
                    strokeWidth={r === 0 ? 1.8 : 1}
                    strokeDasharray={r === 0 ? undefined : "4 4"}
                  />
                  <text
                    x={padL - 12}
                    y={gy + 4}
                    textAnchor="end"
                    className="fill-slate-600 dark:fill-slate-400 font-mono text-[12px] font-semibold"
                  >
                    {r === 0 ? "R$ 0" : formatCompactBrl(chartMaxVal * r)}
                  </text>
                </g>
              );
            })}

            {/* Faixas de ano eleitoral */}
            {points
              .filter((p) => p.election)
              .map((p) => (
                <g key={`el-${p.year}`}>
                  <rect x={p.x - 24} y={padT} width={48} height={plotH} fill="rgba(245, 158, 11, 0.09)" rx="6" />
                  <line
                    x1={p.x}
                    y1={padT}
                    x2={p.x}
                    y2={yZero}
                    stroke={RISK_COLORS.medio}
                    strokeWidth="1.4"
                    strokeDasharray="5 4"
                  />
                  <rect
                    x={p.x - 26}
                    y={padT - 22}
                    width={52}
                    height={18}
                    rx="4"
                    fill={RISK_COLORS.amberSurfaceLight}
                    stroke={RISK_COLORS.amberHighlight}
                    strokeWidth="1"
                  />
                  <text x={p.x} y={padT - 9} textAnchor="middle" className="fill-amber-900 font-mono text-[10px] font-bold">
                    Eleição
                  </text>
                </g>
              ))}

            {/* Linha de referência da Média Anual */}
            {viewMode !== "cumulative" && avgAnnual > 0 && (
              <g>
                <line
                  x1={padL}
                  y1={avgY}
                  x2={W - padR}
                  y2={avgY}
                  stroke={SEMANTIC_COLORS.slateMuted}
                  strokeWidth="1.25"
                  strokeDasharray="6 4"
                />
                <text
                  x={W - padR - 4}
                  y={Math.max(padT + 10, avgY - 6)}
                  textAnchor="end"
                  className="fill-slate-600 dark:fill-slate-400 font-mono text-[10px] font-bold"
                >
                  Média ({formatCompactBrl(avgAnnual)})
                </text>
              </g>
            )}

            {viewMode === "area" && (
              <>
                {areaPath && <path d={areaPath} fill="url(#braccRevArea)" />}
                <polyline
                  fill="none"
                  stroke={SEMANTIC_COLORS.brandSky}
                  strokeWidth="3.5"
                  strokeLinejoin="round"
                  strokeLinecap="round"
                  points={polyline}
                />
              </>
            )}

            {viewMode === "cumulative" && (
              <>
                {cumulativeAreaPath && <path d={cumulativeAreaPath} fill="url(#braccRevCumulative)" />}
                {cumulativeLinePath && (
                  <path
                    d={cumulativeLinePath}
                    fill="none"
                    stroke={SEMANTIC_COLORS.tealDark}
                    strokeWidth="3.5"
                    strokeLinecap="round"
                  />
                )}
              </>
            )}

            {viewMode === "bars" &&
              points.map((p) => {
                const bw = Math.max(32, Math.min(68, plotW / Math.max(points.length * 1.7, 1)));
                const bh = Math.max(6, yZero - p.y);
                return (
                  <g key={`bar-${p.year}`}>
                    <rect
                      x={p.x - bw / 2}
                      y={p.y}
                      width={bw}
                      height={bh}
                      rx="6"
                      fill={
                        p.year === jumpYear
                          ? RISK_COLORS.critico
                          : selectedYear === p.year
                            ? SEMANTIC_COLORS.brandSkyHover
                            : SEMANTIC_COLORS.brandSky
                      }
                      opacity={selectedYear && selectedYear !== p.year ? 0.65 : 0.92}
                      className="transition-opacity cursor-pointer"
                      onClick={() => setSelectedYear(p.year)}
                      onMouseEnter={() => setSelectedYear(p.year)}
                    />
                    <text
                      x={p.x}
                      y={p.y - 8}
                      textAnchor="middle"
                      className="fill-slate-800 dark:fill-slate-200 font-mono text-[11px] font-bold pointer-events-none"
                    >
                      {formatCompactBrl(p.amount)}
                    </text>
                  </g>
                );
              })}

            {/* Crosshair vertical interativo */}
            {activePt && (
              <line
                x1={activePt.x}
                y1={padT}
                x2={activePt.x}
                y2={yZero}
                stroke={viewMode === "cumulative" ? SEMANTIC_COLORS.tealDark : SEMANTIC_COLORS.brandSky}
                strokeWidth="1.2"
                strokeDasharray="3 3"
              />
            )}

            {/* Nós interativos */}
            {points.map((p, idx) => {
              const showValueChip =
                (viewMode === "area" &&
                  (selectedYear === p.year || p.year === jumpYear || peakPoint?.year === p.year)) ||
                (viewMode === "cumulative" &&
                  (selectedYear === p.year || idx === points.length - 1 || p.year === jumpYear));
              const nodeColor =
                p.year === jumpYear
                  ? RISK_COLORS.critico
                  : viewMode === "cumulative"
                    ? SEMANTIC_COLORS.tealDark
                    : SEMANTIC_COLORS.brandSky;
              const haloColor =
                p.year === jumpYear
                  ? "rgba(220,38,38,0.16)"
                  : viewMode === "cumulative"
                    ? "rgba(15,118,110,0.16)"
                    : "rgba(2,132,199,0.16)";

              return (
                <g
                  key={p.year}
                  role="button"
                  tabIndex={0}
                  aria-label={`Inspecionar receita de ${p.year}: ${formatCurrency(p.amount)}`}
                  onClick={() => setSelectedYear(p.year)}
                  onMouseEnter={() => setSelectedYear(p.year)}
                  onKeyDown={(e) => {
                    if (e.key === "Enter" || e.key === " ") {
                      e.preventDefault();
                      setSelectedYear(p.year);
                    }
                  }}
                  className="cursor-pointer outline-none"
                >
                  {selectedYear === p.year && <circle cx={p.x} cy={p.y} r={14} fill={haloColor} />}
                  <circle
                    cx={p.x}
                    cy={p.y}
                    r={selectedYear === p.year ? 8 : p.year === jumpYear ? 7 : 6}
                    fill={nodeColor}
                    stroke={SEMANTIC_COLORS.white}
                    strokeWidth="2.5"
                  />
                  {showValueChip && (
                    <text
                      x={p.x}
                      y={p.y - 12}
                      textAnchor="middle"
                      className="fill-slate-900 dark:fill-white font-mono text-[11px] font-extrabold"
                    >
                      {formatCompactBrl(p.plotVal)}
                    </text>
                  )}
                  <text
                    x={p.x}
                    y={yZero + 22}
                    textAnchor="middle"
                    className="fill-slate-700 dark:fill-slate-300 font-mono text-[12px] font-bold"
                  >
                    {p.year}
                  </text>
                </g>
              );
            })}
          </svg>
        )}

        {activePt && (
          <div
            role="status"
            className="p-3.5 rounded-lg border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-900/80 flex flex-wrap items-center justify-between gap-2 text-xs"
          >
            <div className="flex flex-wrap items-center gap-x-4 gap-y-1">
              <span className="font-semibold text-slate-900 dark:text-white">
                Exercício {activePt.year}
                {activePt.election ? " (Ano Eleitoral)" : ""}:{" "}
                <strong className="font-mono text-slate-900 dark:text-white">
                  {formatCurrency(activePt.amount)}
                </strong>
              </span>
              <span className="text-slate-600 dark:text-slate-400">
                Acumulado:{" "}
                <strong className="font-mono text-slate-800 dark:text-slate-200">
                  {formatCurrency(activePt.cumulativeAmount)}
                </strong>
              </span>
            </div>
            {yoyPct !== null && (
              <RiskBadge level={yoyPct >= 400 ? "critico" : yoyPct >= 100 ? "alto" : "neutro"}>
                Variação YoY: {yoyPct >= 0 ? `+${yoyPct}%` : `${yoyPct}%`}
              </RiskBadge>
            )}
          </div>
        )}

        {points.length > 0 && (
          <div className="rounded-lg border border-slate-200 dark:border-slate-800 overflow-hidden">
            <div className="px-3.5 py-2 bg-slate-50/90 dark:bg-slate-900/70 border-b border-slate-200 dark:border-slate-800 flex items-center justify-between">
              <span className="text-[11px] font-bold uppercase tracking-wider text-slate-600 dark:text-slate-300">
                Resumo por Exercício
              </span>
              <span className="font-mono text-[11px] text-slate-500">
                Clique em um exercício para destacar no gráfico
              </span>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full border-collapse text-left text-xs">
                <thead className="bg-slate-50/60 dark:bg-slate-900/40 border-b border-slate-200 dark:border-slate-800">
                  <tr>
                    <th className="py-2 px-3.5 text-[10px] font-bold uppercase tracking-wider text-slate-600 dark:text-slate-400 whitespace-nowrap">
                      Ano
                    </th>
                    <th className="py-2 px-3.5 text-[10px] font-bold uppercase tracking-wider text-slate-600 dark:text-slate-400 text-right whitespace-nowrap">
                      Receita Anual
                    </th>
                    <th className="py-2 px-3.5 text-[10px] font-bold uppercase tracking-wider text-slate-600 dark:text-slate-400 text-right whitespace-nowrap">
                      Receita Acumulada
                    </th>
                    <th className="py-2 px-3.5 text-[10px] font-bold uppercase tracking-wider text-slate-600 dark:text-slate-400 text-right whitespace-nowrap">
                      % do Total
                    </th>
                    <th className="py-2 px-3.5 text-[10px] font-bold uppercase tracking-wider text-slate-600 dark:text-slate-400 text-right whitespace-nowrap">
                      Variação YoY
                    </th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 dark:divide-slate-800/70">
                  {points.map((p) => {
                    const isSelected = selectedYear === p.year;
                    return (
                      <tr
                        key={`row-${p.year}`}
                        onClick={() => setSelectedYear(p.year)}
                        className={`cursor-pointer transition-colors ${
                          isSelected
                            ? "bg-slate-100 dark:bg-slate-800/90"
                            : "hover:bg-slate-50 dark:hover:bg-slate-800/50"
                        }`}
                      >
                        <td className="py-2 px-3.5 font-mono font-bold text-slate-900 dark:text-white whitespace-nowrap">
                          <span className="inline-flex items-center gap-1.5">
                            <span>{p.year}</span>
                            {p.election && (
                              <span className="px-1.5 py-0.5 rounded bg-amber-100 dark:bg-amber-900/40 text-amber-900 dark:text-amber-300 text-[10px] font-semibold">
                                Eleição
                              </span>
                            )}
                          </span>
                        </td>
                        <td className="py-2 px-3.5 font-mono font-bold tabular-nums text-right text-slate-900 dark:text-white whitespace-nowrap">
                          {formatCurrency(p.amount)}
                        </td>
                        <td className="py-2 px-3.5 font-mono tabular-nums text-right text-slate-700 dark:text-slate-300 whitespace-nowrap">
                          {formatCurrency(p.cumulativeAmount)}
                        </td>
                        <td className="py-2 px-3.5 font-mono tabular-nums text-right text-slate-600 dark:text-slate-400 whitespace-nowrap">
                          {p.sharePct.toFixed(1).replace(".", ",")}%
                        </td>
                        <td
                          className={`py-2 px-3.5 font-mono font-bold tabular-nums text-right whitespace-nowrap ${
                            p.yoyPct !== null && p.yoyPct >= 400
                              ? "text-red-600 dark:text-red-400"
                              : p.yoyPct !== null && p.yoyPct >= 100
                                ? "text-amber-700 dark:text-amber-400"
                                : "text-slate-600 dark:text-slate-300"
                          }`}
                        >
                          {p.yoyPct !== null ? `${p.yoyPct >= 0 ? "+" : ""}${p.yoyPct}%` : "Base"}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </div>
    </Card>
  );
}
