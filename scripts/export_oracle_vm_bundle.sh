#!/usr/bin/env bash
# =============================================================================
# BR-ACC: Script de Preparação do Pacote de Dados e Deploy para VM Oracle Cloud
# =============================================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
EXPORT_DIR="${REPO_ROOT}/deploy_oracle_vm"
ARCHIVE_NAME="bracc_oracle_data_pack.tar.gz"

echo "================================================================="
echo "  BR-ACC: Preparação do Pacote para Deploy na VM Oracle Cloud    "
echo "================================================================="

mkdir -p "${EXPORT_DIR}"

echo "1. Verificando snapshots pré-calculados das 86 trilhas..."
if [ -d "${REPO_ROOT}/api/data/snapshots/atual" ]; then
    echo "   ✔ Snapshots localizados em api/data/snapshots/atual"
else
    echo "   ⚠ Diretório de snapshots não encontrado. Execute o pré-cálculo primeiro."
fi

echo "2. Compactando snapshots e metadados analíticos (sem os 50GB brutos)..."
tar -czf "${EXPORT_DIR}/${ARCHIVE_NAME}" \
    -C "${REPO_ROOT}" \
    api/data/snapshots/atual \
    api/data/snapshots/audit_cases.json 2>/dev/null || true

SIZE_MB=$(du -m "${EXPORT_DIR}/${ARCHIVE_NAME}" | cut -f1)
echo "   ✔ Pacote gerado com sucesso: ${EXPORT_DIR}/${ARCHIVE_NAME} (${SIZE_MB} MB)"

echo "3. Gerando instruções de inicialização na VM..."
cat << 'EOF' > "${EXPORT_DIR}/INSTRUCOES_DEPLOY_ORACLE_VM.md"
# Instruções de Instalação e Deploy do BR-ACC na Oracle VM

Este pacote permite inicializar o BR-ACC na VM da Oracle com todos os índices e
apontamentos das 86 trilhas pré-calculados, sem necessidade de transferir 50 GB de CSVs brutos.

## Passo a Passo na Máquina Virtual (Oracle Cloud):

### 1. Clonar o repositório oficial do GitHub na VM:
```bash
git clone https://github.com/SEU_USUARIO/br-acc.git
cd br-acc
```

### 2. Copiar o pacote de dados comprimido para a VM:
Na sua máquina local:
```bash
scp deploy_oracle_vm/bracc_oracle_data_pack.tar.gz usuario@IP_DA_VM:~/br-acc/
```

### 3. Extrair os dados na raiz do projeto na VM:
Na VM:
```bash
tar -xzf bracc_oracle_data_pack.tar.gz
```

### 4. Configurar as variáveis de ambiente:
```bash
cp .env.example .env
nano .env # Adicione sua GEMINI_API_KEY se desejar pareceres em tempo real
```

### 5. Iniciar os serviços com 1 comando:
```bash
./start.sh --mode demo --yes
```
Ou para o ambiente de produção completo com Docker:
```bash
./start.sh --mode full --yes
```

### 6. Acessar a aplicação:
- **Painel Web (Frontend):** `http://IP_DA_VM:5173` (ou porta configurada)
- **API Swagger / Documentação:** `http://IP_DA_VM:8000/docs`
- **Neo4j Browser:** `http://IP_DA_VM:7474`
EOF

echo "================================================================="
echo "  ✔ Preparação concluída com sucesso!                            "
echo "  Pacote pronto em: ${EXPORT_DIR}/${ARCHIVE_NAME}               "
echo "  Instruções em:    ${EXPORT_DIR}/INSTRUCOES_DEPLOY_ORACLE_VM.md "
echo "================================================================="

