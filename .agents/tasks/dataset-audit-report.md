# Relatório de Auditoria dos Datasets - br-acc

**Gerado em:** audit_all_datasets.py

---

## 📊 Sumário Executivo

- **Total de arquivos analisados:** 118
- **Tamanho total:** 5840.60 MB
- **CSVs:** 107 arquivos, 612,965 linhas
- **JSONs:** 11 arquivos, 84,586 registros
- **Issues encontrados:** 162

## 📁 Análise por Fonte

### 2008.CSV

🟢 **data/senado/2008.csv**

- Tipo: CSV
- Tamanho: 0.42 MB
- Linhas: 2,450
- Colunas: 2
- Headers: `ULTIMA ATUALIZACAO, 04/03/2021 02:00`

### 2009.CSV

🔴 **data/senado/2009.csv**

- Tipo: CSV
- Tamanho: 3.21 MB
- Linhas: 10,000
- Colunas: 2
- Headers: `ULTIMA ATUALIZACAO, 04/03/2021 02:00`

**⚠️ Issues:**
  - Análise limitada a 10000 linhas (arquivo maior)

### 2010.CSV

🔴 **data/senado/2010.csv**

- Tipo: CSV
- Tamanho: 3.60 MB
- Linhas: 10,000
- Colunas: 2
- Headers: `ULTIMA ATUALIZACAO, 04/03/2021 02:00`

**⚠️ Issues:**
  - Análise limitada a 10000 linhas (arquivo maior)

### 2011.CSV

🔴 **data/senado/2011.csv**

- Tipo: CSV
- Tamanho: 5.32 MB
- Linhas: 10,000
- Colunas: 2
- Headers: `ULTIMA ATUALIZACAO, 04/03/2021 02:00`

**⚠️ Issues:**
  - Análise limitada a 10000 linhas (arquivo maior)

### 2012.CSV

🔴 **data/senado/2012.csv**

- Tipo: CSV
- Tamanho: 6.43 MB
- Linhas: 10,000
- Colunas: 2
- Headers: `ULTIMA ATUALIZACAO, 04/03/2021 02:00`

**⚠️ Issues:**
  - Análise limitada a 10000 linhas (arquivo maior)

### 2013.CSV

🔴 **data/senado/2013.csv**

- Tipo: CSV
- Tamanho: 7.47 MB
- Linhas: 10,000
- Colunas: 2
- Headers: `ULTIMA ATUALIZACAO, 04/03/2021 02:01`

**⚠️ Issues:**
  - Análise limitada a 10000 linhas (arquivo maior)

### 2014.CSV

🔴 **data/senado/2014.csv**

- Tipo: CSV
- Tamanho: 5.98 MB
- Linhas: 10,000
- Colunas: 2
- Headers: `ULTIMA ATUALIZACAO, 04/03/2021 02:01`

**⚠️ Issues:**
  - Análise limitada a 10000 linhas (arquivo maior)

### 2015.CSV

🔴 **data/senado/2015.csv**

- Tipo: CSV
- Tamanho: 7.12 MB
- Linhas: 10,000
- Colunas: 2
- Headers: `ULTIMA ATUALIZACAO, 04/03/2021 02:01`

**⚠️ Issues:**
  - Análise limitada a 10000 linhas (arquivo maior)

### 2016.CSV

🔴 **data/senado/2016.csv**

- Tipo: CSV
- Tamanho: 7.26 MB
- Linhas: 10,000
- Colunas: 2
- Headers: `ULTIMA ATUALIZACAO, 04/03/2021 02:02`

**⚠️ Issues:**
  - Análise limitada a 10000 linhas (arquivo maior)

### 2017.CSV

🔴 **data/senado/2017.csv**

- Tipo: CSV
- Tamanho: 7.26 MB
- Linhas: 10,000
- Colunas: 2
- Headers: `ULTIMA ATUALIZACAO, 04/03/2021 02:04`

**⚠️ Issues:**
  - Análise limitada a 10000 linhas (arquivo maior)

### 2018.CSV

🔴 **data/senado/2018.csv**

- Tipo: CSV
- Tamanho: 6.63 MB
- Linhas: 10,000
- Colunas: 2
- Headers: `ULTIMA ATUALIZACAO, 04/03/2021 02:05`

**⚠️ Issues:**
  - Análise limitada a 10000 linhas (arquivo maior)

### 2019.CSV

🔴 **data/senado/2019.csv**

- Tipo: CSV
- Tamanho: 5.62 MB
- Linhas: 10,000
- Colunas: 2
- Headers: `ULTIMA ATUALIZACAO, 04/03/2021 02:06`

**⚠️ Issues:**
  - Análise limitada a 10000 linhas (arquivo maior)

### 2020.CSV

🔴 **data/senado/2020.csv**

- Tipo: CSV
- Tamanho: 3.48 MB
- Linhas: 10,000
- Colunas: 2
- Headers: `ULTIMA ATUALIZACAO, 04/03/2021 02:07`

**⚠️ Issues:**
  - Análise limitada a 10000 linhas (arquivo maior)

### 2021.CSV

🟢 **data/senado/2021.csv**

- Tipo: CSV
- Tamanho: 0.29 MB
- Linhas: 1,099
- Colunas: 2
- Headers: `ULTIMA ATUALIZACAO, 04/03/2021 02:08`

### ANO-2025.CSV

🔴 **data/camara/Ano-2025.csv**

- Tipo: CSV
- Tamanho: 70.68 MB
- Linhas: 10,000
- Colunas: 32
- Headers: `﻿"txNomeParlamentar", cpf, ideCadastro, nuCarteiraParlamentar, nuLegislatura... (+27)`

**⚠️ Issues:**
  - Análise limitada a 10000 linhas (arquivo maior)
  - Coluna 'txtDescricaoEspecificacao': 63.3% de valores vazios
  - Coluna 'txtCNPJCPF': CPFs inválidos detectados (ex: 085.324.290/0013-1)
  - Coluna 'txtPassageiro': 82.0% de valores vazios
  - Coluna 'txtTrecho': 82.1% de valores vazios
  - Coluna 'numRessarcimento': 77.8% de valores vazios
  - Coluna 'datPagamentoRestituicao': 100.0% de valores vazios
  - Coluna 'vlrRestituicao': 100.0% de valores vazios

### CEAF.CSV

🔴 **data/ceaf/ceaf.csv**

- Tipo: CSV
- Tamanho: 0.35 MB
- Linhas: 4,066
- Colunas: 7
- Headers: `cpf, nome, cargo_efetivo, tipo_punicao, data_publicacao... (+2)`

**⚠️ Issues:**
  - Coluna 'cpf': CPFs inválidos detectados (ex: ***.639.951-**)
  - Coluna 'uf': 86.4% de valores vazios

### CEIS.CSV

🔴 **data/sanctions/ceis.csv**

- Tipo: CSV
- Tamanho: 22.66 MB
- Linhas: 10,000
- Colunas: 6
- Headers: `cpf_cnpj, nome, tipo_sancao, data_inicio, data_fim... (+1)`

**⚠️ Issues:**
  - Análise limitada a 10000 linhas (arquivo maior)
  - Coluna 'cpf_cnpj': CNPJs inválidos detectados (ex: 01070733075)

### CNEP.CSV

🔴 **data/sanctions/cnep.csv**

- Tipo: CSV
- Tamanho: 0.82 MB
- Linhas: 1,619
- Colunas: 6
- Headers: `cpf_cnpj, nome, tipo_sancao, data_inicio, data_fim... (+1)`

**⚠️ Issues:**
  - Coluna 'cpf_cnpj': CPFs inválidos detectados (ex: 09474700000192)
  - Coluna 'data_fim': 97.4% de valores vazios

### CONTRATO.CSV

🔴 **data/mides/contrato.csv**

