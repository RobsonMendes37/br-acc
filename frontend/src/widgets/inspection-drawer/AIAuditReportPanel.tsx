import { useEffect, useState, type FormEvent } from "react";
import {
  AlertTriangle,
  ArrowUpRight,
  Building2,
  Check,
  ChevronDown,
  ChevronUp,
  Copy,
  Database,
  Maximize2,
  MessageSquare,
  Minimize2,
  RefreshCw,
  Scale,
  Send,
  ShieldCheck,
  Trash2,
} from "lucide-react";
import { getAIAuditReport, postAIAuditChat } from "@/core/api/endpoints";
import type { AIAuditReportResponse, GraphRAGChatTurn, GroundingVerification } from "@/core/api/types";
import { buildOfflineChatAnswer, buildOfflineTcuReport } from "@/core/domain/riskEngine";
import { formatCnpjCpf } from "@/core/security/lgpdMask";
import {
  EVIDENCE_TAG_STYLES,
  extractEvidenceFamilies,
  extractReportSections,
  SafeMarkdown,
} from "@/core/security/safeMarkdown";
import { Button, Card, RiskBadge, StateFeedback, type RiskLevel } from "@/shared/ui";

const MODEL_OPTIONS = [
  { value: "auto", label: "Automático (Flash-Lite)" },
  { value: "gemini-3.5-flash-lite", label: "Gemini 3.5 Flash-Lite" },
  { value: "gemini-3.1-flash-lite", label: "Gemini 3.1 Flash-Lite" },
  { value: "gemini-3-flash-preview", label: "Gemini 3 Flash" },
  { value: "gemini-3.6-flash", label: "Gemini 3.6 Flash" },
  { value: "offline", label: "Offline Determinístico" },
] as const;

interface ChatMessageItem {
  id: string;
  role: "user" | "assistant";
  content: string;
  modelo?: string;
  tempo?: number;
  ancoragem?: GroundingVerification;
  offlineFallback?: boolean;
}

interface ParsedSubgraphContext {
  cadastro?: {
    nome?: string;
    cnpj?: string;
    capital_social?: string;
    cnae_principal?: string;
    data_abertura?: string;
    situacao_cadastral?: string;
    uf?: string;
  };
  contratos: Array<{
    ref?: string;
    numero?: string;
    valor?: string;
    data_assinatura?: string;
    orgao?: string;
    objeto?: string;
  }>;
  sancoes: Array<Record<string, unknown>>;
  socios: Array<Record<string, unknown>>;
  totalContratos?: number;
  totalEditais?: number;
  totalTrilhas?: number;
  totalAchadosCgu?: number;
  mlSummary?: {
    score_ponderado?: number;
    score_risco_calibrado?: string;
    score_hibrido_ml?: number;
    score_hibrido_ml_calibrado?: number;
    score_ensemble?: number;
  };
  hasStructuredDetails: boolean;
}

function asRecord(value: unknown): Record<string, unknown> | undefined {
  return value && typeof value === "object" && !Array.isArray(value)
    ? (value as Record<string, unknown>)
    : undefined;
}

function asNumber(value: unknown): number | undefined {
  return typeof value === "number" && Number.isFinite(value) ? value : undefined;
}

function asString(value: unknown): string | undefined {
  return typeof value === "string" && value.trim().length > 0 ? value.trim() : undefined;
}

