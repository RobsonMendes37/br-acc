import { useState } from "react";
import { useNavigate } from "react-router";
import { Building2, Check, Clock, FileText, Network, Scale } from "lucide-react";
import { saveAuditCase } from "@/core/api/endpoints";
import type { AnomalyCategoryConfig, TrailRow } from "@/core/domain/trilhasTypes";
import { formatCnpjCpf, formatCurrency, formatDatePtBr } from "@/core/security/lgpdMask";
import { useToastStore } from "@/core/domain/useToastStore";
import { Button, RiskBadge, SplitDrawer560 } from "@/shared/ui";
import { AIAuditReportPanel } from "./AIAuditReportPanel";

export function InspectionDrawer560({
  open,
  onClose,
  row,
  trail,
}: {
  open: boolean;
  onClose: () => void;
  row: TrailRow | null;
  trail: AnomalyCategoryConfig;
}) {
  const navigate = useNavigate();
  const { pushToast } = useToastStore();
  const [tab, setTab] = useState<"geral" | "jurisprudencia" | "parecer">("geral");
  const [saved, setSaved] = useState(false);

  if (!row) return null;

  const vendorName = String(row.nome_fornecedor ?? row.fornecedor_nome ?? "Entidade sob Análise");
  const vendorDoc = String(row.cnpj_fornecedor ?? row.cnpj ?? "");
  const contractId = String(row.id_contrato ?? row.numero_contrato ?? "REG-SEM-ID");
  const amount = Number(row.valor_contrato ?? row.valor_total_acumulado ?? row.valor_executado ?? 0) || 0;
  const targetId = String(row.id_no_fornecedor ?? row.id_no_contrato ?? (vendorDoc || contractId));
  const diasDelta = row.dias_entre_edital_e_contrato;

  const handleSaveCase = async () => {
    try {
      await saveAuditCase({
        id: `case_${targetId}`,
        target_id: targetId,
        target_name: vendorName,
        target_type: contractId !== "REG-SEM-ID" ? "CONTRATO" : "FORNECEDOR",
        status: "EM_ANALISE",
        score_risco: "CRÍTICO",
        valor_sob_risco: amount,
        trilhas_detectadas: [trail.name],
        notas_auditoria: String(row.objeto_contrato ?? row.objeto ?? trail.shortSummary),
      });
      setSaved(true);
      pushToast("success", "Achado salvo na Central de Investigações Kanban.");
      setTimeout(() => setSaved(false), 3000);
    } catch {
      pushToast("error", "Não foi possível gravar na base remota no momento.");
    }
  };

  return (
    <SplitDrawer560
      open={open}
      onClose={onClose}
      badge={<RiskBadge level="critico">{trail.tag}</RiskBadge>}
      title={vendorName}
      subtitle={
        <span className="font-mono">
          {vendorDoc ? formatCnpjCpf(vendorDoc) : "Documento N/I"} • Contrato {contractId}
        </span>
      }
      tabs={
        <div className="flex flex-wrap gap-1.5 pt-1">
          {[
            ["geral", "1. Visão geral"],
            ["jurisprudencia", "2. Tipologias & TCU"],
            ["parecer", "3. Parecer IA"],
          ].map(([id, label]) => (
            <button
              key={id}
              type="button"
              onClick={() => setTab(id as typeof tab)}
              className={`h-8 px-3 rounded-md border text-xs font-semibold cursor-pointer transition-colors ${
                tab === id
                  ? "border-slate-900 bg-slate-900 text-white dark:border-white dark:bg-white dark:text-slate-950"
                  : "border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-slate-600 dark:text-slate-300 hover:bg-slate-50 dark:hover:bg-slate-800"
              }`}
            >
              {label}
            </button>
          ))}
        </div>
      }
      footer={
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex flex-wrap gap-2">
            <Button
              size="sm"
              variant="outline"
              onClick={() => navigate(`/app/empresa/${encodeURIComponent(targetId)}`)}
            >
              <Building2 size={13} />
              <span>Ver empresa</span>
            </Button>
            <Button
              size="sm"
              variant="outline"
              onClick={() => navigate(`/app/grafo/${encodeURIComponent(targetId)}`)}
            >
              <Network size={13} />
              <span>Grafo 2D</span>
            </Button>
          </div>
          <Button size="sm" onClick={handleSaveCase}>
            {saved ? <Check size={13} /> : <Scale size={13} />}
            <span>{saved ? "Salvo no Dossiê!" : "+ Adicionar à Investigação"}</span>
          </Button>
        </div>
      }
    >
      <div className="grid grid-cols-2 gap-3">
        <div className="p-3 rounded-md border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-950">
          <span className="text-[10px] font-bold uppercase text-slate-500 block">Valor sob Análise</span>
          <span className="font-mono text-base font-extrabold text-slate-900 dark:text-white">
            {formatCurrency(amount)}
          </span>
        </div>
        <div className="p-3 rounded-md border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-950">
          <span className="text-[10px] font-bold uppercase text-slate-500 block">Trilha Disparada</span>
          <span className="text-xs font-bold text-slate-900 dark:text-white">{trail.name}</span>
        </div>
      </div>

      {tab === "geral" && (
        <div className="space-y-4">
          {typeof diasDelta === "number" && diasDelta < 0 && (
            <div className="p-3.5 rounded-md border border-slate-200 dark:border-slate-700 border-l-4 border-l-red-600 bg-white dark:bg-slate-900 space-y-2 shadow-2xs">
              <div className="flex items-center gap-1.5 text-xs font-extrabold text-slate-900 dark:text-white">
                <Clock size={14} className="text-red-600" />
                <span>Inversão Cronológica ({Math.abs(diasDelta)} dias antes do edital)</span>
              </div>
              <div className="grid grid-cols-2 gap-2 text-xs font-mono text-slate-700 dark:text-slate-300">
                <div>Assinatura: {formatDatePtBr(row.data_assinatura)}</div>
                <div>Edital: {formatDatePtBr(row.data_publicacao)}</div>
              </div>
            </div>
          )}

          <div className="rounded-md border border-slate-300 dark:border-slate-700 divide-y divide-slate-200 dark:divide-slate-800 text-xs">
            <div className="px-3 py-2 bg-slate-100 dark:bg-slate-950 font-bold flex items-center gap-1.5">
              <FileText size={13} className="text-sky-600" />
              <span>Atributos Oficiais do Registro</span>
            </div>
            {Object.entries(row)
              .filter(([k]) => !k.startsWith("id_no_"))
              .slice(0, 12)
              .map(([key, val]) => (
                <div key={key} className="px-3 py-2 flex items-center justify-between gap-4">
                  <span className="text-slate-600 dark:text-slate-400 font-medium">{key}</span>
                  <span className="font-mono font-semibold text-right break-all">
                    {key.includes("cpf") || key.includes("cnpj")
                      ? formatCnpjCpf(val)
                      : key.includes("valor")
                        ? formatCurrency(val)
                        : key.includes("data")
                          ? formatDatePtBr(String(val))
                          : String(val ?? "-")}
                  </span>
                </div>
              ))}
          </div>
        </div>
      )}

      {tab === "jurisprudencia" && (
        <div className="space-y-3 text-xs leading-relaxed">
          <div className="p-3.5 rounded-md border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 space-y-1">
            <div className="font-bold uppercase text-[10px] text-sky-700">Base Legal Aplicável</div>
            <p className="font-semibold text-slate-900 dark:text-white">{trail.fullLaw}</p>
          </div>
          <div className="p-3.5 rounded-md border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 space-y-1">
            <div className="font-bold uppercase text-[10px] text-slate-500">Precedentes e Orientação TCU</div>
            <p className="text-slate-700 dark:text-slate-300">{trail.controlGuidance}</p>
          </div>
          <div className="p-3.5 rounded-md border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 space-y-1">
            <div className="font-bold uppercase text-[10px] text-slate-500">Critério Estrutural no Grafo</div>
            <code className="block text-[11px] font-mono text-slate-800 dark:text-slate-200">
              {trail.graphCriterion}
            </code>
          </div>
        </div>
      )}

      {tab === "parecer" && (
        <AIAuditReportPanel
          targetId={targetId}
          targetName={vendorName}
          onNodeClick={(nodeId) => navigate(`/app/empresa/${encodeURIComponent(nodeId)}`)}
          context={{
            target_name: vendorName,
            fornecedor_cnpj: vendorDoc,
            id_contrato: contractId,
            valor_contrato: amount,
            categoria: trail.name,
          }}
        />
      )}
    </SplitDrawer560>
  );
}
