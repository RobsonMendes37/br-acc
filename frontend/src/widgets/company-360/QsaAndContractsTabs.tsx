import { useMemo, useState } from "react";
import { Calendar, Clock, ExternalLink, FileCheck, FileText, Scale, ShieldAlert, Users } from "lucide-react";
import type { AnomalyItem, EntityDiagnosticResponse, TimelineEvent } from "@/core/api/types";
import { useAuditorProfileStore } from "@/core/domain/useAuditorProfileStore";
import { formatCnpjCpf, formatCurrency, formatDatePtBr } from "@/core/security/lgpdMask";
import { Button, Card, DataTable, Modal, PaginationBar, RiskBadge, type DataColumn, type RiskLevel } from "@/shared/ui";
import type { GeoContractRecord } from "./MunicipalGeoMap";
import { AIAuditReportPanel } from "../inspection-drawer/AIAuditReportPanel";

export interface QsaPartner {
  id: string;
  name: string;
  role: string;
  document?: string;
  sharedCompanies?: number;
}

function mapAnomalySeverity(gravidade: AnomalyItem["gravidade"]): RiskLevel {
  if (gravidade === "CRITICA") return "critico";
  if (gravidade === "ALTA") return "alto";
  return "medio";
}

export function QsaPartnersTab({
  partners,
  onSelectPartner,
}: {
  partners: QsaPartner[];
  onSelectPartner: (id: string) => void;
}) {
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(12);
  const totalPages = Math.max(1, Math.ceil(partners.length / pageSize));
  const safePage = Math.min(page, totalPages);
  const visiblePartners = useMemo(
    () => partners.slice((safePage - 1) * pageSize, safePage * pageSize),
    [partners, safePage, pageSize],
  );

  return (
    <Card className="p-5 space-y-4">
      <div>
        <h3 className="text-sm font-extrabold flex items-center gap-2 text-slate-900 dark:text-white">
          <Users size={15} className="text-slate-700 dark:text-slate-200" />
          <span>Quadro Societário</span>
        </h3>
        <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
          Sócios e vínculos identificados em bases públicas (documentos protegidos conforme LGPD).
        </p>
      </div>

      {partners.length === 0 ? (
        <p className="text-xs text-slate-500">Nenhum sócio identificado no subgrafo desta entidade.</p>
      ) : (
        <div className="space-y-3">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {visiblePartners.map((p) => (
              <div
                key={p.id}
                className="p-3.5 rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 hover:border-slate-400 dark:hover:border-slate-500 hover:bg-white dark:hover:bg-slate-800/70 transition-colors flex flex-col justify-between gap-2.5"
              >
                <div className="space-y-1">
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-bold text-xs text-slate-900 dark:text-white">{p.name}</span>
                    {(p.sharedCompanies ?? 0) > 1 && (
                      <RiskBadge level="alto">{p.sharedCompanies} conexões</RiskBadge>
                    )}
                  </div>
                  <div className="text-[11px] text-slate-600 dark:text-slate-400">{p.role}</div>
                  {p.document && (
                    <div className="font-mono text-[11px] text-slate-700 dark:text-slate-300">
                      Doc.: {formatCnpjCpf(p.document)}
                    </div>
                  )}
                </div>
                <Button size="sm" variant="outline" onClick={() => onSelectPartner(p.id)}>
                  Inspecionar Vínculos
                </Button>
              </div>
            ))}
          </div>
          {partners.length > pageSize && (
            <PaginationBar
              page={safePage}
              pageSize={pageSize}
              totalItems={partners.length}
              onPageChange={setPage}
              onPageSizeChange={(sz) => {
                setPageSize(sz);
                setPage(1);
              }}
              pageSizeOptions={[12, 24, 50]}
              itemLabel="sócios"
            />
          )}
        </div>
      )}
    </Card>
  );
}

