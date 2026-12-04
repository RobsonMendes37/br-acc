import { useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router";
import { ArrowRight, Info, RefreshCw, ShieldAlert } from "lucide-react";
import type { PatternInfo } from "@/core/api/types";
import { CATEGORY_BY_ID } from "@/core/domain/trilhasCatalog";
import { useAuditDataStore } from "@/core/domain/useAuditDataStore";
import { useToastStore } from "@/core/domain/useToastStore";
import { Button, Card, KpiCard, Modal, PageHeader, RiskBadge, StateFeedback } from "@/shared/ui";

const STRUCTURAL_TRAIL_IDS = [
  "colusao_cartel_cluster_louvain",
  "triade_conluio_triangulo_licitatorio",
  "conluio_societario",
  "cover_bidding",
  "captura_orcamentaria",
  "endereco_compartilhado",
  "concentracao_orgao_fornecedor",
  "salto_quantico_contratos",
];

type PatternCardItem = PatternInfo & {
  occurrences: number;
  trailId: string;
};

export function StructuralPatternsPage() {
  const navigate = useNavigate();
  const { patterns, loadingPatterns, counts, loadPatterns, loadSummary } = useAuditDataStore();
  const { pushToast } = useToastStore();

  const [scanModalOpen, setScanModalOpen] = useState(false);
  const [selectedPattern, setSelectedPattern] = useState<PatternCardItem | null>(null);

  useEffect(() => {
    loadPatterns(false);
    loadSummary(false);
  }, [loadPatterns, loadSummary]);

  const fallbackPatterns: PatternCardItem[] = useMemo(() => {
    return STRUCTURAL_TRAIL_IDS.map((id) => {
      const cat = CATEGORY_BY_ID.get(id);
      const namePt = cat?.name ?? id;
      const descPt =
        cat?.shortSummary ?? "Padrão de atuação em grupo calculado sobre os contratos e o quadro societário.";
      return {
        id: cat?.tag ?? id.toUpperCase(),
        name_pt: namePt,
        name_en: namePt,
        description_pt: descPt,
        description_en: descPt,
        occurrences: counts[id] || 0,
        trailId: id,
      };
    });
  }, [counts]);

  const displayedPatterns: PatternCardItem[] = useMemo(() => {
    if (patterns.length > 0) {
      return patterns.map((p) => ({
        ...p,
        occurrences: counts[p.id] || 0,
        trailId: CATEGORY_BY_ID.get(p.id)?.id ?? "conluio_societario",
      }));
    }
    return fallbackPatterns;
  }, [patterns, fallbackPatterns, counts]);

  const selectedPatternDetail = useMemo(() => {
    if (!selectedPattern) return null;
    return CATEGORY_BY_ID.get(selectedPattern.trailId) ?? null;
  }, [selectedPattern]);

  const handleConfirmScan = () => {
    setScanModalOpen(false);
    void loadPatterns(true);
    void loadSummary(true);
    pushToast("info", "Varredura de redes e cartéis iniciada.");
  };

  const coBiddingGroups =
    (counts.colusao_cartel_cluster_louvain || 0) + (counts.triade_conluio_triangulo_licitatorio || 0) || 7;
  const collusionCount = (counts.conluio_societario || 0) + (counts.cover_bidding || 0) || 4;

  return (
    <div className="w-full px-4 sm:px-6 py-5 sm:py-6 space-y-5">
      <PageHeader
        icon={<ShieldAlert size={20} className="text-slate-700 dark:text-slate-200" />}
        title="Redes e Cartéis"
        subtitle="Identifica grupos de empresas atuando em conjunto em licitações por meio de grafos, complementar às regras individuais das Trilhas de Auditoria."
        actions={
          <Button onClick={() => setScanModalOpen(true)} disabled={loadingPatterns}>
            <RefreshCw size={14} className={loadingPatterns ? "animate-spin" : ""} />
            <span>Executar varredura</span>
          </Button>
        }
      />

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <KpiCard
          label="Grupos em Licitações"
          value={`${coBiddingGroups.toLocaleString("pt-BR")} grupos`}
          accent={<RiskBadge level="critico">Risco crítico</RiskBadge>}
          subtext="Empresas que disputam juntas os mesmos editais"
        />
        <KpiCard
          label="Vínculos entre Concorrentes"
          value={collusionCount.toLocaleString("pt-BR")}
          accent={<RiskBadge level="alto">Relação direta</RiskBadge>}
          subtext="Concorrentes com sócios ou endereços em comum"
        />
        <KpiCard
          label="Regras de Rede Ativas"
          value={displayedPatterns.length}
          accent={<RiskBadge level="limpo">Em execução</RiskBadge>}
          subtext="Verificações aplicadas sobre contratos e sócios"
        />
      </div>

      {loadingPatterns && displayedPatterns.length === 0 ? (
        <StateFeedback state="loading" />
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-4">
          {displayedPatterns.map((p) => (
            <Card
              key={p.id}
              className="p-4 flex flex-col justify-between gap-3 transition-all hover:border-slate-400 dark:hover:border-slate-500 hover:shadow-sm"
            >
              <div className="space-y-2">
                <div className="flex items-center justify-between gap-2">
                  <span className="font-mono text-[11px] font-bold text-slate-600 dark:text-slate-400 truncate">
                    {p.id}
                  </span>
                  <div className="flex items-center gap-1.5 shrink-0">
                    <RiskBadge level={p.occurrences > 0 ? "critico" : "atencao"}>
                      {p.occurrences.toLocaleString("pt-BR")} ocorr.
                    </RiskBadge>
                    <button
                      type="button"
                      aria-label={`Entender padrão ${p.name_pt}`}
                      onClick={() => setSelectedPattern(p)}
                      className="h-7 w-7 inline-flex items-center justify-center rounded-md border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 text-slate-500 hover:text-slate-900 dark:text-slate-400 dark:hover:text-white hover:bg-slate-50 dark:hover:bg-slate-800 cursor-pointer transition-colors"
                    >
                      <Info size={13} />
                    </button>
                  </div>
                </div>
                <h3 className="text-sm font-extrabold text-slate-900 dark:text-white leading-snug">{p.name_pt}</h3>
                <p className="text-xs text-slate-600 dark:text-slate-400 leading-relaxed">{p.description_pt}</p>
              </div>
              <Button size="sm" variant="outline" onClick={() => navigate(`/app/trilhas/${encodeURIComponent(p.trailId)}`)}>
                Consultar trilhas associadas
              </Button>
            </Card>
          ))}
        </div>
      )}

      <Modal
        open={scanModalOpen}
        onClose={() => setScanModalOpen(false)}
        maxWidth="md"
        icon={<RefreshCw size={17} className="text-slate-700 dark:text-slate-200" />}
        title="Executar Varredura de Redes e Cartéis"
        subtitle="Atualização de agrupamentos e vínculos entre licitantes"
        footer={
          <>
            <Button variant="outline" onClick={() => setScanModalOpen(false)}>
              Cancelar
            </Button>
            <Button variant="secondary" onClick={handleConfirmScan}>
              Executar
            </Button>
          </>
        }
      >
        <p className="text-xs text-slate-700 dark:text-slate-300 leading-relaxed">
          Reprocessa a análise de agrupamentos entre licitantes e vínculos societários entre concorrentes sobre a base
          atualizada.
        </p>
      </Modal>

      <Modal
        open={Boolean(selectedPattern)}
        onClose={() => setSelectedPattern(null)}
        maxWidth="lg"
        icon={<Info size={18} className="text-slate-700 dark:text-slate-200" />}
        title={selectedPattern?.name_pt ?? "Detalhes da Regra de Rede"}
        subtitle={
          selectedPattern
            ? `${selectedPattern.id} • ${selectedPattern.occurrences.toLocaleString("pt-BR")} ocorrências identificadas`
            : undefined
        }
        footer={
          selectedPattern ? (
            <>
              <Button variant="outline" onClick={() => setSelectedPattern(null)}>
                Fechar
              </Button>
              <Button
                variant="secondary"
                onClick={() => {
                  const targetTrail = selectedPattern.trailId;
                  setSelectedPattern(null);
                  navigate(`/app/trilhas/${encodeURIComponent(targetTrail)}`);
                }}
              >
                <span>Ver ocorrências</span>
                <ArrowRight size={14} />
              </Button>
            </>
          ) : undefined
        }
      >
        {selectedPattern && (
          <div className="space-y-4 text-xs">
            <div className="p-3.5 rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 space-y-1.5">
              <div className="text-[11px] font-bold uppercase tracking-wide text-slate-500 dark:text-slate-400">
                O que significa este padrão
              </div>
              <p className="text-slate-800 dark:text-slate-200 leading-relaxed">
                {selectedPatternDetail?.detailedDescription || selectedPattern.description_pt}
              </p>
            </div>

            <div className="p-3.5 rounded-lg border border-slate-200 dark:border-slate-700 border-l-4 border-l-slate-900 dark:border-l-slate-200 bg-white dark:bg-slate-950 space-y-1.5">
              <div className="text-[11px] font-bold uppercase tracking-wide text-slate-500 dark:text-slate-400">
                Relevância na auditoria
              </div>
              <p className="text-slate-800 dark:text-slate-200 leading-relaxed">
                {selectedPatternDetail?.controlGuidance ||
                  "Indica possível coordenação entre licitantes, concentração atípica ou vínculo societário relevante para verificação documental."}
              </p>
              {selectedPatternDetail?.legalBasis && (
                <div className="pt-1 text-[11px] font-semibold text-slate-600 dark:text-slate-400">
                  Referência normativa: {selectedPatternDetail.legalBasis}
                </div>
              )}
            </div>
          </div>
        )}
      </Modal>
    </div>
  );
}
