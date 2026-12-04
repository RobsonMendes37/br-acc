# 🏛️ Manual de Arquitetura Frontend — BR-ACC

> **Padrão Oficial de Engenharia de Software:** Feature-Sliced Design (FSD) adaptado com princípios de Domain-Driven Design (DDD) e Celularidade de Componentes.

---

## 1. 🎯 Visão Geral e Filosofia Arquitetural

O front-end do **BR-ACC** é uma plataforma de auditoria e inteligência fiscal que manipula grandes volumes de dados contratuais, grafos de relacionamentos e dezenas de tipologias periciais de anomalias. 

Para garantir **manutenibilidade a longo prazo, alta legibilidade, coesão e testabilidade**, o código segue três pilares inegociáveis:

1. **Separação por Domínios (DDD - Bounded Contexts):** Cada entidade de negócio (`contract`, `vendor`, `anomaly`, `sync`) possui seu escopo bem definido. Regras de cálculo e formatação ficam nas entidades, não misturadas na interface.
2. **Hierarquia Estrita de Camadas (FSD Layers):** O fluxo de dependência é estritamente unidirecional (de cima para baixo). Camadas inferiores nunca conhecem as superiores.
3. **Princípio da Celularidade (Component Folder Pattern):** Proibição de arquivos monolíticos (> 700 linhas). Todo componente complexo é decomposto em células menores (subcomponentes) com responsabilidade única, co-localizados em uma pasta própria com seu respectivo CSS Module e barrel export.

---

## 2. 📐 Hierarquia Estrita de Camadas (FSD)

```
app ────────► pages ────────► widgets ────────► features ────────► entities ────────► shared
(Mais alto)                                                                          (Mais baixo)
```

> ⚠️ **Regra de Dependência (Downwards Only):**
> Um módulo só pode importar módulos de camadas **abaixo** dele. Nunca importe módulos de camadas superiores nem crie dependências circulares entre slices da mesma camada.

---

## 3. 📁 Mapeamento Detalhado da Estrutura de Pastas (`frontend/src/`)

| Pasta / Camada | Responsabilidade Arquitetural | O que deve conter | O que NÃO deve conter |
| :--- | :--- | :--- | :--- |
| `src/app/` | **Inicialização da Aplicação** | Provedores globais (Theme, Auth), rotas raiz, interceptors de inicialização. | Componentes de negócio, tabelas ou formulários. |
| `src/pages/` | **Páginas e Telas (Rotas)** | Composição de widgets em rotas URL (ex: `TccAnomalias.tsx`, `EntityAnalysis.tsx`). | Lógica pesada de cálculo, formulários internos ou chamadas brutas de API. |
| `src/widgets/` | **Widgets Autônomos Compostos** | Grandes blocos de tela com alta interação que agrupam features e entidades (ex: `ContractRiskMatrix`, `VendorRiskMatrix`, `DataSyncModal`). | Regras de cálculo atômicas de entidades ou ações de outras fatias. |
| `src/features/` | **Ações e Interações do Usuário** | Ações de negócio transversais (ex: `features/export-csv`, `features/contract-dossier`, `features/anomalies/hooks`). | Páginas completas ou componentes primitivos agnósticos. |
| `src/entities/` | **Domínios de Negócio (DDD)** | Modelos de dados, esquemas, tipos TypeScript, filtros/regras puras de cálculo (`lib/contractFilters.ts`, `lib/vendorFilters.ts`) e colunas de exportação (`lib/*Csv.ts`). | Ações do usuário com efeitos colaterais de rede/UI ou orquestradores de tela. |
| `src/shared/` | **Infraestrutura Agnóstica** | Componentes de UI primitivos (`modal`, `table`), utilitários puros (`shared/lib/csv`, `shared/lib/sort`), hooks agnósticos (`usePagination`, `useCopyToClipboard`). | Regras de negócio periciais ou dependências de entidades. |

---

## 3.1 🚫 Eliminação de Imports Cruzados entre Slices (`widgets -> widgets`)

No FSD estrito, fatias dentro da mesma camada nunca devem importar umas das outras. Modais e ações transversais foram reorganizados:
- **`features/export-csv`**: Modal configurador de exportação CSV (`ExportMatrixCsvModal`), compartilhado entre contratos, fornecedores e tipologias.
- **`features/contract-dossier`**: Modal de dossiê pericial de contrato (`ContractDossierModal`), acionado pela matriz de contratos e pelo modal de contratos do fornecedor.
- **`widgets/anomalies/VendorRiskMatrix/ui/`**: `VendorContractsModal` e `VendorAnomalyEvidenceModal` co-localizados no widget de fornecedores por serem específicos do seu fluxo.

---

## 4. 🔬 O Padrão "Pasta por Componente" (Component Folder Pattern)

Todos os componentes possuem **sua própria pasta dedicada**, evitando o acúmulo de arquivos soltos na raiz dos diretórios:

