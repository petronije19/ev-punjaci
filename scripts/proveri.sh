#!/usr/bin/env bash
# Run provisioning and all checks; diagnostics are local and never tracked.
set -euo pipefail
cd "$(dirname "$0")/.."
if [ "${1:-}" != "--run" ]; then
  mkdir -p test-results/checks
  evidence="test-results/checks/$(date +%Y-%m-%d-%H%M%S-%N).txt"
  set +e
  bash "$0" --run 2>&1 | tee "$evidence"
  result=${PIPESTATUS[0]}
  printf '\nexit=%s\n' "$result" | tee -a "$evidence"
  echo "Dokaz: $evidence"
  exit "$result"
fi
step() { bash scripts/run-step.sh "$@"; }
step 1500 'Kompletno pokretanje' 'Pratite prethodnu poruku; zatim ponovite bash scripts/proveri.sh.' bash pokreni.sh
step 300 'Izgradnja Python test slike' 'Proverite internet i Docker; ponovite proveru.' docker compose --profile test build test
step 180 'Python i operativni testovi' 'Pregledajte pad testa u ovom dokazu.' docker compose --profile test run --rm test
step 120 'Node testovi' 'Pregledajte pad testa u ovom dokazu.' ./bin/npm test
for probe in sync-runtime permissions api-runtime website-runtime details-runtime; do
  step 120 "Runtime provera: $probe" 'Proverite da aplikacija radi i pregledajte grešku.' docker compose exec -T ministack python - 60 < "scripts/probes/check-$probe.py"
done
step 600 'Pregledač: računar i telefon' 'Pregledajte trag i sliku u test-results i HTML u playwright-report.' bash scripts/e2e.sh
step 60 'Ključ kroz celu Git istoriju' 'Ako je ključ otkriven, napravite novi; ne objavljujte dokaz sa ključem.' bash scripts/check-no-secrets.sh
echo 'Sve provere su prošle.'
