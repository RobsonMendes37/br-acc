# Benchmark Quantitativo GraphRAG — Resumo

- **Modo dry-run offline:** `False` | **Entidades:** 40

| Braço | Ancoragem | Seções 5/5 | Neutralidade | Fidelidade Juiz | Utilidade Juiz | Latência Med. |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `graphrag_35_flash_lite` | 99.6% | 99.5% | 100.0% | 0.914 | 0.959 | 8.22s |
| `graphrag_31_flash_lite` | 99.4% | 100.0% | 100.0% | 0.906 | 0.904 | 6.16s |
| `offline_deterministico` | 99.8% | 100.0% | 100.0% | 0.917 | 0.879 | 0.02s |
| `ablation_sem_subgrafo` | 80.5% | 100.0% | 100.0% | 0.209 | 0.370 | 9.27s |

## Chat Multi-Turno (20 Turnos)
- **Ancoragem factual média:** 98.5%
- **Abstenção em sondas fora do subgrafo:** 100.0%
- **Latência mediana:** 5.00s
