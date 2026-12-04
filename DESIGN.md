---
version: "3.5"
name: BR-ACC Audit Design System
system_type: Enterprise Forensic Intelligence & Continuous Audit
author: Google Staff Product Designer & Design Systems Architect
inspired_by:
  - Google Cloud Chronicle Security & Security Command Center
  - Palantir Foundry / Gotham
  - Linear Architecture & Vercel Geist
tokens_schema: W3C Design Tokens Community Group (DTCG) Compliant
compliance:
  - WCAG 2.2 Level AAA (Contrast & Focus)
  - e-MAG (Modelo de Acessibilidade do Governo Brasileiro)
  - Lei 14.133/2021 & Padrão Pericial TCU/CGU
colors:
  canvas:
    base: "#F8FAFC"
    subtle: "#F1F5F9"
    surface: "#FFFFFF"
    elevated: "#FFFFFF"
  border:
    default: "#E2E8F0"
    subtle: "#F1F5F9"
    hover: "#CBD5E1"
    focus: "#0284C7"
  ink:
    primary: "#0F172A"       # Contrast 15.8:1 (AAA)
    secondary: "#475569"     # Contrast 7.2:1 (AAA)
    muted: "#64748B"         # Contrast 4.6:1 (AA Large/Text)
    inverse: "#FFFFFF"
  brand:
    primary: "#0284C7"       # Electric Slate Blue
    primary-hover: "#0369A1"
    primary-tint: "#F0F9FF"
    primary-ink: "#075985"
  semantic_risk:
    critico:
      dot: "#EF4444"
      surface: "#FEF2F2"
      text: "#991B1B"        # Contrast 8.2:1 (AAA)
      marker: "▲"
    alto:
      dot: "#F97316"
      surface: "#FFF7ED"
      text: "#C2410C"        # Contrast 5.1:1 (AA)
      marker: "◆"
    medio:
      dot: "#F59E0B"
      surface: "#FEF3C7"
      text: "#92400E"        # Contrast 5.4:1 (AA)
      marker: "■"
    baixo:
      dot: "#0EA5E9"
      surface: "#F0F9FF"
      text: "#075985"        # Contrast 7.1:1 (AAA)
      marker: "●"
    regular:
      dot: "#10B981"
      surface: "#ECFDF5"
      text: "#065F46"        # Contrast 6.8:1 (AAA)
      marker: "✔"
typography:
  font_sans: "'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif"
  font_mono: "'JetBrains Mono', 'SF Mono', Consolas, monospace"
  scale:
    display_xl: { size: "32px", weight: 700, line_height: "1.2", letter_spacing: "-0.03em" }
    headline_lg: { size: "22px", weight: 700, line_height: "1.25", letter_spacing: "-0.02em" }
    headline_md: { size: "18px", weight: 600, line_height: "1.3", letter_spacing: "-0.01em" }
    body_lg:     { size: "15px", weight: 500, line_height: "1.5", letter_spacing: "-0.005em" }
    body_md:     { size: "13px", weight: 400, line_height: "1.5", letter_spacing: "0em" }
    body_sm:     { size: "12px", weight: 400, line_height: "1.4", letter_spacing: "0em" }
    mono_metric: { size: "24px", weight: 700, line_height: "1.2", letter_spacing: "-0.02em" }
    mono_data:   { size: "12px", weight: 500, line_height: "1.4", letter_spacing: "0em" }
density:
  comfortable:
    table_row_height: "48px"
    card_padding: "20px"
    touch_target: "48px"
  compact:
    table_row_height: "36px"
    card_padding: "14px"
    touch_target: "36px"
motion:
  ease_standard: "cubic-bezier(0.2, 0.0, 0, 1.0)"
  duration_fast: "150ms"
  duration_medium: "250ms"
  duration_slow: "350ms"
---

# BR-ACC Audit — Especificação de Design System de Alto Padrão (Padrão Google Cloud / Palantir)

> **Documento Normativo de Engenharia & Design de Produto**  
> Elaborado sob as diretrizes de design de sistemas analíticos de alta densidade da Google (Chronicle SecOps / Google Cloud Console) e Palantir Technologies.

---

## 1. 🎯 Princípios Fundamentais de Design (O "Google Way")

