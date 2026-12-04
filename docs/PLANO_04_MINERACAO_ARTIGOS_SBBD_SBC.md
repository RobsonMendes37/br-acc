# 📚 PROMPT DE ENTRADA & PLANO DE EXECUÇÃO — CHAT 4 (MINERAÇÃO DE ARTIGOS SBBD & SBC)

> **Instrução para o Agente:** Copie e cole este prompt no chat dedicado à pesquisa bibliográfica e estado da arte.
> **Papel do Agente:** Pesquisador Acadêmico & Revisor Sistemático de Literatura (`@research` / `@tcc-writing-patterns`)
> **Padrões Mandatórios:** Rigor Científico, Formato BibTeX ABNT, Análise Comparativa Crítica.

---

## 🎯 Missão do Agente
Conduzir a mineração e análise crítica da literatura científica recente nos anais da **Sociedade Brasileira de Computação (SBC OpenLib - SOL)**, focando prioritariamente no **SBBD (Simpósio Brasileiro de Bancos de Dados)**, seus workshops associados (*DS-COPS - Data Science Against Corruption in the Public Sector*) e eventos de redes/governança (*BraSNAM*, *WCGE*), cobrindo o período de 2024 a 2026. O objetivo é selecionar os **6 artigos mais aderentes ao tema do BR-ACC**, extrair seus resumos metodológicos e fornecer a tabela comparativa pronta para inserção no Capítulo 3 do TCC 2.

---

## 📍 Localização dos Arquivos de Saída & Destino
* **Diretório de Entrega dos Relatórios:** `/media/robson/Secundario LINUX/Robson linux Secundario/Arquivos-Linux/Faculdade/TCC/br-acc/docs/`
  - Relatório de Síntese Crítica: `docs/RELATORIO_ESTADO_DA_ARTE_SBBD_SBC.md`
  - Entradas BibTeX Formatadas: `docs/referencias_sbbd_sbc.bib`
* **Destino Final (para o Chat 2 integrar no LaTeX):**
  - `/media/robson/Secundario LINUX/Robson linux Secundario/Arquivos-Linux/Faculdade/TCC/TCC_Robson_Acervo_Reservado/RobsonTCC/docs/tcc-robson/2-textuais/3-trabalhos-relacionados.tex`
  - `/media/robson/Secundario LINUX/Robson linux Secundario/Arquivos-Linux/Faculdade/TCC/TCC_Robson_Acervo_Reservado/RobsonTCC/docs/tcc-robson/3-pos-textuais/referencias.bib`

---

## ⛔ Regras Invioláveis de Pesquisa e Integridade (P0)
1. **FONTES REAIS E COMPROVADAS:** Todos os artigos minerados devem ser trabalhos verídicos publicados e indexados na biblioteca digital da SBC (`sol.sbc.org.br`) ou periódicos acadêmicos reconhecidos (Qualis/CAPES). Zero invenção de autores, títulos ou DOIs.
2. **ADERÊNCIA TEMÁTICA ESTREITA:** Os artigos selecionados devem abordar diretamente pelo menos 2 dos seguintes eixos:
   - Detecção de fraudes, anomalias ou conluio em licitações e contratações públicas no Brasil.
   - Aplicação de bancos de dados em grafos (Neo4j, Cypher, Property Graphs) ou redes complexas na administração pública.
   - Trilhas de auditoria investigativas e sistemas de alertas forenses.
   - Uso de Modelos de Linguagem (LLMs) ou RAG aplicados ao controle externo governamental.
3. **ISOLAMENTO DE ESCOPO:** Você produz relatórios documentais e arquivos BibTeX. Não altere códigos de frontend ou scripts de dados em execução.

---

## 🛠️ Fases de Execução Passo a Passo

### Fase 1: Mineração e Varredura na SBC OpenLib (SOL)
Executar buscas orientadas no portal `sol.sbc.org.br` com as palavras-chave em português e inglês:
- `"SBBD" AND ("licitações" OR "fraude" OR "compras públicas" OR "grafo")`
- `"DS-COPS" AND ("corruption" OR "procurement" OR "graph")`
- `"BraSNAM" AND ("redes sociais" OR "conluio" OR "licitações")`

*Artigos fundamentais já pré-identificados que devem ser analisados em profundidade:*
1. **Painel Trilhas de Licitações: Trilhas Investigativas para Geração de Alertas em Licitações de Minas Gerais (SBBD 2026)**
   - Autores: Lucas G. L. Costa, Gabriel P. Oliveira, Mariana O. Silva, Luciana de Cássia Silva Faria, Wagner Meira Jr., Gisele L. Pappa (UFMG / MPMG).
   - Relevância: Desenvolvido em parceria com o Ministério Público de MG, utiliza grafos e visualizações interativas para explorar relações entre licitantes e processos de compra.
