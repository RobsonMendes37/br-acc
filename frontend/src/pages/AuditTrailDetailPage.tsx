import { useEffect, useMemo, useState } from "react";
import { useNavigate, useParams } from "react-router";
import { ArrowLeft, Download, ExternalLink, Scale, Search, ShieldCheck } from "lucide-react";
import { CATEGORIES, CATEGORY_BY_ID } from "@/core/domain/trilhasCatalog";
import { CATEGORY_WEIGHTS } from "@/core/domain/scoreFormula";
import type { TrailRow } from "@/core/domain/trilhasTypes";
import { useAuditDataStore } from "@/core/domain/useAuditDataStore";
import { useAuditorProfileStore } from "@/core/domain/useAuditorProfileStore";
import { buildForensicCsv, downloadCsvFile } from "@/core/domain/csvExporter";
import { formatCnpjCpf, formatCurrency } from "@/core/security/lgpdMask";
import { Button, Card, DataTable, PaginationBar, RiskBadge, StateFeedback, type DataColumn } from "@/shared/ui";
import { ForensicCsvExportModal } from "@/widgets/inspection-drawer/ForensicCsvExportModal";
import { InspectionDrawer560 } from "@/widgets/inspection-drawer/InspectionDrawer560";
import { LegalBasisModal } from "@/widgets/trails/LegalBasisModal";

const OBJECTIVE_VALUE_CUTS = [
  { label: "Valor mín: Todos", value: 0 },
  { label: "> R$ 100 mil", value: 100_000 },
  { label: "> R$ 1 milhão", value: 1_000_000 },
  { label: "> R$ 10 milhões", value: 10_000_000 },
];

const SEARCHABLE_TRAIL_ROW_KEYS = [
  "id_contrato",
  "id_edital",
  "nome_fornecedor",
  "fornecedor_nome",
  "cnpj_fornecedor",
  "cnpj",
  "orgao_nome",
  "nome_orgao",
  "objeto",
  "objeto_contrato",
  "punicao",
] as const;

/**
 * Verifica em O(k) se uma ocorrência de trilha corresponde ao termo pesquisado sem serializar o objeto em JSON.
 */
function matchesTrailRowQuery(row: TrailRow, query: string): boolean {
  for (const key of SEARCHABLE_TRAIL_ROW_KEYS) {
    const val = row[key];
    if (val !== undefined && val !== null && String(val).toLowerCase().includes(query)) {
      return true;
    }
  }
  return false;
}

