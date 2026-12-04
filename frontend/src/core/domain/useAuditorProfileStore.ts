import { create } from "zustand";

export type AuditorProfileId = "marcelo-tcu" | "carla-cgu" | "mpf-leitura";
export type TableDensity = "compact" | "comfortable";
export type TrailViewScope = "favorites" | "all";
export type FontScale = 90 | 100 | 110 | 125;

export function syncAccessibilityToDom(opts: {
  fontScale: FontScale;
  highContrast: boolean;
  reducedMotion: boolean;
  relaxedReading?: boolean;
}) {
  if (typeof document === "undefined") return;
  const root = document.documentElement;
  root.style.fontSize = `${(opts.fontScale / 100) * 16}px`;
  root.dataset.contrast = opts.highContrast ? "high" : "normal";
  root.dataset.reducedMotion = opts.reducedMotion ? "true" : "false";
  root.dataset.reading = opts.relaxedReading ? "relaxed" : "normal";
}

function readStoredFontScale(): FontScale {
  try {
    const raw = Number(localStorage.getItem("bracc_font_scale"));
    if (raw === 90 || raw === 100 || raw === 110 || raw === 125) return raw;
  } catch {
    /* ignore */
  }
  return 100;
}

function readStoredBool(key: string): boolean {
  try {
    return localStorage.getItem(key) === "true";
  } catch {
    return false;
  }
}

function readStoredDensity(): TableDensity {
  try {
    const raw = localStorage.getItem("bracc_table_density");
    if (raw === "compact" || raw === "comfortable") return raw;
  } catch {
    /* ignore */
  }
  return "comfortable";
}

export const DEFAULT_FAVORITE_TRAILS: string[] = [
  "cronologia",
  "relampago",
  "inidoneidade",
  "sobrepreco",
  "salto_quantico_contratos",
  "mei_acima_teto",
  "parentesco_quadro_societario",
  "capital_irrisorio",
  "empresa_bebe",
  "estouro_aditivos",
  "concentracao",
];

function readStoredList(key: string, fallback: string[]): string[] {
  try {
    const raw = localStorage.getItem(key);
    if (raw) {
      const parsed = JSON.parse(raw);
      if (Array.isArray(parsed)) return parsed.filter((x): x is string => typeof x === "string");
    }
  } catch {
    /* ignore */
  }
  return fallback;
}

function readStoredScope(): TrailViewScope {
  try {
    const raw = localStorage.getItem("bracc_trail_view_scope");
    if (raw === "favorites" || raw === "all") return raw;
  } catch {
    /* ignore */
  }
  return "favorites";
}

export interface AuditorProfileConfig {
  id: AuditorProfileId;
  name: string;
  shortName: string;
  initials: string;
  role: string;
  agency: string;
  badgeId: string;
  email: string;
  focusDescription: string;
  defaultDensity: TableDensity;
}

export const AUDITOR_PROFILES: Record<AuditorProfileId, AuditorProfileConfig> = {
  "marcelo-tcu": {
    id: "marcelo-tcu",
    name: "Dr. Marcelo Almeida",
    shortName: "Dr. Marcelo",
    initials: "DM",
    role: "Auditor Federal de Controle Externo",
    agency: "Tribunal de Contas da União — TCU",
    badgeId: "TCU-4410",
    email: "marcelo.auditor@tcu.gov.br",
    focusDescription: "Análise em gabinete, trilhas completas e controle externo",
    defaultDensity: "compact",
  },
  "carla-cgu": {
    id: "carla-cgu",
    name: "Dra. Carla Mendonça Ribeiro",
    shortName: "Dra. Carla",
    initials: "DC",
    role: "Auditora Federal de Finanças e Controle",
    agency: "CGU / Regional SP • Fiscalização em Campo",
    badgeId: "AUD-2026-8841",
    email: "carla.ribeiro@cgu.gov.br",
    focusDescription: "Fiscalização em campo, vistorias e consulta rápida em dispositivos móveis",
    defaultDensity: "comfortable",
  },
  "mpf-leitura": {
    id: "mpf-leitura",
    name: "Procuradoria / Controle Externo",
    shortName: "MPF / Banca",
    initials: "MP",
    role: "Leitura Processual Somente Leitura",
    agency: "Ministério Público Federal",
    badgeId: "MPF-EXT-09",
    email: "procuradoria@mpf.mp.br",
    focusDescription: "Consulta e conferência de dossiês compartilhados e exportação em PDF",
    defaultDensity: "comfortable",
  },
};