export function ContractsTab({ contracts }: { contracts: GeoContractRecord[] }) {
  const { density } = useAuditorProfileStore();
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(15);
  const totalPages = Math.max(1, Math.ceil(contracts.length / pageSize));
  const safePage = Math.min(page, totalPages);
  const paginatedContracts = useMemo(
    () => contracts.slice((safePage - 1) * pageSize, safePage * pageSize),
    [contracts, safePage, pageSize],
  );

  const columns: DataColumn<GeoContractRecord>[] = useMemo(
    () => [
      {
        key: "contrato",
        header: "Objeto / Contrato",
        render: (c) => (
          <span className="font-semibold text-slate-900 dark:text-white line-clamp-2" title={c.label}>
            {c.label}
          </span>
        ),
      },
      {
        key: "local",
        header: "Município / UF",
        render: (c) => (
          <span className="font-mono text-xs text-slate-600 dark:text-slate-300 whitespace-nowrap">
            {c.municipality}/{c.uf}
          </span>
        ),
      },
      {
        key: "data",
        header: "Data",
        render: (c) => (
          <span className="font-mono text-xs text-slate-600 dark:text-slate-300 whitespace-nowrap">
            {c.date ? formatDatePtBr(c.date) : "—"}
          </span>
        ),
      },
      {
        key: "valor",
        header: "Valor",
        align: "right",
        render: (c) => (
          <span className="font-mono font-extrabold tabular-nums text-slate-900 dark:text-white whitespace-nowrap">
            {formatCurrency(c.amount)}
          </span>
        ),
      },
    ],
    [],
  );

  return (
    <Card className="p-5 space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h3 className="text-sm font-extrabold text-slate-900 dark:text-white">Contratos e Aditivos</h3>
        <span className="px-2 py-0.5 rounded-md border border-slate-200 dark:border-slate-700 bg-slate-100 dark:bg-slate-800 font-mono text-[11px] font-bold text-slate-600 dark:text-slate-300 tabular-nums">
          {contracts.length}
        </span>
      </div>

      {contracts.length === 0 ? (
        <p className="text-xs text-slate-500">Nenhum contrato vinculado no subgrafo imediato.</p>
      ) : (
        <div className="space-y-3">
          <DataTable
            columns={columns}
            rows={paginatedContracts}
            rowKey={(c) => c.id}
            density={density}
          />
          <PaginationBar
            page={safePage}
            pageSize={pageSize}
            totalItems={contracts.length}
            onPageChange={setPage}
            onPageSizeChange={(sz) => {
              setPageSize(sz);
              setPage(1);
            }}
            pageSizeOptions={[10, 15, 25, 50]}
            itemLabel="contratos"
          />
        </div>
      )}
    </Card>
  );
}

