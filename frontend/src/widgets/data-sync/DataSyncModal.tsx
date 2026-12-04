import { useCallback, useEffect, useRef, useState } from "react";
import { AlertTriangle, Check, Copy, Database, DownloadCloud, History, Info, Loader2, Pause, RefreshCw } from "lucide-react";
import { dataSyncService } from "@/core/api/endpoints";
import type { DatasetHistoryItem, DatasetItem, DatasetStatusResponse, DatasetSyncStatus } from "@/core/api/types";
import { formatDatePtBr } from "@/core/security/lgpdMask";
import { Button, Modal } from "@/shared/ui";

type SyncScope = "missing_months" | "missing_only" | "recent_30d" | "quarter_90d" | "full";
type ModalTab = "fontes" | "acompanhamento" | "historico" | "opcoes";

const SYNC_SCOPES: Array<{
  id: SyncScope;
  optionLabel: string;
  description: string;
}> = [
  {
    id: "missing_months",
    optionLabel: "Apenas novos — Baixa somente meses ou registros faltantes",
    description:
      "Mantém os arquivos já salvos no servidor e baixa apenas os meses ou registros mais recentes que ainda não foram importados.",
  },
  {
    id: "missing_only",
    optionLabel: "Somente pendentes — Baixa apenas bases sem arquivos locais",
    description:
      "Baixa somente as bases que ainda estão vazias (marcadas como Pendente), ignorando as fontes que já possuem dados locais.",
  },
  {
    id: "recent_30d",
    optionLabel: "Últimos 30 dias — Atualiza movimentações recentes",
    description: "Atualiza de forma rápida apenas os contratos, aditivos e publicações emitidos nos últimos 30 dias.",
  },
  {
    id: "quarter_90d",
    optionLabel: "Últimos 90 dias — Atualiza o último trimestre",
    description:
      "Atualiza os contratos, empenhos e aditivos publicados no último trimestre (últimos 90 dias), mantendo o histórico anterior intacto.",
  },
  {
    id: "full",
    optionLabel: "Carga completa (~50 GB) — Rebaixa todas as bases selecionadas do zero",
    description:
      "Descarta o cache local e baixa novamente todas as bases selecionadas do zero. O download ultrapassa 50 GB e pode levar bastante tempo.",
  },
];

function parseDatasetSizeMb(ds: DatasetItem): number {
  if (typeof ds.size_mb === "number" && Number.isFinite(ds.size_mb)) {
    return ds.size_mb;
  }
  const match = (ds.size_formatted || "").trim().match(/^([\d.,]+)\s*(GB|MB|KB|B)$/i);
  if (!match) return 0;
  const num = Number(match[1]!.replace(",", "."));
  if (!Number.isFinite(num)) return 0;
  const unit = match[2]!.toUpperCase();
  if (unit === "GB") return num * 1024;
  if (unit === "MB") return num;
  if (unit === "KB") return num / 1024;
  return num / (1024 * 1024);
}

function formatSizeMb(mb: number): string {
  if (mb >= 1024) return `${(mb / 1024).toFixed(2)} GB`;
  if (mb >= 1) return `${mb.toFixed(1)} MB`;
  if (mb > 0) return `${Math.round(mb * 1024)} KB`;
  return "0 B";
}

const DATASET_COMPACT_LABELS: Record<string, string> = {
  pncp_contratos: "PNCP · Contratos e Aditivos",
  pncp_editais: "PNCP · Editais e Licitações",
  comprasgov: "Compras.gov.br · Propostas",
  transparencia: "Portal da Transparência · Empenhos",
  siape: "SIAPE · Servidores Federais",
  tse: "TSE · Doações Eleitorais",
  tse_bens: "TSE · Bens de Candidatos",
  tse_filiados: "TSE · Filiação Partidária",
  qsa: "Receita Federal · Quadro Societário",
  sancoes: "CGU · Sanções (CEIS/CNEP)",
  cepim: "CGU · Entidades Impedidas (CEPIM)",
  pep: "CGU · Pessoas Expostas (PEP)",
  mides: "MIDES · Tribunais Estaduais",
  ceaf: "CGU · Servidores Expulsos (CEAF)",
  leniency: "CGU · Acordos de Leniência",
  emendas: "Transferegov · Emendas e Convênios",
  ibge: "IBGE · Municípios e Malha Geográfica",
};