function parseSubgraphContext(raw?: Record<string, unknown>): ParsedSubgraphContext | null {
  if (!raw) return null;
  const cadRaw = asRecord(raw.cadastro);
  const contratosRaw = Array.isArray(raw.contratos) ? raw.contratos : [];
  const sancoesRaw = Array.isArray(raw.sancoes) ? raw.sancoes : [];
  const sociosRaw = Array.isArray(raw.socios) ? raw.socios : [];
  const mlRaw = asRecord(raw.ml_summary);

  const cadastro = cadRaw
    ? {
        nome: asString(cadRaw.nome),
        cnpj: asString(cadRaw.cnpj),
        capital_social: asString(cadRaw.capital_social),
        cnae_principal: asString(cadRaw.cnae_principal),
        data_abertura: asString(cadRaw.data_abertura),
        situacao_cadastral: asString(cadRaw.situacao_cadastral),
        uf: asString(cadRaw.uf),
      }
    : undefined;

  const contratos = contratosRaw
    .map((item) => asRecord(item))
    .filter((item): item is Record<string, unknown> => Boolean(item))
    .map((c) => ({
      ref: asString(c.ref),
      numero: asString(c.numero),
      valor: asString(c.valor),
      data_assinatura: asString(c.data_assinatura),
      orgao: asString(c.orgao),
      objeto: asString(c.objeto),
    }));

  const sancoes = sancoesRaw.map((s) => asRecord(s)).filter((s): s is Record<string, unknown> => Boolean(s));
  const socios = sociosRaw.map((s) => asRecord(s)).filter((s): s is Record<string, unknown> => Boolean(s));

  const mlSummary = mlRaw
    ? {
        score_ponderado: asNumber(mlRaw.score_ponderado),
        score_risco_calibrado: asString(mlRaw.score_risco_calibrado),
        score_hibrido_ml: asNumber(mlRaw.score_hibrido_ml),
        score_hibrido_ml_calibrado: asNumber(mlRaw.score_hibrido_ml_calibrado),
        score_ensemble: asNumber(mlRaw.score_ensemble),
      }
    : undefined;

  return {
    cadastro,
    contratos,
    sancoes,
    socios,
    totalContratos: asNumber(raw.total_contratos_no_subgrafo),
    totalEditais: asNumber(raw.total_editais_no_subgrafo),
    totalTrilhas: asNumber(raw.total_trilhas),
    totalAchadosCgu: asNumber(raw.total_achados_cgu),
    mlSummary,
    hasStructuredDetails: Boolean(cadastro || contratos.length > 0 || sancoes.length > 0 || socios.length > 0),
  };
}

function mapReportRiskLevel(score: AIAuditReportResponse["score_risco"]): RiskLevel {
  if (score === "CRITICO") return "critico";
  if (score === "ALTO") return "alto";
  if (score === "MEDIO") return "medio";
  return "limpo";
}

function formatScoreValue(val?: number): string {
  if (val === undefined) return "—";
  return `${val.toFixed(1)}/100`;
}

function isLocalFallbackModel(modelo: string | undefined, selected: string, fallbackAcionado?: boolean): boolean {
  if (selected === "offline") return false;
  if (fallbackAcionado) return true;
  const m = (modelo || "").toLowerCase();
  return m.includes("heuristica-local") || m.includes("fallback-local") || m.includes("determinístico tcu (offline)");
}

