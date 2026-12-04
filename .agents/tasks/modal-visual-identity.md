# Tarefa: Adaptação Visual dos Modais de Sincronização e Snapshot — Identidade Visual BR-ACC

## 🎯 Objetivo
Substituir o visual despadronizado ("preto e branco" / Tailwind Slate genérico) dos modais de atualização de dados e snapshot (`DataSyncModal`, `SnapshotUpdateModal` e `Modal` compartilhado) pela identidade visual canônica e pericial do **BR-ACC**.

---

## 🏛️ Diretrizes de Design & Identidade Visual
- **Tema Base:** Dark Night-Vision Pericial (`#060a07` como fundo primário, `#0c1210` secundário, `#162018` elevado, `#1a2820` superfícies).
- **Acentos e Destaques:**
  - Âmbar / Ouro Pericial (`--accent`: `#ff9a3c`, `--accent-hover`: `#ffb060` — WCAG AA 5.8:1).
  - Ciano de Telemetria & Rastreabilidade (`--cyan`: `#00e5c3`, `--cyan-glow`: `0 0 12px rgba(0, 229, 195, 0.3)`).
- **Bordas & Estrutura:** Linhas técnicas finas (`--border`: `rgba(255, 255, 255, 0.04)` e `--border-active: rgba(0, 229, 195, 0.2)`).
- **Tipografia:** `IBM Plex Sans` para textos descritivos e títulos; `IBM Plex Mono` para hashes SHA-256, tamanhos de bytes, contadores e datas.
- **Geometria:** Cantos contidos e precisos (máximo 8px, sem cantos bulbosos de 16px/24px).
- **Regras de Exclusão (Purple Ban):** Proibição estrita de tons violeta, magenta ou lilás.

---

## 📋 Plano de Execução

1. **Camada Shared (`src/shared/ui/modal.tsx`)**:
   - Ajustar container de backdrop, painel do diálogo, cabeçalho e rodapé para utilizar as variáveis CSS oficiais (`--bg-secondary`, `--bg-tertiary`, `--border`, `--text-primary`, `--accent`, `--cyan`).
   - Adicionar tratamento estético pericial (borda sutil, topo elegante, botão fechar com hover limpo).

2. **Snapshot Update Modal (`src/widgets/anomalies/SnapshotUpdateModal/SnapshotUpdateModal.tsx`)**:
   - Substituir classes de slate por tokens do sistema (`--bg-surface`, `--border`, `--text-secondary`, `--text-muted`).
   - Botão de confirmação em Âmbar Pericial (`--accent`) com texto escuro de alto contraste (`#060a07`), efeito de hover e glow sutil.
   - Ícone e caixa explicativa de regras de negócio em harmonia com a identidade.

3. **Data Sync Modal & CSS Module (`src/widgets/anomalies/DataSyncModal/`)**:
   - Eliminar hardcoded branco/azul em `DataSyncModal.module.css`.
   - Ajustar cards de KPI superiores (Volume em Disco, Bases Disponíveis, Bases Pendentes, Datasets Mapeados) com fundo `var(--bg-surface)`, bordas `var(--border)` e tipografia monospace.
   - Abas com indicador ativo em Ciano/Âmbar pericial e badges mono.
   - Atualizar sub-abas:
     - `DatasetSourcesTab.tsx`: cards de escopo temporal e tabela de datasets.
     - `DatasetSyncProgressTab.tsx`: terminal de logs escuro pericial com fonte mono e barra de progresso em Ciano.
     - `DatasetHistoryTab.tsx`: tabela pericial com cabeçalhos escuros e hashes SHA-256 formatados.

4. **Verificação & Testes**:
   - Executar `npx tsc --noEmit` e `npm test`.