- Tipo: CSV
- Tamanho: 408.82 MB
- Linhas: 10,000
- Colunas: 12
- Headers: `contrato_id, numero_contrato, licitacao_id, numero_processo, cod_ibge... (+7)`

**⚠️ Issues:**
  - Análise limitada a 10000 linhas (arquivo maior)
  - Coluna 'municipio': 100.0% de valores vazios
  - Coluna 'cnpj_fornecedor': 100.0% de valores vazios

### CONTRATOS.CSV

🔴 **data/transparencia/contratos.csv**

- Tipo: CSV
- Tamanho: 12.06 MB
- Linhas: 10,000
- Colunas: 6
- Headers: `cnpj_contratada, razao_social, objeto, valor, orgao_contratante... (+1)`

**⚠️ Issues:**
  - Análise limitada a 10000 linhas (arquivo maior)
  - Coluna 'cnpj_contratada': CNPJs inválidos detectados (ex: -11)

### CPGF_202501.CSV

🔴 **data/cpgf/cpgf_202501.csv**

- Tipo: CSV
- Tamanho: 2.83 MB
- Linhas: 10,000
- Colunas: 15
- Headers: `CÓDIGO ÓRGÃO SUPERIOR, NOME ÓRGÃO SUPERIOR, CÓDIGO ÓRGÃO, NOME ÓRGÃO, CÓDIGO UNIDADE GESTORA... (+10)`

**⚠️ Issues:**
  - Análise limitada a 10000 linhas (arquivo maior)
  - Coluna 'CPF PORTADOR': CPFs inválidos detectados (ex: ***.725.752-**)
  - Coluna 'CNPJ OU CPF FAVORECIDO': CPFs inválidos detectados (ex: 33311039000189)

### CPGF_202502.CSV

🔴 **data/cpgf/cpgf_202502.csv**

- Tipo: CSV
- Tamanho: 0.56 MB
- Linhas: 2,069
- Colunas: 15
- Headers: `CÓDIGO ÓRGÃO SUPERIOR, NOME ÓRGÃO SUPERIOR, CÓDIGO ÓRGÃO, NOME ÓRGÃO, CÓDIGO UNIDADE GESTORA... (+10)`

**⚠️ Issues:**
  - Coluna 'CPF PORTADOR': CPFs inválidos detectados (ex: ***.562.861-**)
  - Coluna 'CNPJ OU CPF FAVORECIDO': CNPJs inválidos detectados (ex: -2)
  - Coluna 'CNPJ OU CPF FAVORECIDO': CPFs inválidos detectados (ex: 19702338000113)

### CPGF_202503.CSV

🔴 **data/cpgf/cpgf_202503.csv**

- Tipo: CSV
- Tamanho: 2.40 MB
- Linhas: 8,915
- Colunas: 15
- Headers: `CÓDIGO ÓRGÃO SUPERIOR, NOME ÓRGÃO SUPERIOR, CÓDIGO ÓRGÃO, NOME ÓRGÃO, CÓDIGO UNIDADE GESTORA... (+10)`

**⚠️ Issues:**
  - Coluna 'CPF PORTADOR': CPFs inválidos detectados (ex: ***.562.861-**)
  - Coluna 'CNPJ OU CPF FAVORECIDO': CNPJs inválidos detectados (ex: 52918424668)
  - Coluna 'CNPJ OU CPF FAVORECIDO': CPFs inválidos detectados (ex: 39875872000139)

### CPGF_202504.CSV

🔴 **data/cpgf/cpgf_202504.csv**

- Tipo: CSV
- Tamanho: 3.12 MB
- Linhas: 10,000
- Colunas: 15
- Headers: `CÓDIGO ÓRGÃO SUPERIOR, NOME ÓRGÃO SUPERIOR, CÓDIGO ÓRGÃO, NOME ÓRGÃO, CÓDIGO UNIDADE GESTORA... (+10)`

**⚠️ Issues:**
  - Análise limitada a 10000 linhas (arquivo maior)
  - Coluna 'CPF PORTADOR': CPFs inválidos detectados (ex: ***.903.253-**)
  - Coluna 'CNPJ OU CPF FAVORECIDO': CPFs inválidos detectados (ex: 04565289000902)

### CPGF_202505.CSV

🔴 **data/cpgf/cpgf_202505.csv**

- Tipo: CSV
- Tamanho: 3.27 MB
- Linhas: 10,000
- Colunas: 15
- Headers: `CÓDIGO ÓRGÃO SUPERIOR, NOME ÓRGÃO SUPERIOR, CÓDIGO ÓRGÃO, NOME ÓRGÃO, CÓDIGO UNIDADE GESTORA... (+10)`

**⚠️ Issues:**
  - Análise limitada a 10000 linhas (arquivo maior)
  - Coluna 'CPF PORTADOR': CPFs inválidos detectados (ex: ***.562.861-**)
  - Coluna 'CNPJ OU CPF FAVORECIDO': CPFs inválidos detectados (ex: 13121476000122)

### CPGF_202506.CSV

🔴 **data/cpgf/cpgf_202506.csv**

- Tipo: CSV
- Tamanho: 3.54 MB
- Linhas: 10,000
- Colunas: 15
- Headers: `CÓDIGO ÓRGÃO SUPERIOR, NOME ÓRGÃO SUPERIOR, CÓDIGO ÓRGÃO, NOME ÓRGÃO, CÓDIGO UNIDADE GESTORA... (+10)`

**⚠️ Issues:**
  - Análise limitada a 10000 linhas (arquivo maior)
  - Coluna 'CPF PORTADOR': CPFs inválidos detectados (ex: ***.945.361-**)
  - Coluna 'CNPJ OU CPF FAVORECIDO': CNPJs inválidos detectados (ex: -2)
  - Coluna 'CNPJ OU CPF FAVORECIDO': CPFs inválidos detectados (ex: -2)

### CPGF_202507.CSV

🔴 **data/cpgf/cpgf_202507.csv**

- Tipo: CSV
- Tamanho: 3.45 MB
- Linhas: 10,000
- Colunas: 15
- Headers: `CÓDIGO ÓRGÃO SUPERIOR, NOME ÓRGÃO SUPERIOR, CÓDIGO ÓRGÃO, NOME ÓRGÃO, CÓDIGO UNIDADE GESTORA... (+10)`

**⚠️ Issues:**
  - Análise limitada a 10000 linhas (arquivo maior)
  - Coluna 'CPF PORTADOR': CPFs inválidos detectados (ex: ***.384.652-**)
  - Coluna 'CNPJ OU CPF FAVORECIDO': CNPJs inválidos detectados (ex: -2)
  - Coluna 'CNPJ OU CPF FAVORECIDO': CPFs inválidos detectados (ex: 09289518000161)

### CPGF_202508.CSV

🔴 **data/cpgf/cpgf_202508.csv**

- Tipo: CSV
- Tamanho: 3.90 MB
- Linhas: 10,000
- Colunas: 15
- Headers: `CÓDIGO ÓRGÃO SUPERIOR, NOME ÓRGÃO SUPERIOR, CÓDIGO ÓRGÃO, NOME ÓRGÃO, CÓDIGO UNIDADE GESTORA... (+10)`

**⚠️ Issues:**
  - Análise limitada a 10000 linhas (arquivo maior)
  - Coluna 'CPF PORTADOR': CPFs inválidos detectados (ex: ***.903.253-**)
  - Coluna 'CNPJ OU CPF FAVORECIDO': CPFs inválidos detectados (ex: 12762766000192)

### CPGF_202509.CSV

🔴 **data/cpgf/cpgf_202509.csv**

- Tipo: CSV
- Tamanho: 3.81 MB
- Linhas: 10,000
- Colunas: 15
- Headers: `CÓDIGO ÓRGÃO SUPERIOR, NOME ÓRGÃO SUPERIOR, CÓDIGO ÓRGÃO, NOME ÓRGÃO, CÓDIGO UNIDADE GESTORA... (+10)`

