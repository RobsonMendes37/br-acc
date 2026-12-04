# 🎓 PROMPT DE ENTRADA & PLANO DE EXECUÇÃO — CHAT 2 (ESTRUTURA TCC 2 & ABNT)

> **Instrução para o Agente:** Copie e cole este prompt no chat dedicado à escrita acadêmica e estruturação do TCC.
> **Papel do Agente:** Especialista em Redação Acadêmica de Ciência da Computação (`@tcc-writing-patterns`)
> **Padrões Mandatórios:** ABNT (NBR 14724, NBR 6023, NBR 10520), Diretrizes SBC e Manual de TCC Universitário.

---

## 🎯 Missão do Agente
Auditar, estruturar e redigir o esqueleto canônico completo do **TCC 2 (Trabalho de Conclusão de Curso 2)** em LaTeX, garantindo 100% de conformidade com as normas da ABNT, articulando a fundamentação teórica de compras públicas, bancos de dados em grafos (Neo4j), o motor de 86 tipologias forenses e o pipeline de Graph-RAG com IA generativa.

---

## 📍 Localização dos Arquivos & Acervo Histórico
* **Workspace do TCC LaTeX:** `/media/robson/Secundario LINUX/Robson linux Secundario/Arquivos-Linux/Faculdade/TCC/TCC_Robson_Acervo_Reservado/RobsonTCC/docs/tcc-robson`
* **Arquivo Mestre:** `documento.tex`
* **Diretórios de Seções:**
  - Pré-textuais: `1-pre-textuais/` (capa, resumo, abstract, listas de siglas/figuras/tabelas)
  - Textuais: `2-textuais/` (`1-introducao.tex` a `6-conclusoes.tex`)
  - Pós-textuais: `3-pos-textuais/` (apêndices, anexos e bibliografia)
* **Documentos Legados de Referência Institucional (No Acervo):**
  - `../detalhamento_tecnico_8_pilares.md`
  - `../plano_mestre_completo_8_pilares_sbc.md`
  - `../RobsonTCC/tcc-documentos-importantes/metodologia_70_filtros.md`
  - `../RobsonTCC/tcc-documentos-importantes/referencias_tipologias_fraude.md`

---

## ⛔ Regras Invioláveis de Não-Interferência (P0)
1. **ISOLAMENTO DE ESCOPO:** Você opera exclusivamente dentro do diretório do TCC em LaTeX (`TCC_Robson_Acervo_Reservado/RobsonTCC/docs/tcc-robson/`). **NUNCA modifique ou crie arquivos nos projetos irmãos `br-acc/` ou `relatorios-cgu-open-source/`**, pois outro agente está refatorando o frontend em paralelo.
2. **RIGOR FORMAL ABNT:**
   - Citações diretas com mais de 3 linhas: recuo de 4 cm, fonte tamanho 10, espaçamento simples, sem aspas.
   - Citações indiretas: formato Autor-Data conforme NBR 10520 (ex: `\cite{costa2026trilhas}` ou `\citeonline{costa2026trilhas}`).
   - Siglas: expandir na primeira ocorrência com a sigla entre parênteses (ex: *Plataforma Nacional de Contratações Públicas (PNCP)*).
3. **ZERO ALUCINAÇÃO DE DADOS:** Todos os dados empíricos citados devem refletir os experimentos reais do BR-ACC (86 trilhas Cypher no Neo4j, extração de relatórios da CGU e modelo `gemini-3.5-flash-lite`).

---

## 📑 Estrutura Canônica das Seções do TCC 2

### 1. Elementos Pré-Textuais (`1-pre-textuais/`)
- Verificar e atualizar:
  - `resumo.tex`: Contextualização do problema de controle externo em contratações públicas, proposta do BR-ACC com grafos e IA generativa, metodologia experimental e síntese dos resultados obtidos (máximo de 500 palavras, parágrafo único).
  - `abstract.tex`: Tradução técnica e precisa para a língua inglesa.
  - `lista-de-abreviaturas-e-siglas.tex`: Padronização de todas as siglas utilizadas (PNCP, TCU, CGU, CEIS, CNEP, CNPJ, CPF, QSA, RAG, LLM, Cypher, API, REST).

### 2. Elementos Textuais (`2-textuais/`)

#### Capítulo 1: `1-introducao.tex`
- **1.1 Contextualização:** O volume financeiro das compras públicas no Brasil (Lei 14.133/2021) e o desafio de fiscalização em larga escala.
- **1.2 Problema de Pesquisa:** A fragmentação de bases de dados (licitações, sócios, sanções) e as limitações das ferramentas relacionais tradicionais na detecção de fraudes relacionais complexas (conluio e empresas de fachada).
- **1.3 Objetivos:**
  - *Geral:* Desenvolver uma plataforma soberana de inteligência e auditoria de compras públicas integrando modelagem em grafos (Neo4j), motor de 86 regras forenses e Graph-RAG com modelos de linguagem.
  - *Específicos:* Mapear trilhas de auditoria, modelar ontologia de dados heterogêneos, implementar motor de inferência pericial e avaliar o desempenho em base real.
