# 🏛️ BR-ACC Sovereign Intelligence — Especificação de Fluxos de Usabilidade e Casos de Uso (Padrão Google Product Management)

> **Documento Oficial de Engenharia & Design de Produto — Versão 1.0**  
> **Status:** Aprovado para Prototipação Visual (`.pen`) e Refatoração de Frontend  
> **Objetivo:** Mapear 100% das funcionalidades existentes no código do BR-ACC atual, definir as jornadas de usabilidade do auditor de controle externo (TCU/CGU/TCE) e especificar os fluxos futuros de inteligência corporativa (Ficha 360º, Gráfico Temporal, Mapa de Contratos e Central de Investigações).

---

## 1. 📋 Inventário Completo & Matriz de Paridade Funcional (100% de Cobertura)

Nenhum recurso funcional, endpoint de API ou regra de negócio já construída no BR-ACC será perdido. A tabela abaixo comprova a rastreabilidade direta do sistema atual para a nova arquitetura unificada:

| Módulo / Recurso Atual | Arquivos / Endpoints no Código Hoje | Nova Localização Unificada | Aprimoramento de UX / Engenharia |
| :--- | :--- | :--- | :--- |
| **Motor de 86 Tipologias** | `categories.ts`, `tcc_anomalias.py` (86 queries Cypher) | **`T01: Central de Riscos`** (Cards e Filtros) | Fim dos botões pesados; agora são cards informativos com contagem em `JetBrains Mono` e atalho para a tabela. |
| **Matriz de Contratos de Risco** | `ContractRiskMatrix.tsx`, `useContractMatrixFilters.ts` | **`T02: Matriz Analítica`** (Data Table) | Controle de densidade (Compacto `36px` / Confortável `48px`), ordenação multi-coluna e **Gaveta Lateral direita**. |
| **Matriz de Fornecedores Sancionados** | `VendorRiskMatrix.tsx`, `useVendorMatrixFilters.ts` | **Aba na `T02: Matriz Analítica`** | Permite alternar entre visão de *Contratos* e visão de *Fornecedores* com 1 clique, compartilhando a mesma barra de busca. |
| **Fundamentação Jurídica do TCU** | `LegalBasisModal.tsx`, `legalBasis.ts` | **Aba na Gaveta Lateral (`T02`)** | Em vez de modal opaco que bloqueia a tela, abre como aba na gaveta lateral, mantendo a tabela de contratos visível. |
| **Dossiê Técnico do Contrato** | `ContractDossierModal.tsx` | **Aba "Ficha Técnica" na Gaveta (`T02`)** | Unificado com dados da licitação, empenho, datas de publicação e histórico de termos aditivos. |
| **Auditor Virtual com IA (Gemini)** | `AIAuditCard.tsx`, `tcc_ai_audit_service.py` | **Aba "Parecer Técnico" na Gaveta (`T02`)** | Geração em ~6s via Gemini 3.5 com chips clicáveis para o grafo, botão de cópia rápida e exportação pericial. |
| **Visualizador de Grafo 2D** | `GraphCanvas.tsx`, `react-force-graph-2d` | **`T04: Grafo de Conluio`** | Acessível a partir de qualquer contrato ou empresa investigada, com foco suave de câmera e nós limpos. |
| **Exportação CSV Pericial** | `ExportMatrixCsvModal.tsx`, `contractCsv.ts` | **Ação na Toolbar da `T02`** | Modal minimalista para configurar separador (vírgula/ponto-e-vírgula), colunas desejadas e download imediato. |
| **Sincronização de Dados & SHA-256** | `DataSyncModal.tsx`, `dataSyncService.ts` | **Indicador de Base no Top Header** | Ícone de status no topo: exibe se os dados do PNCP e Receita estão íntegros e permite acionar sincronização sem sair da tela. |
| **Central de Investigações** | `InvestigationDashboard.tsx`, `investigation.py` | **Módulo Integrado de Dossiês (`T05`)** | Gestão de casos com ciclo de vida formal, tags de prioridade, notas periciais e anexação de evidências do grafo. |
| **Busca de Entidades (CNPJ/Nome)** | `Search.tsx`, `search.py` | **Barra Omnibox Global (`Cmd+K`)** | Busca global instantânea acessível em qualquer tela via teclado, com autopreenchimento de CNPJs e Sócios. |
| **Emendas Parlamentares (Legado)** | `Emendas.tsx`, `emendas.py` | ❌ **Eliminada do Core** | Removida da navegação primária para eliminar ruído político e focar 100% no combate a fraudes em compras públicas. |

