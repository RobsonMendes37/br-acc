# 🚨 Relatório Detalhado: Datasets de Sanções e Accountability

**Gerado para:** TCC sobre accountability e transparência pública brasileira  
**Data:** Análise completa dos datasets de sanções administrativas

---

## 📊 Visão Geral

| Dataset | Registros | Tamanho | Status | Criticidade |
|---------|-----------|---------|--------|-------------|
| **CEIS** | 22.433 | 22.66 MB | ⚠️ Problemas moderados | ALTA |
| **CNEP** | 1.619 | 0.82 MB | ⚠️ Problemas moderados | ALTA |
| **CEAF** | 4.066 | 0.35 MB | 🔴 Dados mascarados (LGPD) | MÉDIA |
| **Leniência** | 146 | 0.02 MB | 🔴 CNPJs inválidos | ALTA |

**Total:** 28.264 registros de sanções/punições

---

## 1️⃣ CEIS - Cadastro de Empresas Inidôneas e Suspensas

### 📌 O que é:
Lista de **pessoas físicas e jurídicas punidas** administrativamente por órgãos públicos federais, estaduais e municipais.

### 📊 Estatísticas:
- **22.433 registros**
- **60% CPFs** (pessoas físicas) | **40% CNPJs** (empresas)
- **8.9% sem data_fim** → sanções permanentes ou muito longas

### ⚖️ Tipos de Sanção:
1. **Impedimento de contratar** (prazo determinado): 16.385 (73%)
2. **Suspensão**: 3.216 (14%)
3. **Declaração de Inidoneidade** (sem prazo): 1.397 (6%)
4. **Declaração de Inidoneidade** (com prazo): 1.190 (5%)
5. Outras: 245 (1%)

### ⚠️ Problemas Identificados:
- ❌ **CPF/CNPJ sem dígitos verificadores**: `01070733075` (11 dígitos, deveria ser 14 pra CNPJ)
- ⚠️ **Encoding corrompido**: "proibi��o", "ADMINISTRA��O" (Latin-1 mal convertido)
- ✅ **Estrutura OK**: 6 colunas consistentes

### 💡 Uso no TCC:
- Cruzar com **contratos PNCP/Transparência** → empresas sancionadas que continuaram contratando?
- Análise temporal: picos de sanções em anos eleitorais?
- Geografia: estados/municípios com mais sanções?

---

## 2️⃣ CNEP - Cadastro Nacional de Empresas Punidas

### 📌 O que é:
**Lei Anticorrupção (12.846/2013)** — empresas punidas por atos contra a administração pública (corrupção, fraude, cartel, etc.)

### 📊 Estatísticas:
- **1.619 registros** (empresas e pessoas jurídicas)
- **97.4% sem data_fim** → multas/sanções SEM prazo de validade (registros históricos)

### ⚖️ Tipos de Sanção:
1. **Multa**: 914 (56%) — valores de 0.1% a 20% do faturamento
2. **Publicação extraordinária da decisão**: 645 (40%)
3. **Proibição de incentivos fiscais**: 25 (2%)
4. **Suspensão de atividades** (prazo determinado): 14 (1%)
5. **Dissolução compulsória da PJ**: 8 casos GRAVES
6. **Perdimento de bens**: 6 casos

### ⚠️ Problemas Identificados:
- ❌ **CNPJ inválido**: `09474700000192` (só 11 dígitos no campo de 14)
- ⚠️ **97% de data_fim vazia** → dificulta análise de vigência
- ⚠️ **Motivo muito longo**: texto da lei completo (milhares de caracteres) → dificulta análise

### 💡 Uso no TCC:
- **Gravidade das sanções**: dissolução compulsória = casos extremos de corrupção
- Cruzar com **leniência**: empresas que fizeram acordo depois da punição?
- **Valores de multas** (não estão no CSV, só no campo "motivo" — precisa parsear)

---

## 3️⃣ CEAF - Cadastro de Expulsões da Administração Federal

### 📌 O que é:
**Servidores públicos federais demitidos/cassados** por infrações graves (corrupção, abandono, improbidade)

### 📊 Estatísticas:
- **4.066 servidores punidos**
- **100% dos CPFs mascarados** (`***.639.951-**`) — LGPD
- **86% sem UF** → não dá pra mapear geograficamente

### ⚖️ Tipos de Punição:
1. **Demissão**: 3.162 (78%)
2. **Cassação de aposentadoria**: 558 (14%) — perdeu direito mesmo aposentado
3. **Destituição**: 225 (6%)
4. **Perda de cargo/emprego**: 120 (3%)

### 🔴 **PROBLEMA CRÍTICO:**
- **Dados INÚTEIS para cruzamento**: CPF mascarado impossibilita vincular servidor a contratos, licitações, CNPJ de empresas dele, etc.
- **Só serve para estatísticas agregadas**: quantidade de demissões por ano, por tipo de cargo

### 💡 Uso no TCC (limitado):
- ✅ Análise temporal: anos com mais expulsões?
- ✅ Tipos de cargo (servidor, comissionado, técnico)
- ❌ **Não dá pra cruzar com outros datasets** (mascarado)

---

## 4️⃣ Leniência - Acordos de Leniência (Lei Anticorrupção)

### 📌 O que é:
Empresas que **colaboraram com investigações** (delataram esquema de corrupção) em troca de redução de pena.

### 📊 Estatísticas:
- **146 acordos** (pequeno, mas MUITO relevante)
- **78% em execução** | **22% cumpridos**

