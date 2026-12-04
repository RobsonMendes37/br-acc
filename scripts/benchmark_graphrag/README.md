# Suíte de Piloto e Benchmark Quantitativo do GraphRAG (BR-ACC)

Esta pasta reúne a esteira reproduzível para amostrar subgrafos reais do Neo4j, afinar o módulo **GraphRAG** em uma rodada piloto de 20 turnos (pareceres + chat investigativo com sondas de abstenção) e executar o benchmark quantitativo oficial para o TCC.

## Fluxo de Execução

1. **Configurar chaves no `llm-key-gateway/.env`** (sua chave + chave extra do colega em `GEMINI_API_KEYS=chave1,chave2`) e iniciar:
   - Neo4j (`br-acc` em `bolt://localhost:7687`)
   - Gateway (`cd ../llm-key-gateway && make serve` na porta `8100`)
   - Opcional: Lakehouse CGU na porta `8200`

2. **Amostragem estratificada no Neo4j ($N = 40$, semente fixa 42):**
   ```bash
   api/.venv/bin/python scripts/benchmark_graphrag/01_sample_entities.py --per-stratum 10 --seed 42
   ```

3. **Rodada Piloto de 20 Turnos (Fine-Tuning — 10 pareceres + 10 chats):**
   ```bash
   api/.venv/bin/python scripts/benchmark_graphrag/02_run_pilot_20_turns.py --model gemini-3.5-flash-lite
   ```
   Inspecione `data/benchmark_graphrag/pilot_20_turns_report.md` para checar naturalidade, citações `[CTR-01]`/`[SANC-01]` e abstenção nas 3 perguntas fora do subgrafo.

4. **Benchmark Quantitativo Oficial (4 braços + 20 turnos de chat + Juiz cego):**
   ```bash
   api/.venv/bin/python scripts/benchmark_graphrag/03_run_official_benchmark.py --judge-model gemini-3.6-flash
   ```
   Os checkpoints são gravados incrementalmente em `data/benchmark_graphrag/benchmark_runs.jsonl` (pode interromper e retomar sem perder progresso). Ao final, gera `benchmark_results.json`, `benchmark_summary.md` e `tabela_tcc_graphrag.tex`.

## Orçamento Estimado de Cota

| Etapa | Modelo | Chamadas | Observação |
| :--- | :--- | :---: | :--- |
| Piloto 20 turnos | `gemini-3.5-flash-lite` | 20 | Cabe em 1 chave (500 RPD) |
| Benchmark (braço 3.5 + ablação + chat) | `gemini-3.5-flash-lite` | 100 | 40 + 40 + 20 turnos |
| Benchmark (braço 3.1) | `gemini-3.1-flash-lite` | 40 | Modelo separado na cota (500 RPD) |
| Juiz cego (4 braços lado a lado) | `gemini-3.6-flash` / `gemini-3-flash-preview` | 40 | Com 2 chaves no gateway = 80 RPD (1 rodada única) |
