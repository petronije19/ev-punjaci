#!/usr/bin/env bash
# Bring up the local project without resetting MiniStack's in-memory state.
set -euo pipefail
cd "$(dirname "$0")"

command -v docker >/dev/null || { echo 'Instalirajte Docker sa Compose.' >&2; exit 1; }
if ! docker info >/dev/null 2>&1; then
  echo 'Pokrenite Docker, pa ponovite ovu komandu.' >&2
  exit 1
fi
if [ ! -s .env ]; then
  echo 'Napravite .env iz .env.example i lokalno upišite svoj OCM ključ.' >&2
  exit 1
fi
bash scripts/check-no-secrets.sh
docker compose up -d --wait
./bin/npm ci
# bin/npm also applies and verifies the local concurrency workaround.
./bin/npm run deploy
./bin/npm run invoke -- syncChargers
./bin/npm run upload
