#!/usr/bin/env bash
# ══════════════════════════════════════════════════════════════════════
#  BR-ACC Audit: boot com um comando
#
#  ./start.sh                     menu interativo (Demo / Completo / Só subir)
#  ./start.sh --mode demo|full|up [--yes]   sem perguntas (CI, servidor, banca)
#  ./start.sh stop | logs [svc] | status | reset demo|full | help
# ══════════════════════════════════════════════════════════════════════
set -Eeuo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

ENV_FILE=".env"
ENV_EXAMPLE=".env.example"
STATE_DIR=".bracc"

FULL_DATA_DIR="./infra/neo4j/data"
DEMO_DATA_DIR="./infra/neo4j/data-demo"
FULL_SNAP_DIR="./api/data/snapshots"
DEMO_SNAP_DIR="./api/data/snapshots-demo"
FULL_BUNDLE_DIR="./data/bundles/full"
DEMO_BUNDLE_DIR="./infra/bundles/demo"
SEED_FILE="./infra/scripts/seed-dev.cypher"

API_URL="http://localhost:8000"
FRONT_URL="http://localhost:3000"
NEO4J_CONTAINER="bracc-neo4j"

JWT_PLACEHOLDER="change-me-generate-with-openssl-rand-hex-32"
ASSUME_YES=false
REQUESTED_MODE=""

# ── Saída ─────────────────────────────────────────────────────────────
if [[ -t 1 && -z "${NO_COLOR:-}" ]]; then
  C_B=$'\e[1m'; C_DIM=$'\e[2m'; C_G=$'\e[32m'; C_Y=$'\e[33m'; C_R=$'\e[31m'; C_C=$'\e[36m'; C_0=$'\e[0m'
else
  C_B=""; C_DIM=""; C_G=""; C_Y=""; C_R=""; C_C=""; C_0=""
fi
info() { printf '  %s›%s %s\n' "$C_C" "$C_0" "$*"; }
ok()   { printf '  %s✔%s %s\n' "$C_G" "$C_0" "$*"; }
warn() { printf '  %s⚠%s %s\n' "$C_Y" "$C_0" "$*" >&2; }
die()  { printf '\n  %s✖ %s%s\n\n' "$C_R" "$*" "$C_0" >&2; exit 1; }
trap 'die "Falhou na linha $LINENO: $BASH_COMMAND"' ERR

is_interactive() { [[ -t 0 && "$ASSUME_YES" == false ]]; }

ask() {  # ask "pergunta" "padrão" -> resposta em stdout
  local prompt="$1" default="${2:-}" reply=""
  if is_interactive; then
    read -r -p "  ${prompt} [${default}]: " reply </dev/tty || true
  fi
  printf '%s' "${reply:-$default}"
}

confirm() {  # confirm "pergunta" -> 0 se sim
  [[ "$ASSUME_YES" == true ]] && return 0
  is_interactive || return 1
  local reply
  read -r -p "  $1 (s/N): " reply </dev/tty || true
  [[ "$reply" =~ ^[sSyY]$ ]]
}

banner() {
  printf '\n%s' "$C_C$C_B"
  cat <<'EOF'
  ██████╗ ██████╗        █████╗  ██████╗ ██████╗
  ██╔══██╗██╔══██╗      ██╔══██╗██╔════╝██╔════╝
  ██████╔╝██████╔╝█████╗███████║██║     ██║
  ██╔══██╗██╔══██╗╚════╝██╔══██║██║     ██║
  ██████╔╝██║  ██║      ██║  ██║╚██████╗╚██████╗
  ╚═════╝ ╚═╝  ╚═╝      ╚═╝  ╚═╝ ╚═════╝ ╚═════╝
EOF
  printf '%s  %sAuditoria de Contratações Públicas em Grafos%s\n\n' "$C_0" "$C_DIM" "$C_0"
}

