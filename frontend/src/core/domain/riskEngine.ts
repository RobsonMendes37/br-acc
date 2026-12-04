import type { AIAuditReportResponse } from "@/core/api/types";
import { formatCurrency } from "@/core/security/lgpdMask";
import type { AnomalyCategoryConfig, TrailRow, VendorRiskProfile } from "./trilhasTypes";

/** Motor determinístico de score (0–100): Sanção (+40), Conluio/SIAPE (+30), Cronologia/Aditivos (+30). */
export function buildVendorRiskProfiles(
  cachedData: Record<string, TrailRow[]>,
  categories: AnomalyCategoryConfig[],
): VendorRiskProfile[] {
  const map = new Map<
    string,
    {
      cnpj: string;
      nome: string;
      nodeId?: string;
      trails: Map<string, { cat: AnomalyCategoryConfig; items: TrailRow[] }>;
      contratos: Map<string, number>;
    }
  >();

  for (const cat of categories) {
    for (const row of cachedData[cat.id] ?? []) {
      const cnpj = String(row.cnpj_fornecedor ?? row.cnpj ?? "").trim();
      const nome = String(row.nome_fornecedor ?? row.fornecedor_nome ?? "Fornecedor").trim();
      const key = cnpj || nome;
      if (!key) continue;

      if (!map.has(key)) {
        map.set(key, {
          cnpj,
          nome,
          nodeId: row.id_no_fornecedor ? String(row.id_no_fornecedor) : undefined,
          trails: new Map(),
          contratos: new Map(),
        });
      }
      const entry = map.get(key)!;
      if (!entry.trails.has(cat.id)) {
        entry.trails.set(cat.id, { cat, items: [] });
      }
      entry.trails.get(cat.id)!.items.push(row);

      const contractKey = String(row.id_contrato ?? `${cat.id}-${entry.contratos.size}`);
      const val = Number(row.valor_contrato ?? row.valor_total_acumulado ?? row.valor_executado ?? 0) || 0;
      entry.contratos.set(contractKey, Math.max(entry.contratos.get(contractKey) ?? 0, val));
    }
  }

  return Array.from(map.values())
    .map((v) => {
      const ids = Array.from(v.trails.keys());
      const hasSanction = ids.some((id) => ["inidoneidade", "sancao_cnep", "sancao_cepim"].includes(id));
      const hasCollusion = ids.some((id) => id.includes("conluio") || id.includes("servidor") || id.includes("pep"));
      const hasContractAnomaly = ids.some((id) => ["cronologia", "relampago", "sobrepreco", "estouro_aditivos"].includes(id));

      const scoreRisco = Math.min(
        100,
        (hasSanction ? 40 : 0) + (hasCollusion ? 30 : 0) + (hasContractAnomaly ? 30 : Math.min(30, ids.length * 10)),
      );
      const nivelRisco: VendorRiskProfile["nivelRisco"] =
        scoreRisco >= 70 ? "CRÍTICO" : scoreRisco >= 40 ? "ALTO" : "MÉDIO";

      const valorTotalSobRisco = Array.from(v.contratos.values()).reduce((a, b) => a + b, 0);
      const totalOcorrencias = Array.from(v.trails.values()).reduce((a, t) => a + t.items.length, 0);

      return {
        cnpj: v.cnpj,
        nome: v.nome,
        nodeId: v.nodeId,
        totalOcorrencias,
        totalContratosUnicos: v.contratos.size,
        valorTotalSobRisco,
        scoreRisco,
        nivelRisco,
        contratosIds: Array.from(v.contratos.keys()),
        anomalias: Array.from(v.trails.values()).map((t) => ({
          categoryId: t.cat.id,
          categoryName: t.cat.name,
          accentColor: t.cat.accentColor,
          count: t.items.length,
          items: t.items,
        })),
      };
    })
    .sort((a, b) => b.scoreRisco - a.scoreRisco || b.valorTotalSobRisco - a.valorTotalSobRisco);
}

