#!/usr/bin/env bash
# Repeated startup preserves the local emulator's in-memory cache.
set -euo pipefail
cd "$(dirname "$0")"
case "${1:-}" in
  '') ;;
  --odbrana) export SYNC_INTERVAL_MINUTES=5 ;;
  *) echo 'Upotreba: bash pokreni.sh [--odbrana]' >&2; exit 2 ;;
esac
[ "$#" -le 1 ] || { echo 'Upotreba: bash pokreni.sh [--odbrana]' >&2; exit 2; }
command -v docker >/dev/null || { echo 'Instalirajte Docker sa Compose dodatkom.' >&2; exit 1; }
command -v timeout >/dev/null || { echo 'Instalirajte GNU coreutils (timeout), pa ponovite.' >&2; exit 1; }
step() { bash scripts/run-step.sh "$@"; }
step 20 'Docker servis' 'Pokrenite Docker, pa ponovite bash pokreni.sh.' docker info >/dev/null
step 20 'Docker Compose' 'Instalirajte Compose v2 dodatak.' docker compose version >/dev/null
[ -s .env ] || { echo 'Kopirajte .env.example u .env i lokalno upišite svoj OCM_API_KEY.' >&2; exit 1; }
# The secret checker validates the key without displaying its value.
step 60 'Lokalni ključ i Git' 'Popunite OCM_API_KEY u .env; ključ nikada ne šaljite u poruci.' bash scripts/check-no-secrets.sh
for port in 4566 4577; do
  owners=$(step 20 "Vlasnik porta $port" 'Proverite docker ps i zaustavite staro okruženje.' docker ps --filter "publish=$port" --format '{{.Label "com.docker.compose.project"}}' | sed '/^>>> /d; /^$/d')
  foreign=$(printf '%s\n' "$owners" | sed '/^ev-punjaci$/d; /^$/d')
  if [ -n "$foreign" ] || { [ -z "$owners" ] && (echo >"/dev/tcp/127.0.0.1/$port") 2>/dev/null; }; then
    echo "Port $port je zauzet drugim programom. Proverite docker ps; za stari projekat: docker compose -p hello-lambda down. Zatim ponovite pokretanje." >&2
    exit 1
  fi
done
step 180 'Pokretanje MiniStack/StackDeck' 'Proverite docker compose logs --tail=80; zatim ponovite pokretanje.' docker compose up -d --wait --wait-timeout 120
fingerprint=$(sha256sum package-lock.json package.json)
if [ ! -f node_modules/.install.sha256 ] || [ "$(cat node_modules/.install.sha256)" != "$fingerprint" ]; then
  step 600 'Instalacija zaključanih paketa' 'Proverite internet i slobodan prostor; ponovite bash pokreni.sh.' ./bin/npm ci
  printf '%s\n' "$fingerprint" > node_modules/.install.sha256
else
  echo 'Zavisnosti su već instalirane za ovu konfiguraciju.'
fi
echo "Sinhronizacija: ${SYNC_INTERVAL_MINUTES:-60} minuta."
# bin/npm deploy also applies and verifies the emulator concurrency workaround.
step 300 'Postavljanje resursa i concurrency=1' 'Proverite docker compose logs --tail=80 i ponovite bash pokreni.sh.' ./bin/npm run deploy
step 120 'Prva sinhronizacija' 'Proverite internet, ključ i ./bin/npm run logs -- syncChargers; zatim ponovite pokretanje.' ./bin/npm run invoke -- syncChargers --data '{}'
step 120 'Postavljanje sajta i puna adresa' 'Proverite MiniStack i ponovite bash pokreni.sh.' ./bin/npm run upload
