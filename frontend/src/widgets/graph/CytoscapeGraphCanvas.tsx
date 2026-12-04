import { useEffect, useMemo, useRef, useState } from "react";
import cytoscape, {
  type Core,
  type ElementDefinition,
  type LayoutOptions,
  type NodeSingular,
  type StylesheetJson,
} from "cytoscape";
import fcose from "cytoscape-fcose";
import { AlertTriangle, Maximize2, ZoomIn, ZoomOut } from "lucide-react";
import type { BatchDiagnosticItem, GraphEdge, GraphNode } from "@/core/api/types";
import { useAuditorProfileStore } from "@/core/domain/useAuditorProfileStore";

cytoscape.use(fcose);

export interface CytoscapeGraphActions {
  zoomIn: () => void;
  zoomOut: () => void;
  fit: () => void;
  exportPng: () => void;
}

type TypeKey = "company" | "person" | "contract" | "orgao" | "sanction" | "other";
type LayoutKind = "force" | "concentric" | "breadthfirst";
type LabelMode = "auto" | "all" | "none";

// Paleta sólida e sóbria (padrão Neo4j Bloom / Linkurious): cor identifica o tipo, ícone reforça.
const TYPE_META: Record<TypeKey, { label: string; color: string; icon: string }> = {
  company: {
    label: "Empresa",
    color: "#2563eb",
    icon: '<path d="M6 22V4a2 2 0 0 1 2-2h8a2 2 0 0 1 2 2v18Z"/><path d="M6 12H4a2 2 0 0 0-2 2v6a2 2 0 0 0 2 2h2"/><path d="M18 9h2a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2h-2"/><path d="M10 6h4"/><path d="M10 10h4"/><path d="M10 14h4"/><path d="M10 18h4"/>',
  },
  person: {
    label: "Pessoa / Sócio",
    color: "#0d9488",
    icon: '<path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/>',
  },
  contract: {
    label: "Contrato / Licitação",
    color: "#d97706",
    icon: '<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/><path d="M14 2v4a2 2 0 0 0 2 2h4"/><path d="M16 13H8"/><path d="M16 17H8"/><path d="M10 9H8"/>',
  },
  orgao: {
    label: "Órgão Público",
    color: "#475569",
    icon: '<path d="M3 22h18"/><path d="M6 18v-7"/><path d="M10 18v-7"/><path d="M14 18v-7"/><path d="M18 18v-7"/><path d="M12 2 20 7H4z"/>',
  },
  sanction: {
    label: "Sanção",
    color: "#be123c",
    icon: '<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/><path d="M12 8v4"/><path d="M12 16h.01"/>',
  },
  other: {
    label: "Outros",
    color: "#64748b",
    icon: '<circle cx="12" cy="12" r="4"/>',
  },
};

const TYPE_ORDER: TypeKey[] = ["company", "person", "contract", "orgao", "sanction", "other"];