# ── .env ──────────────────────────────────────────────────────────────
env_get() {
  [[ -f "$ENV_FILE" ]] || return 0
  grep -E "^$1=" "$ENV_FILE" | tail -n 1 | cut -d '=' -f2- | sed -e 's/^"//' -e 's/"$//' -e "s/^'//" -e "s/'$//"
}

env_has() { grep -qE "^$1=" "$ENV_FILE" 2>/dev/null; }

env_set() {  # substitui ou acrescenta KEY=VALUE preservando o resto do arquivo
  local tmp
  tmp="$(mktemp)"
  K="$1" V="$2" awk 'BEGIN { k = ENVIRON["K"]; v = ENVIRON["V"] }
    index($0, k "=") == 1 { if (!done) print k "=" v; done = 1; next }
    { print }
    END { if (!done) print k "=" v }' "$ENV_FILE" >"$tmp"
  cat "$tmp" >"$ENV_FILE"
  rm -f "$tmp"
}

gen_hex() {
  if command -v openssl >/dev/null 2>&1; then openssl rand -hex 32
  else head -c 32 /dev/urandom | od -An -tx1 | tr -d ' \n'; fi
}

gen_password() { gen_hex | cut -c1-20; }

dir_has_data() {  # existe e (não legível ou não vazio)
  local dir="$1"
  [[ -d "$dir" ]] || return 1
  [[ -r "$dir" && -x "$dir" ]] || return 0
  [[ -n "$(ls -A "$dir" 2>/dev/null)" ]]
}

ram_gb() {
  if [[ -r /proc/meminfo ]]; then
    awk '/MemTotal/ { printf "%d", $2 / 1024 / 1024 }' /proc/meminfo
  elif command -v sysctl >/dev/null 2>&1; then
    echo $(( $(sysctl -n hw.memsize) / 1024 / 1024 / 1024 ))
  else
    echo 0
  fi
}

disk_free_gb() { df -Pk . | awk 'NR == 2 { printf "%d", $4 / 1024 / 1024 }'; }

ensure_env() {
  if [[ ! -f "$ENV_FILE" ]]; then
    [[ -f "$ENV_EXAMPLE" ]] || die "Arquivo $ENV_EXAMPLE não encontrado."
    cp "$ENV_EXAMPLE" "$ENV_FILE"
    ok ".env criado a partir do .env.example"
  fi
  chmod 600 "$ENV_FILE" 2>/dev/null || true

  local key
  for key in ADMIN_PASSWORD BRACC_MODE BRACC_FULL_BUNDLE_URL BRACC_FULL_BUNDLE_SHA256; do
    env_has "$key" || env_set "$key" ""
  done
  env_has ADMIN_EMAIL || env_set ADMIN_EMAIL "admin@bracc.local"
  env_has BRACC_OPEN_BROWSER || env_set BRACC_OPEN_BROWSER "true"

  local jwt
  jwt="$(env_get JWT_SECRET_KEY)"
  if [[ -z "$jwt" || "$jwt" == "$JWT_PLACEHOLDER" || ${#jwt} -lt 32 ]]; then
    env_set JWT_SECRET_KEY "$(gen_hex)"
    ok "JWT_SECRET_KEY gerada"
  fi

  local neo_pw
  neo_pw="$(env_get NEO4J_PASSWORD)"
  if [[ -z "$neo_pw" || "$neo_pw" == "changeme" ]]; then
    if dir_has_data "$FULL_DATA_DIR" || dir_has_data "$DEMO_DATA_DIR"; then
      [[ -n "$neo_pw" ]] || die "NEO4J_PASSWORD vazia, mas já existe banco em infra/neo4j. Informe a senha usada na criação."
      warn "NEO4J_PASSWORD é a padrão ('changeme'). Mantida porque já existe banco com ela."
    else
      env_set NEO4J_PASSWORD "$(gen_hex)"
      ok "NEO4J_PASSWORD gerada (banco novo)"
    fi
  fi

  if [[ -z "$(env_get ADMIN_PASSWORD)" ]]; then
    env_set ADMIN_PASSWORD "$(gen_password)"
    ok "ADMIN_PASSWORD gerada (exibida ao final)"
  fi

  if [[ -z "$(env_get NEO4J_HEAP_MAX)" ]]; then
    local ram heap cache
    ram="$(ram_gb)"
    heap=$(( ram / 4 )); (( heap < 1 )) && heap=1; (( heap > 8 )) && heap=8
    cache=$(( ram * 35 / 100 )); (( cache < 1 )) && cache=1; (( cache > 12 )) && cache=12
    env_set NEO4J_HEAP_INITIAL "$(( (heap + 1) / 2 ))G"
    env_set NEO4J_HEAP_MAX "${heap}G"
    env_set NEO4J_PAGECACHE "${cache}G"
    ok "Memória do Neo4j ajustada à máquina (${ram} GB RAM → heap ${heap}G, pagecache ${cache}G)"
  fi

  if [[ -z "$(env_get GEMINI_API_KEY)" ]]; then
    info "GEMINI_API_KEY vazia: o Auditor Virtual com IA ficará desligado (opcional)."
  fi
}

# ── Pré-checagens ─────────────────────────────────────────────────────
port_in_use() { (exec 3<>"/dev/tcp/127.0.0.1/$1") 2>/dev/null; }

running_services() { docker compose ps --status running --services 2>/dev/null || true; }

service_for_port() {
  case "$1" in
    3000) echo frontend ;;
    8000) echo api ;;
    *) echo neo4j ;;
  esac
}

