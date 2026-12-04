import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { useNavigate, useParams } from "react-router";
import { AlertTriangle, Building2, Camera, Expand, EyeOff, Network, Pin, RefreshCw, Search, Star } from "lucide-react";
import { getBatchDiagnostics, getGraphData, searchEntities } from "@/core/api/endpoints";
import type { BatchDiagnosticItem, GraphData, GraphEdge, GraphNode, SearchResult } from "@/core/api/types";
import { CACHE_TTL_MS, useAuditDataStore } from "@/core/domain/useAuditDataStore";
import { useAuditorProfileStore } from "@/core/domain/useAuditorProfileStore";
import { Button, Card, RiskBadge, StateFeedback } from "@/shared/ui";
import { CytoscapeGraphCanvas, type CytoscapeGraphActions } from "@/widgets/graph/CytoscapeGraphCanvas";
import { AIAuditReportPanel } from "@/widgets/inspection-drawer/AIAuditReportPanel";

const MAX_PROGRESSIVE_NODES = 160;
const MAX_FRONTIER_EXPANSIONS = 8;

function computeBfsHopLevels(centerId: string, nodes: GraphNode[], edges: GraphEdge[]): Record<string, number> {
  const levels: Record<string, number> = {};
  if (!centerId || nodes.length === 0) return levels;

  const adj = new Map<string, string[]>();
  for (const e of edges) {
    if (!adj.has(e.source)) adj.set(e.source, []);
    if (!adj.has(e.target)) adj.set(e.target, []);
    adj.get(e.source)!.push(e.target);
    adj.get(e.target)!.push(e.source);
  }

  const queue: string[] = [centerId];
  levels[centerId] = 0;

  let idx = 0;
  while (idx < queue.length) {
    const curr = queue[idx++]!;
    const dist = levels[curr] ?? 0;
    for (const nb of adj.get(curr) ?? []) {
      if (levels[nb] === undefined) {
        levels[nb] = Math.min(3, dist + 1);
        queue.push(nb);
      }
    }
  }

  for (const n of nodes) {
    if (levels[n.id] === undefined) levels[n.id] = 1;
  }
  return levels;
}

function priorityRankForFrontier(nodeType: string): number {
  const t = nodeType.toLowerCase();
  if (t.includes("company") || t.includes("fornecedor")) return 5;
  if (t.includes("person") || t.includes("servidor")) return 4;
  if (t.includes("sanction") || t.includes("sancao")) return 3;
  if (t.includes("edital") || t.includes("contract") || t.includes("contrato")) return 2;
  return 1;
}

