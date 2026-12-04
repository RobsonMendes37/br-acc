import { useEffect, type ReactNode } from "react";
import { AlertTriangle, X } from "lucide-react";
import { Button } from "./Button";

export interface ModalProps {
  open: boolean;
  onClose: () => void;
  title: ReactNode;
  subtitle?: ReactNode;
  icon?: ReactNode;
  maxWidth?: "sm" | "md" | "lg" | "xl" | "2xl";
  bodyClassName?: string;
  footer?: ReactNode;
  children: ReactNode;
}

const WIDTH_CLS = {
  sm: "max-w-sm",
  md: "max-w-md",
  lg: "max-w-lg",
  xl: "max-w-2xl",
  "2xl": "max-w-4xl",
};

export function Modal({
  open,
  onClose,
  title,
  subtitle,
  icon,
  maxWidth = "lg",
  bodyClassName = "p-5",
  footer,
  children,
}: ModalProps) {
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
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
      <div className="fixed inset-0 bg-slate-900/55 backdrop-blur-xs" onClick={onClose} aria-hidden="true" />
      <div
        role="dialog"
        aria-modal="true"
        className={`relative z-10 w-full ${WIDTH_CLS[maxWidth]} max-h-[88vh] flex flex-col rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-slate-900 dark:text-slate-100 shadow-2xl overflow-hidden`}
      >
        <header className="px-5 py-4 border-b border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 flex items-start justify-between gap-3 shrink-0">
          <div className="flex items-start gap-3 min-w-0">
            {icon && (
              <div className="h-9 w-9 rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 flex items-center justify-center shrink-0">
                {icon}
              </div>
            )}
            <div className="min-w-0">
              <h3 className="text-base font-extrabold text-slate-900 dark:text-white">{title}</h3>
              {subtitle && <p className="text-[13px] text-slate-600 dark:text-slate-400 mt-0.5">{subtitle}</p>}
            </div>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Fechar janela"
            className="h-8 w-8 inline-flex items-center justify-center rounded-md border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-slate-500 hover:text-slate-900 cursor-pointer shrink-0"
          >
            <X size={15} />
          </button>
        </header>

        <div className={`flex-1 min-h-0 overflow-y-auto ${bodyClassName}`}>{children}</div>

        {footer && (
          <footer className="px-5 py-3.5 border-t border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 flex items-center justify-end gap-2 shrink-0 min-h-[36px]">
            {footer}
          </footer>
        )}
      </div>
    </div>
  );
}

/** Modal obrigatório para ações destrutivas (bloqueia exclusões diretas sem confirmação). */
export function SafeConfirmModal({
  open,
  onClose,
  onConfirm,
  title,
  description,
  confirmLabel = "Confirmar remoção",
  busy = false,
}: {
  open: boolean;
  onClose: () => void;
  onConfirm: () => void;
  title: string;
  description: string;
  confirmLabel?: string;
  busy?: boolean;
}) {
  return (
    <Modal
      open={open}
      onClose={onClose}
      maxWidth="sm"
      icon={<AlertTriangle size={18} className="text-red-600" />}
      title={title}
      footer={
        <>
          <Button variant="outline" onClick={onClose} disabled={busy}>
            Cancelar
          </Button>
          <Button variant="danger" onClick={onConfirm} disabled={busy}>
            {busy ? "Processando..." : confirmLabel}
          </Button>
        </>
      }
    >
      <p className="text-xs text-slate-700 dark:text-slate-300 leading-relaxed">{description}</p>
    </Modal>
  );
}
