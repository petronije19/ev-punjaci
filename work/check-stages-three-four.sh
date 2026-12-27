#!/usr/bin/env bash
# Read-only checks of unit tests, deployed cache/API and saved schedule evidence.
set -euo pipefail
cd "$(dirname "$0")/.."

docker compose --profile test run --rm test
sha256sum -c work/evidence/2026-12-26-51-formatted-test-hashes.sha256
sha256sum -c work/evidence/2026-12-27-17-sync-formatted-hashes.sha256
sha256sum -c work/evidence/2026-12-27-27-api-test-hashes.sha256
docker compose exec -T ministack python - 60 < work/probes/check-sync-runtime.py
docker compose exec -T ministack python - < work/probes/check-permissions.py
docker compose exec -T ministack python - < work/probes/check-api-runtime.py
# Inspect the completed historical observation; never invoke or wait ten minutes.
grep '^AUTOMATIC ' work/evidence/2026-12-27-19-two-automatic-runs.txt
grep '^interval_seconds 300.02 rule rate(5 minutes)' work/evidence/2026-12-27-19-two-automatic-runs.txt
grep '^exit=0$' work/evidence/2026-12-27-19-two-automatic-runs.txt
bash scripts/check-no-secrets.sh
git status -sb
git --no-pager log -4 --format='%h %s'
echo 'stages3/4 checks passed'
