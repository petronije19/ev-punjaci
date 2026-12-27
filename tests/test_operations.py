"""Exercise shell entry points with an open stdin and controlled Docker commands."""
import ast
import os
from pathlib import Path
import shutil
import signal
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class StartupTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        for name in ('scripts', 'bin', 'fake-bin', 'node_modules'):
            (self.root / name).mkdir()
        shutil.copy(ROOT / 'pokreni.sh', self.root)
        for name in ('run-step.sh',):
            source = ROOT / 'scripts' / name
            if source.exists():
                shutil.copy(source, self.root / 'scripts')
        (self.root / '.env').write_text('OCM_API_KEY=example-test-value\n')
        (self.root / 'package-lock.json').write_text('{}')
        (self.root / 'package.json').write_text('{}')
        (self.root / 'scripts/check-no-secrets.sh').write_text('exit 0\n')
        self.executable('fake-bin/docker', '''#!/bin/bash
printf '%s\n' "$*" >> "$CALLS"
case "$*" in
  'info') exit 0;;
  'compose version'*) exit 0;;
  'ps '*) exit 0;;
esac
exit 0
''')
        self.executable('bin/npm', '''#!/bin/bash
printf '%s\n' "$*" >> "$CALLS"
if [[ "$*" == *'invoke'* ]]; then
  if [[ "$*" != *'--data {}'* ]]; then cat >/dev/null; fi
fi
if [[ "$*" == 'ci' ]]; then mkdir -p node_modules; fi
if [[ "$*" == 'run upload' ]]; then echo 'http://test.localhost/index.html?api=test'; fi
''')
        self.environment = dict(os.environ, PATH=str(self.root / 'fake-bin') + ':' + os.environ['PATH'],
                                CALLS=str(self.root / 'calls'))

    def executable(self, name, text):
        path = self.root / name
        path.write_text(text)
        path.chmod(0o755)

    def start(self, *arguments):
        return subprocess.Popen(['bash', 'pokreni.sh', *arguments], cwd=self.root,
                                env=self.environment, stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                text=True, start_new_session=True)

    def finish(self, process, timeout=4):
        try:
            process.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            os.killpg(process.pid, signal.SIGKILL)
            process.wait()
            self.fail('startup timed out with open stdin at invoke (missing explicit data)')
        finally:
            process.stdin.close()
        output = process.stdout.read()
        process.stdout.close()
        return process.returncode, output

    def test_open_stdin_does_not_block_first_sync(self):
        code, output = self.finish(self.start())
        self.assertEqual(code, 0, output)
        self.assertIn('run invoke -- syncChargers --data {}', (self.root / 'calls').read_text())

    def test_repeat_start_skips_unchanged_dependencies(self):
        self.assertEqual(self.finish(self.start())[0], 0)
        self.assertEqual(self.finish(self.start())[0], 0)
        self.assertEqual((self.root / 'calls').read_text().splitlines().count('ci'), 1)

    def test_defense_interval_and_invalid_option(self):
        code, output = self.finish(self.start('--odbrana'))
        self.assertEqual(code, 0, output)
        self.assertIn('5 minuta', output)
        code, output = self.finish(self.start('--unknown'))
        self.assertNotEqual(code, 0)
        self.assertIn('Upotreba', output)

    def test_timeout_names_step_and_recovery(self):
        helper = ROOT / 'scripts/run-step.sh'
        result = subprocess.run(['bash', str(helper), '1', 'test korak', 'Ponovite proveru.',
                                 'bash', '-c', 'sleep 30'], capture_output=True, text=True, timeout=4)
        self.assertEqual(result.returncode, 124, result.stderr)
        self.assertIn('test korak', result.stderr)
        self.assertIn('Ponovite proveru.', result.stderr)

    def test_interrupt_stops_step_promptly(self):
        helper = ROOT / 'scripts/run-step.sh'
        process = subprocess.Popen(['bash', str(helper), '30', 'prekid', 'Ponovite.',
                                    'sleep', '30'], stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, start_new_session=True)
        import time
        time.sleep(.2)
        os.killpg(process.pid, signal.SIGINT)
        process.communicate(timeout=3)
        self.assertEqual(process.returncode, 130)


class RuntimeCheckTests(unittest.TestCase):
    def test_no_optimized_away_assertions_in_scripts(self):
        paths = list((ROOT / 'scripts').rglob('*.py'))
        paths += list((ROOT / 'work/probes').glob('*.py')) if (ROOT / 'work/probes').exists() else []
        for path in paths:
            self.assertFalse(any(isinstance(node, ast.Assert) for node in ast.walk(ast.parse(path.read_text()))), str(path))
        self.assertNotIn('assert ', (ROOT / 'scripts/set-local-concurrency.sh').read_text())

    def test_checker_is_independent_of_local_journals(self):
        self.assertNotIn('work/', (ROOT / 'scripts/proveri.sh').read_text())

    def test_project_has_its_own_name(self):
        self.assertIn('name: ev-punjaci', (ROOT / 'docker-compose.yml').read_text())


if __name__ == '__main__':
    unittest.main()
