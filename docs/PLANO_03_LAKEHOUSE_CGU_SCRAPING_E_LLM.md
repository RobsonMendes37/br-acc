# 🛰️ PLANO DE EXECUÇÃO DEFINITIVO (v5.0 — PADRÃO BIG TECH & OPEN-SOURCE FLAGSHIP)
## Plataforma Forense `cgu-audit-lakehouse`: Web Scraping Oficial e-Aud, Transcrição Markdown de Alta Fidelidade, Resolução de Entidades, Tipologias de Fraude & Validação Empírica

> **Escopo & Visão do Produto Open-Source:** Construir e validar o **primeiro repositório open-source do mundo** que coleta, transcreve em **Markdown Forense Estruturado pronto para leitura**, decompõe em **6 níveis relacionais e vetoriais no SQLite WAL + FTS5 BM25 (`< 3ms`)** e exporta para **Parquet/DuckDB** todo o acervo histórico de **17.659+ Relatórios de Auditoria da Controladoria-Geral da União (CGU)**, mapeando empresas, sócios, contratos e tipologias de fraude com **Zero Alucinação** e integração nativa via API REST com o grafo **BR-ACC**.
> **Papel do Agente Executor:** Staff Data Engineer & Forensic AI Architect (`@backend-specialist` / `@python-patterns` / `@database-architect`)
> **Metodologia Operacional:** *Document-First Calibration (Validação Empírica em Documentos Reais antes da Escala)* $\rightarrow$ *Self-Healing Parser* $\rightarrow$ *Two-Pass Hybrid Extraction (Deterministic + Gemini 2.5 Flash)* $\rightarrow$ *SQLite FTS5 + Parquet Lakehouse*.

---

## 📍 1. Localização da Infraestrutura & Estado Atual Auditado

* **Workspace Principal do Lakehouse:** `/media/robson/Secundario LINUX/Robson linux Secundario/Arquivos-Linux/Faculdade/TCC/relatorios-cgu-open-source`
* **Código-Fonte:** `src/cgu_lakehouse/` (`crawler/`, `parsers/`, `database/`, `api/`, `cli.py`)
* **Banco de Dados Portátil (Single-File Engine):** `data/cgu_lakehouse.db` (SQLite 3 em modo `WAL` + índice virtual `FTS5` com `unicode61 remove_diacritics 2` + embeddings `float32`)
* **Acervo Bruto de PDFs Oficiais:** `data/pdfs/`
* **Camada Analítica Open-Source (Gold Layer):** `data/exports/` (Arquivos `.parquet` + `.md` + views analíticas para DuckDB / HuggingFace / GitHub Releases)
* **Ambiente Virtual:** `.venv/` (Python 3.12+, `pymupdf`, `pdfplumber`, `fastapi`, `pydantic`, `httpx`, `pytest`)

### 🔍 Diagnóstico Empírico do Lote Piloto Atual (55 Relatórios Indexados / 17.659 Catalogados)
A auditoria forense executada pelos agentes sobre o banco `data/cgu_lakehouse.db` e os PDFs reais (`#1997552`, `#1962418`, `#1992153`, `#1977525`, `#1977515`) revelou **7 gargalos técnicos** que o novo pipeline deve corrigir obrigatoriamente na Fase de Calibração antes do processamento em massa:

1. **Corrupção de Pontuação e CNPJs no `tab.extract()` do PyMuPDF:**
   * *Causa:* Nos PDFs gerados pelo e-Aud/CGU, caracteres de pontuação (`.`, `,`, `-`) dentro de tabelas possuem *baseline* vertical ligeiramente distinto dos dígitos. O método nativo `tab.extract()` separa dígitos e pontuação em linhas diferentes, corrompendo `'60.423.299/0001-19'` para `'60423299/0001 19\n. . -'` e `'22.920,00'` para `'2292000\n. ,'` (fazendo `has_cnpj` resultar em `0` nas 291 tabelas extraídas).
   * *Correção Obrigatória:* Extrair o texto de cada célula recortando o *bounding box* com `page.get_text("text", clip=cell_bbox)` sobre a grade detectada por `page.find_tables(strategy="lines_strict")` (com fallback para `strategy="lines"` e `pdfplumber`), restaurando 100% dos CNPJs, datas e valores monetários nas tabelas.
