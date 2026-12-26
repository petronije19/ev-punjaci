#!/usr/bin/env bash
# Checks repository preparation only; application tests begin in the next stage.
set -euo pipefail
cd "$(dirname "$0")/../.."

docker info --format 'Docker server: {{.ServerVersion}}'
docker compose version
docker compose ps

docker compose exec -T ministack python -c '
import urllib.request
with urllib.request.urlopen("http://localhost:4566/_ministack/health", timeout=5) as response:
    print("MiniStack:", response.read().decode())
with urllib.request.urlopen("http://stackdeck:4577", timeout=5) as response:
    assert response.status == 200
    print("StackDeck HTTP:", response.status)
'

git status -sb
git config --local --get user.name
git config --local --get user.email
git check-ignore -v .env .serverless/x node_modules/x ev-punjaci-agent-kit.zip POCNI-OVDE.md

python3 - <<'PY'
from pathlib import Path
import subprocess
text = Path('AGENTS.md').read_text()
assert text.count('AI use is allowed according to') == 1
assert 'Do not claim that AI use is allowed or forbidden' not in text
assert 'The student asks the lecturers and answers' not in text
assert subprocess.check_output(['git', 'config', '--local', '--get', 'user.name'], text=True).strip() == 'Petar Popović'
assert subprocess.check_output(['git', 'config', '--local', '--get', 'user.email'], text=True).strip() == '147427595+petronije19@users.noreply.github.com'
tracked = set(subprocess.check_output(['git', 'ls-files'], text=True).splitlines())
assert not any(p == '.env' or p.startswith(('.serverless/', 'node_modules/')) or p in {'ev-punjaci-agent-kit.zip', 'POCNI-OVDE.md'} for p in tracked)
print('Identity, ignored artifacts and replacement AI rule: OK')
PY

bash scripts/check-no-secrets.sh
printf '%s\n' 'Baseline checks completed; application functionality is not tested here.'