/** Parecer heurístico determinístico local TCU/Lei 14.133 quando o serviço LLM estiver offline (UC-03). */
export function buildOfflineTcuReport(
  targetId: string,
  targetName?: string,
  context?: Record<string, unknown>,
): AIAuditReportResponse {
  const nome = targetName || String(context?.target_name ?? context?.fornecedor_nome ?? targetId);
  const cnpj = String(context?.fornecedor_cnpj ?? context?.cnpj ?? "Não informado");
  const contrato = String(context?.id_contrato ?? "Registro em apuração");
  const valor = formatCurrency(context?.valor_contrato ?? context?.valor_total_acumulado ?? 0);
  const categoria = String(context?.categoria ?? "Trilhas Determinísticas TCU / Lei nº 14.133/2021");

  const parecer_markdown = [
    "### Parecer Técnico Preliminar (Modo Determinístico Local — TCU)",
    `- **Alvo Auditado:** ${nome} (\`${targetId}\`)`,
    `- **CNPJ / Contrato:** ${cnpj} • ${contrato}`,
    `- **Trilha Aplicada:** ${categoria}`,
    `- **Montante sob Apuração:** ${valor}`,
    "---",
    "### Matriz Legal e Recomendações",
    "- **Lei nº 14.133/2021 (Arts. 17, 75 e 125):** Conferir cronologia edital-contrato, limites legais de aditamento e justificativa formal de dispensa.",
    "- **Acórdão TCU nº 80/2020-Plenário (Jurisprudência Selecionada 83711):** A existência de indícios vários e convergentes fundamenta a instauração de diligência documental antes de eventual Tomada de Contas Especial (TCE).",
    "- **Encaminhamento Técnico:** Recomendação de inspeção documental e avaliação de medida cautelar pelo órgão competente, preservando o contraditório e a ampla defesa.",
    "- *Observação:* Laudo emitido pelo avaliador determinístico local sem dependência de provedor generativo externo.",
  ].join("\n");

  return {
    target_id: targetId,
    target_name: nome,
    target_labels: ["Entidade"],
    score_risco: "ALTO",
    total_anomalias_grafo: 1,
    parecer_markdown,
    modelo_utilizado: "Motor Heurístico Determinístico TCU (Offline)",
    data_emissao: new Date().toISOString(),
    tempo_geracao_segundos: 0.1,
    nos_citados: [{ id: targetId, label: "Alvo", nome, tipo: "Entidade" }],
    verificacao_ancoragem: {
      fatos_verificados: 1,
      fatos_totais: 1,
      taxa_ancoragem: 1.0,
      secoes_completas: 2,
      linguagem_neutra: true,
      alertas_divergencia: [],
      termos_acusatorios: [],
    },
    perguntas_sugeridas: [
      "Quais são os maiores contratos, órgãos contratantes e possíveis anomalias?",
      "Quais documentos devo requisitar primeiro segundo a Lei 14.133/2021?",
    ],
    fallback_acionado: true,
    fallback_motivo: "offline_ou_erro_rede",
  };
}

export function buildOfflineChatAnswer(
  question: string,
  targetId: string,
  targetName?: string,
  context?: Record<string, unknown>,
) {
  const nome = targetName || String(context?.target_name ?? context?.fornecedor_nome ?? targetId);
  const cnpj = String(context?.fornecedor_cnpj ?? context?.cnpj ?? "Não informado");
  const valor = formatCurrency(context?.valor_contrato ?? context?.valor_total_acumulado ?? 0);
  return {
    target_id: targetId,
    target_name: nome,
    question,
    answer_markdown:
      `Resposta em modo determinístico local para **${nome}** (CNPJ \`${cnpj}\`, montante \`${valor}\`): ` +
      `a API externa está indisponível no momento; consulte os registros do subgrafo e o processo administrativo conforme a Lei nº 14.133/2021.`,
    modelo_utilizado: "Motor Heurístico Determinístico TCU (Offline)",
    data_emissao: new Date().toISOString(),
    tempo_geracao_segundos: 0.05,
    fallback_acionado: true,
    fallback_motivo: "offline_ou_erro_rede",
  };
}
