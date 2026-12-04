# ══════════════════════════════════════════════════════════════════════
#  BR-ACC Audit: Boot com um comando para Windows (PowerShell)
# ══════════════════════════════════════════════════════════════════════
[CmdletBinding()]
param (
    [string]$Mode = "demo",
    [switch]$Yes
)

$ErrorActionPreference = "Stop"

Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "  BR-ACC Audit - Auditoria de Contratacoes Publicas em Grafos  " -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan

# 1. Verificar se Docker esta instalado e rodando
if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    Write-Host "`n[ERRO] Docker nao encontrado!" -ForegroundColor Red
    Write-Host "Por favor, instale o Docker Desktop: https://docs.docker.com/desktop/setup/install/windows-install/" -ForegroundColor Yellow
    exit 1
}

try {
    docker info | Out-Null
} catch {
    Write-Host "`n[ERRO] O servico do Docker Desktop nao esta respondendo." -ForegroundColor Red
    Write-Host "Inicie o Docker Desktop no Windows e execute novamente este script." -ForegroundColor Yellow
    exit 1
}

# 2. Se Git Bash ou WSL estiver disponivel, podemos executar o start.sh completo
$bashCmd = Get-Command bash -ErrorAction SilentlyContinue
if ($bashCmd) {
    Write-Host "`n[INFO] Executando pipeline inteligente via Bash..." -ForegroundColor Green
    $argsList = @("start.sh")
    if ($Mode) { $argsList += "--mode", $Mode }
    if ($Yes) { $argsList += "--yes" }
    & bash @argsList
    exit $LASTEXITCODE
}

# 3. Fallback nativo do PowerShell para Docker Compose
Write-Host "`n[INFO] Inicializando servicos via Docker Compose..." -ForegroundColor Green

if (-not (Test-Path ".env")) {
    if (Test-Path ".env.example") {
        Copy-Item ".env.example" ".env"
        Write-Host "Arquivo .env criado a partir de .env.example" -ForegroundColor Green
    }
}

docker compose up -d

Write-Host "`n[SUCESSO] BR-ACC Audit em execucao!" -ForegroundColor Green
Write-Host "Frontend:  http://localhost:3000" -ForegroundColor Cyan
Write-Host "API/Docs:  http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host "Neo4j:     http://localhost:7474" -ForegroundColor Cyan

Start-Process "http://localhost:3000"
