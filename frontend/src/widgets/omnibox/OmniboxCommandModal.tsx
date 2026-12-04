import { useEffect, useState } from "react";
import { useNavigate } from "react-router";
import { Search, SlidersHorizontal, Database, Users, Keyboard, Building2, FileText } from "lucide-react";
import { Modal } from "@/shared/ui";
import { useAuditorProfileStore } from "@/core/domain/useAuditorProfileStore";
import { searchEntities } from "@/core/api/endpoints";
import type { SearchResult } from "@/core/api/types";

export function OmniboxCommandModal({
  open,
  onClose,
  onOpenSync,
}: {
  open: boolean;
  onClose: () => void;
  onOpenSync: () => void;
}) {
  const navigate = useNavigate();
  const { setProfile } = useAuditorProfileStore();
  const [query, setQuery] = useState("");
  const [results, setResults] = useState<SearchResult[]>([]);

  useEffect(() => {
    const q = query.trim();
    if (!open || q.length < 2) {
      setResults([]);
      return;
    }
    const timer = setTimeout(() => {
      searchEntities(q, undefined, 1, 5)
        .then((res) => setResults(res.results ?? []))
        .catch(() => setResults([]));
    }, 180);
    return () => clearTimeout(timer);
  }, [open, query]);

  const go = (path: string) => {
    onClose();
    navigate(path);
  };

  return (
    <Modal open={open} onClose={onClose} title="Paleta de Comandos do Auditor (⌘K)" maxWidth="lg">
      <div className="space-y-4">
        <div className="relative flex items-center">
          <Search size={15} className="absolute left-3 text-slate-400" />
          <input
            type="text"
            autoFocus
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Ver empresa ou digitar CNPJ / Razão Social..."
            className="w-full h-10 pl-9 pr-3 rounded-md border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-950 text-xs text-slate-900 dark:text-white"
          />
        </div>

        {results.length > 0 && (
          <div className="space-y-1.5">
            <div className="text-[10px] font-bold uppercase tracking-wider text-slate-500">
              Entidades encontradas
            </div>
            {results.map((r) => (
              <button
                key={r.id}
                type="button"
                onClick={() => go(`/app/empresa/${encodeURIComponent(r.id)}`)}
                className="w-full flex items-center justify-between px-3 py-2 rounded-md border border-slate-200 dark:border-slate-800 hover:bg-sky-50 dark:hover:bg-sky-950/40 text-left text-xs cursor-pointer"
              >
                <span className="font-semibold text-slate-900 dark:text-white truncate">{r.name}</span>
                <span className="font-mono text-[11px] text-slate-500 shrink-0">{r.document ?? r.type}</span>
              </button>
            ))}
          </div>
        )}

        <div className="space-y-1.5">
          <div className="text-[10px] font-bold uppercase tracking-wider text-slate-500">
            Ações Rápidas do Auditor
          </div>
          <button
            type="button"
            onClick={() => go("/app/fornecedores")}
            className="w-full flex items-center gap-2.5 px-3 py-2 rounded-md border border-slate-300 dark:border-slate-700 hover:bg-sky-50 dark:hover:bg-slate-800 text-xs font-semibold text-slate-800 dark:text-slate-100 cursor-pointer"
          >
            <Building2 size={14} className="text-sky-600" />
            <span>Ir para Fornecedores</span>
          </button>
          <button
            type="button"
            onClick={() => go("/app/editais")}
            className="w-full flex items-center gap-2.5 px-3 py-2 rounded-md border border-slate-300 dark:border-slate-700 hover:bg-sky-50 dark:hover:bg-slate-800 text-xs font-semibold text-slate-800 dark:text-slate-100 cursor-pointer"
          >
            <FileText size={14} className="text-sky-600" />
            <span>Ir para Editais e Contratos</span>
          </button>
          <button
            type="button"
            onClick={() => go("/app/trilhas")}
            className="w-full flex items-center gap-2.5 px-3 py-2 rounded-md border border-slate-300 dark:border-slate-700 hover:bg-sky-50 dark:hover:bg-slate-800 text-xs font-semibold text-slate-800 dark:text-slate-100 cursor-pointer"
          >
            <SlidersHorizontal size={14} className="text-sky-600" />
            <span>Ir para Trilhas de Auditoria</span>
          </button>
          <button
            type="button"
            onClick={() => {
              onClose();
              onOpenSync();
            }}
            className="w-full flex items-center gap-2.5 px-3 py-2 rounded-md border border-slate-300 dark:border-slate-700 hover:bg-sky-50 dark:hover:bg-slate-800 text-xs font-semibold text-slate-800 dark:text-slate-100 cursor-pointer"
          >
            <Database size={14} className="text-sky-600" />
            <span>Atualizar Fontes de Dados (PNCP / CGU)</span>
          </button>
          <button
            type="button"
            onClick={() => {
              setProfile("carla-cgu");
              onClose();
            }}
            className="w-full flex items-center gap-2.5 px-3 py-2 rounded-md border border-slate-300 dark:border-slate-700 hover:bg-sky-50 dark:hover:bg-slate-800 text-xs font-semibold text-slate-800 dark:text-slate-100 cursor-pointer"
          >
            <Users size={14} className="text-emerald-600" />
            <span>Alternar para Perfil Dra. Carla (Campo CGU)</span>
          </button>
        </div>
      </div>
    </Modal>
  );
}

export function ShortcutsHelpModal({ open, onClose }: { open: boolean; onClose: () => void }) {
  const shortcuts = [
    ["⌘K / Ctrl+K", "Abrir busca rápida / paleta de comandos"],
    ["Shift + ?", "Exibir guia de atalhos do auditor"],
    ["Esc", "Fechar gaveta lateral 560px ou janela modal"],
    ["↑ / ↓", "Navegar entre linhas selecionadas na matriz"],
  ];

  return (
    <Modal
      open={open}
      onClose={onClose}
      title="Atalhos de Teclado (Auditor PRO)"
      icon={<Keyboard size={17} className="text-sky-600" />}
      maxWidth="md"
    >
      <div className="divide-y divide-slate-200 dark:divide-slate-800">
        {shortcuts.map(([keys, desc]) => (
          <div key={keys} className="py-2.5 flex items-center justify-between gap-4 text-xs">
            <span className="text-slate-700 dark:text-slate-300">{desc}</span>
            <kbd className="px-2 py-1 rounded border border-slate-300 dark:border-slate-700 bg-slate-100 dark:bg-slate-800 font-mono text-[11px] font-bold text-slate-800 dark:text-slate-100">
              {keys}
            </kbd>
          </div>
        ))}
      </div>
    </Modal>
  );
}
