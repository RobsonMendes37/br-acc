import { useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router";
import { ArrowRight, BookOpen, Compass, Layers, RefreshCw, Scale, Search, Star } from "lucide-react";
import { getFutureTrails } from "@/core/api/endpoints";
import type { FutureTrailItem } from "@/core/api/types";
import { CATEGORIES, MACRO_THEMES } from "@/core/domain/trilhasCatalog";
import { CATEGORY_WEIGHTS } from "@/core/domain/scoreFormula";
import type { AnomalyCategoryConfig } from "@/core/domain/trilhasTypes";
import { useAuditDataStore } from "@/core/domain/useAuditDataStore";
import { useAuditorProfileStore } from "@/core/domain/useAuditorProfileStore";
import { Button, Card, KpiCard, PageHeader, PaginationBar, RiskBadge, StateFeedback } from "@/shared/ui";
import { TrailsDistributionChart } from "@/widgets/charts/TrailsDistributionChart";
import { SnapshotUpdateModal, StudyOverviewModal } from "@/widgets/data-sync/OperationalModals";
import { LegalBasisModal } from "@/widgets/trails/LegalBasisModal";

export function AuditTrailsCatalogPage() {
  const navigate = useNavigate();
  const { counts, loadingSummary, error, loadSummary, recalculateSnapshots } = useAuditDataStore();
  const { favoriteTrailIds, trailViewScope, setTrailViewScope, toggleFavoriteTrail } =
    useAuditorProfileStore();

  const [themeId, setThemeId] = useState("all");
  const [search, setSearch] = useState("");
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(24);
  const [legalTrail, setLegalTrail] = useState<AnomalyCategoryConfig | null>(null);
  const [showMethodology, setShowMethodology] = useState(false);
  const [showRecalc, setShowRecalc] = useState(false);
  const [futureTrails, setFutureTrails] = useState<FutureTrailItem[]>([]);

  useEffect(() => {
    loadSummary(false);
    let active = true;
    getFutureTrails(false)
      .then((res) => {
        if (active && Array.isArray(res?.trilhas)) {
          setFutureTrails(res.trilhas);
        }
      })
      .catch(() => {
        if (active) setFutureTrails([]);
      });
    return () => {
      active = false;
    };
  }, [loadSummary]);

  const totalOccurrences = Object.values(counts).reduce((acc, v) => acc + (v || 0), 0);

  const visibleTrails = useMemo(() => {
    const theme = trailViewScope === "all" ? MACRO_THEMES.find((t) => t.id === themeId) : undefined;
    const q = search.trim().toLowerCase();
    return CATEGORIES.filter((c) => {
      if (trailViewScope === "favorites" && !favoriteTrailIds.includes(c.id)) return false;
      if (theme && theme.id !== "all" && !theme.categories.includes(c.id)) return false;
      if (!q) return true;
      return (
        c.name.toLowerCase().includes(q) ||
        c.tag.toLowerCase().includes(q) ||
        c.legalBasis.toLowerCase().includes(q)
      );
    });
  }, [themeId, search, trailViewScope, favoriteTrailIds]);

  const totalPages = Math.max(1, Math.ceil(visibleTrails.length / pageSize));
  const safePage = Math.min(page, totalPages);
  const paginatedTrails = useMemo(
    () => visibleTrails.slice((safePage - 1) * pageSize, safePage * pageSize),
    [visibleTrails, safePage, pageSize],
  );

  return (
    <div className="w-full px-4 sm:px-6 py-5 sm:py-6 space-y-5">
      <PageHeader
        title="Trilhas de Auditoria"
        subtitle="Regras de verificação baseadas na Lei nº 14.133/2021 e na jurisprudência do TCU."
        actions={
          <>
            <Button variant="outline" size="sm" onClick={() => loadSummary(true)} disabled={loadingSummary}>
              <RefreshCw size={14} className={loadingSummary ? "animate-spin" : ""} />
              <span>Atualizar</span>
            </Button>
            <Button variant="outline" size="sm" onClick={() => setShowMethodology(true)}>
              <BookOpen size={14} />
              <span>Metodologia</span>
            </Button>
            <Button size="sm" onClick={() => setShowRecalc(true)}>
              <RefreshCw size={14} />
              <span>Recalcular Trilhas</span>
            </Button>
          </>
        }
      />

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <KpiCard label="Trilhas Ativas" value={CATEGORIES.length} accent={<RiskBadge level="limpo">Ativas</RiskBadge>} />
        <KpiCard label="Macro-Temas" value={MACRO_THEMES.length - 1} accent={<RiskBadge level="atencao">Normativos</RiskBadge>} />
        <KpiCard
          label="Ocorrências Mapeadas"
          value={totalOccurrences.toLocaleString("pt-BR")}
          accent={<RiskBadge level="alto">PNCP + SIASG</RiskBadge>}
        />
        <KpiCard
          label="Trilhas Exibidas"
          value={visibleTrails.length}
          accent={<RiskBadge level="neutro">Filtro atual</RiskBadge>}
        />
      </div>

      <TrailsDistributionChart counts={counts} />

      <Card className="p-4 space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2 pb-1">
          <div
            role="group"
            aria-label="Alternar catálogo de trilhas"
            className="inline-flex items-center p-0.5 rounded-lg border border-slate-300 dark:border-slate-700 bg-slate-100 dark:bg-slate-800"
          >
            <button
              type="button"
              onClick={() => {
                setTrailViewScope("favorites");
                setPage(1);
              }}
              className={`h-8 px-3 rounded-md text-xs font-bold inline-flex items-center gap-1.5 cursor-pointer transition-colors ${
                trailViewScope === "favorites"
                  ? "bg-white dark:bg-slate-900 text-slate-900 dark:text-white border border-slate-300 shadow-2xs"
                  : "text-slate-600 dark:text-slate-300"
              }`}
            >
              <Star size={13} className="fill-amber-400 text-amber-500" />
              <span>Minhas Favoritas ({favoriteTrailIds.length})</span>
            </button>
            <button
              type="button"
              onClick={() => {
                setTrailViewScope("all");
                setPage(1);
              }}
              className={`h-8 px-3 rounded-md text-xs font-bold inline-flex items-center gap-1.5 cursor-pointer transition-colors ${
                trailViewScope === "all"
                  ? "bg-white dark:bg-slate-900 text-slate-900 dark:text-white border border-slate-300 shadow-2xs"
                  : "text-slate-600 dark:text-slate-300"
              }`}
            >
              <Layers size={13} />
              <span>Catálogo Geral ({CATEGORIES.length} Trilhas)</span>
            </button>
          </div>
          <span className="text-[11px] font-semibold text-slate-500">
            Clique na ★ de qualquer trilha para fixá-la nos seus gráficos favoritos
          </span>
        </div>

        {trailViewScope === "all" && (
          <div role="tablist" aria-label="Macro-temas do catálogo geral" className="flex flex-wrap items-center gap-2">
            {MACRO_THEMES.map((theme) => {
              const active = themeId === theme.id;
              const count =
                theme.id === "all"
                  ? totalOccurrences
                  : theme.categories.reduce((acc, id) => acc + (counts[id] || 0), 0);
              return (
                <button
                  key={theme.id}
                  type="button"
                  role="tab"
                  aria-selected={active}
                  onClick={() => {
                    setThemeId(theme.id);
                    setPage(1);
                  }}
                  className={`h-8 px-3 rounded-md border text-xs font-semibold inline-flex items-center gap-1.5 cursor-pointer transition-colors ${
                    active
                      ? "border-slate-900 bg-slate-900 text-white dark:border-white dark:bg-white dark:text-slate-950"
                      : "border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-slate-700 dark:text-slate-300 hover:bg-slate-50 dark:hover:bg-slate-800"
                  }`}
                >
                  <span>{theme.name}</span>
                  <span
                    className={`font-mono text-[10px] px-1.5 py-0.5 rounded ${
                      active
                        ? "bg-white/15 text-white dark:bg-slate-900/15 dark:text-slate-950"
                        : "bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300"
                    }`}
                  >
                    {count.toLocaleString("pt-BR")}
                  </span>
                </button>
              );
            })}
          </div>
        )}

        <div className="relative flex items-center">
          <Search size={14} className="absolute left-3 text-slate-400" />
          <input
            type="text"
            value={search}
            onChange={(e) => {
              setSearch(e.target.value);
              setPage(1);
            }}
            placeholder="Filtrar trilha por nome, regra ou artigo da Lei nº 14.133/2021..."
            className="w-full h-9 pl-9 pr-3 rounded-md border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-950 text-xs"
          />
        </div>
      </Card>

      {loadingSummary && Object.keys(counts).length === 0 ? (
        <StateFeedback state="loading" />
      ) : error && totalOccurrences === 0 ? (
        <StateFeedback state="error" description={error} onRetry={loadSummary} />
      ) : visibleTrails.length === 0 ? (
        <StateFeedback
          state="empty"
          onClearFilters={() => {
            setThemeId("all");
            setSearch("");
            setPage(1);
          }}
        />
      ) : (
        <div className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
            {paginatedTrails.map((cat, index) => {
              const occ = counts[cat.id] || 0;
              const isFav = favoriteTrailIds.includes(cat.id);
              const ordinal = (safePage - 1) * pageSize + index + 1;
              return (
                <Card
                  key={cat.id}
                  className={`p-4 flex flex-col justify-between gap-3 transition-all hover:border-slate-400 dark:hover:border-slate-500 hover:bg-slate-50/70 dark:hover:bg-slate-800/60 hover:shadow-sm ${
                    isFav ? "ring-1 ring-amber-400/50" : ""
                  }`}
                >
                  <div className="space-y-2">
                    <div className="flex items-center justify-between gap-2">
                      <span className="font-mono text-[11px] font-bold text-slate-500">
                        TRILHA-{String(ordinal).padStart(2, "0")}
                      </span>
                    <div className="flex items-center gap-1.5">
                      <button
                        type="button"
                        onClick={() => toggleFavoriteTrail(cat.id)}
                        aria-label={isFav ? `Remover ${cat.name} dos favoritos` : `Favoritar ${cat.name}`}
                        title={isFav ? "Remover dos favoritos" : "Fixar como favorita"}
                        className="h-7 w-7 rounded-md border border-slate-300 dark:border-slate-700 hover:border-amber-400 bg-slate-50 dark:bg-slate-950 inline-flex items-center justify-center cursor-pointer"
                      >
                        <Star
                          size={13}
                          className={isFav ? "fill-amber-400 text-amber-500" : "text-slate-400"}
                        />
                      </button>
                      <RiskBadge level={occ > 0 ? "critico" : "neutro"}>{cat.tag}</RiskBadge>
                    </div>
                  </div>
                  <h3 className="text-sm font-extrabold text-slate-900 dark:text-white leading-snug">
                    {cat.name}
                  </h3>
                  <p className="text-xs text-slate-600 dark:text-slate-400 leading-relaxed">
                    {cat.shortSummary}
                  </p>
                  <div className="pt-1.5 border-t border-slate-100 dark:border-slate-800 space-y-1 text-[11px]">
                    <div className="font-mono font-semibold text-slate-600 dark:text-slate-300 truncate" title={cat.fullLaw}>
                      {cat.legalBasis}
                    </div>
                    <div
                      className="text-slate-500 dark:text-slate-400 truncate flex items-center gap-1"
                      title={cat.controlGuidance}
                    >
                      <Scale size={11} className="text-amber-600 shrink-0" />
                      <span className="truncate">{cat.controlGuidance}</span>
                    </div>
                  </div>
                </div>

                <div className="pt-3 border-t border-slate-200 dark:border-slate-800 flex flex-wrap items-center justify-between gap-2">
                  <div>
                    <div className="font-mono text-sm font-extrabold tabular-nums">
                      {occ.toLocaleString("pt-BR")}
                    </div>
                    <div className="text-[10px] text-slate-500">+{CATEGORY_WEIGHTS[cat.id] ?? 15} pts no Score</div>
                  </div>
                  <div className="flex items-center gap-1.5">
                    <Button
                      size="sm"
                      variant="outline"
                      aria-label={`Ver lei e acórdão de ${cat.name}`}
                      onClick={() => setLegalTrail(cat)}
                    >
                      <Scale size={12} />
                      <span>Ver Lei</span>
                    </Button>
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={() => navigate(`/app/trilhas/${encodeURIComponent(cat.id)}`)}
                    >
                      <span>Explorar</span>
                      <ArrowRight size={13} />
                    </Button>
                  </div>
                </div>
              </Card>
            );
          })}
        </div>
        <PaginationBar
          page={safePage}
          pageSize={pageSize}
          totalItems={visibleTrails.length}
          onPageChange={setPage}
          onPageSizeChange={(sz) => {
            setPageSize(sz);
            setPage(1);
          }}
          pageSizeOptions={[12, 24, 48, 90]}
          itemLabel="filtros/trilhas"
        />
      </div>
      )}

      <LegalBasisModal
        category={legalTrail}
        occurrencesCount={legalTrail ? counts[legalTrail.id] || 0 : 0}
        weightPoints={legalTrail ? CATEGORY_WEIGHTS[legalTrail.id] ?? 15 : undefined}
        onClose={() => setLegalTrail(null)}
        onExploreTrail={(id) => navigate(`/app/trilhas/${encodeURIComponent(id)}`)}
      />

      {futureTrails.length > 0 && (
        <section className="space-y-3 pt-4 border-t border-slate-200 dark:border-slate-800">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h2 className="text-base font-extrabold flex items-center gap-2 text-slate-900 dark:text-white">
                <Compass size={17} className="text-amber-600" />
                <span>Trilhas Identificadas — Trabalhos Futuros (Padrões Minerados da CGU)</span>
              </h2>
              <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
                Padrões recorrentes comprovados nos relatórios auditados pela CGU que requerem novas ingestões externas e já contam com blueprint Cypher especificado no backend.
              </p>
            </div>
            <RiskBadge level="atencao">{futureTrails.length} Trabalhos Futuros</RiskBadge>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-4">
            {futureTrails.map((ft) => (
              <Card
                key={ft.id}
                className="p-4 flex flex-col justify-between gap-3 border-dashed border-amber-300 dark:border-amber-800/70 bg-amber-50/30 dark:bg-slate-900"
              >
                <div className="space-y-2">
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-mono text-[11px] font-bold text-amber-700 dark:text-amber-400">
                      {ft.codigo}
                    </span>
                    <RiskBadge level="atencao">Trabalhos Futuros</RiskBadge>
                  </div>
                  <h3 className="text-xs font-extrabold text-slate-900 dark:text-white leading-snug">
                    {ft.titulo}
                  </h3>
                  <div className="text-[11px] font-semibold text-amber-800 dark:text-amber-300">
                    Frequência CGU: {ft.prevalencia_cgu_v22}
                  </div>
                  <p className="text-[11px] text-slate-600 dark:text-slate-300 leading-relaxed">
                    {ft.mecanismo_cgu}
                  </p>
                </div>

                <div className="pt-2 border-t border-slate-200 dark:border-slate-800 space-y-1.5 text-[10px]">
                  <div className="font-mono text-slate-600 dark:text-slate-400">
                    <span className="font-bold">Base legal:</span> {ft.fundamentacao_legal}
                  </div>
                  <div className="text-slate-600 dark:text-slate-400">
                    <span className="font-bold">Fontes necessárias:</span> {ft.fontes_necessarias.join("; ")}
                  </div>
                  <div className="text-slate-500 dark:text-slate-400">
                    <span className="font-bold">Limitação atual:</span> {ft.limitacao_atual_bracc}
                  </div>
                </div>
              </Card>
            ))}
          </div>
        </section>
      )}

      <StudyOverviewModal open={showMethodology} onClose={() => setShowMethodology(false)} />
      <SnapshotUpdateModal
        open={showRecalc}
        onClose={() => setShowRecalc(false)}
        onConfirm={recalculateSnapshots}
      />
    </div>
  );
}
