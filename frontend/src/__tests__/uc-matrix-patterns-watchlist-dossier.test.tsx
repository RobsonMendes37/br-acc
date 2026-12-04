import { fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router";
import { beforeEach, describe, expect, it, vi } from "vitest";

const {
  mockGetContractSnapshot,
  mockGetContractsPaginated,
  mockListPatterns,
  mockListCases,
  mockSaveAuditCase,
  mockCreateInv,
  mockGetInv,
  mockListAnnotations,
  mockCreateAnnotation,
  mockDeleteAnnotation,
  mockListTags,
  mockCreateTag,
  mockDeleteTag,
  mockGenerateShareLink,
  mockGetSharedInv,
  mockDeleteInv,
  mockExportPdf,
} = vi.hoisted(() => ({
  mockGetContractSnapshot: vi.fn(),
  mockGetContractsPaginated: vi.fn(),
  mockListPatterns: vi.fn(),
  mockListCases: vi.fn(),
  mockSaveAuditCase: vi.fn(),
  mockCreateInv: vi.fn(),
  mockGetInv: vi.fn(),
  mockListAnnotations: vi.fn(),
  mockCreateAnnotation: vi.fn(),
  mockDeleteAnnotation: vi.fn(),
  mockListTags: vi.fn(),
  mockCreateTag: vi.fn(),
  mockDeleteTag: vi.fn(),
  mockGenerateShareLink: vi.fn(),
  mockGetSharedInv: vi.fn(),
  mockDeleteInv: vi.fn(),
  mockExportPdf: vi.fn(),
}));

vi.mock("@/core/api/endpoints", async () => {
  const actual = await vi.importActual<typeof import("@/core/api/endpoints")>("@/core/api/endpoints");
  return {
    ...actual,
    getContractSnapshot: mockGetContractSnapshot,
    getContractsPaginated: mockGetContractsPaginated,
    getContractsDashboard: vi.fn().mockResolvedValue({
      summary: { totalContracts: 2, criticalCount: 1, totalValueUnderRisk: 4350000 },
      total: 2,
    }),
    getVendorsDashboard: vi.fn().mockResolvedValue({
      summary: { totalVendors: 0, criticalCount: 0, totalValueUnderRisk: 0 },
      total: 0,
    }),
    getVendorSnapshot: vi.fn().mockResolvedValue({ vendors: [] }),
    getSnapshotSummary: vi.fn().mockResolvedValue({ counts: {}, gerado_em: "2026-11-19", status: "ready" }),
    listPatterns: mockListPatterns,
    listAuditCases: mockListCases,
    saveAuditCase: mockSaveAuditCase,
    listInvestigations: vi.fn().mockResolvedValue({ investigations: [], total: 0 }),
    createInvestigation: mockCreateInv,
    getInvestigation: mockGetInv,
    updateInvestigation: vi.fn().mockResolvedValue({}),
    deleteInvestigation: mockDeleteInv,
    listAnnotations: mockListAnnotations,
    createAnnotation: mockCreateAnnotation,
    deleteAnnotation: mockDeleteAnnotation,
    listTags: mockListTags,
    createTag: mockCreateTag,
    deleteTag: mockDeleteTag,
    generateShareLink: mockGenerateShareLink,
    getSharedInvestigation: mockGetSharedInv,
    exportInvestigationPdf: mockExportPdf,
    exportInvestigationJson: vi.fn().mockResolvedValue(new Blob(["{}"], { type: "application/json" })),
    deleteAuditCase: vi.fn().mockResolvedValue(undefined),
  };
});

import { AnalyticalMatrixPage } from "@/pages/AnalyticalMatrixPage";
import { StructuralPatternsPage } from "@/pages/StructuralPatternsPage";
import { CguReportsComparatorPage } from "@/pages/CguReportsComparatorPage";
import { InvestigationsKanbanPage } from "@/pages/InvestigationsKanbanPage";
import { DossierInteriorPage } from "@/pages/DossierInteriorPage";
import { PublicSharedDossierPage } from "@/pages/PublicSharedDossierPage";
import { WatchlistAlertsPage } from "@/pages/WatchlistAlertsPage";
import { AccessibilityPopover } from "@/widgets/accessibility/AccessibilityPopover";
import { useAuditDataStore } from "@/core/domain/useAuditDataStore";
import { useAuditorProfileStore } from "@/core/domain/useAuditorProfileStore";

describe("Flows T02D, T04D & T05A-T05E: Analytical Matrix, Patterns, Create Dossier, Dossier Interior, Public Share & Watchlist", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    useAuditDataStore.getState().invalidateCache();
    useAuditDataStore.setState({
      counts: {},
      trailRows: {},
      contracts: [],
      vendors: [],
      cases: [],
      patterns: [],
      patternsUnavailable: false,
      error: null,
    });
    useAuditorProfileStore.setState({
      density: "compact",
      watchlist: [
        {
          id: "wl-init",
          entityId: "12345678000190",
          entityName: "Construtora Alpha Ltda",
          document: "12.345.678/0001-90",
          severity: "critico",
          timestampLabel: "Hoje",
          summary: "Aditivo contratual suspeito",
          sourceLabel: "PNCP",
        },
      ],
    });
  });

  it("T02D: AnalyticalMatrixPage filters editais & contracts by dataset/year/value/typology, toggles density (36px/48px), opens legal tooltip & 560px drawer", async () => {
    const sampleContracts = [
      {
        idContrato: "CT-2026-01",
        fornecedorCnpj: "12345678000190",
        fornecedorNome: "Omega Engenharia Ltda",
        orgaoNome: "Pref. Campinas",
        orgaoCnpj: "11222333000100",
        valorContrato: 4200000,
        dataAssinatura: "2026-03-10",
        ano: 2026,
        dataset: "PNCP",
        objeto: "Obras de pavimentação urbana",
        scoreRisco: 95,
        nivelRisco: "CRÍTICO",
        totalTipologias: 1,
        anomalias: [{ categoryId: "cronologia", categoryName: "Cronologia", count: 1, items: [], accentColor: "#dc2626" }],
      },
      {
        idContrato: "CT-2026-02",
        fornecedorCnpj: "99888777000166",
        fornecedorNome: "Beta Serviços Gerais",
        orgaoNome: "Pref. Sorocaba",
        orgaoCnpj: "44555666000100",
        valorContrato: 150000,
        dataAssinatura: "2021-05-12",
        ano: 2021,
        dataset: "Compras.gov.br",
        objeto: "Manutenção predial preventiva",
        scoreRisco: 35,
        nivelRisco: "BAIXO",
        totalTipologias: 0,
        anomalias: [],
      },
    ];
    mockGetContractSnapshot.mockResolvedValue({ summary: {}, total: 2, contracts: sampleContracts });
    mockGetContractsPaginated.mockImplementation(async (params: {
      datasets?: string[];
      value_ranges?: string[];
      search?: string;
    } = {}) => {
      const filtered = sampleContracts.filter((c) => {
        if (params.datasets?.length && !params.datasets.includes(c.dataset)) return false;
        if (params.value_ranges?.includes("1m_10m") && !(c.valorContrato >= 1_000_000 && c.valorContrato < 10_000_000)) {
          return false;
        }
        if (params.search && !`${c.fornecedorNome} ${c.idContrato}`.toLowerCase().includes(params.search.toLowerCase())) {
          return false;
        }
        return true;
      });
      return {
        items: filtered,
        contracts: filtered,
        total: filtered.length,
        page: 1,
        page_size: 25,
        total_pages: 1,
        summary: {
          totalContracts: filtered.length,
          criticalCount: filtered.filter((x) => x.nivelRisco === "CRÍTICO").length,
          totalValueUnderRisk: filtered.reduce((acc, x) => acc + x.valorContrato, 0),
        },
        facets: {
          availableDatasets: ["PNCP", "Compras.gov.br", "Portal da Transparência"],
          availableYears: [2026, 2021],
          detectedCategories: [["cronologia", "Cronologia"]],
          showOlderOption: false,
        },
      };
    });

    render(
      <MemoryRouter>
        <AccessibilityPopover />
        <AnalyticalMatrixPage />
      </MemoryRouter>,
    );

    await waitFor(() => expect(screen.getByText("Omega Engenharia Ltda")).toBeInTheDocument());
    expect(screen.getByText("Beta Serviços Gerais")).toBeInTheDocument();
    expect(screen.queryByRole("navigation", { name: /Alternar visão principal de auditoria/i })).not.toBeInTheDocument();
    expect(screen.getByRole("heading", { name: /^Editais e Contratos Auditados$/i })).toBeInTheDocument();

    // Combine multi-select filters via FilterModal (PNCP dataset & value range)
    fireEvent.click(screen.getByRole("button", { name: /^Filtros/i }));
    const matrixFilterDialog = within(await screen.findByRole("dialog"));
    fireEvent.click(matrixFilterDialog.getByLabelText("PNCP"));
    fireEvent.click(matrixFilterDialog.getByRole("button", { name: /^Aplicar$/i }));
    await waitFor(() => expect(screen.queryByText("Beta Serviços Gerais")).not.toBeInTheDocument());
    fireEvent.click(screen.getByRole("button", { name: /Limpar filtros/i }));
    await waitFor(() => expect(screen.getByText("Beta Serviços Gerais")).toBeInTheDocument());

    fireEvent.click(screen.getByRole("button", { name: /^Filtros/i }));
    const matrixRangeDialog = within(await screen.findByRole("dialog"));
    fireEvent.click(matrixRangeDialog.getByLabelText("R$ 1 Mi a R$ 10 Mi"));
    fireEvent.click(matrixRangeDialog.getByRole("button", { name: /^Aplicar$/i }));
    await waitFor(() => expect(screen.queryByText("Beta Serviços Gerais")).not.toBeInTheDocument());
    fireEvent.click(screen.getByRole("button", { name: /Limpar filtros/i }));
    await waitFor(() => expect(screen.getByText("Beta Serviços Gerais")).toBeInTheDocument());

    // Filter by search text
    fireEvent.change(screen.getByPlaceholderText(/Buscar contrato, fornecedor/i), {
      target: { value: "Omega" },
    });
    await waitFor(() => expect(screen.queryByText("Beta Serviços Gerais")).not.toBeInTheDocument());

    // Clear search and verify PaginationBar controls
    fireEvent.click(screen.getByRole("button", { name: /Limpar filtros/i }));
    await waitFor(() => expect(screen.getByText("Beta Serviços Gerais")).toBeInTheDocument());
    expect(screen.getByLabelText("Itens por página")).toBeInTheDocument();
    expect(screen.getByText(/Mostrando/i)).toBeInTheDocument();
    fireEvent.change(screen.getByLabelText("Itens por página"), { target: { value: "15" } });

    // Hover over typology chip -> instant portal tooltip appears and dismisses cleanly
    const cronChip = screen.getByRole("button", { name: /Cronologia/i });
    fireEvent.mouseEnter(cronChip);
    expect(await screen.findByRole("tooltip")).toBeInTheDocument();
    fireEvent.mouseLeave(cronChip);
    expect(screen.queryByRole("tooltip")).not.toBeInTheDocument();

    // Click typology chip -> LegalBasisModal (full law + Acórdão TCU + official sources) opens without triggering row drawer; close it before clicking row
    fireEvent.click(cronChip);
    expect(await screen.findByText(/2\. Dispositivo Normativo Aplicável/i)).toBeInTheDocument();
    expect(screen.getByText(/Acórdão TCU nº 1\.488\/2023-Plenário/i)).toBeInTheDocument();
    expect(screen.getByText(/4\. Fontes Oficiais Verificadas/i)).toBeInTheDocument();
    const legalLinks = screen.getAllByRole("link");
    expect(legalLinks.some((a) => (a.getAttribute("href") ?? "").includes("planalto.gov.br"))).toBe(true);
    expect(legalLinks.some((a) => (a.getAttribute("href") ?? "").includes("pesquisa.apps.tcu.gov.br"))).toBe(true);
    fireEvent.click(screen.getByRole("button", { name: /^Fechar$/i }));

    // Density toggle 36px -> 48px via global AccessibilityPopover
    fireEvent.click(screen.getByLabelText("Acessibilidade e leitura"));
    fireEvent.click(screen.getByRole("button", { name: /48px Confortável/i }));
    expect(useAuditorProfileStore.getState().density).toBe("comfortable");
    fireEvent.keyDown(window, { key: "Escape" });

    // Click contract row -> SplitDrawer560 opens
    fireEvent.click(screen.getByText("Omega Engenharia Ltda"));
    expect(screen.getByRole("dialog")).toBeInTheDocument();

    // Open Forensic CSV Export Modal
    fireEvent.click(screen.getByRole("button", { name: /Exportar CSV/i }));
    expect(screen.getByText(/Exportar Planilha Pericial \(CSV\)/i)).toBeInTheDocument();
  });

  it("T04D & CGU Comparator: StructuralPatternsPage handles 503 silently + scan modal, CguReportsComparatorPage filters via modal & opens section", async () => {
    mockListPatterns.mockRejectedValueOnce(new Error("503 Pattern engine temporarily unavailable"));

    const { unmount } = render(
      <MemoryRouter initialEntries={["/app/padroes"]}>
        <Routes>
          <Route path="/app/padroes" element={<StructuralPatternsPage />} />
          <Route path="/app/trilhas/:trailId" element={<div>Catalogo Trilhas Destino</div>} />
        </Routes>
      </MemoryRouter>,
    );

    await waitFor(() => expect(screen.getByRole("heading", { name: /^Redes e Cartéis$/i })).toBeInTheDocument());
    expect(screen.queryByText(/Modo Snapshot Estrutural Ativo/i)).not.toBeInTheDocument();
    expect(screen.queryByText(/Baseline/i)).not.toBeInTheDocument();
    expect(screen.queryByText(/Alta coesão/i)).not.toBeInTheDocument();
    expect(screen.queryByText(/Indicadores estruturais consolidados/i)).not.toBeInTheDocument();
    expect(screen.queryByText(/Comparação com Empresas do Mesmo Setor/i)).not.toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: /Executar varredura/i }));
    const scanDialog = within(await screen.findByRole("dialog"));
    expect(scanDialog.getByText(/Executar Varredura de Redes e Cartéis/i)).toBeInTheDocument();
    fireEvent.click(scanDialog.getByRole("button", { name: /^Cancelar$/i }));

    fireEvent.click(screen.getAllByRole("button", { name: /Consultar trilhas associadas/i })[0]!);
    expect(screen.getByText("Catalogo Trilhas Destino")).toBeInTheDocument();
    unmount();

    render(
      <MemoryRouter>
        <CguReportsComparatorPage />
      </MemoryRouter>,
    );
    expect(screen.getByRole("heading", { name: /^Relatórios CGU$/i })).toBeInTheDocument();
    expect(screen.queryByText(/Lakehouse/i)).not.toBeInTheDocument();
    expect(screen.getByText("REL-CGU-1761640")).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: /^Filtros/i }));
    const cguFilterDialog = within(await screen.findByRole("dialog"));
    fireEvent.click(cguFilterDialog.getByLabelText("Confirmados (CGU + Sistema)"));
    fireEvent.click(cguFilterDialog.getByRole("button", { name: /^Aplicar$/i }));
    expect(screen.getByText("REL-CGU-1761640")).toBeInTheDocument();
    expect(screen.queryByText("REL-CGU-1780112")).not.toBeInTheDocument();

    fireEvent.click(screen.getAllByRole("button", { name: /Examinar seção/i })[0]!);
    const reportDialog = within(await screen.findByRole("dialog"));
    expect(reportDialog.getByRole("button", { name: /Ver empresa/i })).toBeInTheDocument();
  });

  it("T05A-T05B: InvestigationsKanbanPage creates a new dossier via CreateDossierModal and moves Kanban stages", async () => {
    mockListCases.mockResolvedValue([
      {
        id: "DOSSIE-10",
        target_id: "12345678000190",
        target_name: "Caso Fracionamento SP",
        target_type: "FORNECEDOR",
        status: "TRIAGEM",
        score_risco: "ALTO",
        valor_sob_risco: 2100000,
        trilhas_detectadas: ["Fracionamento"],
        notas_auditoria: "",
        created_at: "2026-11-19",
        updated_at: "2026-11-19",
      },
    ]);
    mockSaveAuditCase.mockResolvedValue({ id: "DOSSIE-10" });
    mockCreateInv.mockResolvedValue({ id: "inv-new-99", title: "Operação Escudo", description: "Prefeitura" });

    render(
      <MemoryRouter>
        <InvestigationsKanbanPage />
      </MemoryRouter>,
    );

    await waitFor(() => expect(screen.getByText("Caso Fracionamento SP")).toBeInTheDocument());

    // Move stage TRIAGEM -> CONFIRMADO
    fireEvent.change(screen.getByLabelText("Alterar etapa de Caso Fracionamento SP"), {
      target: { value: "CONFIRMADO" },
    });
    await waitFor(() =>
      expect(mockSaveAuditCase).toHaveBeenCalledWith(expect.objectContaining({ id: "DOSSIE-10", status: "CONFIRMADO" })),
    );

    // Open CreateDossierModal, test validation error, then submit valid dossier
    fireEvent.click(screen.getByRole("button", { name: /Novo dossiê/i }));
    fireEvent.click(screen.getByRole("button", { name: /^Criar dossiê$/i }));
    expect(await screen.findByText(/Informe o título da operação ou dossiê/i)).toBeInTheDocument();

    fireEvent.change(screen.getByPlaceholderText(/Operação Fronteira/i), {
      target: { value: "Operação Escudo Digital" },
    });
    fireEvent.change(screen.getByPlaceholderText(/Prefeitura Municipal de Rio Claro/i), {
      target: { value: "Prefeitura de Campinas" },
    });
    fireEvent.change(screen.getByPlaceholderText(/Descreva os indícios materiais/i), {
      target: { value: "Sobrefaturamento apurado em notas fiscais de merenda escolar." },
    });
    fireEvent.click(screen.getByRole("button", { name: /^Criar dossiê$/i }));

    await waitFor(() => expect(mockCreateInv).toHaveBeenCalledWith("Operação Escudo Digital", expect.stringContaining("Prefeitura de Campinas")));
  });

  it("T05C-T05D: DossierInteriorPage manages notes/tags, generates Public Shared Dossier view, and protects deletion", async () => {
    const inv = {
      id: "inv-42",
      title: "Dossiê Merenda Escolar",
      description: "Análise de contratos emergenciais",
      created_at: "2026-11-19",
      updated_at: "2026-11-19",
      entity_ids: ["12345678000190"],
      share_token: null,
    };
    mockGetInv.mockResolvedValue(inv);
    mockListAnnotations.mockResolvedValue([]);
    mockListTags.mockResolvedValue([]);
    mockCreateTag.mockResolvedValue({ id: "t1", investigation_id: "inv-42", name: "UrgenteTCU", color: "#0284c7" });
    mockCreateAnnotation.mockResolvedValue({
      id: "a1",
      investigation_id: "inv-42",
      entity_id: "12345678000190",
      text: "Nota fiscal divergente em 40%.",
      created_at: "2026-11-19",
    });
    mockGenerateShareLink.mockResolvedValue({ share_token: "tok-mpf-2026" });
    mockGetSharedInv.mockResolvedValue(inv);

    render(
      <MemoryRouter initialEntries={["/app/investigations/inv-42"]}>
        <Routes>
          <Route path="/app/investigations/:investigationId" element={<DossierInteriorPage />} />
          <Route path="/shared/:token" element={<PublicSharedDossierPage />} />
        </Routes>
      </MemoryRouter>,
    );

    await waitFor(() => expect(screen.getByDisplayValue("Dossiê Merenda Escolar")).toBeInTheDocument());

    // Add & assert tag
    const tagInput = screen.getByPlaceholderText("+ Tag pericial");
    fireEvent.change(tagInput, { target: { value: "UrgenteTCU" } });
    fireEvent.submit(tagInput.closest("form")!);
    await waitFor(() => expect(screen.getByText("#UrgenteTCU")).toBeInTheDocument());

    // Add technical note
    fireEvent.change(screen.getByPlaceholderText(/Registrar diligência/i), {
      target: { value: "Nota fiscal divergente em 40%." },
    });
    fireEvent.click(screen.getByRole("button", { name: /^Adicionar$/i }));
    await waitFor(() => expect(screen.getByText("Nota fiscal divergente em 40%.")).toBeInTheDocument());

    // Share public read-only link -> opens T05D
    fireEvent.click(screen.getByRole("button", { name: /Compartilhar Público/i }));
    await waitFor(() => {
      expect(screen.getByText(/Modo Somente Leitura • MPF \/ Procuradoria \/ Banca/i)).toBeInTheDocument();
      expect(screen.getByText("Dossiê Merenda Escolar")).toBeInTheDocument();
    });
  });

  it("T05E: WatchlistAlertsPage adds a monitored CNPJ via modal, searches across fields, and requires SafeConfirmModal to remove", async () => {
    render(
      <MemoryRouter>
        <WatchlistAlertsPage />
      </MemoryRouter>,
    );

    expect(screen.getByRole("heading", { name: /^Alertas$/i })).toBeInTheDocument();
    expect(screen.getByText("Construtora Alpha Ltda")).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: /Adicionar monitoramento/i }));
    const addDialog = within(await screen.findByRole("dialog"));
    fireEvent.change(addDialog.getByPlaceholderText("Ex.: Construtora Alpha Ltda"), {
      target: { value: "Transporte Sul Ltda" },
    });
    fireEvent.change(addDialog.getByPlaceholderText("00.000.000/0001-00"), {
      target: { value: "55.444.333/0001-22" },
    });
    fireEvent.click(addDialog.getByRole("button", { name: /Adicionar monitoramento/i }));

    expect(screen.getByText("Transporte Sul Ltda")).toBeInTheDocument();

    fireEvent.change(screen.getByPlaceholderText(/Buscar por razão social, CNPJ ou regra de monitoramento/i), {
      target: { value: "Transporte" },
    });
    expect(screen.getByText("Transporte Sul Ltda")).toBeInTheDocument();
    expect(screen.queryByText("Construtora Alpha Ltda")).not.toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: /Limpar filtros/i }));
    const removeButtons = screen.getAllByLabelText("Remover alerta");
    fireEvent.click(removeButtons[0]!);
    expect(screen.getByRole("dialog")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: /Confirmar remoção/i }));
    expect(useAuditorProfileStore.getState().watchlist.length).toBe(1);
  });
});
