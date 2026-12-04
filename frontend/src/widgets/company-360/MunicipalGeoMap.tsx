import { useEffect, useMemo, useRef, useState } from "react";
import L from "leaflet";
import "leaflet/dist/leaflet.css";
import { ArrowLeft, ChevronRight, MapPin, X } from "lucide-react";
import { useAuditorProfileStore } from "@/core/domain/useAuditorProfileStore";
import { formatCurrency } from "@/core/security/lgpdMask";
import {
  BRAZIL_UF_BY_CODE,
  BRAZIL_UF_BY_SIGLA,
  fetchBrazilStatesGeoJson,
  fetchStateMunicipalitiesGeoJson,
  resolveCityCoordinates,
} from "@/shared/geo/brazilGeoIbge";
import {
  Card,
  GEO_MAP_TOKENS,
  RISK_COLORS,
  RiskBadge,
  SEMANTIC_COLORS,
  getMonochromePillClass,
  getSegmentedItemClass,
} from "@/shared/ui";

export type MapLayerMode = "clean" | "streets" | "offline";

export interface GeoLocationStat {
  municipality: string;
  uf: string;
  amount: number;
  count: number;
}

export interface GeoContractRecord {
  id: string;
  label: string;
  municipality: string;
  uf: string;
  amount: number;
  date?: string;
}

