#!/bin/bash
set -e

echo "--- Iniciando Batch Automático br-acc para 2025 ---"
cd /workspace/etl

echo ""
echo "[INFO] Baixando Câmara dos Deputados (2025)"
uv run python scripts/download_camara.py --years 2025 || echo "Falha ao baixar camara"

echo ""
echo "[INFO] Baixando Cartões de Crédito Governamentais (CPGF - 2025)"
uv run python scripts/download_cpgf.py --start-year 2025 --end-year 2025 || echo "Falha ao baixar cpgf"

echo ""
echo "[INFO] Baixando Senado Federal (Snapshot)"
uv run python scripts/download_senado.py || echo "Falha ao baixar senado"

echo ""
echo "[INFO] Baixando Sanções (Snapshot)"
uv run python scripts/download_sanctions.py || echo "Falha ao baixar sanctions"

echo ""
echo "[INFO] Baixando Amostra da Receita Federal (CNPJ - 10 Arquivos)"
uv run python scripts/download_cnpj.py --files 10 || echo "Falha ao baixar cnpj"

echo ""
echo "--- Iniciando Carga Ingestion (ETL) ---"
echo ""

# Usar as credenciais puxadas do ambiente ou changeme como redundância
NEO_USER="neo4j"
NEO_PASS="${NEO4J_PASSWORD:-changeme}"
URI="bolt://neo4j:7687"

for SOURCE in camara cpgf senado sanctions cnpj; do
    echo ">> Ingerindo $SOURCE no Neo4j..."
    uv run bracc-etl run --source "$SOURCE" \
        --neo4j-uri "$URI" \
        --neo4j-user "$NEO_USER" \
        --neo4j-password "$NEO_PASS" \
        --neo4j-database neo4j \
        --data-dir ../data \
        --linking-tier full || echo "Erro inexperado pulando $SOURCE"
done

echo "--- Carga 2025 Concluída com Sucesso! ---"