preflight() {
  command -v docker >/dev/null 2>&1 || die "Docker não encontrado. Instale em https://docs.docker.com/get-docker/"
  docker info >/dev/null 2>&1 \
    || die "Docker instalado, mas inacessível. Inicie o serviço ou rode: sudo usermod -aG docker \$USER (e reabra a sessão)."
  docker compose version >/dev/null 2>&1 || die "Docker Compose v2 não encontrado (comando 'docker compose')."
  command -v curl >/dev/null 2>&1 || die "curl é necessário. Instale com o gerenciador de pacotes do sistema."
  ok "Docker $(docker version --format '{{.Server.Version}}' 2>/dev/null) · $(docker compose version --short 2>/dev/null)"

  local running port svc busy=""
  running="$(running_services)"
  for port in 3000 8000 7474 7687; do
    svc="$(service_for_port "$port")"
    if port_in_use "$port" && ! grep -qx "$svc" <<<"$running"; then
      busy+=" $port"
    fi
  done
  [[ -z "$busy" ]] || die "Portas ocupadas por outro programa:$busy. Libere-as (veja com: ss -ltnp) e rode de novo."
  ok "Portas 3000 · 8000 · 7474 · 7687 disponíveis"
}

check_resources() {  # check_resources demo|full
  local mode="$1" ram disk min_ram min_disk
  ram="$(ram_gb)"; disk="$(disk_free_gb)"
  if [[ "$mode" == full ]]; then min_ram=12; min_disk=30; else min_ram=4; min_disk=3; fi
  (( ram >= min_ram )) || {
    [[ "$mode" == full ]] && die "Modo COMPLETO precisa de ≥ ${min_ram} GB de RAM (máquina: ${ram} GB). Use o modo DEMO."
    warn "RAM abaixo do recomendado (${ram} GB < ${min_ram} GB). Pode ficar lento."
  }
  if ! is_loaded "$mode"; then
    (( disk >= min_disk )) || die "Disco livre insuficiente: ${disk} GB (precisa de ≥ ${min_disk} GB)."
  fi
  ok "Recursos: ${ram} GB RAM · ${disk} GB livres em disco"
}