---

## 2. 👥 Personas & Cenários de Uso

Para garantir que as telas façam sentido no mundo real, o sistema é projetado para **duas personas operacionais centrais**:

1. **Dr. Marcelo — Auditor Federal de Controle Externo (TCU / CGU):**
   - *Necessidade:* Fazer varredura de contratos de grande vulto (> R$ 10 milhões), identificar indícios materiais de sobrepreço ou conluio, extrair pareceres técnicos fundamentados na Lei 14.133/2021 e gerar planilhas para instruir Tomadas de Contas Especiais (TCE).
   - *Ambiente de Uso:* Estação de trabalho Desktop com monitor ultrawide, navegando por teclado e exigindo alta densidade de dados.
2. **Dra. Carla — Analista de Inteligência e Fiscal em Campo (TCE / CGU Regional):**
   - *Necessidade:* Consultar a ficha de uma empresa no meio de uma fiscalização *in loco* (em canteiro de obras ou pátio de prefeitura), verificar se os sócios têm impedimentos ativos no CEIS e checar a lista de outros contratos no município.
   - *Ambiente de Uso:* Tablet ou Smartphone (390×844) conectado em 4G, exigindo botões grandes na zona do polegar e visual diurno sem reflexo solar.

---

## 3. 🎯 Casos de Uso do Core Atual (`UC-01` a `UC-07`)

### Caso de Uso `UC-01`: Triagem Executiva de Riscos & Anomalias
* **Ator:** Auditor de Controle Externo.
* **Objetivo:** Identificar rapidamente as anomalias mais graves disparadas pelo motor de 86 trilhas.
* **Pré-condições:** Snapshot de dados do Neo4j carregado e motor de regras executado.
* **Gatilho:** Acesso à página inicial do sistema (`/app/riscos`).
* **Fluxo Principal:**
  1. O sistema exibe o **Top KPI Bar** (Total de contratos sob auditoria, volume em R$, fornecedores no CEIS, total de anomalias).
  2. O sistema exibe o **Grid de Tipologias** organizado pelas 6 categorias normativas (Sanções, Redes Societárias, Prazos/Cronologia, Aditivos, Dispensas, Competitividade).
  3. O auditor clica no filtro em pílula *"Prazos e Cronologia"*.
  4. O sistema filtra instantaneamente os cards na tela, destacando *"Cronologia Reversa (Assinatura Anterior à Publicação)"* com suas 147.030 ocorrências.
  5. O auditor clica no botão *"Ver Contratos"* do card.
  6. O sistema redireciona suavemente para a tela `T02: Matriz Analítica`, já filtrada por aquela anomalia específica.
* **Pós-condições:** O auditor visualiza a listagem de contratos comprometidos sem precisar digitar nenhum filtro manual.

---

### Caso de Uso `UC-02`: Inspeção de Contrato via Gaveta Lateral (*Slide-over Drawer*)
* **Ator:** Auditor de Controle Externo.
* **Objetivo:** Inspecionar os detalhes, empenhos e anomalias de um contrato sem perder o contexto da lista.
* **Gatilho:** Clique em qualquer linha da tabela na tela `T02`.
* **Fluxo Principal:**
  1. O auditor clica na linha do contrato `001295/2024` (Ministério da Fazenda, R$ 53,4M).
  2. A **Gaveta Lateral direita (560px)** desliza suavemente em 250ms, mantendo a tabela visível à esquerda.
  3. A gaveta exibe o cabeçalho com o ID do contrato em `JetBrains Mono`, valor total e chip de severidade `▲ Crítico`.
  4. O auditor navega pelas 3 abas internas da gaveta:
     - **Aba 1 (Visão Geral):** Objeto do contrato, datas de vigência, órgão licitante e dados cadastrais da empresa vencedora.
     - **Aba 2 (Tipologias Detectadas):** Detalhamento das 3 anomalias ativadas pelo grafo (Cronologia Reversa, Outlier de Preço e Acordo de Leniência) com fundamentação jurídica e súmulas do TCU.
     - **Aba 3 (Parecer Técnico):** Painel do Auditor Virtual de IA (Gemini Graph-RAG).
  5. O auditor pressiona a tecla `Esc` ou clica no botão `✕` para fechar a gaveta. A tabela principal continua intacta na mesma página e posição de rolagem.

