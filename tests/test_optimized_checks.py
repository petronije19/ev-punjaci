"""Operational checks must reject wrong values even with Python optimization."""
from pathlib import Path
import os
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def test_concurrency_mismatch_is_rejected_under_optimize_two():
    script = (ROOT / 'scripts/set-local-concurrency.sh').read_text()
    code = script.split("<<'PY'\n", 1)[1].split('\nPY', 1)[0]
    with tempfile.TemporaryDirectory() as directory:
        Path(directory, 'boto3.py').write_text('''
class Client:
    def put_function_concurrency(self, **kwargs): pass
    def get_function_concurrency(self, **kwargs): return {'ReservedConcurrentExecutions': 2}
def client(*args, **kwargs): return Client()
''')
        result = subprocess.run([sys.executable, '-OO', '-c', code], cwd=directory,
                                env=dict(os.environ, PYTHONPATH=directory),
                                capture_output=True, text=True)
    assert result.returncode != 0
    assert 'Concurrency check failed' in result.stderr
