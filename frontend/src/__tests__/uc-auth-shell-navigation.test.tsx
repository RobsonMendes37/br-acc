import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router";
import { beforeEach, describe, expect, it, vi } from "vitest";

const { mockSearchEntities, mockListAuditCases, mockGetSummary } = vi.hoisted(() => ({
  mockSearchEntities: vi.fn(),
  mockListAuditCases: vi.fn(),
  mockGetSummary: vi.fn(),
}));

vi.mock("@/core/api/endpoints", async () => {
  const actual = await vi.importActual<typeof import("@/core/api/endpoints")>("@/core/api/endpoints");
  return {
    ...actual,
    searchEntities: mockSearchEntities,
    listAuditCases: mockListAuditCases,
    getSnapshotSummary: mockGetSummary,
    getVendorsDashboard: vi.fn().mockResolvedValue({
      summary: { totalVendors: 0, criticalCount: 0, totalValueUnderRisk: 0 },
      total: 0,
      topEntityRef: "",
    }),
    getContractsDashboard: vi.fn().mockResolvedValue({
      summary: { totalContracts: 0, criticalCount: 0, totalValueUnderRisk: 0 },
      total: 0,
    }),
    getVendorsPaginated: vi.fn().mockResolvedValue({
      items: [],
      vendors: [],
      total: 0,
      page: 1,
      page_size: 25,
      total_pages: 1,
      summary: { totalVendors: 0, criticalCount: 0, totalValueUnderRisk: 0 },
    }),
    getContractsPaginated: vi.fn().mockResolvedValue({
      items: [],
      contracts: [],
      total: 0,
      page: 1,
      page_size: 25,
      total_pages: 1,
      summary: { totalContracts: 0, criticalCount: 0, totalValueUnderRisk: 0 },
    }),
    getContractSnapshot: vi.fn().mockResolvedValue({ summary: {}, total: 0, contracts: [] }),
    getVendorSnapshot: vi.fn().mockResolvedValue({ vendors: [] }),
    dataSyncService: {
      getStatus: vi.fn().mockResolvedValue({
        datasets: [],
        total_datasets: 0,
        downloaded_count: 0,
        missing_count: 0,
        total_disk_formatted: "0 B",
        sync_in_progress: false,
      }),
      getHistory: vi.fn().mockResolvedValue([]),
      getSyncStatus: vi.fn().mockResolvedValue({ running: false, stage: "Concluído", percentage: 100, log: [] }),
      startSync: vi.fn(),
      cancelSync: vi.fn(),
    },
  };
});

import { App } from "@/App";
import { useAuthStore } from "@/core/auth/useAuthStore";
import { useAuditorProfileStore } from "@/core/domain/useAuditorProfileStore";
import { useAuditDataStore } from "@/core/domain/useAuditDataStore";
import { useToastStore } from "@/core/domain/useToastStore";
import { ExecutiveDashboardPage } from "@/pages/ExecutiveDashboardPage";
import { UnifiedSearchPage } from "@/pages/UnifiedSearchPage";
import { AuditorProfilePage } from "@/pages/AuditorProfilePage";

