import type { ReactNode } from "react";
import { SlidersHorizontal, X } from "lucide-react";
import { Button } from "./Button";
import { Modal } from "./Modal";

export interface ActiveFilterChipItem {
  key: string;
  label: string;
  onRemove: () => void;
}

/**
 * Barra horizontal reutilizável de chips de filtros ativos com remoção individual em 1 clique.
 */
export function ActiveFilterChips({
  chips,
  onClearAll,
}: {
  chips: ActiveFilterChipItem[];
  onClearAll?: () => void;
}) {
  if (chips.length === 0) return null;

  return (
    <div className="flex flex-wrap items-center gap-1.5 pt-1">
      {chips.map((chip) => (
        <span
          key={chip.key}
          className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md border border-slate-200 dark:border-slate-700 bg-slate-100 dark:bg-slate-800 text-[11px] font-semibold text-slate-800 dark:text-slate-200"
        >
          <span>{chip.label}</span>
          <button
            type="button"
            aria-label={`Remover filtro ${chip.label}`}
            onClick={chip.onRemove}
            className="text-slate-500 hover:text-slate-900 dark:hover:text-white cursor-pointer"
          >
            <X size={11} />
          </button>
        </span>
      ))}
      {onClearAll && chips.length > 1 && (
        <button
          type="button"
          onClick={onClearAll}
          className="text-[11px] font-semibold text-slate-500 hover:text-slate-900 dark:hover:text-white underline cursor-pointer px-1.5 py-0.5"
        >
          Limpar todos
        </button>
      )}
    </div>
  );
}

/** Botão compacto alinhado à direita da barra de pesquisa com indicador numérico de filtros ativos. */
export function FilterModalTrigger({
  activeCount,
  onClick,
  label = "Filtros",
}: {
  activeCount: number;
  onClick: () => void;
  label?: string;
}) {
  return (
    <Button
      type="button"
      variant="outline"
      onClick={onClick}
      aria-label={activeCount > 0 ? `${label} (${activeCount} ativos)` : label}
      className="h-9 px-3 shrink-0"
    >
      <SlidersHorizontal size={14} className="text-slate-600 dark:text-slate-300" />
      <span>{label}</span>
      {activeCount > 0 && (
        <span className="ml-0.5 inline-flex items-center justify-center min-w-[18px] h-[18px] px-1 rounded-full bg-slate-900 dark:bg-white text-white dark:text-slate-950 font-mono text-[10px] font-bold tabular-nums">
          {activeCount}
        </span>
      )}
    </Button>
  );
}

/** Janela modal reutilizável para combinação livre de filtros e limpeza centralizada no rodapé. */
export function FilterModal({
  open,
  onClose,
  title = "Filtros",
  subtitle,
  activeCount,
  onClear,
  onApply,
  children,
}: {
  open: boolean;
  onClose: () => void;
  title?: string;
  subtitle?: string;
  activeCount: number;
  onClear: () => void;
  onApply?: () => void;
  children: ReactNode;
}) {
  return (
    <Modal
      open={open}
      onClose={onClose}
      maxWidth="lg"
      icon={<SlidersHorizontal size={16} className="text-slate-700 dark:text-slate-200" />}
      title={title}
      subtitle={subtitle}
      footer={
        <div className="w-full flex items-center justify-between gap-2">
          <Button
            type="button"
            variant="ghost"
            size="sm"
            onClick={onClear}
            disabled={activeCount === 0}
          >
            Limpar filtros
          </Button>
          <Button
            type="button"
            variant="secondary"
            size="sm"
            onClick={() => {
              onApply?.();
              onClose();
            }}
          >
            Aplicar
          </Button>
        </div>
      }
    >
      <div className="space-y-4 text-xs">{children}</div>
    </Modal>
  );
}
