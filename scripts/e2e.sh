#!/usr/bin/env bash
# Test the deployed S3/API origins; no host Node or browser installation.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p test-results playwright-report
E2E_SITE_URL=$(./bin/npm run url | sed -n '/^http:/p' | tail -1)
test -n "$E2E_SITE_URL"
PLAYWRIGHT_RUN_ID=$(date +%Y%m%d-%H%M%S-%N)
export E2E_SITE_URL PLAYWRIGHT_RUN_ID
docker compose --profile e2e run --rm e2e ./node_modules/.bin/playwright test "$@"