export function CorporateTimelineTab({ events }: { events: TimelineEvent[] }) {
  const [typeFilter, setTypeFilter] = useState("ALL");
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(20);

  const filteredEvents = useMemo(() => {
    const list = [...events].sort((a, b) => b.date.localeCompare(a.date));
    if (typeFilter === "ALL") return list;
    return list.filter((e) => e.entity_type.toLowerCase().includes(typeFilter.toLowerCase()));
  }, [events, typeFilter]);

  const totalPages = Math.max(1, Math.ceil(filteredEvents.length / pageSize));
  const safePage = Math.min(page, totalPages);
  const paginatedEvents = useMemo(
    () => filteredEvents.slice((safePage - 1) * pageSize, safePage * pageSize),
    [filteredEvents, safePage, pageSize],
  );

  const groupedByYear = useMemo(() => {
    const map = new Map<string, TimelineEvent[]>();
    for (const ev of paginatedEvents) {
      const yr = ev.date ? ev.date.slice(0, 4) : "Registro";
      const arr = map.get(yr) ?? [];
      arr.push(ev);
      map.set(yr, arr);
    }
    return Array.from(map.entries());
  }, [paginatedEvents]);

  return (
    <Card className="p-5 space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-200 dark:border-slate-800 pb-3">
        <div>
          <h3 className="text-sm font-extrabold flex items-center gap-2 text-slate-900 dark:text-white">
            <Clock size={15} className="text-slate-700 dark:text-slate-200" />
            <span>Linha do Tempo</span>
          </h3>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
            Contratos, alterações societárias e sanções em ordem cronológica.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <div className="flex flex-wrap gap-1.5">
            {[
              ["ALL", "Todos"],
              ["contract", "Contratos"],
              ["sanction", "Sanções"],
              ["person", "Societário"],
            ].map(([id, label]) => (
              <button
                key={id}
                type="button"
                onClick={() => {
                  setTypeFilter(id!);
                  setPage(1);
                }}
                className={`h-7 px-2.5 rounded-md border text-[11px] font-bold cursor-pointer transition-colors ${
                  typeFilter === id
                    ? "border-slate-900 bg-slate-900 text-white dark:border-white dark:bg-white dark:text-slate-950"
                    : "border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-slate-600 dark:text-slate-300 hover:bg-slate-50 dark:hover:bg-slate-800"
                }`}
              >
                {label}
              </button>
            ))}
          </div>
          <span className="px-2 py-0.5 rounded-md border border-slate-200 dark:border-slate-700 bg-slate-100 dark:bg-slate-800 font-mono text-[11px] font-bold text-slate-600 dark:text-slate-300 tabular-nums">
            {filteredEvents.length}
          </span>
        </div>
      </div>

      {groupedByYear.length === 0 ? (
        <div className="p-6 text-center text-xs text-slate-500">
          Sem eventos cronológicos registrados para o filtro selecionado.
        </div>
      ) : (
        <div className="space-y-5">
          {groupedByYear.map(([year, items]) => (
            <div key={year} className="space-y-2.5">
              <div className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md bg-slate-100 dark:bg-slate-800 font-mono text-xs font-extrabold text-slate-800 dark:text-slate-200">
                <Calendar size={12} className="text-slate-600 dark:text-slate-300" />
                <span>{year}</span>
              </div>

              <div className="space-y-2.5 border-l-2 border-slate-300 dark:border-slate-700 pl-4 ml-2">
                {items.map((ev) => {
                  const isSanction = ev.entity_type.toLowerCase().includes("sanc");
                  const val = Number(ev.properties?.valor_final ?? ev.properties?.valor ?? 0) || 0;
                  return (
                    <div
                      key={ev.id}
                      className="p-3 rounded-lg border border-slate-200 dark:border-slate-800 bg-slate-50/70 dark:bg-slate-950/60 hover:border-slate-400 dark:hover:border-slate-500 hover:bg-white dark:hover:bg-slate-800/70 transition-colors flex flex-wrap items-center justify-between gap-3 text-xs"
                    >
                      <div className="space-y-0.5 min-w-0">
                        <div className="flex items-center gap-2">
                          <span className="font-mono text-[11px] font-bold text-slate-600 dark:text-slate-300">
                            {formatDatePtBr(ev.date)}
                          </span>
                          <RiskBadge level={isSanction ? "critico" : "atencao"}>
                            {ev.entity_type}
                          </RiskBadge>
                        </div>
                        <div className="font-bold text-slate-900 dark:text-white flex items-center gap-1.5">
                          {isSanction ? (
                            <ShieldAlert size={13} className="text-red-600 shrink-0" />
                          ) : (
                            <FileText size={13} className="text-slate-500 shrink-0" />
                          )}
                          <span>{ev.label}</span>
                        </div>
                      </div>
                      {val > 0 && (
                        <span className="font-mono font-extrabold text-slate-900 dark:text-white tabular-nums">
                          {formatCurrency(val)}
                        </span>
                      )}
                    </div>
                  );
                })}
              </div>
            </div>
          ))}
          <PaginationBar
            page={safePage}
            pageSize={pageSize}
            totalItems={filteredEvents.length}
            onPageChange={setPage}
            onPageSizeChange={(sz) => {
              setPageSize(sz);
              setPage(1);
            }}
            pageSizeOptions={[10, 20, 50]}
            itemLabel="eventos"
          />
        </div>
      )}
    </Card>
  );
}