---

### Caso de Uso `UC-03`: Parecer Técnico Pericial Automatizado com IA (Gemini Graph-RAG)
* **Ator:** Auditor de Controle Externo.
* **Objetivo:** Emitir um parecer jurídico-pericial estruturado para fundamentar uma investigação.
* **Gatilho:** Clique no botão *"Gerar Parecer Técnico Fundamentado"* na aba de Parecer da Gaveta Lateral.
* **Fluxo Principal:**
  1. O frontend envia requisição `POST /api/v1/tcc/auditor-virtual/{entity_id}` para a API.
  2. O backend extrai o subgrafo de 2 saltos no Neo4j (contratos, editais, fornecedor, sócios, sanções CEIS/CNEP).
  3. O serviço injeta as evidências no prompt forense e consulta o Google Gemini (`gemini-3.5-flash-lite`).
  4. Em ~6 segundos, a IA retorna o parecer estruturado em 5 seções legais formais:
     - *1. Identificação e Objeto da Auditoria*;
     - *2. Histórico de Idoneidade e Antecedentes*;
     - *3. Análise Fática das Evidências em Grafo*;
     - *4. Matriz de Risco e Enquadramento na Lei 14.133/2021 e TCU*;
     - *5. Conclusão Pericial, Recomendações e Medidas Cautelares*.
  5. A interface renderiza o laudo em Markdown estilizado, com **chips azuis interativos** para cada nó citado.
  6. O auditor clica no botão *"Copiar Parecer"* (copia para o clipboard) ou *"Focar no Grafo"* para ver os nós citados.
* **Fluxo Alternativo (Modo Offline / Sem Chave Gemini):**
  - Caso a API do Gemini esteja inacessível ou sem chave configurada, o sistema ativa automaticamente o **Motor Heurístico Determinístico Local**, emitindo o parecer preliminar baseado nas regras Cypher em < 0.05s, sem emitir erro 500 para o usuário.

---

### Caso de Uso `UC-04`: Exportação de Planilha Pericial Customizada (CSV)
* **Ator:** Auditor de Controle Externo.
* **Objetivo:** Exportar os dados auditados em formato compatível com Excel/LibreOffice e softwares periciais (IDEA, ACL).
* **Gatilho:** Clique no botão *"Exportar CSV"* na barra superior da tabela.
* **Fluxo Principal:**
  1. O sistema abre o modal de configuração de exportação.
  2. O auditor escolhe as colunas a serem incluídas (ID Contrato, CNPJ, Razão Social, Valor, Dias de Antecedência, Risco, Tipologias).
  3. O auditor define o separador (Ponto e Vírgula `;` para padrão brasileiro ou Vírgula `,`).
  4. O auditor insere uma nota de auditoria opcional (ex: *"Auditoria realizada para instrução do Processo TCU 012.345/2026"*).
  5. O auditor clica em *"Baixar Planilha"*.
  6. O navegador faz o download imediato do arquivo `Auditoria_Matriz_Contratos_BRACC_2026-11-13.csv`.

---

### Caso de Uso `UC-05`: Exploração Topológica da Rede de Conluio no Grafo 2D
* **Ator:** Analista de Inteligência.
* **Objetivo:** Visualizar graficamente a teia de relações entre empresas, sócios e contratos para comprovar cartel.
* **Gatilho:** Clique no botão *"Ver no Grafo"* dentro da gaveta lateral ou do menu lateral.
* **Fluxo Principal:**
  1. O sistema carrega a tela `T04` com o canvas WebGL/Canvas 2D renderizando a vizinhança da entidade selecionada.
  2. O nó central da empresa investigada aparece destacado em azul, conectado aos contratos que assinou (nós quadrados cinzas) e aos seus sócios (nós losangulares âmbar).
  3. O auditor clica com o botão esquerdo em um sócio ➔ o sistema expande o grafo e revela que esse mesmo sócio é dono de **outras duas empresas que competiram na mesma licitação**.
  4. O auditor passa o mouse sobre a aresta de conexão ➔ tooltip exibe o percentual de participação societária e o parentesco.
  5. O auditor clica em *"Salvar Evidência do Grafo"* ➔ o sistema captura uma imagem PNG de alta resolução com carimbo de data/hora e hash de rastreabilidade.