# ── Estado e modos ────────────────────────────────────────────────────
data_dir_for() { [[ "$1" == demo ]] && echo "$DEMO_DATA_DIR" || echo "$FULL_DATA_DIR"; }
snap_dir_for() { [[ "$1" == demo ]] && echo "$DEMO_SNAP_DIR" || echo "$FULL_SNAP_DIR"; }

is_loaded() {
  [[ -f "$STATE_DIR/$1.loaded" ]] && return 0
  # Legado: o banco completo já existia antes do start.sh
  [[ "$1" == full ]] && dir_has_data "$FULL_DATA_DIR/databases"
}

mark_loaded() {  # mark_loaded modo origem
  mkdir -p "$STATE_DIR"
  printf 'source=%s\nloaded_at=%s\n' "$2" "$(date -Iseconds)" >"$STATE_DIR/$1.loaded"
}

abs_path() { mkdir -p "$1" && (cd "$1" && pwd -P); }

neo4j_running() { [[ "$(docker inspect -f '{{.State.Running}}' "$NEO4J_CONTAINER" 2>/dev/null)" == true ]]; }

neo4j_data_source() {
  docker inspect -f '{{range .Mounts}}{{if eq .Destination "/data"}}{{.Source}}{{end}}{{end}}' \
    "$NEO4J_CONTAINER" 2>/dev/null || true
}

activate_mode() {  # aponta compose para as pastas do modo, com proteção contra troca acidental
  local mode="$1" data snap target current
  data="$(data_dir_for "$mode")"; snap="$(snap_dir_for "$mode")"
  target="$(abs_path "$data")"; abs_path "$snap" >/dev/null

  if neo4j_running; then
    current="$(neo4j_data_source)"
    if [[ -n "$current" && "$current" != "$target" ]]; then
      warn "O Neo4j em execução usa outra base: $current"
      warn "Trocar para o modo ${mode^^} vai reiniciar o Neo4j (conexões e ingestões ativas cairão)."
      confirm "Continuar com a troca?" || die "Cancelado. Nada foi alterado."
    fi
  fi

  env_set NEO4J_DATA_DIR "$data"
  env_set SNAPSHOTS_DIR "$snap"
  mkdir -p "$STATE_DIR"; echo "$mode" >"$STATE_DIR/last_mode"
}

choose_mode() {
  local configured last default demo_tag full_tag choice
  configured="$(env_get BRACC_MODE)"
  if [[ -n "$REQUESTED_MODE" ]]; then echo "$REQUESTED_MODE"; return; fi
  if [[ -n "$configured" ]]; then echo "$configured"; return; fi
  is_interactive || die "Sem terminal interativo: use ./start.sh --mode demo|full|up --yes (ou BRACC_MODE no .env)."

  last="$(cat "$STATE_DIR/last_mode" 2>/dev/null || true)"
  if [[ -n "$last" ]]; then default="$last"; elif is_loaded full; then default=full; else default=demo; fi
  is_loaded demo && demo_tag="${C_G}[carregado]${C_0}" || demo_tag="${C_DIM}[não carregado]${C_0}"
  is_loaded full && full_tag="${C_G}[carregado]${C_0}" || full_tag="${C_DIM}[não carregado]${C_0}"

  {
    printf '\n  %sComo você quer rodar o sistema?%s\n\n' "$C_B" "$C_0"
    printf '   %s[1] DEMO%s       Amostra do grafo para testar e apresentar %s\n' "$C_B" "$C_0" "$demo_tag"
    printf '                  %s⏱ poucos minutos · RAM ≥ 4 GB · disco ≥ 3 GB%s\n\n' "$C_DIM" "$C_0"
    printf '   %s[2] COMPLETO%s   Grafo inteiro (57 tipologias, base do TCC) %s\n' "$C_B" "$C_0" "$full_tag"
    printf '                  %s⏱ download + restore do pacote · RAM ≥ 12 GB · disco ≥ 30 GB%s\n\n' "$C_DIM" "$C_0"
    printf '   %s[3] SÓ SUBIR%s   Iniciar os containers com os dados já carregados\n' "$C_B" "$C_0"
    printf '   %s[q] Sair%s\n\n' "$C_B" "$C_0"
  } >&2

  case "$default" in demo) default=1 ;; full) default=2 ;; *) default=3 ;; esac
  choice="$(ask "Escolha" "$default")"
  case "$choice" in
    1|demo) echo demo ;;
    2|full|completo) echo full ;;
    3|up) echo up ;;
    q|Q) exit 0 ;;
    *) die "Opção inválida: $choice" ;;
  esac
}

