import { useEffect, useRef, useState } from "react";
import { Bell, Building2, ChevronDown, FolderPlus, Network, Printer } from "lucide-react";
import { formatCnpjCpf, formatCurrency } from "@/core/security/lgpdMask";
import { useAuditorProfileStore } from "@/core/domain/useAuditorProfileStore";
import { useToastStore } from "@/core/domain/useToastStore";
import { Button, Card, RiskBadge, type RiskLevel } from "@/shared/ui";

export function CompanyHeader360({
  entityId,
  name,
  document,
  cnae,
  capitalSocial,
  riskLevel,
  riskScore,
  hybridSummary,
  totalRevenue,
  contractCount,
  onOpenGraph,
  onCreateDossier,
  onPrint,
}: {
  entityId: string;
  name: string;
  document: string;
  cnae: string;
  capitalSocial: number;
  riskLevel: RiskLevel;
  riskScore: number;
  hybridSummary?: {
    heuristicScore: number;
    mlScore: number;
    mlCalibrated?: number | null;
    ensembleScore: number;
  } | null;
  totalRevenue: number;
  contractCount: number;
  onOpenGraph: () => void;
  onCreateDossier: () => void;
  onPrint?: () => void;
}) {
  const { addWatchlistAlert } = useAuditorProfileStore();
  const { pushToast } = useToastStore();
  const [monitoring, setMonitoring] = useState(false);
  const [menuOpen, setMenuOpen] = useState(false);
  const menuContainerRef = useRef<HTMLDivElement>(null);
  const normalizedRiskScore = Number.isFinite(riskScore)
    ? Math.max(0, Math.min(100, Math.round(riskScore)))
    : 0;

  useEffect(() => {
    if (!menuOpen) return;
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") setMenuOpen(false);
    };
    const handleMouseDown = (e: MouseEvent) => {
      if (menuContainerRef.current && !menuContainerRef.current.contains(e.target as Node)) {
        setMenuOpen(false);
      }
    };
    window.addEventListener("keydown", handleKeyDown);
    window.addEventListener("mousedown", handleMouseDown);
    return () => {
      window.removeEventListener("keydown", handleKeyDown);
      window.removeEventListener("mousedown", handleMouseDown);
    };
  }, [menuOpen]);

  const toggleMonitor = () => {
    if (!monitoring) {
      addWatchlistAlert({
        entityName: name,
        document: formatCnpjCpf(document || entityId),
        severity: riskLevel === "critico" ? "critico" : "alto",
        summary: `Monitoramento contínuo ativado para ${name} (Score ${normalizedRiskScore}/100).`,
        sourceLabel: "Watchlist iniciada via Perfil da Empresa",
        entityId,
      });
      pushToast("success", `${name} adicionada ao monitoramento Watchlist.`);
    }
    setMonitoring((v) => !v);
  };

  return (
    <Card className="p-5 space-y-4">
      <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
        <div className="space-y-1.5 min-w-0">
          <div className="flex flex-wrap items-center gap-2">
            <span className="font-mono text-xs font-bold text-slate-600 dark:text-slate-300">
              {formatCnpjCpf(document || entityId)}
            </span>
            <RiskBadge level="limpo">ATIVA (Receita)</RiskBadge>
            <RiskBadge level={riskLevel}>Risco {normalizedRiskScore}/100</RiskBadge>
            {hybridSummary && <RiskBadge level="neutro">Híbrido: v3 + L2-LogReg</RiskBadge>}
          </div>
          <h1 className="text-xl sm:text-2xl font-extrabold text-slate-900 dark:text-white tracking-tight flex items-center gap-2">
            <Building2 size={20} className="text-slate-700 dark:text-slate-200 shrink-0" />
            <span className="truncate">{name}</span>
          </h1>
          <p className="text-xs text-slate-600 dark:text-slate-400">
            CNAE: {cnae} • Capital Social:{" "}
            <span className="font-mono font-bold text-slate-800 dark:text-slate-200">
              {formatCurrency(capitalSocial)}
            </span>
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2 shrink-0 no-print">
          <div ref={menuContainerRef} className="relative">
            <Button
              variant="outline"
              size="sm"
              aria-haspopup="menu"
              aria-expanded={menuOpen}
              onClick={() => setMenuOpen((prev) => !prev)}
            >
              <span>Ações</span>
              <ChevronDown
                size={13}
                className={`text-slate-600 dark:text-slate-300 transition-transform ${menuOpen ? "rotate-180" : ""}`}
              />
            </Button>

            {menuOpen && (
              <div
                role="menu"
                aria-label="Ações da empresa"
                className="absolute right-0 mt-1.5 w-72 rounded-xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 shadow-lg ring-1 ring-slate-900/5 p-1.5 z-40 space-y-0.5"
              >
                <button
                  type="button"
                  role="menuitem"
                  onClick={() => {
                    setMenuOpen(false);
                    onOpenGraph();
                  }}
                  className="w-full text-left px-2.5 py-2 rounded-lg hover:bg-slate-100 dark:hover:bg-slate-800 focus-visible:bg-slate-100 dark:focus-visible:bg-slate-800 outline-none flex items-start gap-2.5 cursor-pointer transition-colors"
                >
                  <Network size={15} className="mt-0.5 text-slate-700 dark:text-slate-200 shrink-0" />
                  <span className="min-w-0">
                    <span className="block text-xs font-bold text-slate-900 dark:text-white">
                      Ver no Grafo 2D
                    </span>
                    <span className="block text-[11px] text-slate-500 dark:text-slate-400">
                      Explorar conexões societárias
                    </span>
                  </span>
                </button>

                <button
                  type="button"
                  role="menuitem"
                  onClick={() => {
                    setMenuOpen(false);
                    toggleMonitor();
                  }}
                  className="w-full text-left px-2.5 py-2 rounded-lg hover:bg-slate-100 dark:hover:bg-slate-800 focus-visible:bg-slate-100 dark:focus-visible:bg-slate-800 outline-none flex items-start gap-2.5 cursor-pointer transition-colors"
                >
                  <Bell size={15} className="mt-0.5 text-slate-700 dark:text-slate-200 shrink-0" />
                  <span className="min-w-0">
                    <span className="block text-xs font-bold text-slate-900 dark:text-white">
                      {monitoring ? "Parar monitoramento" : "Monitorar empresa"}
                    </span>
                    <span className="block text-[11px] text-slate-500 dark:text-slate-400">
                      Alertas automáticos de aditivos e CGU
                    </span>
                  </span>
                </button>

                {onPrint && (
                  <button
                    type="button"
                    role="menuitem"
                    onClick={() => {
                      setMenuOpen(false);
                      onPrint();
                    }}
                    className="w-full text-left px-2.5 py-2 rounded-lg hover:bg-slate-100 dark:hover:bg-slate-800 focus-visible:bg-slate-100 dark:focus-visible:bg-slate-800 outline-none flex items-start gap-2.5 cursor-pointer transition-colors"
                  >
                    <Printer size={15} className="mt-0.5 text-slate-700 dark:text-slate-200 shrink-0" />
                    <span className="min-w-0">
                      <span className="block text-xs font-bold text-slate-900 dark:text-white">
                        Imprimir / PDF
                      </span>
                      <span className="block text-[11px] text-slate-500 dark:text-slate-400">
                        Exportar dossiê consolidado
                      </span>
                    </span>
                  </button>
                )}
              </div>
            )}
          </div>

          <Button size="sm" onClick={onCreateDossier}>
            <FolderPlus size={13} />
            <span>+ Criar Dossiê</span>
          </Button>
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 pt-3 border-t border-slate-200 dark:border-slate-800">
        <div>
          <span className="text-[10px] font-bold uppercase text-slate-500 block">Receita Contratada</span>
          <span className="font-mono text-base font-extrabold text-slate-900 dark:text-white">
            {formatCurrency(totalRevenue)}
          </span>
        </div>
        <div>
          <span className="text-[10px] font-bold uppercase text-slate-500 block">Contratos Mapeados</span>
          <span className="font-mono text-base font-extrabold text-slate-900 dark:text-white">{contractCount}</span>
        </div>
        <div>
          <span className="text-[10px] font-bold uppercase text-slate-500 block">
            {hybridSummary ? "Score Híbrido (Ensemble)" : "Índice de Risco"}
          </span>
          <span className="font-mono text-base font-extrabold text-slate-900 dark:text-white">{normalizedRiskScore}/100</span>
          {hybridSummary && (
            <span className="block font-mono text-[11px] text-slate-500 dark:text-slate-400">
              v3 {Math.round(hybridSummary.heuristicScore)} · ML {Math.round(hybridSummary.mlScore)} (50/50)
              {hybridSummary.mlCalibrated != null ? ` · Elkan ${hybridSummary.mlCalibrated.toFixed(1)}%` : ""}
            </span>
          )}
        </div>
      </div>
    </Card>
  );
}
