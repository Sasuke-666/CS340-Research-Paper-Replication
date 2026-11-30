"""Synthetic environment/failure injection; never runs or creates PERIOD results."""
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
PROFILE = ROOT / 'experiments/environment/period-reference.json'
SPEC = importlib.util.spec_from_file_location('period_environment', ROOT / 'scripts/check_period_environment.py')
ENVIRONMENT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ENVIRONMENT)


class ProfileTests(unittest.TestCase):
    def setUp(self):
        self.profile = ENVIRONMENT.load_profile(PROFILE)

    def test_new_host_records_kernel_and_strict_reference_rejects_difference(self):
        problems = []
        result = ENVIRONMENT.check_kernel('different-kernel', self.profile, False, problems)
        self.assertFalse(result['matches_reference'])
        self.assertFalse(result['kernel_is_pinned_by_container'])
        self.assertEqual(problems, [])
        ENVIRONMENT.check_kernel('different-kernel', self.profile, True, problems)
        self.assertEqual(len(problems), 1)

    def test_reference_kernel_passes_strict_check(self):
        problems = []
        result = ENVIRONMENT.check_kernel(self.profile['host']['reference_kernel_release'],
                                          self.profile, True, problems)
        self.assertTrue(result['matches_reference'])
        self.assertEqual(problems, [])

    def test_mutable_image_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            changed = dict(self.profile, image='wcventure/period:latest')
            path = Path(directory) / 'profile.json'
            path.write_text(json.dumps(changed), encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'SHA256'):
                ENVIRONMENT.load_profile(path)

    def test_wrong_compiler_and_source_are_rejected(self):
        actual = {'os_release': {'ID': 'ubuntu', 'VERSION_ID': '18.04',
                                'VERSION': '18.04.5 LTS (Bionic Beaver)'},
                  'python_version': '3.6.9', 'kernel_release': 'new-host-kernel'}
        outputs = {'clang': 'clang version 11.0.0', 'gcc': '7.5.0',
                   'git': 'f' * 40, 'make': 'GNU Make', 'cmake': 'cmake version'}

        def observe(command):
            return {'command': command, 'exit_code': 0, 'stdout': outputs[command[0]], 'stderr': ''}

        with patch.object(ENVIRONMENT, 'machine', return_value=actual), patch.object(ENVIRONMENT, 'observe', side_effect=observe):
            result = ENVIRONMENT.check_container(self.profile, False, Path('/synthetic-checkout'))
        self.assertEqual(len(result['problems']), 2)
        self.assertTrue(any('Clang' in problem for problem in result['problems']))
        self.assertTrue(any('source checkout' in problem for problem in result['problems']))


class WrapperFailureTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)
        # A relocated checkout and spaces exercise host-path portability.
        self.repo = self.directory / 'relocated checkout'
        (self.repo / 'scripts').mkdir(parents=True)
        (self.repo / 'experiments/environment').mkdir(parents=True)
        for name in ('period_container_compatible.sh', 'check_period_environment.py'):
            shutil.copyfile(ROOT / 'scripts' / name, self.repo / 'scripts' / name)
        shutil.copyfile(PROFILE, self.repo / 'experiments/environment' / PROFILE.name)
        self.bin = self.directory / 'bin'
        self.bin.mkdir()
        self.events = self.directory / 'stub_events.jsonl'
        self.env = dict(os.environ, PATH=str(self.bin) + os.pathsep + os.environ['PATH'],
                        STUB_EVENTS=str(self.events), STUB_KERNEL='synthetic-kernel',
                        STUB_PHASE='clone', PERIOD_ENVIRONMENT_MODE='new-host')
        self.stub('git', '''
            if args == ['--version']:
                print('git version 2.43.0')
            elif args[0] == 'clone':
                if os.environ['STUB_PHASE'] == 'clone':
                    print('synthetic clone failure', file=sys.stderr)
                    sys.exit(73)
                Path(args[-1]).mkdir()
            elif 'rev-parse' in args:
                print('cb8deb9a176e5bb292d70d46557dd61dc0e98069')
        ''')
        self.stub('docker', '''
            if args[0] == 'version':
                print(json.dumps({'Client': {'Version': 'synthetic'}, 'Server': {'Version': 'synthetic'}}))
            elif args[0] == 'info':
                print(json.dumps({'os_type': 'linux', 'architecture': 'x86_64', 'kernel_release': os.environ['STUB_KERNEL']}))
            elif args[0] == 'pull':
                if os.environ['STUB_PHASE'] == 'pull':
                    print('synthetic pull failure', file=sys.stderr)
                    sys.exit(74)
            elif args[:2] == ['image', 'inspect']:
                print('[]')
            elif args[0] == 'run':
                print('synthetic container boundary; no workload executed')
                sys.exit(79)
        ''')
        self.stub('timeout', '''
            if args == ['--version']:
                print('timeout (GNU coreutils) synthetic')
            else:
                while args[0].startswith('--'):
                    args = args[1:]
                float(args.pop(0))
                sys.exit(subprocess.call(args))
        ''')

    def stub(self, name, body):
        source = ('#!' + sys.executable + '\nimport json,os,subprocess,sys\nfrom pathlib import Path\n'
                  'args = sys.argv[1:]\n'
                  'with open(os.environ["STUB_EVENTS"], "a") as stream:\n'
                  '    stream.write(json.dumps([Path(sys.argv[0]).name] + args) + "\\n")\n')
        path = self.bin / name
        path.write_text(source + textwrap.dedent(body), encoding='utf-8')
        path.chmod(0o755)

    def run_wrapper(self, name='fresh evidence'):
        out = self.directory / name
        result = subprocess.run(['bash', str(self.repo / 'scripts/period_container_compatible.sh'),
                                 'account', str(out), '3', '240'],
                                env=self.env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                universal_newlines=True, timeout=15)
        return result, out

    def test_clone_failure_retains_phase_exit_and_bound(self):
        result, out = self.run_wrapper()
        self.assertEqual(result.returncode, 73, result.stderr)
        self.assertEqual((out / 'wrapper_exit_code.txt').read_text().strip(), '73')
        self.assertEqual(json.loads((out / 'wrapper_status.json').read_text())['stage'], 'source_clone')
        self.assertIn('synthetic clone failure', (out / 'source_clone.txt').read_text())
        records = [json.loads(line) for line in self.events.read_text().splitlines()]
        self.assertTrue(any(row[:5] == ['timeout', '--kill-after=15', '420', 'git', 'clone'] for row in records))
        self.assertFalse((out / 'container_exit_code.txt').exists())

    def test_pull_failure_retains_host_profile_and_source(self):
        self.env['STUB_PHASE'] = 'pull'
        result, out = self.run_wrapper()
        self.assertEqual(result.returncode, 74, result.stderr)
        self.assertEqual(json.loads((out / 'wrapper_status.json').read_text())['stage'], 'image_pull')
        host = json.loads((out / 'host_environment.json').read_text())
        self.assertTrue(host['passed'])
        self.assertEqual(host['kernel_check']['observed_release'], 'synthetic-kernel')
        self.assertFalse(host['kernel_check']['matches_reference'])
        self.assertEqual((out / 'environment_profile.json').read_bytes(), PROFILE.read_bytes())

    def test_strict_reference_stops_before_download(self):
        self.env['PERIOD_ENVIRONMENT_MODE'] = 'strict-reference'
        result, out = self.run_wrapper()
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertEqual(json.loads((out / 'wrapper_status.json').read_text())['stage'], 'host_preflight')
        records = [json.loads(line) for line in self.events.read_text().splitlines()]
        self.assertFalse(any(row[:2] == ['git', 'clone'] for row in records))
        self.assertFalse(any(row[:2] == ['docker', 'pull'] for row in records))

    def test_existing_evidence_remains_unchanged(self):
        result, out = self.run_wrapper()
        before = {path.name: path.read_bytes() for path in out.iterdir()}
        self.events.unlink()
        result, reused = self.run_wrapper()
        self.assertEqual(result.returncode, 2)
        self.assertEqual(out, reused)
        self.assertEqual(before, {path.name: path.read_bytes() for path in out.iterdir()})
        self.assertFalse(self.events.exists())

    def test_container_boundary_keeps_original_arguments_and_exit_code(self):
        self.env['STUB_PHASE'] = 'container'
        result, out = self.run_wrapper()
        self.assertEqual(result.returncode, 79, result.stderr)
        self.assertEqual((out / 'container_exit_code.txt').read_text().strip(), '79')
        self.assertEqual(json.loads((out / 'wrapper_status.json').read_text())['stage'], 'container')
        records = [json.loads(line) for line in self.events.read_text().splitlines()]
        command = next(row for row in records if row[:2] == ['docker', 'run'])
        self.assertEqual(command[-4:], ['account', '3', '240', 'new-host'])
        self.assertIn('type=bind,src=' + str(out) + ',dst=/evidence', command)


if __name__ == '__main__':
    unittest.main()