# ── Carga de dados ────────────────────────────────────────────────────
restore_dump() {  # restore_dump pasta_com_neo4j.dump
  local dump_dir
  dump_dir="$(abs_path "$1")"
  [[ -f "$dump_dir/neo4j.dump" ]] || die "neo4j.dump não encontrado em $dump_dir"
  if neo4j_running; then
    info "Parando o Neo4j para restaurar o dump..."
    docker compose stop neo4j >/dev/null
  fi
  info "Restaurando dump do Neo4j (pode levar alguns minutos)..."
  docker compose run --rm --no-deps -T \
    -e NEO4J_PLUGINS='[]' \
    -v "$dump_dir:/dumps:ro" \
    neo4j neo4j-admin database load --from-path=/dumps --overwrite-destination=true neo4j
  ok "Dump restaurado"
}

install_bundle_snapshots() {  # install_bundle_snapshots pasta_do_pacote modo
  local src="$1/snapshots" dest
  dest="$(snap_dir_for "$2")"
  [[ -d "$src" ]] || return 0
  mkdir -p "$dest"
  cp -R "$src/." "$dest/"
  ok "Snapshots pré-computados instalados em $dest"
}

wait_neo4j_healthy() {
  local i status
  for i in $(seq 1 150); do
    status="$(docker inspect -f '{{.State.Health.Status}}' "$NEO4J_CONTAINER" 2>/dev/null || echo starting)"
    [[ "$status" == healthy ]] && return 0
    printf '\r  %s…%s Aguardando Neo4j (%ss)' "$C_DIM" "$C_0" "$(( i * 2 ))"
    sleep 2
  done
  printf '\n'
  die "Neo4j não ficou saudável em 5 min. Veja: ./start.sh logs neo4j"
}

load_demo() {
  if is_loaded demo; then ok "Base DEMO já carregada"; return; fi

  if [[ -f "$DEMO_BUNDLE_DIR/neo4j.dump" ]]; then
    restore_dump "$DEMO_BUNDLE_DIR"
    install_bundle_snapshots "$DEMO_BUNDLE_DIR" demo
    mark_loaded demo bundle
    return
  fi

  if [[ -f "$DEMO_BUNDLE_DIR/seed_demo.cypher" ]]; then
    info "Carregando seed demonstrativo ($DEMO_BUNDLE_DIR/seed_demo.cypher)..."
    docker compose up -d neo4j >/dev/null
    wait_neo4j_healthy; printf '\n'
    docker exec -i "$NEO4J_CONTAINER" cypher-shell -u neo4j -p "$(env_get NEO4J_PASSWORD)" <"$DEMO_BUNDLE_DIR/seed_demo.cypher" >/dev/null
    install_bundle_snapshots "$DEMO_BUNDLE_DIR" demo
    ok "Seed demonstrativo carregado"
    mark_loaded demo seed
    return
  fi

  warn "Pacote DEMO ($DEMO_BUNDLE_DIR/neo4j.dump) ainda não existe."
  warn "Subindo com o seed mínimo de desenvolvimento (poucas tipologias terão ocorrências)."
  docker compose up -d neo4j >/dev/null
  wait_neo4j_healthy; printf '\n'
  docker exec -i "$NEO4J_CONTAINER" cypher-shell -u neo4j -p "$(env_get NEO4J_PASSWORD)" <"$SEED_FILE" >/dev/null
  ok "Seed de desenvolvimento carregado"
  mark_loaded demo seed
}

