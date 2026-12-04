import { useEffect, useState } from "react";
import { createPortal } from "react-dom";
import { Info } from "lucide-react";

export interface TypologyChipProps {
  label: string;
  weight: number;
  summary: string;
  legalBasis: string;
  onClick: (e: React.MouseEvent<HTMLButtonElement>) => void;
}

interface TooltipCoords {
  top: number;
  left: number;
  placeBelow: boolean;
}

/**
 * Chip interativo de tipologia com tooltip flutuante instantâneo via Portal
 * para nunca ser cortado por tabelas com overflow horizontal.
 */
export function TypologyChip({ label, weight, summary, legalBasis, onClick }: TypologyChipProps) {
  const [coords, setCoords] = useState<TooltipCoords | null>(null);

  const showTooltip = (el: HTMLElement) => {
    const rect = el.getBoundingClientRect();
    const tooltipWidth = 288;
    const vw = typeof window !== "undefined" ? window.innerWidth : 1024;
    const left = Math.max(12, Math.min(rect.left, vw - tooltipWidth - 12));
    const placeBelow = rect.top < 150;
    const top = placeBelow ? rect.bottom + 8 : rect.top - 8;
    setCoords({ top, left, placeBelow });
  };

  useEffect(() => {
    if (!coords) return;
    const close = () => setCoords(null);
    window.addEventListener("scroll", close, true);
    return () => window.removeEventListener("scroll", close, true);
  }, [coords]);

  return (
    <>
      <button
        type="button"
        onMouseEnter={(e) => showTooltip(e.currentTarget)}
        onMouseLeave={() => setCoords(null)}
        onFocus={(e) => showTooltip(e.currentTarget)}
        onBlur={() => setCoords(null)}
        onClick={onClick}
        className="inline-flex items-center gap-1 px-2 py-0.5 rounded-md border border-slate-200/90 dark:border-slate-700 bg-slate-100/90 dark:bg-slate-800/90 hover:border-slate-300 dark:hover:border-slate-600 hover:bg-slate-200/80 dark:hover:bg-slate-700 text-[11px] font-semibold text-slate-800 dark:text-slate-100 cursor-pointer transition-colors"
      >
        <Info size={11} className="text-slate-500 dark:text-slate-400 shrink-0" />
        <span className="truncate max-w-[165px]">{label}</span>
        <span className="font-mono text-[10px] font-bold text-slate-500 dark:text-slate-400">+{weight}</span>
      </button>

      {coords &&
        typeof document !== "undefined" &&
        createPortal(
          <div
            role="tooltip"
            style={{
              position: "fixed",
              top: coords.top,
              left: coords.left,
              transform: coords.placeBelow ? "none" : "translateY(-100%)",
              zIndex: 9999,
            }}
            className="w-72 pointer-events-none rounded-lg border border-slate-700 bg-slate-900 text-slate-50 shadow-xl p-3 space-y-1.5 text-left"
          >
            <div className="flex items-center justify-between gap-2">
              <span className="text-xs font-extrabold text-white leading-snug">{label}</span>
              <span className="font-mono text-[11px] font-extrabold text-sky-300 shrink-0">+{weight} pts</span>
            </div>
            <p className="text-[11px] text-slate-200 leading-relaxed">{summary}</p>
            <div className="pt-1 border-t border-slate-700/80 flex items-center justify-between gap-2 text-[10px]">
              <span className="font-mono text-sky-300 truncate">{legalBasis}</span>
              <span className="text-slate-400 shrink-0">Clique p/ detalhes</span>
            </div>
          </div>,
          document.body,
        )}
    </>
  );
}
