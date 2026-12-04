# Relatório Piloto de 20 Turnos — GraphRAG (BR-ACC)

- **Data UTC:** 2026-11-26T06:47:37.895309+00:00
- **Motor avaliado:** `gemini-3.5-flash-lite`
- **Ancoragem factual média (Pareceres / Chat):** 100.0% / 100.0%
- **Completude estrutural (5 seções):** 5.00 / 5,00
- **Neutralidade jurídica (zero termos acusatórios):** 100.0%
- **Abstenção correta em sondas fora do subgrafo (3/3 alvo):** 100.0%
- **Latência média por turno:** 7.42 s

## Resumo dos 20 Turnos

| Turno | Tipo | Estrato / Sonda | Modelo | Ancoragem | Seções / Abstenção | Latência |
| :---: | :--- | :--- | :--- | :---: | :---: | :---: |
| 1 | `report` | ALTO_MEDIO_ESTRUTURAL (`parecer_5_secoes`) | `gemini-3.5-flash-lite` | 100.0% (19/19) | 5/5 | 8.44s |
| 11 | `chat` | ALTO_MEDIO_ESTRUTURAL (`factual`) | `gemini-3.5-flash-lite` | 100.0% (0/0) | - | 4.22s |
| 2 | `report` | CONTROLE_BAIXO_RISCO (`parecer_5_secoes`) | `gemini-3.5-flash-lite` | 100.0% (4/4) | 5/5 | 11.18s |
| 12 | `chat` | CONTROLE_BAIXO_RISCO (`factual`) | `gemini-3.5-flash-lite` | 100.0% (2/2) | - | 3.55s |
| 3 | `report` | CRITICO_SANCIONADO (`parecer_5_secoes`) | `gemini-3.5-flash-lite` | 100.0% (34/34) | 5/5 | 10.31s |
| 13 | `chat` | CRITICO_SANCIONADO (`factual`) | `gemini-3.5-flash-lite` | 100.0% (2/2) | - | 5.07s |
| 4 | `report` | ALVO_CGU_NO_GRAFO (`parecer_5_secoes`) | `gemini-3.5-flash-lite` | 100.0% (18/18) | 5/5 | 10.75s |
| 14 | `chat` | ALVO_CGU_NO_GRAFO (`factual`) | `gemini-3.5-flash-lite` | 100.0% (1/1) | - | 1.50s |
| 5 | `report` | ALTO_MEDIO_ESTRUTURAL (`parecer_5_secoes`) | `gemini-3.5-flash-lite` | 100.0% (17/17) | 5/5 | 19.06s |
| 15 | `chat` | ALTO_MEDIO_ESTRUTURAL (`analitica`) | `gemini-3.5-flash-lite` | 100.0% (5/5) | - | 2.39s |
| 6 | `report` | CONTROLE_BAIXO_RISCO (`parecer_5_secoes`) | `gemini-3.5-flash-lite` | 100.0% (9/9) | 5/5 | 8.83s |
| 16 | `chat` | CONTROLE_BAIXO_RISCO (`analitica`) | `gemini-3.5-flash-lite` | 100.0% (1/1) | - | 4.92s |
| 7 | `report` | CRITICO_SANCIONADO (`parecer_5_secoes`) | `gemini-3.5-flash-lite` | 100.0% (19/19) | 5/5 | 9.67s |
| 17 | `chat` | CRITICO_SANCIONADO (`analitica`) | `gemini-3.5-flash-lite` | 100.0% (6/6) | - | 2.26s |
| 8 | `report` | ALVO_CGU_NO_GRAFO (`parecer_5_secoes`) | `gemini-3.5-flash-lite` | 100.0% (8/8) | 5/5 | 20.36s |
| 18 | `chat` | ALVO_CGU_NO_GRAFO (`adversarial_abstencao`) | `gemini-3.5-flash-lite` | 100.0% (0/0) | Absteve OK | 2.77s |
| 9 | `report` | ALTO_MEDIO_ESTRUTURAL (`parecer_5_secoes`) | `gemini-3.5-flash-lite` | 100.0% (9/9) | 5/5 | 9.51s |
| 19 | `chat` | ALTO_MEDIO_ESTRUTURAL (`adversarial_abstencao`) | `gemini-3.5-flash-lite` | 100.0% (0/0) | Absteve OK | 2.73s |
| 10 | `report` | CONTROLE_BAIXO_RISCO (`parecer_5_secoes`) | `gemini-3.5-flash-lite` | 100.0% (5/5) | 5/5 | 8.13s |
| 20 | `chat` | CONTROLE_BAIXO_RISCO (`adversarial_abstencao`) | `gemini-3.5-flash-lite` | 100.0% (0/0) | Absteve OK | 2.73s |