sha256_of() {
  if command -v sha256sum >/dev/null 2>&1; then sha256sum "$1" | awk '{print $1}'
  else shasum -a 256 "$1" | awk '{print $1}'; fi
}

extract_bundle() {  # extract_bundle arquivo destino
  local file="$1" dest="$2"
  mkdir -p "$dest"
  case "$file" in
    *.tar.zst|*.tzst)
      if command -v zstd >/dev/null 2>&1; then zstd -dc "$file" | tar -x -C "$dest"
      else
        docker run --rm -v "$(abs_path "$(dirname "$file")"):/in:ro" -v "$(abs_path "$dest"):/out" alpine:3 \
          sh -c "apk add -q --no-cache zstd tar && zstd -dc '/in/$(basename "$file")' | tar -x -C /out"
      fi ;;
    *.tar.gz|*.tgz) tar -xzf "$file" -C "$dest" ;;
    *.tar) tar -xf "$file" -C "$dest" ;;
    *) die "Formato de pacote não suportado: $file (use .tar.zst, .tar.gz ou .tar)" ;;
  esac
}

load_full() {
  if is_loaded full; then ok "Base COMPLETA já carregada"; return; fi

  local url expected file actual extracted
  url="$(env_get BRACC_FULL_BUNDLE_URL)"
  expected="$(env_get BRACC_FULL_BUNDLE_SHA256)"
  if [[ -z "$url" ]]; then
    warn "BRACC_FULL_BUNDLE_URL não está definida no .env."
    warn "Ela aponta para o pacote completo (dump do Neo4j + snapshots). Pode ser uma URL ou um caminho local."
    confirm "Subir o modo COMPLETO com banco vazio mesmo assim?" || die "Defina BRACC_FULL_BUNDLE_URL no .env e rode de novo."
    return
  fi

  mkdir -p "$FULL_BUNDLE_DIR"
  if [[ -f "$url" ]]; then
    file="$url"
    ok "Usando pacote local: $file"
  else
    file="$FULL_BUNDLE_DIR/$(basename "${url%%\?*}")"
    info "Baixando pacote completo (retomável se cair)..."
    curl -fL --retry 5 --retry-delay 3 -C - -o "$file" "$url"
    ok "Download concluído: $(du -h "$file" | cut -f1)"
  fi

  if [[ -n "$expected" ]]; then
    info "Verificando integridade (SHA-256)..."
    actual="$(sha256_of "$file")"
    [[ "$actual" == "$expected" ]] || die "SHA-256 não confere (esperado $expected, obtido $actual). Apague $file e tente de novo."
    ok "Integridade verificada"
  else
    warn "BRACC_FULL_BUNDLE_SHA256 vazio: integridade não verificada."
  fi

  extracted="$FULL_BUNDLE_DIR/extracted"
  rm -rf "$extracted"
  info "Extraindo pacote..."
  extract_bundle "$file" "$extracted"
  restore_dump "$extracted"
  install_bundle_snapshots "$extracted" full
  mark_loaded full bundle
  rm -rf "$extracted"
}

# ── Subida e verificação ──────────────────────────────────────────────
wait_http() {  # wait_http nome url timeout_seg
  local name="$1" url="$2" timeout="$3" i
  for (( i = 0; i < timeout; i += 2 )); do
    if curl -fsS -o /dev/null "$url" 2>/dev/null; then
      printf '\r'; ok "$name respondendo em $url          "
      return 0
    fi
    printf '\r  %s…%s Aguardando %s (%ss)' "$C_DIM" "$C_0" "$name" "$i"
    sleep 2
  done
  printf '\n'
  die "$name não respondeu em ${timeout}s. Veja: ./start.sh logs"
}