2. **`TypeError` Silencioso em Tabelas com Células Mescladas (`table_extractor.py`):**
   * *Causa:* Quando `tab.header.names` contém `None` (células mescladas), `" ".join(headers)` em `detect_unit_multiplier` lança `TypeError`, que era engolido por `except Exception: pass` em `pdf_extractor.py`, descartando tabelas inteiras (ex: `Quadro 3` da pág. 11 do Relatório `#1977525`).
   * *Correção Obrigatória:* Sanitizar `[str(h or "").strip() for h in headers]` e substituir blocos `except Exception: pass` por logging estruturado e fallback determinístico.
3. **Falso Positivo de Sumário (`is_toc_page = 1`) no Meio do Relatório (`section_detector.py`):**
   * *Causa:* A regex `RE_TOC_TITLE = r"^\s*(?:SUM[AÁ]RIO|[IÍ]NDICE)\b"` (`re.MULTILINE`) classificava qualquer página de `RESULTADOS_EXAMES` como `SUMARIO` sempre que uma linha começava com a palavra `"Índice"` (ex: `"Índice de Ocupação de 11,29 m²/pessoa"` na pág. 9 do Relatório `#1977525`).
   * *Correção Obrigatória:* Só classificar página como `SUMARIO` se `page_num <= 5` (ou mapeada no `doc.get_toc()`) **E** contiver cabeçalho isolado `SUMÁRIO`/`ÍNDICE` ou $\ge 3$ linhas com pontilhados de página (`...... 12`), bloqueando expressões como `Índice de [A-Za-z]+`.
4. **Truncamento Multi-Linha e Ruído de Numeração em `RAZAO_SOCIAL` (`validators.py`):**
   * *Causa:* Quando uma razão social quebra de linha no PDF (`"ABC Sondagens e \nFundações Ltda"` no Relatório `#1962418`), `RE_COMPANY_BY_SUFFIX` capturava apenas `"Fundações Ltda"`. Quando precedida de título numerado na mesma linha (`"10.14. Contratos firmados com a empresa Lima & Perim Confecções Ltda"`), capturava a frase inteira com a numeração.
   * *Correção Obrigatória:* Normalizar quebras de linha intraparágrafo antes da extração de entidades, ancorar a captura de razão social após marcadores introdutórios (`empresa`, `contratada`, `fornecedora`, `licitante`, `consórcio`, `:`) ou sequência estrita em *Title Case / UPPERCASE*, e limpar prefixos numéricos de seção (`1.3.2.`, `10.14.`).
5. **Ausência de *Entity Resolution* (`CNPJ` $\leftrightarrow$ `RAZAO_SOCIAL`) e Extração de Células de Tabela:**
   * *Causa:* Dos 106 CNPJs e 378 Razões Sociais nos 55 relatórios, **0 CNPJs estavam vinculados ao nome da empresa (`entity_name = NULL`)** e **0 Razões Sociais tinham `cnpj_root` preenchido**, além de empresas citadas dentro de tabelas sem sufixo `Ltda` (ex: `"Fortbyte Eletronica"` ao lado de `03.018.034/0001-00` no Relatório `#1992153` pág. 14) não receberem o nome da coluna adjacente.
   * *Correção Obrigatória:* Implementar o **Motor de Resolução de Entidades por Coocorrência (Palantir-style Entity Resolution)**:
     * *Nível A (Linha de Tabela):* Se uma linha de `report_tables` contém um CNPJ válido na coluna $j$, vincula automaticamente a coluna de texto/fornecedor adjacente como `entity_name` e `canonical_name` (`source_origin = 'TABLE_CELL'`).
     * *Nível B (Janela de Prosa $\pm 150$ chars):* Associa padrões `"RAZÃO SOCIAL (CNPJ XX.XXX.XXX/YYYY-ZZ)"` ou `"CNPJ XX.XXX.XXX/YYYY-ZZ - RAZÃO SOCIAL"`.
     * *Nível C (Propagação Intra-Relatório e Global):* Constrói um dicionário canônico por relatório (`cnpj_root` $\leftrightarrow$ `canonical_name`) e preenche retroativamente todas as menções daquela empresa no mesmo relatório, deduplicando ocorrências idênticas na mesma página.
