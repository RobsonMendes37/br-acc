import { useEffect, useState } from "react";
import { useNavigate } from "react-router";
import { ArrowRight, ExternalLink, FolderKanban, Plus, Trash2 } from "lucide-react";
import {
  createInvestigation,
  deleteAuditCase,
  listAuditCases,
  listInvestigations,
  saveAuditCase,
  type AuditCaseRecord,
} from "@/core/api/endpoints";
import type { Investigation } from "@/core/api/types";
import { formatCurrency } from "@/core/security/lgpdMask";
import { useToastStore } from "@/core/domain/useToastStore";
import { Button, Card, PageHeader, RiskBadge, SafeConfirmModal, StateFeedback, mapRiskLabel } from "@/shared/ui";
import { CreateDossierModal } from "@/widgets/kanban-dossiers/CreateDossierModal";

const KANBAN_COLUMNS: Array<{
  id: AuditCaseRecord["status"];
  title: string;
}> = [
  { id: "TRIAGEM", title: "1. Triagem Inicial" },
  { id: "EM_ANALISE", title: "2. Em Instrução" },
  { id: "EVIDENCIAS_JUNTADAS", title: "3. Evidências Juntadas" },
  { id: "CONFIRMADO", title: "4. Encaminhamento TCE / MP" },
];