export interface WatchlistAlertItem {
  id: string;
  entityName: string;
  document: string;
  severity: "critico" | "alto" | "medio";
  summary: string;
  sourceLabel: string;
  timestampLabel: string;
  entityId?: string;
}

const DEFAULT_WATCHLIST: WatchlistAlertItem[] = [
  {
    id: "w-1",
    entityName: "CONSTRUTORA ALPHA LTDA",
    document: "12.345.678/0001-90",
    severity: "critico",
    summary: "Assinou novo termo aditivo de R$ 2,4M acima do limite de 25% no PNCP",
    sourceLabel: "Alvo monitorado no DOSSIE-2026-0042 • Rio Claro (SP)",
    timestampLabel: "Novo • Há 18 min",
    entityId: "12345678000190",
  },
  {
    id: "w-2",
    entityName: "CARLOS EDUARDO SILVA (QSA)",
    document: "***.482.918-**",
    severity: "alto",
    summary: "Novo relatório de auditoria da CGU cita sócio em pregão presencial",
    sourceLabel: "Base oficial de relatórios da CGU • Araras/SP",
    timestampLabel: "Hoje • 06:15",
    entityId: "12345678000190",
  },
];

interface AuditorProfileState {
  profileId: AuditorProfileId;
  customName: string;
  customAgency: string;
  customEmail: string;
  density: TableDensity;
  fontScale: FontScale;
  highContrast: boolean;
  reducedMotion: boolean;
  relaxedReading: boolean;
  mobileFieldPreview: boolean;
  theme: "light" | "dark";
  watchlist: WatchlistAlertItem[];
  favoriteTrailIds: string[];
  trailViewScope: TrailViewScope;
  favoriteEntityIds: string[];
  setProfile: (id: AuditorProfileId) => void;
  updateProfileDetails: (data: { name: string; agency: string; email: string }) => void;
  setDensity: (density: TableDensity) => void;
  setFontScale: (scale: FontScale) => void;
  toggleHighContrast: (force?: boolean) => void;
  toggleReducedMotion: (force?: boolean) => void;
  toggleRelaxedReading: (force?: boolean) => void;
  resetAccessibility: () => void;
  toggleMobileFieldPreview: (force?: boolean) => void;
  toggleTheme: () => void;
  addWatchlistAlert: (item: Omit<WatchlistAlertItem, "id" | "timestampLabel">) => void;
  removeWatchlistAlert: (id: string) => void;
  setTrailViewScope: (scope: TrailViewScope) => void;
  toggleFavoriteTrail: (trailId: string) => void;
  toggleFavoriteEntity: (entityId: string) => void;
}

