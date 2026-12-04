import { useMemo, useState } from "react";
import { useNavigate } from "react-router";
import { Bell, Plus, Search, Trash2, X } from "lucide-react";
import { useAuditorProfileStore, type WatchlistAlertItem } from "@/core/domain/useAuditorProfileStore";
import { useToastStore } from "@/core/domain/useToastStore";
import { formatCnpjCpf } from "@/core/security/lgpdMask";
import {
  Button,
  Card,
  FilterModal,
  FilterModalTrigger,
  Modal,
  PageHeader,
  PaginationBar,
  RiskBadge,
  SafeConfirmModal,
  StateFeedback,
} from "@/shared/ui";

type AlertSeverity = WatchlistAlertItem["severity"];

const SEVERITY_OPTIONS: Array<{ value: AlertSeverity; label: string }> = [
  { value: "critico", label: "Crítico" },
  { value: "alto", label: "Alto" },
  { value: "medio", label: "Médio" },
];

export function WatchlistAlertsPage() {
  const navigate = useNavigate();
  const { watchlist, addWatchlistAlert, removeWatchlistAlert } = useAuditorProfileStore();
  const { pushToast } = useToastStore();

  const [search, setSearch] = useState("");
  const [severityFilter, setSeverityFilter] = useState<AlertSeverity[]>([]);
  const [draftSeverity, setDraftSeverity] = useState<AlertSeverity[]>([]);
  const [filtersOpen, setFiltersOpen] = useState(false);

  const [addOpen, setAddOpen] = useState(false);
  const [name, setName] = useState("");
  const [doc, setDoc] = useState("");
  const [severity, setSeverity] = useState<AlertSeverity>("alto");
  const [summary, setSummary] = useState("");
  const [formError, setFormError] = useState<string | null>(null);

  const [pendingId, setPendingId] = useState<string | null>(null);
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(10);

  const filteredWatchlist = useMemo(() => {
    const q = search.trim().toLowerCase();
    return watchlist.filter((item) => {
      if (severityFilter.length > 0 && !severityFilter.includes(item.severity)) return false;
      if (!q) return true;
      return (
        item.entityName.toLowerCase().includes(q) ||
        item.document.toLowerCase().includes(q) ||
        item.summary.toLowerCase().includes(q) ||
        item.sourceLabel.toLowerCase().includes(q)
      );
    });
  }, [watchlist, search, severityFilter]);

  const totalPages = Math.max(1, Math.ceil(filteredWatchlist.length / pageSize));
  const safePage = Math.min(page, totalPages);
  const paginatedWatchlist = useMemo(
    () => filteredWatchlist.slice((safePage - 1) * pageSize, safePage * pageSize),
    [filteredWatchlist, safePage, pageSize],
  );

  const hasActiveFilters = Boolean(search.trim()) || severityFilter.length > 0;

  const clearAllFilters = () => {
    setSearch("");
    setSeverityFilter([]);
    setDraftSeverity([]);
    setPage(1);
  };

  const openFiltersModal = () => {
    setDraftSeverity(severityFilter);
    setFiltersOpen(true);
  };

  const toggleDraftSeverity = (value: AlertSeverity) => {
    setDraftSeverity((prev) => (prev.includes(value) ? prev.filter((s) => s !== value) : [...prev, value]));
  };

  const openAddModal = () => {
    setFormError(null);
    setAddOpen(true);
  };

  const closeAddModal = () => {
    setFormError(null);
    setAddOpen(false);
  };

  const submitAdd = () => {
    if (!name.trim()) {
      setFormError("Informe a razão social ou o órgão a ser monitorado.");
      return;
    }
    addWatchlistAlert({
      entityName: name.trim(),
      document: doc.trim() || "CNPJ sob monitoramento",
      severity,
      summary: summary.trim() || "Monitoramento automático de novos aditivos, empenhos e apontamentos CGU.",
      sourceLabel: "Cadastro manual no painel de alertas",
    });
    setName("");
    setDoc("");
    setSeverity("alto");
    setSummary("");
    setFormError(null);
    setPage(1);
    setAddOpen(false);
    pushToast("success", "Alvo adicionado ao monitoramento contínuo.");
  };

  return (
    <div className="w-full px-4 sm:px-6 py-5 sm:py-6 space-y-5">
      <PageHeader
        icon={<Bell size={19} className="text-slate-700 dark:text-slate-200" />}
        title="Alertas"
        subtitle="Acompanhe novas movimentações contratuais, aditivos e apontamentos das empresas monitoradas."
        actions={
          <Button onClick={openAddModal}>
            <Plus size={14} />
            <span>Adicionar monitoramento</span>
          </Button>
        }
      />

      <Card className="p-4">
        <div className="flex flex-wrap items-center gap-2.5">
          <div className="relative flex-1 min-w-[220px] flex items-center">
            <Search size={14} className="absolute left-3 text-slate-400" />
            <input
              value={search}
              onChange={(e) => {
                setSearch(e.target.value);
                setPage(1);
              }}
              placeholder="Buscar por razão social, CNPJ ou regra de monitoramento..."
              className="w-full h-9 pl-9 pr-3 rounded-md border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-950 text-xs text-slate-900 dark:text-slate-100"
            />
          </div>

          <div className="flex items-center gap-2 shrink-0">
            {hasActiveFilters && (
              <Button variant="ghost" size="sm" onClick={clearAllFilters}>
                <X size={13} />
                <span>Limpar filtros</span>
              </Button>
            )}
            <FilterModalTrigger activeCount={severityFilter.length} onClick={openFiltersModal} />
          </div>
        </div>
      </Card>

      {filteredWatchlist.length === 0 ? (
        watchlist.length === 0 ? (
          <StateFeedback
            state="empty"
            title="Nenhum monitoramento cadastrado"
            description="Adicione uma empresa ou órgão para receber avisos sobre novas movimentações contratuais."
          />
        ) : (
          <StateFeedback state="empty" onClearFilters={clearAllFilters} />
        )
      ) : (
        <div className="space-y-3">
          {paginatedWatchlist.map((item) => (
            <Card
              key={item.id}
              className="p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3 transition-all hover:border-slate-400 dark:hover:border-slate-500 hover:shadow-sm"
            >
              <div className="space-y-1">
                <div className="flex flex-wrap items-center gap-2">
                  <RiskBadge level={item.severity}>{item.timestampLabel}</RiskBadge>
                  <span className="font-mono text-xs text-slate-600 dark:text-slate-400">
                    {formatCnpjCpf(item.document)}
                  </span>
                </div>
                <h3 className="text-sm font-extrabold text-slate-900 dark:text-white">{item.entityName}</h3>
                <p className="text-xs text-slate-700 dark:text-slate-300">{item.summary}</p>
                <div className="text-[11px] text-slate-500 dark:text-slate-400">{item.sourceLabel}</div>
              </div>
              <div className="flex items-center gap-2 shrink-0">
                <Button
                  size="sm"
                  variant="outline"
                  onClick={() => navigate(`/app/empresa/${encodeURIComponent(item.entityId ?? item.document)}`)}
                >
                  Inspecionar agora →
                </Button>
                <Button size="sm" variant="ghost" onClick={() => setPendingId(item.id)} aria-label="Remover alerta">
                  <Trash2 size={14} className="text-red-600 dark:text-red-400" />
                </Button>
              </div>
            </Card>
          ))}
          <PaginationBar
            page={safePage}
            pageSize={pageSize}
            totalItems={filteredWatchlist.length}
            onPageChange={setPage}
            onPageSizeChange={(sz) => {
              setPageSize(sz);
              setPage(1);
            }}
            pageSizeOptions={[10, 25, 50]}
            itemLabel="alertas"
          />
        </div>
      )}

      <FilterModal
        open={filtersOpen}
        onClose={() => setFiltersOpen(false)}
        title="Filtrar Alertas"
        subtitle="Selecione os níveis de gravidade que deseja visualizar."
        activeCount={draftSeverity.length}
        onClear={() => {
          setDraftSeverity([]);
          setSeverityFilter([]);
          setPage(1);
        }}
        onApply={() => {
          setSeverityFilter(draftSeverity);
          setPage(1);
        }}
      >
        <div className="space-y-2">
          <div className="font-bold text-slate-900 dark:text-white">Gravidade</div>
          <div className="space-y-2">
            {SEVERITY_OPTIONS.map((opt) => {
              const checked = draftSeverity.includes(opt.value);
              return (
                <label
                  key={opt.value}
                  className="flex items-center gap-2.5 p-2.5 rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50/70 dark:bg-slate-950/60 cursor-pointer hover:bg-slate-100/80 dark:hover:bg-slate-800/60"
                >
                  <input
                    type="checkbox"
                    checked={checked}
                    onChange={() => toggleDraftSeverity(opt.value)}
                    className="h-4 w-4 rounded border-slate-300 text-slate-900 focus:ring-slate-500"
                  />
                  <span className="font-semibold text-slate-800 dark:text-slate-200">{opt.label}</span>
                </label>
              );
            })}
          </div>
        </div>
      </FilterModal>

      <Modal
        open={addOpen}
        onClose={closeAddModal}
        maxWidth="lg"
        icon={<Bell size={18} className="text-slate-700 dark:text-slate-200" />}
        title="Adicionar Monitoramento"
        subtitle="Cadastre uma empresa ou órgão para acompanhar movimentações contratuais."
        footer={
          <>
            <Button variant="outline" onClick={closeAddModal}>
              Cancelar
            </Button>
            <Button variant="secondary" onClick={submitAdd}>
              Adicionar monitoramento
            </Button>
          </>
        }
      >
        <form
          onSubmit={(e) => {
            e.preventDefault();
            submitAdd();
          }}
          className="space-y-4 text-xs"
        >
          <label className="block space-y-1.5">
            <span className="font-bold text-slate-800 dark:text-slate-200">Razão social ou órgão</span>
            <input
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder="Ex.: Construtora Alpha Ltda"
              className="w-full h-9 px-3 rounded-md border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-950 text-slate-900 dark:text-slate-100"
            />
          </label>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <label className="block space-y-1.5">
              <span className="font-bold text-slate-800 dark:text-slate-200">CNPJ ou CPF</span>
              <input
                value={doc}
                onChange={(e) => setDoc(e.target.value)}
                placeholder="00.000.000/0001-00"
                className="w-full h-9 px-3 rounded-md border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-950 font-mono text-slate-900 dark:text-slate-100"
              />
            </label>

            <label className="block space-y-1.5">
              <span className="font-bold text-slate-800 dark:text-slate-200">Gravidade</span>
              <select
                value={severity}
                onChange={(e) => setSeverity(e.target.value as AlertSeverity)}
                className="w-full h-9 px-3 rounded-md border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-950 font-semibold text-slate-900 dark:text-slate-100"
              >
                <option value="critico">Crítico</option>
                <option value="alto">Alto</option>
                <option value="medio">Médio</option>
              </select>
            </label>
          </div>

          <label className="block space-y-1.5">
            <span className="font-bold text-slate-800 dark:text-slate-200">Regra de monitoramento</span>
            <textarea
              rows={3}
              value={summary}
              onChange={(e) => setSummary(e.target.value)}
              placeholder="Ex.: Alertar quando houver novos aditivos acima de 25% ou sanções CGU."
              className="w-full p-2.5 rounded-md border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-950 text-slate-900 dark:text-slate-100"
            />
          </label>

          {formError && (
            <div
              role="alert"
              className="p-2.5 rounded-md border border-red-200 dark:border-red-800 bg-red-50 dark:bg-red-950/50 text-red-700 dark:text-red-300 font-semibold"
            >
              {formError}
            </div>
          )}
        </form>
      </Modal>

      <SafeConfirmModal
        open={Boolean(pendingId)}
        onClose={() => setPendingId(null)}
        onConfirm={() => {
          if (pendingId) {
            removeWatchlistAlert(pendingId);
            pushToast("info", "Entidade removida do monitoramento.");
          }
          setPendingId(null);
        }}
        title="Remover Entidade do Monitoramento"
        description="Deseja parar de acompanhar esta entidade no radar automático da Watchlist?"
      />
    </div>
  );
}
