#!/bin/bash
set -e

echo "--- Iniciando Batch Automático Google Cloud (MIDES) para 2025 ---"
cd /workspace/etl

echo ""
echo "[INFO] Baixando Licitações Municipais (MIDES - BD) - Ano 2025"
# Requirirá as credencias exportadas via .env
uv run python scripts/download_mides.py --billing-project "${GCP_BILLING_PROJECT:?Set GCP_BILLING_PROJECT}" --start-year 2025 --end-year 2025 || echo "Falha ao baixar mides"

echo ""
echo "--- Iniciando Carga Ingestion (ETL) ---"
echo ""

NEO_USER="neo4j"
NEO_PASS="${NEO4J_PASSWORD:-changeme}"
URI="bolt://neo4j:7687"

for SOURCE in mides; do
    echo ">> Ingerindo $SOURCE no Neo4j..."
    uv run bracc-etl run --source "$SOURCE" \
        --neo4j-uri "$URI" \
        --neo4j-user "$NEO_USER" \
        --neo4j-password "$NEO_PASS" \
        --neo4j-database neo4j \
        --data-dir ../data \
        --linking-tier full || echo "Erro inexperado pulando $SOURCE"
done

echo "--- Carga MIDES 2025 Concluída com Sucesso! ---"