export function CguLakehouseTab({
  entityId,
  entityName,
  diagnostic,
  onNodeClick,
}: {
  entityId: string;
  entityName: string;
  diagnostic: EntityDiagnosticResponse | null;
  onNodeClick: (id: string) => void;
}) {
  const [selectedAnomaly, setSelectedAnomaly] = useState<AnomalyItem | null>(null);
  const anomalias = diagnostic?.anomalias ?? [];
  const cguFindings = diagnostic?.cgu_lakehouse?.confirmed_findings ?? [];
  const hasHybridMl = diagnostic?.score_hibrido_ml != null;
  const ensembleScore =
    diagnostic?.score_ensemble ??
    (hasHybridMl
      ? Math.min(
          100,
          Math.round((((diagnostic?.score_ponderado ?? 0) + Number(diagnostic?.score_hibrido_ml ?? 0)) / 2) * 10) / 10,
        )
      : null);
  const topFactors = (diagnostic?.ml_top_fatores ?? []).slice(0, 5);

  return (
    <div className="space-y-4">
      {hasHybridMl && (
        <Card className="p-5 space-y-3">
          <div className="flex flex-wrap items-start justify-between gap-2">
            <div>
              <h3 className="text-sm font-extrabold text-slate-900 dark:text-white">
                Priorização Híbrida Explicável (Motor v3 + L2-LogReg No-CEIS)
              </h3>
              <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
                Pontuação estrutural isolada de sanções (No-CEIS) e de rótulos CGU, treinada em 2022–2024.
              </p>
            </div>
            <RiskBadge level="neutro">Sem Vazamento</RiskBadge>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
            <div className="p-3 rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950">
              <div className="text-[10px] font-bold uppercase text-slate-500">Motor v3 (Regras)</div>
              <div className="font-mono text-base font-extrabold text-slate-900 dark:text-white tabular-nums mt-0.5">
                {diagnostic?.score_ponderado ?? 0}/100
              </div>
            </div>
            <div className="p-3 rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950">
              <div className="text-[10px] font-bold uppercase text-slate-500">L2-LogReg (ML Híbrido)</div>
              <div className="font-mono text-base font-extrabold text-slate-900 dark:text-white tabular-nums mt-0.5">
                {diagnostic?.score_hibrido_ml}/100
              </div>
              {diagnostic?.score_hibrido_ml_calibrado != null && (
                <div className="text-[11px] font-mono text-slate-500 dark:text-slate-400 mt-0.5">
                  Prob. calibrada (Elkan): {diagnostic.score_hibrido_ml_calibrado}%
                </div>
              )}
            </div>
            <div className="p-3 rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950">
              <div className="text-[10px] font-bold uppercase text-slate-500">
                Ensemble Validado (0,5·v3 + 0,5·ML)
              </div>
              <div className="font-mono text-base font-extrabold text-slate-900 dark:text-white tabular-nums mt-0.5">
                {ensembleScore}/100
              </div>
            </div>
          </div>

          {topFactors.length > 0 && (
            <div className="space-y-1.5 pt-2 border-t border-slate-200 dark:border-slate-800">
              <div className="text-[10px] font-bold uppercase text-slate-500">
                Principais Fatores Explicativos (Log-Odds)
              </div>
              <div className="space-y-1">
                {topFactors.map((f) => {
                  const contrib = Number(f.contribuicao_logit || 0);
                  const pos = contrib >= 0;
                  return (
                    <div
                      key={f.feature}
                      className="flex flex-wrap items-center justify-between gap-2 px-2.5 py-1.5 rounded-md border border-slate-200 dark:border-slate-800 bg-slate-50/70 dark:bg-slate-950/60 text-xs"
                    >
                      <span className="font-semibold text-slate-800 dark:text-slate-200">{f.label}</span>
                      <div className="flex items-center gap-3 font-mono text-[11px] tabular-nums">
                        <span className="text-slate-500 dark:text-slate-400">val={f.valor}</span>
                        <span
                          className={`font-bold ${
                            pos ? "text-red-700 dark:text-red-400" : "text-emerald-700 dark:text-emerald-400"
                          }`}
                        >
                          {pos ? "+" : ""}
                          {contrib.toFixed(2)} log-odds
                        </span>
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          )}
        </Card>
      )}
      {cguFindings.length > 0 && (
        <Card className="p-5 space-y-3 border-emerald-200 dark:border-emerald-900/50">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h3 className="text-sm font-extrabold flex items-center gap-2 text-slate-900 dark:text-white">
                <FileCheck size={15} className="text-emerald-700 dark:text-emerald-400" />
                <span>Constatações Documentais CGU (Citações Verificadas)</span>
              </h3>
              <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
                Registros oficiais auditados em relatórios da CGU com extração literal conferida no documento original.
              </p>
            </div>
            <RiskBadge level="critico">{cguFindings.length} relatório(s) CGU</RiskBadge>
          </div>

          <div className="space-y-2.5">
            {cguFindings.map((cf) => (
              <div
                key={`${cf.report_id}-${cf.cnpj}`}
                className="p-3.5 rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 text-xs space-y-2"
              >
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="font-mono font-extrabold text-slate-900 dark:text-white">
                      Relatório #{cf.report_id}
                    </span>
                    <RiskBadge level="critico">{cf.entity_role_llm}</RiskBadge>
                    {cf.quote_verified && <RiskBadge level="limpo">Citação Verificada</RiskBadge>}
                  </div>
                  {cf.damage_brl > 0 && (
                    <span className="font-mono font-extrabold text-red-700 dark:text-red-400 tabular-nums">
                      Dano: {formatCurrency(cf.damage_brl)}
                    </span>
                  )}
                </div>
                <div className="font-semibold text-slate-800 dark:text-slate-200">
                  {cf.title} {cf.audited_unit ? `• ${cf.audited_unit}` : ""} {cf.uf ? `(${cf.uf}/${cf.published_year ?? ""})` : ""}
                </div>
                {cf.literal_quote && (
                  <blockquote className="pl-3 border-l-2 border-slate-400 dark:border-slate-600 italic text-slate-700 dark:text-slate-300">
                    “{cf.literal_quote}”
                  </blockquote>
                )}
                {cf.judge_rationale && (
                  <div className="text-[11px] text-slate-600 dark:text-slate-400">
                    <span className="font-bold">Fundamento da auditoria:</span> {cf.judge_rationale}
                  </div>
                )}
              </div>
            ))}
          </div>
        </Card>
      )}

      <Card className="p-5 space-y-3">
        <div>
          <h3 className="text-sm font-extrabold flex items-center gap-2 text-slate-900 dark:text-white">
            <FileCheck size={15} className="text-slate-700 dark:text-slate-200" />
            <span>Cruzamento com Relatórios da CGU</span>
          </h3>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
            Clique em um apontamento para comparar o indício do sistema com os registros da CGU.
          </p>
        </div>

        {anomalias.length === 0 ? (
          <p className="text-xs text-slate-600 dark:text-slate-400">
            Nenhuma ocorrência crítica de CEIS/CNEP ou auditoria CGU pendente no subgrafo imediato para {entityName}.
          </p>
        ) : (
          <div className="space-y-2">
            {anomalias.map((a) => (
              <button
                key={a.id}
                type="button"
                onClick={() => setSelectedAnomaly(a)}
                className="w-full text-left p-3.5 rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 hover:border-slate-400 dark:hover:border-slate-500 hover:bg-white dark:hover:bg-slate-900 transition-colors text-xs space-y-1.5 cursor-pointer"
              >
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex flex-wrap items-center gap-2 min-w-0">
                    <span className="font-extrabold text-slate-900 dark:text-white">{a.titulo}</span>
                    <RiskBadge level={mapAnomalySeverity(a.gravidade)}>{a.gravidade}</RiskBadge>
                  </div>
                  <span className="font-semibold text-[11px] text-slate-700 dark:text-slate-300 shrink-0">
                    Comparar achado →
                  </span>
                </div>
                <p className="text-slate-600 dark:text-slate-300">{a.explicacao_fato}</p>
                <div className="font-mono text-[11px] text-slate-500 dark:text-slate-400">{a.fundamentacao_legal}</div>
              </button>
            ))}
          </div>
        )}
      </Card>

      <Modal
        open={Boolean(selectedAnomaly)}
        onClose={() => setSelectedAnomaly(null)}
        maxWidth="2xl"
        icon={<Scale size={17} className="text-slate-700 dark:text-slate-200" />}
        title={selectedAnomaly?.titulo ?? "Comparação de Achado"}
        subtitle={
          selectedAnomaly
            ? `${entityName} • Tipologia ${selectedAnomaly.tipo}`
            : undefined
        }
        footer={
          <Button variant="outline" size="sm" onClick={() => setSelectedAnomaly(null)}>
            Fechar comparação
          </Button>
        }
      >
        {selectedAnomaly && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
            <div className="p-4 rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 space-y-3">
              <div className="flex items-center justify-between gap-2 border-b border-slate-200 dark:border-slate-800 pb-2">
                <span className="text-[11px] font-extrabold uppercase tracking-wider text-slate-700 dark:text-slate-200">
                  Achado no Sistema BR-ACC Audit
                </span>
                <RiskBadge level={mapAnomalySeverity(selectedAnomaly.gravidade)}>
                  {selectedAnomaly.gravidade}
                </RiskBadge>
              </div>

              <div className="space-y-1">
                <div className="text-[10px] font-bold uppercase text-slate-500">Título da Ocorrência</div>
                <div className="font-bold text-slate-900 dark:text-white">{selectedAnomaly.titulo}</div>
              </div>

              <div className="space-y-1">
                <div className="text-[10px] font-bold uppercase text-slate-500">Síntese Fática</div>
                <p className="text-slate-700 dark:text-slate-300 leading-relaxed">
                  {selectedAnomaly.explicacao_fato}
                </p>
              </div>

              <div className="space-y-1.5">
                <div className="text-[10px] font-bold uppercase text-slate-500">
                  Nós Envolvidos ({selectedAnomaly.nos_envolvidos.length})
                </div>
                {selectedAnomaly.nos_envolvidos.length === 0 ? (
                  <p className="text-slate-500">Nenhum nó auxiliar associado.</p>
                ) : (
                  <div className="flex flex-wrap gap-1.5">
                    {selectedAnomaly.nos_envolvidos.map((nodeId) => (
                      <button
                        key={nodeId}
                        type="button"
                        onClick={() => {
                          setSelectedAnomaly(null);
                          onNodeClick(nodeId);
                        }}
                        className="inline-flex items-center gap-1 px-2 py-1 rounded-md border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 font-mono text-[11px] font-semibold text-slate-800 dark:text-slate-200 hover:bg-slate-100 dark:hover:bg-slate-800 cursor-pointer"
                      >
                        <span>{nodeId}</span>
                        <ExternalLink size={10} />
                      </button>
                    ))}
                  </div>
                )}
              </div>
            </div>

            <div className="p-4 rounded-xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 space-y-3">
              <div className="flex items-center justify-between gap-2 border-b border-slate-200 dark:border-slate-800 pb-2">
                <span className="text-[11px] font-extrabold uppercase tracking-wider text-slate-700 dark:text-slate-200">
                  Enquadramento e Base CGU
                </span>
                <span className="font-mono text-[11px] font-bold text-slate-600 dark:text-slate-300">
                  {selectedAnomaly.tipo}
                </span>
              </div>

              <div className="space-y-1">
                <div className="text-[10px] font-bold uppercase text-slate-500">Fundamentação Legal</div>
                <div className="p-2.5 rounded-lg border border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950 font-mono text-[11px] text-slate-800 dark:text-slate-200">
                  {selectedAnomaly.fundamentacao_legal}
                </div>
              </div>

              <div className="space-y-1.5">
                <div className="text-[10px] font-bold uppercase text-slate-500">
                  Conferência Documental Recomendada
                </div>
                <p className="text-slate-700 dark:text-slate-300 leading-relaxed">
                  Confronte o identificador da entidade e os números de processo administrativo junto aos relatórios
                  oficiais da CGU (SFC) e aos cadastros de sanções (CEIS/CNEP) para validar vigência, abrangência do
                  impedimento e eventual sobreposição com aditivos contratuais.
                </p>
              </div>
            </div>
          </div>
        )}
      </Modal>

      <AIAuditReportPanel targetId={entityId} targetName={entityName} onNodeClick={onNodeClick} />
    </div>
  );
}
