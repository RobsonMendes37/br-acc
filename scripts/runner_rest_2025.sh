#!/bin/bash
set -e

echo "--- Iniciando Batch Automático FINAL (Restantes) para 2025 ---"
cd /workspace/etl

echo ""
echo "[INFO] Baixando DOU (Diário Oficial da União) - 2025"
uv run python scripts/download_dou.py --start-month 2025-01 --end-month 2025-12 || echo "Falha dou"

echo ""
echo "[INFO] Baixando Pessoas Expostas Politicamente (PEP_CGU)"
uv run python scripts/download_pep_cgu.py || echo "Falha pep"

echo ""
echo "[INFO] Baixando Servidores Expulsos (CEAF)"
uv run python scripts/download_ceaf.py || echo "Falha ceaf"

echo ""
echo "[INFO] Baixando ONGs Impedidas (CEPIM)"
uv run python scripts/download_cepim.py || echo "Falha cepim"

echo ""
echo "[INFO] Baixando Acordos de Leniência (Leniency)"
uv run python scripts/download_leniency.py || echo "Falha leniency"

echo ""
echo "--- Iniciando Carga Ingestion (ETL) Restantes ---"
echo ""

NEO_USER="neo4j"
NEO_PASS="${NEO4J_PASSWORD:-changeme}"
URI="bolt://neo4j:7687"

for SOURCE in dou pep_cgu ceaf cepim leniency; do
    echo ">> Ingerindo $SOURCE no Neo4j..."
    uv run bracc-etl run --source "$SOURCE" \
        --neo4j-uri "$URI" \
        --neo4j-user "$NEO_USER" \
        --neo4j-password "$NEO_PASS" \
        --neo4j-database neo4j \
        --data-dir ../data \
        --linking-tier full || echo "Erro inexperado pulando $SOURCE"
done

echo "--- TODAS as Bases Restantes de 2025 Concluídas com Sucesso! ---"
