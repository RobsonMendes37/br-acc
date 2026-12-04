import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router";
import { beforeEach, describe, expect, it, vi } from "vitest";

const {
  mockGetSummary,
  mockGetTrailRows,
  mockGetAIAudit,
  mockPostAIAuditChat,
  mockGetGraph,
  mockGetBatchDiagnostics,
  mockSaveAuditCase,
  mockSyncStatus,
  mockStartSync,
} = vi.hoisted(() => ({
  mockGetSummary: vi.fn(),
  mockGetTrailRows: vi.fn(),
  mockGetAIAudit: vi.fn(),
  mockPostAIAuditChat: vi.fn(),
  mockGetGraph: vi.fn(),
  mockGetBatchDiagnostics: vi.fn(),
  mockSaveAuditCase: vi.fn(),
  mockSyncStatus: vi.fn(),
  mockStartSync: vi.fn(),
}));

vi.mock("@/core/api/endpoints", async () => {
  const actual = await vi.importActual<typeof import("@/core/api/endpoints")>("@/core/api/endpoints");
  return {
    ...actual,
    getSnapshotSummary: mockGetSummary,
    getTrailRows: mockGetTrailRows,
    getAIAuditReport: mockGetAIAudit,
    postAIAuditChat: mockPostAIAuditChat,
    getGraphData: mockGetGraph,
    getBatchDiagnostics: mockGetBatchDiagnostics,
    getVendorsDashboard: vi.fn().mockResolvedValue({
      summary: { totalVendors: 1, criticalCount: 1, totalValueUnderRisk: 980000 },
      total: 1,
      topEntityRef: "11222333000181",
    }),
    getContractsDashboard: vi.fn().mockResolvedValue({
      summary: { totalContracts: 0, criticalCount: 0, totalValueUnderRisk: 0 },
      total: 0,
    }),
    getVendorsPaginated: vi.fn().mockResolvedValue({
      items: [
        {
          cnpj: "11222333000181",
          nome: "Omega Suprimentos Ltda",
          scoreRisco: 96,
          nivelRisco: "CRÍTICO",
          totalOcorrencias: 3,
          totalContratosUnicos: 2,
          valorTotalSobRisco: 980000,
          contratosIds: ["CTR-1"],
          anomalias: [
            { categoryId: "inidoneidade", categoryName: "Inidoneidade CEIS/CNEP", accentColor: "#dc2626", count: 1, items: [] },
          ],
        },
      ],
      total: 1,
      page: 1,
      page_size: 25,
      total_pages: 1,
      summary: { totalVendors: 1, criticalCount: 1, totalValueUnderRisk: 980000 },
    }),
    getVendorDetail: vi.fn().mockResolvedValue({
      cnpj: "11222333000181",
      nome: "Omega Suprimentos Ltda",
      scoreRisco: 96,
      nivelRisco: "CRÍTICO",
      totalOcorrencias: 3,
      totalContratosUnicos: 2,
      valorTotalSobRisco: 980000,
      contratosIds: ["CTR-1"],
      anomalias: [
        { categoryId: "inidoneidade", categoryName: "Inidoneidade CEIS/CNEP", accentColor: "#dc2626", count: 1, items: [] },
      ],
    }),
    getContractSnapshot: vi.fn().mockResolvedValue({ summary: {}, total: 0, contracts: [] }),
    getVendorSnapshot: vi.fn().mockResolvedValue({
      vendors: [
        {
          cnpj: "11222333000181",
          nome: "Omega Suprimentos Ltda",
          scoreRisco: 96,
          nivelRisco: "CRÍTICO",
          totalOcorrencias: 3,
          totalContratosUnicos: 2,
          valorTotalSobRisco: 980000,
          contratosIds: ["CTR-1"],
          anomalias: [
            { categoryId: "inidoneidade", categoryName: "Inidoneidade CEIS/CNEP", accentColor: "#dc2626", count: 1, items: [] },
          ],
        },
      ],
    }),
    saveAuditCase: mockSaveAuditCase,
    dataSyncService: {
      getStatus: mockSyncStatus,
      getHistory: vi.fn().mockResolvedValue([]),
      getSyncStatus: vi.fn().mockResolvedValue({ running: false, stage: "Concluído", percentage: 100, log: [] }),
      startSync: mockStartSync,
      cancelSync: vi.fn(),
    },
  };
});

