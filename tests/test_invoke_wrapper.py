"""Pass one explicit payload to Serverless, including direct wrapper use."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def test_invoke_has_exactly_one_payload_for_implicit_and_explicit_input():
    script = json.loads((ROOT / 'package.json').read_text())['scripts']['invoke']
    with tempfile.TemporaryDirectory() as directory:
        wrapper = Path(directory, 'npm')
        shutil.copy(ROOT / 'bin/npm', wrapper)
        runner = Path(directory, '_run')
        runner.write_text('#!/bin/sh\nprintf "%s\\n" "$@"\n')
        runner.chmod(0o755)
        for extra in ([], ['--data', '{}'], ['--data', '{"custom":true}']):
            result = subprocess.run(['sh', str(wrapper), 'run', 'invoke', '--', 'syncChargers', *extra],
                                    capture_output=True, text=True, check=True)
            args = result.stdout.splitlines()
            assert args.count('--data') + script.split().count('--data') == 1
            if extra:
                assert args[-1] == extra[-1]