```
widgets/anomalies/ContractRiskMatrix/
├── ContractRiskMatrix.tsx              # Componente orquestrador puro (< 115 linhas)
├── ContractRiskMatrix.module.css       # Estilo do container e painel
├── ContractRiskMatrix.test.tsx         # Testes de integração Vitest/Testing-Library (9 testes)
├── index.ts                            # Barrel export público do componente
├── model/                              # Segmento Model: Hooks e regras de estado
│   ├── useContractMatrixSummary.ts     # Hook: Cálculo de KPIs agregados e anos
│   ├── useContractMatrixFilters.ts     # Hook: Busca, filtros periciais, ordenação e paginação
│   ├── useContractMatrixExport.ts      # Hook: Geração de CSV pericial e estado do modal
│   └── index.ts                        # Barrel export dos hooks de modelo
└── ui/                                 # Subcomponentes celulares locais
    ├── ContractMatrixKpiBar.tsx        # Célula: 4 cards de KPI superiores
    ├── ContractMatrixKpiBar.module.css # Estilos exclusivos dos KPIs (~50 linhas)
    ├── ContractMatrixToolbar.tsx       # Célula: Busca, ordenação e filtros
    ├── ContractMatrixToolbar.module.css# Estilos exclusivos da barra de filtros
    ├── ContractRiskTable.tsx           # Célula: Tabela de dados, linhas e paginação
    ├── ContractRiskTable.module.css    # Estilos da tabela e paginação
    └── ContractInfoModal.tsx           # Célula: Modal de fundamentação do TCU
```

### Por que separamos `model/` de `ui/`?
- **Orquestrador Puro:** O arquivo principal do widget passa a ser um orquestrador leve (~90 a 115 linhas) que apenas conecta hooks de modelo a componentes visuais.
- **Testabilidade e Reuso:** A lógica de cálculo e filtragem pode ser testada e refatorada de forma completamente isolada do ciclo de vida visual de renderização.
- **Isolamento de Estilos:** O CSS de uma tabela não compete nem se mistura com o CSS dos cards de KPI.
- **Cognição e Leitura Rápida:** Um auditor ou desenvolvedor precisa ler apenas 80 a 120 linhas por arquivo para entender cada parte da tela.
- **Substituição Segura:** Se precisarmos alterar a paginação da tabela, mexemos apenas em `ContractRiskTable.tsx` e `ContractRiskTable.module.css`, com zero risco de regredir os KPIs ou a barra de filtros.

---

## 5. 🛠️ Segregação de Serviços & APIs

Componentes que realizam integrações externas (como o `DataSyncModal`) possuem seus serviços extraídos:

```
widgets/anomalies/DataSyncModal/
├── DataSyncModal.tsx                   # Modal e controle de abas
├── DataSyncModal.module.css            # Estilo escopado
├── services/
│   └── dataSyncService.ts              # Funções de API: getStatus, startSync, getHistory
├── ui/
│   ├── DatasetSourcesTab.tsx           # Aba 1: Seleção de bases do PNCP/Receita
│   ├── DatasetSyncProgressTab.tsx      # Aba 2: Progresso em tempo real e logs
│   └── DatasetHistoryTab.tsx           # Aba 3: Rastreabilidade SHA-256 e auditoria
└── index.ts
```

---

## 6. 🎨 Diretrizes de Estilização e CSS Modules

1. **Limite de Tamanho:** Nenhum arquivo `.module.css` deve ultrapassar **150 linhas**. Se estiver crescendo demais, o componente correspondente deve ser fatiado em subcomponentes celulares.
2. **Uso de Tokens Globais:** Nunca utilize cores hexadecimais soltas para layout base. Utilize sempre as variáveis de sistema:
   - `var(--bg-surface)`: Fundo de cards e painéis
   - `var(--bg-secondary)`: Fundo de cabeçalhos e tabelas alternadas
   - `var(--border)` e `var(--border-hover)`: Bordas estruturais
   - `var(--text-primary)`, `var(--text-secondary)`, `var(--text-muted)`: Tipografia
   - `var(--font-mono)`: Códigos, valores monetários, datas e hashes periciais
3. **Sem Classes Globais Conflitantes:** O uso de CSS Modules garante que a classe `.panelCard` de um widget não colida com a de outro.

---

## 7. 🧪 Garantia de Qualidade e Testes

O projeto utiliza **Vitest + React Testing Library**. Todo componente refatorado deve manter **100% de cobertura nos fluxos críticos**:

```bash
# Executar todos os testes da aplicação:
npm test -- --run

# Executar testes de um componente específico:
npm test -- src/widgets/anomalies/ContractRiskMatrix/ContractRiskMatrix.test.tsx --run

# Validar tipagem estrita do TypeScript:
npx tsc --noEmit
```

### Regras de ouro para novos códigos:
1. **Nunca crie arquivos com mais de 300 linhas.** Quebre em subcomponentes dentro de `ui/`.
2. **Nunca use `any` no TypeScript.** Todas as entidades devem ter interfaces estritas em `entities/*/model/types.ts`.
3. **Mantenha os `index.ts` limpos:** Use barrel exports para expor apenas o que os consumidores externos precisam ver.