import { CATEGORIES, CATEGORY_BY_ID } from "@/core/domain/trilhasCatalog";
import { AuditTrailsCatalogPage } from "@/pages/AuditTrailsCatalogPage";
import { AuditTrailDetailPage } from "@/pages/AuditTrailDetailPage";
import { SanctionedVendorsPage } from "@/pages/SanctionedVendorsPage";
import { GraphConluioExplorerPage } from "@/pages/GraphConluioExplorerPage";
import { AIAuditReportPanel } from "@/widgets/inspection-drawer/AIAuditReportPanel";
import { ForensicCsvExportModal } from "@/widgets/inspection-drawer/ForensicCsvExportModal";
import { DataSyncModal } from "@/widgets/data-sync/DataSyncModal";
import { useAuditDataStore } from "@/core/domain/useAuditDataStore";
import { useAuditorProfileStore, DEFAULT_FAVORITE_TRAILS } from "@/core/domain/useAuditorProfileStore";

describe("Flows UC-01 to UC-07 & UC-09: Trilhas, Gaveta 560px, IA Offline, CSV, Grafo & Sync", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    localStorage.clear();
    useAuditDataStore.getState().invalidateCache();
    useAuditDataStore.setState({ counts: {}, trailRows: {}, contracts: [], vendors: [], error: null });
    useAuditorProfileStore.setState({
      favoriteTrailIds: DEFAULT_FAVORITE_TRAILS,
      trailViewScope: "favorites",
      favoriteEntityIds: ["n1"],
    });
    Object.assign(navigator, { clipboard: { writeText: vi.fn().mockResolvedValue(undefined) } });
  });

  it("UC-01: Catalog renders 90 Trilhas de Auditoria, hides macro-theme counts in Favoritas, and shows them in Todas (90)", async () => {
    expect(CATEGORIES).toHaveLength(90);
    for (const id of [
      "licitante_unico_competitivo",
      "cancelamento_concorrente_edital",
      "co_vencedor_recorrente_competitivo",
      "proposta_no_teto_competitivo",
    ]) {
      const cfg = CATEGORY_BY_ID.get(id);
      expect(cfg).toBeDefined();
      expect(cfg!.fullLaw).toContain("Lei");
      expect(cfg!.controlGuidance.length).toBeGreaterThan(20);
    }
    mockGetSummary.mockResolvedValue({ counts: { cronologia: 14, inidoneidade: 9 }, gerado_em: "2026-11-19", status: "ready" });

    render(
      <MemoryRouter>
        <AuditTrailsCatalogPage />
      </MemoryRouter>,
    );

    await waitFor(() => {
      expect(screen.getByRole("heading", { name: /^Trilhas de Auditoria$/i, level: 1 })).toBeInTheDocument();
      expect(screen.getByRole("heading", { name: /^Trilhas de Auditoria$/i, level: 2 })).toBeInTheDocument();
    });
    expect(screen.queryByText(/Teto Outlier|Motor de Anomalias/i)).not.toBeInTheDocument();

    // In Favoritas mode, macro-theme tabs bar must NOT be rendered
    expect(screen.queryByRole("tablist", { name: /Macro-temas do catálogo geral/i })).not.toBeInTheDocument();
    expect(screen.getByRole("navigation", { name: /Paginação/i })).toBeInTheDocument();

    // Toggle between Favoritas (11 default) and Todas (90) -> Macro-theme tabs and multi-page pagination appear
    expect(screen.getByRole("button", { name: /^Favoritas \(11\)$/i })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /^Minhas Favoritas \(11\)$/i })).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: /^Todas \(90\)$/i }));
    expect(useAuditorProfileStore.getState().trailViewScope).toBe("all");
    expect(screen.getByRole("tablist", { name: /Macro-temas do catálogo geral/i })).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: /^Próxima$/i }));
    expect(screen.getByRole("button", { name: "Página 2" })).toHaveAttribute("aria-current", "page");

    // Star / Unstar a trail and switch to Donut Temas mode
    fireEvent.click(screen.getByRole("button", { name: /^Temas$/i }));
    expect(screen.getByRole("img", { name: /Composição por macro-tema/i })).toBeInTheDocument();

    // Verify "Ver Lei" opens LegalBasisModal with Law + TCU Acórdão + Copy Ementa
    const verLeiBtns = screen.getAllByRole("button", { name: /Ver lei e acórdão de/i });
    expect(verLeiBtns.length).toBeGreaterThanOrEqual(1);
    fireEvent.click(verLeiBtns[0]!);
    expect(await screen.findByText(/2\. Dispositivo Normativo Aplicável/i)).toBeInTheDocument();
    expect(screen.getByText(/3\. Jurisprudência & Precedentes \(TCU \/ STF\)/i)).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Copiar Ementa Pericial/i })).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: /^Fechar$/i }));
  });

  it("UC-02 & UC-09: Detail table opens SplitDrawer560 with LGPD masking, saves dossier case, and closes on Escape", async () => {
    mockGetTrailRows.mockResolvedValue({
      total: 1,
      items: [
        {
          id_contrato: "CTR-2024-88",
          cnpj_fornecedor: "12345678901",
          nome_fornecedor: "Alfa Obras Ltda",
          valor_contrato: 540000,
          dias_entre_edital_e_contrato: -12,
          data_assinatura: "2024-02-01",
          data_publicacao: "2024-02-13",
        },
      ],
    });
    mockSaveAuditCase.mockResolvedValue({ id: "case_1" });

    render(
      <MemoryRouter initialEntries={["/app/trilhas/cronologia"]}>
        <Routes>
          <Route path="/app/trilhas/:trailId" element={<AuditTrailDetailPage />} />
        </Routes>
      </MemoryRouter>,
    );

    await waitFor(() => expect(screen.getByText("Alfa Obras Ltda")).toBeInTheDocument());
    expect(screen.getByText("***.456.789-**")).toBeInTheDocument();
    expect(screen.getByText(/Dispositivo Legal Aplicável/i)).toBeInTheDocument();
    expect(screen.getByText(/Acórdão TCU nº 1\.488\/2023-Plenário/i)).toBeInTheDocument();
    expect(screen.getByRole("navigation", { name: /Paginação/i })).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: /Ver Lei & Acórdão/i }));
    expect(await screen.findByText(/4\. Fontes Oficiais Verificadas/i)).toBeInTheDocument();
    const links = screen.getAllByRole("link");
    expect(links.some((a) => (a.getAttribute("href") ?? "").includes("planalto.gov.br"))).toBe(true);
    expect(links.some((a) => (a.getAttribute("href") ?? "").includes("pesquisa.apps.tcu.gov.br"))).toBe(true);
    expect(screen.getByRole("button", { name: /Copiar Ementa Pericial/i })).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: /^Fechar$/i }));

    fireEvent.click(screen.getByText("Alfa Obras Ltda"));
    expect(screen.getAllByRole("dialog").length).toBeGreaterThanOrEqual(1);

    fireEvent.click(screen.getByRole("button", { name: /Adicionar à Investigação/i }));
    await waitFor(() => expect(mockSaveAuditCase).toHaveBeenCalled());

    fireEvent.keyDown(window, { key: "Escape" });
    await waitFor(() => expect(screen.queryAllByRole("dialog").length).toBe(0));
  });

  it("UC-03: AIAuditReportPanel renders online report + activates deterministic TCU fallback on offline error", async () => {
    mockGetAIAudit.mockRejectedValueOnce(new Error("Offline LLM"));

    render(<AIAuditReportPanel targetId="comp-99" targetName="Beta Obras S.A." />);
    fireEvent.click(screen.getByRole("button", { name: /Gerar Parecer Técnico Fundamentado/i }));

    await waitFor(() => {
      expect(screen.getByText(/Modo Determinístico TCU \(IA Offline\)/i)).toBeInTheDocument();
      expect(screen.getByText(/Matriz Legal e Recomendações/i)).toBeInTheDocument();
      expect(
        screen.getByText(/recomendação de inspeção documental e avaliação de medida cautelar/i),
      ).toBeInTheDocument();
    });
  });

  it("UC-03b: AIAuditReportPanel supports model selector, grounding view, suggested chips and unified entity chat", async () => {
    mockGetAIAudit.mockResolvedValueOnce({
      target_id: "comp-100",
      target_name: "Construtora Teste Ltda",
      target_labels: ["Fornecedor"],
      score_risco: "CRITICO",
      total_anomalias_grafo: 2,
      parecer_markdown: "### 1. Identificação e Perfil da Entidade\nEmpresa com contrato [CTR-01].",
      modelo_utilizado: "gemini-3.5-flash-lite",
      data_emissao: "2026-11-26T00:00:00Z",
      tempo_geracao_segundos: 1.4,
      verificacao_ancoragem: {
        fatos_verificados: 3,
        fatos_totais: 3,
        taxa_ancoragem: 1.0,
        secoes_completas: 5,
        linguagem_neutra: true,
        alertas_divergencia: [],
        termos_acusatorios: [],
      },
      contexto_subgrafo: { total_contratos_no_subgrafo: 2 },
      perguntas_sugeridas: ["Houve contrato assinado durante a vigência de sanção?"],
    });
    mockPostAIAuditChat.mockResolvedValue({
      target_id: "comp-100",
      target_name: "Construtora Teste Ltda",
      question: "Houve contrato assinado durante a vigência de sanção?",
      answer_markdown: "Sim, [CTR-01] foi assinado durante [SANC-01].",
      modelo_utilizado: "gemini-3.5-flash-lite",
      data_emissao: "2026-11-26T00:01:00Z",
      tempo_geracao_segundos: 0.9,
      verificacao_ancoragem: {
        fatos_verificados: 2,
        fatos_totais: 2,
        taxa_ancoragem: 1.0,
        secoes_completas: 0,
        linguagem_neutra: true,
        alertas_divergencia: [],
        termos_acusatorios: [],
      },
    });

    const { container, rerender } = render(<AIAuditReportPanel targetId="comp-100" targetName="Construtora Teste Ltda" />);

    fireEvent.change(screen.getByLabelText(/Modelo GraphRAG/i), { target: { value: "gemini-3.5-flash-lite" } });
    fireEvent.click(screen.getByRole("button", { name: /Gerar Parecer Técnico Fundamentado/i }));

    await waitFor(() => {
      expect(mockGetAIAudit).toHaveBeenCalledWith("comp-100", undefined, "gemini-3.5-flash-lite");
      expect(screen.getByText(/Ancoragem: 100% \(3\/3 fatos no subgrafo\)/i)).toBeInTheDocument();
    });

    expect(screen.getByTestId("graphrag-kpi-strip")).toBeInTheDocument();
    expect(screen.getByLabelText(/Legenda de evidências do parecer/i)).toBeInTheDocument();
    expect(container.querySelector('[data-evidence-tag="CTR"]')).toHaveTextContent("[CTR-01]");

    fireEvent.click(screen.getByRole("button", { name: /Expandir leitura/i }));
    expect(screen.getByRole("button", { name: /Modo compacto/i })).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: /Ver subgrafo de 2 saltos/i }));
    expect(screen.getByText(/Evidências Extraídas do Neo4j/i)).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: /Houve contrato assinado durante a vigência de sanção\?/i }));
    await waitFor(() => {
      expect(mockPostAIAuditChat).toHaveBeenCalledTimes(1);
      expect(
        screen.getByText(
          (_, el) =>
            el?.tagName === "P" &&
            /Sim, \[CTR-01\] foi assinado durante \[SANC-01\]\./i.test(el.textContent ?? ""),
        ),
      ).toBeInTheDocument();
    });
    expect(container.querySelector('[data-evidence-tag="SANC"]')).toHaveTextContent("[SANC-01]");

    fireEvent.change(screen.getByLabelText(/Pergunta ao GraphRAG/i), { target: { value: "Quais documentos requisitar?" } });
    fireEvent.click(screen.getByRole("button", { name: /^Perguntar$/i }));
    await waitFor(() => expect(mockPostAIAuditChat).toHaveBeenCalledTimes(2));

    rerender(<AIAuditReportPanel targetId="comp-200" targetName="Outra Empresa" />);
    expect(screen.queryByText(/Chat Investigativo Unificado/i)).not.toBeInTheDocument();
  });

  it("UC-04, UC-05, UC-06 & UC-07: CSV modal, Graph 2D, CEIS Vendors and DataSyncModal", async () => {
    const onCsv = vi.fn();
    const { unmount: unmountCsvModal } = render(
      <ForensicCsvExportModal
        open={true}
        onClose={vi.fn()}
        defaultFilename="tcu.csv"
        totalRecords={12}
        availableColumns={[{ key: "cnpj", label: "CNPJ" }]}
        onConfirm={onCsv}
      />,
    );
    fireEvent.click(screen.getByRole("button", { name: /Confirmar Exportação/i }));
    expect(onCsv).toHaveBeenCalledWith(expect.objectContaining({ delimiter: ";", filename: "tcu.csv" }));
    unmountCsvModal();

    mockGetGraph.mockResolvedValue({
      center_id: "n1",
      nodes: [
        { id: "n1", label: "Alfa", type: "company", properties: {}, sources: [] },
        { id: "n2", label: "Beta Ltda", type: "company", properties: {}, sources: [] },
        { id: "n3", label: "Sócio Gamma", type: "person", properties: {}, sources: [] },
      ],
      edges: [
        { id: "e1", source: "n1", target: "n2", type: "CONTROLA", properties: {}, confidence: 1, sources: [] },
        { id: "e2", source: "n2", target: "n3", type: "SOCIO_DE", properties: {}, confidence: 1, sources: [] },
      ],
    });
    mockGetBatchDiagnostics.mockResolvedValue({
      n2: { target_id: "n2", total_anomalias: 2, score_risco: "CRITICO", tags: ["CEIS", "Conluio"], anomalias_resumo: [] },
    });
    const { unmount: unmountGraph } = render(
      <MemoryRouter initialEntries={["/app/grafo/n1"]}>
        <Routes>
          <Route path="/app/grafo/:entityId" element={<GraphConluioExplorerPage />} />
        </Routes>
      </MemoryRouter>,
    );
    await waitFor(() =>
      expect(screen.getByTestId("cytoscape-graph-canvas")).toHaveTextContent("Nós renderizados: 3"),
    );
    await waitFor(() => expect(screen.getByRole("button", { name: /Anômalos \(1\)/i })).toBeInTheDocument());
    fireEvent.click(screen.getByRole("button", { name: /^3º Grau$/i }));
    await waitFor(() => expect(mockGetGraph).toHaveBeenCalledWith("n3", 1, undefined, expect.anything()));
    fireEvent.click(screen.getByRole("button", { name: /^Radial$/i }));
    fireEvent.click(screen.getByRole("button", { name: /^Todos$/i }));
    unmountGraph();

    render(
      <MemoryRouter>
        <SanctionedVendorsPage />
      </MemoryRouter>,
    );
    await waitFor(() => expect(screen.getByText("Omega Suprimentos Ltda")).toBeInTheDocument());
    expect(screen.queryByRole("navigation", { name: /Alternar visão principal de auditoria/i })).not.toBeInTheDocument();
    expect(screen.getByRole("heading", { name: /^Fornecedores Auditados$/i })).toBeInTheDocument();
    expect(screen.getByRole("navigation", { name: /Paginação/i })).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: /^Filtros/i }));
    expect(await screen.findByRole("dialog")).toHaveTextContent("Filtros de Fornecedores");
    expect(screen.getByLabelText("Ordenar fornecedores")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: /^Aplicar$/i }));

    // Quick-copy CNPJ + Export CSV modal
    fireEvent.click(screen.getByLabelText("Copiar CNPJ de Omega Suprimentos Ltda"));
    expect(navigator.clipboard.writeText).toHaveBeenCalledWith("11222333000181");
    fireEvent.click(screen.getByRole("button", { name: /Exportar CSV/i }));
    expect(await screen.findByText(/Exportar Planilha Pericial \(CSV\)/i)).toBeInTheDocument();
    fireEvent.keyDown(window, { key: "Escape" });

    // Hover + click anomaly chip to inspect instant tooltip & legal definition modal
    const inidChip = screen.getByRole("button", { name: /Inidoneidade CEIS\/CNEP/i });
    fireEvent.mouseEnter(inidChip);
    expect(await screen.findByRole("tooltip")).toBeInTheDocument();
    fireEvent.mouseLeave(inidChip);

    fireEvent.click(inidChip);
    expect(await screen.findByText(/2\. Dispositivo Normativo Aplicável/i)).toBeInTheDocument();
    expect(screen.getByText(/3\. Jurisprudência & Precedentes \(TCU \/ STF\)/i)).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: /^Fechar$/i }));

    // Open detailed Score Formula modal
    fireEvent.click(screen.getByRole("button", { name: /Fórmula do Score/i }));
    expect(await screen.findByText(/1\. Pesos Base por Família de Filtro/i)).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: /Fechar explicação/i }));

    mockSyncStatus.mockResolvedValue({
      datasets: [
        {
          id: "pncp",
          name: "PNCP — Contratos e Aditivos",
          description: "Portal Nacional",
          category: "Federal",
          resumable: true,
          periodicity: "Diária",
          files_count: 10,
          size_formatted: "1.2 GB",
          last_modified: "2026-11-19",
          status: "SINCRONIZADO",
        },
      ],
      total_datasets: 1,
      downloaded_count: 1,
      missing_count: 0,
      total_disk_formatted: "1.2 GB",
      sync_in_progress: false,
    });
    render(<DataSyncModal open={true} onClose={vi.fn()} />);
    await waitFor(() => expect(screen.getByText("PNCP — Contratos e Aditivos")).toBeInTheDocument());
    expect(screen.getByRole("heading", { name: /^Fontes de Dados$/i })).toBeInTheDocument();
    const modeSelect = screen.getByLabelText("Modo de atualização") as HTMLSelectElement;
    expect(modeSelect).toBeInTheDocument();
    expect(modeSelect.textContent).not.toContain("Incremental");
    expect(screen.getByText(/Observação/i)).toBeInTheDocument();
    expect(screen.getByText(/Em disco \(selecionadas\): 1\.20 GB/i)).toBeInTheDocument();
    expect(screen.getByLabelText("Selecionar todas as fontes")).toBeInTheDocument();
    expect(screen.getByText("Atualizada")).toBeInTheDocument();
    fireEvent.change(modeSelect, { target: { value: "full" } });
    expect(screen.getByRole("button", { name: /Iniciar carga completa \(~50 GB\)/i })).toBeInTheDocument();
    expect(screen.getByText(/Re-download estimado:/i)).toBeInTheDocument();
    fireEvent.click(screen.getByRole("tab", { name: /^Opções$/i }));
    expect(screen.getByText(/^Reprocessar automaticamente$/i)).toBeInTheDocument();
    expect(screen.getByText(/Código de verificação dos dados/i)).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Copiar código/i })).toBeInTheDocument();
  });
});