export function AuditTrailDetailPage() {
  const { trailId = "cronologia" } = useParams<{ trailId: string }>();
  const navigate = useNavigate();
  const { counts, trailRows, loadingTrail, error, loadTrailRows } = useAuditDataStore();
  const { density } = useAuditorProfileStore();

  const trail = useMemo(
    () => CATEGORY_BY_ID.get(trailId) ?? CATEGORIES[0]!,
    [trailId],
  );

  const [search, setSearch] = useState("");
  const [minVal, setMinVal] = useState(0);
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(25);
  const [legalOpen, setLegalOpen] = useState(false);
  const [selectedRow, setSelectedRow] = useState<TrailRow | null>(null);
  const [exportOpen, setExportOpen] = useState(false);

  useEffect(() => {
    setPage(1);
    loadTrailRows(trail.id);
  }, [trail.id, loadTrailRows]);

  const rows = useMemo(() => trailRows[trail.id] ?? [], [trailRows, trail.id]);

  const filtered = useMemo(() => {
    const q = search.trim().toLowerCase();
    return rows.filter((r) => {
      const amount = Number(r.valor_contrato ?? r.valor_total_acumulado ?? 0) || 0;
      if (amount < minVal) return false;
      if (!q) return true;
      return matchesTrailRowQuery(r, q);
    });
  }, [rows, search, minVal]);

  const totalPages = Math.max(1, Math.ceil(filtered.length / pageSize));
  const safePage = Math.min(page, totalPages);
  const paginatedRows = useMemo(
    () => filtered.slice((safePage - 1) * pageSize, safePage * pageSize),
    [filtered, safePage, pageSize],
  );
  const indexedTotal = counts[trail.id] ?? rows.length;

  const columns: DataColumn<TrailRow>[] = [
    {
      key: "id_contrato",
      header: "Contrato / Registro",
      render: (r) => <span className="font-mono font-bold">{String(r.id_contrato ?? r.id_edital ?? "-")}</span>,
    },
    {
      key: "nome_fornecedor",
      header: "Fornecedor / Entidade",
      render: (r) => (
        <div>
          <div className="font-semibold text-slate-900 dark:text-white">
            {String(r.nome_fornecedor ?? r.fornecedor_nome ?? "Fornecedor")}
          </div>
          <div className="font-mono text-[11px] text-slate-500">
            {formatCnpjCpf(r.cnpj_fornecedor ?? r.cnpj)}
          </div>
        </div>
      ),
    },
    {
      key: "orgao",
      header: "Órgão Contratante",
      render: (r) => <span className="text-slate-700 dark:text-slate-300">{String(r.orgao_nome ?? r.nome_orgao ?? "PNCP Federal")}</span>,
    },
    {
      key: "valor",
      header: "Valor",
      align: "right",
      render: (r) => (
        <span className="font-mono font-bold tabular-nums">
          {formatCurrency(r.valor_contrato ?? r.valor_total_acumulado ?? r.valor_executado ?? 0)}
        </span>
      ),
    },
    {
      key: "sev",
      header: "Indício",
      render: () => <RiskBadge level="critico">{trail.tag}</RiskBadge>,
    },
  ];

  return (
    <div className="h-full flex min-h-0">
      <div className="flex-1 min-w-0 overflow-y-auto px-4 sm:px-6 py-5 sm:py-6 space-y-4">
        <nav aria-label="Breadcrumb" className="flex items-center gap-2 text-xs text-slate-500">
          <button
            type="button"
            onClick={() => navigate("/app/trilhas")}
            className="hover:text-sky-700 font-semibold cursor-pointer inline-flex items-center gap-1"
          >
            <ArrowLeft size={13} />
            <span>Trilhas de Auditoria</span>
          </button>
          <span>/</span>
          <span className="font-bold text-slate-900 dark:text-white truncate">{trail.name}</span>
        </nav>

        <Card className="p-4 space-y-3">
          <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-3">
            <div className="space-y-1">
              <div className="flex items-center gap-2">
                <RiskBadge level="critico">{trail.tag}</RiskBadge>
                <span className="text-xs font-mono text-slate-500">{trail.legalBasis}</span>
              </div>
              <h1 className="text-lg font-extrabold text-slate-900 dark:text-white">{trail.name}</h1>
              <p className="text-xs text-slate-600 dark:text-slate-400">{trail.detailedDescription}</p>
            </div>
            <div className="flex flex-wrap items-center gap-2 shrink-0">
              <Button variant="outline" onClick={() => setLegalOpen(true)}>
                <Scale size={13} />
                <span>Ver Lei & Acórdão</span>
              </Button>
              <Button variant="outline" onClick={() => setExportOpen(true)}>
                <Download size={13} />
                <span>Exportar CSV</span>
              </Button>
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-3 pt-3 border-t border-slate-200 dark:border-slate-800 text-xs">
            <div className="p-3 rounded-lg border border-slate-200 dark:border-slate-700 border-l-4 border-l-slate-900 dark:border-l-slate-200 bg-slate-50/70 dark:bg-slate-950 space-y-1">
              <div className="text-[10px] font-bold uppercase tracking-wider text-slate-500">
                Dispositivo Legal Aplicável
              </div>
              <p className="font-semibold text-slate-900 dark:text-white leading-relaxed">{trail.fullLaw}</p>
            </div>
            <div className="p-3 rounded-lg border border-slate-200 dark:border-slate-700 border-l-4 border-l-amber-500 bg-slate-50/70 dark:bg-slate-950 space-y-1">
              <div className="text-[10px] font-bold uppercase tracking-wider text-slate-500">
                Jurisprudência & Acórdãos TCU
              </div>
              <p className="font-medium text-slate-800 dark:text-slate-200 leading-relaxed">
                {trail.controlGuidance}
              </p>
            </div>
          </div>

          {trail.legalSources && trail.legalSources.length > 0 && (
            <div className="flex flex-wrap items-center gap-1.5 pt-1 text-[11px]">
              <span className="inline-flex items-center gap-1 font-bold text-slate-600 dark:text-slate-300 mr-1">
                <ShieldCheck size={12} className="text-emerald-600 dark:text-emerald-400" />
                <span>Fontes Oficiais:</span>
              </span>
              {trail.legalSources.map((src) => (
                <a
                  key={`${src.kind}-${src.url}-${src.label}`}
                  href={src.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center gap-1 px-2 py-0.5 rounded border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 text-sky-700 dark:text-sky-300 hover:bg-sky-50 dark:hover:bg-slate-800 transition-colors"
                >
                  <span>{src.label}</span>
                  <ExternalLink size={10} />
                </a>
              ))}
            </div>
          )}
        </Card>

        <Card className="p-3.5 flex flex-wrap items-center gap-2.5">
          <div className="relative flex-1 min-w-[200px] flex items-center">
            <Search size={14} className="absolute left-3 text-slate-400" />
            <input
              value={search}
              onChange={(e) => {
                setSearch(e.target.value);
                setPage(1);
              }}
              placeholder="Buscar fornecedor, CNPJ/CPF ou contrato..."
              className="w-full h-9 pl-9 pr-3 rounded-md border border-slate-300 bg-white dark:bg-slate-950 text-xs"
            />
          </div>
          <select
            value={minVal}
            onChange={(e) => {
              setMinVal(Number(e.target.value));
              setPage(1);
            }}
            className="h-9 px-3 rounded-md border border-slate-300 bg-white dark:bg-slate-950 text-xs font-semibold"
          >
            {OBJECTIVE_VALUE_CUTS.map((cut) => (
              <option key={cut.value} value={cut.value}>
                {cut.label}
              </option>
            ))}
          </select>
        </Card>

        {indexedTotal > rows.length && rows.length > 0 && (
          <div className="px-3.5 py-2 rounded-lg border border-slate-200 dark:border-slate-700 border-l-4 border-l-slate-900 dark:border-l-slate-300 bg-white dark:bg-slate-900 text-[11px] text-slate-700 dark:text-slate-300 shadow-2xs">
            Exibindo as primeiras <strong>{rows.length.toLocaleString("pt-BR")}</strong> de{" "}
            <strong>{indexedTotal.toLocaleString("pt-BR")}</strong> ocorrências indexadas nesta trilha. Use{" "}
            <strong>Exportar CSV</strong> para extração integral.
          </div>
        )}

        {loadingTrail && rows.length === 0 ? (
          <StateFeedback state="loading" />
        ) : error && rows.length === 0 ? (
          <StateFeedback state="error" description={error} onRetry={() => loadTrailRows(trail.id)} />
        ) : filtered.length === 0 ? (
          <StateFeedback
            state="empty"
            onClearFilters={() => {
              setSearch("");
              setMinVal(0);
              setPage(1);
            }}
          />
        ) : (
          <div className="space-y-3">
            <DataTable
              columns={columns}
              rows={paginatedRows}
              density={density}
              rowKey={(r) => String(r.id_contrato ?? r.cnpj_fornecedor ?? Math.random())}
              selectedKey={
                selectedRow ? String(selectedRow.id_contrato ?? selectedRow.cnpj_fornecedor) : null
              }
              onRowClick={setSelectedRow}
            />
            <PaginationBar
              page={safePage}
              pageSize={pageSize}
              totalItems={filtered.length}
              onPageChange={setPage}
              onPageSizeChange={(sz) => {
                setPageSize(sz);
                setPage(1);
              }}
              itemLabel="ocorrências"
            />
          </div>
        )}
      </div>

      <LegalBasisModal
        category={legalOpen ? trail : null}
        occurrencesCount={indexedTotal}
        weightPoints={CATEGORY_WEIGHTS[trail.id] ?? 15}
        onClose={() => setLegalOpen(false)}
      />

      <InspectionDrawer560
        open={Boolean(selectedRow)}
        onClose={() => setSelectedRow(null)}
        row={selectedRow}
        trail={trail}
      />

      <ForensicCsvExportModal
        open={exportOpen}
        onClose={() => setExportOpen(false)}
        defaultFilename={`trilha_${trail.id}.csv`}
        totalRecords={filtered.length}
        availableColumns={[
          { key: "id_contrato", label: "ID Contrato PNCP" },
          { key: "cnpj_fornecedor", label: "CNPJ/CPF (Mascarado LGPD)" },
          { key: "nome_fornecedor", label: "Razão Social" },
          { key: "valor_contrato", label: "Valor (R$)" },
        ]}
        onConfirm={({ filename, delimiter, auditNote }) => {
          const csv = buildForensicCsv(
            filtered,
            [
              { key: "id_contrato", label: "Contrato", getValue: (r) => String(r.id_contrato ?? "") },
              { key: "cnpj_fornecedor", label: "Documento", getValue: (r) => String(r.cnpj_fornecedor ?? "") },
              { key: "nome_fornecedor", label: "Fornecedor", getValue: (r) => String(r.nome_fornecedor ?? "") },
              { key: "valor_contrato", label: "Valor", getValue: (r) => Number(r.valor_contrato ?? 0) },
            ],
            { filename, delimiter, auditNote },
          );
          downloadCsvFile(csv, filename);
        }}
      />
    </div>
  );
}