**⚠️ Issues:**
  - Análise limitada a 10000 linhas (arquivo maior)
  - Coluna 'CPF PORTADOR': CPFs inválidos detectados (ex: ***.562.861-**)
  - Coluna 'CNPJ OU CPF FAVORECIDO': CPFs inválidos detectados (ex: 38079349000133)

### CPGF_202510.CSV

🔴 **data/cpgf/cpgf_202510.csv**

- Tipo: CSV
- Tamanho: 4.36 MB
- Linhas: 10,000
- Colunas: 15
- Headers: `CÓDIGO ÓRGÃO SUPERIOR, NOME ÓRGÃO SUPERIOR, CÓDIGO ÓRGÃO, NOME ÓRGÃO, CÓDIGO UNIDADE GESTORA... (+10)`

**⚠️ Issues:**
  - Análise limitada a 10000 linhas (arquivo maior)
  - Coluna 'CPF PORTADOR': CPFs inválidos detectados (ex: ***.562.861-**)
  - Coluna 'CNPJ OU CPF FAVORECIDO': CPFs inválidos detectados (ex: 26015434000159)

### CPGF_202512.CSV

🔴 **data/cpgf/cpgf_202512.csv**

- Tipo: CSV
- Tamanho: 5.61 MB
- Linhas: 10,000
- Colunas: 15
- Headers: `CÓDIGO ÓRGÃO SUPERIOR, NOME ÓRGÃO SUPERIOR, CÓDIGO ÓRGÃO, NOME ÓRGÃO, CÓDIGO UNIDADE GESTORA... (+10)`

**⚠️ Issues:**
  - Análise limitada a 10000 linhas (arquivo maior)
  - Coluna 'CPF PORTADOR': CPFs inválidos detectados (ex: ***.562.861-**)
  - Coluna 'CNPJ OU CPF FAVORECIDO': CPFs inválidos detectados (ex: 06162854000150)

### EMENDAS.CSV

🔴 **data/transparencia/emendas.csv**

- Tipo: CSV
- Tamanho: 27.07 MB
- Linhas: 10,000
- Colunas: 4
- Headers: `nome_autor, codigo_autor, objeto, valor`

**⚠️ Issues:**
  - Análise limitada a 10000 linhas (arquivo maior)

### ITEM.CSV

🔴 **data/mides/item.csv**

- Tipo: CSV
- Tamanho: 4209.04 MB
- Linhas: 10,000
- Colunas: 9
- Headers: `contrato_id, licitacao_id, id_item, numero_item, descricao... (+4)`

**⚠️ Issues:**
  - Análise limitada a 10000 linhas (arquivo maior)
  - Coluna 'quantidade': 56.7% de valores vazios
  - Coluna 'valor_unitario': 50.0% de valores vazios

### LENIENCIA.CSV

🔴 **data/leniency/leniencia.csv**

- Tipo: CSV
- Tamanho: 0.02 MB
- Linhas: 146
- Colunas: 7
- Headers: `cnpj, razao_social, data_inicio, data_fim, situacao... (+2)`

**⚠️ Issues:**
  - Coluna 'cnpj': CNPJs inválidos detectados (ex: EXBILFINGER)

### LICITACAO.CSV

🔴 **data/mides/licitacao.csv**

- Tipo: CSV
- Tamanho: 436.28 MB
- Linhas: 10,000
- Colunas: 14
- Headers: `licitacao_id, id_licitacao, numero_processo, cod_ibge, municipio... (+9)`

**⚠️ Issues:**
  - Análise limitada a 10000 linhas (arquivo maior)
  - Coluna 'municipio': 100.0% de valores vazios
  - Coluna 'cnpj_vencedor': 100.0% de valores vazios

### PNCP_202108.JSON

🟢 **data/pncp/pncp_202108.json**

- Tipo: JSON
- Tamanho: 1.12 MB
- Estrutura: array
- Registros: 496
- Chaves: `srp, orgaoEntidade, anoCompra, sequencialCompra, dataInclusao... (+30)`

### PNCP_202109.JSON

🟢 **data/pncp_contratos/pncp_202109.json**

- Tipo: JSON
- Tamanho: 0.48 MB
- Estrutura: array
- Registros: 281
- Chaves: `numeroControlePncpAta, codigoPaisFornecedor, numeroControlePncpCompra, receita, numeroParcelas... (+36)`

🟢 **data/pncp/pncp_202109.json**

- Tipo: JSON
- Tamanho: 2.42 MB
- Estrutura: array
- Registros: 1,115
- Chaves: `informacaoComplementar, processo, objetoCompra, linkSistemaOrigem, justificativaPresencial... (+30)`

### PNCP_202110.JSON

🟢 **data/pncp_contratos/pncp_202110.json**

- Tipo: JSON
- Tamanho: 1.83 MB
- Estrutura: array
- Registros: 1,071
- Chaves: `numeroControlePncpCompra, numeroControlePncpAta, codigoPaisFornecedor, valorGlobal, valorAcumulado... (+36)`

🟢 **data/pncp/pncp_202110.json**

- Tipo: JSON
- Tamanho: 3.36 MB
- Estrutura: array
- Registros: 1,560
- Chaves: `modalidadeId, srp, orgaoEntidade, anoCompra, sequencialCompra... (+30)`

### PNCP_202111.JSON

🟢 **data/pncp_contratos/pncp_202111.json**

- Tipo: JSON
- Tamanho: 2.72 MB
- Estrutura: array
- Registros: 1,563
- Chaves: `numeroControlePncpCompra, numeroControlePncpAta, codigoPaisFornecedor, anoContrato, tipoContrato... (+36)`

🟢 **data/pncp/pncp_202111.json**

- Tipo: JSON
- Tamanho: 5.23 MB
- Estrutura: array
- Registros: 2,436
- Chaves: `modalidadeId, srp, orgaoEntidade, anoCompra, sequencialCompra... (+30)`

### PNCP_202112.JSON

🟢 **data/pncp_contratos/pncp_202112.json**

- Tipo: JSON
- Tamanho: 4.14 MB
- Estrutura: array
- Registros: 2,393
- Chaves: `numeroControlePncpCompra, numeroControlePncpAta, codigoPaisFornecedor, informacaoComplementar, processo... (+36)`

🟢 **data/pncp/pncp_202112.json**

- Tipo: JSON
- Tamanho: 3.48 MB
- Estrutura: array
- Registros: 1,629
- Chaves: `srp, orgaoEntidade, anoCompra, sequencialCompra, dataInclusao... (+30)`

### PNCP_202501.JSON

🟢 **data/pncp/pncp_202501.json**

- Tipo: JSON
- Tamanho: 130.06 MB
- Estrutura: array
- Registros: 69,370
- Chaves: `dataAtualizacao, orgaoEntidade, anoCompra, sequencialCompra, numeroCompra... (+29)`

### PNCP_202502.JSON

🟢 **data/pncp/pncp_202502.json**

- Tipo: JSON
- Tamanho: 5.00 MB
- Estrutura: array
- Registros: 2,672
- Chaves: `numeroControlePNCP, dataAtualizacao, orgaoEntidade, anoCompra, sequencialCompra... (+29)`

### RAW

🔴 **data/transparencia/raw/emendas-parlamentares_2021_extracted/EmendasParlamentares_PorFavorecido.csv**

- Tipo: CSV
- Tamanho: 170.63 MB
- Linhas: 10,000
- Colunas: 13
- Headers: `Código da Emenda, Código do Autor da Emenda, Nome do Autor da Emenda, Número da emenda, Tipo de Emenda... (+8)`

**⚠️ Issues:**
  - Análise limitada a 10000 linhas (arquivo maior)

🔴 **data/transparencia/raw/emendas-parlamentares_2021_extracted/EmendasParlamentares.csv**

