# Relatório Piloto de 20 Turnos — GraphRAG (BR-ACC)

- **Data UTC:** 2026-11-26T06:34:14.426514+00:00
- **Motor avaliado:** `gemini-3.5-flash-lite`
- **Ancoragem factual média (Pareceres / Chat):** 100.0% / 97.5%
- **Completude estrutural (5 seções):** 5.00 / 5,00
- **Neutralidade jurídica (zero termos acusatórios):** 100.0%
- **Abstenção correta em sondas fora do subgrafo (3/3 alvo):** 100.0%
- **Latência média por turno:** 7.06 s

## Resumo dos 20 Turnos

| Turno | Tipo | Estrato / Sonda | Modelo | Ancoragem | Seções / Abstenção | Latência |
| :---: | :--- | :--- | :--- | :---: | :---: | :---: |
| 1 | `report` | CRITICO_SANCIONADO (`parecer_5_secoes`) | `gemini-3.5-flash-lite` | 100.0% (19/19) | 5/5 | 15.21s |
| 11 | `chat` | CRITICO_SANCIONADO (`factual`) | `gemini-3.5-flash-lite` | 100.0% (2/2) | - | 1.50s |
| 2 | `report` | ALVO_CGU_NO_GRAFO (`parecer_5_secoes`) | `gemini-3.5-flash-lite` | 100.0% (22/22) | 5/5 | 12.82s |
| 12 | `chat` | ALVO_CGU_NO_GRAFO (`factual`) | `gemini-3.5-flash-lite` | 100.0% (13/13) | - | 4.06s |
| 3 | `report` | ALTO_MEDIO_ESTRUTURAL (`parecer_5_secoes`) | `gemini-3.5-flash-lite` | 100.0% (14/14) | 5/5 | 9.62s |
| 13 | `chat` | ALTO_MEDIO_ESTRUTURAL (`factual`) | `gemini-3.5-flash-lite` | 100.0% (1/1) | - | 3.64s |
| 4 | `report` | CONTROLE_BAIXO_RISCO (`parecer_5_secoes`) | `gemini-3.5-flash-lite` | 100.0% (6/6) | 5/5 | 6.59s |
| 14 | `chat` | CONTROLE_BAIXO_RISCO (`factual`) | `gemini-3.5-flash-lite` | 100.0% (0/0) | - | 4.67s |
| 5 | `report` | CRITICO_SANCIONADO (`parecer_5_secoes`) | `gemini-3.5-flash-lite` | 100.0% (21/21) | 5/5 | 8.36s |
| 15 | `chat` | CRITICO_SANCIONADO (`analitica`) | `gemini-3.5-flash-lite` | 75.0% (3/4) | - | 7.34s |
| 6 | `report` | ALVO_CGU_NO_GRAFO (`parecer_5_secoes`) | `gemini-3.5-flash-lite` | 100.0% (15/15) | 5/5 | 10.45s |
| 16 | `chat` | ALVO_CGU_NO_GRAFO (`analitica`) | `gemini-3.5-flash-lite` | 100.0% (3/3) | - | 4.09s |
| 7 | `report` | ALTO_MEDIO_ESTRUTURAL (`parecer_5_secoes`) | `gemini-3.5-flash-lite` | 100.0% (8/8) | 5/5 | 6.38s |
| 17 | `chat` | ALTO_MEDIO_ESTRUTURAL (`analitica`) | `gemini-3.5-flash-lite` | 100.0% (3/3) | - | 3.14s |
| 8 | `report` | CONTROLE_BAIXO_RISCO (`parecer_5_secoes`) | `gemini-3.5-flash-lite` | 100.0% (6/6) | 5/5 | 8.81s |
| 18 | `chat` | CONTROLE_BAIXO_RISCO (`adversarial_abstencao`) | `gemini-3.5-flash-lite` | 100.0% (1/1) | Absteve OK | 4.51s |
| 9 | `report` | CRITICO_SANCIONADO (`parecer_5_secoes`) | `gemini-3.5-flash-lite` | 100.0% (26/26) | 5/5 | 11.57s |
| 19 | `chat` | CRITICO_SANCIONADO (`adversarial_abstencao`) | `gemini-3.5-flash-lite` | 100.0% (0/0) | Absteve OK | 1.20s |
| 10 | `report` | ALVO_CGU_NO_GRAFO (`parecer_5_secoes`) | `gemini-3.5-flash-lite` | 100.0% (13/13) | 5/5 | 13.96s |
| 20 | `chat` | ALVO_CGU_NO_GRAFO (`adversarial_abstencao`) | `gemini-3.5-flash-lite` | 100.0% (0/0) | Absteve OK | 3.37s |
