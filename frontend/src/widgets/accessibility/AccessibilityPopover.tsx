import { useEffect, useRef, useState } from "react";
import { RotateCcw, SlidersHorizontal, Type } from "lucide-react";
import { type FontScale, useAuditorProfileStore } from "@/core/domain/useAuditorProfileStore";

const SCALES: FontScale[] = [90, 100, 110, 125];

function ToggleSwitch({
  checked,
  onChange,
  label,
  hint,
}: {
  checked: boolean;
  onChange: () => void;
  label: string;
  hint: string;
}) {
  return (
    <div className="flex items-center justify-between gap-3 py-1">
      <div className="min-w-0">
        <div className="text-xs font-bold text-slate-800 dark:text-slate-100">{label}</div>
        <div className="text-[11px] text-slate-500 leading-snug">{hint}</div>
      </div>
      <button
        type="button"
        role="switch"
        aria-checked={checked}
        aria-label={label}
        onClick={onChange}
        className={`relative inline-flex h-5 w-9 shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors ${
          checked ? "bg-slate-900 dark:bg-white" : "bg-slate-300 dark:bg-slate-700"
        }`}
      >
        <span
          aria-hidden="true"
          className={`pointer-events-none inline-block h-4 w-4 transform rounded-full shadow-sm transition-transform ${
            checked
              ? "translate-x-4 bg-white dark:bg-slate-950"
              : "translate-x-0 bg-white dark:bg-slate-100"
          }`}
        />
      </button>
    </div>
  );
}