- Tipo: CSV
- Tamanho: 44.90 MB
- Linhas: 10,000
- Colunas: 28
- Headers: `Código da Emenda, Ano da Emenda, Tipo de Emenda, Código do Autor da Emenda, Nome do Autor da Emenda... (+23)`

**⚠️ Issues:**
  - Análise limitada a 10000 linhas (arquivo maior)

🔴 **data/transparencia/raw/emendas-parlamentares_2021_extracted/EmendasParlamentares_Convenios.csv**

- Tipo: CSV
- Tamanho: 24.32 MB
- Linhas: 10,000
- Colunas: 12
- Headers: `Código da Emenda, Código Função, Nome Função, Código Subfunção, Nome Subfunção... (+7)`

**⚠️ Issues:**
  - Análise limitada a 10000 linhas (arquivo maior)

🔴 **data/transparencia/raw/compras_202107_extracted/202107_Apostilamento.csv**

- Tipo: CSV
- Tamanho: 0.00 MB
- Linhas: 0
- Colunas: 0

**⚠️ Issues:**
  - Arquivo vazio

🔴 **data/transparencia/raw/compras_202107_extracted/202107_Compras.csv**

- Tipo: CSV
- Tamanho: 1.56 MB
- Linhas: 2,700
- Colunas: 24
- Headers: `Número do Contrato, Objeto, Fundamento Legal, Modalidade Compra, Situação Contrato... (+19)`

**⚠️ Issues:**
  - Coluna 'Fundamento Legal': 98.0% de valores vazios

🟢 **data/transparencia/raw/compras_202107_extracted/202107_TermoAditivo.csv**

- Tipo: CSV
- Tamanho: 1.35 MB
- Linhas: 3,695
- Colunas: 10
- Headers: `Número Contrato, Código Órgão Superior, Nome Órgão Superior, Código Órgão, Nome Órgão... (+5)`

🔴 **data/transparencia/raw/compras_202107_extracted/202107_ItemCompra.csv**

- Tipo: CSV
- Tamanho: 3.74 MB
- Linhas: 10,000
- Colunas: 10
- Headers: `Código Órgão, Nome Órgão, Código UG, Nome UG, Número Contrato... (+5)`

**⚠️ Issues:**
  - Análise limitada a 10000 linhas (arquivo maior)

🔴 **data/transparencia/raw/compras_202111_extracted/202111_ItemCompra.csv**

- Tipo: CSV
- Tamanho: 4.26 MB
- Linhas: 10,000
- Colunas: 10
- Headers: `Código Órgão, Nome Órgão, Código UG, Nome UG, Número Contrato... (+5)`

**⚠️ Issues:**
  - Análise limitada a 10000 linhas (arquivo maior)

🔴 **data/transparencia/raw/compras_202111_extracted/202111_Compras.csv**

- Tipo: CSV
- Tamanho: 1.92 MB
- Linhas: 3,302
- Colunas: 24
- Headers: `Número do Contrato, Objeto, Fundamento Legal, Modalidade Compra, Situação Contrato... (+19)`

**⚠️ Issues:**
  - Coluna 'Fundamento Legal': 98.5% de valores vazios

🔴 **data/transparencia/raw/compras_202111_extracted/202111_Apostilamento.csv**

- Tipo: CSV
- Tamanho: 0.00 MB
- Linhas: 0
- Colunas: 0

**⚠️ Issues:**
  - Arquivo vazio

🟢 **data/transparencia/raw/compras_202111_extracted/202111_TermoAditivo.csv**

- Tipo: CSV
- Tamanho: 1.40 MB
- Linhas: 3,666
- Colunas: 10
- Headers: `Número Contrato, Código Órgão Superior, Nome Órgão Superior, Código Órgão, Nome Órgão... (+5)`

🔴 **data/transparencia/raw/compras_202501_extracted/202501_Compras.csv**

- Tipo: CSV
- Tamanho: 2.25 MB
- Linhas: 4,087
- Colunas: 24
- Headers: `Número do Contrato, Objeto, Fundamento Legal, Modalidade Compra, Situação Contrato... (+19)`

**⚠️ Issues:**
  - Coluna 'Fundamento Legal': 100.0% de valores vazios
  - Coluna 'Código UG Licitação': 82.7% de valores vazios
  - Coluna 'Nome UG Licitação': 82.7% de valores vazios
  - Coluna 'Código Modalidade Compra Licitação': 82.7% de valores vazios
  - Coluna 'Modalidade Compra Licitação': 82.7% de valores vazios

🔴 **data/transparencia/raw/compras_202501_extracted/202501_Apostilamento.csv**

- Tipo: CSV
- Tamanho: 0.00 MB
- Linhas: 0
- Colunas: 0

**⚠️ Issues:**
  - Arquivo vazio

🔴 **data/transparencia/raw/compras_202501_extracted/202501_ItemCompra.csv**

- Tipo: CSV
- Tamanho: 3.97 MB
- Linhas: 10,000
- Colunas: 10
- Headers: `Código Órgão, Nome Órgão, Código UG, Nome UG, Número Contrato... (+5)`

**⚠️ Issues:**
  - Análise limitada a 10000 linhas (arquivo maior)

🟢 **data/transparencia/raw/compras_202501_extracted/202501_TermoAditivo.csv**

- Tipo: CSV
- Tamanho: 0.56 MB
- Linhas: 1,394
- Colunas: 10
- Headers: `Número Contrato, Código Órgão Superior, Nome Órgão Superior, Código Órgão, Nome Órgão... (+5)`

🟢 **data/transparencia/raw/compras_202503_extracted/202503_TermoAditivo.csv**

- Tipo: CSV
- Tamanho: 0.32 MB
- Linhas: 824
- Colunas: 10
- Headers: `Número Contrato, Código Órgão Superior, Nome Órgão Superior, Código Órgão, Nome Órgão... (+5)`

🔴 **data/transparencia/raw/compras_202503_extracted/202503_ItemCompra.csv**

- Tipo: CSV
- Tamanho: 2.97 MB
- Linhas: 10,000
- Colunas: 10
- Headers: `Código Órgão, Nome Órgão, Código UG, Nome UG, Número Contrato... (+5)`

**⚠️ Issues:**
  - Análise limitada a 10000 linhas (arquivo maior)

🔴 **data/transparencia/raw/compras_202503_extracted/202503_Apostilamento.csv**

- Tipo: CSV
- Tamanho: 0.00 MB
- Linhas: 0
- Colunas: 0

**⚠️ Issues:**
  - Arquivo vazio

🔴 **data/transparencia/raw/compras_202503_extracted/202503_Compras.csv**

- Tipo: CSV
- Tamanho: 1.58 MB
- Linhas: 3,135
- Colunas: 24
- Headers: `Número do Contrato, Objeto, Fundamento Legal, Modalidade Compra, Situação Contrato... (+19)`

**⚠️ Issues:**
  - Coluna 'Fundamento Legal': 100.0% de valores vazios
  - Coluna 'Código UG Licitação': 92.7% de valores vazios
  - Coluna 'Nome UG Licitação': 92.7% de valores vazios
  - Coluna 'Código Modalidade Compra Licitação': 92.7% de valores vazios
  - Coluna 'Modalidade Compra Licitação': 92.7% de valores vazios

🔴 **data/transparencia/raw/compras_202101_extracted/202101_Apostilamento.csv**

- Tipo: CSV
- Tamanho: 0.00 MB
- Linhas: 0
- Colunas: 0

**⚠️ Issues:**
  - Arquivo vazio

🔴 **data/transparencia/raw/compras_202101_extracted/202101_ItemCompra.csv**

- Tipo: CSV
- Tamanho: 3.02 MB
- Linhas: 10,000
- Colunas: 10
- Headers: `Código Órgão, Nome Órgão, Código UG, Nome UG, Número Contrato... (+5)`

**⚠️ Issues:**
  - Análise limitada a 10000 linhas (arquivo maior)

