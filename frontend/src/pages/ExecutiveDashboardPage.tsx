import { useEffect } from "react";
import { useNavigate } from "react-router";
import { ArrowRight, Bell, Building2, FileText, FolderKanban, SlidersHorizontal } from "lucide-react";
import { formatCurrency } from "@/core/security/lgpdMask";
import { useAuditDataStore } from "@/core/domain/useAuditDataStore";
import { AUDITOR_PROFILES, useAuditorProfileStore } from "@/core/domain/useAuditorProfileStore";
import { Button, Card, KpiCard, RiskBadge, mapRiskLabel } from "@/shared/ui";
import { TrailsDistributionChart } from "@/widgets/charts/TrailsDistributionChart";

export function ExecutiveDashboardPage() {
  const navigate = useNavigate();
  const { counts, vendors, vendorsTotal, contracts, contractsTotal, contractsSummary, cases, loadSummary, loadDashboards, loadCases } =
    useAuditDataStore();
  const { profileId, watchlist } = useAuditorProfileStore();
  const profile = AUDITOR_PROFILES[profileId];

  useEffect(() => {
    loadSummary(false);
    loadDashboards(false);
    loadCases(false);
  }, [loadSummary, loadDashboards, loadCases]);

  const mappedVendors = vendorsTotal || vendors.length;
  const mappedContracts = contractsTotal || contracts.length;
  const agencySigla = profile.id === "marcelo-tcu" ? "TCU" : profile.id === "carla-cgu" ? "CGU" : "MPF";
  const totalOccurrences = Object.values(counts).reduce((sum, v) => sum + (v || 0), 0);
  const volumeUnderAnalysis =
    cases.reduce((acc, c) => acc + (c.valor_sob_risco || 0), 0) ||
    contractsSummary?.totalValueUnderRisk ||
    contracts.reduce((acc, c) => acc + (c.valorContrato || 0), 0);

  return (
    <div className="w-full px-4 sm:px-6 py-5 sm:py-6 space-y-6">
      <div className="rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 p-5 flex flex-col md:flex-row md:items-center justify-between gap-4 shadow-2xs">
        <div className="space-y-1">
          <div className="text-[11px] font-bold uppercase tracking-wider text-sky-700 dark:text-sky-400">
            Perfil ativo: {profile.shortName} · {agencySigla}
          </div>
          <h1 className="text-xl sm:text-2xl font-extrabold text-slate-900 dark:text-white tracking-tight">
            Painel Inicial
          </h1>
          <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-400">
            {profile.focusDescription}
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2 shrink-0">
          <Button variant="outline" onClick={() => navigate("/app/fornecedores")}>
            <Building2 size={14} />
            <span>Fornecedores</span>
          </Button>
          <Button variant="outline" onClick={() => navigate("/app/editais")}>
            <FileText size={14} />
            <span>Editais e Contratos</span>
          </Button>
          <Button onClick={() => navigate("/app/trilhas")}>
            <SlidersHorizontal size={14} />
            <span>Trilhas de Auditoria</span>
          </Button>
        </div>
      </div>

      <section aria-label="Acesso direto às visões principais" className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <button
          type="button"
          onClick={() => navigate("/app/fornecedores")}
          className="text-left rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 hover:border-slate-400 dark:hover:border-slate-500 hover:bg-slate-50/70 dark:hover:bg-slate-800/60 p-4 transition-colors shadow-2xs cursor-pointer flex items-start justify-between gap-3"
        >
          <div className="space-y-1">
            <div className="flex items-center gap-2 text-xs font-extrabold text-slate-900 dark:text-white">
              <Building2 size={15} className="text-sky-600" />
              <span>Fornecedores Auditados</span>
            </div>
            <p className="text-[11px] text-slate-600 dark:text-slate-400 leading-relaxed">
              Empresas com pelo menos 1 irregularidade identificada, ranqueadas por score, sanções CEIS/CNEP, captura orçamentária e conluio.
            </p>
            <div className="font-mono text-[11px] font-bold text-sky-700 dark:text-sky-400 pt-1">
              {mappedVendors > 0 ? `${mappedVendors.toLocaleString("pt-BR")} empresas mapeadas →` : "Explorar fornecedores →"}
            </div>
          </div>
          <ArrowRight size={15} className="text-slate-400 shrink-0 mt-0.5" />
        </button>

        <button
          type="button"
          onClick={() => navigate("/app/editais")}
          className="text-left rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 hover:border-slate-400 dark:hover:border-slate-500 hover:bg-slate-50/70 dark:hover:bg-slate-800/60 p-4 transition-colors shadow-2xs cursor-pointer flex items-start justify-between gap-3"
        >
          <div className="space-y-1">
            <div className="flex items-center gap-2 text-xs font-extrabold text-slate-900 dark:text-white">
              <FileText size={15} className="text-sky-600" />
              <span>Editais e Contratos</span>
            </div>
            <p className="text-[11px] text-slate-600 dark:text-slate-400 leading-relaxed">
              Editais e contratos com pelo menos 1 irregularidade identificada (PNCP, Compras.gov.br e Transparência).
            </p>
            <div className="font-mono text-[11px] font-bold text-sky-700 dark:text-sky-400 pt-1">
              {mappedContracts > 0 ? `${mappedContracts.toLocaleString("pt-BR")} contratos/editais →` : "Explorar editais e contratos →"}
            </div>
          </div>
          <ArrowRight size={15} className="text-slate-400 shrink-0 mt-0.5" />
        </button>

        <button
          type="button"
          onClick={() => navigate("/app/trilhas")}
          className="text-left rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 hover:border-slate-400 dark:hover:border-slate-500 hover:bg-slate-50/70 dark:hover:bg-slate-800/60 p-4 transition-colors shadow-2xs cursor-pointer flex items-start justify-between gap-3"
        >
          <div className="space-y-1">
            <div className="flex items-center gap-2 text-xs font-extrabold text-slate-900 dark:text-white">
              <SlidersHorizontal size={15} className="text-sky-600" />
              <span>Trilhas de Auditoria</span>
            </div>
            <p className="text-[11px] text-slate-600 dark:text-slate-400 leading-relaxed">
              Catálogo normativo baseado na Lei nº 14.133/2021 para consulta de ocorrências.
            </p>
            <div className="font-mono text-[11px] font-bold text-sky-700 dark:text-sky-400 pt-1">
              {totalOccurrences.toLocaleString("pt-BR")} achados mapeados →
            </div>
          </div>
          <ArrowRight size={15} className="text-slate-400 shrink-0 mt-0.5" />
        </button>
      </section>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <KpiCard
          label="Investigações"
          value={cases.length}
          accent={<RiskBadge level="atencao">Ativas</RiskBadge>}
          subtext="Processos em andamento"
        />
        <KpiCard
          label="Volume sob Análise"
          value={formatCurrency(volumeUnderAnalysis)}
          accent={<RiskBadge level="alto">Material</RiskBadge>}
          subtext="Soma de contratos priorizados"
        />
        <KpiCard
          label="Alertas"
          value={watchlist.length}
          accent={<RiskBadge level="critico">Urgente</RiskBadge>}
          subtext="Monitoramento contínuo de entidades"
        />
        <KpiCard
          label="Ocorrências Mapeadas"
          value={totalOccurrences.toLocaleString("pt-BR")}
          accent={<RiskBadge level="limpo">Base ativa</RiskBadge>}
          subtext="Apontamentos ativos na base"
        />
      </div>

      <TrailsDistributionChart counts={counts} compact />

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
        <Card className="lg:col-span-7 p-5 space-y-4">
          <div className="flex items-center justify-between border-b border-slate-200 dark:border-slate-800 pb-3">
            <h2 className="text-sm font-extrabold flex items-center gap-2">
              <FolderKanban size={16} className="text-sky-600" />
              <span>Investigações Recentes</span>
            </h2>
            <Button variant="ghost" size="sm" onClick={() => navigate("/app/investigations")}>
              <span>Ver investigações</span>
              <ArrowRight size={13} />
            </Button>
          </div>

          {cases.length === 0 ? (
            <p className="text-xs text-slate-600 dark:text-slate-400 py-4">
              Nenhuma investigação cadastrada nesta sessão. Selecione um achado em Trilhas de Auditoria para iniciar.
            </p>
          ) : (
            <div className="divide-y divide-slate-200 dark:divide-slate-800">
              {cases.slice(0, 5).map((c) => (
                <div key={c.id} className="py-3 flex items-center justify-between gap-3 text-xs">
                  <div className="min-w-0">
                    <div className="font-bold text-slate-900 dark:text-white truncate">{c.target_name}</div>
                    <div className="font-mono text-[11px] text-slate-500">
                      {c.target_id} • {formatCurrency(c.valor_sob_risco)}
                    </div>
                  </div>
                  <RiskBadge level={mapRiskLabel(c.score_risco)}>{c.status}</RiskBadge>
                </div>
              ))}
            </div>
          )}
        </Card>

        <Card className="lg:col-span-5 p-5 space-y-4">
          <div className="flex items-center justify-between border-b border-slate-200 dark:border-slate-800 pb-3">
            <h2 className="text-sm font-extrabold flex items-center gap-2">
              <Bell size={16} className="text-amber-600" />
              <span>Alertas</span>
            </h2>
            <Button variant="ghost" size="sm" onClick={() => navigate("/app/alertas")}>
              <span>Gerenciar</span>
              <ArrowRight size={13} />
            </Button>
          </div>

          <div className="space-y-3">
            {watchlist.map((alert) => (
              <div
                key={alert.id}
                className="p-3 rounded-md border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 space-y-1.5"
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="text-[10px] font-mono text-slate-500">{alert.timestampLabel}</span>
                  <RiskBadge level={alert.severity}>{alert.severity.toUpperCase()}</RiskBadge>
                </div>
                <div className="text-xs font-extrabold text-slate-900 dark:text-white">
                  {alert.entityName}
                </div>
                <p className="text-[11px] text-slate-600 dark:text-slate-400">{alert.summary}</p>
                <button
                  type="button"
                  onClick={() => navigate(`/app/empresa/${encodeURIComponent(alert.entityId ?? alert.document)}`)}
                  className="text-[11px] font-bold text-sky-700 hover:underline cursor-pointer"
                >
                  Ver Perfil da Empresa →
                </button>
              </div>
            ))}
          </div>
        </Card>
      </div>
    </div>
  );
}