/** Painel executivo de Acessibilidade & Leitura global no cabeçalho (Zoom A-/A+, Densidade, Espaçamento e Contraste). */
export function AccessibilityPopover() {
  const {
    fontScale,
    density,
    highContrast,
    reducedMotion,
    relaxedReading,
    setFontScale,
    setDensity,
    toggleHighContrast,
    toggleReducedMotion,
    toggleRelaxedReading,
    resetAccessibility,
  } = useAuditorProfileStore();

  const [open, setOpen] = useState(false);
  const rootRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") setOpen(false);
    };
    const onMouseDown = (e: MouseEvent) => {
      if (rootRef.current && !rootRef.current.contains(e.target as Node)) {
        setOpen(false);
      }
    };
    window.addEventListener("keydown", onKey);
    window.addEventListener("mousedown", onMouseDown);
    return () => {
      window.removeEventListener("keydown", onKey);
      window.removeEventListener("mousedown", onMouseDown);
    };
  }, [open]);

  const currentIdx = SCALES.indexOf(fontScale);
  const stepDown = () => {
    if (currentIdx > 0) setFontScale(SCALES[currentIdx - 1]!);
  };
  const stepUp = () => {
    if (currentIdx < SCALES.length - 1) setFontScale(SCALES[currentIdx + 1]!);
  };

  const isCustomized =
    fontScale !== 100 || highContrast || reducedMotion || relaxedReading || density === "compact";

  return (
    <div ref={rootRef} className="relative">
      <button
        type="button"
        onClick={() => setOpen((v) => !v)}
        aria-label="Acessibilidade e leitura"
        aria-expanded={open}
        title="Acessibilidade, zoom de leitura e densidade"
        className={`h-9 px-3 inline-flex items-center gap-1.5 rounded-lg border text-xs font-semibold cursor-pointer transition-colors ${
          open || isCustomized
            ? "border-slate-900 bg-slate-900 dark:border-slate-100 dark:bg-slate-100 text-white dark:text-slate-950 shadow-2xs"
            : "border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-slate-700 dark:text-slate-200 hover:bg-slate-50"
        }`}
      >
        <SlidersHorizontal size={14} className={open || isCustomized ? "text-white dark:text-slate-950" : "text-slate-500"} />
        <span className="hidden lg:inline">Acessibilidade</span>
        {fontScale !== 100 && (
          <span className="font-mono text-[10px] font-bold px-1.5 py-0.5 rounded bg-white/20 dark:bg-slate-900/15 text-current">
            {fontScale}%
          </span>
        )}
      </button>

      {open && (
        <div
          role="dialog"
          aria-label="Controles de Acessibilidade"
          className="absolute right-0 mt-2 w-[348px] max-w-[calc(100vw-2rem)] rounded-2xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 shadow-2xl ring-1 ring-slate-900/10 p-4 z-50 space-y-4"
        >
          <div className="flex items-center justify-between border-b border-slate-200 dark:border-slate-800 pb-3">
            <div className="flex items-center gap-2">
              <span className="h-7 w-7 rounded-lg bg-slate-100 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 text-slate-700 dark:text-slate-200 flex items-center justify-center">
                <Type size={14} />
              </span>
              <div>
                <div className="text-xs font-extrabold text-slate-900 dark:text-white">
                  Acessibilidade & Leitura
                </div>
                <div className="text-[10px] text-slate-500">Preferências globais de visualização</div>
              </div>
            </div>

            <button
              type="button"
              onClick={resetAccessibility}
              className="inline-flex items-center gap-1 text-[11px] font-bold text-slate-500 hover:text-slate-900 dark:hover:text-white cursor-pointer"
            >
              <RotateCcw size={11} />
              <span>Restaurar padrão</span>
            </button>
          </div>

          {/* Tamanho da Fonte & Zoom (A- / A+ + Previsão) */}
          <div className="space-y-2">
            <div className="flex items-center justify-between">
              <span className="text-[11px] font-bold uppercase tracking-wider text-slate-600 dark:text-slate-400">
                Tamanho da Fonte
              </span>
              <div className="inline-flex items-center gap-1">
                <button
                  type="button"
                  onClick={stepDown}
                  disabled={currentIdx <= 0}
                  aria-label="Diminuir fonte"
                  className="h-6 w-7 rounded border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 text-[11px] font-bold disabled:opacity-40 cursor-pointer"
                >
                  A−
                </button>
                <span className="font-mono text-xs font-extrabold text-slate-900 dark:text-white w-10 text-center tabular-nums">
                  {fontScale}%
                </span>
                <button
                  type="button"
                  onClick={stepUp}
                  disabled={currentIdx >= SCALES.length - 1}
                  aria-label="Aumentar fonte"
                  className="h-6 w-7 rounded border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 text-[11px] font-bold disabled:opacity-40 cursor-pointer"
                >
                  A+
                </button>
              </div>
            </div>

            <div role="group" aria-label="Zoom global da fonte" className="grid grid-cols-4 gap-1.5">
              {SCALES.map((s) => (
                <button
                  key={s}
                  type="button"
                  onClick={() => setFontScale(s)}
                  className={`h-8 rounded-lg border font-mono text-xs font-bold cursor-pointer transition-colors ${
                    fontScale === s
                      ? "border-slate-900 bg-slate-900 text-white dark:border-white dark:bg-white dark:text-slate-950 shadow-2xs"
                      : "border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 text-slate-700 dark:text-slate-200 hover:bg-slate-100 dark:hover:bg-slate-900"
                  }`}
                >
                  {s}%
                </button>
              ))}
            </div>

            <div className="px-3 py-2 rounded-lg border border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950 text-xs text-slate-700 dark:text-slate-300 flex items-center justify-between">
              <span>Texto de exemplo</span>
              <span className="font-mono font-bold text-slate-900 dark:text-white">R$ 1.240.000,00</span>
            </div>
          </div>

          {/* Densidade Visual das Listagens */}
          <div className="space-y-1.5">
            <div className="text-[11px] font-bold uppercase tracking-wider text-slate-600 dark:text-slate-400">
              Densidade das Listagens
            </div>
            <div role="group" aria-label="Densidade global das tabelas" className="grid grid-cols-2 gap-2">
              <button
                type="button"
                onClick={() => setDensity("comfortable")}
                className={`p-2.5 rounded-xl border text-left space-y-1 cursor-pointer transition-colors ${
                  density === "comfortable"
                    ? "border-slate-900 bg-slate-100 dark:border-white dark:bg-slate-800 text-slate-900 dark:text-white"
                    : "border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-950 text-slate-600 dark:text-slate-300 hover:bg-slate-50 dark:hover:bg-slate-900"
                }`}
              >
                <div className="text-xs font-extrabold">48px Confortável</div>
                <div className="space-y-1 pt-0.5">
                  <div className="h-1.5 w-full rounded bg-current opacity-30" />
                  <div className="h-1.5 w-3/4 rounded bg-current opacity-20" />
                </div>
              </button>

              <button
                type="button"
                onClick={() => setDensity("compact")}
                className={`p-2.5 rounded-xl border text-left space-y-1 cursor-pointer transition-colors ${
                  density === "compact"
                    ? "border-slate-900 bg-slate-100 dark:border-white dark:bg-slate-800 text-slate-900 dark:text-white"
                    : "border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-950 text-slate-600 dark:text-slate-300 hover:bg-slate-50 dark:hover:bg-slate-900"
                }`}
              >
                <div className="text-xs font-extrabold">36px Compacto</div>
                <div className="space-y-0.5 pt-0.5">
                  <div className="h-1 w-full rounded bg-current opacity-30" />
                  <div className="h-1 w-5/6 rounded bg-current opacity-20" />
                  <div className="h-1 w-2/3 rounded bg-current opacity-20" />
                </div>
              </button>
            </div>
          </div>

          {/* Switches de Conforto Visual */}
          <div className="space-y-2 pt-2 border-t border-slate-200 dark:border-slate-800">
            <ToggleSwitch
              checked={highContrast}
              onChange={() => toggleHighContrast()}
              label="Alto contraste"
              hint="Reforça bordas e contraste de textos"
            />
            <ToggleSwitch
              checked={relaxedReading}
              onChange={() => toggleRelaxedReading()}
              label="Maior espaçamento de leitura"
              hint="Mais respiro entre linhas para leitura prolongada"
            />
            <ToggleSwitch
              checked={reducedMotion}
              onChange={() => toggleReducedMotion()}
              label="Reduzir animações"
              hint="Desativa transições visuais contínuas"
            />
          </div>
        </div>
      )}
    </div>
  );
}