🔴 **data/transparencia/raw/compras_202101_extracted/202101_Compras.csv**

- Tipo: CSV
- Tamanho: 1.76 MB
- Linhas: 3,050
- Colunas: 24
- Headers: `Número do Contrato, Objeto, Fundamento Legal, Modalidade Compra, Situação Contrato... (+19)`

**⚠️ Issues:**
  - Coluna 'Fundamento Legal': 93.4% de valores vazios

🟢 **data/transparencia/raw/compras_202101_extracted/202101_TermoAditivo.csv**

- Tipo: CSV
- Tamanho: 1.63 MB
- Linhas: 4,285
- Colunas: 10
- Headers: `Número Contrato, Código Órgão Superior, Nome Órgão Superior, Código Órgão, Nome Órgão... (+5)`

🔴 **data/transparencia/raw/compras_202104_extracted/202104_Compras.csv**

- Tipo: CSV
- Tamanho: 1.37 MB
- Linhas: 2,439
- Colunas: 24
- Headers: `Número do Contrato, Objeto, Fundamento Legal, Modalidade Compra, Situação Contrato... (+19)`

**⚠️ Issues:**
  - Coluna 'Fundamento Legal': 98.6% de valores vazios

🔴 **data/transparencia/raw/compras_202104_extracted/202104_ItemCompra.csv**

- Tipo: CSV
- Tamanho: 3.19 MB
- Linhas: 10,000
- Colunas: 10
- Headers: `Código Órgão, Nome Órgão, Código UG, Nome UG, Número Contrato... (+5)`

**⚠️ Issues:**
  - Análise limitada a 10000 linhas (arquivo maior)

🔴 **data/transparencia/raw/compras_202104_extracted/202104_Apostilamento.csv**

- Tipo: CSV
- Tamanho: 0.00 MB
- Linhas: 0
- Colunas: 0

**⚠️ Issues:**
  - Arquivo vazio

🟢 **data/transparencia/raw/compras_202104_extracted/202104_TermoAditivo.csv**

- Tipo: CSV
- Tamanho: 1.28 MB
- Linhas: 3,581
- Colunas: 10
- Headers: `Número Contrato, Código Órgão Superior, Nome Órgão Superior, Código Órgão, Nome Órgão... (+5)`

🟢 **data/transparencia/raw/compras_202109_extracted/202109_TermoAditivo.csv**

- Tipo: CSV
- Tamanho: 1.45 MB
- Linhas: 3,833
- Colunas: 10
- Headers: `Número Contrato, Código Órgão Superior, Nome Órgão Superior, Código Órgão, Nome Órgão... (+5)`

🔴 **data/transparencia/raw/compras_202109_extracted/202109_ItemCompra.csv**

- Tipo: CSV
- Tamanho: 4.07 MB
- Linhas: 10,000
- Colunas: 10
- Headers: `Código Órgão, Nome Órgão, Código UG, Nome UG, Número Contrato... (+5)`

**⚠️ Issues:**
  - Análise limitada a 10000 linhas (arquivo maior)

🔴 **data/transparencia/raw/compras_202109_extracted/202109_Apostilamento.csv**

- Tipo: CSV
- Tamanho: 0.00 MB
- Linhas: 0
- Colunas: 0

**⚠️ Issues:**
  - Arquivo vazio

🔴 **data/transparencia/raw/compras_202109_extracted/202109_Compras.csv**

- Tipo: CSV
- Tamanho: 1.70 MB
- Linhas: 2,919
- Colunas: 24
- Headers: `Número do Contrato, Objeto, Fundamento Legal, Modalidade Compra, Situação Contrato... (+19)`

**⚠️ Issues:**
  - Coluna 'Fundamento Legal': 97.5% de valores vazios

🔴 **data/transparencia/raw/compras_202103_extracted/202103_Apostilamento.csv**

- Tipo: CSV
- Tamanho: 0.00 MB
- Linhas: 0
- Colunas: 0

**⚠️ Issues:**
  - Arquivo vazio

🔴 **data/transparencia/raw/compras_202103_extracted/202103_Compras.csv**

- Tipo: CSV
- Tamanho: 2.09 MB
- Linhas: 3,632
- Colunas: 24
- Headers: `Número do Contrato, Objeto, Fundamento Legal, Modalidade Compra, Situação Contrato... (+19)`

**⚠️ Issues:**
  - Coluna 'Fundamento Legal': 98.8% de valores vazios

🔴 **data/transparencia/raw/compras_202103_extracted/202103_ItemCompra.csv**

- Tipo: CSV
- Tamanho: 4.29 MB
- Linhas: 10,000
- Colunas: 10
- Headers: `Código Órgão, Nome Órgão, Código UG, Nome UG, Número Contrato... (+5)`

**⚠️ Issues:**
  - Análise limitada a 10000 linhas (arquivo maior)

🟢 **data/transparencia/raw/compras_202103_extracted/202103_TermoAditivo.csv**

- Tipo: CSV
- Tamanho: 2.07 MB
- Linhas: 5,855
- Colunas: 10
- Headers: `Número Contrato, Código Órgão Superior, Nome Órgão Superior, Código Órgão, Nome Órgão... (+5)`

🟢 **data/transparencia/raw/compras_202106_extracted/202106_TermoAditivo.csv**

- Tipo: CSV
- Tamanho: 1.29 MB
- Linhas: 3,662
- Colunas: 10
- Headers: `Número Contrato, Código Órgão Superior, Nome Órgão Superior, Código Órgão, Nome Órgão... (+5)`

🔴 **data/transparencia/raw/compras_202106_extracted/202106_ItemCompra.csv**

- Tipo: CSV
- Tamanho: 3.34 MB
- Linhas: 10,000
- Colunas: 10
- Headers: `Código Órgão, Nome Órgão, Código UG, Nome UG, Número Contrato... (+5)`

**⚠️ Issues:**
  - Análise limitada a 10000 linhas (arquivo maior)

🔴 **data/transparencia/raw/compras_202106_extracted/202106_Apostilamento.csv**

- Tipo: CSV
- Tamanho: 0.00 MB
- Linhas: 0
- Colunas: 0

**⚠️ Issues:**
  - Arquivo vazio

🔴 **data/transparencia/raw/compras_202106_extracted/202106_Compras.csv**

- Tipo: CSV
- Tamanho: 1.45 MB
- Linhas: 2,544
- Colunas: 24
- Headers: `Número do Contrato, Objeto, Fundamento Legal, Modalidade Compra, Situação Contrato... (+19)`

**⚠️ Issues:**
  - Coluna 'Fundamento Legal': 97.6% de valores vazios

🔴 **data/transparencia/raw/compras_202502_extracted/202502_ItemCompra.csv**

- Tipo: CSV
- Tamanho: 3.78 MB
- Linhas: 10,000
- Colunas: 10
- Headers: `Código Órgão, Nome Órgão, Código UG, Nome UG, Número Contrato... (+5)`

**⚠️ Issues:**
  - Análise limitada a 10000 linhas (arquivo maior)

🔴 **data/transparencia/raw/compras_202502_extracted/202502_Apostilamento.csv**

- Tipo: CSV
- Tamanho: 0.00 MB
- Linhas: 0
- Colunas: 0

**⚠️ Issues:**
  - Arquivo vazio

🔴 **data/transparencia/raw/compras_202502_extracted/202502_Compras.csv**

- Tipo: CSV
- Tamanho: 1.91 MB
- Linhas: 3,709
- Colunas: 24
- Headers: `Número do Contrato, Objeto, Fundamento Legal, Modalidade Compra, Situação Contrato... (+19)`

**⚠️ Issues:**
  - Coluna 'Fundamento Legal': 99.9% de valores vazios
  - Coluna 'Código UG Licitação': 86.2% de valores vazios
  - Coluna 'Nome UG Licitação': 86.2% de valores vazios
  - Coluna 'Código Modalidade Compra Licitação': 86.2% de valores vazios
  - Coluna 'Modalidade Compra Licitação': 86.2% de valores vazios