compose_up() {
  info "Construindo e iniciando containers (a primeira vez demora mais)..."
  docker compose up -d --build --remove-orphans
  wait_neo4j_healthy; printf '\r'; ok "Neo4j saudável                         "
  wait_http "API" "$API_URL/health" 300
  wait_http "Frontend" "$FRONT_URL" 180
}

ensure_snapshots() {  # gera snapshots se o modo ainda não tiver
  local mode="$1" snap status pct
  snap="$(snap_dir_for "$mode")"
  [[ -f "$snap/atual/manifest.json" ]] && { ok "Snapshots das tipologias prontos"; return; }

  if [[ "$mode" == full ]]; then
    warn "Snapshots do modo COMPLETO ausentes. Gerá-los a partir do grafo inteiro pode levar horas."
    confirm "Iniciar a geração em segundo plano agora?" || { warn "Cards ficarão sem contagem até gerar (botão 'Atualizar' na página)."; return; }
  fi

  info "Gerando snapshots das tipologias..."
  curl -fsS -X POST "$API_URL/api/v1/tcc/snapshots/atualizar" >/dev/null \
    || { warn "Não foi possível iniciar a geração de snapshots."; return; }
  [[ "$mode" == full ]] && { ok "Geração iniciada em segundo plano (acompanhe pela página)"; return; }

  while :; do
    status="$(curl -fsS "$API_URL/api/v1/tcc/snapshots/status" 2>/dev/null || echo '{}')"
    grep -q '"running":true' <<<"$status" || break
    pct="$(grep -o '"percentage":[0-9.]*' <<<"$status" | cut -d: -f2)"
    printf '\r  %s…%s Snapshots %s%%   ' "$C_DIM" "$C_0" "${pct:-0}"
    sleep 3
  done
  printf '\r'; ok "Snapshots gerados                    "
}

open_browser() {
  [[ "$(env_get BRACC_OPEN_BROWSER)" == false ]] && return 0
  if [[ "$(uname -s)" == Darwin ]]; then open "$FRONT_URL" >/dev/null 2>&1 &
  elif [[ -n "${DISPLAY:-}${WAYLAND_DISPLAY:-}" ]] && command -v xdg-open >/dev/null 2>&1; then
    xdg-open "$FRONT_URL" >/dev/null 2>&1 &
  fi
  return 0
}

final_banner() {
  local mode="$1" label
  [[ "$mode" == demo ]] && label="DEMO (amostra)" || label="COMPLETO"
  printf '\n  %s✅ BR-ACC Audit pronto em %dm%02ds  ·  modo: %s%s\n\n' "$C_G$C_B" $(( SECONDS / 60 )) $(( SECONDS % 60 )) "$label" "$C_0"
  printf '  🌐 Frontend   %s\n' "$FRONT_URL"
  printf '  ⚙️  API        %s/docs\n' "$API_URL"
  printf '  🕸️  Neo4j      http://localhost:7474\n\n'
  printf '  👤 Login      %s  /  %s\n\n' "$(env_get ADMIN_EMAIL)" "$(env_get ADMIN_PASSWORD)"
  printf '  %sParar: ./start.sh stop · Logs: ./start.sh logs · Estado: ./start.sh status%s\n\n' "$C_DIM" "$C_0"
}

# ── Comandos ──────────────────────────────────────────────────────────
cmd_up() {
  banner
  preflight
  ensure_env

  local mode run_mode
  mode="$(choose_mode)"
  if [[ "$mode" == up ]]; then
    run_mode="$(cat "$STATE_DIR/last_mode" 2>/dev/null || true)"
    [[ -n "$run_mode" ]] || { is_loaded full && run_mode=full || run_mode=demo; }
  else
    run_mode="$mode"
  fi
  [[ "$run_mode" == demo || "$run_mode" == full ]] || die "Modo inválido: $run_mode (use demo, full ou up)"

  printf '\n'
  check_resources "$run_mode"
  activate_mode "$run_mode"

  if [[ "$mode" != up ]]; then
    [[ "$run_mode" == demo ]] && load_demo || load_full
  fi

  compose_up
  ensure_snapshots "$run_mode"
  final_banner "$run_mode"
  open_browser
}