6. **Falsos Positivos de `PHANTOM_TABLE_UNRESOLVED` (84 alertas):**
   * *Causa:* Citações em prosa (`"conforme Tabela 1"`, `"após o Quadro 4"`) eram tratadas como tabelas ausentes na página.
   * *Correção Obrigatória:* Distinguir **Legenda Real de Tabela** (`RE_TABLE_CAPTION`: início de linha `^\s*(?:Tabela|Quadro|Demonstrativo)\s*(?:n[º°o.]?)?\s*\d+\s*[-–—:]`) de **Referência Cruzada em Prosa** (`(?:conforme|segundo|na|no|da|do|após o|vide)\s+(?:Tabela|Quadro)\s+\d+`).
7. **Falta de Transcrição em Markdown Forense Limpo (`clean_markdown`) Pronto para Leitura:**
   * *Causa:* `report_pages.page_text` armazena o texto cru com cabeçalhos/rodapés repetidos em todas as páginas, palavras hifenizadas quebradas e tabelas desestruturadas.
   * *Correção Obrigatória:* Criar o módulo `markdown_transcriber.py` que remove cabeçalhos/rodapés repetitivos, une parágrafos quebrados entre linhas/páginas, injeta as tabelas extraídas em formato **GitHub-Flavored Markdown (`| Col 1 | Col 2 |`)** no ponto exato do documento e gera o **Markdown Forense Integral** pronto para leitura humana, RAG e publicação open-source.

---

## ⛔ 2. Regras Invioláveis de Engenharia e Governança (P0)

1. **ISOLAMENTO DE ESCOPO:** Toda a evolução do scraper, parser, banco SQLite e exportação ocorre exclusivamente dentro de `/media/robson/Secundario LINUX/Robson linux Secundario/Arquivos-Linux/Faculdade/TCC/relatorios-cgu-open-source/`. A comunicação com o `br-acc` ocorre via API REST ou leitura read-only do dicionário de fornecedores para *Reverse Entity Linking*.
2. **PROTOCOLO DE CALIBRAÇÃO DOCUMENT-FIRST (3 A 10 DOCUMENTOS REAIS ANTES DA ESCALA):** É terminantemente proibido disparar o worker para os 17.659 relatórios antes de:
   * Inspecionar e auditar os documentos reais do lote de calibração (começando pelos 3 relatórios críticos `#1997552`, `#1962418`, `#1977525` e expandindo para 10 relatórios representativos de Saúde, Educação, Infraestrutura e Licitações/ALICE);
   * Confrontar página por página o PDF original vs. o texto Markdown transcrito, as tabelas extraídas e as entidades/fraudes identificadas;
   * Evoluir o código do parser/scraper até atingir **0% de alucinação**, **100% de precisão em CNPJs/Tabelas** e **Quality Score médio $\ge 98\%$** nos documentos de calibração.
3. **ZERO ALUCINAÇÃO & GROUNDING ESTRITO:** Todo CNPJ, raiz de CNPJ (8 dígitos), razão social, número de contrato/pregão/convênio, valor monetário (`R$`) e tipologia de fraude deve possuir lastro literal no PDF (`page_number`, `section_type`, `context_snippet` e `source_origin`). Dados ausentes recebem `NULL`, jamais são inventados.
4. **MODELOS GEMINI VÁLIDOS (ZERO HTTP 404):** Quando o fallback multimodal/semântico via LLM for acionado (Camada 3 — OCR de páginas escaneadas ou desambiguação semântica profunda em `RESULTADOS_EXAMES`), utilizar exclusivamente modelos válidos da API Google Generative Language: **`gemini-2.5-flash`** (primário) e **`gemini-2.0-flash`** (fallback), com *Structured Outputs* (`response_mime_type="application/json"` e `temperature=0.0`). Nunca usar o nome inexistente `gemini-3.5-flash-lite`.
5. **IDEMPOTÊNCIA, CHECKPOINTING & RATE LIMITING:** Cada arquivo baixado é validado por magic bytes (`%PDF`, `PK\x03\x04`) e hash criptográfico `SHA-256`. O worker assíncrono persiste estado transacional no SQLite WAL a cada documento e aplica *exponential backoff com jitter* para respeitar o portal `eaud.cgu.gov.br`.