const ICON_URIS = Object.fromEntries(
  TYPE_ORDER.map((k) => [
    k,
    `data:image/svg+xml;utf8,${encodeURIComponent(
      `<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#ffffff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${TYPE_META[k].icon}</svg>`,
    )}`,
  ]),
) as Record<TypeKey, string>;

function normalizeEntityType(raw: string): TypeKey {
  const t = String(raw || "").toLowerCase();
  if (["company", "fornecedor", "empresa", "offshoreentity"].includes(t)) return "company";
  if (["person", "pessoa", "servidor", "socio", "offshoreofficer", "globalpep"].includes(t)) return "person";
  if (["contract", "contrato", "edital", "bid", "licitacao", "amendment", "emenda"].includes(t)) return "contract";
  if (["orgao", "publicoffice", "orgao_publico"].includes(t)) return "orgao";
  if (t.includes("sanction") || t.includes("sancao") || t === "cvmproceeding") return "sanction";
  return "other";
}

function truncateLabel(text: string): string {
  const clean = text.trim();
  return clean.length > 26 ? `${clean.slice(0, 24)}…` : clean;
}

function humanizeRelation(type: string): string {
  return String(type || "").replace(/_/g, " ").toLowerCase();
}

function stableAngle(id: string): number {
  let h = 0;
  for (let i = 0; i < id.length; i++) h = (h * 31 + id.charCodeAt(i)) | 0;
  return ((h >>> 0) % 360) * (Math.PI / 180);
}

const colorOf = (ele: NodeSingular) => TYPE_META[ele.data("typeKey") as TypeKey]?.color ?? TYPE_META.other.color;

function nodeSize(ele: NodeSingular): number {
  if (ele.data("isCenter")) return 50;
  const deg = Math.min(12, Number(ele.data("degree") || 0));
  return Number(ele.data("hopLevel") ?? 1) >= 3 ? 16 + deg * 1.1 : 22 + deg * 1.6;
}

function buildCytoscapeStyle(labelMode: LabelMode, isDark: boolean, dense: boolean): StylesheetJson {
  const canvasBg = isDark ? "#0f172a" : "#f8fafc";
  const ink = isDark ? "#cbd5e1" : "#334155";
  const inkStrong = isDark ? "#f8fafc" : "#0f172a";
  const edgeIdle = isDark ? "#334155" : "#cbd5e1";
  const edgeActive = isDark ? "#94a3b8" : "#475569";
  // LOD nativo: rótulos só aparecem quando o tamanho renderizado da fonte for legível
  const baseMinFont = labelMode === "all" ? 0 : dense ? 12 : 9;

  return [
    {
      selector: "node",
      style: {
        shape: "ellipse",
        width: nodeSize,
        height: nodeSize,
        "background-color": colorOf,
        "background-image": (ele: NodeSingular) => ICON_URIS[ele.data("typeKey") as TypeKey] ?? ICON_URIS.other,
        "background-width": "52%",
        "background-height": "52%",
        "border-width": 1.5,
        "border-color": canvasBg,
        label: labelMode === "none" ? "" : "data(shortLabel)",
        color: ink,
        "font-family": "Inter, system-ui, sans-serif",
        "font-size": 10,
        "font-weight": 500,
        "text-valign": "bottom",
        "text-halign": "center",
        "text-margin-y": 5,
        "text-max-width": "120px",
        "text-wrap": "ellipsis",
        "text-outline-color": canvasBg,
        "text-outline-width": 2.5,
        "text-outline-opacity": 1,
        "min-zoomed-font-size": baseMinFont,
        "overlay-opacity": 0,
      },
    },
    {
      selector: "node[?isPriority]",
      style: { "min-zoomed-font-size": labelMode === "all" ? 0 : 6 },
    },
    {
      selector: "node[hopLevel >= 3]",
      style: { opacity: 0.85 },
    },
    {
      selector: "node[?isFavorite]",
      style: { "outline-width": 2, "outline-color": "#f59e0b", "outline-offset": 2 },
    },
    {
      selector: "node[?hasAnomaly]",
      style: {
        "outline-width": 2,
        "outline-color": "#dc2626",
        "outline-offset": 2.5,
        "underlay-color": "#dc2626",
        "underlay-opacity": 0.1,
        "underlay-padding": 5,
        "underlay-shape": "ellipse",
      },
    },
    {
      selector: "node[?isCenter]",
      style: {
        color: inkStrong,
        "font-size": 11.5,
        "font-weight": 700,
        "min-zoomed-font-size": 0,
        "underlay-color": colorOf,
        "underlay-opacity": 0.14,
        "underlay-padding": 10,
        "underlay-shape": "ellipse",
        "z-index": 20,
      },
    },
    {
      selector: "node.hood",
      style: { label: "data(shortLabel)", "min-zoomed-font-size": 0 },
    },
    {
      selector: "node.focus",
      style: {
        label: "data(shortLabel)",
        color: inkStrong,
        "font-weight": 600,
        "min-zoomed-font-size": 0,
        "underlay-color": colorOf,
        "underlay-opacity": 0.2,
        "underlay-padding": 7,
        "underlay-shape": "ellipse",
        "z-index": 40,
      },
    },
    {
      selector: "node:selected",
      style: {
        label: "data(shortLabel)",
        color: inkStrong,
        "font-weight": 700,
        "min-zoomed-font-size": 0,
        "underlay-color": isDark ? "#e2e8f0" : "#0f172a",
        "underlay-opacity": 0.12,
        "underlay-padding": 8,
        "underlay-shape": "ellipse",
        "z-index": 45,
      },
    },
    {
      selector: "node.dim",
      style: { opacity: 0.15, "text-opacity": 0 },
    },
    {
      selector: "edge",
      style: {
        width: 1,
        "line-color": edgeIdle,
        "curve-style": dense ? "haystack" : "bezier",
        "haystack-radius": 0,
        "target-arrow-shape": dense ? "none" : "triangle",
        "target-arrow-color": edgeIdle,
        "arrow-scale": 0.6,
        label: "",
        "font-family": "Inter, system-ui, sans-serif",
        "font-size": 8.5,
        "font-weight": 500,
        color: isDark ? "#94a3b8" : "#64748b",
        "text-rotation": "autorotate",
        "text-background-color": canvasBg,
        "text-background-opacity": 1,
        "text-background-padding": "2px",
        "text-background-shape": "roundrectangle",
        "overlay-opacity": 0,
      },
    },
    {
      selector: "edge.hood, edge:selected",
      style: {
        width: 1.6,
        "curve-style": "bezier",
        "line-color": edgeActive,
        "target-arrow-shape": "triangle",
        "target-arrow-color": edgeActive,
        label: "data(edgeLabel)",
        "z-index": 30,
      },
    },
    {
      selector: "edge.dim",
      style: { opacity: 0.06 },
    },
  ];
}

function runCyLayout(cy: Core, layoutKind: LayoutKind, centerId: string, incremental: boolean) {
  const count = cy.nodes().length;
  if (count === 0) return;

  if (layoutKind === "concentric") {
    // Anéis reais por camada BFS (centro → 1ª → 2ª → 3ª)
    cy.layout({
      name: "concentric",
      padding: 48,
      minNodeSpacing: count > 80 ? 18 : 30,
      concentric: (node: NodeSingular) => (node.id() === centerId ? 10 : 4 - Number(node.data("hopLevel") ?? 1)),
      levelWidth: () => 1,
      animate: false,
    }).run();
    return;
  }

  if (layoutKind === "breadthfirst") {
    const escaped =
      typeof CSS !== "undefined" && typeof CSS.escape === "function"
        ? CSS.escape(centerId)
        : centerId.replace(/([^\w-])/g, "\\$1");
    cy.layout({
      name: "breadthfirst",
      directed: false,
      padding: 48,
      spacingFactor: count > 70 ? 1.05 : 1.3,
      roots: cy.getElementById(centerId).length ? [`#${escaped}`] : undefined,
      animate: false,
    }).run();
    return;
  }

  const fcoseOptions = {
    name: "fcose",
    quality: incremental || count <= 220 ? "default" : "draft",
    randomize: !incremental,
    animate: false,
    fit: true,
    padding: 48,
    nodeDimensionsIncludeLabels: false,
    uniformNodeDimensions: false,
    packComponents: true,
    nodeRepulsion: () => 6500,
    idealEdgeLength: (edge: cytoscape.EdgeSingular) => {
      const hop = Math.max(Number(edge.source().data("hopLevel") ?? 1), Number(edge.target().data("hopLevel") ?? 1));
      return hop >= 3 ? 65 : hop === 2 ? 90 : 120;
    },
    edgeElasticity: () => 0.45,
    nestingFactor: 0.1,
    gravity: 0.3,
    gravityRange: 3.8,
    numIter: 2500,
    tile: true,
    nodeSeparation: 80,
  } as unknown as LayoutOptions;

  try {
    cy.layout(fcoseOptions).run();
  } catch {
    cy.layout({ name: "cose", animate: false, fit: true, padding: 48, randomize: false }).run();
  }
}

