import { useEffect, type ReactNode } from "react";
import { X } from "lucide-react";

interface SplitDrawer560Props {
  open: boolean;
  onClose: () => void;
  title: ReactNode;
  subtitle?: ReactNode;
  badge?: ReactNode;
  tabs?: ReactNode;
  footer?: ReactNode;
  children: ReactNode;
}

/**
 * Gaveta forense de 560px em elemento único: acopla em Split-Pane limpo em xl+
 * e desliza em overlay (tablet) ou bottom sheet (mobile) em viewports menores.
 */
export function SplitDrawer560({
  open,
  onClose,
  title,
  subtitle,
  badge,
  tabs,
  footer,
  children,
}: SplitDrawer560Props) {
  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open, onClose]);

  if (!open) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-end md:items-stretch md:justify-end xl:static xl:inset-auto xl:z-auto xl:h-full xl:shrink-0">
      <div
        className="fixed inset-0 bg-slate-900/50 backdrop-blur-xs xl:hidden"
        onClick={onClose}
        aria-hidden="true"
      />
      <aside
        role="dialog"
        aria-label="Painel Lateral de Inspeção Forense"
        className="relative z-10 flex flex-col w-full md:w-[560px] max-h-[88vh] md:max-h-full xl:h-full xl:w-[560px] shrink-0 rounded-t-2xl md:rounded-none border-t md:border-t-0 md:border-l border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-slate-900 dark:text-slate-100 shadow-2xl xl:shadow-none overflow-hidden"
      >
        <header className="p-4 sm:px-5 border-b border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 space-y-2 shrink-0">
          <div className="flex items-start justify-between gap-3">
            <div className="space-y-1 min-w-0">
              {badge && <div>{badge}</div>}
              <h2 className="text-base font-extrabold tracking-tight text-slate-900 dark:text-white truncate">
                {title}
              </h2>
              {subtitle && <div className="text-xs text-slate-600 dark:text-slate-400">{subtitle}</div>}
            </div>
            <button
              type="button"
              onClick={onClose}
              aria-label="Fechar gaveta"
              className="h-8 w-8 inline-flex items-center justify-center rounded-md border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-slate-600 hover:text-slate-900 dark:hover:text-white cursor-pointer shrink-0"
            >
              <X size={15} />
            </button>
          </div>
          {tabs && <div>{tabs}</div>}
        </header>

        <div className="flex-1 min-h-0 overflow-y-auto p-4 sm:p-5 space-y-4">{children}</div>

        {footer && (
          <footer className="p-4 border-t border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 shrink-0">
            {footer}
          </footer>
        )}
      </aside>
    </div>
  );
}