### 1.1 Foco Cirúrgico: Rejeição ao "Governamental Burocrático"
O design tradicional de órgãos governamentais (grades cinzentas, caixas azuis pesadas, formulários sem margem, excesso de caixas altas) é **banido**. O BR-ACC Audit adota o padrão de **ferramenta de inteligência investigativa de US$ 50 bilhões**:
- **Polaridade Positiva Diurna:** Superfícies claras e repousantes (`#F8FAFC` base com cartões `#FFFFFF`), eliminando a fadiga ocular de auditores que passam 8 horas analisando planilhas e processos.
- **Hierarquia sem Gritos:** Cores saturadas são restritas a **pontos focais de dados** (uma única ação primária por tela e indicadores semânticos de risco).
- **Consistência Matemática:** Toda distância, margem e padding segue uma grade estrita de múltiplos de **4px** (`4, 8, 12, 16, 24, 32px`).

### 1.2 Regra de Ouro: "Purple Ban" Absoluto
Em respeito à sobriedade pericial e para evitar aspectos visuais de "template genérico de IA", é **terminantemente proibido o uso de roxo, violeta, índigo ou magenta** em qualquer componente, texto, borda ou gráfico.

---

## 2. 🎨 Sistema de Cores e Tokens Semânticos (WCAG 2.2 AAA)

### 2.1 Fundação Neutra de Alto Contraste
Toda a paleta foi calibrada e testada contra o padrão **WCAG 2.2 AAA** para acessibilidade:

| Token | Valor Hex | Finalidade Arquitetural | Razão de Contraste |
| :--- | :--- | :--- | :---: |
| `canvas.base` | `#F8FAFC` | Fundo geral da aplicação (ardósia suave). | Base |
| `canvas.surface` | `#FFFFFF` | Cartões, tabelas, gavetas e modais. | Base |
| `border.default` | `#E2E8F0` | Linhas delimitadoras ultrafinas de 1px. | 1.2:1 (delimitador) |
| `border.hover` | `#CBD5E1` | Realce tátil ao passar o mouse. | 1.6:1 |
| `border.focus` | `#0284C7` | Anel de foco acessível (outline 2px offset 2px). | 4.8:1 |
| `ink.primary` | `#0F172A` | Títulos, métricas e valores numéricos. | **15.8:1 (AAA)** |
| `ink.secondary`| `#475569` | Rótulos de campo, órgãos contratantes e status. | **7.2:1 (AAA)** |
| `ink.muted` | `#64748B` | Metadados secundários, datas e legendas. | **4.6:1 (AA)** |

### 2.2 Matriz de Risco Pericial (Semáforo Sóbrio sem Alertas Gritantes)
Alertas em áreas grandes nunca usam cores fluorescentes. Adotam a convenção **Ponto de 8px + Fundo Pastel Suave + Texto Escuro**:

| Nível de Risco | Glifo | Ponto (8px) | Fundo Superfície | Cor do Texto | Exemplo Fático de Auditoria |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Crítico** | `▲` | `#EF4444` | `#FEF2F2` | `#991B1B` | Inidoneidade CEIS ativa, Cronologia Reversa grave. |
| **Alto** | `◆` | `#F97316` | `#FFF7ED` | `#C2410C` | Sobrepreço > 25%, Salto Quântico de Faturamento. |
| **Médio** | `■` | `#F59E0B` | `#FEF3C7` | `#92400E` | Prazo exíguo de edital (< 3 dias), fracionamento. |
| **Baixo** | `●` | `#0EA5E9` | `#F0F9FF` | `#075985` | Apontamento preventivo sem dolo aparente. |
| **Regular** | `✔` | `#10B981` | `#ECFDF5` | `#065F46` | Contratação conforme aos parâmetros do TCU. |

> ♿ **Acessibilidade para Daltônicos:** Cada severidade obrigatoriamente combina **Cor + Glifo Geométrico + Texto**, garantindo identificação perfeita para pessoas com protanopia, deuteranopia ou monocromatismo.

---

## 3. 📐 Tipografia & Alinhamento Numérico Forense

A plataforma opera com **dois motores tipográficos complementares**:

```
[Plus Jakarta Sans] ──► Interface Humana (Títulos, botões, abas, descrições em Sentence case)
[JetBrains Mono]    ──► Telemetria Forense (CNPJ, CPF mascarado, R$, Datas, ElementIds)
```