export function MunicipalGeoMap({
  locations,
  contracts,
}: {
  locations: GeoLocationStat[];
  contracts: GeoContractRecord[];
}) {
  const { theme } = useAuditorProfileStore();
  const [layerMode, setLayerMode] = useState<MapLayerMode>("clean");
  const [selectedUf, setSelectedUf] = useState<string | null>(null);
  const [selectedGeo, setSelectedGeo] = useState<string | null>(null);
  const [geoLoaded, setGeoLoaded] = useState(false);

  const mapDivRef = useRef<HTMLDivElement>(null);
  const mapRef = useRef<L.Map | null>(null);
  const tileGroupRef = useRef<L.LayerGroup | null>(null);
  const statesLayerRef = useRef<L.GeoJSON | null>(null);
  const munsLayerRef = useRef<L.GeoJSON | null>(null);
  const markersLayerRef = useRef<L.LayerGroup | null>(null);

  const total = locations.reduce((acc, l) => acc + l.amount, 0);
  const top = [...locations].sort((a, b) => b.amount - a.amount)[0];
  const topPct = total > 0 && top ? Math.round((top.amount / total) * 100) : 0;
  const isMonopsony = topPct >= 85 && locations.length >= 1;

  const statsByUf = useMemo(() => {
    const map = new Map<string, { amount: number; count: number; municipalities: GeoLocationStat[] }>();
    for (const loc of locations) {
      const uf = loc.uf.trim().toUpperCase();
      const curr = map.get(uf) ?? { amount: 0, count: 0, municipalities: [] };
      curr.amount += loc.amount;
      curr.count += loc.count;
      curr.municipalities.push(loc);
      map.set(uf, curr);
    }
    return map;
  }, [locations]);

  const activeStateMeta = selectedUf ? BRAZIL_UF_BY_SIGLA[selectedUf] ?? null : null;

  const activeStatesList = useMemo(
    () =>
      Array.from(statsByUf.keys())
        .map((uf) => BRAZIL_UF_BY_SIGLA[uf])
        .filter((m): m is NonNullable<typeof m> => Boolean(m)),
    [statsByUf],
  );

  const visibleLocations = useMemo(() => {
    const list = selectedUf
      ? locations.filter((l) => l.uf.trim().toUpperCase() === selectedUf)
      : locations;
    return [...list].sort((a, b) => b.amount - a.amount);
  }, [locations, selectedUf]);

  const filteredContracts = selectedGeo
    ? contracts.filter((c) => `${c.municipality}/${c.uf}` === selectedGeo)
    : selectedUf
      ? contracts.filter((c) => c.uf.trim().toUpperCase() === selectedUf)
      : [];

  // Inicializa instância Leaflet + GeoJSON oficial do IBGE (27 UFs carregadas localmente)
  useEffect(() => {
    const container = mapDivRef.current;
    if (!container) return;

    let map: L.Map;
    try {
      map = L.map(container, {
        center: [-14.235, -51.925],
        zoom: 4,
        minZoom: 3,
        maxZoom: 16,
        zoomControl: true,
        attributionControl: false,
      });
    } catch {
      return;
    }

    mapRef.current = map;
    tileGroupRef.current = L.layerGroup().addTo(map);
    markersLayerRef.current = L.layerGroup().addTo(map);

    let alive = true;
    fetchBrazilStatesGeoJson()
      .then((geojson) => {
        if (!alive || !mapRef.current) return;
        const layer = L.geoJSON(geojson, {
          style: {
            color: GEO_MAP_TOKENS.borderOnline,
            weight: 1.25,
            fillColor: GEO_MAP_TOKENS.territoryFillLight,
            fillOpacity: 0.34,
          },
          onEachFeature: (feature, featureLayer) => {
            const props = (feature.properties ?? {}) as Record<string, string | number>;
            const code = String(props.codarea ?? props.CD_UF ?? "").trim();
            const meta = BRAZIL_UF_BY_CODE[code] ?? BRAZIL_UF_BY_SIGLA[String(props.SIGLA_UF ?? "").toUpperCase()];
            if (!meta) return;

            featureLayer.on("click", () => {
              setSelectedUf((prev) => (prev === meta.uf ? null : meta.uf));
              setSelectedGeo(null);
            });
          },
        }).addTo(mapRef.current);

        statesLayerRef.current = layer;
        setGeoLoaded(true);
      })
      .catch(() => {
        /* fallback cleanly onto proportional city markers */
      });

    return () => {
      alive = false;
      try {
        map.remove();
      } catch {
        /* ignore */
      }
      mapRef.current = null;
      tileGroupRef.current = null;
      statesLayerRef.current = null;
      munsLayerRef.current = null;
      markersLayerRef.current = null;
    };
  }, []);

  // Gerencia basemap sem chave API (Esri Cinza Limpo, OpenStreetMap ou Modo Offline IBGE)
  useEffect(() => {
    const tileGroup = tileGroupRef.current;
    if (!tileGroup) return;

    try {
      tileGroup.clearLayers();
      if (layerMode === "clean") {
        const baseUrl =
          theme === "dark"
            ? "https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Base/MapServer/tile/{z}/{y}/{x}"
            : "https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}";
        const refUrl =
          theme === "dark"
            ? "https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Reference/MapServer/tile/{z}/{y}/{x}"
            : "https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Reference/MapServer/tile/{z}/{y}/{x}";

        L.tileLayer(baseUrl, { maxZoom: 16 }).addTo(tileGroup);
        L.tileLayer(refUrl, { maxZoom: 16 }).addTo(tileGroup);
      } else if (layerMode === "streets") {
        L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", { maxZoom: 19 }).addTo(tileGroup);
      }
    } catch {
      /* ignore headless jsdom renderer absence */
    }
  }, [layerMode, theme]);

  // Atualiza estilos das 27 UFs, divisas municipais do IBGE e marcadores proporcionais das cidades
  useEffect(() => {
    const map = mapRef.current;
    const markers = markersLayerRef.current;
    if (!map || !markers) return;

    const isOffline = layerMode === "offline";

    if (statesLayerRef.current) {
      let targetBounds: L.LatLngBounds | null = null;
      statesLayerRef.current.eachLayer((layer) => {
        const geoLayer = layer as L.Path & { feature?: GeoJSON.Feature; getBounds?: () => L.LatLngBounds };
        const props = (geoLayer.feature?.properties ?? {}) as Record<string, string | number>;
        const code = String(props.codarea ?? props.CD_UF ?? "").trim();
        const meta = BRAZIL_UF_BY_CODE[code] ?? BRAZIL_UF_BY_SIGLA[String(props.SIGLA_UF ?? "").toUpperCase()];
        if (!meta) return;

        const stat = statsByUf.get(meta.uf);
        const share = total > 0 && stat ? stat.amount / total : 0;
        const isSelected = selectedUf === meta.uf;
        const dimmed = Boolean(selectedUf && !isSelected);

        const fillColor = isSelected
          ? GEO_MAP_TOKENS.stateSelectedFill
          : share >= 0.8
            ? GEO_MAP_TOKENS.stateHighConcentrationFill
            : share > 0
              ? GEO_MAP_TOKENS.stateActiveFill
              : theme === "dark"
                ? GEO_MAP_TOKENS.territoryFillDark
                : GEO_MAP_TOKENS.territoryFillLight;

        geoLayer.setStyle?.({
          color: isSelected
            ? GEO_MAP_TOKENS.stateSelectedBorder
            : share > 0
              ? GEO_MAP_TOKENS.stateSelectedFill
              : isOffline
                ? GEO_MAP_TOKENS.borderOffline
                : GEO_MAP_TOKENS.borderOnline,
          weight: isSelected ? 2.4 : share > 0 ? 1.5 : 1.25,
          fillColor,
          fillOpacity: isSelected
            ? isOffline
              ? 0.62
              : 0.44
            : dimmed
              ? isOffline
                ? 0.2
                : 0.14
              : share > 0
                ? isOffline
                  ? 0.58
                  : 0.46
                : isOffline
                  ? 0.42
                  : 0.34,
        });

        geoLayer.unbindTooltip?.();
        geoLayer.bindTooltip?.(
          `${meta.name} (${meta.uf}) • ${stat ? `${formatCurrency(stat.amount)} (${stat.count} contr.)` : "Sem ocorrências"}`,
          { sticky: true },
        );

        if (isSelected && geoLayer.getBounds) {
          targetBounds = geoLayer.getBounds();
        }
      });

      if (selectedUf && targetBounds && !selectedGeo) {
        try {
          map.fitBounds(targetBounds, { padding: [24, 24], maxZoom: 8 });
        } catch {
          /* ignore */
        }
      } else if (!selectedUf && !selectedGeo) {
        try {
          map.setView([-14.235, -51.925], 4);
        } catch {
          /* ignore */
        }
      }
    } else if (selectedUf && activeStateMeta && !selectedGeo) {
      try {
        map.setView(activeStateMeta.center, activeStateMeta.zoom);
      } catch {
        /* ignore */
      }
    }

    if (munsLayerRef.current) {
      map.removeLayer(munsLayerRef.current);
      munsLayerRef.current = null;
    }

    let cancelled = false;
    if (selectedUf) {
      fetchStateMunicipalitiesGeoJson(selectedUf)
        .then((munGeo) => {
          if (cancelled || !munGeo || !mapRef.current) return;
          munsLayerRef.current = L.geoJSON(munGeo, {
            style: {
              color: GEO_MAP_TOKENS.borderOffline,
              weight: 0.7,
              fillColor: "transparent",
              fillOpacity: 0.02,
            },
          }).addTo(mapRef.current);
        })
        .catch(() => {
          /* tolerate offline */
        });
    }

    try {
      markers.clearLayers();
      visibleLocations.forEach((loc, idx) => {
        const coords = resolveCityCoordinates(loc.municipality, loc.uf, idx);
        const ratio = total > 0 ? loc.amount / total : 0.25;
        const radius = Math.max(7, Math.min(20, 7 + Math.round(ratio * 13)));
        const key = `${loc.municipality}/${loc.uf}`;
        const isSelectedCity = selectedGeo === key;

        const marker = L.circleMarker(coords, {
          radius,
          color: isSelectedCity
            ? GEO_MAP_TOKENS.citySelectedBorder
            : ratio >= 0.8
              ? GEO_MAP_TOKENS.cityHighBorder
              : GEO_MAP_TOKENS.stateSelectedBorder,
          weight: isSelectedCity ? 3 : 2,
          fillColor: ratio >= 0.8 ? RISK_COLORS.alto : SEMANTIC_COLORS.brandSky,
          fillOpacity: 0.78,
        });

        marker.bindTooltip(`${loc.municipality}/${loc.uf} • ${formatCurrency(loc.amount)}`, {
          permanent: Boolean(selectedUf),
          direction: "top",
        });

        marker.on("click", () => {
          setSelectedUf(loc.uf.trim().toUpperCase());
          setSelectedGeo((prev) => (prev === key ? null : key));
          try {
            map.flyTo(coords, 10, { duration: 0.5 });
          } catch {
            /* ignore */
          }
        });

        marker.addTo(markers);

        if (isSelectedCity) {
          try {
            map.flyTo(coords, 10, { duration: 0.4 });
          } catch {
            /* ignore */
          }
        }
      });
    } catch {
      /* ignore headless jsdom renderer absence */
    }

    return () => {
      cancelled = true;
    };
  }, [selectedUf, selectedGeo, visibleLocations, statsByUf, total, activeStateMeta, geoLoaded, layerMode, theme]);

  const footerCaption = (() => {
    if (layerMode === "offline") {
      return "Modo 100% offline: malha vetorial oficial do IBGE sem dependência externa";
    }
    if (layerMode === "streets") {
      return "Fronteiras oficiais do IBGE sobre ruas OpenStreetMap (sem chave API)";
    }
    if (activeStateMeta) {
      return `Visão Estadual: ${activeStateMeta.name} (${visibleLocations.length} município(s) com fronteiras IBGE)`;
    }
    return "Fronteiras estaduais e divisas municipais oficiais (IBGE) sobre camada limpa sem chave API";
  })();

  return (
    <Card className="overflow-hidden border-slate-200 dark:border-slate-700">
      <div className="px-5 py-3.5 border-b border-slate-200 dark:border-slate-800 bg-slate-50/80 dark:bg-slate-900/70 flex flex-wrap items-center justify-between gap-2">
        <div className="space-y-0.5">
          <h3 className="text-sm font-extrabold flex items-center gap-2 text-slate-900 dark:text-white">
            <MapPin size={15} className="text-slate-700 dark:text-slate-200" />
            <span>Distribuição Geográfica de Contratos</span>
          </h3>
          <div className="flex items-center gap-1.5 text-xs font-semibold text-slate-600 dark:text-slate-400">
            <button
              type="button"
              onClick={() => {
                setSelectedUf(null);
                setSelectedGeo(null);
              }}
              className={`hover:text-slate-900 dark:hover:text-white cursor-pointer ${!selectedUf ? "font-extrabold text-slate-900 dark:text-white" : ""}`}
            >
              Brasil (27 UFs)
            </button>
            {activeStateMeta && (
              <>
                <ChevronRight size={12} />
                <button
                  type="button"
                  onClick={() => setSelectedGeo(null)}
                  className={`hover:text-slate-900 dark:hover:text-white cursor-pointer ${
                    selectedUf && !selectedGeo ? "font-extrabold text-slate-900 dark:text-white" : ""
                  }`}
                >
                  {activeStateMeta.name} ({activeStateMeta.uf})
                </button>
              </>
            )}
            {selectedGeo && (
              <>
                <ChevronRight size={12} />
                <span className="font-extrabold text-slate-900 dark:text-white">{selectedGeo}</span>
              </>
            )}
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <div
            role="group"
            aria-label="Estilo do mapa base"
            className="inline-flex items-center p-0.5 rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-100 dark:bg-slate-800"
          >
            {(
              [
                ["clean", "Limpo"],
                ["streets", "Ruas (OSM)"],
                ["offline", "Offline (IBGE)"],
              ] as const
            ).map(([mode, label]) => (
              <button
                key={mode}
                type="button"
                onClick={() => setLayerMode(mode)}
                className={`h-7 px-2.5 rounded-md text-[11px] font-bold cursor-pointer transition-colors ${getSegmentedItemClass(
                  layerMode === mode,
                )}`}
              >
                {label}
              </button>
            ))}
          </div>

          {selectedUf && (
            <button
              type="button"
              onClick={() => {
                setSelectedUf(null);
                setSelectedGeo(null);
              }}
              className="h-7 px-2.5 rounded-md border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-xs font-bold text-slate-700 dark:text-slate-200 hover:bg-slate-100 inline-flex items-center gap-1 cursor-pointer"
            >
              <ArrowLeft size={12} />
              <span>Voltar ao Mapa do Brasil</span>
            </button>
          )}
          {isMonopsony && top && (
            <RiskBadge level="alto">
              Monopsônio Municipal ({topPct}% em {top.municipality}/{top.uf})
            </RiskBadge>
          )}
        </div>
      </div>

      <div className="p-5 space-y-4">
        {activeStatesList.length > 0 && (
          <div className="flex flex-wrap items-center gap-1.5">
            <span className="text-[11px] font-bold uppercase tracking-wider text-slate-500 mr-1">
              Estados ativos:
            </span>
            {activeStatesList.map((st) => (
              <button
                key={st.uf}
                type="button"
                aria-label={`Estado ${st.name} (${st.uf})`}
                onClick={() => {
                  setSelectedUf((prev) => (prev === st.uf ? null : st.uf));
                  setSelectedGeo(null);
                }}
                className={`h-7 px-2.5 rounded-md border text-xs font-bold cursor-pointer transition-colors ${getMonochromePillClass(
                  selectedUf === st.uf,
                )}`}
              >
                {st.name} ({st.uf})
              </button>
            ))}
          </div>
        )}

        <div className="grid grid-cols-1 lg:grid-cols-12 gap-5 items-start">
          <div className="lg:col-span-7 space-y-2">
            <div
              ref={mapDivRef}
              role="region"
              aria-label="Mapa de contratos no Brasil"
              className={`w-full h-[420px] sm:h-[460px] rounded-xl border border-slate-200 dark:border-slate-700 overflow-hidden z-0 ${
                layerMode === "offline"
                  ? "bg-white dark:bg-slate-950"
                  : "bg-slate-100 dark:bg-slate-950"
              }`}
            />
            <div className="text-[11px] text-slate-500 flex items-center justify-between px-1">
              <span>{footerCaption}</span>
            </div>
          </div>

          <div className="lg:col-span-5 space-y-2.5">
            <div className="text-xs font-extrabold text-slate-800 dark:text-slate-200 flex items-center justify-between">
              <span>
                {selectedUf
                  ? `Municípios Contratantes em ${selectedUf} (${visibleLocations.length})`
                  : `Cidades & Polos Contratantes (${visibleLocations.length})`}
              </span>
              <span className="font-mono text-[11px] text-slate-500">Total: {formatCurrency(total)}</span>
            </div>

            {visibleLocations.length === 0 ? (
              <div className="p-4 rounded-lg border border-slate-200 text-xs text-slate-500">
                Nenhum contrato localizado para a UF selecionada.
              </div>
            ) : (
              visibleLocations.map((loc) => {
                const pct = total > 0 ? Math.round((loc.amount / total) * 100) : 0;
                const key = `${loc.municipality}/${loc.uf}`;
                const active = selectedGeo === key;
                return (
                  <button
                    key={key}
                    type="button"
                    aria-label={`Filtrar contratos em ${key}`}
                    onClick={() => {
                      setSelectedUf(loc.uf.trim().toUpperCase());
                      setSelectedGeo((p) => (p === key ? null : key));
                    }}
                    className={`w-full text-left p-3 rounded-lg border cursor-pointer space-y-1.5 transition-colors ${
                      active
                        ? "border-slate-900 dark:border-white bg-slate-50 dark:bg-slate-800/70"
                        : "border-slate-200 dark:border-slate-800 hover:bg-slate-50 dark:hover:bg-slate-800/50"
                    }`}
                  >
                    <div className="flex items-center justify-between text-xs font-bold">
                      <span className="text-slate-900 dark:text-white">
                        {loc.municipality} / {loc.uf} ({loc.count} contr.)
                      </span>
                      <span className="font-mono font-extrabold tabular-nums text-slate-800 dark:text-slate-200">
                        {formatCurrency(loc.amount)} ({pct}%)
                      </span>
                    </div>
                    <div className="h-2 rounded-full bg-slate-100 dark:bg-slate-800 overflow-hidden">
                      <div
                        className="h-full rounded-full transition-all duration-300"
                        style={{
                          width: `${Math.max(pct, 4)}%`,
                          backgroundColor: pct >= 80 ? RISK_COLORS.alto : SEMANTIC_COLORS.brandSky,
                        }}
                      />
                    </div>
                  </button>
                );
              })
            )}
          </div>
        </div>

        {(selectedGeo || (selectedUf && filteredContracts.length > 0)) && (
          <div className="p-3.5 rounded-lg border border-slate-200 dark:border-slate-700 border-l-4 border-l-slate-900 dark:border-l-slate-200 bg-slate-50 dark:bg-slate-900 space-y-2 text-xs">
            <div className="flex items-center justify-between">
              <span className="font-bold text-slate-900 dark:text-white">
                Contratos filtrados para {selectedGeo ?? `Estado ${selectedUf}`} ({filteredContracts.length})
              </span>
              <button
                type="button"
                onClick={() => {
                  setSelectedGeo(null);
                  setSelectedUf(null);
                }}
                className="inline-flex items-center gap-1 font-bold text-slate-700 dark:text-slate-200 hover:text-slate-950 cursor-pointer"
              >
                <X size={12} />
                <span>Limpar filtro municipal</span>
              </button>
            </div>
            {filteredContracts.map((c) => (
              <div key={c.id} className="flex justify-between py-1.5 border-t border-slate-200 dark:border-slate-800">
                <span className="font-semibold text-slate-800 dark:text-slate-100">
                  {c.label} <span className="font-mono text-[11px] text-slate-500">({c.municipality}/{c.uf})</span>
                </span>
                <span className="font-mono font-bold tabular-nums text-slate-900 dark:text-white">
                  {formatCurrency(c.amount)}
                </span>
              </div>
            ))}
          </div>
        )}
      </div>
    </Card>
  );
}