export function InvestigationsKanbanPage() {
  const navigate = useNavigate();
  const { pushToast } = useToastStore();

  const [cases, setCases] = useState<AuditCaseRecord[]>([]);
  const [investigations, setInvestigations] = useState<Investigation[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [createOpen, setCreateOpen] = useState(false);
  const [pendingDelete, setPendingDelete] = useState<AuditCaseRecord | null>(null);
  const [deleting, setDeleting] = useState(false);

  const loadBoard = async () => {
    setLoading(true);
    setError(null);
    try {
      const [cRes, iRes] = await Promise.allSettled([listAuditCases(), listInvestigations()]);
      if (cRes.status === "fulfilled") setCases(Array.isArray(cRes.value) ? cRes.value : []);
      else setError("Erro ao carregar quadro Kanban de investigações.");
      if (iRes.status === "fulfilled") setInvestigations(iRes.value.investigations ?? []);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadBoard();
  }, []);

  const moveStage = async (item: AuditCaseRecord, nextStatus: AuditCaseRecord["status"]) => {
    const updated = { ...item, status: nextStatus };
    setCases((prev) => prev.map((c) => (c.id === item.id ? updated : c)));
    await saveAuditCase(updated).catch(() => {});
    pushToast("success", `Dossiê movido para etapa ${nextStatus}.`);
  };

  const handleConfirmDelete = async () => {
    if (!pendingDelete) return;
    setDeleting(true);
    try {
      await deleteAuditCase(pendingDelete.id);
      setCases((prev) => prev.filter((c) => c.id !== pendingDelete.id));
      pushToast("info", "Dossiê removido com segurança.");
    } finally {
      setDeleting(false);
      setPendingDelete(null);
    }
  };

  return (
    <div className="w-full px-4 sm:px-6 py-5 sm:py-6 space-y-5">
      <PageHeader
        icon={<FolderKanban size={20} className="text-slate-700 dark:text-slate-200" />}
        title="Central de Investigações"
        subtitle="Triagem inicial → Em instrução → Evidências juntadas → Encaminhamento TCE / MP"
        actions={
          <Button onClick={() => setCreateOpen(true)}>
            <Plus size={14} />
            <span>Novo dossiê</span>
          </Button>
        }
      />

      {loading ? (
        <StateFeedback state="loading" />
      ) : error && cases.length === 0 ? (
        <StateFeedback state="error" description={error} onRetry={loadBoard} />
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-4 items-start">
          {KANBAN_COLUMNS.map((col) => {
            const colItems = cases.filter((c) => c.status === col.id);
            return (
              <div
                key={col.id}
                className="rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50/90 dark:bg-slate-900/70 p-3 space-y-3"
              >
                <div className="flex items-center justify-between gap-2 pb-2 border-b border-slate-200 dark:border-slate-700">
                  <span className="text-xs font-extrabold text-slate-800 dark:text-slate-100">{col.title}</span>
                  <span className="px-2 py-0.5 rounded-full bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 font-mono text-[11px] font-bold text-slate-700 dark:text-slate-200 tabular-nums">
                    {colItems.length}
                  </span>
                </div>

                {colItems.length === 0 ? (
                  <div className="p-4 text-center text-[11px] text-slate-500 dark:text-slate-400 border border-dashed border-slate-200 dark:border-slate-700 rounded-md bg-white/70 dark:bg-slate-950/40">
                    Nenhum dossiê nesta fase
                  </div>
                ) : (
                  colItems.map((c) => (
                    <Card key={c.id} className="p-3.5 space-y-2.5">
                      <div className="flex items-center justify-between gap-2">
                        <span className="font-mono text-[10px] font-bold text-slate-500 dark:text-slate-400 truncate">
                          {c.id}
                        </span>
                        <RiskBadge level={mapRiskLabel(c.score_risco)}>{c.score_risco}</RiskBadge>
                      </div>
                      <div className="text-xs font-extrabold text-slate-900 dark:text-white leading-snug">
                        {c.target_name}
                      </div>
                      <div className="font-mono text-xs font-bold text-slate-900 dark:text-white tabular-nums">
                        {formatCurrency(c.valor_sob_risco)}
                      </div>
                      <div className="pt-2 border-t border-slate-200 dark:border-slate-800 flex items-center justify-between gap-1.5">
                        <select
                          aria-label={`Alterar etapa de ${c.target_name}`}
                          value={c.status}
                          onChange={(e) => moveStage(c, e.target.value as AuditCaseRecord["status"])}
                          className="h-7 px-1.5 rounded border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 text-[10px] font-bold text-slate-700 dark:text-slate-200 cursor-pointer"
                        >
                          {KANBAN_COLUMNS.map((opt) => (
                            <option key={opt.id} value={opt.id}>
                              {opt.title}
                            </option>
                          ))}
                        </select>
                        <div className="flex items-center gap-1">
                          <button
                            type="button"
                            onClick={() => navigate(`/app/empresa/${encodeURIComponent(c.target_id)}`)}
                            aria-label={`Abrir dossiê de ${c.target_name}`}
                            className="h-7 w-7 inline-flex items-center justify-center rounded border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 hover:bg-slate-100 dark:hover:bg-slate-800 text-slate-700 dark:text-slate-200 cursor-pointer transition-colors"
                          >
                            <ExternalLink size={12} />
                          </button>
                          <button
                            type="button"
                            onClick={() => setPendingDelete(c)}
                            aria-label={`Remover caso ${c.target_name}`}
                            className="h-7 w-7 inline-flex items-center justify-center rounded border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 hover:bg-red-50 dark:hover:bg-red-950/40 text-red-600 dark:text-red-400 cursor-pointer transition-colors"
                          >
                            <Trash2 size={12} />
                          </button>
                        </div>
                      </div>
                    </Card>
                  ))
                )}
              </div>
            );
          })}
        </div>
      )}

      {investigations.length > 0 && (
        <Card className="p-5 space-y-3">
          <h2 className="text-sm font-extrabold text-slate-900 dark:text-white">
            Dossiês Formais Salvos no Servidor ({investigations.length})
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
            {investigations.map((inv) => (
              <button
                key={inv.id}
                type="button"
                onClick={() => navigate(`/app/investigations/${encodeURIComponent(inv.id)}`)}
                className="p-3.5 rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50/90 dark:bg-slate-950 hover:bg-slate-100 dark:hover:bg-slate-800 text-left space-y-1 cursor-pointer transition-colors"
              >
                <div className="flex items-center justify-between text-xs font-extrabold text-slate-900 dark:text-white">
                  <span className="truncate">{inv.title}</span>
                  <ArrowRight size={13} className="text-slate-700 dark:text-slate-300 shrink-0" />
                </div>
                <p className="text-[11px] text-slate-600 dark:text-slate-400 line-clamp-2">
                  {inv.description || "Sem descrição"}
                </p>
              </button>
            ))}
          </div>
        </Card>
      )}

      <CreateDossierModal
        open={createOpen}
        onClose={() => setCreateOpen(false)}
        onCreate={async ({ title, agency, priority, hypothesis }) => {
          const created = await createInvestigation(title, `${agency} — ${hypothesis}`);
          const record = await saveAuditCase({
            id: `DOSSIE-${created.id.slice(0, 8)}`,
            target_id: created.id,
            target_name: title,
            target_type: "FORNECEDOR",
            status: "TRIAGEM",
            score_risco: priority,
            valor_sob_risco: 0,
            trilhas_detectadas: ["Dossiê Instaurado"],
            notas_auditoria: hypothesis,
          });
          setCases((prev) => [record, ...prev]);
          setInvestigations((prev) => [created, ...prev]);
          pushToast("success", `Dossiê ${title} instaurado na coluna Triagem Inicial.`);
        }}
      />

      <SafeConfirmModal
        open={Boolean(pendingDelete)}
        onClose={() => !deleting && setPendingDelete(null)}
        onConfirm={handleConfirmDelete}
        busy={deleting}
        title="Confirmar Remoção de Dossiê"
        description={`Deseja realmente remover o dossiê "${pendingDelete?.target_name ?? ""}"? Esta ação não pode ser desfeita.`}
        confirmLabel="Remover Dossiê"
      />
    </div>
  );
}
