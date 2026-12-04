import { useState } from "react";
import { AlertTriangle, ArrowRight, Check, Code2, Copy, ExternalLink, Scale, ShieldCheck } from "lucide-react";
import type { AnomalyCategoryConfig } from "@/core/domain/trilhasTypes";
import { Button, Modal } from "@/shared/ui";

export interface LegalBasisModalProps {
  category: AnomalyCategoryConfig | null;
  occurrencesCount?: number;
  weightPoints?: number;
  entityContext?: {
    label: string;
    highlightText?: string;
    count?: number;
  };
  onClose: () => void;
  onExploreTrail?: (categoryId: string) => void;
}

/**
 * Modal de fundamentação jurídica integral de cada uma das 90 trilhas:
 * dispositivo legal (Lei 14.133/2021 / 8.666/93), Acórdãos e Súmulas do TCU,
 * critério em grafo Neo4j e ementa pericial copiável.
 */
export function LegalBasisModal({
  category,
  occurrencesCount,
  weightPoints,
  entityContext,
  onClose,
  onExploreTrail,
}: LegalBasisModalProps) {
  const [copiedEmenta, setCopiedEmenta] = useState(false);
  const [copiedCypher, setCopiedCypher] = useState(false);
  const [showCypher, setShowCypher] = useState(false);

  if (!category) {
    return (
      <Modal open={false} onClose={onClose} title="Fundamentação Legal">
        {null}
      </Modal>
    );
  }

  const subtitleParts = [category.tag, category.legalBasis];
  if (typeof weightPoints === "number") subtitleParts.push(`Peso no Score: +${weightPoints} pts`);
  if (typeof occurrencesCount === "number" && occurrencesCount > 0) {
    subtitleParts.push(`${occurrencesCount.toLocaleString("pt-BR")} ocorrências mapeadas`);
  }

  const handleCopyEmenta = () => {
    const sourcesBlock =
      category.legalSources && category.legalSources.length > 0
        ? [
            "Fontes Oficiais Verificadas:",
            ...category.legalSources.map((src) => `- ${src.label}: ${src.url}`),
          ]
        : [];
    const text = [
      "[BR-ACC AUDIT • PARECER PERICIAL • SUBSÍDIO À AUDITORIA]",
      `Tipologia Investigada: ${category.name} (${category.tag})`,
      "Natureza: Triagem algorítmica preventiva de potenciais indícios de inconformidade.",
      `Marco Normativo: ${category.fullLaw}`,
      `Delimitação do Indício: ${category.detailedDescription}`,
      `Jurisprudência & Precedentes (TCU/STF): ${category.controlGuidance}`,
      ...sourcesBlock,
      "*Nota Técnica: O presente apontamento constitui indício preliminar para direcionamento de fiscalização humana, respeitando o princípio constitucional da presunção de inocência.",
    ].join("\n");
    navigator.clipboard?.writeText(text);
    setCopiedEmenta(true);
    setTimeout(() => setCopiedEmenta(false), 2000);
  };

  const handleCopyCypher = () => {
    navigator.clipboard?.writeText(category.graphCriterion);
    setCopiedCypher(true);
    setTimeout(() => setCopiedCypher(false), 2000);
  };

  return (
    <Modal
      open={Boolean(category)}
      onClose={onClose}
      maxWidth="xl"
      icon={<Scale size={18} className="text-slate-800 dark:text-slate-100" />}
      title={category.name}
      subtitle={subtitleParts.join(" • ")}
      footer={
        <div className="w-full flex flex-wrap items-center justify-between gap-2">
          <div className="hidden sm:flex items-center gap-1.5 text-[11px] text-slate-500">
            <ShieldCheck size={14} className="text-emerald-600 dark:text-emerald-400 shrink-0" />
            <span>Lei nº 14.133/2021, Lei nº 8.666/1993 e Súmulas TCU</span>
          </div>
          <div className="flex flex-wrap items-center gap-2 ml-auto">
            <Button variant="outline" onClick={handleCopyEmenta}>
              {copiedEmenta ? <Check size={13} className="text-emerald-600" /> : <Copy size={13} />}
              <span>{copiedEmenta ? "Ementa Copiada!" : "Copiar Ementa Pericial"}</span>
            </Button>
            <Button variant="outline" onClick={onClose}>
              Fechar
            </Button>
            {onExploreTrail && (
              <Button
                onClick={() => {
                  const id = category.id;
                  onClose();
                  onExploreTrail(id);
                }}
              >
                <span>Explorar ocorrências</span>
                <ArrowRight size={13} />
              </Button>
            )}
          </div>
        </div>
      }
    >
      <div className="space-y-4 text-xs">
        {entityContext && entityContext.label && (
          <div className="p-3.5 rounded-lg border border-slate-200 dark:border-slate-700 border-l-4 border-l-slate-900 dark:border-l-slate-200 bg-slate-50 dark:bg-slate-950 space-y-1">
            <div className="font-bold text-slate-900 dark:text-white">
              Evidência em {entityContext.label}
              {typeof entityContext.count === "number" ? ` (${entityContext.count} ocorr.)` : ""}
            </div>
            <p className="font-mono text-[11px] text-slate-700 dark:text-slate-300">
              {entityContext.highlightText || category.shortSummary}
            </p>
          </div>
        )}

        <div className="p-4 rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50/80 dark:bg-slate-950 space-y-2">
          <div className="flex items-center justify-between gap-2">
            <span className="text-[11px] font-bold uppercase tracking-wider text-slate-900 dark:text-white">
              1. Finalidade do Filtro & Delimitação do Indício
            </span>
            <span className="px-2 py-0.5 rounded bg-slate-200/80 dark:bg-slate-800 text-[10px] font-bold text-slate-700 dark:text-slate-300">
              Triagem por Indício
            </span>
          </div>
          <p className="text-slate-700 dark:text-slate-300 leading-relaxed">
            Este filtro sinaliza potenciais indícios de desconformidade formal ou material. A detecção funciona como vetor objetivo de priorização para fiscalização analítica, sem substituir a instrução processual.
          </p>
          <p className="pt-2 border-t border-slate-200 dark:border-slate-800 text-slate-800 dark:text-slate-200 leading-relaxed">
            <strong>Delimitação técnica:</strong> {category.detailedDescription || category.shortSummary}
          </p>
        </div>

        <div className="p-4 rounded-lg border border-slate-200 dark:border-slate-700 border-l-4 border-l-slate-900 dark:border-l-slate-200 bg-white dark:bg-slate-900 space-y-2 shadow-2xs">
          <div className="flex items-center justify-between gap-2">
            <span className="text-[11px] font-bold uppercase tracking-wider text-slate-900 dark:text-white flex items-center gap-1.5">
              <Scale size={14} className="text-slate-700 dark:text-slate-200" />
              <span>2. Dispositivo Normativo Aplicável</span>
            </span>
            <span className="px-2 py-0.5 rounded bg-slate-100 dark:bg-slate-800 text-[10px] font-bold text-slate-600 dark:text-slate-300">
              Legislação Federal
            </span>
          </div>
          <p className="text-xs font-semibold text-slate-900 dark:text-white leading-relaxed">
            {category.fullLaw}
          </p>
          {category.legalBasis && category.legalBasis !== category.fullLaw && (
            <div className="text-[11px] font-mono text-slate-500">Enquadramento: {category.legalBasis}</div>
          )}
        </div>

        <div className="p-4 rounded-lg border border-slate-200 dark:border-slate-700 border-l-4 border-l-amber-500 bg-slate-50 dark:bg-slate-950 space-y-2">
          <div className="flex items-center justify-between gap-2">
            <span className="text-[11px] font-bold uppercase tracking-wider text-slate-900 dark:text-white flex items-center gap-1.5">
              <AlertTriangle size={14} className="text-amber-600 dark:text-amber-400" />
              <span>3. Jurisprudência & Precedentes (TCU / STF)</span>
            </span>
            <span className="px-2 py-0.5 rounded bg-slate-200/80 dark:bg-slate-800 text-[10px] font-bold text-slate-700 dark:text-slate-200">
              Acórdão / Súmula
            </span>
          </div>
          <p className="text-xs font-medium text-slate-800 dark:text-slate-100 leading-relaxed">
            {category.controlGuidance}
          </p>
        </div>

        {category.legalSources && category.legalSources.length > 0 && (
          <div className="p-4 rounded-lg border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 space-y-2">
            <div className="flex items-center justify-between gap-2">
              <span className="text-[11px] font-bold uppercase tracking-wider text-slate-900 dark:text-white flex items-center gap-1.5">
                <ShieldCheck size={14} className="text-emerald-600 dark:text-emerald-400" />
                <span>4. Fontes Oficiais Verificadas</span>
              </span>
              <span className="px-2 py-0.5 rounded bg-emerald-50 dark:bg-emerald-950/60 text-[10px] font-bold text-emerald-700 dark:text-emerald-300">
                Links Primários
              </span>
            </div>
            <div className="flex flex-wrap gap-2">
              {category.legalSources.map((src) => (
                <a
                  key={`${src.kind}-${src.url}-${src.label}`}
                  href={src.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 text-[11px] font-medium text-sky-700 dark:text-sky-300 hover:bg-sky-50 dark:hover:bg-slate-800 transition-colors"
                >
                  <span>{src.label}</span>
                  <ExternalLink size={11} className="shrink-0" />
                </a>
              ))}
            </div>
          </div>
        )}

        <div className="rounded-lg border border-slate-200 dark:border-slate-700 overflow-hidden bg-white dark:bg-slate-900">
          <button
            type="button"
            onClick={() => setShowCypher((v) => !v)}
            className="w-full px-4 py-2.5 flex items-center justify-between text-xs font-bold text-slate-700 dark:text-slate-200 hover:bg-slate-50 dark:hover:bg-slate-800 cursor-pointer"
          >
            <span className="flex items-center gap-1.5">
              <Code2 size={14} className="text-slate-500" />
              <span>{category.legalSources && category.legalSources.length > 0 ? "5." : "4."} Critério Algorítmico em Grafo Neo4j</span>
            </span>
            <span className="text-[11px] text-slate-500">{showCypher ? "Ocultar" : "Ver expressão"}</span>
          </button>
          {showCypher && (
            <div className="p-3.5 border-t border-slate-200 dark:border-slate-800 bg-slate-950 text-slate-100 space-y-2">
              <div className="flex items-center justify-between text-[11px] font-mono text-slate-400">
                <span>Regra Estrutural:</span>
                <button
                  type="button"
                  onClick={handleCopyCypher}
                  className="inline-flex items-center gap-1 px-2 py-0.5 rounded bg-slate-800 hover:bg-slate-700 text-slate-200 cursor-pointer"
                >
                  {copiedCypher ? <Check size={11} className="text-emerald-400" /> : <Copy size={11} />}
                  <span>{copiedCypher ? "Copiado" : "Copiar Expressão"}</span>
                </button>
              </div>
              <pre className="font-mono text-[11px] text-emerald-400 whitespace-pre-wrap break-words">
                <code>{category.graphCriterion}</code>
              </pre>
            </div>
          )}
        </div>
      </div>
    </Modal>
  );
}
