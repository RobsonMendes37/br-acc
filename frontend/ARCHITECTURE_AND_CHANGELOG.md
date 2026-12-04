# Arquitetura do Frontend, Guia de Manutenção e Histórico de Alterações (BR-ACC Audit)

Este documento descreve a organização modular do frontend (`frontend/src/`), onde realizar manutenções futuras (cores, componentes, filtros, trilhas e gráficos) e o histórico cronológico das refatorações arquiteturais e de usabilidade realizadas.

---

## 1. Mapa de Diretórios e Responsabilidades

```text
frontend/src/
├── core/
│   ├── api/
│   │   ├── httpClient.ts          # Cliente HTTP centralizado (cookies/JWT, timeout, tratamento de erro)
│   │   ├── endpoints.ts           # Contratos REST tipados para a API FastAPI (/api/v1/*)
│   │   └── types.ts               # Interfaces de domínio da API (GraphData, BatchDiagnosticItem, etc.)
│   ├── auth/
│   │   └── useAuthStore.ts        # Autenticação institucional e perfil de demonstração
│   ├── domain/
│   │   ├── catalog/               # Catálogo modularizado das 86 trilhas normativas (< 750 linhas/arquivo)
│   │   │   ├── catalogThemes.ts           # Cores sólidas por trilha e os 6 Macro-Temas
│   │   │   ├── catalogPart1Categories.ts  # Trilhas 1 a 32 (cronologia, aditivos, dispensas, certames)
│   │   │   └── catalogPart2Categories.ts  # Trilhas 32.1 a 85 (conluio, grafos, QSA, servidores, sanções)
│   │   ├── trilhasCatalog.ts      # Barrel público + índice O(1) CATEGORY_BY_ID e fallback seguro
│   │   ├── scoreFormula.ts        # Pesos normativos (0–100) e decomposição proporcional do score
│   │   ├── useAuditDataStore.ts   # Cache SPA (TTL 5 min), totais reais (vendorsTotal/contractsTotal) e matrizes
│   │   └── useAuditorProfileStore.ts # Perfis operacionais, acessibilidade global e Watchlist
│   └── security/
│       ├── lgpdMask.ts            # Mascaramento obrigatório de CPF (*** .456.789-**) e formatação BRL/datas
│       └── validators.ts          # Schemas Zod para validação de formulários
├── shared/
│   ├── theme/
│   │   └── designTokens.ts        # Fonte única de verdade de cores semânticas, paletas e pílulas monocromáticas
│   ├── geo/
│   │   └── brazilGeoIbge.ts       # Coordenadas municipais e malha vetorial offline das 27 UFs (IBGE)
│   └── ui/                        # Design System compartilhado (reexportado em src/shared/ui/index.ts)
│       ├── Badge.tsx              # RiskBadge com micro-indicadores semânticos
│       ├── Button.tsx             # Botões padronizados (primary, secondary, outline, ghost, danger)
│       ├── Card.tsx               # Card e KpiCard com subtextos e acentos
│       ├── DataTable.tsx          # Tabela analítica com zebra, hover e Densidade (36px / 48px)
│       ├── FilterModal.tsx        # FilterModalTrigger, FilterModal e ActiveFilterChips reutilizáveis
│       ├── Modal.tsx              # Modal acessível (Esc/backdrop) e SafeConfirmModal para exclusões
│       ├── PageHeader.tsx         # Cabeçalho padronizado com ações alinhadas em linha única no desktop
│       ├── PaginationBar.tsx      # Paginação universal com seletor de itens por página
│       ├── SplitDrawer560.tsx     # Gaveta forense lateral de 560px
│       ├── StateFeedback.tsx      # Estados vazios, carregamento e erro com ação de recuperação
│       └── TypologyChip.tsx       # Pílula de tipologia com tooltip instantâneo via portal e clique legal
├── widgets/
│   ├── accessibility/             # AccessibilityPopover (zoom, densidade, alto contraste, leitura)
│   ├── analytical-matrix/         # Motor de filtros combináveis e modal de Editais e Contratos
│   ├── charts/                    # TrailsDistributionChart (barras e rosca por macro-tema)
│   ├── company-360/               # Cabeçalho com menu Ações, Evolução (Linha/Barras/Acumulado), Mapa IBGE, QSA/Contratos/CGU
│   ├── data-sync/                 # DataSyncModal (Fontes, Acompanhamento, Histórico e Opções)
│   ├── graph/                     # CytoscapeGraphCanvas (fcose, LOD semântico, halos e foco persistente)
│   ├── inspection-drawer/         # InspectionDrawer560, AIAuditReportPanel e ForensicCsvExportModal
│   ├── kanban-dossiers/           # CreateDossierModal
│   ├── omnibox/                   # OmniboxCommandModal (Ctrl+K) e ShortcutsHelpModal (Shift+?)
│   ├── trails/                    # LegalBasisModal (Lei nº 14.133/2021 + Acórdãos TCU + cópia de ementa)
│   └── vendors/                   # Motor de filtragem/cruzamento e modais de Fornecedores Auditados
└── pages/                         # As 14 páginas /app (todas < 600 linhas, alinhadas com px-4 sm:px-6 e sem mx-auto)
```

