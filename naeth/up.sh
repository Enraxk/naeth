#!/usr/bin/env bash
# up.sh — levanta Naeth como módulo `memory` de CENIT en el nodo Linux `finally` (Paso 8.3).
# Equivalente del up.ps1 de Windows: inyecta los secretos del núcleo (CENIT_DB_PASSWORD,
# OIDC_*) desde SOPS al vuelo, sin escribirlos nunca en disco.
#
#   ./up.sh [--build]   levanta (--build reconstruye la imagen)
#   ./up.sh --down      baja
#
# En este nodo corren `api`, `worker` y `viewer`:
#   - `db` es la Postgres VIEJA de Naeth (pre-CENIT); los datos viven en modules-db del núcleo.
#   - `viewer` se añadió el 2026-07-28 para que el visor sobreviva al apagado del PC: hasta
#     entonces `naeth-visor.enraxk.dev` estaba anclado al túnel del PC y daba Error 1033 en
#     cuanto se apagaba. Va con el override `docker-compose.finally.yml`, que le quita el
#     `--reload` y la publicación del puerto (ver allí por qué ninguna de las dos es cosmética).
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cenit="${CENIT_REPO:-/opt/cenit}"
cd "$here"

SERVICES="api worker viewer"
COMPOSE="-f docker-compose.yml -f docker-compose.finally.yml"

if [ "${1:-}" = "--down" ]; then
    docker compose $COMPOSE down
    exit 0
fi

[ -d "$cenit/secrets" ] || { echo "up.sh: no encuentro el repo de CENIT en $cenit (usa CENIT_REPO=...)" >&2; exit 1; }

# shellcheck disable=SC1091
. "$cenit/core/lib/sops-env.sh"
sops_export "$cenit/secrets/cenit-data.enc.env"     # CENIT_DB_PASSWORD
sops_export "$cenit/secrets/naeth-oidc.enc.env"     # OIDC_CLIENT_ID / OIDC_CLIENT_SECRET
sops_export "$cenit/secrets/naeth-viewer-gate.enc.env"  # NAETH_VIEWER_GATE (F0b, 16/12/2026)
unset SOPS_AGE_KEY

# Host público. Es el MISMO en ambos nodos (memory.enraxk.dev): el connector móvil (8.6)
# hace que producción apunte al líder, así que el base_url no cambia al alternar y el módulo
# no necesita reconfigurarse en cada transición. (En 8.3 esto era memory-finally, el andamio
# del staging; desde P3 el VPS sirve el host de producción.)
export OAUTH_BASE_URL="${OAUTH_BASE_URL:-https://memory.enraxk.dev}"
export ASSETS_PATH="${ASSETS_PATH:-/var/lib/cenit/assets}"
mkdir -p "$ASSETS_PATH"

if [ "${1:-}" = "--build" ]; then
    docker compose $COMPOSE build $SERVICES
fi
docker compose $COMPOSE up -d $SERVICES

unset CENIT_DB_PASSWORD OIDC_CLIENT_ID OIDC_CLIENT_SECRET NAETH_VIEWER_GATE
echo "Naeth (módulo memory) levantado en este nodo. base_url=$OAUTH_BASE_URL"