---

### Caso de Uso `UC-06`: Auditoria de Fornecedor Sancionado & Vínculos Societários
* **Ator:** Auditor de Controle Externo.
* **Objetivo:** Verificar se empresas com declaração de inidoneidade (CEIS) ou proibição de contratar continuam recebendo verbas públicas.
* **Gatilho:** Seleção da aba *"Fornecedores"* na tela `T02`.
* **Fluxo Principal:**
  1. A tabela exibe os fornecedores ranqueados por grau de risco e volume total de contratos.
  2. Fornecedores com sanção ativa no CEIS/CNEP exibem o selo vermelho `▲ Crítico - Impedido no CEIS`.
  3. O auditor clica no fornecedor ➔ a gaveta lateral abre exibindo o motivo fático da sanção original (ex: *"Fraude em licitação do Ministério da Saúde"*), a data de início e o prazo final da vigência do impedimento.
  4. O auditor verifica se houve contratos celebrados durante o período de vigência da sanção (violação direta do art. 156 da Lei 14.133/2021).

---

### Caso de Uso `UC-07`: Verificação de Proveniência & Sincronização Imutável (SHA-256)
* **Ator:** Auditor ou Administrador do Sistema.
* **Objetivo:** Comprovar perante a banca acadêmica ou órgão ministerial que a base de dados não sofreu adulteração.
* **Gatilho:** Clique no selo de saúde da base no Top Header.
* **Fluxo Principal:**
  1. O sistema exibe o painel de integridade com as fontes oficiais carregadas (PNCP Contratos, PNCP Editais, CNPJ Receita Federal, CEIS/CNEP CGU).
  2. Cada base exibe a data e hora do snapshot oficial e o respectivo **Hash SHA-256 de autenticidade**.
  3. O auditor clica em *"Copiar Hash Pericial"* para juntar o comprovante na documentação do processo.

---

## 4. 🗂️ Casos de Uso da Central de Investigações (O Fluxo de Dossiês — `UC-08` a `UC-10`)

Hoje o sistema possui uma tela de investigações embrionária. Abaixo está o **fluxo formal e refinado de investigações** desenhado para o trabalho do auditor:

```mermaid
stateDiagram-v2
    [*] --> Triagem: Criado a partir de indício
    Triagem --> EmInstrucao: Auditor assume o caso
    EmInstrucao --> EvidenciasJuntadas: Anexa contratos e nós do grafo
    EvidenciasJuntadas --> RelatorioEmitido: Parecer IA gerado
    RelatorioEmitido --> Concluido: Encaminhado para TCE / MPF
    RelatorioEmitido --> Arquivado: Indício justificado / improcedente
    Concluido --> [*]
    Arquivado --> [*]
```

### Caso de Uso `UC-08`: Abertura e Gestão do Dossiê Investigativo
* **Ator:** Auditor de Controle Externo.
* **Objetivo:** Agrupar múltiplos contratos, empresas e indícios suspeitos sob uma mesma pasta de investigação formal.
* **Gatilho:** Clique no botão *"Criar Dossiê de Investigação"* na tela de Investigações ou botão *"Investigar"* na Gaveta Lateral.
* **Fluxo Principal:**
  1. O auditor clica em *"Novo Dossiê"*.
  2. O sistema solicita:
     - **Título do Caso:** (ex: *"Operação Fronteira — Conluio em Transporte Escolar no Município X"*);
     - **Órgão Auditado:** Selecionado via autocomplete;
     - **Prioridade:** `Crítica`, `Alta`, `Média`;
     - **Hipótese Investigativa:** Breve resumo fático digitado pelo auditor.
  3. O sistema cria o dossiê com status inicial `EM_INSTRUCAO`, atribuindo um identificador único forense (ex: `DOSSIE-2026-0042`).
  4. O dossiê passa a aparecer na lista de investigações ativas do auditor.

---

