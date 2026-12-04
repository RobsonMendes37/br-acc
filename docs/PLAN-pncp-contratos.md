# PLAN-pncp-contratos.md
# Plano de Implementação: Carga Massiva de Contratos PNCP (2021-2026) e Reconciliação com Portal da Transparência no Neo4j

- **Projeto:** BR-ACC (Brazilian Anti-Corruption Compass)
- **Documento:** Plano de Engenharia e Execução (Fase 2 - Planning)
- **Tipo de Projeto:** DATA & GRAPH PIPELINE (DuckDB / Python ETL + Neo4j Graph DB)
- **Data:** Outubro de 2026
- **Status:** Planejado / Aguardando Aprovação do Usuário (Socratic Gate)

---

## 1. VISÃO GERAL & OBJETIVO FORENSE

Entre 01 e 06 de Outubro de 2026, foi concluído o download automatizado dos contratos do PNCP (`RobsonTCC/scripts/baixar_contratos_pncp.sh`), acumulando **62 arquivos mensais em JSON (7,6 GB)** em [`RobsonTCC/data/pncp_contratos/`](file:///media/robson/Secundario%20LINUX/Robson%20linux%20Secundario/Arquivos-Linux/Faculdade/TCC/br-acc/RobsonTCC/data/pncp_contratos/), totalizando **3.717.244 contratos**.

Anteriormente, o banco Neo4j continha apenas **5.308 contratos** (amostra de 2021). O objetivo deste plano é:
1. Processar os **3,7M de contratos PNCP** para o formato otimizado TSV (`infra/neo4j/import/contratos.csv`).
2. Subir os novos contratos e conectar os relacionamentos canônicos `(Fornecedor)-[:ASSINOU]->(Contrato)` e `(Contrato)-[:GERADO_POR]->(Edital)`.
3. Executar o pipeline de **Resolução de Entidades e Reconciliação** com o Portal da Transparência (`etl_transparencia_neo4j.py` + `carregar_transparencia_neo4j.py`):
   - **Enriquecimento Inplace:** Contratos federais coincidentes recebem metadados adicionais da CGU (`orgao_superior`, `data_publicacao_dou`, `situacao`, `qtd_aditivos`, `fonte: 'PNCP+TRANSPARENCIA'`).
   - **Inserção Inédita:** Contratos exclusivos do Portal da Transparência são inseridos com `fonte: 'TRANSPARENCIA'`.
4. Sincronizar arestas de sanções ativas (`CEIS`, `CNEP`, `CEPIM`, `Leniência`).

---

## 2. ANÁLISE COMPARATIVA DE CAMPOS & RESOLUÇÃO DE ENTIDADES

### 2.1. Por que há muito mais contratos no PNCP do que no Portal da Transparência?
1. **Esfera Federativa (Federal vs. Nacional):**
   - **Portal da Transparência (CGU):** Cobre exclusivamente o **Poder Executivo Federal** (Ministérios, Autarquias, Fundações Federais). Não contempla governos estaduais (26 Estados + DF), nenhum dos 5.570 Municípios, nem Judiciário e Legislativo.
   - **PNCP (Lei 14.133/2021, Art. 174):** É o portal central obrigatório para **toda a Federação** (União, Estados, DF e todos os 5.570 Municípios, em todos os três Poderes). Mais de 90% das compras públicas ocorrem nas esferas estadual e municipal.
2. **Instrumentos Coletados:**
   - O Portal da Transparência extrai instrumentos formais de Termo de Contrato do SIASG/Compras.gov.br (~144 mil compras higienizadas de 46 meses).
   - O PNCP inclui contratos, compras diretas, dispensas/inexigibilidades formalizadas e atas de compras de múltiplos sistemas de compras públicos do país inteiro.

### 2.2. Dicionário Comparativo e Critério de Prevalência (Mais Completo)

| Campo / Atributo | PNCP (API v1) | Portal da Transparência (CGU) | Prevalência / Resolução |
|---|---|---|---|
| **ID do Contrato** | `numeroControlePNCP` (Padrão nacional único) | `TRANSP-CTR-<ug>-<num>` | **PNCP é o ID canônico principal** |
| **Vínculo com Edital** | `numeroControlePncpCompra` (Chave exata do `:Edital`) | `TRANSP-ED-<ug_licitacao>-<num>` | **PNCP é o vínculo padrão** |
| **Fornecedor** | `niFornecedor` (CNPJ/CPF normalizado de 14/11 dígitos) | `Código Contratado` (CNPJ/CPF) | **Unificado pelo CNPJ/CPF normalizado** |
| **Razão Social** | `nomeRazaoSocialFornecedor` | `Nome Contratado` | **PNCP como base; Transparência como fallback** |
| **Valores** | `valorInicial`, `valorGlobal`, `valorParcela`, `valorAcumulado` | `Valor Inicial Compra`, `Valor Final Compra` | **PNCP é mais rico em parcelas** |
| **Datas** | `dataAssinatura`, `dataVigenciaInicio`, `dataVigenciaFim`, `dataPublicacaoPncp` | `Data Assinatura`, `Data Início`, `Data Fim`, `Data Publicação DOU` | **PNCP fornece vigências; Transparência acrescenta `data_publicacao_dou`** |
| **Órgão Superior** | *Ausente* (apenas razão social do órgão) | `Código Órgão Superior`, `Nome Órgão Superior` | **Portal da Transparência (Enriquece o nó)** |
| **Geografia** | `municipioNome`, `ufSigla`, `codigoIbge` | *Ausente ou disperso* (apenas UG) | **PNCP (Muito mais completo)** |
| **Aditivos** | *Disperso* | `qtd_aditivos` (agregado de `TermoAditivo.csv`) | **Portal da Transparência (Enriquece o nó)** |
| **Situação Contratual** | *Disperso* | `Situação Contrato` (ex: Em Execução, Concluído) | **Portal da Transparência (Enriquece o nó)** |

---

## 3. ARQUITETURA DE DADOS E FLUXO DE EXECUÇÃO

```mermaid
graph TD
    A[62 JSONs PNCP Contratos<br/>7.6 GB / 3.7M registros] -->|etl_neo4j_csv.py| B[infra/neo4j/import/contratos.csv<br/>infra/neo4j/import/fornecedores.csv]
    B -->|LOAD CSV em lotes de 5000| C[(Neo4j Graph Database<br/>:Contrato, :Fornecedor, :Edital)]
    
    D[46 Meses Transparência Raw<br/>Compras.csv + Aditivos] -->|etl_transparencia_neo4j.py DuckDB| E{Cruzamento com Neo4j<br/>CNPJ + Data + Valor}
    
    E -->|Matches| F[transparencia_enriquecer.csv<br/>Adiciona UG, DOU, Aditivos]
    E -->|Inéditos| G[transparencia_novos_contratos.csv<br/>Novos nós federais]
    
    F -->|carregar_transparencia_neo4j.py| C
    G -->|carregar_transparencia_neo4j.py| C
```

---

## 4. TAREFAS DE IMPLEMENTAÇÃO E SEQUÊNCIA CRÍTICA

### Tarefa 1: Inicialização do Serviço de Banco de Dados
- **Agente Responsável:** `database-architect` / `devops-engineer`
- **Ação:** Subir contêiner `bracc-neo4j` via `docker compose up neo4j -d` e testar liveness via `cypher-shell`.
- **Validação:** Retorno `"READY"` na query `RETURN 'READY' AS status;`.

### Tarefa 2: Geração do Staging TSV dos 3,7M Contratos PNCP
- **Agente Responsável:** `backend-specialist`
- **Ação:** Executar `etl_neo4j_csv.py` ajustado para stream/leitura eficiente dos 62 arquivos JSON, sanitizando quebras de linha e gerando `infra/neo4j/import/contratos.csv` e `infra/neo4j/import/fornecedores.csv`.
- **Validação:** Contagem de linhas em `contratos.csv` compatível com os ~3,7M registros.

### Tarefa 3: Carga Massiva Transacional no Neo4j
- **Agente Responsável:** `database-architect`
- **Ação:** Executar Cypher otimizado com `LOAD CSV ... IN TRANSACTIONS OF 5000 ROWS`:
  1. Criação/confirmação de restrições (`c.id UNIQUE`, `f.cnpj UNIQUE`).
  2. Ingestão de `fornecedores.csv` via `MERGE (f:Fornecedor {cnpj: row.cnpj_fornecedor})`.
  3. Ingestão de `contratos.csv` via `MERGE (c:Contrato {id: row.id_contrato})` e criação de arestas `[:ASSINOU]` e `[:GERADO_POR]`.
- **Validação:** Query `MATCH (c:Contrato) RETURN count(c);` indicando ~3,7M nós.

### Tarefa 4: Reconciliação DuckDB e Enriquecimento Transparência
- **Agente Responsável:** `backend-specialist`
- **Ação:** Executar `etl_transparencia_neo4j.py` para cruzar as compras federais contra os contratos PNCP ativos no Neo4j, gerando `transparencia_enriquecer.csv` e `transparencia_novos_contratos.csv`.
- **Validação:** Arquivos gerados em `infra/neo4j/import/` sem erros de chave.

### Tarefa 5: Carga e Sincronização do Portal da Transparência no Neo4j
- **Agente Responsável:** `database-architect`
- **Ação:** Executar `carregar_transparencia_neo4j.py` aplicando os enriquecimentos nos contratos existentes e inserindo contratos federais inéditos, além de sincronizar arestas com `Sancao_CNEP`, `Sancao_CEPIM` e `Acordo_Leniencia`.
- **Validação:** Métrica final exibindo o número de contratos enriquecidos (`fonte: 'PNCP+TRANSPARENCIA'`) e novos (`fonte: 'TRANSPARENCIA'`).

---

## 5. CHECKLIST DE VERIFICAÇÃO FORENSE (PHASE X)

- [ ] Contêiner Neo4j ativo e estável com APOC habilitado.
- [ ] Arquivo `infra/neo4j/import/contratos.csv` gerado e sanitizado sem caracteres ilegais.
- [ ] Nós de `:Contrato` expandidos de 5.308 para ~3,7 milhões.
- [ ] Zero contratos duplicados no grafo (garantido por restrição de unicidade no ID).
- [ ] Contratos coincidentes da Transparência enriquecidos com `orgao_superior`, `data_publicacao_dou`, `qtd_aditivos`.
- [ ] Relações `(Fornecedor)-[:ASSINOU]->(Contrato)` e `(Contrato)-[:GERADO_POR]->(Edital)` íntegras.
- [ ] Testes de integridade das tipologias de anomalias rodando com os novos dados.

---

## 6. PRÓXIMOS PASSOS

1. Responder às perguntas do **Socratic Gate** (abaixo).
2. Confirmar a autorização para iniciar a execução da carga.
3. Executar o pipeline faseado informando métricas de progresso em tempo real.
