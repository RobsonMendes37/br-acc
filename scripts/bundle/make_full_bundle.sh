#!/usr/bin/env bash
# ══════════════════════════════════════════════════════════════════════
#  BR-ACC: Empacotador do Pacote COMPLETO (Dump Neo4j + Snapshots)
#
#  Uso:
#    ./scripts/bundle/make_full_bundle.sh [diretório_saída] [--force]
# ══════════════════════════════════════════════════════════════════════
set -Eeuo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT_DIR"

OUT_DIR="${1:-$ROOT_DIR/data/bundles/full}"
FORCE=false
for arg in "$@"; do
  [[ "$arg" == "--force" || "$arg" == "-f" ]] && FORCE=true
done

C_B=$'\e[1m'; C_G=$'\e[32m'; C_Y=$'\e[33m'; C_R=$'\e[31m'; C_C=$'\e[36m'; C_0=$'\e[0m'
info() { printf '  %s›%s %s\n' "$C_C" "$C_0" "$*"; }
ok()   { printf '  %s✔%s %s\n' "$C_G" "$C_0" "$*"; }
warn() { printf '  %s⚠%s %s\n' "$C_Y" "$C_0" "$*" >&2; }
die()  { printf '\n  %s✖ %s%s\n\n' "$C_R" "$*" "$C_0" >&2; exit 1; }

# Checagem de ingestão em andamento
ingest_pids="$(pgrep -f "download_pncp|enriquecer|download_contratos|runner_" || true)"
if [[ -n "$ingest_pids" ]]; then
  warn "Processos de ingestão de dados estão rodando em background (PIDs: $ingest_pids)."
  warn "Parar o Neo4j agora pode interromper cargas em progresso."
  if [[ "$FORCE" == false ]]; then
    read -r -p "  Deseja parar o Neo4j mesmo assim para gerar o dump? (s/N): " reply </dev/tty || reply="n"
    [[ "$reply" =~ ^[sSyY]$ ]] || die "Operação cancelada pelo usuário."
  fi
fi

mkdir -p "$OUT_DIR"
TEMP_DIR="$(mktemp -d -p "$OUT_DIR" tmp-bundle-XXXXXX)"
cleanup() { rm -rf "$TEMP_DIR"; }
trap cleanup EXIT

DATE_TAG="$(date +%Y%m%d_%H%M%S)"
ARCHIVE_NAME="bracc-full-${DATE_TAG}.tar.zst"
DUMP_DIR="$TEMP_DIR/dump"
mkdir -p "$DUMP_DIR" "$TEMP_DIR/snapshots"

NEO4J_WAS_RUNNING=false
if docker compose ps neo4j --status running -q 2>/dev/null | grep -q .; then
  NEO4J_WAS_RUNNING=true
  info "Parando o serviço Neo4j para gerar dump consistente..."
  docker compose stop neo4j
fi

info "Executando dump do banco de dados Neo4j..."
docker compose run --rm --no-deps -T \
  -e NEO4J_PLUGINS='[]' \
  -v "$DUMP_DIR:/dumps" \
  neo4j neo4j-admin database dump neo4j --to-path=/dumps --overwrite-destination=true

[[ -f "$DUMP_DIR/neo4j.dump" ]] || die "Falha ao gerar neo4j.dump"
ok "Dump do Neo4j concluído: $(du -h "$DUMP_DIR/neo4j.dump" | cut -f1)"

# Copiar snapshots pré-computados
SNAPSHOTS_SOURCE="./api/data/snapshots"
if [[ -d "$SNAPSHOTS_SOURCE" ]]; then
  info "Copiando snapshots das tipologias..."
  cp -R "$SNAPSHOTS_SOURCE/." "$TEMP_DIR/snapshots/"
  ok "Snapshots incluídos"
else
  warn "Diretório $SNAPSHOTS_SOURCE não encontrado; pacote sem snapshots."
fi

# Criar manifest.json
info "Gerando manifest.json..."
DUMP_SHA256="$(sha256sum "$DUMP_DIR/neo4j.dump" | awk '{print $1}')"
NEO4J_VERSION="$(docker compose run --rm --no-deps -T neo4j neo4j --version 2>/dev/null || echo '5-community')"

cat <<EOF > "$TEMP_DIR/manifest.json"
{
  "name": "bracc-full",
  "created_at": "$(date -Iseconds)",
  "neo4j_version": "$NEO4J_VERSION",
  "dump_file": "dump/neo4j.dump",
  "dump_sha256": "$DUMP_SHA256",
  "has_snapshots": $( [[ -d "$SNAPSHOTS_SOURCE" ]] && echo "true" || echo "false" )
}
EOF
ok "Manifest gerado"

info "Compactando pacote completo com zstd ($ARCHIVE_NAME)..."
tar -C "$TEMP_DIR" -cf - . | zstd -T0 -12 > "$OUT_DIR/$ARCHIVE_NAME"
FINAL_SHA256="$(sha256sum "$OUT_DIR/$ARCHIVE_NAME" | awk '{print $1}')"
echo "$FINAL_SHA256  $ARCHIVE_NAME" > "$OUT_DIR/$ARCHIVE_NAME.sha256"

# Reiniciar Neo4j se estava ativo antes
if [[ "$NEO4J_WAS_RUNNING" == true ]]; then
  info "Reiniciando o Neo4j..."
  docker compose up -d neo4j
fi

ok "Pacote COMPLETO criado com sucesso:"
printf "  📦 Arquivo: %s (%s)\n" "$OUT_DIR/$ARCHIVE_NAME" "$(du -h "$OUT_DIR/$ARCHIVE_NAME" | cut -f1)"
printf "  🔑 SHA-256: %s\n" "$FINAL_SHA256"
printf "  ℹ️  Atualize no seu .env:\n"
printf "     BRACC_FULL_BUNDLE_URL=%s\n" "$OUT_DIR/$ARCHIVE_NAME"
printf "     BRACC_FULL_BUNDLE_SHA256=%s\n\n" "$FINAL_SHA256"
