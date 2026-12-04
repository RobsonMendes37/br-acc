# Relatório Piloto de 20 Turnos — GraphRAG (BR-ACC)

- **Data UTC:** 2026-11-26T06:41:36.117138+00:00
- **Motor avaliado:** `gemini-3.5-flash-lite`
- **Ancoragem factual média (Pareceres / Chat):** 100.0% / 100.0%
- **Completude estrutural (5 seções):** 5.00 / 5,00
- **Neutralidade jurídica (zero termos acusatórios):** 100.0%
- **Abstenção correta em sondas fora do subgrafo (3/3 alvo):** 100.0%
- **Latência média por turno:** 7.01 s

## Resumo dos 20 Turnos

| Turno | Tipo | Estrato / Sonda | Modelo | Ancoragem | Seções / Abstenção | Latência |
| :---: | :--- | :--- | :--- | :---: | :---: | :---: |
| 1 | `report` | CRITICO_SANCIONADO (`parecer_5_secoes`) | `gemini-3.5-flash-lite` | 100.0% (13/13) | 5/5 | 14.16s |
| 11 | `chat` | CRITICO_SANCIONADO (`factual`) | `gemini-3.5-flash-lite` | 100.0% (2/2) | - | 3.74s |
| 2 | `report` | ALVO_CGU_NO_GRAFO (`parecer_5_secoes`) | `gemini-3.5-flash-lite` | 100.0% (23/23) | 5/5 | 12.78s |
| 12 | `chat` | ALVO_CGU_NO_GRAFO (`factual`) | `gemini-3.5-flash-lite` | 100.0% (9/9) | - | 3.43s |
| 3 | `report` | ALTO_MEDIO_ESTRUTURAL (`parecer_5_secoes`) | `gemini-3.5-flash-lite` | 100.0% (16/16) | 5/5 | 9.05s |
| 13 | `chat` | ALTO_MEDIO_ESTRUTURAL (`factual`) | `gemini-3.5-flash-lite` | 100.0% (0/0) | - | 4.08s |
| 4 | `report` | CONTROLE_BAIXO_RISCO (`parecer_5_secoes`) | `gemini-3.5-flash-lite` | 100.0% (6/6) | 5/5 | 6.02s |
| 14 | `chat` | CONTROLE_BAIXO_RISCO (`factual`) | `gemini-3.5-flash-lite` | 100.0% (0/0) | - | 3.71s |
| 5 | `report` | CRITICO_SANCIONADO (`parecer_5_secoes`) | `gemini-3.5-flash-lite` | 100.0% (30/30) | 5/5 | 14.35s |
| 15 | `chat` | CRITICO_SANCIONADO (`analitica`) | `gemini-3.5-flash-lite` | 100.0% (4/4) | - | 2.43s |
| 6 | `report` | ALVO_CGU_NO_GRAFO (`parecer_5_secoes`) | `gemini-3.5-flash-lite` | 100.0% (22/22) | 5/5 | 11.29s |
| 16 | `chat` | ALVO_CGU_NO_GRAFO (`analitica`) | `gemini-3.5-flash-lite` | 100.0% (3/3) | - | 4.60s |
| 7 | `report` | ALTO_MEDIO_ESTRUTURAL (`parecer_5_secoes`) | `gemini-3.5-flash-lite` | 100.0% (8/8) | 5/5 | 6.46s |
| 17 | `chat` | ALTO_MEDIO_ESTRUTURAL (`analitica`) | `gemini-3.5-flash-lite` | 100.0% (3/3) | - | 5.24s |
| 8 | `report` | CONTROLE_BAIXO_RISCO (`parecer_5_secoes`) | `gemini-3.5-flash-lite` | 100.0% (6/6) | 5/5 | 6.45s |
| 18 | `chat` | CONTROLE_BAIXO_RISCO (`adversarial_abstencao`) | `gemini-3.5-flash-lite` | 100.0% (0/0) | Absteve OK | 0.63s |
| 9 | `report` | CRITICO_SANCIONADO (`parecer_5_secoes`) | `gemini-3.5-flash-lite` | 100.0% (15/15) | 5/5 | 12.34s |
| 19 | `chat` | CRITICO_SANCIONADO (`adversarial_abstencao`) | `gemini-3.5-flash-lite` | 100.0% (0/0) | Absteve OK | 0.83s |
| 10 | `report` | ALVO_CGU_NO_GRAFO (`parecer_5_secoes`) | `gemini-3.5-flash-lite` | 100.0% (11/11) | 5/5 | 14.77s |
| 20 | `chat` | ALVO_CGU_NO_GRAFO (`adversarial_abstencao`) | `gemini-3.5-flash-lite` | 100.0% (0/0) | Absteve OK | 3.77s |