🟢 **data/transparencia/raw/compras_202502_extracted/202502_TermoAditivo.csv**

- Tipo: CSV
- Tamanho: 0.42 MB
- Linhas: 1,056
- Colunas: 10
- Headers: `Número Contrato, Código Órgão Superior, Nome Órgão Superior, Código Órgão, Nome Órgão... (+5)`

🔴 **data/transparencia/raw/compras_202105_extracted/202105_Compras.csv**

- Tipo: CSV
- Tamanho: 1.58 MB
- Linhas: 2,771
- Colunas: 24
- Headers: `Número do Contrato, Objeto, Fundamento Legal, Modalidade Compra, Situação Contrato... (+19)`

**⚠️ Issues:**
  - Coluna 'Fundamento Legal': 98.3% de valores vazios

🟢 **data/transparencia/raw/compras_202105_extracted/202105_TermoAditivo.csv**

- Tipo: CSV
- Tamanho: 1.33 MB
- Linhas: 3,721
- Colunas: 10
- Headers: `Número Contrato, Código Órgão Superior, Nome Órgão Superior, Código Órgão, Nome Órgão... (+5)`

🔴 **data/transparencia/raw/compras_202105_extracted/202105_Apostilamento.csv**

- Tipo: CSV
- Tamanho: 0.00 MB
- Linhas: 0
- Colunas: 0

**⚠️ Issues:**
  - Arquivo vazio

🔴 **data/transparencia/raw/compras_202105_extracted/202105_ItemCompra.csv**

- Tipo: CSV
- Tamanho: 3.50 MB
- Linhas: 10,000
- Colunas: 10
- Headers: `Código Órgão, Nome Órgão, Código UG, Nome UG, Número Contrato... (+5)`

**⚠️ Issues:**
  - Análise limitada a 10000 linhas (arquivo maior)

🔴 **data/transparencia/raw/compras_202504_extracted/202504_Apostilamento.csv**

- Tipo: CSV
- Tamanho: 0.00 MB
- Linhas: 0
- Colunas: 0

**⚠️ Issues:**
  - Arquivo vazio

🔴 **data/transparencia/raw/compras_202504_extracted/202504_Compras.csv**

- Tipo: CSV
- Tamanho: 1.40 MB
- Linhas: 2,758
- Colunas: 24
- Headers: `Número do Contrato, Objeto, Fundamento Legal, Modalidade Compra, Situação Contrato... (+19)`

**⚠️ Issues:**
  - Coluna 'Fundamento Legal': 100.0% de valores vazios
  - Coluna 'Código UG Licitação': 94.7% de valores vazios
  - Coluna 'Nome UG Licitação': 94.7% de valores vazios
  - Coluna 'Código Modalidade Compra Licitação': 94.7% de valores vazios
  - Coluna 'Modalidade Compra Licitação': 94.7% de valores vazios

🟢 **data/transparencia/raw/compras_202504_extracted/202504_ItemCompra.csv**

- Tipo: CSV
- Tamanho: 2.63 MB
- Linhas: 9,948
- Colunas: 10
- Headers: `Código Órgão, Nome Órgão, Código UG, Nome UG, Número Contrato... (+5)`

🟢 **data/transparencia/raw/compras_202504_extracted/202504_TermoAditivo.csv**

- Tipo: CSV
- Tamanho: 0.20 MB
- Linhas: 504
- Colunas: 10
- Headers: `Número Contrato, Código Órgão Superior, Nome Órgão Superior, Código Órgão, Nome Órgão... (+5)`

🟢 **data/transparencia/raw/compras_202102_extracted/202102_TermoAditivo.csv**

- Tipo: CSV
- Tamanho: 1.75 MB
- Linhas: 5,150
- Colunas: 10
- Headers: `Número Contrato, Código Órgão Superior, Nome Órgão Superior, Código Órgão, Nome Órgão... (+5)`

🔴 **data/transparencia/raw/compras_202102_extracted/202102_Apostilamento.csv**

- Tipo: CSV
- Tamanho: 0.00 MB
- Linhas: 0
- Colunas: 0

**⚠️ Issues:**
  - Arquivo vazio

🔴 **data/transparencia/raw/compras_202102_extracted/202102_Compras.csv**

- Tipo: CSV
- Tamanho: 2.13 MB
- Linhas: 3,774
- Colunas: 24
- Headers: `Número do Contrato, Objeto, Fundamento Legal, Modalidade Compra, Situação Contrato... (+19)`

**⚠️ Issues:**
  - Coluna 'Fundamento Legal': 98.4% de valores vazios

🔴 **data/transparencia/raw/compras_202102_extracted/202102_ItemCompra.csv**

- Tipo: CSV
- Tamanho: 3.65 MB
- Linhas: 10,000
- Colunas: 10
- Headers: `Código Órgão, Nome Órgão, Código UG, Nome UG, Número Contrato... (+5)`

**⚠️ Issues:**
  - Análise limitada a 10000 linhas (arquivo maior)

🔴 **data/transparencia/raw/compras_202108_extracted/202108_Apostilamento.csv**

- Tipo: CSV
- Tamanho: 0.00 MB
- Linhas: 0
- Colunas: 0

**⚠️ Issues:**
  - Arquivo vazio

🟢 **data/transparencia/raw/compras_202108_extracted/202108_TermoAditivo.csv**

- Tipo: CSV
- Tamanho: 1.38 MB
- Linhas: 3,733
- Colunas: 10
- Headers: `Número Contrato, Código Órgão Superior, Nome Órgão Superior, Código Órgão, Nome Órgão... (+5)`

🔴 **data/transparencia/raw/compras_202108_extracted/202108_ItemCompra.csv**

- Tipo: CSV
- Tamanho: 3.77 MB
- Linhas: 10,000
- Colunas: 10
- Headers: `Código Órgão, Nome Órgão, Código UG, Nome UG, Número Contrato... (+5)`

**⚠️ Issues:**
  - Análise limitada a 10000 linhas (arquivo maior)

🔴 **data/transparencia/raw/compras_202108_extracted/202108_Compras.csv**

- Tipo: CSV
- Tamanho: 1.63 MB
- Linhas: 2,832
- Colunas: 24
- Headers: `Número do Contrato, Objeto, Fundamento Legal, Modalidade Compra, Situação Contrato... (+19)`

**⚠️ Issues:**
  - Coluna 'Fundamento Legal': 97.7% de valores vazios

🟢 **data/transparencia/raw/compras_202110_extracted/202110_TermoAditivo.csv**

- Tipo: CSV
- Tamanho: 1.23 MB
- Linhas: 3,174
- Colunas: 10
- Headers: `Número Contrato, Código Órgão Superior, Nome Órgão Superior, Código Órgão, Nome Órgão... (+5)`

🔴 **data/transparencia/raw/compras_202110_extracted/202110_ItemCompra.csv**

- Tipo: CSV
- Tamanho: 3.71 MB
- Linhas: 10,000
- Colunas: 10
- Headers: `Código Órgão, Nome Órgão, Código UG, Nome UG, Número Contrato... (+5)`

**⚠️ Issues:**
  - Análise limitada a 10000 linhas (arquivo maior)

🔴 **data/transparencia/raw/compras_202110_extracted/202110_Apostilamento.csv**

- Tipo: CSV
- Tamanho: 0.00 MB
- Linhas: 0
- Colunas: 0

**⚠️ Issues:**
  - Arquivo vazio

🔴 **data/transparencia/raw/compras_202110_extracted/202110_Compras.csv**

- Tipo: CSV
- Tamanho: 1.51 MB
- Linhas: 2,613
- Colunas: 24
- Headers: `Número do Contrato, Objeto, Fundamento Legal, Modalidade Compra, Situação Contrato... (+19)`