export function GraphConluioExplorerPage() {
  const { entityId = "" } = useParams<{ entityId: string }>();
  const navigate = useNavigate();
  const graphActionsRef = useRef<CytoscapeGraphActions | null>(null);
  const abortRef = useRef<AbortController | null>(null);

  const { vendors, contracts, graphCache, loadMatrices, setGraphCacheEntry } = useAuditDataStore();
  const { favoriteEntityIds, toggleFavoriteEntity } = useAuditorProfileStore();

  const [depth, setDepth] = useState(2);
  const [scope, setScope] = useState<"all" | "favorites" | "anomalous">("all");
  const [graphData, setGraphData] = useState<GraphData | null>(null);
  const [anomaliesByNode, setAnomaliesByNode] = useState<Record<string, BatchDiagnosticItem>>({});
  const [loading, setLoading] = useState(Boolean(entityId));
  const [expandingLayer3, setExpandingLayer3] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [selectedNode, setSelectedNode] = useState<GraphNode | null>(null);
  const [selectedEdge, setSelectedEdge] = useState<GraphEdge | null>(null);
  const [hiddenIds, setHiddenIds] = useState<Set<string>>(new Set());
  const [quickQuery, setQuickQuery] = useState("");
  const [searchResults, setSearchResults] = useState<SearchResult[]>([]);

  useEffect(() => {
    loadMatrices(false);
  }, [loadMatrices]);

  const realCandidates = useMemo(() => {
    const items: Array<{ id: string; label: string }> = [];
    for (const v of vendors.slice(0, 12)) {
      const id = v.nodeId || v.cnpj;
      if (id) items.push({ id, label: `${v.nome} (${v.cnpj || id})` });
    }
    if (items.length === 0) {
      for (const c of contracts.slice(0, 8)) {
        const id = c.nodeId || c.fornecedorCnpj;
        if (id) items.push({ id, label: `${c.fornecedorNome} (${c.fornecedorCnpj})` });
      }
    }
    return items;
  }, [vendors, contracts]);

  const effectiveEntityId = entityId || realCandidates[0]?.id || "";

  const fetchGraph = useCallback(
    async (targetId = effectiveEntityId, hop = depth, force = false) => {
      if (!targetId) {
        setLoading(false);
        return;
      }

      const cacheKey = `${targetId}:${hop}`;
      const cached = graphCache[cacheKey];
      if (!force && cached && Date.now() - cached.loadedAt < CACHE_TTL_MS) {
        setGraphData(cached.data);
        setError(null);
        setLoading(false);
        setExpandingLayer3(false);
        return;
      }

      abortRef.current?.abort();
      const controller = new AbortController();
      abortRef.current = controller;

      setLoading(true);
      setExpandingLayer3(hop === 3);
      setError(null);

      try {
        if (hop < 3) {
          const res = await getGraphData(targetId, hop, undefined, controller.signal);
          if (controller.signal.aborted) return;
          setGraphData(res);
          setGraphCacheEntry(cacheKey, res);
          return;
        }

        // 3º Grau Progressivo: usa depth=2 em cache (ou fallback depth=1) e expande até 8 nós de fronteira em paralelo
        let baseGraph = !force ? graphCache[`${targetId}:2`]?.data : undefined;
        if (!baseGraph) {
          try {
            baseGraph = await getGraphData(targetId, 2, undefined, controller.signal);
            setGraphCacheEntry(`${targetId}:2`, baseGraph);
          } catch {
            baseGraph = await getGraphData(targetId, 1, undefined, controller.signal);
          }
        }
        if (controller.signal.aborted) return;

        const baseCenter = baseGraph.center_id || targetId;
        const baseLevels = computeBfsHopLevels(baseCenter, baseGraph.nodes, baseGraph.edges);
        const maxFoundHop = Math.max(0, ...Object.values(baseLevels));
        const frontierPool = baseGraph.nodes
          .filter((n) => n.id !== baseCenter && (baseLevels[n.id] ?? 1) === Math.max(1, maxFoundHop))
          .sort((a, b) => priorityRankForFrontier(b.type) - priorityRankForFrontier(a.type))
          .slice(0, MAX_FRONTIER_EXPANSIONS);

        const nodeMap = new Map<string, GraphNode>();
        const edgeMap = new Map<string, GraphEdge>();
        for (const n of baseGraph.nodes) nodeMap.set(n.id, n);
        for (const e of baseGraph.edges) edgeMap.set(e.id || `${e.source}->${e.target}:${e.type}`, e);

        if (frontierPool.length > 0 && nodeMap.size < MAX_PROGRESSIVE_NODES) {
          const expansions = await Promise.allSettled(
            frontierPool.map((fn) => getGraphData(fn.id, 1, undefined, controller.signal)),
          );
          if (controller.signal.aborted) return;

          for (const exp of expansions) {
            if (exp.status !== "fulfilled") continue;
            for (const n of exp.value.nodes) {
              if (!nodeMap.has(n.id) && nodeMap.size < MAX_PROGRESSIVE_NODES) {
                nodeMap.set(n.id, n);
              }
            }
            for (const e of exp.value.edges) {
              if (nodeMap.has(e.source) && nodeMap.has(e.target)) {
                edgeMap.set(e.id || `${e.source}->${e.target}:${e.type}`, e);
              }
            }
          }
        }

        const merged: GraphData = {
          center_id: baseCenter,
          nodes: Array.from(nodeMap.values()),
          edges: Array.from(edgeMap.values()),
        };
        setGraphData(merged);
        setGraphCacheEntry(cacheKey, merged);
      } catch (err) {
        if (controller.signal.aborted) return;
        setError(err instanceof Error ? err.message : "Entidade não localizada no grafo Neo4j.");
      } finally {
        if (!controller.signal.aborted) {
          setLoading(false);
          setExpandingLayer3(false);
        }
      }
    },
    [effectiveEntityId, depth, graphCache, setGraphCacheEntry],
  );

  useEffect(() => {
    if (effectiveEntityId) {
      void fetchGraph(effectiveEntityId, depth, false);
    } else {
      setLoading(false);
    }
    return () => {
      abortRef.current?.abort();
    };
  }, [effectiveEntityId, depth]); // eslint-disable-line react-hooks/exhaustive-deps

  // Enriquecimento automático de anomalias via POST /api/v1/tcc/diagnostico/batch
  useEffect(() => {
    if (!graphData?.nodes?.length) {
      setAnomaliesByNode({});
      return;
    }

    let alive = true;
    const candidates = [...graphData.nodes]
      .sort((a, b) => priorityRankForFrontier(b.type) - priorityRankForFrontier(a.type))
      .slice(0, 50);

    const lookupPairs: Array<{ nodeId: string; lookupKey: string }> = candidates.map((n) => ({
      nodeId: n.id,
      lookupKey: n.document_id || n.id,
    }));

    const uniqueKeys = Array.from(new Set(lookupPairs.map((p) => p.lookupKey)));
    if (uniqueKeys.length === 0) return;

    getBatchDiagnostics(uniqueKeys)
      .then((res) => {
        if (!alive || !res) return;
        const mapped: Record<string, BatchDiagnosticItem> = {};
        for (const n of graphData.nodes) {
          const item = res[n.id] ?? (n.document_id ? res[n.document_id] : undefined);
          if (item && item.total_anomalias > 0) {
            mapped[n.id] = item;
          }
        }
        setAnomaliesByNode(mapped);
      })
      .catch(() => {
        if (alive) setAnomaliesByNode({});
      });

    return () => {
      alive = false;
    };
  }, [graphData]);

  const handleQuickSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    const q = quickQuery.trim();
    if (!q) return;
    try {
      const res = await searchEntities(q, undefined, 1, 6);
      if (res.results?.length === 1) {
        setSearchResults([]);
        navigate(`/app/grafo/${encodeURIComponent(res.results[0]!.id)}`);
      } else {
        setSearchResults(res.results ?? []);
      }
    } catch {
      setSearchResults([]);
    }
  };

  const resolvedCenterId = graphData?.center_id || effectiveEntityId;

  const hopLevels = useMemo(() => {
    if (!graphData) return {};
    return computeBfsHopLevels(resolvedCenterId, graphData.nodes, graphData.edges);
  }, [graphData, resolvedCenterId]);

  const graphInput = useMemo(() => {
    if (!graphData) return { nodes: [] as GraphNode[], edges: [] as GraphEdge[] };
    const nodes = graphData.nodes
      .filter((n) => !hiddenIds.has(n.id))
      .filter((n) => {
        if (scope === "favorites") return n.id === resolvedCenterId || favoriteEntityIds.includes(n.id);
        return true;
      });
    const visibleIds = new Set(nodes.map((n) => n.id));
    const edges = graphData.edges.filter((e) => visibleIds.has(e.source) && visibleIds.has(e.target));
    return { nodes, edges };
  }, [graphData, hiddenIds, scope, resolvedCenterId, favoriteEntityIds]);

  const anomalousCount = useMemo(
    () =>
      graphInput.nodes.filter(
        (n) => anomaliesByNode[n.id] && anomaliesByNode[n.id]!.total_anomalias > 0,
      ).length,
    [graphInput.nodes, anomaliesByNode],
  );

  const layerSummary = useMemo(() => {
    const counts = [0, 0, 0, 0];
    for (const n of graphInput.nodes) {
      const h = Math.min(3, Math.max(0, hopLevels[n.id] ?? 1));
      counts[h] = (counts[h] ?? 0) + 1;
    }
    return counts;
  }, [graphInput.nodes, hopLevels]);

  const registerActions = useCallback((actions: CytoscapeGraphActions) => {
    graphActionsRef.current = actions;
  }, []);

  const selectedIsFav = selectedNode ? favoriteEntityIds.includes(selectedNode.id) : false;
  const selectedDiag = selectedNode ? anomaliesByNode[selectedNode.id] : undefined;

  return (
    <div className="h-full flex flex-col lg:flex-row min-h-0">
      <div className="flex-1 min-w-0 flex flex-col min-h-0 px-4 sm:px-6 py-5 sm:py-6 gap-3">
        <Card className="p-3.5 space-y-2.5 shrink-0">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="space-y-0.5">
              <div className="flex items-center gap-2 text-xs font-extrabold">
                <Network size={15} className="text-slate-700 dark:text-slate-200" />
                <span>
                  Rede Investigativa de Conluio ({graphInput.nodes.length} nós • {graphInput.edges.length} arestas)
                </span>
              </div>
              <div className="font-mono text-[10px] text-slate-500">
                Camadas: 1ª ({layerSummary[1]}) • 2ª ({layerSummary[2]}) • 3ª ({layerSummary[3]}) • Anomalias ({anomalousCount})
              </div>
            </div>

            <div className="flex flex-wrap items-center gap-1.5">
              <div
                role="group"
                aria-label="Filtro de nós do grafo"
                className="inline-flex items-center p-0.5 rounded-md border border-slate-300 dark:border-slate-700 bg-slate-100 dark:bg-slate-800"
              >
                <button
                  type="button"
                  onClick={() => setScope("all")}
                  className={`h-7 px-2.5 rounded text-[11px] font-bold cursor-pointer ${
                    scope === "all"
                      ? "bg-white dark:bg-slate-900 text-slate-900 dark:text-white shadow-2xs"
                      : "text-slate-600 dark:text-slate-300"
                  }`}
                >
                  Todos os Nós
                </button>
                <button
                  type="button"
                  onClick={() => setScope("favorites")}
                  className={`h-7 px-2.5 rounded text-[11px] font-bold inline-flex items-center gap-1 cursor-pointer ${
                    scope === "favorites"
                      ? "bg-white dark:bg-slate-900 text-slate-900 dark:text-white shadow-2xs"
                      : "text-slate-600 dark:text-slate-300"
                  }`}
                >
                  <Star size={11} className="fill-amber-400 text-amber-500" />
                  <span>Favoritos ({favoriteEntityIds.length})</span>
                </button>
                <button
                  type="button"
                  onClick={() => setScope("anomalous")}
                  className={`h-7 px-2.5 rounded text-[11px] font-bold inline-flex items-center gap-1 cursor-pointer ${
                    scope === "anomalous"
                      ? "bg-white dark:bg-slate-900 text-red-700 dark:text-red-300 shadow-2xs"
                      : "text-slate-600 dark:text-slate-300"
                  }`}
                >
                  <AlertTriangle size={11} className="text-red-600" />
                  <span>Anômalos ({anomalousCount})</span>
                </button>
              </div>

              {[1, 2, 3].map((d) => (
                <button
                  key={d}
                  type="button"
                  onClick={() => setDepth(d)}
                  className={`h-8 px-2.5 rounded-md border text-xs font-bold cursor-pointer transition-colors ${
                    depth === d
                      ? "border-slate-900 bg-slate-900 text-white dark:border-white dark:bg-white dark:text-slate-950"
                      : "border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-slate-700 dark:text-slate-200 hover:bg-slate-50"
                  }`}
                >
                  {d}º Grau
                </button>
              ))}
              <Button size="sm" variant="outline" onClick={() => fetchGraph(effectiveEntityId, depth, true)}>
                <RefreshCw size={13} />
                <span>Atualizar</span>
              </Button>
              <Button size="sm" variant="outline" onClick={() => graphActionsRef.current?.exportPng()}>
                <Camera size={13} />
                <span>Salvar PNG</span>
              </Button>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2 pt-2 border-t border-slate-100 dark:border-slate-800">
            {realCandidates.length > 0 && (
              <select
                aria-label="Selecionar entidade real para o grafo"
                value={effectiveEntityId}
                onChange={(e) => navigate(`/app/grafo/${encodeURIComponent(e.target.value)}`)}
                className="h-8 px-2.5 rounded-md border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 text-xs font-semibold max-w-xs"
              >
                {realCandidates.map((c) => (
                  <option key={c.id} value={c.id}>
                    {c.label}
                  </option>
                ))}
              </select>
            )}

            <form onSubmit={handleQuickSearch} className="flex-1 min-w-[200px] flex items-center gap-1.5">
              <div className="relative flex-1 flex items-center">
                <Search size={13} className="absolute left-2.5 text-slate-400" />
                <input
                  value={quickQuery}
                  onChange={(e) => setQuickQuery(e.target.value)}
                  placeholder="Pesquisar outra empresa, CNPJ ou sócio no Neo4j..."
                  className="w-full h-8 pl-8 pr-2.5 rounded-md border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-950 text-xs"
                />
              </div>
              <Button type="submit" size="sm" variant="outline">
                Carregar no Grafo
              </Button>
            </form>
          </div>

          {searchResults.length > 0 && (
            <div className="flex flex-wrap gap-1.5 pt-1">
              {searchResults.map((r) => (
                <button
                  key={r.id}
                  type="button"
                  onClick={() => {
                    setSearchResults([]);
                    navigate(`/app/grafo/${encodeURIComponent(r.id)}`);
                  }}
                  className="px-2.5 py-1 rounded-md border border-slate-200 dark:border-slate-700 bg-slate-100 dark:bg-slate-800 text-xs font-semibold text-slate-800 dark:text-slate-100 hover:bg-slate-200 dark:hover:bg-slate-700 cursor-pointer transition-colors"
                >
                  {r.name} ({r.document ?? r.type})
                </button>
              ))}
            </div>
          )}
        </Card>

        <div className="flex-1 min-h-[440px] rounded-xl border border-slate-200 dark:border-slate-700 bg-[#f8fafc] dark:bg-[#0f172a] overflow-hidden relative shadow-xs">
          {expandingLayer3 && loading && (
            <div className="absolute top-3 left-1/2 -translate-x-1/2 z-30 px-3 py-1.5 rounded-md bg-slate-900 text-white text-[11px] font-bold shadow-lg">
              Expandindo 3ª camada progressiva no Neo4j...
            </div>
          )}

          {loading ? (
            <div className="p-6"><StateFeedback state="loading" /></div>
          ) : error || !effectiveEntityId ? (
            <div className="p-6 space-y-4">
              <StateFeedback
                state="error"
                title="Selecione uma entidade auditada para expandir o subgrafo 2D"
                description={
                  error
                    ? `O identificador "${effectiveEntityId}" não retornou subgrafo ativo. Escolha um fornecedor real abaixo ou pesquise pelo nome.`
                    : "Escolha um fornecedor real da base sincronizada para visualizar sua rede societária."
                }
                onRetry={effectiveEntityId ? () => fetchGraph(effectiveEntityId, depth, true) : undefined}
              />
              {realCandidates.length > 0 && (
                <div className="flex flex-wrap gap-2 justify-center">
                  {realCandidates.slice(0, 6).map((c) => (
                    <Button
                      key={c.id}
                      size="sm"
                      variant="outline"
                      onClick={() => navigate(`/app/grafo/${encodeURIComponent(c.id)}`)}
                    >
                      Abrir {c.label}
                    </Button>
                  ))}
                </div>
              )}
            </div>
          ) : (
            <CytoscapeGraphCanvas
              nodes={graphInput.nodes}
              edges={graphInput.edges}
              centerId={resolvedCenterId}
              favoriteIds={favoriteEntityIds}
              hopLevels={hopLevels}
              anomaliesByNode={anomaliesByNode}
              onlyAnomalous={scope === "anomalous"}
              onSelectNode={(n) => {
                setSelectedNode(n);
                setSelectedEdge(null);
              }}
              onSelectEdge={(e) => {
                setSelectedEdge(e);
                setSelectedNode(null);
              }}
              onRegisterActions={registerActions}
            />
          )}
        </div>
      </div>

      {/* Inspetor Lateral 380px desacoplado */}
      <aside className="w-full lg:w-[380px] shrink-0 border-t lg:border-t-0 lg:border-l border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 p-4 overflow-y-auto space-y-4">
        {selectedNode ? (
          <Card className="p-4 space-y-3">
            <div className="flex items-center justify-between gap-2">
              <div className="flex items-center gap-1.5">
                <RiskBadge level="atencao">{selectedNode.type}</RiskBadge>
                <span className="font-mono text-[10px] font-bold px-1.5 py-0.5 rounded bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300">
                  {(hopLevels[selectedNode.id] ?? 0) === 0 ? "Centro" : `${hopLevels[selectedNode.id]}ª Camada`}
                </span>
              </div>
              <button
                type="button"
                onClick={() => toggleFavoriteEntity(selectedNode.id)}
                className="inline-flex items-center gap-1 px-2 py-1 rounded border border-slate-300 text-[11px] font-bold hover:border-amber-400 cursor-pointer"
              >
                <Star size={12} className={selectedIsFav ? "fill-amber-400 text-amber-500" : "text-slate-400"} />
                <span>{selectedIsFav ? "Favoritado" : "Favoritar nó"}</span>
              </button>
            </div>

            <h2 className="text-sm font-extrabold">{selectedNode.label}</h2>
            <div className="font-mono text-[10px] text-slate-500 break-all">{selectedNode.id}</div>

            {selectedDiag && selectedDiag.total_anomalias > 0 && (
              <div className="p-2.5 rounded-md border border-slate-200 dark:border-slate-700 border-l-4 border-l-red-600 bg-slate-50 dark:bg-slate-950 space-y-1.5 text-xs">
                <div className="font-bold text-slate-900 dark:text-white flex items-center gap-1.5">
                  <AlertTriangle size={13} className="text-red-600" />
                  <span>
                    {selectedDiag.total_anomalias} anomalia(s) • Score {selectedDiag.score_risco}
                  </span>
                </div>
                <div className="flex flex-wrap gap-1">
                  {selectedDiag.tags.slice(0, 5).map((tag) => (
                    <span
                      key={tag}
                      className="px-1.5 py-0.5 rounded bg-slate-200/80 dark:bg-slate-800 font-mono text-[10px] font-semibold text-slate-700 dark:text-slate-200"
                    >
                      {tag}
                    </span>
                  ))}
                </div>
              </div>
            )}

            <div className="grid grid-cols-1 gap-1.5">
              <Button size="sm" onClick={() => setDepth((d) => Math.min(3, d + 1))}>
                <Expand size={13} />
                <span>Expandir vizinhos (+1 camada)</span>
              </Button>
              <Button size="sm" variant="outline" onClick={() => navigate(`/app/empresa/${encodeURIComponent(selectedNode.id)}`)}>
                <Building2 size={13} />
                <span>Ver empresa</span>
              </Button>
              <Button
                size="sm"
                variant="outline"
                onClick={() => setHiddenIds((prev) => new Set([...prev, selectedNode.id]))}
              >
                <EyeOff size={13} />
                <span>Ocultar nó da visualização</span>
              </Button>
            </div>
          </Card>
        ) : selectedEdge ? (
          <Card className="p-4 space-y-2">
            <RiskBadge level="alto">Detalhe de Aresta</RiskBadge>
            <div className="text-xs font-extrabold font-mono">{selectedEdge.type}</div>
            <p className="text-xs text-slate-600">
              Confiança: {Math.round((selectedEdge.confidence ?? 1) * 100)}%
            </p>
          </Card>
        ) : (
          <div className="p-3 rounded-md border border-slate-200 bg-slate-50 dark:bg-slate-950 text-xs text-slate-600 flex items-center gap-2">
            <Pin size={14} className="text-slate-600 dark:text-slate-300 shrink-0" />
            <span>
              Nós com anel externo vermelho indicam anomalias detectadas pelo diagnóstico em lote. Passe o cursor para pré-visualizar conexões, clique para fixar o foco no bairro ou dê duplo clique para centralizar.
            </span>
          </div>
        )}

        <AIAuditReportPanel
          targetId={selectedNode?.id ?? effectiveEntityId}
          targetName={selectedNode?.label ?? effectiveEntityId}
          onNodeClick={(id) => navigate(`/app/empresa/${encodeURIComponent(id)}`)}
        />
      </aside>
    </div>
  );
}