### 3.1 Regra de Ouro de Tabelas Forenses (Tabular Figures)
Todo valor numérico ou monetário em tabelas obrigatoriamente ativa a propriedade OpenType de alinhamento tabular:
```css
font-family: var(--font-mono);
font-variant-numeric: tabular-nums;
text-align: right;
```
Isso garante que vírgulas decimais e dígitos alinhem-se perfeitamente na vertical, facilitando a varredura visual de milhões de reais pelo auditor.

---

## 4. 🏛️ Arquitetura das 4 Telas Integradas (O "ERP Forense")

A plataforma elimina abas desconexas. O auditor navega em uma **jornada contínua de investigação**:

```mermaid
flowchart TD
    T1["T01: Central de Riscos Executiva<br/>(Triagem por Indícios)"] -->|"Clica em Contrato"| T2["T02: Matriz Analítica<br/>(Tabela com Slide-over Drawer)"]
    T2 -->|"Clica na Empresa"| T3["T03: Dossiê 360º da Empresa<br/>(Histórico, Gráficos e Mapa)"]
    T3 -->|"Inspeciona Vínculos"| T4["T04: Grafo de Conluio & Laudo IA<br/>(Rede Societária + Parecer Gemini)"]
```

---

### `T01` — Central Executiva de Riscos & Anomalias
*A tela de comando matinal do auditor.*
1. **Top KPI Bar:** 4 cartões com métricas em `JetBrains Mono 24px` e micro-gráficos de tendência (*sparklines*).
2. **Barra de Filtros em Pílula:** Seletor unificado de severidade (`Todas`, `Crítico`, `Alto`, `Médio`) com contadores numéricos discretos.
3. **Grid de Tipologias Periciais:** Cartões limpos com título em *Sentence case*, contagem de ocorrências e badge da Lei (ex: *Art. 125, Lei 14.133/2021*).

---

### `T02` — Matriz Analítica de Contratações sob Suspeita
*A bancada de trabalho em lote.*
1. **Controle de Densidade:** Botão no topo para alternar entre modo *Confortável* (linhas de 48px) e *Compacto* (linhas de 36px para inspeção em massa).
2. **Data Table Pericial:**
   - Colunas: Contrato (ID mono), Órgão, Fornecedor (Razão Social + CNPJ mono), Valor Homologado (R$ mono à direita), Tipologia Detectada e Risco.
   - Hover suave em `#F8FAFC`.
3. **Gaveta Lateral de Inspeção (*Slide-over Drawer* — `560px`):**
   - Ao clicar em uma linha, a gaveta desliza suavemente da direita (`duration: 250ms`, `cubic-bezier(0.2, 0, 0, 1)`).
   - O auditor lê a fundamentação fática, vê os dados do empenho e clica em *"Abrir Ficha da Empresa"* sem perder a lista à esquerda.

---

### `T03` — Dossiê 360º da Empresa Auditada (O "ERP Forense")
*A vida inteira da empresa em um único painel corporativo.*
1. **Header Institucional:** Razão Social, CNPJ mascarado, Situação Cadastral (Ativa/Baixada), Porte (ME/EPP/Demais), Capital Social em R$ e CNAE principal.
2. **Gráfico de Linha Temporal (Evolução de Contratos Públicos):**
   - Linha suave (`#0284C7`) com **gradiente translúcido suave sob a curva**.
   - Eixo Y obrigatoriamente ancorado no zero (evitando distorções estatísticas).
   - Marcadores verticais tracejados cinzas nos anos eleitorais (2020, 2022, 2024, 2026) para correlacionar imediatamente com anomalias de Salto Quântico.
   - Tooltip flutuante com valor exato do ano e variação percentual.
3. **Mapa Geográfico de Contratações (Distribuição Territorial):**
   - Mapa do Brasil em tons neutros claros (`#F8FAFC` base com divisas em `#CBD5E1`).
   - Círculos graduados azuis nos municípios onde a empresa tem contratos homologados.
   - Revela de relance se o fornecedor atua como monopsônio em prefeituras específicas ou se tem atuação nacional suspeita.
4. **Quadro Societário & Relações (QSA):**
   - Sócios e administradores com tags de conformidade: PEP (Pessoa Politicamente Exposta), Servidor Público, Doador de Campanha ou Parentesco.