**⚠️ Issues:**
  - Coluna 'Fundamento Legal': 97.9% de valores vazios

🔴 **data/transparencia/raw/compras_202112_extracted/202112_Compras.csv**

- Tipo: CSV
- Tamanho: 3.30 MB
- Linhas: 5,516
- Colunas: 24
- Headers: `Número do Contrato, Objeto, Fundamento Legal, Modalidade Compra, Situação Contrato... (+19)`

**⚠️ Issues:**
  - Coluna 'Fundamento Legal': 99.0% de valores vazios

🔴 **data/transparencia/raw/compras_202112_extracted/202112_Apostilamento.csv**

- Tipo: CSV
- Tamanho: 0.00 MB
- Linhas: 0
- Colunas: 0

**⚠️ Issues:**
  - Arquivo vazio

🔴 **data/transparencia/raw/compras_202112_extracted/202112_ItemCompra.csv**

- Tipo: CSV
- Tamanho: 6.67 MB
- Linhas: 10,000
- Colunas: 10
- Headers: `Código Órgão, Nome Órgão, Código UG, Nome UG, Número Contrato... (+5)`

**⚠️ Issues:**
  - Análise limitada a 10000 linhas (arquivo maior)

🟢 **data/transparencia/raw/compras_202112_extracted/202112_TermoAditivo.csv**

- Tipo: CSV
- Tamanho: 2.56 MB
- Linhas: 6,745
- Colunas: 10
- Headers: `Número Contrato, Código Órgão Superior, Nome Órgão Superior, Código Órgão, Nome Órgão... (+5)`

🔴 **data/sanctions/raw/ceis_extracted/20260423_CEIS.csv**

- Tipo: CSV
- Tamanho: 31.35 MB
- Linhas: 10,000
- Colunas: 24
- Headers: `CADASTRO, CÓDIGO DA SANÇÃO, TIPO DE PESSOA, CPF OU CNPJ DO SANCIONADO, NOME DO SANCIONADO... (+19)`

**⚠️ Issues:**
  - Análise limitada a 10000 linhas (arquivo maior)
  - Coluna 'CPF OU CNPJ DO SANCIONADO': CNPJs inválidos detectados (ex: 01070733075)
  - Coluna 'NOME FANTASIA - CADASTRO RECEITA': 59.6% de valores vazios
  - Coluna 'DATA PUBLICAÇÃO': 67.4% de valores vazios
  - Coluna 'DETALHAMENTO DO MEIO DE PUBLICAÇÃO': 94.7% de valores vazios
  - Coluna 'OBSERVAÇÕES': 56.5% de valores vazios

🔴 **data/sanctions/raw/cnep_extracted/20260423_CNEP.csv**

- Tipo: CSV
- Tamanho: 1.54 MB
- Linhas: 1,619
- Colunas: 25
- Headers: `CADASTRO, CÓDIGO DA SANÇÃO, TIPO DE PESSOA, CPF OU CNPJ DO SANCIONADO, NOME DO SANCIONADO... (+20)`

**⚠️ Issues:**
  - Coluna 'CPF OU CNPJ DO SANCIONADO': CPFs inválidos detectados (ex: 09474700000192)
  - Coluna 'DATA FINAL SANÇÃO': 97.4% de valores vazios
  - Coluna 'DETALHAMENTO DO MEIO DE PUBLICAÇÃO': 82.6% de valores vazios
  - Coluna 'DATA DO TRÂNSITO EM JULGADO': 69.9% de valores vazios
  - Coluna 'OBSERVAÇÕES': 77.7% de valores vazios

🔴 **data/leniency/raw/leniencia_extracted/20260423_Acordos.csv**

- Tipo: CSV
- Tamanho: 0.08 MB
- Linhas: 146
- Colunas: 11
- Headers: `ID DO ACORDO, CNPJ DO SANCIONADO, RAZÃO SOCIAL  CADASTRO RECEITA, NOME FANTASIA  CADASTRO RECEITA, DATA DE INÍCIO DO ACORDO... (+6)`

**⚠️ Issues:**
  - Coluna 'CNPJ DO SANCIONADO': CNPJs inválidos detectados (ex: EXBILFINGER)
  - Coluna 'NOME FANTASIA  CADASTRO RECEITA': 78.8% de valores vazios
  - Coluna 'DATA DA INFORMAÇÃO': 100.0% de valores vazios

🔴 **data/leniency/raw/leniencia_extracted/20260423_Efeitos.csv**

- Tipo: CSV
- Tamanho: 0.14 MB
- Linhas: 163
- Colunas: 3
- Headers: `ID DO ACORDO, EFEITO DO ACORDO DE LENIENCIA, COMPLEMENTO`

**⚠️ Issues:**
  - Coluna 'COMPLEMENTO': 57.1% de valores vazios

🔴 **data/ceaf/raw/ceaf_extracted/20260423_Expulsoes.csv**

- Tipo: CSV
- Tamanho: 3.14 MB
- Linhas: 4,066
- Colunas: 25
- Headers: `CADASTRO, CÓDIGO DA SANÇÃO, TIPO DE PESSOA, CPF OU CNPJ DO SANCIONADO, NOME DO SANCIONADO... (+20)`

**⚠️ Issues:**
  - Coluna 'CPF OU CNPJ DO SANCIONADO': CNPJs inválidos detectados (ex: ***.639.951-**)
  - Coluna 'CPF OU CNPJ DO SANCIONADO': CPFs inválidos detectados (ex: ***.639.951-**)
  - Coluna 'DATA FINAL SANÇÃO': 98.5% de valores vazios
  - Coluna 'DETALHAMENTO  DO MEIO DE PUBLICAÇÃO': 98.7% de valores vazios
  - Coluna 'DATA DO TRÂNSITO EM JULGADO': 93.5% de valores vazios
  - Coluna 'UF ÓRGÃO SANCIONADOR': 86.4% de valores vazios
  - Coluna 'OBSERVAÇÕES': 90.2% de valores vazios

## 🚨 Problemas Críticos