export const useAuditorProfileStore = create<AuditorProfileState>((set, get) => ({
  profileId: "marcelo-tcu",
  customName: AUDITOR_PROFILES["marcelo-tcu"].name,
  customAgency: AUDITOR_PROFILES["marcelo-tcu"].agency,
  customEmail: AUDITOR_PROFILES["marcelo-tcu"].email,
  density: readStoredDensity(),
  fontScale: readStoredFontScale(),
  highContrast: readStoredBool("bracc_high_contrast"),
  reducedMotion: readStoredBool("bracc_reduced_motion"),
  relaxedReading: readStoredBool("bracc_relaxed_reading"),
  mobileFieldPreview: false,
  theme: "light",
  watchlist: DEFAULT_WATCHLIST,
  favoriteTrailIds: readStoredList("bracc_favorite_trails", DEFAULT_FAVORITE_TRAILS),
  trailViewScope: readStoredScope(),
  favoriteEntityIds: readStoredList("bracc_favorite_entities", []),

  setProfile: (id) => {
    const p = AUDITOR_PROFILES[id];
    try {
      localStorage.setItem("bracc_table_density", p.defaultDensity);
    } catch {
      /* ignore */
    }
    set({
      profileId: id,
      customName: p.name,
      customAgency: p.agency,
      customEmail: p.email,
      density: p.defaultDensity,
      mobileFieldPreview: false,
    });
  },

  updateProfileDetails: ({ name, agency, email }) =>
    set({ customName: name, customAgency: agency, customEmail: email }),

  setDensity: (density) => {
    try {
      localStorage.setItem("bracc_table_density", density);
    } catch {
      /* ignore */
    }
    set({ density });
  },

  setFontScale: (fontScale) => {
    try {
      localStorage.setItem("bracc_font_scale", String(fontScale));
    } catch {
      /* ignore */
    }
    const { highContrast, reducedMotion, relaxedReading } = get();
    syncAccessibilityToDom({ fontScale, highContrast, reducedMotion, relaxedReading });
    set({ fontScale });
  },

  toggleHighContrast: (force) => {
    const next = force !== undefined ? force : !get().highContrast;
    try {
      localStorage.setItem("bracc_high_contrast", String(next));
    } catch {
      /* ignore */
    }
    const { fontScale, reducedMotion, relaxedReading } = get();
    syncAccessibilityToDom({ fontScale, highContrast: next, reducedMotion, relaxedReading });
    set({ highContrast: next });
  },

  toggleReducedMotion: (force) => {
    const next = force !== undefined ? force : !get().reducedMotion;
    try {
      localStorage.setItem("bracc_reduced_motion", String(next));
    } catch {
      /* ignore */
    }
    const { fontScale, highContrast, relaxedReading } = get();
    syncAccessibilityToDom({ fontScale, highContrast, reducedMotion: next, relaxedReading });
    set({ reducedMotion: next });
  },

  toggleRelaxedReading: (force) => {
    const next = force !== undefined ? force : !get().relaxedReading;
    try {
      localStorage.setItem("bracc_relaxed_reading", String(next));
    } catch {
      /* ignore */
    }
    const { fontScale, highContrast, reducedMotion } = get();
    syncAccessibilityToDom({ fontScale, highContrast, reducedMotion, relaxedReading: next });
    set({ relaxedReading: next });
  },

  resetAccessibility: () => {
    try {
      localStorage.setItem("bracc_font_scale", "100");
      localStorage.setItem("bracc_table_density", "comfortable");
      localStorage.setItem("bracc_high_contrast", "false");
      localStorage.setItem("bracc_reduced_motion", "false");
      localStorage.setItem("bracc_relaxed_reading", "false");
    } catch {
      /* ignore */
    }
    syncAccessibilityToDom({
      fontScale: 100,
      highContrast: false,
      reducedMotion: false,
      relaxedReading: false,
    });
    set({
      fontScale: 100,
      density: "comfortable",
      highContrast: false,
      reducedMotion: false,
      relaxedReading: false,
    });
  },

  toggleMobileFieldPreview: (force) =>
    set((s) => ({ mobileFieldPreview: force !== undefined ? force : !s.mobileFieldPreview })),

  toggleTheme: () =>
    set((s) => {
      const next = s.theme === "light" ? "dark" : "light";
      document.documentElement.dataset.theme = next;
      document.documentElement.classList.toggle("dark", next === "dark");
      return { theme: next };
    }),

  addWatchlistAlert: (item) =>
    set((s) => ({
      watchlist: [
        { ...item, id: `w-${Date.now()}`, timestampLabel: "Adicionado agora" },
        ...s.watchlist,
      ],
    })),

  removeWatchlistAlert: (id) =>
    set((s) => ({ watchlist: s.watchlist.filter((w) => w.id !== id) })),

  setTrailViewScope: (scope) => {
    try {
      localStorage.setItem("bracc_trail_view_scope", scope);
    } catch {
      /* ignore */
    }
    set({ trailViewScope: scope });
  },

  toggleFavoriteTrail: (trailId) =>
    set((s) => {
      const exists = s.favoriteTrailIds.includes(trailId);
      const next = exists
        ? s.favoriteTrailIds.filter((id) => id !== trailId)
        : [...s.favoriteTrailIds, trailId];
      try {
        localStorage.setItem("bracc_favorite_trails", JSON.stringify(next));
      } catch {
        /* ignore */
      }
      return { favoriteTrailIds: next };
    }),

  toggleFavoriteEntity: (entityId) =>
    set((s) => {
      const exists = s.favoriteEntityIds.includes(entityId);
      const next = exists
        ? s.favoriteEntityIds.filter((id) => id !== entityId)
        : [...s.favoriteEntityIds, entityId];
      try {
        localStorage.setItem("bracc_favorite_entities", JSON.stringify(next));
      } catch {
        /* ignore */
      }
      return { favoriteEntityIds: next };
    }),
}));