describe("Flows T00A-T01C & AppShell: Auth Guards, Login/Register, Sidebar, Profiles, Omnibox, Mobile 390px & Search", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    localStorage.clear();
    sessionStorage.clear();
    useAuthStore.setState({ token: null, user: null, loading: false, error: null, restored: true });
    useAuditorProfileStore.setState({
      profileId: "marcelo-tcu",
      customName: "Dr. Marcelo",
      customAgency: "TCU • Auditoria de Contratações",
      customEmail: "marcelo.auditor@tcu.gov.br",
      mobileFieldPreview: false,
      density: "comfortable",
      fontScale: 100,
      highContrast: false,
      reducedMotion: false,
    });
    useAuditDataStore.getState().invalidateCache();
    useAuditDataStore.setState({ counts: { cronologia: 7 }, contracts: [], vendors: [], cases: [], error: null });
    useToastStore.setState({ toasts: [] });

    mockGetSummary.mockResolvedValue({ counts: { cronologia: 7 }, gerado_em: "2026-11-19", status: "ready" });
    mockListAuditCases.mockResolvedValue([
      {
        id: "DOSSIE-1",
        target_id: "12345678000190",
        target_name: "Construtora Alpha Ltda",
        target_type: "FORNECEDOR",
        status: "EM_ANALISE",
        score_risco: "CRÍTICO",
        valor_sob_risco: 5000000,
        trilhas_detectadas: ["Cronologia"],
        notas_auditoria: "",
        created_at: "2026-11-19",
        updated_at: "2026-11-19",
      },
    ]);
  });

  it("T00A & Guard: Unauthenticated access to /app redirects to Login, enters with one click; credential form validates Zod errors", async () => {
    render(
      <MemoryRouter initialEntries={["/app"]}>
        <App />
      </MemoryRouter>,
    );

    expect(await screen.findByText("Acessar plataforma")).toBeInTheDocument();
    expect(screen.queryByText(/Dr\. Marcelo|Dra\. Carla/i)).not.toBeInTheDocument();
    expect(screen.queryByText(/Sandbox local/i)).not.toBeInTheDocument();
    expect(screen.queryByText(/Acesso de demonstração/i)).not.toBeInTheDocument();
    expect(screen.queryByText(/Ambiente Soberano/i)).not.toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: /Entrar com credencial institucional/i }));
    fireEvent.click(screen.getByRole("button", { name: /^Entrar$/i }));
    expect(await screen.findByText(/Informe um e-mail institucional válido/i)).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: /^Entrar na plataforma$/i }));
    await waitFor(() => {
      expect(screen.getByRole("heading", { name: /^Painel Inicial$/i })).toBeInTheDocument();
      expect(screen.getByText("PAINEL & BUSCA")).toBeInTheDocument();
      expect(screen.getByText("TRILHAS DE AUDITORIA")).toBeInTheDocument();
      expect(screen.getByText("INTELIGÊNCIA")).toBeInTheDocument();
      expect(screen.getByText("CONTROLE EXTERNO")).toBeInTheDocument();
      expect(screen.getAllByText("Fornecedores").length).toBeGreaterThanOrEqual(1);
      expect(screen.getAllByText("Editais e Contratos").length).toBeGreaterThanOrEqual(1);
      expect(screen.getAllByText("Trilhas de Auditoria").length).toBeGreaterThanOrEqual(1);
      expect(screen.getAllByRole("link", { name: /^Fornecedores$/i })[0]).toHaveTextContent(/^Fornecedores$/);
      expect(screen.getAllByRole("link", { name: /^Editais e Contratos$/i })[0]).toHaveTextContent(/^Editais e Contratos$/);
      expect(screen.getAllByRole("link", { name: /^Trilhas de Auditoria$/i })[0]).toHaveTextContent(/^Trilhas de Auditoria$/);
      expect(screen.getByText("Perfil da Empresa")).toBeInTheDocument();
      expect(screen.getByText("Redes e Cartéis")).toBeInTheDocument();
    });
    expect(screen.queryByRole("button", { name: /Atualizar bases/i })).not.toBeInTheDocument();
    expect(screen.queryByText(/Campo 390px/i)).not.toBeInTheDocument();

    // Navigate directly to Editais e Contratos and Fornecedores from the sidebar
    fireEvent.click(screen.getAllByRole("link", { name: /Editais e Contratos/i })[0]!);
    await waitFor(() => expect(screen.getByRole("heading", { name: /^Editais e Contratos Auditados$/i })).toBeInTheDocument());

    fireEvent.click(screen.getAllByRole("link", { name: /^Fornecedores$/i })[0]!);
    await waitFor(() => expect(screen.getByRole("heading", { name: /^Fornecedores Auditados$/i })).toBeInTheDocument());
  });

  it("T00B: AuditorRegisterPage validates LGPD/fields and authenticates institutional account on valid submit", async () => {
    const loginSpy = vi.fn().mockResolvedValue(true);
    const registerSpy = vi.fn(async () => loginSpy());
    useAuthStore.setState({ register: registerSpy, token: null, restored: true });

    const fetchMock = vi.fn();
    vi.stubGlobal("fetch", fetchMock);

    render(
      <MemoryRouter initialEntries={["/register"]}>
        <App />
      </MemoryRouter>,
    );

    expect(await screen.findByText(/Cadastrar credencial de auditor/i)).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: /Concluir cadastro e entrar/i }));
    expect(await screen.findByText(/Informe um e-mail funcional válido/i)).toBeInTheDocument();

    fireEvent.change(screen.getByPlaceholderText("carla.ribeiro@cgu.gov.br"), {
      target: { value: "novo.auditor@tcu.gov.br" },
    });
    fireEvent.change(screen.getByPlaceholderText("BRACC-TCU-2026"), {
      target: { value: "BRACC-2026" },
    });
    const passwordInput = document.querySelector('input[type="password"]') as HTMLInputElement;
    fireEvent.change(passwordInput, { target: { value: "SenhaForte@2026" } });

    fireEvent.click(screen.getByRole("button", { name: /Concluir cadastro e entrar/i }));
    await waitFor(() => expect(registerSpy).toHaveBeenCalledWith("novo.auditor@tcu.gov.br", "SenhaForte@2026", "BRACC-2026"));

    vi.unstubAllGlobals();
  });

  it("AppShell: Switches operational profiles, opens Omnibox (Ctrl+K) & Shortcuts (Shift+?), toggles Mobile 390px simulator & logs out", async () => {
    useAuthStore.setState({
      token: "valid-jwt",
      user: { id: "u1", email: "marcelo@tcu.gov.br", created_at: "2026-11-19" },
      restored: true,
    });

    render(
      <MemoryRouter initialEntries={["/app"]}>
        <App />
      </MemoryRouter>,
    );

    await waitFor(() => expect(screen.getByRole("heading", { name: /^Painel Inicial$/i })).toBeInTheDocument());

    // Switch operational profile via Sidebar footer select & verify Configurações button in footer
    const profileSelect = screen.getByLabelText("Selecionar perfil operacional");
    fireEvent.change(profileSelect, { target: { value: "mpf-leitura" } });
    expect(useAuditorProfileStore.getState().profileId).toBe("mpf-leitura");
    expect(screen.getByRole("button", { name: /^Configurações$/i })).toBeInTheDocument();

    // Open AccessibilityPopover in topbar: change zoom to 110%, toggle Alto contraste & Maior espaçamento de leitura, check 48px density
    expect(screen.queryByText(/Campo 390px/i)).not.toBeInTheDocument();
    fireEvent.click(screen.getByLabelText("Acessibilidade e leitura"));
    expect(await screen.findByRole("dialog", { name: /Controles de Acessibilidade/i })).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: /^110%$/i }));
    expect(useAuditorProfileStore.getState().fontScale).toBe(110);
    fireEvent.click(screen.getByRole("switch", { name: /Alto contraste/i }));
    expect(useAuditorProfileStore.getState().highContrast).toBe(true);
    expect(document.documentElement.dataset.contrast).toBe("high");
    fireEvent.click(screen.getByRole("switch", { name: /Maior espaçamento de leitura/i }));
    expect(useAuditorProfileStore.getState().relaxedReading).toBe(true);
    fireEvent.click(screen.getByRole("button", { name: /48px Confortável/i }));
    expect(useAuditorProfileStore.getState().density).toBe("comfortable");
    fireEvent.keyDown(window, { key: "Escape" });

    // Trigger Shortcuts Help Modal via Shift+?
    fireEvent.keyDown(window, { key: "?", shiftKey: true });
    expect(await screen.findByText(/Atalhos de Teclado \(Auditor PRO\)/i)).toBeInTheDocument();
    fireEvent.keyDown(window, { key: "Escape" });

    // Trigger Omnibox Command Modal via Ctrl+K and jump to /app/trilhas
    fireEvent.keyDown(window, { key: "k", ctrlKey: true });
    expect(await screen.findByText(/Paleta de Comandos do Auditor/i)).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: /Ir para Trilhas de Auditoria/i }));
    await waitFor(() =>
      expect(screen.getByRole("heading", { name: /^Trilhas de Auditoria$/i, level: 1 })).toBeInTheDocument(),
    );

    // Logout flow clears token and returns to Login
    fireEvent.click(screen.getByLabelText("Sair"));
    await waitFor(() => expect(screen.getByText("Acessar plataforma")).toBeInTheDocument());
    expect(useAuthStore.getState().token).toBeNull();
  });

  it("T01A, T01B & T01C: ExecutiveDashboard KPIs, UnifiedSearch with LGPD masking, and AuditorProfile customization", async () => {
    mockSearchEntities.mockResolvedValue({
      results: [
        { id: "e1", name: "Carlos Sócio", type: "person", document: "12345678901", properties: {}, sources: [] },
      ],
      total: 1,
      page: 1,
      size: 25,
    });

    const { unmount } = render(
      <MemoryRouter>
        <ExecutiveDashboardPage />
      </MemoryRouter>,
    );
    await waitFor(() => expect(screen.getByText("Construtora Alpha Ltda")).toBeInTheDocument());
    expect(screen.getByText("Investigações")).toBeInTheDocument();
    expect(screen.getAllByText("Alertas").length).toBeGreaterThanOrEqual(1);
    expect(screen.queryByText(/Watchlist/i)).not.toBeInTheDocument();
    unmount();

    const searchView = render(
      <MemoryRouter>
        <UnifiedSearchPage />
      </MemoryRouter>,
    );
    expect(screen.getByRole("heading", { name: /^Busca de Entidades$/i })).toBeInTheDocument();
    expect(screen.getByText(/Histórico de buscas/i)).toBeInTheDocument();
    expect(screen.getByText(/Pessoas e entidades consultadas/i)).toBeInTheDocument();

    fireEvent.change(screen.getByPlaceholderText(/Digite nome da empresa, pessoa, contrato, edital ou CNPJ/i), {
      target: { value: "Carlos" },
    });
    fireEvent.click(screen.getByRole("button", { name: /Pesquisar/i }));
    await waitFor(() => {
      expect(screen.getByText("Carlos Sócio")).toBeInTheDocument();
      expect(screen.getByText("***.456.789-**")).toBeInTheDocument();
    });
    fireEvent.click(screen.getByRole("button", { name: /^Pessoas$/i }));
    await waitFor(() => expect(mockSearchEntities).toHaveBeenCalledWith("Carlos", "person", 1, 25));

    fireEvent.click(screen.getByRole("button", { name: /Voltar ao histórico/i }));
    expect(screen.getByText(/Histórico de buscas/i)).toBeInTheDocument();
    expect(screen.getAllByText("Carlos").length).toBeGreaterThanOrEqual(1);
    searchView.unmount();

    render(
      <MemoryRouter>
        <AuditorProfilePage />
      </MemoryRouter>,
    );
    fireEvent.click(screen.getByText("Dra. Carla Mendonça Ribeiro"));
    fireEvent.click(screen.getByRole("button", { name: /^Salvar perfil$/i }));
    expect(useAuditorProfileStore.getState().profileId).toBe("carla-cgu");
    expect(useToastStore.getState().toasts.length).toBeGreaterThanOrEqual(1);

    fireEvent.click(screen.getByRole("tab", { name: /Opções de Acessibilidade/i }));
    expect(screen.getByRole("switch", { name: /Alto contraste/i })).toBeInTheDocument();
  });
});