- **data/camara/Ano-2025.csv**: Análise limitada a 10000 linhas (arquivo maior), Coluna 'txtDescricaoEspecificacao': 63.3% de valores vazios, Coluna 'txtCNPJCPF': CPFs inválidos detectados (ex: 085.324.290/0013-1), Coluna 'txtPassageiro': 82.0% de valores vazios, Coluna 'txtTrecho': 82.1% de valores vazios, Coluna 'numRessarcimento': 77.8% de valores vazios, Coluna 'datPagamentoRestituicao': 100.0% de valores vazios, Coluna 'vlrRestituicao': 100.0% de valores vazios
- **data/transparencia/raw/compras_202107_extracted/202107_Apostilamento.csv**: Arquivo vazio
- **data/transparencia/raw/compras_202107_extracted/202107_Compras.csv**: Coluna 'Fundamento Legal': 98.0% de valores vazios
- **data/transparencia/raw/compras_202111_extracted/202111_Compras.csv**: Coluna 'Fundamento Legal': 98.5% de valores vazios
- **data/transparencia/raw/compras_202111_extracted/202111_Apostilamento.csv**: Arquivo vazio
- **data/transparencia/raw/compras_202501_extracted/202501_Compras.csv**: Coluna 'Fundamento Legal': 100.0% de valores vazios, Coluna 'Código UG Licitação': 82.7% de valores vazios, Coluna 'Nome UG Licitação': 82.7% de valores vazios, Coluna 'Código Modalidade Compra Licitação': 82.7% de valores vazios, Coluna 'Modalidade Compra Licitação': 82.7% de valores vazios
- **data/transparencia/raw/compras_202501_extracted/202501_Apostilamento.csv**: Arquivo vazio
- **data/transparencia/raw/compras_202503_extracted/202503_Apostilamento.csv**: Arquivo vazio
- **data/transparencia/raw/compras_202503_extracted/202503_Compras.csv**: Coluna 'Fundamento Legal': 100.0% de valores vazios, Coluna 'Código UG Licitação': 92.7% de valores vazios, Coluna 'Nome UG Licitação': 92.7% de valores vazios, Coluna 'Código Modalidade Compra Licitação': 92.7% de valores vazios, Coluna 'Modalidade Compra Licitação': 92.7% de valores vazios
- **data/transparencia/raw/compras_202101_extracted/202101_Apostilamento.csv**: Arquivo vazio
- **data/transparencia/raw/compras_202101_extracted/202101_Compras.csv**: Coluna 'Fundamento Legal': 93.4% de valores vazios
- **data/transparencia/raw/compras_202104_extracted/202104_Compras.csv**: Coluna 'Fundamento Legal': 98.6% de valores vazios
- **data/transparencia/raw/compras_202104_extracted/202104_Apostilamento.csv**: Arquivo vazio
- **data/transparencia/raw/compras_202109_extracted/202109_Apostilamento.csv**: Arquivo vazio
- **data/transparencia/raw/compras_202109_extracted/202109_Compras.csv**: Coluna 'Fundamento Legal': 97.5% de valores vazios
- **data/transparencia/raw/compras_202103_extracted/202103_Apostilamento.csv**: Arquivo vazio
- **data/transparencia/raw/compras_202103_extracted/202103_Compras.csv**: Coluna 'Fundamento Legal': 98.8% de valores vazios
- **data/transparencia/raw/compras_202106_extracted/202106_Apostilamento.csv**: Arquivo vazio
- **data/transparencia/raw/compras_202106_extracted/202106_Compras.csv**: Coluna 'Fundamento Legal': 97.6% de valores vazios
- **data/transparencia/raw/compras_202502_extracted/202502_Apostilamento.csv**: Arquivo vazio
- **data/transparencia/raw/compras_202502_extracted/202502_Compras.csv**: Coluna 'Fundamento Legal': 99.9% de valores vazios, Coluna 'Código UG Licitação': 86.2% de valores vazios, Coluna 'Nome UG Licitação': 86.2% de valores vazios, Coluna 'Código Modalidade Compra Licitação': 86.2% de valores vazios, Coluna 'Modalidade Compra Licitação': 86.2% de valores vazios
- **data/transparencia/raw/compras_202105_extracted/202105_Compras.csv**: Coluna 'Fundamento Legal': 98.3% de valores vazios
- **data/transparencia/raw/compras_202105_extracted/202105_Apostilamento.csv**: Arquivo vazio
- **data/transparencia/raw/compras_202504_extracted/202504_Apostilamento.csv**: Arquivo vazio
- **data/transparencia/raw/compras_202504_extracted/202504_Compras.csv**: Coluna 'Fundamento Legal': 100.0% de valores vazios, Coluna 'Código UG Licitação': 94.7% de valores vazios, Coluna 'Nome UG Licitação': 94.7% de valores vazios, Coluna 'Código Modalidade Compra Licitação': 94.7% de valores vazios, Coluna 'Modalidade Compra Licitação': 94.7% de valores vazios
- **data/transparencia/raw/compras_202102_extracted/202102_Apostilamento.csv**: Arquivo vazio
- **data/transparencia/raw/compras_202102_extracted/202102_Compras.csv**: Coluna 'Fundamento Legal': 98.4% de valores vazios
- **data/transparencia/raw/compras_202108_extracted/202108_Apostilamento.csv**: Arquivo vazio
- **data/transparencia/raw/compras_202108_extracted/202108_Compras.csv**: Coluna 'Fundamento Legal': 97.7% de valores vazios
- **data/transparencia/raw/compras_202110_extracted/202110_Apostilamento.csv**: Arquivo vazio
- **data/transparencia/raw/compras_202110_extracted/202110_Compras.csv**: Coluna 'Fundamento Legal': 97.9% de valores vazios
- **data/transparencia/raw/compras_202112_extracted/202112_Compras.csv**: Coluna 'Fundamento Legal': 99.0% de valores vazios
- **data/transparencia/raw/compras_202112_extracted/202112_Apostilamento.csv**: Arquivo vazio
- **data/sanctions/cnep.csv**: Coluna 'cpf_cnpj': CPFs inválidos detectados (ex: 09474700000192), Coluna 'data_fim': 97.4% de valores vazios
- **data/sanctions/raw/ceis_extracted/20260423_CEIS.csv**: Análise limitada a 10000 linhas (arquivo maior), Coluna 'CPF OU CNPJ DO SANCIONADO': CNPJs inválidos detectados (ex: 01070733075), Coluna 'NOME FANTASIA - CADASTRO RECEITA': 59.6% de valores vazios, Coluna 'DATA PUBLICAÇÃO': 67.4% de valores vazios, Coluna 'DETALHAMENTO DO MEIO DE PUBLICAÇÃO': 94.7% de valores vazios, Coluna 'OBSERVAÇÕES': 56.5% de valores vazios
- **data/sanctions/raw/cnep_extracted/20260423_CNEP.csv**: Coluna 'CPF OU CNPJ DO SANCIONADO': CPFs inválidos detectados (ex: 09474700000192), Coluna 'DATA FINAL SANÇÃO': 97.4% de valores vazios, Coluna 'DETALHAMENTO DO MEIO DE PUBLICAÇÃO': 82.6% de valores vazios, Coluna 'DATA DO TRÂNSITO EM JULGADO': 69.9% de valores vazios, Coluna 'OBSERVAÇÕES': 77.7% de valores vazios
- **data/leniency/raw/leniencia_extracted/20260423_Acordos.csv**: Coluna 'CNPJ DO SANCIONADO': CNPJs inválidos detectados (ex: EXBILFINGER), Coluna 'NOME FANTASIA  CADASTRO RECEITA': 78.8% de valores vazios, Coluna 'DATA DA INFORMAÇÃO': 100.0% de valores vazios
- **data/leniency/raw/leniencia_extracted/20260423_Efeitos.csv**: Coluna 'COMPLEMENTO': 57.1% de valores vazios
- **data/mides/licitacao.csv**: Análise limitada a 10000 linhas (arquivo maior), Coluna 'municipio': 100.0% de valores vazios, Coluna 'cnpj_vencedor': 100.0% de valores vazios
- **data/mides/contrato.csv**: Análise limitada a 10000 linhas (arquivo maior), Coluna 'municipio': 100.0% de valores vazios, Coluna 'cnpj_fornecedor': 100.0% de valores vazios
- **data/mides/item.csv**: Análise limitada a 10000 linhas (arquivo maior), Coluna 'quantidade': 56.7% de valores vazios, Coluna 'valor_unitario': 50.0% de valores vazios
- **data/ceaf/ceaf.csv**: Coluna 'cpf': CPFs inválidos detectados (ex: ***.639.951-**), Coluna 'uf': 86.4% de valores vazios
- **data/ceaf/raw/ceaf_extracted/20260423_Expulsoes.csv**: Coluna 'CPF OU CNPJ DO SANCIONADO': CNPJs inválidos detectados (ex: ***.639.951-**), Coluna 'CPF OU CNPJ DO SANCIONADO': CPFs inválidos detectados (ex: ***.639.951-**), Coluna 'DATA FINAL SANÇÃO': 98.5% de valores vazios, Coluna 'DETALHAMENTO  DO MEIO DE PUBLICAÇÃO': 98.7% de valores vazios, Coluna 'DATA DO TRÂNSITO EM JULGADO': 93.5% de valores vazios, Coluna 'UF ÓRGÃO SANCIONADOR': 86.4% de valores vazios, Coluna 'OBSERVAÇÕES': 90.2% de valores vazios

## 💡 Recomendações

2. **Arquivos com alta taxa de campos nulos:** 27 arquivos
3. **Dados com formato inválido:** 21 arquivos necessitam limpeza

---

*Auditoria automática - br-acc*