### 📋 Situação dos Acordos:
- **Em Execução**: 114 (78%)
- **Cumprido**: 32 (22%)

### ❌ **PROBLEMA GRAVÍSSIMO:**
- **24 CNPJs inválidos** (16% do dataset!)
- Formato: `EXBILFINGER`, `EXOdebrecht`, `EXODB` → **prefixo "EX" + nome da empresa**
- **Motivo**: empresas estrangeiras ou sem CNPJ brasileiro

#### Exemplos de empresas (casos Lava-Jato e similares):
1. `EXBILFINGER` → **Bilfinger** (alemã, caso Petrobras)
2. `EXOdebrecht` → **Odebrecht** (recuperação judicial)
3. `EXODB` → **ODB Infraestruturas**
4. `EXSBM` → **SBM Offshore** (holandesa, caso Petrobras)

### 💡 Uso no TCC:
- ⭐ **Dataset mais importante para narrativa de accountability**
- Acordos de leniência = **colaboração premiada corporativa**
- Cruzar com CNEP: empresas fizeram acordo DEPOIS da punição?
- **Precisa LIMPAR CNPJs** ou criar coluna "empresa_estrangeira"

---

## 🔍 Análise Cruzada Entre Datasets

### ✅ Possível:
- **CEIS ↔ CNEP**: pessoa/empresa pode estar nas duas listas (sanção administrativa + Lei Anticorrupção)
- **CEIS ↔ Leniência**: empresa sancionada que depois fez acordo?
- **CNEP ↔ Leniência**: punida pela Lei 12.846 e fez delação?
- **CEIS/CNEP ↔ Contratos PNCP**: empresa sancionada continua ganhando licitação?

### ❌ Impossível:
- **CEAF ↔ qualquer outro**: CPF mascarado

---

## 🛠️ Recomendações de Limpeza/ETL

### 1. **CEIS**:
```python
# Padronizar CPF/CNPJ: adicionar zeros à esquerda
df['cpf_cnpj'] = df['cpf_cnpj'].str.zfill(14)  # ou 11 pra CPF

# Corrigir encoding
df = pd.read_csv('ceis.csv', encoding='latin-1')
df.to_csv('ceis_clean.csv', encoding='utf-8')
```

### 2. **CNEP**:
```python
# Extrair valor da multa do campo "motivo" (regex)
# Classificar "data_fim" vazia como "PERMANENTE"
df['data_fim'] = df['data_fim'].fillna('INDETERMINADA')
```

### 3. **Leniência**:
```python
# Criar coluna "cnpj_tipo"
df['cnpj_tipo'] = df['cnpj'].apply(lambda x: 
    'ESTRANGEIRA' if x.startswith('EX') else 'NACIONAL'
)

# Remover prefixo "EX" pra tentar resgatar nome
df['razao_clean'] = df['razao_social'].str.replace('EX', '', 1)
```

### 4. **CEAF**:
```python
# Aceitar que CPF não será utilizável
# Focar em análises agregadas por:
# - tipo_punicao
# - data_publicacao (temporal)
# - portaria (órgão emissor)
```

---

## 📈 Análises Sugeridas para o TCC

### 1. **Efetividade das Sanções**
- Empresas do CEIS continuam aparecendo em contratos PNCP?
- Tempo médio de sanção por tipo de infração?

### 2. **Geografia da Corrupção**
- Estados/municípios com mais registros no CEIS?
- Correlação com IDH, PIB, índices de transparência?

### 3. **Temporal**
- Picos de sanções em anos de eleição?
- Evolução das expulsões (CEAF) ao longo dos anos?

### 4. **Lei Anticorrupção (CNEP + Leniência)**
- Acordos de leniência reduziram punições?
- Empresas "delatoras" tiveram menos sanções depois?

### 5. **Cruzamento com Contratos**
- % de contratos públicos vencidos por empresas sancionadas?
- Valores envolvidos (R$)?

---

## ⚠️ Limitações dos Dados

| Limitação | Impacto | Solução |
|-----------|---------|---------|
| CPF/CNPJ sem formato padrão | Dificulta cruzamento | Padronizar com zeros à esquerda |
| CEAF com CPF mascarado | **Impossível cruzar** | Usar só pra análise agregada |
| Leniência com CNPJ inválido | 16% não cruza | Criar coluna "empresa_estrangeira" |
| 97% CNEP sem data_fim | Não dá pra saber se vigente | Assumir que são registros históricos |
| Encoding corrompido | Dificulta leitura | Reprocessar com latin-1 → UTF-8 |

---

## 🎯 Conclusão

### Datasets **UTILIZÁVEIS**:
- ✅ **CEIS** (com limpeza de formato)
- ✅ **CNEP** (assumir data_fim vazia = histórico)
- ✅ **Leniência** (com flag de empresa estrangeira)

### Dataset **LIMITADO**:
- ⚠️ **CEAF** (só análise agregada, não cruza)

### Prioridade para o TCC:
1. **CEIS** → maior volume, dados mais ricos
2. **Leniência** → narrativa forte (delação premiada)
3. **CNEP** → Lei Anticorrupção (marco legal importante)
4. **CEAF** → contexto (servidores punidos), mas limitado

---

**Próximos passos sugeridos:**
1. Criar scripts de limpeza/padronização
2. Cruzar CEIS/CNEP com contratos PNCP
3. Análise temporal (2008-2025)
4. Visualizações: mapa de sanções, linha do tempo, top empresas sancionadas

---

*Análise gerada automaticamente - br-acc TCC*