export function AIAuditReportPanel({
  targetId,
  targetName,
  context,
  onNodeClick,
}: {
  targetId: string;
  targetName?: string;
  context?: Record<string, unknown>;
  onNodeClick?: (nodeId: string) => void;
}) {
  const [selectedModel, setSelectedModel] = useState<string>("auto");
  const [loading, setLoading] = useState(false);
  const [report, setReport] = useState<AIAuditReportResponse | null>(null);
  const [isOfflineFallback, setIsOfflineFallback] = useState(false);
  const [copied, setCopied] = useState(false);
  const [showSubgraph, setShowSubgraph] = useState(false);
  const [subgraphViewMode, setSubgraphViewMode] = useState<"summary" | "json">("summary");
  const [expandedReading, setExpandedReading] = useState(false);

  const [chatMessages, setChatMessages] = useState<ChatMessageItem[]>([]);
  const [chatInput, setChatInput] = useState("");
  const [chatLoading, setChatLoading] = useState(false);
  const [suggestedQuestions, setSuggestedQuestions] = useState<string[]>([]);

  useEffect(() => {
    setReport(null);
    setIsOfflineFallback(false);
    setShowSubgraph(false);
    setSubgraphViewMode("summary");
    setExpandedReading(false);
    setChatMessages([]);
    setChatInput("");
    setSuggestedQuestions([]);
  }, [targetId]);

  const generate = async () => {
    if (!targetId) return;
    setLoading(true);
    setIsOfflineFallback(false);
    try {
      const data = await getAIAuditReport(targetId, context, selectedModel);
      setReport(data);
      setIsOfflineFallback(isLocalFallbackModel(data.modelo_utilizado, selectedModel, data.fallback_acionado));
      if (data.perguntas_sugeridas && data.perguntas_sugeridas.length > 0) {
        setSuggestedQuestions(data.perguntas_sugeridas);
      }
    } catch {
      const offline = buildOfflineTcuReport(targetId, targetName, context);
      setReport(offline);
      setIsOfflineFallback(true);
      setSuggestedQuestions(offline.perguntas_sugeridas ?? []);
    } finally {
      setLoading(false);
    }
  };

  const askQuestion = async (rawQuestion: string) => {
    const q = rawQuestion.trim();
    if (!q || !targetId || chatLoading) return;

    const history: GraphRAGChatTurn[] = chatMessages.map((m) => ({
      role: m.role,
      content: m.content,
    }));
    const userMsg: ChatMessageItem = {
      id: `u-${Date.now()}`,
      role: "user",
      content: q,
    };

    setChatMessages((prev) => [...prev, userMsg]);
    setChatInput("");
    setChatLoading(true);

    try {
      const resp = await postAIAuditChat({
        entity_id: targetId,
        question: q,
        history,
        modelo_preferido: selectedModel,
        context,
      });
      setChatMessages((prev) => [
        ...prev,
        {
          id: `a-${Date.now()}`,
          role: "assistant",
          content: resp.answer_markdown,
          modelo: resp.modelo_utilizado,
          tempo: resp.tempo_geracao_segundos,
          ancoragem: resp.verificacao_ancoragem,
          offlineFallback: isLocalFallbackModel(resp.modelo_utilizado, selectedModel, resp.fallback_acionado),
        },
      ]);
      if (resp.perguntas_sugeridas && resp.perguntas_sugeridas.length > 0) {
        setSuggestedQuestions(resp.perguntas_sugeridas);
      }
    } catch {
      const offlineAns = buildOfflineChatAnswer(q, targetId, targetName, context);
      setChatMessages((prev) => [
        ...prev,
        {
          id: `a-${Date.now()}`,
          role: "assistant",
          content: offlineAns.answer_markdown,
          modelo: offlineAns.modelo_utilizado,
          tempo: offlineAns.tempo_geracao_segundos,
          offlineFallback: true,
        },
      ]);
    } finally {
      setChatLoading(false);
    }
  };

  const handleChatSubmit = (e: FormEvent) => {
    e.preventDefault();
    void askQuestion(chatInput);
  };

  const copyMarkdown = () => {
    if (!report) return;
    navigator.clipboard?.writeText(report.parecer_markdown);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const jumpToSection = (sectionId: string) => {
    const el = document.getElementById(sectionId);
    if (el && typeof el.scrollIntoView === "function") {
      el.scrollIntoView({ behavior: "smooth", block: "nearest" });
    }
  };

  const grounding = report?.verificacao_ancoragem;
  const subgraph = report?.contexto_subgrafo;
  const parsedSubgraph = parseSubgraphContext(subgraph);
  const evidenceFamilies = report ? extractEvidenceFamilies(report.parecer_markdown) : [];
  const reportSections = report ? extractReportSections(report.parecer_markdown) : [];
  const hasKpiStrip = Boolean(
    parsedSubgraph &&
      (parsedSubgraph.cadastro ||
        parsedSubgraph.mlSummary ||
        parsedSubgraph.totalContratos !== undefined ||
        parsedSubgraph.totalTrilhas !== undefined ||
        parsedSubgraph.totalAchadosCgu !== undefined),
  );
  const groundingPct = grounding ? Math.round((grounding.taxa_ancoragem ?? 1) * 100) : 100;
  const hasDivergence = Boolean(grounding?.alertas_divergencia && grounding.alertas_divergencia.length > 0);
  const effectiveSubgraphMode = parsedSubgraph?.hasStructuredDetails ? subgraphViewMode : "json";

  return (
    <Card className="p-4 space-y-3.5">
      <div className="flex flex-wrap items-center justify-between gap-2.5 pb-2 border-b border-slate-200/80 dark:border-slate-800">
        <div className="flex items-center gap-2.5">
          <div className="h-8 w-8 rounded-lg border border-sky-200 dark:border-sky-800 bg-sky-50 dark:bg-sky-950/60 flex items-center justify-center shrink-0">
            <Scale size={15} className="text-sky-700 dark:text-sky-300" />
          </div>
          <div>
            <div className="text-xs font-extrabold text-slate-900 dark:text-white leading-tight">
              Parecer Técnico Pericial (Graph-RAG / TCU)
            </div>
            <div className="text-[11px] text-slate-500 dark:text-slate-400">
              Auditoria ancorada ao subgrafo de 2 saltos no Neo4j
            </div>
          </div>
        </div>
        <div className="flex flex-wrap items-center gap-1.5">
          <select
            aria-label="Modelo GraphRAG"
            value={selectedModel}
            onChange={(e) => setSelectedModel(e.target.value)}
            disabled={loading || chatLoading}
            className="h-7 rounded-md border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 px-2 text-[11px] font-semibold text-slate-700 dark:text-slate-200 focus:outline-none focus:ring-1 focus:ring-sky-500"
          >
            {MODEL_OPTIONS.map((opt) => (
              <option key={opt.value} value={opt.value}>
                {opt.label}
              </option>
            ))}
          </select>
          {report && <RiskBadge level={mapReportRiskLevel(report.score_risco)}>{report.score_risco}</RiskBadge>}
          <RiskBadge level="atencao">Lei 14.133/21</RiskBadge>
        </div>
      </div>

      {!report && (
        <Button className="w-full" onClick={generate} disabled={loading}>
          <Scale size={14} />
          <span>{loading ? "Consultando subgrafo e jurisprudência..." : "Gerar Parecer Técnico Fundamentado"}</span>
        </Button>
      )}

      {isOfflineFallback && <StateFeedback state="offline-ia" onRetry={generate} />}

      {report && (
        <div className="space-y-3">
          {hasKpiStrip && parsedSubgraph && (
            <div data-testid="graphrag-kpi-strip" className="grid grid-cols-2 sm:grid-cols-4 gap-2">
              <div className="rounded-lg border border-slate-200 dark:border-slate-800 bg-slate-50/80 dark:bg-slate-900/70 p-2.5">
                <div className="text-[10px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400">
                  Entidade & Cadastro
                </div>
                <div className="mt-1 font-mono text-[11px] font-bold text-slate-900 dark:text-white truncate">
                  {parsedSubgraph.cadastro?.cnpj ? formatCnpjCpf(parsedSubgraph.cadastro.cnpj) : formatCnpjCpf(targetId)}
                </div>
                <div className="mt-0.5 text-[10px] text-slate-600 dark:text-slate-300 truncate">
                  {[parsedSubgraph.cadastro?.situacao_cadastral, parsedSubgraph.cadastro?.uf]
                    .filter(Boolean)
                    .join(" · ") || report.target_labels.join(", ")}
                </div>
              </div>

              <div className="rounded-lg border border-slate-200 dark:border-slate-800 bg-slate-50/80 dark:bg-slate-900/70 p-2.5">
                <div className="text-[10px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400">
                  Capital / Contratos
                </div>
                <div className="mt-1 font-mono text-[11px] font-bold text-slate-900 dark:text-white truncate">
                  {parsedSubgraph.cadastro?.capital_social ?? `${parsedSubgraph.totalContratos ?? 0} contratos`}
                </div>
                <div className="mt-0.5 text-[10px] text-slate-600 dark:text-slate-300 font-mono">
                  {parsedSubgraph.totalContratos ?? parsedSubgraph.contratos.length} CTR ·{" "}
                  {parsedSubgraph.totalEditais ?? 0} Editais
                </div>
              </div>

              <div className="rounded-lg border border-slate-200 dark:border-slate-800 bg-slate-50/80 dark:bg-slate-900/70 p-2.5">
                <div className="text-[10px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400">
                  Alertas & Lakehouse
                </div>
                <div className="mt-1 font-mono text-[11px] font-bold text-slate-900 dark:text-white">
                  {parsedSubgraph.totalTrilhas ?? report.total_anomalias_grafo} trilhas
                </div>
                <div className="mt-0.5 text-[10px] text-slate-600 dark:text-slate-300 font-mono">
                  {parsedSubgraph.sancoes.length} sanções · {parsedSubgraph.totalAchadosCgu ?? 0} CGU
                </div>
              </div>

              <div className="rounded-lg border border-slate-200 dark:border-slate-800 bg-slate-50/80 dark:bg-slate-900/70 p-2.5">
                <div className="text-[10px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400">
                  Priorização Híbrida
                </div>
                <div className="mt-1 font-mono text-[11px] font-bold text-slate-900 dark:text-white">
                  {parsedSubgraph.mlSummary
                    ? `Ens. ${formatScoreValue(parsedSubgraph.mlSummary.score_ensemble)}`
                    : `Risco ${report.score_risco}`}
                </div>
                <div className="mt-0.5 text-[10px] text-slate-600 dark:text-slate-300 font-mono truncate">
                  {parsedSubgraph.mlSummary
                    ? `v3 ${formatScoreValue(parsedSubgraph.mlSummary.score_ponderado)} · Elkan ${
                        parsedSubgraph.mlSummary.score_hibrido_ml_calibrado !== undefined
                          ? `${parsedSubgraph.mlSummary.score_hibrido_ml_calibrado.toFixed(1)}%`
                          : "—"
                      }`
                    : `${report.nos_citados?.length ?? 0} nós vinculados`}
                </div>
              </div>
            </div>
          )}

          {grounding && (
            <div
              className={`flex flex-wrap items-center justify-between gap-2 rounded-lg border px-3 py-2 text-[11px] ${
                hasDivergence || groundingPct < 80
                  ? "border-amber-300 dark:border-amber-800 bg-amber-50/80 dark:bg-amber-950/30"
                  : "border-emerald-200 dark:border-emerald-900/60 bg-emerald-50/80 dark:bg-emerald-950/30"
              }`}
            >
              <div className="flex flex-wrap items-center gap-2">
                <span
                  className={`inline-flex items-center gap-1.5 font-semibold ${
                    hasDivergence || groundingPct < 80
                      ? "text-amber-900 dark:text-amber-200"
                      : "text-emerald-800 dark:text-emerald-300"
                  }`}
                >
                  {hasDivergence || groundingPct < 80 ? <AlertTriangle size={13} /> : <ShieldCheck size={13} />}
                  Ancoragem: {groundingPct}% ({grounding.fatos_verificados}/{grounding.fatos_totais} fatos no subgrafo)
                </span>
                {grounding.secoes_completas > 0 && (
                  <span className="px-1.5 py-0.5 rounded bg-white/80 dark:bg-slate-900/80 border border-slate-200 dark:border-slate-700 font-mono text-[10px] font-semibold text-slate-700 dark:text-slate-200">
                    {grounding.secoes_completas}/5 seções
                  </span>
                )}
                {grounding.linguagem_neutra && (
                  <span className="px-1.5 py-0.5 rounded bg-white/80 dark:bg-slate-900/80 border border-slate-200 dark:border-slate-700 text-[10px] font-semibold text-slate-700 dark:text-slate-200">
                    Tom neutro
                  </span>
                )}
              </div>

              <div className="flex flex-wrap items-center gap-2.5">
                {subgraph && (
                  <button
                    type="button"
                    onClick={() => setShowSubgraph((v) => !v)}
                    className="inline-flex items-center gap-1 font-semibold text-sky-700 dark:text-sky-300 hover:underline cursor-pointer"
                  >
                    <span>{showSubgraph ? "Ocultar subgrafo (2 saltos)" : "Ver subgrafo de 2 saltos"}</span>
                    {showSubgraph ? <ChevronUp size={12} /> : <ChevronDown size={12} />}
                  </button>
                )}
                <button
                  type="button"
                  onClick={() => setExpandedReading((v) => !v)}
                  className="inline-flex items-center gap-1 font-semibold text-slate-700 dark:text-slate-200 hover:underline cursor-pointer"
                >
                  {expandedReading ? <Minimize2 size={12} /> : <Maximize2 size={12} />}
                  <span>{expandedReading ? "Modo compacto" : "Expandir leitura"}</span>
                </button>
              </div>
            </div>
          )}

          {(evidenceFamilies.length > 0 || reportSections.length >= 3) && (
            <div className="flex flex-wrap items-center justify-between gap-2 px-1">
              {evidenceFamilies.length > 0 && (
                <div
                  aria-label="Legenda de evidências do parecer"
                  className="flex flex-wrap items-center gap-1.5 text-[10px] text-slate-600 dark:text-slate-300"
                >
                  <span className="font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mr-0.5">
                    Rastreabilidade:
                  </span>
                  {evidenceFamilies.map((family) => {
                    const meta = EVIDENCE_TAG_STYLES[family];
                    return (
                      <span
                        key={family}
                        className={`inline-flex items-center gap-1 px-1.5 py-0.5 rounded border font-medium ${meta.badgeClass}`}
                      >
                        <span aria-hidden="true" className={`h-1.5 w-1.5 rounded-full ${meta.legendDotClass}`} />
                        <span>
                          {family} · {meta.shortLabel}
                        </span>
                      </span>
                    );
                  })}
                </div>
              )}

              {reportSections.length >= 3 && (
                <div className="flex flex-wrap items-center gap-1">
                  {reportSections.map((sec, idx) => (
                    <button
                      key={sec.id}
                      type="button"
                      onClick={() => jumpToSection(sec.id)}
                      className="px-2 py-0.5 rounded-md border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 text-[10px] font-semibold text-slate-700 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800 cursor-pointer transition-colors"
                    >
                      Seção {sec.numBadge ?? idx + 1}
                    </button>
                  ))}
                </div>
              )}
            </div>
          )}

          {showSubgraph && subgraph && (
            <div className="rounded-lg border border-slate-300 dark:border-slate-700 bg-slate-100/90 dark:bg-slate-900 p-3 text-[11px] text-slate-800 dark:text-slate-200 max-h-60 overflow-y-auto bracc-scrollbar space-y-2.5">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div className="inline-flex items-center gap-1.5 font-bold uppercase text-[10px] text-slate-600 dark:text-slate-300">
                  <Database size={12} className="text-sky-600 dark:text-sky-400" />
                  <span>Evidências Extraídas do Neo4j (Contexto Enviado ao Modelo)</span>
                </div>
                {parsedSubgraph?.hasStructuredDetails && (
                  <div className="inline-flex rounded-md border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-950 p-0.5">
                    <button
                      type="button"
                      onClick={() => setSubgraphViewMode("summary")}
                      className={`px-2 py-0.5 rounded text-[10px] font-semibold cursor-pointer ${
                        effectiveSubgraphMode === "summary"
                          ? "bg-slate-900 text-white dark:bg-white dark:text-slate-950"
                          : "text-slate-600 dark:text-slate-300"
                      }`}
                    >
                      Resumo
                    </button>
                    <button
                      type="button"
                      onClick={() => setSubgraphViewMode("json")}
                      className={`px-2 py-0.5 rounded text-[10px] font-semibold cursor-pointer ${
                        effectiveSubgraphMode === "json"
                          ? "bg-slate-900 text-white dark:bg-white dark:text-slate-950"
                          : "text-slate-600 dark:text-slate-300"
                      }`}
                    >
                      JSON
                    </button>
                  </div>
                )}
              </div>

              {effectiveSubgraphMode === "summary" && parsedSubgraph ? (
                <div className="space-y-2">
                  {parsedSubgraph.contratos.length > 0 && (
                    <div className="rounded-md border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-950 p-2 space-y-1">
                      <div className="text-[10px] font-bold uppercase text-sky-700 dark:text-sky-300">
                        Contratos no Recorte ({parsedSubgraph.contratos.length})
                      </div>
                      <div className="space-y-1">
                        {parsedSubgraph.contratos.slice(0, 6).map((c, idx) => (
                          <div
                            key={`${c.ref ?? idx}`}
                            className="flex flex-wrap items-baseline justify-between gap-2 text-[11px] border-t first:border-t-0 border-slate-100 dark:border-slate-800 pt-1 first:pt-0"
                          >
                            <span className="font-mono font-bold text-slate-900 dark:text-slate-100">
                              {c.ref ?? `[CTR-0${idx + 1}]`} {c.numero ?? ""}
                            </span>
                            <span className="font-mono font-semibold text-slate-800 dark:text-slate-200">
                              {c.valor ?? "-"} {c.data_assinatura ? `· ${c.data_assinatura}` : ""}
                            </span>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}

                  {(parsedSubgraph.sancoes.length > 0 || parsedSubgraph.socios.length > 0) && (
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                      {parsedSubgraph.sancoes.length > 0 && (
                        <div className="rounded-md border border-rose-200 dark:border-rose-900/60 bg-white dark:bg-slate-950 p-2 space-y-1">
                          <div className="text-[10px] font-bold uppercase text-rose-700 dark:text-rose-300">
                            Sanções ({parsedSubgraph.sancoes.length})
                          </div>
                          {parsedSubgraph.sancoes.slice(0, 4).map((s, idx) => (
                            <div key={idx} className="font-mono text-[10px] text-slate-700 dark:text-slate-300 truncate">
                              {String(s.ref ?? `[SANC-0${idx + 1}]`)} {String(s.cadastro ?? s.tipo ?? "")}
                            </div>
                          ))}
                        </div>
                      )}
                      {parsedSubgraph.socios.length > 0 && (
                        <div className="rounded-md border border-teal-200 dark:border-teal-900/60 bg-white dark:bg-slate-950 p-2 space-y-1">
                          <div className="text-[10px] font-bold uppercase text-teal-700 dark:text-teal-300">
                            Sócios QSA ({parsedSubgraph.socios.length})
                          </div>
                          {parsedSubgraph.socios.slice(0, 4).map((s, idx) => (
                            <div key={idx} className="font-mono text-[10px] text-slate-700 dark:text-slate-300 truncate">
                              {String(s.ref ?? `[SOC-0${idx + 1}]`)} {String(s.nome ?? "")}
                            </div>
                          ))}
                        </div>
                      )}
                    </div>
                  )}
                </div>
              ) : (
                <pre className="whitespace-pre-wrap break-words font-mono text-[10px] leading-relaxed">
                  {JSON.stringify(subgraph, null, 2)}
                </pre>
              )}
            </div>
          )}

          <div
            className={`p-3 rounded-lg border border-slate-200 dark:border-slate-800 bg-slate-50/75 dark:bg-slate-950/80 ${
              expandedReading ? "" : "max-h-[34rem] overflow-y-auto bracc-scrollbar"
            }`}
          >
            <SafeMarkdown content={report.parecer_markdown} variant="report" />
          </div>

          {report.nos_citados && report.nos_citados.length > 0 && (
            <div className="space-y-1.5 pt-2 border-t border-slate-200 dark:border-slate-800">
              <div className="text-[10px] font-bold uppercase tracking-wider text-slate-500">
                Nós Citados no Grafo ({report.nos_citados.length})
              </div>
              <div className="flex flex-wrap gap-1.5">
                {report.nos_citados.map((n) => (
                  <button
                    key={n.id}
                    type="button"
                    onClick={() => onNodeClick?.(n.id)}
                    className="inline-flex items-center gap-1 px-2.5 py-1 rounded-md border border-slate-200 dark:border-slate-700 bg-slate-100 dark:bg-slate-800 text-slate-800 dark:text-slate-100 text-[11px] font-semibold hover:bg-slate-200 dark:hover:bg-slate-700 cursor-pointer transition-colors"
                  >
                    <Building2 size={11} className="text-slate-500 dark:text-slate-400 shrink-0" />
                    <span>
                      {n.label}: {n.nome}
                    </span>
                  </button>
                ))}
              </div>
            </div>
          )}

          <div className="flex flex-wrap items-center justify-between gap-2 pt-2 border-t border-slate-200 dark:border-slate-800">
            <div className="flex flex-wrap items-center gap-2 font-mono text-[11px] text-slate-500 dark:text-slate-400">
              <span>
                {report.modelo_utilizado} • {report.tempo_geracao_segundos}s
              </span>
              {report.tokens_prompt !== undefined && report.tokens_saida !== undefined && (
                <span className="px-1.5 py-0.5 rounded bg-slate-100 dark:bg-slate-800 text-[10px]">
                  {report.tokens_prompt} → {report.tokens_saida} tok
                </span>
              )}
              <span
                className={`px-1.5 py-0.5 rounded text-[10px] font-sans font-semibold ${
                  isOfflineFallback || selectedModel === "offline"
                    ? "bg-amber-100 text-amber-800 dark:bg-amber-950/60 dark:text-amber-200"
                    : "bg-sky-100 text-sky-800 dark:bg-sky-950/60 dark:text-sky-200"
                }`}
              >
                {isOfflineFallback || selectedModel === "offline" ? "Contingência Offline" : "Gateway Gemini"}
              </span>
            </div>
            <div className="flex items-center gap-1.5">
              <Button variant="outline" size="sm" onClick={copyMarkdown}>
                {copied ? <Check size={12} className="text-emerald-600" /> : <Copy size={12} />}
                <span>{copied ? "Copiado!" : "Copiar"}</span>
              </Button>
              <Button variant="outline" size="sm" onClick={generate} disabled={loading}>
                <RefreshCw size={12} className={loading ? "animate-spin" : ""} />
                <span>Atualizar</span>
              </Button>
            </div>
          </div>

          <div className="pt-3 border-t border-slate-200 dark:border-slate-800 space-y-2.5">
            <div className="flex items-center justify-between gap-2">
              <div className="flex items-center gap-1.5 text-[11px] font-extrabold uppercase tracking-wider text-slate-700 dark:text-slate-200">
                <MessageSquare size={13} className="text-sky-600" />
                <span>Chat Investigativo Unificado (Entidade Atual)</span>
                {chatMessages.length > 0 && (
                  <span className="px-1.5 py-0.5 rounded-full bg-slate-100 dark:bg-slate-800 font-mono text-[10px] font-bold text-slate-600 dark:text-slate-300">
                    {chatMessages.filter((m) => m.role === "user").length}
                  </span>
                )}
              </div>
              {chatMessages.length > 0 && (
                <button
                  type="button"
                  onClick={() => setChatMessages([])}
                  className="inline-flex items-center gap-1 text-[10px] font-semibold text-slate-500 hover:text-slate-800 dark:hover:text-slate-200 cursor-pointer"
                >
                  <Trash2 size={11} />
                  <span>Limpar chat</span>
                </button>
              )}
            </div>

            {suggestedQuestions.length > 0 && (
              <div className="flex flex-wrap gap-1.5">
                {suggestedQuestions.map((q) => (
                  <button
                    key={q}
                    type="button"
                    disabled={chatLoading}
                    onClick={() => void askQuestion(q)}
                    className="inline-flex items-center gap-1 text-left px-2.5 py-1 rounded-full border border-sky-200 dark:border-sky-800 bg-sky-50/70 dark:bg-sky-950/40 text-sky-900 dark:text-sky-200 text-[11px] font-medium hover:bg-sky-100 dark:hover:bg-sky-900/50 cursor-pointer disabled:opacity-50 transition-colors"
                  >
                    <span>{q}</span>
                    <ArrowUpRight size={11} className="shrink-0 opacity-70" />
                  </button>
                ))}
              </div>
            )}

            {(chatMessages.length > 0 || chatLoading) && (
              <div className="space-y-2.5 max-h-80 overflow-y-auto bracc-scrollbar pr-1">
                {chatMessages.map((msg) => (
                  <div
                    key={msg.id}
                    className={
                      msg.role === "user"
                        ? "ml-8 rounded-lg border border-slate-900 dark:border-sky-800 bg-slate-900 dark:bg-sky-950/70 p-3 text-xs text-white dark:text-slate-100 shadow-2xs"
                        : "mr-3 rounded-lg border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 p-3 text-xs space-y-2 shadow-2xs"
                    }
                  >
                    {msg.role === "user" ? (
                      <div className="space-y-1">
                        <div className="text-[10px] font-bold uppercase tracking-wider text-slate-300 dark:text-sky-300">
                          Auditor
                        </div>
                        <div className="font-medium leading-relaxed">{msg.content}</div>
                      </div>
                    ) : (
                      <>
                        <div className="text-[10px] font-bold uppercase tracking-wider text-sky-700 dark:text-sky-300">
                          Auditor Virtual · GraphRAG
                        </div>
                        <SafeMarkdown content={msg.content} variant="chat" />
                        <div className="flex flex-wrap items-center justify-between gap-2 pt-1.5 border-t border-slate-100 dark:border-slate-800 text-[10px] font-mono text-slate-500 dark:text-slate-400">
                          <span>
                            {msg.modelo} {msg.tempo !== undefined ? `• ${msg.tempo}s` : ""}
                          </span>
                          {msg.ancoragem && (
                            <span
                              className={`inline-flex items-center gap-1 px-1.5 py-0.5 rounded font-semibold ${
                                Math.round(msg.ancoragem.taxa_ancoragem * 100) >= 80
                                  ? "bg-emerald-50 text-emerald-700 dark:bg-emerald-950/50 dark:text-emerald-300"
                                  : "bg-amber-50 text-amber-800 dark:bg-amber-950/50 dark:text-amber-300"
                              }`}
                            >
                              Ancoragem: {Math.round(msg.ancoragem.taxa_ancoragem * 100)}% (
                              {msg.ancoragem.fatos_verificados}/{msg.ancoragem.fatos_totais})
                            </span>
                          )}
                        </div>
                      </>
                    )}
                  </div>
                ))}
                {chatLoading && (
                  <div className="mr-3 rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-900 p-3 text-[11px] text-slate-500 dark:text-slate-400">
                    Consultando subgrafo do Neo4j e validando ancoragem...
                  </div>
                )}
              </div>
            )}

            <form onSubmit={handleChatSubmit} className="flex items-center gap-1.5">
              <input
                type="text"
                aria-label="Pergunta ao GraphRAG"
                value={chatInput}
                onChange={(e) => setChatInput(e.target.value)}
                placeholder="Faça uma pergunta específica sobre o subgrafo desta entidade..."
                disabled={chatLoading}
                className="flex-1 h-8 rounded-md border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 px-2.5 text-xs text-slate-900 dark:text-slate-100 placeholder:text-slate-400 focus:outline-none focus:ring-1 focus:ring-sky-500"
              />
              <Button type="submit" size="sm" disabled={chatLoading || !chatInput.trim()}>
                <Send size={12} />
                <span>{chatLoading ? "..." : "Perguntar"}</span>
              </Button>
            </form>
          </div>
        </div>
      )}
    </Card>
  );
}
