# Plano Mestre Arquitetural — Novo Front-End Independente BR-ACC (`Greenfield / Zero Legacy`)

> [!IMPORTANT]
> **Fonte Única da Verdade (Plano Unificado):**
> A versão anterior do plano instruía a *refatorar in-place* os arquivos legados (`TccAnomalias.tsx`, `VendorRiskMatrix.tsx`, `ContractRiskMatrix.tsx`, `InsightsPanel.tsx`), mantendo o seletor legado `OutlierThresholdSelector` (*"Teto Outlier: Rigoroso / Moderado / Permissivo"*), a nomenclatura *"Motor de Anomalias"* e os 39 testes acoplados ao DOM antigo.
>
> **A Nova Diretriz:** Construir um **front-end 100% novo, limpo e independente** (arquitetura *Greenfield* em Feature-Sliced Design + Tailwind CSS v4), onde **nenhum componente JSX ou layout antigo é reaproveitado**. Do projeto anterior, extraímos **exclusivamente** a camada de segurança, autenticação JWT, mascaramento LGPD, cliente HTTP tipado e catálogo de domínio puro.

---

## 1. Diagnóstico Raiz & Estratégia de Isolamento Físico

### 1.1 O Que Causou os Problemas no Front-End Adaptado e Como o Novo Front-End Resolve

| Sintoma Observado na Interface | Causa Técnica Real no Código Adaptado | Solução Definitiva no Novo Front-End Independente |
| :--- | :--- | :--- |
| **"Em vez de motor de auditoria/anomalias, coloque trilhas de auditoria"** | `AppShell.tsx` e páginas antigas herdaram os títulos `"Motor de Anomalias"` e `"Painel de Anomalias"`. | Padronização terminológica total: **"Trilhas de Auditoria"**, **"Central de Riscos (86 Trilhas)"**, **"Matriz Analítica"** e **"Sancionados CEIS"**. |
| **"Teto outlier / rigoroso / moderado não faz o menor sentido"** | `OutlierThresholdSelector.tsx` e `outlierFilter.ts` foram copiados do sistema antigo para as toolbars de fornecedores e contratos. | **Expurgo total** de `OutlierThresholdSelector`. Filtros financeiros usam apenas cortes objetivos de negócio (`Valor mín: Todos | > R$ 100 mil | > R$ 1M | > R$ 10M`) iguais à tela `T01B` do protótipo. |
| **"Não parece que tem todos os perfis e telas do protótipo"** | A sidebar antiga tinha apenas 6 links planos e escondia telas como Kanban (`T05A`), Padrões/Baseline (`T04C`), Sancionados CEIS (`T02C`) e os perfis (`Dr. Marcelo TCU` vs `Dra. Carla CGU Campo 390×844`). | Sidebar de `240px` com os **4 grupos exatos do `.pen`**, badges de contagem em tempo real, **Seletor de Perfil Institucional** (`Dr. Marcelo — Gabinete TCU`, `Dra. Carla — Campo CGU`, `Modo Público MPF/Banca`) e **Modo Preview Campo Mobile `390×844`**. |
| **"Bordas muito superficiais"** | Uso de `border-slate-100` (`#F1F5F9`) sobre `#FFFFFF` e `#F8FAFC`, resultando em contraste `< 1.1:1` (quase invisível em monitores comuns). | Hierarquia de bordas de alta precisão: cartões, inputs e tabelas com **`border border-slate-300` (`#CBD5E1`)** + sombra estrutural `shadow-xs`; cabeçalhos de tabela em `bg-slate-100 border-b-2 border-slate-300`. |
| **"Componentes sobrepondo"** | Múltiplos containers com `overflow-y-auto` aninhados (`AppShell` + `TccAnomalias` + `MatrixTableContainer max-h-[720px]`) combinados com `sticky left-0 w-[170px]` e `z-index` conflitantes. | **Contrato de Scroll Único (`Viewport Lock`)**: `h-dvh w-screen overflow-hidden` na raiz; `TopHeader` e `Sidebar` fora do fluxo `fixed`; Gaveta `560px` em layout **Split-Pane flexível** que divide o espaço sem cobrir botões da tabela. |

### 1.2 Topologia de Isolamento (`Strangler Fig` / Repositório Limpo)

```mermaid
flowchart LR
  subgraph LEGACY["Legado Congelado (Somente Extração)"]
    L_AUTH["stores/auth.ts (JWT)"]
    L_API["api/client.ts (Tipagens & Fetch)"]
    L_CAT["entities/anomaly/categories.ts (86 Trilhas)"]
    L_FMT["lib/formatters.ts (Máscara LGPD)"]
  end

  subgraph NEW_UI["Novo Front-End Independente (Greenfield Tailwind v4)"]
    CORE["src/core/ (Auth, HTTP, LGPD, Zod, Fallback IA)"]
    DS["src/shared/ui/ (Design System Daylight v2)"]
    SHELL["src/layouts/ (Sidebar 4 Grupos + Topbar + Mobile 48px)"]
    SCREENS["src/pages/ (32 Telas T00 a T05 + Perfis)"]
  end

  subgraph BACKEND["Backend Existente (Intocado)"]
    FASTAPI["FastAPI :8000 (/api/v1/*)"]
    NEO4J["Neo4j 5 :7687 (Grafo + 86 Trilhas)"]
  end

  L_AUTH & L_API & L_CAT & L_FMT -.->|"Extração única auditada"| CORE
  CORE --> DS --> SHELL --> SCREENS
  SCREENS <-->|"Proxy /api + Bearer JWT"| FASTAPI <--> NEO4J
```

- **Estratégia de Diretório / Repositório:**
  1. **Isolamento imediato:** O diretório atual `frontend/` é movido para `frontend-legacy/` (preservando 100% do histórico como backup seguro) — ou o novo projeto é inicializado em um repositório Git dedicado (`bracc-sovereign-ui`).
  2. **Novo `frontend/` limpo do zero:** Criado com `package.json` enxuto, sem herdar nenhum arquivo de `pages/`, `components/` ou `widgets/` antigos.

---

## 2. Inventário Cirúrgico: O Que Extrair vs. O Que Banir

### 2.1 Camada de Segurança, Auth e Domínio Puro (Extraída para `src/core/`)