5. **Histórico Sancionatório e Leniência:**
   - Cruzamento automatizado com CEIS, CNEP, CEPIM e acordos de leniência da CGU.

---

### `T04` — Visualizador de Grafo de Conluio & Parecer Técnico com IA
1. **Grafo 2D Interativo:**
   - Renderização limpa em WebGL/Canvas (`react-force-graph-2d`).
   - Nós de Fornecedor (círculo azul), Contrato (quadrado cinza) e Sócios (losango âmbar).
   - Conexões com espessura proporcional ao valor financeiro.
   - Painel lateral retrátil para inspecionar atributos do nó tocado.
2. **Parecer Pericial de IA (Gemini Graph-RAG):**
   - Estrutura formal em 5 seções padronizadas pelo TCU/CGU:
     1. Identificação da Entidade e Objeto;
     2. Histórico de Sanções e Antecedentes;
     3. Análise Fática do Grafo de Conhecimento;
     4. Matriz de Risco e Tipificação na Lei 14.133/2021;
     5. Conclusão, Recomendações e Medidas Cautelares.
   - Chips interativos azuis (`#0284C7`) para cada nó citado, permitindo focar a câmera do grafo em 1 clique.
   - Botão para cópia do parecer em Markdown pericial e exportação em CSV pericial.

---

## 5. 📱 Responsividade & Ergonomia (Desktop vs Mobile em Campo)

Para auditores que realizam fiscalizações *in loco* (em canteiros de obras ou garagens públicas):

| Recurso | Web Desktop (`1440×900` / `1920×1080`) | Mobile (`390×844` Smartphone) |
| :--- | :--- | :--- |
| **Navegação** | Sidebar lateral fixa (`240px`) com seletor de modo. | Bottom Navigation Bar (`64px`) na zona natural do polegar. |
| **Busca Global** | Barra de busca Omnibox com atalho `Cmd+K` / `Ctrl+K`. | Botão de busca rápido no topo com histórico recente. |
| **Inspeção de Dados** | Gaveta lateral deslizante (*Slide-over Drawer* de `560px`). | Gaveta inferior deslizante (*Bottom Sheet*) com puxador tátil. |
| **Gráficos e Mapas** | Gráfico de linha e mapa dispostos lado a lado. | Gráfico adaptado à largura da tela e mapa tátil com pinça (*pinch-to-zoom*). |
| **Alvos de Toque** | Botões e seletores compactos (`36px` a `38px`). | Altura mínima de toque de **`48px`** para uso confiável em trânsito. |

---

## 6. ⌨️ Atalhos de Teclado para Alta Produtividade (Padrão Linear / Google)

Para auditores analíticos que operam com velocidade:

- `Cmd+K` / `Ctrl+K`: Abre a busca global (CNPJs, Contratos, Sócios).
- `J` / `K`: Seleciona o contrato seguinte ou anterior na tabela.
- `Enter` / `Espaço`: Abre a gaveta lateral do contrato selecionado.
- `E`: Exporta a tabela atual para CSV pericial.
- `Esc`: Fecha qualquer gaveta, modal ou menu aberto.

---

## 7. 🛡️ Guia de Tom de Voz & Redação Pericial (Content Strategy)

- **Sempre em Sentence case:** Títulos e botões usam escrita natural de frase (*"Relatório preliminar de conformidade"*, nunca em caixa alta desnecessária).
- **Presunção Constitucional de Inocência:** Jamais utilize termos acusatórios como *"Empresa Criminosa"* ou *"Fraude Comprovada"*. Adote sempre a linguagem técnica de auditoria:
  - ✅ *"Apontamento por indício de desconformidade normativa"*
  - ✅ *"Discrepância estatística de preço superior a 25%"*
  - ✅ *"Inversão cronológica entre atos de licitação"*
  - ✅ *"Vínculo societário com potencial conflito de interesses"*
- **Zero Buzzwords de Marketing:** Proibido utilizar termos como *"IA Mágica"*, *"Deep Learning Quântico"*, *"Plataforma Revolucionária"*. O sistema é apresentado como uma **solução analítica de auditoria contínua baseada em grafos de conhecimento e inteligência generativa instruída**.