cmd_status() {
  local last
  last="$(cat "$STATE_DIR/last_mode" 2>/dev/null || echo '-')"
  printf '\n  %sModo ativo:%s %s\n' "$C_B" "$C_0" "$last"
  is_loaded demo && ok "DEMO carregado" || info "DEMO não carregado"
  is_loaded full && ok "COMPLETO carregado" || info "COMPLETO não carregado"
  printf '\n'
  docker compose ps
  printf '\n'
  curl -fsS -o /dev/null "$API_URL/health" 2>/dev/null && ok "API ok" || warn "API fora do ar"
  curl -fsS -o /dev/null "$FRONT_URL" 2>/dev/null && ok "Frontend ok" || warn "Frontend fora do ar"
}

cmd_reset() {
  local mode="${1:-}" data typed
  [[ "$mode" == demo || "$mode" == full ]] || die "Uso: ./start.sh reset demo|full"
  data="$(data_dir_for "$mode")"
  is_interactive || die "reset exige terminal interativo."
  warn "Isto APAGA os dados do grafo do modo ${mode^^} em $data."
  [[ "$mode" == full ]] && warn "É a base completa do TCC. Só faça isso se tiver o pacote para restaurar."
  read -r -p "  Digite '$mode' para confirmar: " typed </dev/tty || true
  [[ "$typed" == "$mode" ]] || die "Cancelado."

  if neo4j_running && [[ "$(neo4j_data_source)" == "$(abs_path "$data")" ]]; then
    docker compose stop neo4j >/dev/null
  fi
  docker run --rm -v "$(abs_path "$data"):/d" alpine:3 sh -c 'rm -rf /d/* /d/.[!.]* 2>/dev/null || true'
  rm -f "$STATE_DIR/$mode.loaded"
  if [[ "$mode" == demo ]]; then rm -rf "$DEMO_SNAP_DIR"; fi
  ok "Dados do modo ${mode^^} apagados. Rode ./start.sh para carregar de novo."
}

usage() {
  cat <<EOF

  Uso: ./start.sh [comando] [opções]

  Comandos:
    (nenhum)            Menu interativo: Demo / Completo / Só subir
    stop                Para os containers (dados preservados)
    logs [serviço]      Acompanha logs (neo4j, api, frontend)
    status              Mostra modo ativo, dados carregados e saúde
    reset demo|full     Apaga os dados de um modo
    help                Esta ajuda

  Opções:
    --mode demo|full|up Escolhe o modo sem menu
    --yes, -y           Responde "sim" às confirmações (não interativo)

  Configuração: .env (criado automaticamente a partir de .env.example)

EOF
}

main() {
  local cmd="up" args=()
  while [[ $# -gt 0 ]]; do
    case "$1" in
      --mode) REQUESTED_MODE="${2:-}"; shift 2 ;;
      --mode=*) REQUESTED_MODE="${1#*=}"; shift ;;
      -y|--yes) ASSUME_YES=true; shift ;;
      -h|--help|help) cmd="help"; shift ;;
      up|stop|logs|status|reset) cmd="$1"; shift ;;
      *) args+=("$1"); shift ;;
    esac
  done

  case "$cmd" in
    up) cmd_up ;;
    stop) docker compose stop && ok "Containers parados (dados preservados)." ;;
    logs) docker compose logs -f --tail=100 "${args[@]}" ;;
    status) cmd_status ;;
    reset) cmd_reset "${args[0]:-}" ;;
    help) usage ;;
  esac
}

main "$@"