### Caso de Uso `UC-09`: Coleta e Vinculação de Evidências ao Dossiê
* **Ator:** Auditor de Controle Externo.
* **Objetivo:** Adicionar contratos, empresas e trechos de grafos a um dossiê aberto sem sair das telas analíticas.
* **Gatilho:** Clique no botão *"Salvar no Dossiê"* presente na gaveta lateral de qualquer contrato ou fornecedor.
* **Fluxo Principal:**
  1. O auditor está inspecionando o contrato `001295/2024` e clica no ícone de marcador (*Bookmark* / *"Adicionar à Investigação"*).
  2. Um dropdown discreto pergunta: *"Em qual dossiê deseja anexar?"*.
  3. O auditor seleciona `DOSSIE-2026-0042`.
  4. O sistema vincula o contrato e todos os nós de sócios correlacionados à pasta da investigação.
  5. Uma notificação toast verde discreta confirma: *"Contrato vinculado ao Dossiê com sucesso"*.

---

### Caso de Uso `UC-10`: Notas Periciais & Relatório Consolidado de Encaminhamento
* **Ator:** Auditor de Controle Externo.
* **Objetivo:** Redigir apontamentos analíticos, consolidar todas as evidências anexadas e exportar o relatório final para instrução de Tomada de Contas Especial (TCE).
* **Gatilho:** Acesso ao dossiê na tela de Investigações e clique em *"Consolidar Relatório Final"*.
* **Fluxo Principal:**
  1. O auditor abre o dossiê e visualiza o painel dividido em 3 seções:
     - **Lista de Evidências Anexadas:** 4 contratos, 2 empresas e 1 subgrafo de sócios comuns.
     - **Caderno de Notas do Auditor:** Editor de texto rico para anotações periciais privadas com salvamento automático.
     - **Pareceres de IA Acumulados:** Síntese forense gerada pelo Gemini Graph-RAG para o conjunto do caso.
  2. O auditor clica em *"Gerar Peça Acusatória / Relatório Final"*.
  3. O sistema gera um documento PDF estruturado contendo cabeçalho institucional, sumário executivo, tabela de contratos fraudados, matriz de superfaturamento, extrato da teia societária e carimbos de integridade.
  4. O auditor altera o status do dossiê para `CONCLUIDO_PARA_TCE`.

---

## 5. 🚀 Casos de Uso Futuros & Evolutivos (O "ERP Forense" da Empresa — `UC-11` a `UC-13`)

Estes são os novos recursos pensados especificamente para a visão futura que você idealizou: transformar o sistema em uma ferramenta onde o auditor "audita a empresa como se estivesse no ERP dela":

### Caso de Uso `UC-11`: Dossiê Corporativo 360º da Empresa Alvo
* **Ator:** Auditor de Controle Externo.
* **Objetivo:** Acessar a visão corporativa total de uma empresa sob suspeita em um único painel integrado.
* **Gatilho:** Clique no nome de qualquer empresa em qualquer tabela do sistema ou busca direta de CNPJ no `Cmd+K`.
* **Fluxo Principal:**
  1. O sistema abre a tela `T03: Dossiê 360º da Empresa`.
  2. O cabeçalho exibe os dados da Receita Federal: Razão Social, CNPJ mascarado, Situação Cadastral, CNAE Primário, Capital Social e Data de Abertura.
  3. O painel central exibe **4 abas corporativas**:
     - **Aba 1 (Evolução Temporal):** Gráfico de linha interativo do faturamento público anual.
     - **Aba 2 (Mapa de Contratos):** Distribuição territorial dos contratos homologados.
     - **Aba 3 (Quadro Societário - QSA):** Árvore de sócios, administradores, participações cruzadas e flags de PEP.
     - **Aba 4 (Contratos & Licitações):** Tabela completa de todos os contratos celebrados com órgãos públicos.
  4. O auditor tem a visão de 100% da vida pública da empresa sem precisar abrir nenhum outro sistema.

---

### Caso de Uso `UC-12`: Análise Temporal de Faturamento & Detecção de Salto Quântico
* **Ator:** Auditor de Controle Externo.
* **Objetivo:** Detectar visualmente se uma empresa teve crescimento repentino e desproporcional de receita pública (indício de favorecimento político ou empresa de fachada).
* **Gatilho:** Visualização da Aba de Evolução Temporal na tela `T03`.
* **Fluxo Principal:**
  1. O sistema renderiza o **Gráfico de Linha com Gradiente Suave** cobrindo o histórico de contratações públicas de 2020 a 2026.
  2. O eixo Y inicia obrigatoriamente no zero (padrão pericial para evitar distorções visuais).
  3. O sistema desenha automaticamente **linhas verticais tracejadas cinzas nos anos de eleições** (2020 municipais, 2022 gerais, 2024 municipais, 2026 gerais).
  4. O auditor passa o cursor sobre a linha: o tooltip exibe o ano, o montante em R$ faturado e o crescimento percentual em relação ao ano anterior.
  5. O sistema destaca automaticamente em cor âmbar caso detecte a anomalia de **Salto Quântico** (ex: crescimento superior a 500% em menos de 12 meses após a posse de nova gestão).