---

## 🏗️ 3. Arquitetura Padrão Big Tech / Open-Source Flagship

```mermaid
flowchart TD
    subgraph L1 ["1. Ingestão Oficial e-Aud (17.659+ Relatórios)"]
        API["API REST e-Aud CGU\n(/api/relatorios/pesquisa + /relatorios/download/{id})"]
        PART["Particionador Recursivo de Janelas (1990-2026)\nContorno do limite de 10k + Checkpointing SHA-256"]
        API --> PART
    end

    subgraph L2 ["2. Motor de Transcrição & Decomposição em 6 Níveis"]
        CLIP["Extrator Espacial PyMuPDF (clip=cell_bbox)\n+ lines_strict + pdfplumber Fallback"]
        MD["Transcritor Markdown Forense (markdown_transcriber.py)\nLimpeza de Rodapés + Tabelas GFM In-Place"]
        ER["Entity Resolver Palantir-Style\nVinculação CNPJ <-> Razão Social (Tabela + Prosa + Propagação)"]
        TYP["Classificador Forense: 14 Macro-Tipologias -> 86 Trilhas BR-ACC\n+ Detector de Negação e Defesa (is_negated)"]
        PART --> CLIP --> MD --> ER --> TYP
    end

    subgraph L3 ["3. Auto-Cura (Self-Healing) & Calibração LLM"]
        AUD{"Sanity Auditor\n(Invariantes Forenses)"}
        OCR["OCR Híbrido: Tesseract + Gemini 2.5 Flash Vision\n(Páginas Escaneadas / Tabelas em Imagem)"]
        LLM["Extrator Semântico Gemini 2.5 Flash (JSON Schema)\n(Desambiguação de Achados Complexos)"]
        TYP --> AUD
        AUD -->|"Scan / Tabela em Imagem"| OCR
        AUD -->|"Achado Complexo sem Entidade"| LLM
    end

    subgraph L4 ["4. Armazenamento Portátil & Busca Ultra-Rápida (< 3ms)"]
        DB[("SQLite WAL (cgu_lakehouse.db)\n8 Tabelas + Views Analíticas + FTS5 BM25 + Vetores Float32")]
        PARQ[("Camada Gold Open-Source\nParquet + DuckDB + Corpus Markdown (.md)")]
        BRACC["API FastAPI (/api/v1/forensic/cross-check)\nMatch Quádruplo com as 86 Trilhas do BR-ACC"]
        OCR & LLM & AUD --> DB
        DB --> PARQ
        DB --> BRACC
    end
```

### Decomposição em 6 Níveis + Views Analíticas Prontas para Uso Open-Source
Qualquer pesquisador, auditor ou desenvolvedor que baixar o repositório ou o arquivo `cgu_lakehouse.db` terá acesso imediato a:
1. **`reports` (Nível 1 — Capa & Telemetria de Qualidade):** Metadados oficiais do e-Aud, `file_sha256`, `quality_score` (0–100), `cites_alice`, `has_confirmed_irregularity`, `max_damage_brl` e `full_markdown`.
2. **`report_pages` (Nível 2 — Páginas Auditáveis):** Texto nativo/OCR por página, classificação de seção, contadores de tabelas/imagens e flag precisa de sumário (`is_toc_page`).
3. **`report_sections` (Nível 3 — Capítulos Contínuos & Markdown Limpo):** Seções canônicas (`CAPA`, `SUMARIO`, `INTRODUCAO`, `RESULTADOS_EXAMES`, `MANIFESTACAO`, `CONCLUSAO`, `ANEXOS`) com texto contínuo e **`clean_markdown`** formatado para leitura.
4. **`report_tables` (Nível 4 — Tabelas Estruturadas Fidedignas):** Cabeçalhos e linhas extraídos via recorte espacial (`clip=cell_bbox`), multiplicadores monetários (`R$ mil`, `R$ milhões`), soma/máximo em `R$`, flag `has_cnpj` e renderização em Markdown.
5. **`report_entities` (Nível 5 — Entidades Forenses Resolvidas):** `CNPJ` (14 dígitos validados por Módulo 11), `CNPJ_DIGITO_DIVERGENTE` (preservando a raiz de 8 dígitos quando o auditor da CGU erra o dígito verificador), `cnpj_root` (8 dígitos para capturar Matriz/Filial), `RAZAO_SOCIAL` vinculada ao CNPJ, `CPF_LGPD`, `CONTRATO`, `PREGAO`, `CONVENIO`, `PROCESSO_SEI`, `UASG`, papel processual (`ALVO_ACHADO`, `CITADO_EM_DEFESA`, `AFASTADO_NEGACAO`, `CONTEXTO_GERAL`) e mapeamento direto para as **14 Macro-Tipologias de Fraude** e **86 Trilhas do BR-ACC**.
6. **`fts_search` + `report_embeddings` (Nível 6 — Busca Híbrida Instantânea):**
   * **`fts_search` (SQLite FTS5 BM25):** Busca textual completa insensível a acentos (`unicode61 remove_diacritics 2`) com ranking BM25 e `snippet()` em **menos de 3 milissegundos**.
   * **`report_embeddings` (Float32 Vectors):** Busca semântica combinada ao BM25 via *Reciprocal Rank Fusion (RRF)*.
