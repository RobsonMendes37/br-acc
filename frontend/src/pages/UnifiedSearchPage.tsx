import { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router";
import { ArrowLeft, Building2, CheckCircle2, Clock, History, Network, Search, Trash2, X } from "lucide-react";
import { searchEntities } from "@/core/api/endpoints";
import type { SearchResult } from "@/core/api/types";
import {
  clearRecentEntities,
  clearRecentSearches,
  readRecentEntities,
  readRecentSearches,
  recordRecentEntity,
  recordRecentSearch,
  removeRecentEntity,
  removeRecentSearch,
  type RecentEntityItem,
  type RecentSearchItem,
} from "@/core/domain/searchHistory";
import { useAuditDataStore } from "@/core/domain/useAuditDataStore";
import { formatCnpjCpf, formatDatePtBr } from "@/core/security/lgpdMask";
import {
  Button,
  Card,
  PageHeader,
  PaginationBar,
  RiskBadge,
  StateFeedback,
  getMonochromePillClass,
} from "@/shared/ui";

const TYPE_TABS = [
  { id: "all", label: "Todos" },
  { id: "company", label: "Empresas" },
  { id: "person", label: "Pessoas" },
  { id: "contract", label: "Contratos" },
  { id: "edital", label: "Editais" },
  { id: "orgao", label: "Órgãos Públicos" },
];

const QUICK_SEARCH_SUGGESTIONS = ["Prefeitura", "Construtora", "Edital", "Silva"];

function formatEntityTypeLabel(type: string): string {
  const normalized = type.toLowerCase();
  if (normalized === "fornecedor" || normalized === "company") return "Empresa";
  if (normalized === "person" || normalized === "partner" || normalized === "servidor_federal") return "Pessoa";
  if (normalized === "contrato" || normalized === "contract") return "Contrato";
  if (normalized === "edital" || normalized === "municipalbid") return "Edital";
  if (normalized === "orgaopublico" || normalized === "publicoffice") return "Órgão Público";
  return normalized.charAt(0).toUpperCase() + normalized.slice(1);
}

function getTabLabel(typeId: string): string {
  return TYPE_TABS.find((t) => t.id === typeId)?.label ?? "Todos";
}

function normalizeMatchText(value: string): string {
  return value.trim().toLowerCase().replace(/\s+/g, " ");
}

function isExactSearchMatch(item: SearchResult, rawQuery: string): boolean {
  const qNorm = normalizeMatchText(rawQuery);
  if (!qNorm) return false;
  const nameNorm = normalizeMatchText(item.name || "");
  const razaoNorm = normalizeMatchText(String(item.properties?.razao_social || ""));
  if (nameNorm === qNorm || (razaoNorm && razaoNorm === qNorm)) {
    return true;
  }
  const qDigits = rawQuery.replace(/\D/g, "");
  const docDigits = String(item.document || item.id || "").replace(/\D/g, "");
  return qDigits.length >= 11 && docDigits === qDigits;
}

function formatLocationLine(properties?: Record<string, unknown>): string | null {
  if (!properties) return null;
  const municipio = typeof properties.municipio === "string" ? properties.municipio.trim() : "";
  const uf = typeof properties.uf === "string" ? properties.uf.trim() : "";
  if (municipio && uf) return `${municipio} / ${uf}`;
  if (municipio || uf) return municipio || uf;
  return null;
}

export function UnifiedSearchPage() {
  const navigate = useNavigate();
  const { vendors, loadMatrices } = useAuditDataStore();

  const [query, setQuery] = useState("");
  const [submittedQuery, setSubmittedQuery] = useState("");
  const [entityType, setEntityType] = useState("all");
  const [results, setResults] = useState<SearchResult[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(25);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [searched, setSearched] = useState(false);

  const [recentSearches, setRecentSearches] = useState<RecentSearchItem[]>(() => readRecentSearches());
  const [recentEntities, setRecentEntities] = useState<RecentEntityItem[]>(() => readRecentEntities());
  const requestSeqRef = useRef(0);
  const lastExecutedKeyRef = useRef<string>("");

  useEffect(() => {
    loadMatrices(false);
  }, [loadMatrices]);

  const resetToHistory = () => {
    requestSeqRef.current += 1;
    lastExecutedKeyRef.current = "";
    setQuery("");
    setSubmittedQuery("");
    setSearched(false);
    setResults([]);
    setTotal(0);
    setLoading(false);
    setError(null);
  };

  const runSearch = async (
    targetType = entityType,
    targetPage = 1,
    targetSize = pageSize,
    overrideQuery?: string,
    saveHistory = true,
  ) => {
    const q = (overrideQuery ?? query).trim();
    if (!q) {
      resetToHistory();
      return;
    }
    const key = `${q}|${targetType}|${targetPage}|${targetSize}`;
    lastExecutedKeyRef.current = key;
    const reqId = ++requestSeqRef.current;

    if (overrideQuery !== undefined) {
      setQuery(overrideQuery);
    }
    setSubmittedQuery(q);
    setEntityType(targetType);
    setLoading(true);
    setError(null);
    setSearched(true);
    setPage(targetPage);
    setPageSize(targetSize);
    try {
      const res = await searchEntities(q, targetType, targetPage, targetSize);
      if (reqId !== requestSeqRef.current) return;
      const list = res.results ?? [];
      const resolvedTotal = res.total ?? list.length;
      setResults(list);
      setTotal(resolvedTotal);
      if (saveHistory) {
        setRecentSearches(recordRecentSearch({ query: q, entityType: targetType, resultCount: resolvedTotal }));
      }
    } catch (err) {
      if (reqId !== requestSeqRef.current) return;
      setError(
        err instanceof Error && err.message
          ? err.message
          : "Não foi possível concluir a busca no momento. Tente novamente.",
      );
      setResults([]);
      setTotal(0);
    } finally {
      if (reqId === requestSeqRef.current) {
        setLoading(false);
      }
    }
  };

  useEffect(() => {
    const trimmed = query.trim();
    if (trimmed.length < 3) return;
    const nextKey = `${trimmed}|${entityType}|1|${pageSize}`;
    if (nextKey === lastExecutedKeyRef.current) return;
    const timer = setTimeout(() => {
      void runSearch(entityType, 1, pageSize, trimmed, false);
    }, 320);
    return () => clearTimeout(timer);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [query, entityType, pageSize]);

  const handleOpenEntity = (
    entity: { id: string; name: string; type: string; document?: string | null },
    destination: "empresa" | "grafo",
  ) => {
    if (submittedQuery.trim()) {
      setRecentSearches(
        recordRecentSearch({ query: submittedQuery.trim(), entityType, resultCount: total }),
      );
    }
    setRecentEntities(recordRecentEntity(entity));
    navigate(`/app/${destination}/${encodeURIComponent(entity.id)}`);
  };

  const isCompanyType = (type: string) => {
    const normalized = type.toLowerCase();
    return normalized === "fornecedor" || normalized === "company";
  };

  return (
    <div className="w-full px-4 sm:px-6 py-5 sm:py-6 space-y-5">
      <PageHeader
        icon={<Search size={20} className="text-slate-700 dark:text-slate-200" />}
        title="Busca de Entidades"
        subtitle="Pesquise empresas, pessoas, contratos, editais ou órgãos públicos pelo nome, CNPJ ou número."
      />

      <Card className="p-4 space-y-3">
        <form
          onSubmit={(e) => {
            e.preventDefault();
            void runSearch();
          }}
          className="flex flex-col sm:flex-row gap-2.5"
        >
          <div className="relative flex-1 flex items-center">
            <Search size={15} className="absolute left-3 text-slate-400 pointer-events-none" />
            <input
              type="text"
              value={query}
              onChange={(e) => {
                const next = e.target.value;
                setQuery(next);
                if (!next.trim()) {
                  requestSeqRef.current += 1;
                  lastExecutedKeyRef.current = "";
                  setSubmittedQuery("");
                  setSearched(false);
                  setResults([]);
                  setTotal(0);
                  setLoading(false);
                  setError(null);
                }
              }}
              placeholder="Digite nome da empresa, pessoa, contrato, edital ou CNPJ..."
              className="w-full h-10 pl-9 pr-9 rounded-md border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-950 text-xs text-slate-900 dark:text-slate-100"
            />
            {query && (
              <button
                type="button"
                onClick={resetToHistory}
                aria-label="Limpar busca"
                className="absolute right-2.5 h-6 w-6 inline-flex items-center justify-center rounded text-slate-400 hover:text-slate-700 dark:hover:text-slate-200 cursor-pointer"
              >
                <X size={14} />
              </button>
            )}
          </div>
          <Button type="submit" disabled={loading || !query.trim()}>
            {loading ? "Pesquisando..." : "Pesquisar"}
          </Button>
        </form>

        <div className="flex flex-wrap gap-2" role="group" aria-label="Filtrar categoria da busca">
          {TYPE_TABS.map((tab) => (
            <button
              key={tab.id}
              type="button"
              onClick={() => {
                setEntityType(tab.id);
                if (query.trim()) void runSearch(tab.id, 1, pageSize);
              }}
              className={`h-8 px-3 rounded-md border text-xs font-semibold cursor-pointer transition-colors ${getMonochromePillClass(
                entityType === tab.id,
              )}`}
            >
              {tab.label}
            </button>
          ))}
        </div>
      </Card>

      {!loading && !searched && (
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
          <Card className="lg:col-span-6 p-5 space-y-4">
            <div className="flex items-center justify-between border-b border-slate-200 dark:border-slate-800 pb-3">
              <h2 className="text-sm font-extrabold text-slate-900 dark:text-white flex items-center gap-2">
                <History size={16} className="text-slate-600 dark:text-slate-300" />
                <span>Histórico de buscas</span>
              </h2>
              {recentSearches.length > 0 && (
                <button
                  type="button"
                  onClick={() => setRecentSearches(clearRecentSearches())}
                  className="inline-flex items-center gap-1 text-[11px] font-bold text-slate-500 hover:text-slate-900 dark:hover:text-white cursor-pointer"
                >
                  <Trash2 size={12} />
                  <span>Limpar</span>
                </button>
              )}
            </div>

            {recentSearches.length === 0 ? (
              <div className="space-y-3 py-2">
                <p className="text-xs text-slate-600 dark:text-slate-400">
                  Suas pesquisas anteriores aparecerão aqui para acesso rápido.
                </p>
                <div className="space-y-1.5">
                  <div className="text-[11px] font-bold uppercase tracking-wider text-slate-500">
                    Sugestões para iniciar
                  </div>
                  <div className="flex flex-wrap gap-2">
                    {QUICK_SEARCH_SUGGESTIONS.map((term) => (
                      <button
                        key={term}
                        type="button"
                        onClick={() => void runSearch(entityType, 1, pageSize, term)}
                        className="h-7 px-2.5 rounded-md border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 hover:bg-slate-100 dark:hover:bg-slate-800 text-xs font-semibold text-slate-700 dark:text-slate-200 cursor-pointer transition-colors"
                      >
                        {term}
                      </button>
                    ))}
                  </div>
                </div>
              </div>
            ) : (
              <div className="divide-y divide-slate-100 dark:divide-slate-800">
                {recentSearches.map((item) => (
                  <div key={item.id} className="py-2.5 flex items-center justify-between gap-2">
                    <button
                      type="button"
                      onClick={() => void runSearch(item.entityType, 1, pageSize, item.query)}
                      className="min-w-0 flex-1 text-left flex items-center gap-2.5 hover:text-sky-700 dark:hover:text-sky-400 cursor-pointer"
                    >
                      <Search size={13} className="text-slate-400 shrink-0" />
                      <span className="text-xs font-bold text-slate-900 dark:text-white truncate">{item.query}</span>
                      <span className="px-2 py-0.5 rounded border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 text-[10px] font-semibold text-slate-600 dark:text-slate-300 shrink-0">
                        {getTabLabel(item.entityType)}
                      </span>
                    </button>
                    <div className="flex items-center gap-2 shrink-0">
                      <span className="font-mono text-[11px] text-slate-500 hidden sm:inline">
                        {item.resultCount.toLocaleString("pt-BR")} res. · {formatDatePtBr(item.timestamp)}
                      </span>
                      <button
                        type="button"
                        onClick={() => setRecentSearches(removeRecentSearch(item.id))}
                        aria-label="Remover busca do histórico"
                        className="h-6 w-6 inline-flex items-center justify-center rounded text-slate-400 hover:text-slate-700 dark:hover:text-slate-200 cursor-pointer"
                      >
                        <X size={13} />
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </Card>

          <Card className="lg:col-span-6 p-5 space-y-4">
            <div className="flex items-center justify-between border-b border-slate-200 dark:border-slate-800 pb-3">
              <h2 className="text-sm font-extrabold text-slate-900 dark:text-white flex items-center gap-2">
                <Clock size={16} className="text-slate-600 dark:text-slate-300" />
                <span>Pessoas e entidades consultadas</span>
              </h2>
              {recentEntities.length > 0 && (
                <button
                  type="button"
                  onClick={() => setRecentEntities(clearRecentEntities())}
                  className="inline-flex items-center gap-1 text-[11px] font-bold text-slate-500 hover:text-slate-900 dark:hover:text-white cursor-pointer"
                >
                  <Trash2 size={12} />
                  <span>Limpar</span>
                </button>
              )}
            </div>

            {recentEntities.length > 0 ? (
              <div className="divide-y divide-slate-100 dark:divide-slate-800">
                {recentEntities.map((item) => (
                  <div key={item.id} className="py-2.5 flex items-center justify-between gap-2">
                    <div className="min-w-0 flex-1">
                      <div className="flex items-center gap-2">
                        <RiskBadge level="atencao">{formatEntityTypeLabel(item.type)}</RiskBadge>
                        {item.document && (
                          <span className="font-mono text-[11px] text-slate-500 truncate">
                            {formatCnpjCpf(item.document)}
                          </span>
                        )}
                      </div>
                      <div className="text-xs font-bold text-slate-900 dark:text-white truncate mt-1">
                        {item.name}
                      </div>
                    </div>
                    <div className="flex items-center gap-1.5 shrink-0">
                      <Button size="sm" variant="outline" onClick={() => handleOpenEntity(item, "empresa")}>
                        Abrir
                      </Button>
                      <Button size="sm" variant="ghost" onClick={() => handleOpenEntity(item, "grafo")}>
                        Grafo
                      </Button>
                      <button
                        type="button"
                        onClick={() => setRecentEntities(removeRecentEntity(item.id))}
                        aria-label="Remover entidade do histórico"
                        className="h-7 w-7 inline-flex items-center justify-center rounded text-slate-400 hover:text-slate-700 dark:hover:text-slate-200 cursor-pointer"
                      >
                        <X size={13} />
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            ) : vendors.length > 0 ? (
              <div className="space-y-2.5">
                <div className="text-[11px] font-bold uppercase tracking-wider text-slate-500">
                  Acesso rápido (empresas na base)
                </div>
                <div className="divide-y divide-slate-100 dark:divide-slate-800">
                  {vendors.slice(0, 4).map((v) => {
                    const targetId = v.nodeId || v.cnpj;
                    const entity = { id: targetId, name: v.nome, type: "fornecedor", document: v.cnpj };
                    return (
                      <div key={targetId} className="py-2.5 flex items-center justify-between gap-2">
                        <div className="min-w-0 flex-1">
                          <div className="text-xs font-bold text-slate-900 dark:text-white truncate">{v.nome}</div>
                          <div className="font-mono text-[11px] text-slate-500">{formatCnpjCpf(v.cnpj)}</div>
                        </div>
                        <div className="flex items-center gap-1.5 shrink-0">
                          <Button size="sm" variant="outline" onClick={() => handleOpenEntity(entity, "empresa")}>
                            Abrir
                          </Button>
                          <Button size="sm" variant="ghost" onClick={() => handleOpenEntity(entity, "grafo")}>
                            Grafo
                          </Button>
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>
            ) : (
              <p className="text-xs text-slate-600 dark:text-slate-400 py-2">
                As empresas, pessoas e contratos que você abrir aparecerão aqui.
              </p>
            )}
          </Card>
        </div>
      )}

      {loading && <StateFeedback state="loading" />}
      {!loading && error && (
        <StateFeedback state="error" description={error} onRetry={() => runSearch(entityType, page, pageSize)} />
      )}
      {!loading && !error && searched && results.length === 0 && (
        <StateFeedback state="empty" onClearFilters={resetToHistory} />
      )}

      {!loading && !error && results.length > 0 && (
        <div className="space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-slate-600 dark:text-slate-400">
            <span>
              <strong className="font-mono text-slate-900 dark:text-white">
                {total >= 10000 ? "10.000+" : total.toLocaleString("pt-BR")}
              </strong>{" "}
              {total === 1 ? "resultado encontrado" : "resultados encontrados"} em{" "}
              <strong>{getTabLabel(entityType)}</strong>
            </span>
            <Button size="sm" variant="ghost" onClick={resetToHistory}>
              <ArrowLeft size={13} />
              <span>Voltar ao histórico</span>
            </Button>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-3.5">
            {results.map((item) => {
              const exactMatch = isExactSearchMatch(item, submittedQuery || query);
              const locationLine = formatLocationLine(item.properties);
              return (
                <Card
                  key={item.id}
                  className={`p-4 flex flex-col justify-between gap-3 transition-all hover:border-slate-400 dark:hover:border-slate-500 hover:shadow-sm ${
                    exactMatch ? "border-emerald-300 dark:border-emerald-800/80 ring-1 ring-emerald-500/15" : ""
                  }`}
                >
                  <div className="space-y-1.5">
                    <div className="flex items-center justify-between gap-2">
                      <div className="flex items-center gap-1.5 flex-wrap">
                        <RiskBadge level="atencao">{formatEntityTypeLabel(item.type)}</RiskBadge>
                        {exactMatch && (
                          <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[11px] font-semibold bg-emerald-50 text-emerald-700 border border-emerald-200 dark:bg-emerald-950/60 dark:text-emerald-300 dark:border-emerald-800">
                            <CheckCircle2 size={11} />
                            Correspondência exata
                          </span>
                        )}
                      </div>
                      <span className="font-mono text-[11px] text-slate-500">
                        {formatCnpjCpf(item.document ?? item.id)}
                      </span>
                    </div>
                    <h3 className="text-sm font-extrabold text-slate-900 dark:text-white leading-snug">{item.name}</h3>
                    {locationLine && (
                      <p className="text-xs text-slate-500 dark:text-slate-400">{locationLine}</p>
                    )}
                  </div>

                  <div className="flex items-center gap-2 pt-2 border-t border-slate-200 dark:border-slate-800">
                    <Button size="sm" onClick={() => handleOpenEntity(item, "empresa")}>
                      <Building2 size={13} />
                      <span>{isCompanyType(item.type) ? "Ver Perfil da Empresa" : "Ver detalhes"}</span>
                    </Button>
                    <Button size="sm" variant="outline" onClick={() => handleOpenEntity(item, "grafo")}>
                      <Network size={13} />
                      <span>Grafo 2D</span>
                    </Button>
                  </div>
                </Card>
              );
            })}
          </div>
          <PaginationBar
            page={page}
            pageSize={pageSize}
            totalItems={total}
            onPageChange={(p) => runSearch(entityType, p, pageSize)}
            onPageSizeChange={(sz) => runSearch(entityType, 1, sz)}
            pageSizeOptions={[10, 25, 50]}
            itemLabel="resultados"
          />
        </div>
      )}
    </div>
  );
}
