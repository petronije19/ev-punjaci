#!/usr/bin/env bash
# Temporary stage review. A permanent full-project check belongs to stage7.
set -euo pipefail
cd "$(dirname "$0")/.."

if [ "${1:-}" != "--run" ]; then
  evidence="work/evidence/$(date +%Y-%m-%d-%H%M%S)-student-stage-five.txt"
  test ! -e "$evidence"
  set +e
  bash "$0" --run 2>&1 | tee "$evidence"
  result=${PIPESTATUS[0]}
  printf '\nexit=%s\n' "$result" | tee -a "$evidence"
  echo "Dokaz: $evidence"
  exit "$result"
fi

docker compose --profile test run --rm test
./bin/npm test
sha256sum -c work/evidence/2026-12-26-51-formatted-test-hashes.sha256
sha256sum -c work/evidence/2026-12-27-17-sync-formatted-hashes.sha256
sha256sum -c work/evidence/2026-12-27-27-api-test-hashes.sha256
sha256sum -c work/evidence/2026-12-27-41-review-test-hashes.sha256
sha256sum -c work/evidence/2026-12-27-55-page-test-hashes.sha256
sha256sum -c work/evidence/2026-12-27-64-website-url-test-hash.sha256
sha256sum -c work/evidence/2026-12-27-69-browser-check-hash.sha256
sha256sum -c work/evidence/2026-12-27-76-indjija-browser-hash.sha256

docker compose exec -T ministack python - 60 < work/probes/check-sync-runtime.py
docker compose exec -T ministack python - < work/probes/check-permissions.py
docker compose exec -T ministack python - < work/probes/check-api-runtime.py
docker compose exec -T ministack python - < work/probes/check-website-runtime.py

# The browser uses existing developer tools, not application dependencies.
node -e 'if (typeof WebSocket !== "function") process.exit(1)'
if ! node -e 'fetch("http://127.0.0.1:9225/json/version").catch(()=>process.exit(1))'; then
  browser=$(command -v google-chrome || command -v chromium || true)
  if [ -z "$browser" ]; then
    echo 'Za browser proveru potreban je lokalni Chrome ili Chromium.' >&2
    exit 1
  fi
  profile=$(mktemp -d /tmp/ev-stage-five-browser.XXXXXX)
  "$browser" --headless=new --remote-debugging-port=9225 --user-data-dir="$profile" \
    --no-first-run --no-default-browser-check --disable-dev-shm-usage --no-sandbox \
    --host-resolver-rules='MAP *.localhost 127.0.0.1' about:blank > "$profile/browser.log" 2>&1 &
  browser_pid=$!
  trap 'kill "$browser_pid" 2>/dev/null || true' EXIT
  for attempt in $(seq 1 40); do
    if node -e 'fetch("http://127.0.0.1:9225/json/version").catch(()=>process.exit(1))' 2>/dev/null; then
      break
    fi
    sleep 0.25
  done
fi
site_url=$(./bin/npm run url | sed -n '/^http:/p' | tail -1)
test -n "$site_url"
shots=$(mktemp -d /tmp/ev-stage-five-screenshots.XXXXXX)
node work/browser/check-page.mjs "$site_url" "$shots"
node work/browser/check-indjija.mjs "$site_url" "$shots/indjija-popup.png"
node work/browser/screenshots.mjs "$site_url" "$shots/stable"
bash scripts/check-no-secrets.sh
git status -sb
echo "$site_url"
echo 'Provera faze5 je prošla.'