7. **Views SQL Analíticas Prontas (`v_empresa_fraudes`, `v_relatorios_resumo`, `v_ranking_tipologias`):** Views pré-construídas no SQLite para consultas SQL de 1 linha sobre empresas investigadas, tipos de fraude por órgão/UF e valores de prejuízo.

---

## 🛠️ 4. Fases de Execução Passo a Passo

### Fase 1: Diagnóstico Profundo nos Documentos Reais & Refatoração do Motor de Extração (Padrão Big Tech)
Antes de baixar novos relatórios, aperfeiçoar o motor sobre os PDFs reais já presentes em `data/pdfs/` (incluindo `#1997552`, `#1962418`, `#1992153`, `#1977525`, `#1977515`):

1. **Refatorar `src/cgu_lakehouse/parsers/table_extractor.py` e `pdf_extractor.py`:**
   * Criar `extract_tables_from_page(page, pdfplumber_page=None)` utilizando `page.find_tables(strategy="lines_strict")` (e fallback `strategy="lines"`) mas extraindo o conteúdo de cada célula via `page.get_text("text", clip=cell_bbox)`.
   * Corrigir `detect_unit_multiplier` para tratar `None` em cabeçalhos (`[str(h or "") for h in headers]`) e nunca engolir exceções silenciosamente.
   * Extrair automaticamente entidades (`CNPJ`, `RAZAO_SOCIAL`, `CONTRATO`, `PREGAO`, valores `R$`) de dentro das linhas das tabelas (`source_origin = 'TABLE_CELL'`), associando na mesma linha o CNPJ à coluna de nome da empresa/contratada!
   * Diferenciar `RE_TABLE_CAPTION` (legenda real de tabela na página) de menções cruzadas em prosa (`"conforme Tabela X"`), eliminando falsos positivos de `PHANTOM_TABLE_UNRESOLVED`.
2. **Refatorar `src/cgu_lakehouse/parsers/section_detector.py`:**
   * Corrigir `detect_toc_page` para que linhas iniciadas por `"Índice de Ocupação"`, `"Índice de Preços"`, etc., jamais marquem páginas de exames como `SUMARIO`.
3. **Refatorar `src/cgu_lakehouse/parsers/validators.py` & Criar Resolução de Entidades (`entity_resolver.py`):**
   * Normalizar quebras de linha intraparágrafo antes de aplicar `RE_COMPANY_BY_SUFFIX` e `RE_COMPANY_BY_PREFIX`, capturando nomes multi-linha completos (ex: `"ABC Sondagens e Fundações Ltda"`, `"Inovar Construções e Serviços Ltda"`) sem engolir números de seção (`1.3.2.`, `10.14.`) ou verbos introdutórios (`"Contratos firmados com a empresa"`).
   * Implementar `resolve_and_deduplicate_entities(entities, tables)`:
     * Vincula todo `CNPJ` à sua `RAZAO_SOCIAL` correspondente por coocorrência na mesma linha de tabela ou janela de texto ($\pm 150$ caracteres);
     * Propaga o par `(cnpj, cnpj_root, entity_name, canonical_name)` para todas as ocorrências do relatório;
     * Deduplica entidades idênticas na mesma página, mantendo a ocorrência de maior riqueza contextual (`ALVO_ACHADO` > `CONTEXTO_GERAL`) e maior `monetary_amount_brl`.