2. **Uma Proposta de Modelagem de Dados no Domínio de Fraudes em Licitações Públicas (DS-COPS / SBBD 2024)**
   - Autores: Ronaldo dos Santos Mello, Luis Gustavo Bornia, Hudson Afonso Batista da Silva, Felipe Macacari Pierotti, Marina Benvenuti Cardeal (UFSC).
   - Relevância: Modelação conceitual e ontologia voltada especificamente para o mapeamento de fraudes em compras públicas.
3. **Uma Abordagem Multidisciplinar para Detecção de Irregularidades em Compras Públicas (SBBD 2024)**
   - Autores: Lucas G. L. Costa, Marco Túlio Dutra, Gabriel P. Oliveira, Mariana O. Silva, Gisele L. Pappa (UFMG).
   - Relevância: Foco em trilhas de auditoria para dispensas e inexigibilidades com grande volume de dados.
4. **Alertas de Fraude em Licitações: Uma Abordagem Baseada em Redes Sociais (BraSNAM)**
   - Relevância: Mapeamento de conluio societário por meio de redes complexas e grafos bipartidos.
5. **Ranqueamento de Licitações Públicas a partir de Alertas de Fraude (BraSNAM / SBC)**
   - Relevância: Modelos de ordenação de processos licitatórios por risco material.
6. **Sistemas e Frameworks de Graph-RAG / LLMs em Auditoria Governamental (2024-2026)**
   - Relevância: Uso de grafos de conhecimento combinados com modelos generativos para fundamentação pericial.

### Fase 2: Fichamento Crítico dos 6 Artigos Selecionados
Para cada um dos 6 artigos, produzir uma ficha técnica estruturada:
- **Título Completo & Evento/Ano**
- **Autores & Instituições (UFMG, UFSC, MPMG, etc.)**
- **Resumo Executivo (Abstract sintetizado em português)**
- **Metodologia Empregada:** Modelos matemáticos, algoritmos de grafos, fontes de dados utilizadas (ex: PNCP, TCE-MG, Comprasnet).
- **Principais Resultados & Limitações:** O que a solução alcançou e onde ela parou (ex: ausência de integração com LLM, interface voltada a desenvolvedores e não a auditores).
- **Ponto de Diferenciação em Relação ao BR-ACC:** Como o BR-ACC avança além do trabalho analisado (ex: o BR-ACC unifica 86 trilhas em Cypher, incorpora Graph-RAG em 0.6s e oferece interface soberana).

### Fase 3: Construção da Matriz Comparativa Sistemática
Construir uma tabela comparativa no formato Markdown e LaTeX para ser inserida diretamente no Capítulo 3 (`3-trabalhos-relacionados.tex`):

| Artigo / Solução | Ano / Veículo | Abordagem de Grafo | Trilhas de Fraude | Suporte a LLM/RAG | Base de Dados Analisada | Foco no Fluxo do Auditor |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Painel Trilhas (UFMG/MPMG)** | 2026 (SBBD) | Sim (Gephi/NetworkX) | Sim (~15 trilhas) | Não | TCE-MG | Parcial (Exploratório) |
| **Modelagem Conceitual (UFSC)** | 2024 (DS-COPS) | Não (Relacional/Conceitual)| Sim (Taxonomia) | Não | Comprasnet | Não (Apenas Modelo) |
| **Detecção Multidisciplinar (UFMG)**| 2024 (SBBD) | Sim (Redes Complexas) | Sim (Dispensas) | Não | PNCP Estadual | Parcial |
| **Redes Sociais & Conluio (BraSNAM)**| 2024 (SBC) | Sim (Grafo Bipartido) | Conluio Societário | Não | Dados Municipais | Não (Acadêmico) |
| **ALICE / Ágata (TCU / CGU)** | Legado Governamental| Parcial (SGBD Relacional) | Textual / Regras | Não | Diários Oficiais | Sim (Alertas por E-mail) |
| **BR-ACC (Este Trabalho)** | 2026 (TCC 2) | **Sim (Neo4j Nativo)** | **Sim (86 Trilhas)** | **Sim (Gemini Graph-RAG)** | **PNCP + Receita + CGU** | **Sim (Dossiê 360º & Drawer)** |

### Fase 4: Geração do Arquivo BibTeX Padronizado
Gerar o arquivo `docs/referencias_sbbd_sbc.bib` com entradas canônicas, prontas para compilação com `bibtex`, incluindo todas as chaves de citação necessárias (`@inproceedings`, `@article`).

---

## 🧪 Verificação & Critérios de Aceite (DoD)
1. **6 Fichamentos Completos:** Relatório `docs/RELATORIO_ESTADO_DA_ARTE_SBBD_SBC.md` gerado com análise crítica e resumo de cada artigo.
2. **BibTeX Válido:** Arquivo `docs/referencias_sbbd_sbc.bib` com sintaxe correta e chaves sem caracteres especiais.
3. **Tabela de Trabalhos Relacionados:** Tabela comparativa clara, demonstrando a superioridade e originalidade técnica da proposta do BR-ACC.