---

### Caso de Uso `UC-13`: Georreferenciamento de Contratos & Detecção de Monopsônio Municipal
* **Ator:** Auditor de Controle Externo.
* **Objetivo:** Mapear geograficamente onde a empresa concentra seus contratos para identificar dependência municipal ou tentáculos regionais de conluio.
* **Gatilho:** Visualização da Aba do Mapa na tela `T03`.
* **Fluxo Principal:**
  1. O sistema renderiza o mapa vetorial do Brasil com divisão estadual e municipal em tons neutros claros (`#F8FAFC`).
  2. Círculos azuis graduados são plotados nos municípios onde a empresa possui contratos ativos ou pretéritos.
  3. O raio do círculo é diretamente proporcional ao volume financeiro (R$) contratado no município.
  4. Ao passar o mouse sobre um círculo: tooltip exibe o nome do Município/UF, quantidade de contratos e valor total.
  5. Ao clicar no círculo: o sistema filtra a tabela de contratos abaixo para exibir apenas as contratações daquele município específico.
  6. Caso a empresa possua 100% dos seus contratos concentrados em uma única prefeitura pequena, o sistema exibe o badge de alerta: `◆ Dependência Econômica Exclusiva / Monopsônio`.

---

## 6. 🗺️ Arquitetura de Telas, Rotas e Estados da Interface

| Rota URL | Nome da Tela | Componentes Principais | Estados Especiais Tratados |
| :--- | :--- | :--- | :--- |
| `/app/riscos` | **`T01: Central de Riscos`** | `RiskKpiBar`, `PillCategoryFilter`, `AnomalyGrid`, `AnomalyCard` | *Loading Skeleton*, *Erro de Conexão Neo4j*, *Filtro sem Ocorrências*. |
| `/app/matriz` | **`T02: Matriz Analítica`** | `ContractRiskTable`, `VendorRiskTable`, `SlideoverDrawer`, `DensitySwitch` | *Tabela Vazia*, *Carregamento Lote*, *Gaveta Aberta com Foco Trap*. |
| `/app/empresa/:cnpj` | **`T03: Dossiê 360º`** | `CompanyHeader`, `RevenueLineChart`, `ContractGeoMap`, `QsaTree` | *Empresa Recém-Criada (Sem Histórico)*, *CNPJ Não Encontrado*. |
| `/app/grafo` | **`T04: Grafo & Laudo`** | `GraphCanvas2D`, `GraphControls`, `AIAuditPanel`, `NodeInspector` | *Grafo com Nó Isolado*, *Processamento IA em Andamento (Spinner)*. |
| `/app/investigacoes` | **`T05: Central Dossiês`** | `DossierKanban`, `DossierTable`, `EvidenceList`, `AuditNotesEditor` | *Nenhum Dossiê Aberto (Empty State com CTA)*, *Dossiê Concluído*. |

---

## 7. 🛡️ Critérios de Aceite e Garantia de Qualidade Não-Funcional

1. **Desempenho (Core Web Vitals 2026):**
   - Largest Contentful Paint (LCP) < 1.2 segundos em conexão 4G padrão.
   - Cumulative Layout Shift (CLS) = 0 (nenhum elemento pula de posição durante a renderização de gráficos ou tabelas).
2. **Segurança Forense & Conformidade LGPD:**
   - Todos os CPFs exibidos em tela ou exportados devem conter máscara obrigatória (`***.123.456-**`), preservando a privacidade conforme a Lei Geral de Proteção de Dados.
   - Qualquer exportação pericial (CSV ou PDF) inclui carimbo de data/hora oficial e hash SHA-256 do snapshot consultado.
3. **Ergonomia e Navegação Sem Beco Sem Saída:**
   - Toda tela possui breadcrumbs e botão de retorno claro.
   - Toda gaveta lateral pode ser fechada via tecla `Esc` ou clique fora.
   - Nenhuma ação destrutiva (como excluir uma anotação ou arquivar um dossiê) pode ocorrer sem modal de confirmação explícita.

