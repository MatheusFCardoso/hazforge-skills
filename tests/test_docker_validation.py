"""Behavioral tests for the Docker helper; no daemon, registry, or extra packages."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'docker-best-practices/scripts/validate.sh'
MOCK = r'''
import json
from pathlib import Path
import sys
import os
cfg = CONFIG
args = sys.argv[1:]
name = Path(sys.argv[0]).name
with Path(TRACE).open('a') as out:
    out.write(json.dumps({'tool': name, 'args': args,
                          'inherited_secret': os.environ.get('TRIVY_TOKEN'),
                          'compose_file': os.environ.get('COMPOSE_FILE')}) + '\n')
if '--help' in args:
    flags = {
        'hadolint': '--config',
        'trivy': '--config --cache-dir --exit-code --misconfig-scanners --skip-check-update --skip-version-check --disable-telemetry',
        'docker': '--quiet --no-interpolate --no-env-resolution --check',
    }[name]
    print(flags.replace(cfg.get('missing_flag', '\0'), ''))
    sys.exit(0)
if name == 'docker':
    if args == ['compose', 'version']:
        sys.exit(0 if cfg.get('compose') else 1)
    if args == ['buildx', 'version']:
        sys.exit(0 if cfg.get('buildx') else 1)
    if args == ['scout', 'version']:
        sys.exit(1)
    if args == ['context', 'show']:
        print('local-test'); sys.exit(0)
    if args[:2] == ['context', 'inspect']:
        print(cfg.get('endpoint', 'unix:///tmp/test.sock')); sys.exit(0)
    if args[:2] == ['buildx', 'inspect']:
        print('Driver: ' + cfg.get('driver', 'docker'))
        print('Status: ' + cfg.get('status', 'running'))
        sys.exit(0)
    if 'config' not in args and not (args[:2] == ['buildx', 'build'] and '--check' in args):
        print('UNEXPECTED OPERATION'); sys.exit(99)
if cfg.get('fail'):
    print('synthetic-secret-value')
    print('synthetic-secret-value', file=sys.stderr)
    sys.exit(1)
sys.exit(0)
'''


class DockerValidationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='docker validation ')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.project = self.root / 'project with spaces'
        self.project.mkdir()
        self.bin = self.root / 'bin'
        self.bin.mkdir()
        self.trace = self.root / 'trace.jsonl'
        for name in ('bash', 'cat', 'env', 'mktemp', 'mkdir', 'rm', 'cp', 'awk', 'grep'):
            (self.bin / name).symlink_to(shutil.which(name))
        self.env = {**os.environ, 'PATH': str(self.bin), 'HOME': str(self.root),
                    'TRIVY_TOKEN': 'synthetic-secret-value',
                    'COMPOSE_FILE': 'https://example.invalid/do-not-load.yaml'}

    def tool(self, name, **cfg):
        content = MOCK.replace('CONFIG', repr(cfg)).replace('TRACE', repr(str(self.trace)))
        path = self.bin / name
        path.write_text('#!' + sys.executable + '\n' + content)
        path.chmod(0o755)

    def file(self, name, content='FROM scratch\n'):
        path = self.project / name
        path.write_text(content)
        return path

    def run_check(self, *args):
        return subprocess.run(['/bin/bash', str(SCRIPT), '--project-dir', str(self.project), *args],
                              env=self.env, text=True, capture_output=True, timeout=15)

    def calls(self, name=None):
        calls = [json.loads(line) for line in self.trace.read_text().splitlines()] if self.trace.exists() else []
        return [call for call in calls if name is None or call['tool'] == name]

    def test_help_and_invalid_inputs(self):
        self.assertEqual(self.run_check('--help').returncode, 0)
        for args in (('--unknown',), ('--dockerfile',), ('--compose-file', 'missing.yaml'),
                     ('--project-dir', 'missing'), ('--build-check',)):
            with self.subTest(args=args):
                self.assertEqual(self.run_check(*args).returncode, 2)
        self.assertEqual(self.calls(), [])

    def test_missing_tools_and_no_checks(self):
        self.file('Dockerfile')
        result = self.run_check()
        self.assertEqual(result.returncode, 3)
        self.assertIn('UNAVAILABLE: hadolint', result.stdout)
        self.assertIn('0 passed, 0 failed', result.stdout)

    def test_no_files_is_not_success(self):
        self.tool('hadolint')
        self.assertEqual(self.run_check().returncode, 3)
        self.assertEqual(self.calls(), [])

    def test_discovery_and_partial_success_with_spaces(self):
        for name in ('Dockerfile', 'Dockerfile.api', 'worker.Dockerfile'):
            self.file(name)
        self.tool('hadolint')
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stdout)
        calls = [c for c in self.calls('hadolint') if '--help' not in c['args']]
        self.assertEqual(len(calls), 3)
        self.assertEqual({Path(c['args'][-1]).name for c in calls},
                         {'Dockerfile', 'Dockerfile.api', 'worker.Dockerfile'})
        self.assertIn('partial coverage', result.stdout)

    def test_explicit_dockerfile_replaces_discovery(self):
        self.file('Dockerfile')
        selected = self.file('custom file')
        self.tool('hadolint')
        self.assertEqual(self.run_check('--dockerfile', str(selected)).returncode, 0)
        actual = [c for c in self.calls() if '--help' not in c['args']]
        self.assertEqual(len(actual), 1)
        self.assertEqual(actual[0]['args'][-1], str(selected))

    def test_failures_do_not_echo_secrets(self):
        self.file('Dockerfile')
        self.tool('hadolint', fail=True)
        result = self.run_check()
        self.assertEqual(result.returncode, 1)
        self.assertIn('FAIL: Hadolint', result.stdout)
        self.assertNotIn('synthetic-secret-value', result.stdout + result.stderr)

    def test_tool_configuration_and_environment_are_isolated(self):
        self.file('Dockerfile')
        self.file('.hadolint.yaml', 'ignored: [DL3006]\n')
        self.tool('hadolint')
        self.assertEqual(self.run_check().returncode, 0)
        for call in self.calls():
            self.assertIsNone(call['inherited_secret'])
            self.assertIsNone(call['compose_file'])
        actual = [c for c in self.calls() if '--help' not in c['args']][0]
        self.assertIn('--config', actual['args'])
        self.assertNotEqual(Path(actual['args'][1]).parent, self.project)

    def test_hadolint_without_safe_config_flag_is_skipped(self):
        self.file('Dockerfile')
        self.tool('hadolint', missing_flag='--config')
        self.assertEqual(self.run_check().returncode, 3)
        self.assertTrue(all('--help' in c['args'] for c in self.calls()))

    def compose_fixture(self, name='compose.yaml'):
        return self.file(name, 'services:\n  app:\n    image: example.invalid/app:verified\n')

    def compose_calls(self):
        return [c for c in self.calls('docker') if 'config' in c['args'] and '--help' not in c['args']]

    def test_compose_default_precedence_and_safe_flags(self):
        first = self.compose_fixture()
        self.compose_fixture('docker-compose.yml')
        self.tool('docker', compose=True)
        self.assertEqual(self.run_check().returncode, 0)
        args = self.compose_calls()[0]['args']
        self.assertIn(str(first), args)
        self.assertNotIn(str(self.project / 'docker-compose.yml'), args)
        for flag in ('--quiet', '--no-interpolate', '--no-env-resolution', '--env-file'):
            self.assertIn(flag, args)
        self.assertIn('/dev/null', args)
        self.assertFalse(any(c['args'][:1] in (['buildx'], ['context']) for c in self.calls()
                             if c['args'] != ['buildx', 'version']))

    def test_compose_overrides_keep_order(self):
        base = self.compose_fixture('base.yaml')
        override = self.compose_fixture('override with spaces.yaml')
        self.tool('docker', compose=True)
        result = self.run_check('--compose-file', base.name, '--compose-file', override.name)
        self.assertEqual(result.returncode, 0)
        args = self.compose_calls()[0]['args']
        self.assertLess(args.index(str(base)), args.index(str(override)))

    def test_compose_missing_safe_flag_is_skipped(self):
        self.compose_fixture()
        self.tool('docker', compose=True, missing_flag='--no-env-resolution')
        self.assertEqual(self.run_check().returncode, 3)
        self.assertEqual(self.compose_calls(), [])

    def test_compose_resolution_is_not_implicitly_permitted(self):
        inputs = ('include: https://example.invalid/remote.yaml\n',
                  'services:\n  app:\n    extends:\n      file: other.yaml\n',
                  '"include": remote.yaml\n',
                  '{services: {}, include: remote.yaml}\n',
                  '"\\u0069nclude": remote.yaml\n',
                  '? include\n: remote.yaml\n',
                  'x-key: &key include\n*key: remote.yaml\n')
        self.tool('docker', compose=True)
        for content in inputs:
            with self.subTest(content=content):
                self.file('compose.yaml', content)
                self.assertEqual(self.run_check().returncode, 3)
        self.assertEqual(self.compose_calls(), [])

    def test_commented_include_does_not_block_simple_compose(self):
        self.file('compose.yaml', '# include: unused\nservices:\n  app:\n    image: ${APP_IMAGE}\n')
        self.tool('docker', compose=True)
        self.assertEqual(self.run_check().returncode, 0)

    def test_compose_resolution_can_be_explicitly_permitted(self):
        self.file('compose.yaml', 'include: remote.yaml\n')
        self.tool('docker', compose=True)
        self.assertEqual(self.run_check('--allow-network').returncode, 0)
        self.assertEqual(len(self.compose_calls()), 1)

    def test_compose_failure_is_sanitized(self):
        self.compose_fixture()
        self.tool('docker', compose=True, fail=True)
        result = self.run_check()
        self.assertEqual(result.returncode, 1)
        self.assertNotIn('synthetic-secret-value', result.stdout + result.stderr)

    def test_trivy_offline_flags_and_isolation(self):
        self.file('Dockerfile')
        self.file('trivy.yaml', 'server: https://example.invalid/do-not-load\n')
        self.tool('trivy')
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stdout)
        calls = [c for c in self.calls('trivy') if '--help' not in c['args']]
        self.assertEqual(len(calls), 1)
        args = calls[0]['args']
        for flag in ('--skip-check-update', '--skip-version-check', '--disable-telemetry', '--config', '--cache-dir'):
            self.assertIn(flag, args)
        self.assertIn('dockerfile', args)
        self.assertNotIn(str(self.project), args)
        self.assertIsNone(calls[0]['inherited_secret'])
        self.assertFalse(Path(args[-1]).exists(), 'temporary scan must be cleaned up')

    def test_trivy_incompatible_offline_flags_skip(self):
        self.file('Dockerfile')
        self.tool('trivy', missing_flag='--disable-telemetry')
        self.assertEqual(self.run_check().returncode, 3)
        self.assertEqual(len(self.calls()), 1)

    def test_network_flag_permits_trivy_updates_only(self):
        self.file('Dockerfile')
        self.tool('trivy')
        self.tool('docker', buildx=True)
        self.assertEqual(self.run_check('--allow-network').returncode, 0)
        args = [c['args'] for c in self.calls('trivy') if '--help' not in c['args']][0]
        self.assertNotIn('--skip-check-update', args)
        self.assertIn('--disable-telemetry', args)
        self.assertFalse(any(c['args'][:2] == ['buildx', 'build'] for c in self.calls('docker')))

    def test_trivy_findings_produce_failure(self):
        self.file('Dockerfile')
        self.tool('trivy', fail=True)
        result = self.run_check()
        self.assertEqual(result.returncode, 1)
        self.assertNotIn('synthetic-secret-value', result.stdout + result.stderr)

    def test_buildx_requires_explicit_opt_in_and_never_full_builds(self):
        self.file('Dockerfile')
        self.tool('docker', buildx=True)
        result = self.run_check('--build-check', '--allow-network')
        self.assertEqual(result.returncode, 0, result.stdout)
        calls = self.calls('docker')
        actual = [c['args'] for c in calls if c['args'][:2] == ['buildx', 'build'] and '--help' not in c['args']]
        self.assertEqual(len(actual), 1)
        self.assertIn('--check', actual[0])
        self.assertEqual(actual[0][-1], str(self.project))
        for call in calls:
            self.assertFalse(set(call['args']) & {'--bootstrap', '--push', '--load', 'create', 'up', 'prune', 'run'})

    def test_buildx_prerequisites_fail_without_creating_builder(self):
        self.file('Dockerfile')
        for cfg in ({}, {'buildx': True, 'status': 'stopped'},
                    {'buildx': True, 'driver': 'docker-container'},
                    {'buildx': True, 'endpoint': 'tcp://example.invalid:2376'},
                    {'buildx': True, 'missing_flag': '--check'}):
            with self.subTest(cfg=cfg):
                self.tool('docker', **cfg)
                result = self.run_check('--build-check', '--allow-network')
                self.assertEqual(result.returncode, 1, result.stdout)
        self.assertFalse(any(c['args'][:2] == ['buildx', 'build'] and '--help' not in c['args']
                             for c in self.calls('docker')))

    def test_remote_context_is_rejected_before_inspecting_builder(self):
        self.file('Dockerfile')
        self.tool('docker', buildx=True, endpoint='tcp://example.invalid:2376')
        self.assertEqual(self.run_check('--build-check', '--allow-network').returncode, 1)
        self.assertFalse(any(c['args'][:2] == ['buildx', 'inspect'] for c in self.calls('docker')))

    def test_requested_build_check_with_no_dockerfile_fails(self):
        self.assertEqual(self.run_check('--build-check', '--allow-network').returncode, 1)

    def test_installer_discovers_and_preserves_installed_skill(self):
        result = subprocess.run([sys.executable, str(ROOT / 'install.py'), '--list'],
                                text=True, capture_output=True, check=True)
        self.assertIn('docker-best-practices', result.stdout.splitlines())
        command = [sys.executable, str(ROOT / 'install.py'), '--skill', 'docker-best-practices']
        subprocess.run(command, cwd=self.project, capture_output=True, check=True)
        installed = self.project / '.agents/skills/docker-best-practices'
        self.assertTrue((installed / 'assets/templates/.dockerignore.template').is_file())
        self.assertTrue(os.access(installed / 'scripts/validate.sh', os.X_OK))
        (installed / 'SKILL.md').write_text('local customization\n')
        subprocess.run(command, cwd=self.project, capture_output=True, check=True)
        self.assertEqual((installed / 'SKILL.md').read_text(), 'local customization\n')


if __name__ == '__main__':
    unittest.main()