| Módulo no Novo Front-End | Origem Auditada | Garantias de Segurança e Funcionalidade Preservadas |
| :--- | :--- | :--- |
| `src/core/api/httpClient.ts` | [`src/api/client.ts`](file:///media/robson/Secundario%20LINUX/Robson%20linux%20Secundario/Arquivos-Linux/Faculdade/TCC/br-acc/frontend/src/api/client.ts) | `apiFetch<T>` e `apiFetchBlob` com `credentials: "include"`, injeção automática de `Authorization: Bearer <token>`, tratamento tipado de `ApiError` (`401`, `403`, `429`, `500`), suporte a proxy `/api` → `http://localhost:8000` e compatibilidade com `security_headers.py` e `rate_limit.py`. |
| `src/core/auth/useAuthStore.ts` | [`src/stores/auth.ts`](file:///media/robson/Secundario%20LINUX/Robson%20linux%20Secundario/Arquivos-Linux/Faculdade/TCC/br-acc/frontend/src/stores/auth.ts) | Login OAuth2 (`POST /api/v1/auth/login`), cadastro institucional com `invite_code` (`POST /api/v1/auth/register`), validação de sessão (`GET /api/v1/auth/me`), guards `RequireAuth`, `RedirectIfAuth` e flag `IS_PUBLIC_MODE`. |
| `src/core/security/lgpdMask.ts` | [`src/entities/anomaly/lib/formatters.ts`](file:///media/robson/Secundario%20LINUX/Robson%20linux%20Secundario/Arquivos-Linux/Faculdade/TCC/br-acc/frontend/src/entities/anomaly/lib/formatters.ts) | Mascaramento LGPD obrigatório e irrevogável de CPFs de 11 dígitos (`***.482.918-**`) em qualquer componente, tooltip, grafo ou exportação CSV/PDF, mantendo CNPJs públicos formatados (`12.345.678/0001-90`). |
| `src/core/security/safeMarkdown.tsx` | Novo (Substitui `dangerouslySetInnerHTML`) | Parser React seguro para laudos periciais Markdown (`###`, listas, `**negrito**`, `` `código` `` e chips de nós `[CNPJ]`), **eliminando 100% de vetores XSS (`dangerouslySetInnerHTML`)**. |
| `src/core/security/validators.ts` | Novo (`Zod` Schemas) | Validação estrita de formulários (Login, Cadastro `.gov.br`, Instauração de Dossiê `UC-08`, Watchlist e Exportação CSV `UC-04`). |
| `src/core/domain/trilhasCatalog.ts` | [`src/entities/anomaly/model/categories.ts`](file:///media/robson/Secundario%20LINUX/Robson%20linux%20Secundario/Arquivos-Linux/Faculdade/TCC/br-acc/frontend/src/entities/anomaly/model/categories.ts) | Catálogo completo das **86 Trilhas de Auditoria** (`TRILHA-01` a `TRILHA-86`), macro-temas, fundamentação na Lei nº 14.133/2021, Acórdãos do TCU e critérios Cypher (com *Purple Ban* verificado). |
| `src/core/domain/riskEngine.ts` | [`vendorRiskCalculator.ts`](file:///media/robson/Secundario%20LINUX/Robson%20linux%20Secundario/Arquivos-Linux/Faculdade/TCC/br-acc/frontend/src/entities/vendor/lib/vendorRiskCalculator.ts) | Cálculo determinístico do Score de Risco (`0–100`): Sanção ativa CEIS/CNEP (`+40 pts`), Conluio societário / parente SIAPE (`+30 pts`), Cronologia reversa / Aditivos > 25% / RAIS = 0 (`+30 pts`), mais motor de Parecer Heurístico Offline TCU (`UC-03`). |
| `src/core/domain/csvExporter.ts` | `contractCsv.ts` / `vendorCsv.ts` | Exportação CSV pericial com BOM UTF-8 (`\uFEFF`), delimitador `;` (Excel Brasil) ou `,`, seleção de colunas, nota de instrução processual e máscara LGPD ativa. |

### 2.2 Lista Negra de Expurgo (`Legacy Blacklist` — Proibido no Novo Código)

1. 🚫 **`OutlierThresholdSelector` e `outlierFilter.ts`:** Banidos os termos `"Teto Outlier"`, `"Rigoroso"`, `"Moderado"`, `"Permissivo"`, `"Sem Filtro"` e `"Outlier na Fonte"`.
2. 🚫 **Termos `"Motor de Anomalias"` / `"Motor de Auditoria"` / `"Painel de Anomalias"`:** Banidos de menus, títulos, breadcrumbs e mensagens de erro.
3. 🚫 **Layouts e páginas legadas (`TccAnomalias.tsx`, `InsightsPanel.tsx` com `const styles = ...`, `Investigations.tsx` antigo de 2 colunas):** Substituídos pelas telas modulares do protótipo `.pen`.
4. 🚫 **`window.confirm` / `window.alert` / `dangerouslySetInnerHTML`:** Banidos via regra de ESLint e teste automatizado.
5. 🚫 **Cores roxas/violetas/índigo (`purple-*`, `violet-*`, `indigo-*`, `fuchsia-*`, `#9333ea`, `#7c3aed`, `#8b5cf6`):** Banidas pelo *Purple Ban*.

---

## 3. Engenharia Visual `Big Tech Daylight v2` (Fim de Bordas Superficiais e Sobreposições)

### 3.1 Tokens de Superfície, Bordas de Alto Contraste e Tipografia (`src/styles/global.css`)

Extraídos diretamente das variáveis de [`design/bracc-sovereign-audit.pen`](file:///media/robson/Secundario%20LINUX/Robson%20linux%20Secundario/Arquivos-Linux/Faculdade/TCC/br-acc/design/bracc-sovereign-audit.pen) com endurecimento de bordas para nitidez em monitores Full HD / 4K:

| Elemento Visual | Token / Classe Tailwind v4 | Valor Hex / Especificação | Por que corrige o problema anterior |
| :--- | :--- | :--- | :--- |
| **Fundo do Workspace (Canvas)** | `bg-slate-50` | `#F8FAFC` | Separa claramente o plano de fundo dos cartões brancos. |
| **Superfície de Cartão / Tabela** | `bg-white border border-slate-300 shadow-2xs` | `#FFFFFF` + Borda `1px solid #CBD5E1` | Substitui `border-slate-100/200` apagada por um contorno `#CBD5E1` nítido e técnico (estilo Linear / Palantir Foundry). |
| **Cabeçalho de Tabela (`thead`)** | `bg-slate-100 border-b-2 border-slate-300 text-slate-700` | `#F1F5F9` + Borda inferior `2px solid #CBD5E1` | Cria separação visual imediata entre cabeçalho e linhas de dados. |
| **Divisórias de Linhas (`tbody`)** | `divide-y divide-slate-200` | `1px solid #E2E8F0` | Cada linha fica perfeitamente delimitada sem poluição visual. |
| **Linha Selecionada / Hover** | `hover:bg-sky-50/70 data-[active=true]:bg-sky-50 data-[active=true]:border-l-4 data-[active=true]:border-l-sky-600` | `#F0F9FF` + Barra lateral `#0284C7` (`4px`) | Indica com precisão qual contrato/empresa está aberto na Gaveta `560px`. |
| **Inputs, Selects e Botões Ghost** | `h-9 px-3 rounded-md border border-slate-300 bg-white text-slate-900 focus:border-sky-600 focus:ring-2 focus:ring-sky-600/20` | Altura padronizada `36px` (`48px` no mobile) | Todos os controles da toolbar alinham na mesma linha base geométrica sem desnível. |
| **Ação Primária Institucional** | `bg-sky-600 hover:bg-sky-700 text-white font-semibold shadow-2xs` | `#0284C7` → `#0369A1` | Azul Institucional de alta autoridade (Zero Roxo). |
| **Tipografia UI vs. Dados** | `font-sans` (`Plus Jakarta Sans`) / `font-mono tabular-nums` (`JetBrains Mono`) | Pesos `500/600/700`, `tabular-nums slashed-zero` | CNPJs, CPFs, R$, datas e scores alinham verticalmente dígito a dígito. |

### 3.2 Arquitetura de Layout `Zero-Overlap` (Contrato de Viewport)

```
┌──────────────────────────────────────────────────────────────────────────────────────────┐
│ AppViewport (h-dvh w-screen overflow-hidden flex bg-slate-50 text-slate-900)             │
│ ┌────────────────────┬─────────────────────────────────────────────────────────────────┐ │
│ │ AppSidebar         │ WorkspaceColumn (flex-1 min-w-0 h-full flex flex-col)           │ │
│ │ w-[240px] shrink-0 │ ┌─────────────────────────────────────────────────────────────┐ │ │
│ │ h-full bg-white    │ │ TopHeaderBar (h-14 shrink-0 border-b border-slate-300       │ │ │
│ │ border-r           │ │ bg-white px-6 flex items-center justify-between gap-4)      │ │ │
│ │ border-slate-300   │ │ [Breadcrumb]     [Omnibox ⌘K]     [Perfil | Base Sincron.]  │ │ │
│ │                    │ └─────────────────────────────────────────────────────────────┘ │ │
│ │ • PAINEL & BUSCA   │ ┌────────────────────────────────────┬────────────────────────┐ │ │
│ │ • TRILHAS AUDITORIA│ │ MainCanvas                         │ SplitDrawer (Opcional) │ │ │
│ │ • INTELIGÊNCIA 360 │ │ (flex-1 min-w-0 h-full             │ w-[560px] shrink-0     │ │ │
│ │ • CONTROLE EXTERNO │ │  overflow-y-auto p-6)              │ h-full border-l        │ │ │
│ │                    │ │                                    │ border-slate-300       │ │ │
│ │ ────────────────── │ │ • Tabelas sem sticky left-0        │ bg-white               │ │ │
│ │ [Card Perfil Ativo]│ │   truncado e sem scroll aninhado   │ overflow-y-auto        │ │ │
│ │ Dr. Marcelo / Carla│ │ • Toolbars em CSS Grid responsivo  │ (3 Abas Forenses)      │ │ │
│ └────────────────────┴─┴────────────────────────────────────┴────────────────────────┘ │ │
└──────────────────────────────────────────────────────────────────────────────────────────┘
```

1. **Proibição de Scroll Vertical Aninhado:** As páginas rolam em um único `<main className="flex-1 min-h-0 overflow-y-auto">`. Tabelas analíticas não usam `max-h-[720px] overflow-auto` dentro de outro container com scroll.
2. **Gaveta Lateral `560px` em Modo Split-Pane no Desktop (`>= 1280px`):** Quando o auditor clica em um contrato ou fornecedor na Matriz (`T02A`/`T02B`), a Gaveta de `560px` abre acoplada à direita no flex container, redimensionando a área da tabela suavemente — **nunca cobrindo colunas ou botões de ação da tabela**. Em telas menores (`< 1280px`), abre como *Slide-over* com backdrop; no Mobile (`< 768px`), como *Bottom Sheet* (`T02-Mobile`).
3. **Fim do `sticky left-0 w-[170px]` Truncado:** As ações da linha (*Inspecionar Gaveta*, *Dossiê 360º*, *Grafo 2D*) ficam na última coluna à direita com `whitespace-nowrap`, e a linha inteira é clicável (`cursor-pointer`) para abrir a gaveta instantaneamente.

---

## 4. Sistema Multi-Perfil Operacional (Todos os Perfis do Protótipo)

O novo front-end implementa um **Store de Perfil & Contexto Operacional (`useAuditorProfileStore`)** visível no rodapé da Sidebar, no TopHeader e editável na tela `T00F` (`/app/perfil`), permitindo alternar em tempo real entre todos os perfis desenhados no protótipo:

| Perfil no Protótipo | Identificação Funcional | Modo de Interface & Foco Operacional |
| :--- | :--- | :--- |
| **1. `Dr. Marcelo Almeida`** *(Padrão Desktop)* | **Auditor Federal de Controle Externo — TCU** (`marcelo.auditor@tcu.gov.br` • Matrícula `TCU-4410`) | **Gabinete Desktop (`1440×900`)**: Densidade padrão `Compacta (36px)`, foco nas **86 Trilhas de Auditoria**, Matriz Nacional PNCP/SIASG, Grafo de Conluio 2D e emissão de Peça Acusatória de Tomada de Contas Especial (TCE). |
| **2. `Dra. Carla Mendonça Ribeiro`** *(Campo & CGU Lakehouse)* | **Auditora Federal de Finanças e Controle — CGU/SP** (`carla.ribeiro@cgu.gov.br` • Matrícula `AUD-2026-8841`) | **Fiscalização em Campo & CGU Lakehouse**: Densidade `Confortável (48px touch)`, destaque para vistorias agendadas (*Obra CT-45/2024 — Rio Claro/SP*), cruzamento com os **10.000 Relatórios PDF da CGU (`T03F`)** e opção de ativar o **Simulador Mobile de Campo (`390×844`)** direto na tela para testar as 6 telas `T00-Mobile` a `T05-Mobile`! |
| **3. `Procuradoria / MPF & Banca`** *(Modo Leitura Externa)* | **Controle Externo / Ministério Público** (Acesso via link `/shared/:token` ou preview `T05D`) | **Relatório Público Somente Leitura (`T05D`)**: Exibe dossiê consolidado com selo de integridade, achados materiais e download de PDF oficial sem controles destrutivos. |

---

## 5. Catálogo 1:1 das 32 Telas do Protótipo (`design/bracc-sovereign-audit.pen`)

Cada uma das **32 telas** do arquivo `.pen` será construída como componente limpo, modular (`< 250` linhas) e roteado:

### Seção 01 — Acesso, Painel Executivo, Busca, Perfil, Sincronização e Estados (`T00A` a `T00H`)

| Frame `.pen` | Tela / Componente Novo | Rota / Acionamento | Especificação Fiel ao Protótipo `.pen` |
| :--- | :--- | :--- | :--- |
| **`T00A`** (`OLkTkx`) | `PortalLoginPage.tsx` | `/login` e `/` | Split-screen institucional: à esquerda, apresentação **BR-ACC Sovereign Intelligence (Controle Externo TCU/CGU/TCE)** com 3 cartões de status em tempo real (`Contratos 1,24M PNCP+SIASG`, `86 Trilhas de Auditoria Ativas`, `Relatórios CGU 10.000 Lakehouse PDF`) e selo LGPD/Lei 14.133/2021; à direita, card de autenticação JWT + botão *"Entrar em Modo Demonstração (Dr. Marcelo / Dra. Carla)"*. |
| **`T00B`** (`AJOCBn`) | `AuditorRegisterPage.tsx` | `/register` | Formulário institucional com Nome completo (`Dra. Carla Mendonça Ribeiro`), Órgão de lotação (`CGU / Regional SP`), Matrícula funcional (`AUD-2026-8841`), E-mail funcional (`.gov.br`), código de convite/senha forte e checkbox de ciência de sigilo fiscal e mascaramento LGPD. |
| **`T00C`** (`kdTGUD`) | `ExecutiveDashboardPage.tsx` | `/app` | Saudação contextual ao perfil ativo (*"Bom dia, Dr. Marcelo — Central de Auditoria Contínua"*), 4 KPIs executivos (`Dossiês Ativos`, `Volume sob Análise R$`, `Alertas Críticos`, `Trilhas Disparadas`), lista de investigações em andamento, alertas recentes da Watchlist e atalhos diretos para *Sincronizar Fontes* e *Ir para Trilhas de Auditoria*. |
| **`T00D`** (`L2lVSI`) | `UnifiedSearchPage.tsx` | `/app/search` | Barra de busca de alta visibilidade (`CONSTRUTORA ALPHA ou 12.345.678/0001-90`) com badge de latência (`Neo4j`), abas de filtro com contadores (`Todos`, `Empresas / CNPJs`, `Sócios / CPFs`, `Contratos PNCP`, `Órgãos Públicos`) e cartões de resultado com ações diretas: *Abrir Dossiê 360º*, *Ver no Grafo 2D* e *Anexar a Dossiê*. |
| **`T00E`** (`2EtEfo`) | `OmniboxCommandModal.tsx` & `ShortcutsHelpModal.tsx` | `⌘K` / `Ctrl+K` e `Shift+?` | Paleta de comandos instantânea com busca de entidades e **Ações Rápidas do Auditor** (*Abrir Dossiê 360º*, *Ir para Trilhas de Auditoria*, *Sincronizar Bases Oficiais*, *Alternar Perfil Dr. Marcelo / Dra. Carla*) + modal de atalhos de teclado (`↑/↓`, `Esc`, `⌘K`, `Shift+?`). |
| **`T00F`** (`P4XTx6`) | `AuditorProfilePage.tsx` | `/app/perfil` | Configuração dos dados funcionais exibidos nos laudos PDF (Nome, Órgão/Cargo TCU ou CGU, Matrícula, E-mail de alertas), troca rápida entre os perfis **Dr. Marcelo (TCU)** e **Dra. Carla (CGU Campo)**, e seletor de densidade padrão das tabelas (`Compacta 36px` vs `Confortável 48px`). |
| **`T00G`** (`DTiRbK`) | `DataSyncModal.tsx` | Botão `Sincronizar base` (Topbar / Sidebar) | Modal estruturado em 3 abas: **1. Fontes oficiais (5)** (`PNCP`, `Receita Federal QSA`, `CGU Sanções CEIS/CNEP + 10k PDFs`, `SIAPE`, `TSE`), **2. Progresso ao vivo** (barra percentual + log de ingestão) e **3. Histórico de atualizações** (com cópia de hash de custódia apenas dentro da aba técnica, sem poluir o menu principal). |
| **`T00H`** (`fwVHnV`) | `OperationalModals` & `StateFeedback.tsx` | Globais (`Loading`, `Error`, `Empty`, `Offline-IA`) | Modais `SnapshotUpdateModal` (*"Recalcular as 86 trilhas de auditoria?"*) e `StudyOverviewModal` (*"Metodologia das 86 trilhas forenses"*), além dos 4 estados visuais padronizados (`Loading Skeleton`, `Erro de Conexão Neo4j com Retry`, `Filtro Vazio com Limpar Filtros` e `Contingência IA Offline Determinística`). |

### Seção 02 — Core de Auditoria: 86 Trilhas, Matriz Analítica, Gaveta 560px e Sancionados CEIS (`T01A` a `T02E`)

| Frame `.pen` | Tela / Componente Novo | Rota / Acionamento | Especificação Fiel ao Protótipo `.pen` |
| :--- | :--- | :--- | :--- |
| **`T01A`** (`PvYZwk`) | `AuditTrailsCatalogPage.tsx` | `/app/trilhas` *(e alias `/app/tcc-anomalias`)* | **Central de Riscos e 86 Trilhas de Auditoria (`UC-01`)**: 4 KPIs no topo (`Contratos Auditados`, `Ocorrências Mapeadas`, `Trilhas Críticas`, `Volume sob Risco`), pills de filtro por Macro-Temas (`Todas as 86 Trilhas`, `Prazos e Cronologia`, `Conluio Societário`, `Sanções e Impedimentos`, `Sobrepreço e Aditivos`, `Empresas de Fachada`), busca de trilha e grid de cartões com código `TRILHA-XX`, badge geométrico (`▲ Crítico`), fundamentação legal resumida, total de ocorrências e botão `"Explorar Ocorrências →"`. |
| **`T01B`** (`oysAlY`) | `AuditTrailDetailPage.tsx` | `/app/trilhas/:trailId` | **Detalhamento da Trilha Selecionada (`UC-01`)**: Breadcrumb `Trilhas de auditoria / Trilha XX • <Nome>`, botão `← Voltar`, enquadramento na Lei 14.133/2021 e Acórdão TCU, filtros limpos (`Ano: Todos`, `Valor mín: > R$ 1M`, `Ordenar: Maior valor`, busca textual — **zero Teto Outlier!**), botão `Exportar CSV` e tabela paginada onde clicar em qualquer linha abre a Gaveta `560px`. |
| **`T02A`** (`RVc86L`) | `AnalyticalMatrixPage.tsx` (Aba Parecer IA) | `/app/matriz` | **Matriz Analítica de Contratos + Gaveta 560px (`UC-02` / `UC-03`)**: Alternador rápido `Contratos de risco` vs `Fornecedores CEIS`, `DensitySwitch` (`48px` / `36px`), botão `CSV` e tabela limpa (`CONTRATO`, `FORNECEDOR / ÓRGÃO`, `VALOR`, `TRILHAS`, `SEVERIDADE`). Ao selecionar um registro, abre a Gaveta `560px` em Split-Pane com a **Aba 3 — Parecer IA** (Gemini 3.5 Graph-RAG + chips de nós clicáveis + fallback heurístico offline). |
| **`T02B`** (`PZRVfh`) | `InspectionDrawer560.tsx` (Abas 1 e 2) | Split-Pane / Drawer em `/app/matriz` e `/app/trilhas` | **Gaveta Lateral de `560px` (`UC-02`)**: Cabeçalho com ID do contrato, CNPJ copiável e badge de risco; 3 abas internas enxutas: **1. Visão Geral & Empenhos** (Objeto PNCP, Datas de Assinatura vs Publicação com régua visual de inversão cronológica, valores e ficha cadastral), **2. Tipologias & Jurisprudência TCU** (Lei 14.133/2021, Súmulas e Acórdãos aplicáveis) e **3. Parecer Técnico IA**; rodapé fixo com botões `"Abrir Dossiê 360º"`, `"Ver no Grafo 2D"` e `"+ Anexar à Investigação"`. |
| **`T02C`** (`zIJz0K`) | `SanctionedVendorsPage.tsx` | `/app/sancionados` | **Matriz de Fornecedores Sancionados CEIS / CNEP / TCU (`UC-06`)**: Foco em empresas contratadas mesmo com sanção vigente (`▲ Impedido CEIS`, `◆ Punido CNEP`, `▲ Sócio Servidor SIAPE`), exibindo Razão Social, CNPJ, Volume Contratado, Órgãos Afetados, Score `0–100`, botão `"Fórmula do Score"` e clique para abrir evidências ou Dossiê 360º. |
| **`T02D`** (`rXAYaq`) | `ScoreFormulaModal.tsx` & `VendorEvidenceModal.tsx` | Acionados em `/app/sancionados` e `/app/matriz` | **Modal Transparência Algorítmica** (explica exatamente os pesos determinísticos: `+40 pts` Sanção CEIS/CNEP, `+30 pts` Conluio/SIAPE, `+30 pts` Cronologia/Aditivos/RAIS=0) e **Modal Evidências Acumuladas do Fornecedor** (lista todas as trilhas disparadas e contratos vinculados). |
| **`T02E`** (`maBNj1`) | `ForensicCsvExportModal.tsx` | Botão `Exportar CSV` nas matrizes | **Exportação Forense Customizada (`UC-04`)**: Seleção de colunas com checkboxes (`ID Contrato PNCP`, `CNPJ Fornecedor`, `Razão Social`, `CPF Mascarado LGPD`, `Valor Total`, `Score`, `Trilhas`, `Data/Hora`), escolha de separador (`;` Excel Brasil ou `,`) e campo de **Nota de Auditoria para Instrução Processual** (ex.: *Processo TCU nº 012.345/2026*). |

### Seção 03 — Dossiê 360º ("ERP Forense"), CGU Lakehouse, Grafo 2D e Padrões (`T03A` a `T04C`)

| Frame `.pen` | Tela / Componente Novo | Rota / Acionamento | Especificação Fiel ao Protótipo `.pen` |
| :--- | :--- | :--- | :--- |
| **`T03A`** (`X9Wvo1`) | `CompanyDossier360Page.tsx` -> `Tab 1: Evolução` | `/app/empresa/:entityId` (`?tab=evolucao`) | **Header Cadastral 360º (`UC-11`)** fixo no topo da página (Razão Social, CNPJ, `✔ ATIVA Receita`, `▲ Risco 94/100`, Data de Abertura, Capital Social, CNAE, Sede, botões `"Ver no grafo 2D"`, `"+ Criar dossiê"`, `"Monitorar Watchlist"`) + barra de **6 abas do Dossiê 360º**. Na Aba 1 (`UC-12`): gráfico SVG de evolução anual ancorado em `R$ 0`, linhas tracejadas de **Ano Eleitoral (`2020`, `2022`, `2024`)**, badge `▲ Salto Quântico (+3.637% em 2022)` e tooltip interativo por ano. |
| **`T03B`** (`VfkGHG`) | `CompanyDossier360Page.tsx` -> `Tab 2: Mapa` | `/app/empresa/:entityId` (`?tab=mapa`) | **Georreferenciamento & Monopsônio Municipal (`UC-13`)**: Mapa vetorial com círculos proporcionais por município/UF, alerta `◆ Monopsônio Municipal (89,8% concentrado em Rio Claro/SP)` e barras de concentração. Clicar em um município filtra imediatamente a tabela de contratos daquele ente logo abaixo. |
| **`T03C`** (`sYiJDK`) | `CompanyDossier360Page.tsx` -> `Tab 3: Sócios QSA` | `/app/empresa/:entityId` (`?tab=qsa`) | **Quadro Societário QSA & Vínculos (`UC-11`)**: Árvore e cartões dos sócios/administradores com **CPF mascarado LGPD (`***.482.918-**`)**, percentual societário, data de entrada e badges de alerta (`▲ Sócio em +3 concorrentes`, `▲ Cônjuge Servidor SIAPE`), com botão para focar o sócio no Grafo 2D. |
| **`T03D`** (`s2dYS4`) | `CompanyDossier360Page.tsx` -> `Tab 4: Contratos` | `/app/empresa/:entityId` (`?tab=contratos`) | **Histórico de Contratos e Termos Aditivos (`UC-11`)**: Tabela completa de contratos homologados pela empresa, destacando valor original vs. valor final após aditivos (`> 25%` limite Lei 14.133/2021 Art. 125), modalidade de licitação e botão para abrir a Gaveta `560px` do contrato. |
| **`T03E`** (`7KaCLb`) | `CompanyDossier360Page.tsx` -> `Tab 5: Linha do Tempo` | `/app/empresa/:entityId` (`?tab=timeline`) | **Linha do Tempo Corporativa Unificada (`TimelineView`)**: Cronologia vertical combinando marcos societários (abertura da empresa, trocas de sócios, mudanças de capital), assinaturas de contratos, aditivos e aplicação de sanções CEIS/CNEP. |
| **`T03F`** (`UKbSFH`) | `CompanyDossier360Page.tsx` -> `Tab 6: Relatórios CGU` | `/app/empresa/:entityId` (`?tab=cgu`) | **Cruzamento com Relatórios Oficiais CGU Lakehouse (10.000 PDFs)**: Exibe menções da empresa, CNPJ ou sócios extraídas dos relatórios de auditoria da CGU, com trecho em destaque, número do relatório, município auditado e parecer síntese. |
| **`T04A`** (`8cYIva`) | `GraphConluioExplorerPage.tsx` | `/app/grafo/:entityId` *(e alias `/app/analysis/:entityId`)* | **Grafo Interativo 2D de Conluio & Inspetor Forense (`UC-05`)**: Canvas `react-force-graph-2d` com paleta categórica diurna (sem roxo), controles de profundidade (`1º, 2º, 3º Grau`), filtros por tipo de nó/aresta, badge de detecção (`▲ Triângulo de colusão`), botão `"Salvar captura da rede (PNG)"` e painel inspetor lateral limpo (`380px`). |
| **`T04B`** (`HjJWGx`) | `GraphContextMenu.tsx` & `EdgeInspectorCard.tsx` | Interação no Grafo 2D (`/app/grafo/:entityId`) | **Menu de Contexto de Nó (Botão Direito / Clique)** (`⊕ Expandir vizinhos +1 salto`, `🏢 Abrir Dossiê 360º deste nó`, `📌 Fixar nó`, `👁️ Ocultar nó`), **Inspetor de Aresta (`EdgeDetail`)** detalhando a prova material da conexão (ex.: `MESMO_ENDERECO_E_CONTADOR — Rua das Acácias, 450 • Mesmo CRC no PNCP`) e banner de **Fallback Offline IA** quando aplicável. |
| **`T04C`** (`sVHrJT`) | `StructuralPatternsPage.tsx` | `/app/padroes` *(e aliases `/app/patterns`, `/app/baseline`)* | **Padrões Estruturais em Grafo & Baseline Paramétrico**: Item dedicado na Sidebar (`INTELIGÊNCIA 360º → Padrões e baseline`) combinando detecção de clusters de alta coesão (`Clusters Louvain`), `Operadores Ponte (Hubs que conectam 3+ prefeituras)` e comparativo de `Desvio Paramétrico de Preços (SINAPI / Painel de Preços)`. |

### Seção 04 — Central de Investigações Kanban, Dossiês, Alertas e Compartilhamento (`T05A` a `T05E`)

| Frame `.pen` | Tela / Componente Novo | Rota / Acionamento | Especificação Fiel ao Protótipo `.pen` |
| :--- | :--- | :--- | :--- |
| **`T05A`** (`tj1YDG`) | `InvestigationsKanbanPage.tsx` | `/app/investigations` | **Painel Kanban de Dossiês Periciais (`UC-08`)**: Quadro visual em 4 colunas representando o ciclo de vida formal do controle externo: **1. Triagem Inicial**, **2. Em Instrução**, **3. Evidências Juntadas**, **4. Peça Acusatória TCE / MP**. Cada card exibe código (`DOSSIE-2026-0042`), badge de prioridade (`▲ Crítico 94`), título da operação, órgão auditado, volume financeiro sob risco, quantidade de evidências e botões para mover de fase ou abrir o interior do dossiê. |
| **`T05B`** (`kuBsci`) | `CreateDossierModal.tsx` & `SafeConfirmModal.tsx` | Botão `+ Criar novo dossiê` e ações destrutivas | **Modal Instaurar Novo Dossiê (`UC-08`)** com ID automático (`DOSSIE-2026-XXXX`), título da operação, órgão público auditado, seletor de prioridade (`▲ Crítica`, `◆ Alta`, `■ Média`) e hipótese investigativa inicial; + **Modal de Confirmação Segura** obrigatório antes de arquivar/excluir qualquer dossiê, evidência ou nota. |
| **`T05C`** (`L4tEtM`) | `DossierInteriorPage.tsx` | `/app/investigations/:investigationId` | **Interior do Dossiê — Evidências, Tags, Notas e PDF TCE (`UC-09` / `UC-10`)**: Header da operação com status alterável, gerenciador de tags (`#ConluioSocietário`, `#SobrepreçoAsfalto`), lista de **Evidências & Contratos Juntados**, editor de **Notas Periciais e Diligências**, botão `"Compartilhar Link Público"` e botão `"Gerar PDF TCE"`. |
| **`T05D`** (`5AWD2p`) | `PublicSharedDossierPage.tsx` | `/shared/:token` | **Relatório Público Compartilhado (Modo Somente Leitura — MPF / Procuradoria / Banca)**: Layout formal de peça técnica com cabeçalho institucional, auditor responsável, volume total auditado, lista numerada de entidades e achados materiais consolidados e botão `"Baixar cópia em PDF"`. |
| **`T05E`** (`xpGzFR`) | `WatchlistAlertsPage.tsx` | `/app/alertas` | **Central de Alertas e Monitoramento Contínuo (`Watchlist`)**: Radar de CNPJs e contratos monitorados com formulário `+ Adicionar CNPJ ao radar` e feed cronológico de alertas (`▲ Novo • Há 18 min: CONSTRUTORA ALPHA LTDA assinou novo aditivo de R$ 2,4M no PNCP`, `◆ Hoje 06:15: Novo relatório da CGU cita sócio Carlos Eduardo Silva`) com botões de ação direta (*Inspecionar agora →*, *Ler trecho do PDF →*). |

### Seção 05 — App Mobile de Fiscalização em Campo (`390×844` — Dra. Carla — `T00-Mobile` a `T05-Mobile`)

Acessível automaticamente em dispositivos móveis (`< 768px`) **e também no Desktop** através do botão **"Modo Campo 390×844 (Dra. Carla)"** no cabeçalho superior:

| Frame `.pen` | Vista Mobile (`390×844`) | Funcionalidade em Campo (Alvos de Toque `>= 48px`) |
| :--- | :--- | :--- |
| **`T00-Mobile`** (`VhZRxR`) | Busca Rápida & Vistoria do Dia | Header `5G Campo • Sincronizado • Dra. Carla`, busca rápida de CNPJ com botão de `48px` e card da **Obra sob vistoria agendada hoje** (`CONSTRUTORA ALPHA • Contrato CT-45/2024 • R$ 18,4M`). |
| **`T01-Mobile`** (`aFnKjm`) | Central de Riscos em Campo | Resumo de alertas críticos da região e lista vertical de trilhas com botão `"Explorar contratos"` (`48px`). |
| **`T02-Mobile`** (`ZqjM49`) | Matriz & Bottom Sheet Parecer IA | Card do contrato fiscalizado com **Bottom Sheet deslizante** exibindo o parecer resumido do Gemini 3.5 Graph-RAG e botões `"Ver ficha 360º"` e `"Anexar ao dossiê de campo"`. |
| **`T03-Mobile`** (`BlxpjB`) | Ficha 360º da Empresa no Celular | Cards compactos de Situação Cadastral, alerta de **Salto Quântico (`+3.637%`)** e **Monopsônio Municipal (`89,8%`)** para conferência imediata no canteiro de obras. |
| **`T04-Mobile`** (`QHr2uc`) | Sócios QSA & Vínculos em Campo | Lista de sócios com CPF mascarado LGPD (`***.482.918-**`) e alertas de parentesco/concorrentes sem exigir renderização pesada de grafo no celular. |
| **`T05-Mobile`** (`EJLww3`) | Dossiê & Notas de Vistoria *In Loco* | Registro rápido de nota de vistoria em campo (*"Foto do canteiro de obras sem placa ou maquinário compatível com os R$ 18,4M empenhados"*) salva diretamente no `DOSSIE-2026-0042`, com Bottom Navigation Bar de 4 abas (`Riscos`, `Matriz`, `360º`, `Dossiês`). |

---

## 6. Estrutura de Diretórios Limpa do Novo Front-End (Feature-Sliced Design)

Nenhum arquivo poderá ultrapassar **250 linhas**. A árvore do novo projeto será:

```text
frontend/ (Novo Greenfield — antigo movido para frontend-legacy/)
├── index.html
├── package.json
├── tsconfig.json
├── vite.config.ts
├── vitest.config.ts
└── src/
    ├── main.tsx
    ├── styles/
    │   └── global.css                   # Tailwind v4 + Tokens Daylight v2 + Bordas Nítidas
    ├── core/                            # Camada Extraída e Auditada (Zero JSX legado)
    │   ├── api/
    │   │   ├── httpClient.ts            # apiFetch, apiFetchBlob, Bearer token, ApiError
    │   │   ├── endpoints.ts             # Todos os 15 endpoints FastAPI tipados
    │   │   └── types.ts                 # Contratos TS estritos (Zero any)
    │   ├── auth/
    │   │   ├── useAuthStore.ts          # Login, Register, InviteCode, Restore, Logout
    │   │   └── AuthGuards.tsx           # RequireAuth, RedirectIfAuth, PublicMode
    │   ├── security/
    │   │   ├── lgpdMask.ts              # formatCnpjCpf (***.XXX.XXX-**), formatCurrency, formatDate
    │   │   ├── safeMarkdown.tsx         # Renderizador React seguro sem dangerouslySetInnerHTML
    │   │   └── validators.ts            # Schemas Zod de validação de entrada
    │   └── domain/
    │       ├── trilhasCatalog.ts        # As 86 Trilhas de Auditoria + Macro-Temas (Zero Roxo)
    │       ├── riskEngine.ts            # Cálculo de Score (0-100) + Parecer Heurístico Offline TCU
    │       ├── csvExporter.ts           # Exportação CSV pericial com LGPD e nota processual
    │       └── useAuditorProfileStore.ts# Perfis Dr. Marcelo (TCU), Dra. Carla (CGU Campo) e Modo 390x844
    ├── shared/
    │   └── ui/                          # Design System Daylight v2 (Bordas slate-300 nítidas)
    │       ├── Button.tsx
    │       ├── Badge.tsx                # RiskBadge (▲ Crítico, ◆ Alto, ■ Médio, ● Info, ✔ Íntegro)
    │       ├── Card.tsx
    │       ├── SplitDrawer560.tsx       # Gaveta 560px Split-Pane (Desktop) / Bottom Sheet (Mobile)
    │       ├── Modal.tsx                # Dialog acessível + SafeConfirmModal
    │       ├── DataTable.tsx            # Tabela limpa sem sticky sobreposto + DensitySwitch (36px/48px)
    │       └── StateFeedback.tsx        # Loading Skeleton, Erro Neo4j + Retry, Vazio, Offline-IA
    ├── layouts/
    │   ├── AppShell.tsx                 # Viewport Lock (h-dvh) + Sidebar 4 Grupos + TopHeader + Mobile Nav
    │   ├── MobileFieldSimulator.tsx     # Container 390x844 interativo para as telas T00-Mobile..T05-Mobile
    │   └── PublicShell.tsx              # Shell para Login, Register e SharedInvestigation (T05D)
    ├── widgets/
    │   ├── omnibox/                     # T00E: OmniboxCommandModal (⌘K) + ShortcutsHelpModal (Shift+?)
    │   ├── data-sync/                   # T00G: DataSyncModal (3 abas: Fontes, Progresso, Histórico)
    │   ├── inspection-drawer/           # T02A/T02B: Gaveta 560px (Visão Geral, TCU, Parecer IA)
    │   ├── company-360/                 # T03A-F: Header 360, RevenueChart, GeoMap, QSA, Contratos, Timeline, CGU
    │   ├── graph-2d/                    # T04A/T04B: Canvas 2D, ContextMenu, EdgeDetail, Inspetor 380px
    │   └── kanban-dossiers/             # T05A-C: Quadro Kanban 4 colunas, CreateDossierModal, DossierInterior
    ├── pages/                           # Páginas 1:1 com o protótipo .pen
    │   ├── PortalLoginPage.tsx          # T00A
    │   ├── AuditorRegisterPage.tsx      # T00B
    │   ├── ExecutiveDashboardPage.tsx   # T00C
    │   ├── UnifiedSearchPage.tsx        # T00D
    │   ├── AuditorProfilePage.tsx       # T00F
    │   ├── AuditTrailsCatalogPage.tsx   # T01A
    │   ├── AuditTrailDetailPage.tsx     # T01B
    │   ├── AnalyticalMatrixPage.tsx     # T02A / T02B / T02E
    │   ├── SanctionedVendorsPage.tsx    # T02C / T02D
    │   ├── CompanyDossier360Page.tsx    # T03A / T03B / T03C / T03D / T03E / T03F
    │   ├── GraphConluioExplorerPage.tsx # T04A / T04B
    │   ├── StructuralPatternsPage.tsx   # T04C
    │   ├── InvestigationsKanbanPage.tsx # T05A / T05B
    │   ├── DossierInteriorPage.tsx      # T05C
    │   ├── PublicSharedDossierPage.tsx  # T05D
    │   └── WatchlistAlertsPage.tsx      # T05E
    └── __tests__/                       # Suíte Automatizada Garantindo UC-01 a UC-13 + Zero Legacy
        ├── security-and-lgpd.test.tsx
        ├── uc01-07-audit-core.test.tsx
        ├── uc08-10-kanban-dossiers.test.tsx
        ├── uc11-13-dossier360-cgu.test.tsx
        └── zero-legacy-audit.test.ts    # Falha se encontrar "Motor de Anomalias", "Teto Outlier" ou roxo
```

---

## 7. Roteiro de Execução em 6 Etapas Verificáveis

### Etapa 1 — Isolamento do Legado & Bootstrap Greenfield (`src/core/` + `src/shared/ui/`)
- Mover o `frontend/` adaptado anterior para `frontend-legacy/` (backup seguro) e criar a estrutura limpa do novo `frontend/`.
- Extrair e testar `src/core/` (`httpClient.ts`, `useAuthStore.ts`, `lgpdMask.ts`, `safeMarkdown.tsx`, `validators.ts`, `trilhasCatalog.ts`, `riskEngine.ts`, `csvExporter.ts`, `useAuditorProfileStore.ts`).
- Construir os primitivos do Design System `Big Tech Daylight v2` em `src/shared/ui/` com bordas nítidas `border-slate-300`, `RiskBadge` (`▲ ◆ ■ ● ✔`), `SplitDrawer560`, `Modal` seguro e `StateFeedback`.

### Etapa 2 — Nova `AppShell` (Sidebar 4 Grupos, Topbar Breadcrumb, Perfis e Modais `T00A`–`T00H`)
- Construir `AppShell.tsx` com **Viewport Lock (`h-dvh overflow-hidden`)**, Sidebar de `240px` com os 4 grupos do protótipo (`PAINEL & BUSCA`, `TRILHAS DE AUDITORIA`, `INTELIGÊNCIA 360º`, `CONTROLE EXTERNO`), card de perfil no rodapé (`Dr. Marcelo TCU` / `Dra. Carla CGU Campo`) e toggle do **Simulador Mobile de Campo (`390×844`)**.
- Construir `PortalLoginPage` (`T00A`), `AuditorRegisterPage` (`T00B`), `ExecutiveDashboardPage` (`T00C`), `UnifiedSearchPage` (`T00D`), `OmniboxCommandModal` + `ShortcutsHelpModal` (`T00E`), `AuditorProfilePage` (`T00F`) e `DataSyncModal` (`T00G`) + `SnapshotUpdateModal` / `StudyOverviewModal` (`T00H`).

### Etapa 3 — Core de Trilhas de Auditoria, Matriz Analítica + Gaveta 560px e Sancionados CEIS (`T01A`–`T02E`)
- Construir `AuditTrailsCatalogPage` (`T01A` — 86 trilhas com filtro por macro-temas) e `AuditTrailDetailPage` (`T01B` — tabela detalhada da trilha com breadcrumb e filtros limpos, **sem Teto Outlier**).
- Construir `AnalyticalMatrixPage` (`T02A`) + `InspectionDrawer560` (`T02B` em Split-Pane com 3 abas: *1. Visão Geral & Empenhos*, *2. Tipologias & Jurisprudência TCU*, *3. Parecer Técnico IA + Fallback Offline*).
- Construir `SanctionedVendorsPage` (`T02C`), `ScoreFormulaModal` + `VendorEvidenceModal` (`T02D`) e `ForensicCsvExportModal` (`T02E`).

### Etapa 4 — Dossiê 360º da Empresa (6 Abas + CGU Lakehouse) e Grafo 2D + Padrões (`T03A`–`T04C`)
- Construir `CompanyDossier360Page` (`/app/empresa/:entityId`) com Header Cadastral fixo e as **6 abas do protótipo** (*1. Evolução*, *2. Mapa*, *3. Sócios QSA*, *4. Contratos*, *5. Linha do tempo*, *6. Relatórios oficiais CGU*).
- Construir `GraphConluioExplorerPage` (`T04A` / `T04B` com `ContextMenu`, `EdgeDetail` e inspetor lateral desacoplado) e `StructuralPatternsPage` (`T04C` — Clusters Louvain, Operadores Ponte e Desvio SINAPI).

### Etapa 5 — Central de Investigações Kanban, Interior do Dossiê, Alertas e App Mobile (`T05A`–`T05E` + `Mobile`)
- Construir `InvestigationsKanbanPage` (`T05A` — quadro Kanban de 4 colunas), `CreateDossierModal` + `SafeConfirmModal` (`T05B`), `DossierInteriorPage` (`T05C`), `PublicSharedDossierPage` (`T05D`) e `WatchlistAlertsPage` (`T05E`).
- Construir o `MobileFieldSimulator` e as 6 vistas mobile (`T00-Mobile` a `T05-Mobile`) da Dra. Carla com Bottom Navigation de `48px` e registro de nota de vistoria *in loco*.

### Etapa 6 — Bateria Automatizada de Testes (`UC-01` a `UC-13` + Auditoria `Zero-Legacy`) & Hot-Reload Live
- Executar os 5 testes automatizados de contrato e fluxos (`security-and-lgpd.test.tsx`, `uc01-07-audit-core.test.tsx`, `uc08-10-kanban-dossiers.test.tsx`, `uc11-13-dossier360-cgu.test.tsx` e `zero-legacy-audit.test.ts`).
- Validar `npm run type-check`, `npm run lint`, `npm test -- --run` e `npm run build`, deixando o servidor ativo em `http://localhost:3000/` conectado à API `:8000`.

---

## 8. Gate de Qualidade & Verificação Automatizada (`Zero-Legacy DoD`)

```bash
# 1. TypeScript Strict Check (Zero erros, zero 'any')
cd frontend && npm run type-check

# 2. ESLint Check (Zero warnings, zero erros)
cd frontend && npm run lint

# 3. Suíte Completa Vitest (UC-01 a UC-13 + LGPD + Segurança + Zero Legacy)
cd frontend && npm test -- --run

# 4. Build de Produção Vite
cd frontend && npm run build

# 5. Auditoria Automática Zero-Legacy & Purple Ban (Deve retornar 0 ocorrências)
! grep -rnE "Teto Outlier|OutlierThreshold|Motor de Anomalias|Motor de Auditoria|window\.confirm|dangerouslySetInnerHTML|purple-|violet-|indigo-|fuchsia-|#9333ea|#7c3aed|#8b5cf6" frontend/src/
```
