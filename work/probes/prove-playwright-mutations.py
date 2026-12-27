"""Temporarily break three behaviors, require failure, and always restore bytes."""

if not __debug__:
    raise RuntimeError("Runtime checks require PYTHONOPTIMIZE=0")

from pathlib import Path
import subprocess
import sys


def record(name, command):
    return subprocess.run([sys.executable, '/tmp/ev-record-command.py', name, *command])


mutations = [
    ('99', 'html', 'web/charger-view.js', 'title.textContent = valueLabel(charger.title);',
     'title.innerHTML = valueLabel(charger.title);', 'controlled missing data'),
    ('100', 'verification', 'web/charger-view.js',
     'return value === true ? "Da" : value === false ? "Ne" : "N/A";',
     'return value === true ? "Da" : "N/A";', 'controlled missing data'),
    ('101', 'stale', 'web/app.js', 'if (request !== latestRequest) return;',
     '// Mutated: older requests may overwrite the current result.', 'controlled slow older'),
]
for number, name, filename, before, after, pattern in mutations:
    path = Path(filename)
    original = path.read_bytes()
    try:
        source = original.decode()
        assert source.count(before) == (2 if name == 'stale' else 1)
        path.write_text(source.replace(before, after))
        result = record(f'2026-12-27-{number}-mutation-{name}-upload.txt',
                        ['./bin/npm', 'run', 'upload'])
        assert result.returncode == 0
        evidence = f'2026-12-27-{number}-mutation-{name}-RED.txt'
        result = record(evidence, ['bash', 'scripts/e2e.sh', '--project=racunar',
                                   '--grep', pattern])
        assert result.returncode != 0, f'Mutation {name} was not detected'
        assert '1 failed' in Path('work/evidence', evidence).read_text(), name
        print(name, 'mutation detected', flush=True)
    finally:
        path.write_bytes(original)
        result = record(f'2026-12-27-{number}-mutation-{name}-restore.txt',
                        ['./bin/npm', 'run', 'upload'])
        assert result.returncode == 0
