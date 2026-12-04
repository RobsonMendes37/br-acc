# Instruções de Instalação e Deploy do BR-ACC na Oracle VM

Este pacote permite inicializar o BR-ACC na VM da Oracle com todos os índices e
apontamentos das 86 trilhas pré-calculados, sem necessidade de transferir 50 GB de CSVs brutos.

## Passo a Passo na Máquina Virtual (Oracle Cloud):

### 1. Clonar o repositório oficial do GitHub na VM:
```bash
git clone https://github.com/RobsonMendes37/br-acc.git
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