4. **Criar o Transcritor de Markdown Forense (`src/cgu_lakehouse/parsers/markdown_transcriber.py`):**
   * Detectar e remover cabeçalhos/rodapés repetitivos do PDF (ex: numeração de página solta, carimbos repetidos em $> 50\%$ das páginas).
   * Unir linhas quebradas dentro do mesmo parágrafo preservando listas, itens numerados e títulos de seção (`#`, `##`, `###`).
   * Renderizar cada tabela extraída da página como tabela Markdown GFM (`| Coluna 1 | Coluna 2 |`) inserida na seção correspondente.
   * Salvar o resultado estruturado para leitura imediata.

### Fase 2: Protocolo de Validação Cruzada Documento vs. Scraper (Benchmark de 10 Relatórios Reais)
1. **Reprocessar os 55 relatórios reais** de `data/pdfs/` com o motor v5.0 refatorado.
2. **Auditoria Forense Profunda em 10 Documentos Reais (`scripts/verify_grounding_benchmark.py`):**
   * Selecionar 10 relatórios reais diversificados (incluindo os complexos `#1997552` com 120 páginas/65 tabelas, `#1962418` com 80 páginas, `#1992153`, `#1977525`, `#1977515` e mais 5 relatórios de áreas distintas).
   * Comparar automaticamente **e por inspeção direta do agente**:
     1. **Fidelidade do Texto & Markdown:** 100% das seções (`INTRODUCAO`, `RESULTADOS_EXAMES`, `MANIFESTACAO`, `CONCLUSAO`) preservadas sem páginas falsamente marcadas como `SUMARIO`.
     2. **Fidelidade das Tabelas:** 0 CNPJs ou valores monetários corrompidos por separação de pontuação; `has_cnpj = 1` em todas as tabelas que contêm CNPJ no PDF original.
     3. **Resolução de Empresas (`CNPJ` $\leftrightarrow$ `Razão Social`):** Taxa de vinculação e *Grounding Match Rate* = **100%** (todo CNPJ extraído existe literalmente no PDF; toda razão social está limpa de prefixos espúrios).
     4. **Tipologias de Fraude & Detector de Negação:** Verificar se cada empresa apontada em `RESULTADOS_EXAMES` recebeu a tipologia correta (`SUPERFATURAMENTO_SOBREPRECO`, `DIRECIONAMENTO_LICITACAO`, `FRAP_FRAUDE_PROPOSTAS`, `INEQUACAO_EXECUCAO_OBRA`, `DESVIO_FINALIDADE_CONVENIOS`, `ALICE_IRREGULARIDADE`, etc.) e se argumentos na seção `MANIFESTACAO` ou frases negadas receberam `CITADO_EM_DEFESA` / `AFASTADO_NEGACAO`.
3. **Gerar o Relatório Oficial de Validação:** `data/RELATORIO_VALIDACAO_BENCHMARK_CGU.md` com métricas antes vs. depois da refatoração v5.0.

### Fase 3: Camada Open-Source Flagship (Views SQL, Exportador Parquet/DuckDB & Corpus Markdown)
Para que o repositório `relatorios-cgu-open-source` possa ser compartilhado publicamente como uma ferramenta de referência mundial:
1. **Views Analíticas Nativas no SQLite (`src/cgu_lakehouse/database/schema.sql`):**
   * `v_company_findings`: Visão consolidada por Empresa (`cnpj`, `cnpj_root`, `canonical_name`, `entity_name`, total de relatórios em que foi citada, total de achados como `ALVO_ACHADO`, lista de tipologias de fraude, trilhas BR-ACC acionadas, órgãos auditados, UFs e soma de valores envolvidos).
   * `v_fraud_typologies_summary`: Agregação por tipologia de fraude, ano, UF e unidade auditada.
   * `v_reports_catalog`: Catálogo executivo com score de qualidade, contagens e status.
