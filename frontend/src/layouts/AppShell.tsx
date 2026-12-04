import { useEffect, useState } from "react";
import { Link, Outlet, useLocation, useNavigate } from "react-router";
import {
  Bell,
  Building2,
  Database,
  FileCheck2,
  FileText,
  FolderKanban,
  Home,
  LogOut,
  Menu,
  Moon,
  Network,
  Search,
  Settings,
  ShieldAlert,
  SlidersHorizontal,
  Sun,
  X,
} from "lucide-react";
import { BrandMark } from "@/shared/ui";
import { IS_PUBLIC_MODE } from "@/core/config/runtime";
import { useAuthStore } from "@/core/auth/useAuthStore";
import {
  AUDITOR_PROFILES,
  type AuditorProfileId,
  useAuditorProfileStore,
} from "@/core/domain/useAuditorProfileStore";
import { useAuditDataStore } from "@/core/domain/useAuditDataStore";
import { useToastStore } from "@/core/domain/useToastStore";
import { AccessibilityPopover } from "@/widgets/accessibility/AccessibilityPopover";
import { DataSyncModal } from "@/widgets/data-sync/DataSyncModal";
import { OmniboxCommandModal, ShortcutsHelpModal } from "@/widgets/omnibox/OmniboxCommandModal";

export function AppShell() {
  const location = useLocation();
  const navigate = useNavigate();
  const { logout } = useAuthStore();
  const { vendors, contracts, topEntityRef, loadSummary, loadDashboards, invalidateCache } =
    useAuditDataStore();
  const {
    profileId,
    customName,
    theme,
    watchlist,
    setProfile,
    toggleTheme,
  } = useAuditorProfileStore();
  const { toasts, dismissToast } = useToastStore();

  const [commandOpen, setCommandOpen] = useState(false);
  const [shortcutsOpen, setShortcutsOpen] = useState(false);
  const [syncOpen, setSyncOpen] = useState(false);
  const [mobileNavOpen, setMobileNavOpen] = useState(false);

  const profile = AUDITOR_PROFILES[profileId];

  // Resolve real entity from dashboard metadata or loaded slices instead of hardcoded fictitious CNPJs
  const primaryEntityRef =
    topEntityRef ||
    vendors[0]?.nodeId ||
    vendors[0]?.cnpj ||
    contracts[0]?.nodeId ||
    contracts[0]?.fornecedorCnpj ||
    "";

  const dossier360Path = primaryEntityRef
    ? `/app/empresa/${encodeURIComponent(primaryEntityRef)}`
    : "/app/empresa";
  const graph2dPath = primaryEntityRef
    ? `/app/grafo/${encodeURIComponent(primaryEntityRef)}`
    : "/app/grafo";

  useEffect(() => {
    loadSummary(false);
    loadDashboards(false);
  }, [loadSummary, loadDashboards]);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        setCommandOpen(true);
      } else if (e.shiftKey && e.key === "?") {
        setShortcutsOpen(true);
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  type LucideIcon = typeof Home;
  const navGroups: Array<{
    title: string;
    items: Array<{ to: string; label: string; icon: LucideIcon; exact?: boolean; badge?: string }>;
  }> = [
    {
      title: "PAINEL & BUSCA",
      items: [
        { to: "/app", label: "Painel inicial", icon: Home, exact: true },
        { to: "/app/search", label: "Busca de entidades", icon: Search },
      ],
    },
    {
      title: "TRILHAS DE AUDITORIA",
      items: [
        {
          to: "/app/fornecedores",
          label: "Fornecedores",
          icon: Building2,
        },
        {
          to: "/app/editais",
          label: "Editais e Contratos",
          icon: FileText,
        },
        {
          to: "/app/trilhas",
          label: "Trilhas de Auditoria",
          icon: SlidersHorizontal,
        },
      ],
    },
    {
      title: "INTELIGÊNCIA",
      items: [
        { to: dossier360Path, label: "Perfil da Empresa", icon: Building2 },
        { to: graph2dPath, label: "Grafo de Conluio", icon: Network },
        { to: "/app/cgu-comparador", label: "Relatórios CGU", icon: FileCheck2 },
        { to: "/app/padroes", label: "Redes e Cartéis", icon: ShieldAlert },
      ],
    },
    {
      title: "CONTROLE EXTERNO",
      items: [
        { to: "/app/investigations", label: "Investigações", icon: FolderKanban },
        { to: "/app/alertas", label: "Alertas", icon: Bell, badge: String(watchlist.length) },
      ],
    },
  ];

  const isRouteActive = (to: string, exact?: boolean) => {
    if (exact) return location.pathname === to;
    if (to === "/app/fornecedores") {
      return location.pathname.startsWith("/app/fornecedores") || location.pathname.startsWith("/app/sancionados");
    }
    if (to === "/app/editais") {
      return location.pathname.startsWith("/app/editais") || location.pathname.startsWith("/app/matriz");
    }
    if (to.startsWith("/app/empresa")) return location.pathname.startsWith("/app/empresa");
    if (to.startsWith("/app/grafo")) {
      return location.pathname.startsWith("/app/grafo") || location.pathname.startsWith("/app/analysis");
    }
    if (to === "/app/trilhas") {
      return location.pathname.startsWith("/app/trilhas") || location.pathname.startsWith("/app/tcc-anomalias");
    }
    return location.pathname.startsWith(to);
  };

  const pageBreadcrumb = (() => {
    if (location.pathname === "/app") return "Painel Inicial";
    if (location.pathname.startsWith("/app/search")) return "Busca de Entidades";
    if (location.pathname.startsWith("/app/trilhas") || location.pathname.startsWith("/app/tcc"))
      return "Trilhas de Auditoria";
    if (location.pathname.startsWith("/app/editais") || location.pathname.startsWith("/app/matriz"))
      return "Editais e Contratos";
    if (location.pathname.startsWith("/app/fornecedores") || location.pathname.startsWith("/app/sancionados"))
      return "Fornecedores Auditados";
    if (location.pathname.startsWith("/app/empresa")) return "Perfil da Empresa";
    if (location.pathname.startsWith("/app/grafo") || location.pathname.startsWith("/app/analysis"))
      return "Grafo de Conluio";
    if (location.pathname.startsWith("/app/cgu-comparador")) return "Relatórios CGU";
    if (location.pathname.startsWith("/app/padroes") || location.pathname.startsWith("/app/patterns"))
      return "Redes e Cartéis";
    if (location.pathname.startsWith("/app/investigations")) return "Central de Investigações";
    if (location.pathname.startsWith("/app/alertas")) return "Alertas";
    if (location.pathname.startsWith("/app/configuracoes") || location.pathname.startsWith("/app/perfil"))
      return "Configurações";
    return "Workspace Forense";
  })();

  const renderSidebarContent = (onNavigateItem?: () => void) => (
    <>
      <div className="flex flex-col min-h-0 flex-1">
        <div className="h-14 px-4 border-b border-slate-300 dark:border-slate-800 flex items-center justify-between gap-2 shrink-0">
          <Link to="/app" onClick={onNavigateItem} className="flex items-center gap-2.5">
            <BrandMark size={32} />
            <div className="leading-tight">
              <div className="text-sm font-extrabold tracking-tight text-slate-900 dark:text-white">
                BR-ACC Audit
              </div>
              <div className="text-[10px] font-semibold text-slate-500">Controle Externo</div>
            </div>
          </Link>
          {onNavigateItem && (
            <button
              type="button"
              onClick={onNavigateItem}
              aria-label="Fechar menu lateral"
              className="md:hidden h-8 w-8 inline-flex items-center justify-center rounded-md border border-slate-300 text-slate-600 cursor-pointer"
            >
              <X size={16} />
            </button>
          )}
        </div>

        <nav aria-label="Navegação Principal" className="flex-1 overflow-y-auto p-3 space-y-4">
          {navGroups.map((group) => (
            <div key={group.title} className="space-y-1">
              <div className="px-2 text-[10px] font-bold uppercase tracking-wider text-slate-500">
                {group.title}
              </div>
              {group.items.map((item) => {
                const active = isRouteActive(item.to, item.exact);
                const Icon = item.icon;
                return (
                  <Link
                    key={item.to}
                    to={item.to}
                    onClick={onNavigateItem}
                    className={`flex items-center justify-between gap-2 px-2.5 py-2 rounded-md text-xs border transition-colors ${
                      active
                        ? "bg-slate-100 dark:bg-slate-800 text-slate-950 dark:text-white border-transparent font-bold shadow-2xs"
                        : "border-transparent font-semibold text-slate-600 dark:text-slate-300 hover:bg-slate-50 dark:hover:bg-slate-800/60 hover:text-slate-900 dark:hover:text-white"
                    }`}
                  >
                    <span className="flex items-center gap-2 min-w-0">
                      <Icon size={15} className={active ? "text-slate-900 dark:text-white" : "text-slate-500"} />
                      <span className="truncate">{item.label}</span>
                    </span>
                    {item.badge && (
                      <span className="px-1.5 py-0.5 rounded bg-slate-100 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 font-mono text-[10px] font-bold text-slate-700 dark:text-slate-200 tabular-nums">
                        {item.badge}
                      </span>
                    )}
                  </Link>
                );
              })}
            </div>
          ))}
        </nav>
      </div>

      {/* Rodapé da Sidebar: Bases Oficiais + Perfil do Usuário + Configurações */}
      <div className="p-3 border-t border-slate-300 dark:border-slate-800 space-y-2.5 bg-slate-50/80 dark:bg-slate-950/60 shrink-0">
        <button
          type="button"
          onClick={() => {
            onNavigateItem?.();
            setSyncOpen(true);
          }}
          className="w-full px-3 py-2 rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 hover:bg-slate-50 text-left cursor-pointer shadow-2xs"
        >
          <div className="flex items-center justify-between text-[11px] font-bold text-slate-900 dark:text-white">
            <span className="flex items-center gap-1.5">
              <span className="h-2 w-2 rounded-full bg-emerald-500" />
              <span>Fontes de dados</span>
            </span>
            <Database size={13} className="text-slate-500 dark:text-slate-400" />
          </div>
          <div className="text-[10px] text-slate-500 mt-0.5">Bases públicas e atualizações</div>
        </button>

        <div className="rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 p-2.5 space-y-2 shadow-2xs">
          <button
            type="button"
            onClick={() => {
              onNavigateItem?.();
              navigate("/app/configuracoes");
            }}
            className="w-full flex items-center gap-2 text-left rounded-md p-1 -m-1 hover:bg-slate-50 dark:hover:bg-slate-800/60 transition-colors cursor-pointer"
          >
            <span className="h-7 w-7 rounded-full bg-sky-600 text-white text-[11px] font-extrabold flex items-center justify-center shrink-0">
              {profile.initials}
            </span>
            <div className="min-w-0 flex-1">
              <div className="text-xs font-bold text-slate-900 dark:text-white truncate">{customName}</div>
              <div className="text-[10px] text-slate-500 truncate">{profile.agency}</div>
            </div>
          </button>

            <select
              aria-label="Selecionar perfil operacional"
              value={profileId}
              onChange={(e) => setProfile(e.target.value as AuditorProfileId)}
              className="w-full h-7 px-2 rounded border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 text-[11px] font-semibold cursor-pointer"
            >
              <option value="marcelo-tcu">Dr. Marcelo • Gabinete TCU</option>
              <option value="carla-cgu">Dra. Carla • Campo CGU</option>
              <option value="mpf-leitura">MPF / Banca • Leitura Externa</option>
            </select>

          <button
            type="button"
            onClick={() => {
              onNavigateItem?.();
              navigate("/app/configuracoes");
            }}
            className={`w-full h-8 px-2.5 rounded-md border text-[11px] font-bold inline-flex items-center justify-center gap-1.5 cursor-pointer transition-colors ${
              location.pathname.startsWith("/app/configuracoes") || location.pathname.startsWith("/app/perfil")
                ? "border-slate-900 bg-slate-900 text-white dark:border-slate-100 dark:bg-slate-100 dark:text-slate-950"
                : "border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 text-slate-700 dark:text-slate-200 hover:bg-slate-100"
            }`}
          >
            <Settings size={13} />
            <span>Configurações</span>
          </button>
        </div>
      </div>
    </>
  );

  return (
    <div className="h-dvh w-screen overflow-hidden flex bg-slate-100 dark:bg-slate-950 text-slate-900 dark:text-slate-100">
      {/* Desktop Sidebar (240px fixa sem scroll sobreposto) */}
      <aside className="hidden md:flex flex-col justify-between w-[240px] shrink-0 h-full border-r border-slate-300 dark:border-slate-800 bg-white dark:bg-slate-900">
        {renderSidebarContent()}
      </aside>

      {/* Mobile Drawer Sidebar (< md) */}
      {mobileNavOpen && (
        <div
          className="fixed inset-0 z-50 md:hidden flex bg-slate-900/50 backdrop-blur-2xs"
          onClick={() => setMobileNavOpen(false)}
        >
          <aside
            className="w-[272px] max-w-[85vw] h-full flex flex-col justify-between bg-white dark:bg-slate-900 border-r border-slate-300 dark:border-slate-800 shadow-2xl"
            onClick={(e) => e.stopPropagation()}
          >
            {renderSidebarContent(() => setMobileNavOpen(false))}
          </aside>
        </div>
      )}

      {/* Coluna Principal com Scroll Único (Zero Sobreposição) */}
      <div className="flex-1 min-w-0 h-full flex flex-col">
        <header className="h-14 shrink-0 border-b border-slate-300 dark:border-slate-800 bg-white dark:bg-slate-900 px-4 sm:px-6 flex items-center justify-between gap-2">
          <div className="flex items-center gap-2 text-xs min-w-0">
            <button
              type="button"
              onClick={() => setMobileNavOpen(true)}
              aria-label="Abrir menu de navegação"
              className="md:hidden h-9 w-9 inline-flex items-center justify-center rounded-md border border-slate-300 bg-white text-slate-700 cursor-pointer shrink-0"
            >
              <Menu size={16} />
            </button>
            <span className="font-bold text-slate-500 hidden sm:inline">BR-ACC Audit</span>
            <span className="text-slate-400 hidden sm:inline">/</span>
            <span className="font-extrabold text-slate-900 dark:text-white truncate">{pageBreadcrumb}</span>
          </div>

          <div className="flex items-center gap-1.5 sm:gap-2 shrink-0">
            <button
              type="button"
              onClick={() => setCommandOpen(true)}
              className="h-9 px-2.5 sm:px-3 rounded-md border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 hover:bg-slate-100 text-xs font-medium text-slate-600 dark:text-slate-300 inline-flex items-center gap-2 cursor-pointer"
            >
              <Search size={13} />
              <span className="hidden xl:inline">Buscar CNPJ, sócio ou contrato...</span>
              <kbd className="px-1.5 py-0.5 rounded border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 font-mono text-[10px]">
                ⌘K
              </kbd>
            </button>

            <AccessibilityPopover />

            <button
              type="button"
              onClick={toggleTheme}
              aria-label="Alternar tema claro/escuro"
              className="h-9 w-9 inline-flex items-center justify-center rounded-md border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-slate-600 dark:text-slate-300 cursor-pointer"
            >
              {theme === "dark" ? <Sun size={15} /> : <Moon size={15} />}
            </button>

            {!IS_PUBLIC_MODE && (
              <button
                type="button"
                onClick={() => {
                  logout();
                  navigate("/login");
                }}
                aria-label="Sair"
                className="h-9 w-9 inline-flex items-center justify-center rounded-md border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-slate-600 hover:text-red-600 cursor-pointer"
              >
                <LogOut size={15} />
              </button>
            )}
          </div>
        </header>

        <main className="flex-1 min-h-0 overflow-y-auto">
          <Outlet />
        </main>

        {/* Navegação Inferior Mobile Real (48px touch targets) */}
        <nav
          aria-label="Navegação Mobile"
          className="md:hidden grid grid-cols-4 border-t border-slate-300 dark:border-slate-800 bg-white dark:bg-slate-900 shrink-0"
        >
          {[
            ["/app/fornecedores", "Fornecedores", Building2],
            ["/app/editais", "Editais", FileText],
            ["/app/trilhas", "Trilhas", SlidersHorizontal],
            ["/app/investigations", "Dossiês", FolderKanban],
          ].map(([to, label, Icon]) => {
            const TabIcon = Icon as LucideIcon;
            const active = isRouteActive(String(to));
            return (
              <Link
                key={String(label)}
                to={String(to)}
                className={`min-h-12 flex flex-col items-center justify-center gap-0.5 text-[10px] font-bold ${
                  active ? "text-slate-950 dark:text-white border-t-2 border-slate-900 dark:border-white" : "text-slate-500 dark:text-slate-400"
                }`}
              >
                <TabIcon size={16} />
                <span>{String(label)}</span>
              </Link>
            );
          })}
        </nav>
      </div>

      {/* Toast Notifications */}
      {toasts.length > 0 && (
        <div className="fixed bottom-16 md:bottom-5 right-5 z-50 space-y-2 max-w-sm">
          {toasts.map((t) => (
            <div
              key={t.id}
              onClick={() => dismissToast(t.id)}
              className={`px-4 py-2.5 rounded-lg border text-xs font-semibold shadow-lg cursor-pointer ${
                t.type === "error"
                  ? "bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-700 border-l-4 border-l-red-600 text-slate-900 dark:text-white"
                  : "bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-700 text-slate-900 dark:text-white ring-1 ring-slate-900/5"
              }`}
            >
              {t.message}
            </div>
          ))}
        </div>
      )}

      <OmniboxCommandModal
        open={commandOpen}
        onClose={() => setCommandOpen(false)}
        onOpenSync={() => setSyncOpen(true)}
      />
      <ShortcutsHelpModal open={shortcutsOpen} onClose={() => setShortcutsOpen(false)} />
      <DataSyncModal
        open={syncOpen}
        onClose={() => setSyncOpen(false)}
        onCompleted={() => {
          invalidateCache();
          loadSummary(true);
          loadDashboards(true);
        }}
      />
    </div>
  );
}