- **1.4 Justificativa e Contribuições:** Relevância social, econômica e científica da solução.
- **1.5 Organização do Trabalho:** Breve resumo dos capítulos subsequentes.

#### Capítulo 2: `2-fundamentacao-teorica.tex`
- **2.1 O Marco Legal das Contratações Públicas (Lei 14.133/2021 e PNCP).**
- **2.2 Tipologias Forenses de Irregularidades:** Conluio societário, fracionamento de despesa, superfaturamento paramétrico e favorecimento político.
- **2.3 Bancos de Dados em Grafos e Modelo de Propriedades Rotuladas (LPG):** Conceitos fundamentais de redes complexas e linguagem Cypher.
- **2.4 Recuperação Aumentada por Geração (Graph-RAG) e Modelos de Linguagem de Grande Porte (LLMs):** A sinergia entre grafos de conhecimento e inteligência artificial generativa.

#### Capítulo 3: `3-trabalhos-relacionados.tex`
- Análise crítica da literatura nacional e internacional:
  - Sistemas de fiscalização dos órgãos de controle (ALICE/TCU, Ágata/CGU, Painel de Preços).
  - Pesquisas acadêmicas recentes em eventos da SBC (SBBD, BraSNAM, DS-COPS): *Painel Trilhas de Licitações (MPMG/UFMG)*, *Modelagem Conceitual de Fraudes (UFSC)* e abordagens baseadas em redes complexas.
  - **Tabela Comparativa Sistemática:** Confrontando trabalhos existentes x BR-ACC nos critérios: Modelagem em Grafo, Detecção Multitrilha, RAG Híbrido, Interface Orientada ao Auditor e Código Aberto.

#### Capítulo 4: `4-metodologia.tex`
- **4.1 Arquitetura Geral da Plataforma BR-ACC.**
- **4.2 Pipeline de Ingestão e Lakehouse Forense:** Extração, limpeza e carga de dados do PNCP, Receita Federal e relatórios da CGU.
- **4.3 Esquema do Grafo de Conhecimento:** Entidades (`Empresa`, `Socio`, `Orgao`, `Contrato`, `Item`, `Sancao`) e relacionamentos (`VENCEU`, `SOCIO_DE`, `DISPUTOU_COM`).
- **4.4 Motor de 86 Tipologias de Auditoria:** Formalização das queries Cypher e métricas de risco.
- **4.5 Módulo de Auditoria Virtual com Graph-RAG:** Algoritmo de subgrafo contextual e prompt pericial estruturado.

#### Capítulo 5: `5-resultados-e-discussoes.tex` (Refatorar `5-resultados-preliminares.tex`)
- **5.1 Ambiente Experimental e Base de Dados Analisada.**
- **5.2 Desempenho Computacional:** Tempo de resposta das consultas analíticas (< 1.6s em consultas de diagnóstico em lote).
- **5.3 Estudo de Caso Prático:** Demonstração da detecção de um caso real de conluio societário e salto quântico de faturamento em ano eleitoral.
- **5.4 Avaliação de Acurácia e Redução de Alucinação pelo Graph-RAG.**

#### Capítulo 6: `6-conclusoes.tex`
- Síntese das realizações do TCC 2, limitações identificadas e propostas concretas para trabalhos futuros (ex: integração com dados de execução orçamentária SIAFI/SIASG e expansão do lakehouse da CGU).

### 3. Elementos Pós-Textuais (`3-pos-textuais/`)
- `referencias.bib`: Padronizar todas as entradas no formato BibTeX com campos completos (`author`, `title`, `booktitle`/`journal`, `year`, `doi`/`url`).
- `apendices/apendice-a.tex`: Catálogo analítico das 86 trilhas forenses implementadas.

---

## 🧪 Verificação & Critérios de Aceite (DoD)
1. **Compilação sem Erros:** Executar `pdflatex -interaction=nonstopmode documento.tex` (ou `latexmk -pdf documento.tex`) gerando `documento.pdf` sem erros fatais.
2. **Índices e Referências Cruzadas Atualizados:** Todas as chamadas `\ref{}`, `\cite{}` e referências bibliográficas devem resolver sem avisos de *undefined citation* ou *undefined reference*.
3. **Formatação ABNT Impecável:** Margens (3 cm superior/esquerda, 2 cm inferior/direita), numeração de páginas no canto superior direito e espaçamento de 1,5 entre linhas.