export function CytoscapeGraphCanvas({
  nodes,
  edges,
  centerId,
  favoriteIds,
  hopLevels,
  anomaliesByNode,
  onlyAnomalous = false,
  onSelectNode,
  onSelectEdge,
  onRegisterActions,
}: {
  nodes: GraphNode[];
  edges: GraphEdge[];
  centerId: string;
  favoriteIds: string[];
  hopLevels?: Record<string, number>;
  anomaliesByNode?: Record<string, BatchDiagnosticItem>;
  onlyAnomalous?: boolean;
  onSelectNode: (node: GraphNode) => void;
  onSelectEdge: (edge: GraphEdge) => void;
  onRegisterActions?: (actions: CytoscapeGraphActions) => void;
}) {
  const { theme } = useAuditorProfileStore();
  const isDark = theme === "dark";

  const containerRef = useRef<HTMLDivElement>(null);
  const cyRef = useRef<Core | null>(null);
  const positionsRef = useRef<Map<string, { x: number; y: number }>>(new Map());
  const lastRunRef = useRef<{ centerId: string; layoutKind: LayoutKind } | null>(null);

  const [layoutKind, setLayoutKind] = useState<LayoutKind>("force");
  const [labelMode, setLabelMode] = useState<LabelMode>("auto");
  const [hiddenTypes, setHiddenTypes] = useState<Set<TypeKey>>(new Set());
  const [hoveredInfo, setHoveredInfo] = useState<{
    node: GraphNode;
    hop: number;
    degree: number;
    anomaly?: BatchDiagnosticItem;
  } | null>(null);

  const onSelectNodeRef = useRef(onSelectNode);
  const onSelectEdgeRef = useRef(onSelectEdge);
  const anomaliesRef = useRef(anomaliesByNode);
  const favoritesRef = useRef(favoriteIds);
  onSelectNodeRef.current = onSelectNode;
  onSelectEdgeRef.current = onSelectEdge;
  anomaliesRef.current = anomaliesByNode;
  favoritesRef.current = favoriteIds;

  // Anomalias só alteram a estrutura quando o filtro "Anômalos" está ativo; caso contrário, viram flags visuais.
  const anomalyFilterSource = onlyAnomalous ? anomaliesByNode : undefined;

  const typeCounts = useMemo(() => {
    const counts = new Map<TypeKey, number>();
    for (const n of nodes) {
      const k = normalizeEntityType(n.type);
      counts.set(k, (counts.get(k) ?? 0) + 1);
    }
    return counts;
  }, [nodes]);

  const filteredData = useMemo(() => {
    const visibleNodes = nodes.filter((n) => {
      if (hiddenTypes.has(normalizeEntityType(n.type))) return false;
      if (anomalyFilterSource && n.id !== centerId) {
        const diag = anomalyFilterSource[n.id];
        return Boolean(diag && diag.total_anomalias > 0);
      }
      return true;
    });
    const visibleSet = new Set(visibleNodes.map((n) => n.id));
    const visibleEdges = edges.filter((e) => visibleSet.has(e.source) && visibleSet.has(e.target));

    const adjacency = new Map<string, string[]>();
    for (const e of visibleEdges) {
      if (!adjacency.has(e.source)) adjacency.set(e.source, []);
      if (!adjacency.has(e.target)) adjacency.set(e.target, []);
      adjacency.get(e.source)!.push(e.target);
      adjacency.get(e.target)!.push(e.source);
    }

    const elements: ElementDefinition[] = [
      ...visibleNodes.map((n) => {
        const degree = adjacency.get(n.id)?.length ?? 0;
        return {
          group: "nodes" as const,
          data: {
            id: n.id,
            shortLabel: truncateLabel(n.label || n.id),
            typeKey: normalizeEntityType(n.type),
            isCenter: n.id === centerId,
            isFavorite: false,
            hasAnomaly: false,
            isPriority: n.id === centerId || degree >= 4,
            hopLevel: hopLevels?.[n.id] ?? (n.id === centerId ? 0 : 1),
            degree,
            raw: n,
          },
        };
      }),
      ...visibleEdges.map((e) => ({
        group: "edges" as const,
        data: {
          id: e.id || `${e.source}->${e.target}:${e.type}`,
          source: e.source,
          target: e.target,
          edgeLabel: humanizeRelation(e.type),
          raw: e,
        },
      })),
    ];

    return { elements, adjacency, nodeCount: visibleNodes.length, edgeCount: visibleEdges.length };
  }, [nodes, edges, centerId, hiddenTypes, hopLevels, anomalyFilterSource]);

  const dense = filteredData.nodeCount > 140;

  const applyVisualFlags = (cy: Core) => {
    const anomalies = anomaliesRef.current ?? {};
    const favorites = new Set(favoritesRef.current);
    cy.batch(() => {
      cy.nodes().forEach((n) => {
        const diag = anomalies[n.id()];
        const hasAnomaly = Boolean(diag && diag.total_anomalias > 0);
        n.data({
          hasAnomaly,
          isFavorite: favorites.has(n.id()),
          isPriority: Boolean(n.data("isCenter")) || hasAnomaly || Number(n.data("degree") || 0) >= 4,
        });
      });
    });
  };

  // Effect A: cria a instância e executa o layout apenas quando a estrutura do grafo ou o layout mudam
  useEffect(() => {
    const el = containerRef.current;
    if (!el) return;

    const last = lastRunRef.current;
    if (!last || last.centerId !== centerId) positionsRef.current.clear();
    const sameLayout = last?.layoutKind === layoutKind;
    lastRunRef.current = { centerId, layoutKind };

    // Preserva o "mapa mental": nós já vistos mantêm posição; novos nascem ao lado do vizinho conhecido
    const known = positionsRef.current;
    let seeded = 0;
    const elements = filteredData.elements.map((def) => {
      if (def.group !== "nodes") return def;
      const id = String(def.data.id);
      const pos = known.get(id);
      if (pos) {
        seeded++;
        return { ...def, position: { ...pos } };
      }
      const anchor = (filteredData.adjacency.get(id) ?? []).find((nb) => known.has(nb));
      if (anchor) {
        const a = known.get(anchor)!;
        const angle = stableAngle(id);
        return { ...def, position: { x: a.x + Math.cos(angle) * 45, y: a.y + Math.sin(angle) * 45 } };
      }
      return def;
    });
    const incremental =
      layoutKind === "force" && sameLayout && filteredData.nodeCount > 0 && seeded / filteredData.nodeCount >= 0.5;

    const canPaint = typeof navigator !== "undefined" && !/jsdom/i.test(navigator.userAgent);

    const cy = cytoscape({
      container: canPaint ? el : undefined,
      headless: !canPaint,
      elements,
      style: buildCytoscapeStyle(labelMode, isDark, dense),
      minZoom: 0.15,
      maxZoom: 3,
      motionBlur: false,
      textureOnViewport: filteredData.nodeCount > 120,
      hideEdgesOnViewport: filteredData.nodeCount > 160,
    });

    cyRef.current = cy;
    applyVisualFlags(cy);
    runCyLayout(cy, layoutKind, centerId, incremental);

    const clearFocus = () => {
      cy.batch(() => cy.elements().removeClass("dim hood focus"));
    };

    const applyFocus = (node: NodeSingular) => {
      const hood = node.closedNeighborhood();
      cy.batch(() => {
        cy.elements().removeClass("dim hood focus");
        cy.elements().not(hood).addClass("dim");
        hood.addClass("hood");
        node.addClass("focus");
      });
    };

    const restoreSelectedFocus = () => {
      const sel = cy.nodes(":selected");
      if (sel.length > 0) {
        applyFocus(sel.first());
      } else {
        clearFocus();
      }
    };

    cy.on("mouseover", "node", (evt) => {
      const node = evt.target as NodeSingular;
      applyFocus(node);
      el.style.cursor = "pointer";
      const raw = node.data("raw") as GraphNode | undefined;
      if (raw) {
        setHoveredInfo({
          node: raw,
          hop: Number(node.data("hopLevel") ?? 0),
          degree: Number(node.data("degree") ?? 0),
          anomaly: anomaliesRef.current?.[raw.id],
        });
      }
    });

    cy.on("mouseout", "node", () => {
      restoreSelectedFocus();
      el.style.cursor = "";
      setHoveredInfo(null);
    });

    cy.on("mouseover", "edge", (evt) => {
      evt.target.addClass("hood");
      el.style.cursor = "pointer";
    });
    cy.on("mouseout", "edge", () => {
      restoreSelectedFocus();
      el.style.cursor = "";
    });

    cy.on("tap", "node", (evt) => {
      const node = evt.target as NodeSingular;
      applyFocus(node);
      const raw = node.data("raw") as GraphNode | undefined;
      if (raw) onSelectNodeRef.current(raw);
    });

    cy.on("tap", (evt) => {
      if (evt.target === cy) clearFocus();
    });

    cy.on("dbltap", "node", (evt) => {
      cy.animate({ center: { eles: evt.target }, zoom: Math.max(cy.zoom(), 1.4) }, { duration: 260, easing: "ease-out-cubic" });
    });

    cy.on("tap", "edge", (evt) => {
      const raw = evt.target.data("raw") as GraphEdge | undefined;
      if (raw) onSelectEdgeRef.current(raw);
    });

    onRegisterActions?.({
      zoomIn: () => cy.zoom({ level: Math.min(3, cy.zoom() * 1.25), renderedPosition: { x: el.clientWidth / 2, y: el.clientHeight / 2 } }),
      zoomOut: () => cy.zoom({ level: Math.max(0.15, cy.zoom() * 0.8), renderedPosition: { x: el.clientWidth / 2, y: el.clientHeight / 2 } }),
      fit: () => cy.fit(undefined, 48),
      exportPng: () => {
        try {
          const dataUrl = cy.png({ full: true, bg: isDark ? "#0f172a" : "#f8fafc", scale: 2 });
          const link = document.createElement("a");
          link.download = `grafo_conluio_${centerId || "bracc"}.png`;
          link.href = dataUrl;
          link.click();
        } catch {
          /* headless test DOM */
        }
      },
    });

    return () => {
      cy.nodes().forEach((n) => {
        known.set(n.id(), { ...n.position() });
      });
      cy.destroy();
      cyRef.current = null;
    };
  }, [filteredData, centerId, layoutKind, onRegisterActions]); // eslint-disable-line react-hooks/exhaustive-deps

  // Effect B: rótulos, tema e densidade mudam só o estilo (sem recalcular posições)
  useEffect(() => {
    cyRef.current?.style(buildCytoscapeStyle(labelMode, isDark, dense)).update();
  }, [labelMode, isDark, dense]);

  // Effect C: anomalias e favoritos chegam de forma assíncrona e viram apenas flags visuais
  useEffect(() => {
    if (cyRef.current) applyVisualFlags(cyRef.current);
  }, [anomaliesByNode, favoriteIds]);

  const toggleType = (type: TypeKey) => {
    setHiddenTypes((prev) => {
      const next = new Set(prev);
      if (next.has(type)) next.delete(type);
      else next.add(type);
      return next;
    });
  };

  const zoomBy = (factor: number) => {
    const cy = cyRef.current;
    const el = containerRef.current;
    if (!cy || !el) return;
    cy.zoom({
      level: Math.min(3, Math.max(0.15, cy.zoom() * factor)),
      renderedPosition: { x: el.clientWidth / 2, y: el.clientHeight / 2 },
    });
  };

  const segmentClass = (active: boolean) =>
    `h-7 px-2.5 rounded-md text-[11px] font-semibold cursor-pointer transition-colors ${
      active
        ? "bg-slate-900 text-white dark:bg-white dark:text-slate-950"
        : "text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800"
    }`;

  const presentTypes = TYPE_ORDER.filter((k) => (typeCounts.get(k) ?? 0) > 0);

  return (
    <div className="relative w-full h-full min-h-[420px]">
      {/* Legenda compacta com contagem por tipo (clique para ocultar/exibir) */}
      <div className="absolute top-3 left-3 z-10 w-48 rounded-lg border border-slate-200 dark:border-slate-700 bg-white/95 dark:bg-slate-900/95 shadow-sm backdrop-blur-sm p-1.5 text-[11px]">
        <div className="px-1.5 pt-0.5 pb-1 text-[10px] font-semibold uppercase tracking-wider text-slate-500">
          Entidades
        </div>
        {presentTypes.map((k) => {
          const hidden = hiddenTypes.has(k);
          return (
            <button
              key={k}
              type="button"
              aria-pressed={!hidden}
              onClick={() => toggleType(k)}
              className={`w-full flex items-center gap-2 px-1.5 py-1 rounded-md cursor-pointer hover:bg-slate-100 dark:hover:bg-slate-800 ${
                hidden ? "opacity-45" : ""
              }`}
            >
              <span
                className="h-3 w-3 rounded-full shrink-0"
                style={hidden ? { boxShadow: `inset 0 0 0 1.5px ${TYPE_META[k].color}` } : { backgroundColor: TYPE_META[k].color }}
              />
              <span className={`flex-1 text-left font-medium text-slate-700 dark:text-slate-200 ${hidden ? "line-through" : ""}`}>
                {TYPE_META[k].label}
              </span>
              <span className="font-mono tabular-nums text-slate-500">{typeCounts.get(k)}</span>
            </button>
          );
        })}
        <div className="mt-1 pt-1.5 px-1.5 pb-0.5 border-t border-slate-100 dark:border-slate-800 flex items-center gap-2 text-slate-600 dark:text-slate-300">
          <span className="h-3 w-3 rounded-full shrink-0 bg-slate-300 dark:bg-slate-600 ring-2 ring-red-600 ring-offset-1 ring-offset-white dark:ring-offset-slate-900" />
          <span className="font-medium">Indício de anomalia</span>
        </div>
      </div>

      {/* Cartão de inspeção rápida no hover */}
      {hoveredInfo && (
        <div className="absolute top-3 right-3 z-20 w-64 rounded-lg border border-slate-200 dark:border-slate-700 bg-white/95 dark:bg-slate-900/95 shadow-md backdrop-blur-sm p-3 text-xs space-y-1.5 pointer-events-none">
          <div className="font-semibold text-slate-900 dark:text-white leading-snug line-clamp-2">{hoveredInfo.node.label}</div>
          <div className="flex items-center gap-1.5 text-[11px] text-slate-500">
            <span
              className="h-2 w-2 rounded-full shrink-0"
              style={{ backgroundColor: TYPE_META[normalizeEntityType(hoveredInfo.node.type)].color }}
            />
            <span>{TYPE_META[normalizeEntityType(hoveredInfo.node.type)].label}</span>
            <span aria-hidden="true">·</span>
            <span>{hoveredInfo.hop === 0 ? "Centro" : `${hoveredInfo.hop}ª camada`}</span>
            <span aria-hidden="true">·</span>
            <span className="tabular-nums">{hoveredInfo.degree} conexões</span>
          </div>
          {hoveredInfo.anomaly && hoveredInfo.anomaly.total_anomalias > 0 && (
            <div className="pt-1.5 border-t border-slate-100 dark:border-slate-800 flex items-start gap-1.5 text-[11px] text-slate-700 dark:text-slate-200">
              <AlertTriangle size={12} className="text-red-600 shrink-0 mt-px" />
              <span>
                {hoveredInfo.anomaly.total_anomalias} indício(s) · risco {hoveredInfo.anomaly.score_risco.toLowerCase()}
              </span>
            </div>
          )}
        </div>
      )}

      {/* Superfície Cytoscape */}
      <div
        ref={containerRef}
        data-testid="cytoscape-graph-canvas"
        aria-label={`Grafo investigativo com ${filteredData.nodeCount} nós e ${filteredData.edgeCount} arestas`}
        className="w-full h-full min-h-[420px]"
      >
        <span className="sr-only">
          Nós renderizados: {filteredData.nodeCount} • Arestas: {filteredData.edgeCount}
        </span>
      </div>

      {/* Barra de controles flutuante */}
      <div className="absolute bottom-3 left-1/2 -translate-x-1/2 z-10 flex items-center gap-1 rounded-lg border border-slate-200 dark:border-slate-700 bg-white/95 dark:bg-slate-900/95 shadow-md backdrop-blur-sm p-1">
        <div role="group" aria-label="Layout do grafo" className="inline-flex items-center gap-0.5">
          {(
            [
              ["force", "Força"],
              ["concentric", "Radial"],
              ["breadthfirst", "Árvore"],
            ] as Array<[LayoutKind, string]>
          ).map(([id, label]) => (
            <button key={id} type="button" onClick={() => setLayoutKind(id)} className={segmentClass(layoutKind === id)}>
              {label}
            </button>
          ))}
        </div>

        <span className="h-5 w-px bg-slate-200 dark:bg-slate-700 mx-0.5" aria-hidden="true" />

        <div role="group" aria-label="Modo de rótulos do grafo" className="inline-flex items-center gap-0.5">
          {(
            [
              ["auto", "Auto"],
              ["all", "Todos"],
              ["none", "Ocultos"],
            ] as Array<[LabelMode, string]>
          ).map(([id, label]) => (
            <button
              key={id}
              type="button"
              onClick={() => setLabelMode(id)}
              title={id === "auto" ? "Rótulos aparecem conforme o zoom (nível de detalhe)" : undefined}
              className={segmentClass(labelMode === id)}
            >
              {label}
            </button>
          ))}
        </div>

        <span className="h-5 w-px bg-slate-200 dark:bg-slate-700 mx-0.5" aria-hidden="true" />

        {[
          { label: "Aproximar zoom do grafo", icon: <ZoomIn size={14} />, onClick: () => zoomBy(1.25) },
          { label: "Afastar zoom do grafo", icon: <ZoomOut size={14} />, onClick: () => zoomBy(0.8) },
          { label: "Centralizar grafo", icon: <Maximize2 size={14} />, onClick: () => cyRef.current?.fit(undefined, 48) },
        ].map((b) => (
          <button
            key={b.label}
            type="button"
            onClick={b.onClick}
            aria-label={b.label}
            title={b.label}
            className="h-7 w-7 inline-flex items-center justify-center rounded-md text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800 cursor-pointer"
          >
            {b.icon}
          </button>
        ))}
      </div>
    </div>
  );
}