---

## 2. Guia Prático para Futuras Alterações

### A. Como alterar ou adicionar cores e estilos ativos
- **Onde editar:** [`src/shared/theme/designTokens.ts`](file:///media/robson/Secundario%20LINUX/Robson%20linux%20Secundario/Arquivos-Linux/Faculdade/TCC/br-acc/frontend/src/shared/theme/designTokens.ts) e variáveis CSS globais em [`src/styles/global.css`](file:///media/robson/Secundario%20LINUX/Robson%20linux%20Secundario/Arquivos-Linux/Faculdade/TCC/br-acc/frontend/src/styles/global.css).
- **Padrão de botões de filtro/abas:** utilize `getMonochromePillClass(active)` ou `getSegmentedItemClass(active)` exportados por `@/shared/ui`.
- **Regra arquitetural:** nunca introduza classes `bg-purple-*`, `bg-violet-*`, `bg-indigo-*` ou códigos `#9333ea`/`#7c3aed`/`#8b5cf6` (verificados automaticamente por [`zero-legacy-audit.test.ts`](file:///media/robson/Secundario%20LINUX/Robson%20linux%20Secundario/Arquivos-Linux/Faculdade/TCC/br-acc/frontend/src/__tests__/zero-legacy-audit.test.ts)).

### B. Como adicionar um novo filtro combinável em uma listagem
1. Utilize `<FilterModalTrigger activeCount={count} onClick={() => setOpen(true)} />` ao lado da barra de busca.
2. Envolva os controles no componente compartilhado `<FilterModal>` de [`src/shared/ui/FilterModal.tsx`](file:///media/robson/Secundario%20LINUX/Robson%20linux%20Secundario/Arquivos-Linux/Faculdade/TCC/br-acc/frontend/src/shared/ui/FilterModal.tsx).
3. Exiba os filtros aplicados abaixo da busca usando `<ActiveFilterChips chips={chips} onClearAll={clearAll} />`.
4. Coloque a regra pura de filtragem no arquivo `*FilterEngine.ts` do respectivo widget (ex.: [`vendorFilterEngine.ts`](file:///media/robson/Secundario%20LINUX/Robson%20linux%20Secundario/Arquivos-Linux/Faculdade/TCC/br-acc/frontend/src/widgets/vendors/vendorFilterEngine.ts) ou [`contractFilterEngine.ts`](file:///media/robson/Secundario%20LINUX/Robson%20linux%20Secundario/Arquivos-Linux/Faculdade/TCC/br-acc/frontend/src/widgets/analytical-matrix/contractFilterEngine.ts)).

### C. Como editar ou adicionar uma Trilha de Auditoria
1. Adicione os metadados da trilha em [`catalogPart1Categories.ts`](file:///media/robson/Secundario%20LINUX/Robson%20linux%20Secundario/Arquivos-Linux/Faculdade/TCC/br-acc/frontend/src/core/domain/catalog/catalogPart1Categories.ts) ou [`catalogPart2Categories.ts`](file:///media/robson/Secundario%20LINUX/Robson%20linux%20Secundario/Arquivos-Linux/Faculdade/TCC/br-acc/frontend/src/core/domain/catalog/catalogPart2Categories.ts).
2. Vincule o ID da trilha ao macro-tema correspondente em [`catalogThemes.ts`](file:///media/robson/Secundario%20LINUX/Robson%20linux%20Secundario/Arquivos-Linux/Faculdade/TCC/br-acc/frontend/src/core/domain/catalog/catalogThemes.ts) e seu peso em [`scoreFormula.ts`](file:///media/robson/Secundario%20LINUX/Robson%20linux%20Secundario/Arquivos-Linux/Faculdade/TCC/br-acc/frontend/src/core/domain/scoreFormula.ts).
3. Para consultar uma trilha por ID em qualquer página, use `CATEGORY_BY_ID.get(id)` ou `getCategoryConfigOrFallback(id, fallbackName)` (`O(1)`), evitando `CATEGORIES.find(...)`.

---

## 3. Auditoria de Qualidade, Limite de 1.000 Linhas e Gargalos Corrigidos

### A. Controle de Tamanho de Arquivos (Limite Máximo: 1.000 linhas)
- **Antes da refatoração:**
  - `src/core/domain/trilhasCatalog.ts`: **1.477 linhas**
  - `src/pages/SanctionedVendorsPage.tsx`: **1.019 linhas**
  - `src/pages/AnalyticalMatrixPage.tsx`: **766 linhas**
- **Depois da refatoração (Frontend + Backend — Teto Prático < 780 linhas, Faixa Clean Code 200–550 linhas):**
  - **Zero arquivos acima de 780 linhas em todo o `frontend/src/` e `api/src/bracc/`**:
    - **Frontend (`frontend/src/`):** maior arquivo atual é `CytoscapeGraphCanvas.tsx` (`778` linhas); `trilhasCatalog.ts` reduzido de `1.477` para **`60` linhas** (+ 3 módulos em `catalog/` com `265`, `470` e `750` linhas); `SanctionedVendorsPage.tsx` reduzido de `1.019` para **`370` linhas** (+ `vendorFilterEngine.ts` [`222L`] e `VendorModals.tsx` [`405L`]); `AnalyticalMatrixPage.tsx` reduzido de `766` para **`356` linhas** (+ `contractFilterEngine.ts` [`128L`] e `ContractFiltersModal.tsx` [`194L`]).
    - **Backend (`api/src/bracc/`):** maior arquivo atual é `tcc_diagnostic_service.py` (`743` linhas); `routers/tcc_anomalias.py` reduzido de `2.267` para **`45` linhas** (+ 5 sub-routers por domínio em `routers/tcc/` entre `311` e `513` linhas); `services/snapshot_service.py` reduzido de `1.876` para **`207` linhas** (+ 4 módulos em `services/snapshot_*_service.py` entre `335` e `557` linhas); `services/tcc_query_service.py` reduzido de `1.017` para **`72` linhas** (+ 2 módulos de whitelists com `426` e `541` linhas).

### B. Gargalos de Performance Eliminados
1. **Busca em `AuditTrailDetailPage.tsx`:** removido `JSON.stringify(r).toLowerCase().includes(q)` executado para cada linha a cada tecla digitada; substituído por `matchesTrailRowQuery(row, query)` que verifica apenas os campos textuais relevantes.
2. **Busca de trilhas `O(1)` (`CATEGORY_BY_ID`):** substituídas chamadas lineares `CATEGORIES.find(...)` e reconstruções repetidas de `new Map(CATEGORIES.map(...))` pelo índice global `CATEGORY_BY_ID` em `trilhasCatalog.ts`.
3. **Memoização de KPIs em `SanctionedVendorsPage.tsx` e `AnalyticalMatrixPage.tsx`:** `criticalCount` e somatórios financeiros passaram para `useMemo` em passagem única, evitando recálculos ao abrir modais ou copiar CNPJs.
4. **Contagem em passagem única em `CguReportsComparatorPage.tsx`:** `confirmedCount`, `preventiveCount` e `onlyCguCount` consolidados em um único `useMemo([items])`.
5. **Grau societário em `CompanyDossier360Page.tsx`:** substituído `(graph?.edges ?? []).filter(...)` dentro de `nodes.map` (`O(V × E)`) por pré-indexação em `Map<string, number>` (`O(E)`).
6. **Conjunto de favoritos `O(1)` em `TrailsDistributionChart.tsx`:** substituído `favoriteTrailIds.includes(c.id)` dentro de loops por `new Set(favoriteTrailIds)`.

---

## 4. Histórico Cronológico de Alterações (Changelog)

### Onda 1 — Identidade Visual Monocromática Big Tech, Mapa Offline IBGE e Fundamentação Legal
- Padronização monocromática de `RiskBadge`, `TypologyChip`, `DataTable`, `PaginationBar` e `StateFeedback`.
- Integração de malha vetorial oficial das 27 UFs do IBGE (`public/geo/brazil-ufs.geojson`) no `MunicipalGeoMap` sem dependência de chave de API externa.
- Restauração do botão `Ver Lei` e `LegalBasisModal` com dispositivos da Lei nº 14.133/2021, jurisprudência do TCU e cópia rápida da ementa pericial.

### Onda 2 — Exportação CSV, Grafo 2D (Neo4j Bloom / Linkurious) e Impressão PDF 360º
- Adição de exportação CSV pericial com mascaramento LGPD, cópia rápida de CNPJ e cruzamento de fontes/anos em Fornecedores.
- Redesenho do `CytoscapeGraphCanvas` com layout `fcose` (preservação do mapa mental), vértices circulares com ícones SVG embutidos, nível de detalhe (LOD) de rótulos por zoom, foco persistente de vizinhança ao clicar, expansão progressiva de 3ª camada e marcação automática de anomalias via `/api/v1/tcc/diagnostico/batch`.
- Impressão/PDF consolidado (`window.print()` + `@media print` + seção `hidden print:block` com QSA, Contratos e CGU) no Dossiê 360º.

### Onda 3 — Unificação de Navegação, `FilterModal` Combinável e Linguagem Direta para Auditores
- Remoção da barra duplicada `AuditWorkspaceTabs`, mantendo apenas o menu lateral esquerdo com nomes diretos (`Trilhas de Auditoria`, `Relatórios CGU`, `Padrões de Risco`, `Investigações`, `Alertas`).
- Criação de `PageHeader`, `FilterModal`, `FilterModalTrigger` e exposição dos totais reais (`vendorsTotal`, `contractsTotal`) nos KPIs e badges.
- Refinamento completo do Dossiê 360º (menu suspenso `Ações`, gráfico de receita com modo `Acumulado` e média anual, destaque territorial do Brasil no mapa, `DataTable` na aba Contratos e modal comparativo clicável na aba CGU).
- Simplificação terminológica e visual em `Relatórios CGU`, `Padrões de Risco` (com modal de confirmação de varredura e explicação por card), `Central de Investigações` (`Novo Dossiê`), `Alertas`, `Fontes de Dados` (4 abas em largura total sem jargões técnicos) e `Configurações` (separação em abas `Perfil` e `Opções de Acessibilidade`).

### Onda 4 — Auditoria Arquitetural, Decomposição Modular (< 780 linhas), Tokens Centralizados e Performance
- **Padrões da Indústria adotados:** alinhamento à literatura de engenharia de software (*Clean Code*, Robert C. Martin, Cap. 5 e regras SonarQube/ESLint `max-lines`), visando a faixa ideal de **200 a 550 linhas** por arquivo para máxima coesão e manutenibilidade.
- **Decomposição do Frontend:**
  - `trilhasCatalog.ts` (`1.477` -> **`60` linhas**) + 3 submódulos em `src/core/domain/catalog/` (`catalogThemes.ts` [265L], `catalogPart1Categories.ts` [470L], `catalogPart2Categories.ts` [750L]).
  - `SanctionedVendorsPage.tsx` (`1.019` -> **`370` linhas**) + motor de filtro puro [`vendorFilterEngine.ts`](file:///media/robson/Secundario%20LINUX/Robson%20linux%20Secundario/Arquivos-Linux/Faculdade/TCC/br-acc/frontend/src/widgets/vendors/vendorFilterEngine.ts) (222L) e modais [`VendorModals.tsx`](file:///media/robson/Secundario%20LINUX/Robson%20linux%20Secundario/Arquivos-Linux/Faculdade/TCC/br-acc/frontend/src/widgets/vendors/VendorModals.tsx) (405L).
  - `AnalyticalMatrixPage.tsx` (`766` -> **`356` linhas**) + motor de filtro de contratos [`contractFilterEngine.ts`](file:///media/robson/Secundario%20LINUX/Robson%20linux%20Secundario/Arquivos-Linux/Faculdade/TCC/br-acc/frontend/src/widgets/analytical-matrix/contractFilterEngine.ts) (128L) e modal combinável [`ContractFiltersModal.tsx`](file:///media/robson/Secundario%20LINUX/Robson%20linux%20Secundario/Arquivos-Linux/Faculdade/TCC/br-acc/frontend/src/widgets/analytical-matrix/ContractFiltersModal.tsx) (194L).
- **Decomposição do Backend (FastAPI):**
  - `routers/tcc_anomalias.py` (`2.267` -> **`45` linhas**) dividido em 5 sub-routers por domínio em `api/src/bracc/routers/tcc/` (`diagnostico_e_casos.py` [311L], `trilhas_avancadas_pncp.py` [364L], `trilhas_redes_e_politica.py` [496L], `trilhas_integridade_servidores.py` [509L], `trilhas_licitacao_contratos.py` [513L]), mantendo todas as 94 rotas registradas e 100% de compatibilidade retroativa.
  - `services/snapshot_service.py` (`1.876` -> **`207` linhas**) dividido em 4 serviços coesos (`snapshot_core_service.py` [335L], `snapshot_pagination_service.py` [439L], `snapshot_vendor_matrix_service.py` [454L], `snapshot_contract_matrix_service.py` [557L]).
  - `services/tcc_query_service.py` (`1.017` -> **`72` linhas**) com divisão de whitelists anti-injeção em `tcc_query_whitelists_core.py` (426L) e `tcc_query_whitelists_advanced.py` (541L).
- **Centralização de Tokens e Limpeza:** criação de `src/shared/theme/designTokens.ts` e `ActiveFilterChips` em `src/shared/ui/FilterModal.tsx`; remoção do componente obsoleto `AuditWorkspaceTabs.tsx`.
- **Eliminação de 6 Gargalos Críticos:** busca O(1) de trilhas com `CATEGORY_BY_ID`, remoção de `JSON.stringify` no filtro de linhas de auditoria, memoização O(N) de contagens e somatórios financeiros, unificação de contadores de relatórios CGU, pré-indexação de grau de conexões societárias em O(E) e uso de `Set` em favoritos.
