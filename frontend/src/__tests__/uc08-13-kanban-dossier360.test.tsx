import { fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router";
import { beforeEach, describe, expect, it, vi } from "vitest";

const { mockListCases, mockDeleteCase, mockCreateInv, mockGetEntity, mockGetGraph, mockGetDiagnostic, mockGetExposure, mockGetTimeline } =
  vi.hoisted(() => ({
    mockListCases: vi.fn(),
    mockDeleteCase: vi.fn(),
    mockCreateInv: vi.fn(),
    mockGetEntity: vi.fn(),
    mockGetGraph: vi.fn(),
    mockGetDiagnostic: vi.fn(),
    mockGetExposure: vi.fn(),
    mockGetTimeline: vi.fn(),
  }));

vi.mock("@/core/api/endpoints", async () => {
  const actual = await vi.importActual<typeof import("@/core/api/endpoints")>("@/core/api/endpoints");
  return {
    ...actual,
    listAuditCases: mockListCases,
    deleteAuditCase: mockDeleteCase,
    saveAuditCase: vi.fn().mockResolvedValue({ id: "DOSSIE-1", target_id: "inv-1", target_name: "Op", target_type: "FORNECEDOR", status: "TRIAGEM", score_risco: "CRITICA", valor_sob_risco: 0, trilhas_detectadas: [], notas_auditoria: "", created_at: "", updated_at: "" }),
    listInvestigations: vi.fn().mockResolvedValue({ investigations: [], total: 0 }),
    createInvestigation: mockCreateInv,
    getEntityByElementId: mockGetEntity,
    getGraphData: mockGetGraph,
    getEntityDiagnostic: mockGetDiagnostic,
    getEntityExposure: mockGetExposure,
    getEntityTimeline: mockGetTimeline,
    getBaseline: vi.fn().mockResolvedValue({
      comparisons: [
        {
          company_name: "Construtora Alpha Ltda",
          company_cnpj: "12345678000190",
          company_id: "comp-360",
          contract_count: 2,
          total_value: 9500000,
          peer_count: 14,
          peer_avg_contracts: 1.5,
          peer_avg_value: 2500000,
          contract_ratio: 1.3,
          value_ratio: 3.8,
          comparison_dimension: "CNAE/UF",
          comparison_key: "Obras / SP",
        },
      ],
    }),
  };
});

import { InvestigationsKanbanPage } from "@/pages/InvestigationsKanbanPage";
import { CompanyDossier360Page } from "@/pages/CompanyDossier360Page";
import { MobileFieldSimulator } from "@/layouts/MobileFieldSimulator";
import { RevenueEvolutionChart } from "@/widgets/company-360/RevenueEvolutionChart";
import { MunicipalGeoMap } from "@/widgets/company-360/MunicipalGeoMap";
import { useAuditDataStore } from "@/core/domain/useAuditDataStore";

describe("Flows UC-08 to UC-13: Kanban, Safe Delete Modal, Dossier 360 (6 Tabs), Revenue, Geo & Mobile Field", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    useAuditDataStore.getState().invalidateCache();
    useAuditDataStore.setState({ contracts: [], vendors: [] });
  });

  it("UC-08 & UC-10: Kanban board enforces SafeConfirmModal before deleting a dossier", async () => {
    mockListCases.mockResolvedValue([
      {
        id: "DOSSIE-2026-0042",
        target_id: "12345678000190",
        target_name: "Operação Fronteira",
        target_type: "FORNECEDOR",
        status: "EM_ANALISE",
        score_risco: "CRÍTICO",
        valor_sob_risco: 18420000,
        trilhas_detectadas: ["Conluio"],
        notas_auditoria: "",
        created_at: "2026-11-19",
        updated_at: "2026-11-19",
      },
    ]);
    mockDeleteCase.mockResolvedValue(undefined);

    render(
      <MemoryRouter>
        <InvestigationsKanbanPage />
      </MemoryRouter>,
    );

    await waitFor(() => expect(screen.getByText("Operação Fronteira")).toBeInTheDocument());
    expect(screen.getAllByText("1. Triagem Inicial").length).toBeGreaterThanOrEqual(1);
    expect(screen.getAllByText("2. Em Instrução").length).toBeGreaterThanOrEqual(1);
    expect(screen.getAllByText("3. Evidências Juntadas").length).toBeGreaterThanOrEqual(1);
    expect(screen.getAllByText("4. Encaminhamento TCE / MP").length).toBeGreaterThanOrEqual(1);

    fireEvent.click(screen.getByRole("button", { name: /Remover caso Operação Fronteira/i }));
    expect(screen.getByRole("dialog")).toBeInTheDocument();
    expect(mockDeleteCase).not.toHaveBeenCalled();

    fireEvent.click(screen.getByRole("button", { name: /^Remover Dossiê$/i }));
    await waitFor(() => expect(mockDeleteCase).toHaveBeenCalledWith("DOSSIE-2026-0042"));
  });

  it("UC-11, UC-12 & UC-13: CompanyDossier360 renders all 6 prototype tabs + Revenue tooltip + Municipal click filter", async () => {
    mockGetEntity.mockResolvedValue({
      id: "comp-360",
      type: "company",
      is_pep: false,
      sources: [],
      properties: { nome: "Construtora Alpha Ltda", cnpj: "12345678000190", capital_social: 50000 },
    });
    mockGetGraph.mockResolvedValue({
      center_id: "comp-360",
      nodes: [
        {
          id: "c1",
          label: "CT-45/2024",
          type: "contract",
          properties: { objeto: "Pavimentação", valor_final: 9000000, data_assinatura: "2022-05-10", municipio: "Rio Claro", uf: "SP" },
          sources: [],
        },
        {
          id: "c2",
          label: "CT-02/2021",
          type: "contract",
          properties: { objeto: "Drenagem", valor_final: 500000, data_assinatura: "2021-03-10", municipio: "Araras", uf: "SP" },
          sources: [],
        },
        {
          id: "s1",
          label: "Carlos Eduardo",
          type: "person",
          document_id: "12348291800",
          properties: { qualificacao: "Sócio-Administrador" },
          sources: [],
        },
      ],
      edges: [{ id: "e1", source: "s1", target: "comp-360", type: "SOCIO_DE", properties: {}, confidence: 1, sources: [] }],
    });
    mockGetDiagnostic.mockResolvedValue({
      target_id: "comp-360",
      target_labels: ["company"],
      target_name: "Construtora Alpha Ltda",
      total_anomalias: 1,
      score_risco: "CRITICO",
      anomalias: [{ id: "a1", tipo: "CEIS", titulo: "Alerta CGU", gravidade: "CRITICA", explicacao_fato: "Achado CGU", fundamentacao_legal: "Lei 14.133", nos_envolvidos: ["comp-360"] }],
      anomalous_node_ids: ["comp-360"],
    });
    mockGetExposure.mockResolvedValue({ entity_id: "comp-360", exposure_index: 90, factors: [], peer_group: "Obras", peer_count: 10, sources: [] });
    mockGetTimeline.mockResolvedValue({ entity_id: "comp-360", events: [], total: 0, next_cursor: null });

    render(
      <MemoryRouter initialEntries={["/app/empresa/comp-360"]}>
        <Routes>
          <Route path="/app/empresa/:entityId" element={<CompanyDossier360Page />} />
        </Routes>
      </MemoryRouter>,
    );

    await waitFor(() => expect(screen.getByText("Construtora Alpha Ltda")).toBeInTheDocument());
    expect(screen.getByText("Risco 90/100")).toBeInTheDocument();
    expect(screen.getByText("90/100")).toBeInTheDocument();
    expect(screen.queryByText(/9000\/100/)).not.toBeInTheDocument();
    expect(screen.getByText(/Salto Quântico em 2022/i)).toBeInTheDocument();
    expect(await screen.findByText(/Comparação com Empresas do Mesmo Setor/i)).toBeInTheDocument();
    expect(screen.getByText(/3\.8x média/i)).toBeInTheDocument();

    const origPrint = window.print;
    const printSpy = vi.fn();
    window.print = printSpy;
    fireEvent.click(screen.getByRole("button", { name: /^Ações$/i }));
    fireEvent.click(screen.getByRole("menuitem", { name: /Imprimir \/ PDF/i }));
    expect(printSpy).toHaveBeenCalledTimes(1);
    window.print = origPrint;

    fireEvent.click(screen.getByRole("tab", { name: /2\. Mapa/i }));
    expect(screen.getByText(/Monopsônio Municipal/i)).toBeInTheDocument();

    fireEvent.click(screen.getByRole("tab", { name: /3\. Quadro Societário/i }));
    const tabpanelQsa = within(screen.getByRole("tabpanel"));
    expect(tabpanelQsa.getByText(/Carlos Eduardo/i)).toBeInTheDocument();
    expect(tabpanelQsa.getByText(/\*\*\*\.482\.918-\*\*/)).toBeInTheDocument();

    fireEvent.click(screen.getByRole("tab", { name: /6\. Relatórios CGU/i }));
    const tabpanelCgu = within(screen.getByRole("tabpanel"));
    expect(tabpanelCgu.getByText("Alerta CGU")).toBeInTheDocument();
    fireEvent.click(tabpanelCgu.getByText("Alerta CGU"));
    expect(await screen.findByText(/Achado no Sistema BR-ACC Audit/i)).toBeInTheDocument();
    expect(screen.getByText(/Enquadramento e Base CGU/i)).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: /Fechar janela/i }));

    const printSummary = within(screen.getByLabelText("Relatório consolidado para impressão"));
    expect(printSummary.getByText(/Carlos Eduardo/i)).toBeInTheDocument();
    expect(printSummary.getByText(/Alerta CGU/i)).toBeInTheDocument();
  });

  it("UC-11b: CguLakehouseTab renders hybrid ML calibration scores and log-odds factors", async () => {
    mockGetEntity.mockResolvedValue({
      id: "comp-ml-1",
      type: "company",
      is_pep: false,
      sources: [],
      properties: { nome: "Fornecedor Híbrido S.A.", cnpj: "12345678000195", capital_social: 100000 },
    });
    mockGetGraph.mockResolvedValue({ center_id: "comp-ml-1", nodes: [], edges: [] });
    mockGetDiagnostic.mockResolvedValue({
      target_id: "comp-ml-1",
      target_labels: ["Fornecedor"],
      target_name: "Fornecedor Híbrido S.A.",
      total_anomalias: 1,
      score_risco: "ALTO",
      score_ponderado: 36.0,
      score_risco_calibrado: "ALTO",
      score_hibrido_ml: 72.4,
      score_hibrido_ml_calibrado: 52.6,
      score_ensemble: 54.2,
      ml_top_fatores: [
        { feature: "log_avg_val", label: "Ticket médio contratual (log)", valor: 13.8, contribuicao_logit: 0.94 },
        { feature: "eb_relampago", label: "Taxa Bayesiana de edital relâmpago", valor: 0.2, contribuicao_logit: -0.18 },
      ],
      anomalias: [],
      anomalous_node_ids: [],
    });
    mockGetExposure.mockResolvedValue({ entity_id: "comp-ml-1", exposure_index: 54, factors: [], peer_group: "Serviços", peer_count: 8, sources: [] });
    mockGetTimeline.mockResolvedValue({ entity_id: "comp-ml-1", events: [], total: 0, next_cursor: null });

    render(
      <MemoryRouter initialEntries={["/app/empresa/comp-ml-1?tab=cgu"]}>
        <Routes>
          <Route path="/app/empresa/:entityId" element={<CompanyDossier360Page />} />
        </Routes>
      </MemoryRouter>,
    );

    await waitFor(() => expect(screen.getByText("Fornecedor Híbrido S.A.")).toBeInTheDocument());
    expect(screen.getByText("Híbrido: v3 + L2-LogReg")).toBeInTheDocument();
    expect(screen.getByText("Score Híbrido (Ensemble)")).toBeInTheDocument();
    expect(screen.getByText(/v3 36 · ML 72 \(50\/50\)/i)).toBeInTheDocument();
    expect(screen.getByText(/Priorização Híbrida Explicável/i)).toBeInTheDocument();
    expect(screen.getByText("36/100")).toBeInTheDocument();
    expect(screen.getByText("72.4/100")).toBeInTheDocument();
    expect(screen.getByText(/Prob\. calibrada \(Elkan\): 52\.6%/i)).toBeInTheDocument();
    expect(screen.getByText("54.2/100")).toBeInTheDocument();
    expect(screen.getByText("Ticket médio contratual (log)")).toBeInTheDocument();
    expect(screen.getByText("+0.94 log-odds")).toBeInTheDocument();
    expect(screen.getByText("-0.18 log-odds")).toBeInTheDocument();
  });

  it("UC-12 & UC-13 direct widgets + Dra. Carla Mobile Field Simulator (390x844)", () => {
    render(<RevenueEvolutionChart series={[{ year: 2021, amount: 100000 }, { year: 2022, amount: 800000 }]} />);
    fireEvent.click(screen.getByRole("button", { name: /^Acumulado$/i }));
    fireEvent.click(screen.getByRole("button", { name: /Inspecionar receita de 2022/i }));
    expect(screen.getByRole("status")).toHaveTextContent(/\+700%/);

    render(
      <MunicipalGeoMap
        locations={[{ municipality: "Rio Claro", uf: "SP", amount: 900000, count: 1 }]}
        contracts={[{ id: "1", label: "Asfalto SP", municipality: "Rio Claro", uf: "SP", amount: 900000 }]}
      />,
    );
    // Switch basemap mode: Limpo -> Ruas (OSM) -> Offline (IBGE)
    expect(screen.getByRole("group", { name: /Estilo do mapa base/i })).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: /Offline \(IBGE\)/i }));
    expect(screen.getByText(/Modo 100% offline: malha vetorial oficial do IBGE/i)).toBeInTheDocument();

    // Drill-down Level 1 (Brasil) -> Level 2 (Estado SP) -> Level 3 (Município Rio Claro/SP)
    fireEvent.click(screen.getByRole("button", { name: /Estado São Paulo \(SP\)/i }));
    expect(screen.getByText(/Municípios Contratantes em SP/i)).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: /Filtrar contratos em Rio Claro\/SP/i }));
    expect(screen.getByText(/Asfalto SP/i)).toBeInTheDocument();

    render(<MobileFieldSimulator onExit={vi.fn()} />);
    expect(screen.getByText(/Viewport Mobile 390×844/i)).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: /Dossiê/i }));
    expect(screen.getByText(/Nota rápida de vistoria in loco/i)).toBeInTheDocument();
  });
});