2. **Comando CLI de Exportação Lakehouse (`cgu-lakehouse export`):**
   * Exporta as tabelas do SQLite para arquivos **Parquet/JSONL** de alta performance e gera o diretório de relatórios transcritos em **Markdown (`data/markdown_reports/{id}.md`)**, permitindo consultas analíticas instantâneas via **DuckDB** ou **SQLite FTS5**.

### Fase 4: Operação em Escala (Worker Resiliente para o Acervo Completo da CGU)
Com o motor v5.0 calibrado e validado com 0% de alucinação:
1. **Aprimorar o Worker de Ingestão em Lote (`cgu-lakehouse worker`):**
   * Concorrência controlada para download de PDFs com *rate limiting* polido (jitter exponencial e `Retry-After`), verificação de `SHA-256`, detecção automática de multi-formato (`PDF`, `ZIP`, `DOCX`, `METADATA_ONLY`) e *checkpointing* transacional no SQLite WAL.
   * Telemetria em tempo real (velocidade docs/min, score médio de qualidade, taxa de auto-cura, memória utilizada).
   * Capacidade de parar (`Ctrl+C`) e retomar (`resume`) a qualquer instante sem perder 1 único byte ou reprocessar relatórios já `INDEXED`.

### Fase 5: Cruzamento Quádruplo com o BR-ACC (`POST /api/v1/forensic/cross-check`)
1. Executar o script de confrontação empírica entre o `cgu_lakehouse.db` e os fornecedores/contratos do **BR-ACC** utilizando os **4 níveis de Match simultâneos**:
   * **Camada 1 (`MATCH_1_CNPJ_EXACT`):** CNPJ completo (14 dígitos).
   * **Camada 2 (`MATCH_2_CNPJ_ROOT_8`):** Raiz do CNPJ (8 dígitos — captura matriz vs. filial e erros de digitação do auditor salvos como `CNPJ_DIGITO_DIVERGENTE`).
   * **Camada 3 (`MATCH_3_CANONICAL_NAME`):** Razão Social Canônica limpa e resolvida.
   * **Camada 4 (`MATCH_4_REVERSE_FTS_AND_CONTRACT`):** Busca reversa no índice `fts_search` (`reverse_linker.py`) + cruzamento por número de Contrato, Pregão, Convênio ou Processo SEI.

---

## 🧪 5. Critérios de Aceite & Definition of Done (DoD)

| Critério | Meta Obrigatória (Padrão Big Tech) | Como é Verificado |
| :--- | :--- | :--- |
| **1. Zero Corrupção em Tabelas** | 100% dos CNPJs e valores monetários dentro de tabelas extraídos com pontuação íntegra (`clip=cell_bbox`) | `pytest -v` + auditoria das 291+ tabelas em `cgu_lakehouse.db` (`has_cnpj > 0` e valores exatos) |
| **2. Zero Falso Sumário** | 0 páginas de `RESULTADOS_EXAMES` classificadas como `SUMARIO` por conterem `"Índice de ..."` | Auditoria do Relatório `#1977525` (págs. 9 e 11 classificadas como `RESULTADOS_EXAMES`) |
| **3. Resolução CNPJ $\leftrightarrow$ Empresa** | Vinculação automática de `CNPJ` e `RAZAO_SOCIAL` coocorrentes em tabelas e texto, sem prefixos sujos (`1.3.2.`, `2022`) | Verificação em `report_entities` nos 55 relatórios (`CNPJ` com `entity_name` resolvido e `RAZAO_SOCIAL` limpa) |
| **4. Transcrição Markdown Limpa** | Geração de Markdown estruturado com cabeçalhos `#`/`##` e tabelas GFM in-place prontas para leitura humana | Inspeção dos relatórios exportados e endpoint `GET /api/v1/reports/{id}/markdown` |
| **5. Grounding Factual (0% Alucinação)** | 100% das entidades extraídas comprovadamente presentes no documento original | Execução de `scripts/verify_grounding_benchmark.py` gerando `data/RELATORIO_VALIDACAO_BENCHMARK_CGU.md` |
| **6. Busca Instantânea (`< 3ms`)** | Consultas full-text BM25 (`fts_search`), híbridas (RRF) e views analíticas (`v_company_findings`) respondendo em `< 3ms` | Suíte de testes `pytest -v` 100% verde (0 falhas) |
