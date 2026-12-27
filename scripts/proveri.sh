#!/usr/bin/env bash
# Run local provisioning and every automated check without host installations.
set -euo pipefail
cd "$(dirname "$0")/.."
if [ "${1:-}" != "--run" ]; then
  evidence="work/evidence/$(date +%Y-%m-%d-%H%M%S)-student-check.txt"
  test ! -e "$evidence"
  set +e
  bash "$0" --run 2>&1 | tee "$evidence"
  result=${PIPESTATUS[0]}
  printf '\nexit=%s\n' "$result" | tee -a "$evidence"
  echo "Dokaz: $evidence"
  exit "$result"
fi
bash pokreni.sh
docker compose --profile test build test
docker compose --profile test run --rm test
./bin/npm test
docker compose exec -T -e PYTHONOPTIMIZE=0 ministack python - 60 < work/probes/check-sync-runtime.py
docker compose exec -T -e PYTHONOPTIMIZE=0 ministack python - < work/probes/check-permissions.py
docker compose exec -T -e PYTHONOPTIMIZE=0 ministack python - < work/probes/check-api-runtime.py
docker compose exec -T -e PYTHONOPTIMIZE=0 ministack python - < work/probes/check-website-runtime.py
docker compose exec -T -e PYTHONOPTIMIZE=0 ministack python - < work/probes/check-details-runtime.py
bash scripts/e2e.sh
bash scripts/check-no-secrets.sh
echo 'Sve provere su prošle.'