const MODAL_TABS: Array<{ id: ModalTab; label: string }> = [
  { id: "fontes", label: "Fontes" },
  { id: "acompanhamento", label: "Acompanhamento" },
  { id: "historico", label: "Histórico" },
  { id: "opcoes", label: "Opções" },
];

function formatHistoryScopeLabel(raw: string): string {
  const lower = raw.toLowerCase();
  if (lower.includes("plurianual") || lower.includes("baseline")) {
    return "Carga inicial das bases públicas";
  }
  return raw
    .replace(/\s*\(Incremental Rápido\)/gi, "")
    .replace(/\s*\(Incremental\)/gi, "")
    .trim();
}

function formatSyncStage(stage?: string | null): string {
  const trimmed = (stage ?? "").trim();
  if (!trimmed) return "Aguardando execução";
  const normalized = trimmed.toLowerCase();
  if (normalized === "idle" || normalized === "ocioso") {
    return "Aguardando execução";
  }
  return trimmed.charAt(0).toUpperCase() + trimmed.slice(1);
}

export function DataSyncModal({
  open,
  onClose,
  onCompleted,
}: {
  open: boolean;
  onClose: () => void;
  onCompleted?: () => void;
}) {
  const [tab, setTab] = useState<ModalTab>("fontes");
  const [statusData, setStatusData] = useState<DatasetStatusResponse | null>(null);
  const [syncStatus, setSyncStatus] = useState<DatasetSyncStatus | null>(null);
  const [history, setHistory] = useState<DatasetHistoryItem[]>([]);
  const [selected, setSelected] = useState<string[]>([]);
  const [scope, setScope] = useState<SyncScope>("missing_months");
  const [autoReprocess, setAutoReprocess] = useState(true);
  const [copiedCode, setCopiedCode] = useState(false);

  const hasInitializedSelectionRef = useRef(false);
  const onCompletedRef = useRef(onCompleted);
  const copyTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const selectAllRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    onCompletedRef.current = onCompleted;
  }, [onCompleted]);

  useEffect(() => {
    return () => {
      if (copyTimerRef.current) clearTimeout(copyTimerRef.current);
    };
  }, []);

  const loadAll = useCallback(async () => {
    try {
      const [s, h, st] = await Promise.allSettled([
        dataSyncService.getStatus(),
        dataSyncService.getHistory(),
        dataSyncService.getSyncStatus(),
      ]);
      if (s.status === "fulfilled" && s.value) {
        setStatusData(s.value);
        if (!hasInitializedSelectionRef.current) {
          setSelected(s.value.datasets.map((d) => d.id));
          hasInitializedSelectionRef.current = true;
        }
      }
      if (h.status === "fulfilled") setHistory(h.value);
      if (st.status === "fulfilled" && st.value) {
        setSyncStatus(st.value);
        if (st.value.completed_at && !st.value.running) {
          onCompletedRef.current?.();
        }
      }
    } catch {
      /* offline tolerance */
    }
  }, []);

  useEffect(() => {
    if (open) loadAll();
  }, [open, loadAll]);

  useEffect(() => {
    if (!open || !syncStatus?.running) return;
    const timer = setInterval(() => {
      loadAll();
    }, 2000);
    return () => clearInterval(timer);
  }, [open, syncStatus?.running, loadAll]);

  const datasets = statusData?.datasets ?? [];
  const selectedSet = new Set(selected);
  const selectedDatasets = datasets.filter((d) => selectedSet.has(d.id));
  const selectedDiskMb = selectedDatasets.reduce((sum, d) => sum + parseDatasetSizeMb(d), 0);
  const pendingIds = datasets.filter((d) => d.status === "PENDENTE_DOWNLOAD").map((d) => d.id);
  const estimatedFullGb =
    selected.length > 0 ? Math.max(1, Math.round((selected.length / Math.max(datasets.length, 1)) * 55)) : 0;

  useEffect(() => {
    if (selectAllRef.current) {
      selectAllRef.current.indeterminate = selected.length > 0 && selected.length < datasets.length;
    }
  }, [selected.length, datasets.length, tab]);

  const handleStart = async () => {
    try {
      await dataSyncService.startSync({
        scope,
        datasets: selected,
        auto_generate_snapshots: autoReprocess,
      });
      setTab("acompanhamento");
      await loadAll();
      onCompletedRef.current?.();
    } catch {
      setTab("acompanhamento");
    }
  };

  const handleSelectOnlyMissing = () => {
    setSelected(pendingIds);
    setScope("missing_only");
  };

  const handleSelectAll = () => {
    setSelected(datasets.map((d) => d.id));
  };

  const handleToggleSelectAll = () => {
    if (selected.length === datasets.length) {
      setSelected([]);
    } else {
      handleSelectAll();
    }
  };

  const handleCopyCode = () => {
    navigator.clipboard?.writeText(checkpoint);
    setCopiedCode(true);
    if (copyTimerRef.current) clearTimeout(copyTimerRef.current);
    copyTimerRef.current = setTimeout(() => setCopiedCode(false), 1800);
  };

  const activeScope = SYNC_SCOPES.find((item) => item.id === scope) ?? SYNC_SCOPES[0]!;
  const checkpoint = statusData?.last_checkpoint_hash ?? "integridade-validada-tcu-pncp";
  const isRunning = Boolean(syncStatus?.running);
  const progressPercentage = Math.max(0, Math.min(100, syncStatus?.percentage ?? 0));
  const selectedSummaryLabel = selected.length === 1 ? "1 base selecionada" : `${selected.length} bases selecionadas`;

  return (
    <Modal
      open={open}
      onClose={onClose}
      maxWidth="xl"
      bodyClassName="p-0 flex flex-col"
      icon={<Database size={18} className="text-slate-700 dark:text-slate-200" />}
      title="Fontes de Dados"
      subtitle="Atualize e acompanhe as bases públicas utilizadas nas verificações do sistema."
      footer={
        <>
          <Button variant="outline" onClick={onClose} disabled={isRunning}>
            Fechar
          </Button>
          {isRunning ? (
            <Button
              variant="danger"
              onClick={async () => {
                await dataSyncService.cancelSync().catch(() => {});
                await loadAll();
              }}
            >
              <Pause size={14} />
              <span>Cancelar atualização</span>
            </Button>
          ) : (
            tab === "fontes" && (
              <Button onClick={handleStart} disabled={selected.length === 0}>
                {scope === "full" ? <RefreshCw size={14} /> : <DownloadCloud size={14} />}
                <span>
                  {scope === "full" ? "Iniciar carga completa (~50 GB)" : "Iniciar atualização"}
                </span>
              </Button>
            )
          )}
        </>
      }
    >
      <div
        role="tablist"
        aria-label="Seções de fontes de dados"
        className="grid grid-cols-4 gap-0 bg-slate-100 dark:bg-slate-950 border-b border-slate-300 dark:border-slate-700 px-4 pt-2 shrink-0"
      >
        {MODAL_TABS.map((item) => {
          const active = tab === item.id;
          return (
            <button
              key={item.id}
              type="button"
              role="tab"
              aria-selected={active}
              onClick={() => setTab(item.id)}
              className={
                active
                  ? "relative -mb-px rounded-t-lg border-t-2 border-t-sky-600 border-x border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-slate-950 dark:text-white py-2.5 px-3 text-[13px] font-bold cursor-pointer transition-colors truncate"
                  : "rounded-t-lg border-t-2 border-t-transparent border-x border-transparent bg-slate-200/75 dark:bg-slate-900/60 text-slate-600 dark:text-slate-400 hover:bg-slate-200 dark:hover:bg-slate-800 hover:text-slate-900 dark:hover:text-white py-2.5 px-3 text-[13px] font-semibold cursor-pointer transition-colors truncate"
              }
            >
              {item.label}
            </button>
          );
        })}
      </div>

      <div
        className={
          tab === "fontes"
            ? "h-[460px] max-h-[62vh] p-5 flex flex-col gap-3.5 overflow-hidden"
            : "h-[460px] max-h-[62vh] overflow-y-auto p-5"
        }
      >
        {tab === "fontes" && (
          <>
            <div className="space-y-2 shrink-0">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <label
                  htmlFor="data-sync-mode-select"
                  className="text-[11px] font-bold uppercase tracking-wider text-slate-600 dark:text-slate-400"
                >
                  Modo de atualização
                </label>
                <span className="font-mono text-[11px] font-semibold text-slate-600 dark:text-slate-300 tabular-nums">
                  {selected.length === 0 ? (
                    "Nenhuma base selecionada"
                  ) : scope === "full" ? (
                    <span className="text-amber-700 dark:text-amber-300">
                      Re-download estimado: ~{estimatedFullGb} GB
                    </span>
                  ) : (
                    <>Em disco (selecionadas): {formatSizeMb(selectedDiskMb)}</>
                  )}
                </span>
              </div>

              <select
                id="data-sync-mode-select"
                aria-label="Modo de atualização"
                value={scope}
                onChange={(e) => {
                  const nextScope = e.target.value as SyncScope;
                  setScope(nextScope);
                  if (nextScope === "missing_only") {
                    setSelected(pendingIds);
                  } else if (nextScope === "full") {
                    handleSelectAll();
                  }
                }}
                className="w-full h-9 px-3 rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-950 text-xs font-semibold text-slate-900 dark:text-slate-100 cursor-pointer"
              >
                {SYNC_SCOPES.map((opt) => (
                  <option key={opt.id} value={opt.id}>
                    {opt.optionLabel}
                  </option>
                ))}
              </select>

              {scope === "full" ? (
                <div className="rounded-lg border border-amber-200 dark:border-amber-800/70 bg-amber-50/70 dark:bg-amber-950/30 px-3.5 py-2.5 flex items-start gap-2.5 text-xs text-amber-950 dark:text-amber-100 leading-relaxed">
                  <AlertTriangle size={14} className="text-amber-600 dark:text-amber-400 shrink-0 mt-0.5" />
                  <div>
                    <strong className="font-bold">Atenção ({selectedSummaryLabel}):</strong>{" "}
                    <span>{activeScope.description}</span>
                  </div>
                </div>
              ) : (
                <div className="rounded-lg border border-sky-200/80 dark:border-sky-900 bg-sky-50/60 dark:bg-sky-950/30 px-3.5 py-2.5 flex items-start gap-2.5 text-xs text-slate-700 dark:text-slate-200 leading-relaxed">
                  <Info size={14} className="text-sky-600 dark:text-sky-400 shrink-0 mt-0.5" />
                  <div>
                    <strong className="font-bold text-slate-900 dark:text-white">
                      Observação ({selectedSummaryLabel}):
                    </strong>{" "}
                    <span>{activeScope.description}</span>
                  </div>
                </div>
              )}
            </div>

            <div className="flex-1 min-h-0 flex flex-col border border-slate-200 dark:border-slate-700 rounded-lg overflow-hidden bg-white dark:bg-slate-900">
              <div className="px-3 py-2 bg-slate-50 dark:bg-slate-950 border-b border-slate-200 dark:border-slate-800 flex items-center justify-between gap-2 shrink-0">
                <label className="inline-flex items-center gap-2.5 text-xs font-bold text-slate-800 dark:text-slate-100 cursor-pointer">
                  <input
                    ref={selectAllRef}
                    type="checkbox"
                    aria-label="Selecionar todas as fontes"
                    checked={datasets.length > 0 && selected.length === datasets.length}
                    onChange={handleToggleSelectAll}
                    className="h-4 w-4 accent-emerald-600 cursor-pointer"
                  />
                  <span>
                    Fontes selecionadas ({selected.length} de {datasets.length})
                  </span>
                </label>

                <div className="flex items-center gap-3">
                  {pendingIds.length > 0 && (
                    <button
                      type="button"
                      onClick={handleSelectOnlyMissing}
                      className="text-[11px] font-semibold text-sky-700 dark:text-sky-400 hover:underline cursor-pointer"
                    >
                      Só pendentes ({pendingIds.length})
                    </button>
                  )}
                  {selected.length > 0 && (
                    <button
                      type="button"
                      onClick={() => setSelected([])}
                      className="text-[11px] font-medium text-slate-500 hover:text-slate-900 dark:hover:text-white hover:underline cursor-pointer"
                    >
                      Limpar
                    </button>
                  )}
                </div>
              </div>

              <div className="flex-1 min-h-0 overflow-y-scroll bracc-scrollbar divide-y divide-slate-100 dark:divide-slate-800">
                {datasets.map((ds) => {
                  const checked = selectedSet.has(ds.id);
                  const compactTitle = DATASET_COMPACT_LABELS[ds.id] ?? ds.name;
                  return (
                    <label
                      key={ds.id}
                      title={ds.description || ds.name}
                      className="py-2.5 px-3 bg-white dark:bg-slate-900 flex items-center justify-between gap-3 cursor-pointer hover:bg-slate-50 dark:hover:bg-slate-800/60"
                    >
                      <div className="flex items-start gap-2.5 min-w-0">
                        <input
                          type="checkbox"
                          checked={checked}
                          onChange={() =>
                            setSelected((prev) =>
                              checked ? prev.filter((id) => id !== ds.id) : [...prev, ds.id],
                            )
                          }
                          className="h-4 w-4 mt-0.5 accent-emerald-600 cursor-pointer"
                        />
                        <div className="min-w-0">
                          <div className="text-xs font-bold text-slate-900 dark:text-white truncate">{compactTitle}</div>
                          <div className="text-[11px] text-slate-500 dark:text-slate-400 truncate">
                            {ds.category || ds.description} · {ds.size_formatted} · {ds.periodicity}
                          </div>
                        </div>
                      </div>
                      {ds.status === "SINCRONIZADO" ? (
                        <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-md bg-emerald-50 text-emerald-700 border border-emerald-200/90 dark:bg-emerald-950/50 dark:text-emerald-300 dark:border-emerald-800/70 text-[11px] font-semibold shrink-0">
                          <Check size={11} strokeWidth={2.5} className="text-emerald-600 dark:text-emerald-400" />
                          <span>Atualizada</span>
                        </span>
                      ) : (
                        <span className="inline-flex items-center gap-1.5 px-2 py-0.5 rounded-md bg-amber-50 text-amber-700 border border-amber-200/90 dark:bg-amber-950/50 dark:text-amber-300 dark:border-amber-800/70 text-[11px] font-semibold shrink-0">
                          <span className="h-1.5 w-1.5 rounded-full bg-amber-500" />
                          <span>Pendente</span>
                        </span>
                      )}
                    </label>
                  );
                })}
                {datasets.length === 0 && (
                  <div className="p-4 text-xs text-slate-600 dark:text-slate-400">
                    PNCP Contratos, Receita Federal QSA, CGU CEIS/CNEP e SIAPE conectados via API oficial.
                  </div>
                )}
              </div>
            </div>
          </>
        )}

        {tab === "acompanhamento" && (
          <div className="p-4 rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 space-y-3">
            <div className="flex items-center justify-between text-xs font-bold text-slate-900 dark:text-white">
              <span className="flex items-center gap-1.5">
                {syncStatus?.running && <Loader2 size={14} className="animate-spin text-slate-700 dark:text-slate-200" />}
                <span>{formatSyncStage(syncStatus?.stage)}</span>
              </span>
              <span className="font-mono tabular-nums">{progressPercentage}%</span>
            </div>
            <div className="h-2.5 w-full rounded-full bg-slate-200 dark:bg-slate-800 overflow-hidden">
              <div
                className="h-full bg-emerald-600 dark:bg-emerald-500 transition-all"
                style={{ width: `${progressPercentage}%` }}
              />
            </div>
            {syncStatus?.error && (
              <div className="p-2.5 rounded border border-red-200 dark:border-red-900/50 bg-red-50 dark:bg-red-950/30 text-xs text-red-700 dark:text-red-300">
                {syncStatus.error}
              </div>
            )}
            {syncStatus?.log && syncStatus.log.length > 0 ? (
              <div className="p-2.5 rounded border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 font-mono text-[11px] space-y-1 max-h-64 overflow-y-auto text-slate-700 dark:text-slate-300">
                {syncStatus.log.slice(-15).map((line, i) => (
                  <div key={i}>{line}</div>
                ))}
              </div>
            ) : (
              <p className="text-[11px] text-slate-500 dark:text-slate-400">
                Os registros de execução aparecerão aqui durante a atualização das bases.
              </p>
            )}
          </div>
        )}

        {tab === "historico" && (
          <div className="border border-slate-200 dark:border-slate-700 rounded-lg overflow-hidden bg-white dark:bg-slate-900">
            {history.length === 0 ? (
              <div className="p-8 text-xs text-slate-500 dark:text-slate-400 flex flex-col items-center justify-center gap-2 text-center">
                <History size={20} className="text-slate-400" />
                <span>Nenhuma atualização registrada até o momento.</span>
              </div>
            ) : (
              <table className="w-full text-left border-collapse text-xs">
                <thead className="bg-slate-50 dark:bg-slate-950 border-b border-slate-200 dark:border-slate-800 text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400">
                  <tr>
                    <th className="py-2.5 px-3">Tipo de atualização</th>
                    <th className="py-2.5 px-3">Data</th>
                    <th className="py-2.5 px-3">Status</th>
                    <th className="py-2.5 px-3 text-right">Registros</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                  {history.map((item) => (
                    <tr key={item.id} className="hover:bg-slate-50 dark:hover:bg-slate-800/50">
                      <td className="py-2.5 px-3 font-bold text-slate-900 dark:text-white">
                        {formatHistoryScopeLabel(item.scope_label)}
                      </td>
                      <td className="py-2.5 px-3 font-mono text-[11px] text-slate-500 dark:text-slate-400 whitespace-nowrap">
                        {formatDatePtBr(item.timestamp)}
                      </td>
                      <td className="py-2.5 px-3">
                        <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-md bg-emerald-50 text-emerald-700 border border-emerald-200/90 dark:bg-emerald-950/50 dark:text-emerald-300 dark:border-emerald-800/70 text-[11px] font-semibold">
                          Concluída
                        </span>
                      </td>
                      <td className="py-2.5 px-3 text-right font-mono font-bold tabular-nums text-slate-900 dark:text-white whitespace-nowrap">
                        {item.records_downloaded.toLocaleString("pt-BR")} reg.
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        )}

        {tab === "opcoes" && (
          <div className="space-y-4">
            <label className="flex items-start gap-2.5 p-3.5 rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 cursor-pointer text-xs">
              <input
                type="checkbox"
                checked={autoReprocess}
                onChange={(e) => setAutoReprocess(e.target.checked)}
                className="mt-0.5 h-4 w-4 accent-slate-800 dark:accent-slate-200 cursor-pointer"
              />
              <div className="space-y-0.5">
                <div className="font-bold text-slate-900 dark:text-white">Reprocessar automaticamente</div>
                <div className="text-[11px] text-slate-600 dark:text-slate-400">
                  Mantém os cruzamentos, indicadores de risco e trilhas de verificação atualizados automaticamente com
                  os novos dados baixados.
                </div>
              </div>
            </label>

            <div className="p-3.5 rounded-lg border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 space-y-2.5">
              <div className="space-y-0.5">
                <h4 className="text-xs font-bold text-slate-900 dark:text-white">
                  Código de verificação dos dados
                </h4>
                <p className="text-[11px] text-slate-600 dark:text-slate-400">
                  Identificador da última verificação de integridade das bases carregadas.
                </p>
              </div>
              <div className="flex flex-wrap items-center justify-between gap-2">
                <code className="flex-1 min-w-0 px-2.5 py-1.5 rounded border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 font-mono text-[11px] text-slate-800 dark:text-slate-200 break-all">
                  {checkpoint}
                </code>
                <Button size="sm" variant="outline" onClick={handleCopyCode}>
                  {copiedCode ? <Check size={12} className="text-emerald-600" /> : <Copy size={12} />}
                  <span>{copiedCode ? "Código copiado" : "Copiar código"}</span>
                </Button>
              </div>
            </div>
          </div>
        )}
      </div>
    </Modal>
  );
}
