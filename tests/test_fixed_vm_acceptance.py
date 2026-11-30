"""Synthetic provenance failure tests; these fixtures are never experiment data."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from check_fixed_vm_acceptance import PROFILE, REFERENCE_PROFILE, assess_fixed, check_archived, check_vm, preserve_artifacts


class FixedVMTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.case = self.root / 'boot'
        self.vm = self.case / 'vm'
        self.vm.mkdir(parents=True)
        self.profile = json.loads(PROFILE.read_text())
        package_bytes = b'linux-image-6.8.0-147-generic\t6.8.0-147.147\ngit\tfixture\n'
        self.profile['cloud_image_manifest_sha256'] = hashlib.sha256(package_bytes).hexdigest()
        self.profile_path = self.root / 'synthetic-profile.json'
        self.profile_path.write_text(json.dumps(self.profile))
        self.profile_hash = hashlib.sha256(self.profile_path.read_bytes()).hexdigest()
        (self.vm / 'profile.json').write_bytes(self.profile_path.read_bytes())
        (self.vm / 'canonical_packages.manifest').write_bytes(package_bytes)
        (self.vm / 'canonical_SHA256SUMS').write_text(self.profile['cloud_image_sha256'] + ' *ubuntu-24.04-server-cloudimg-amd64.img\n')
        self.write('download_receipt.json', {'verified': True, 'profile_sha256': self.profile_hash,
            'canonical_image_sha256': self.profile['cloud_image_sha256'], 'files': {
                name: {'matched': True, 'sha256': self.profile[name + '_sha256']}
                for name in ('cloud_image', 'cloud_image_manifest', 'docker')}})
        self.write('host_configuration.json', {'acceleration': 'kvm', 'profile_sha256': self.profile_hash,
            'qemu_argv': ['qemu-system-x86_64', '-machine', self.profile['qemu_machine'] + ',accel=kvm',
                          '-cpu', self.profile['qemu_cpu'], '-smp', str(self.profile['virtual_cpus']),
                          '-m', str(self.profile['memory_mib'])]})
        self.before = {'kernel_release': self.profile['kernel_release'],
                       'kernel_package_version': self.profile['kernel_package_version'],
                       'kernel_binary_sha256': 'a' * 64, 'kernel_matches_profile': True,
                       'os_release': 'ID=ubuntu\nVERSION_ID="24.04"\n', 'os_matches_profile': True}
        self.write('guest_before.json', self.before)
        self.write('guest_after.json', self.before)
        (self.vm / 'container_kernel.txt').write_text(self.profile['kernel_release'] + '\n')
        (self.vm / 'serial.log').write_text('Synthetic serial fixture\nCS340_FIXED_VM_BOOT ' + self.profile['kernel_release'] + '\n')
        self.write('docker_version.json', {'Server': {'Version': self.profile['docker_version']}})
        self.reference = json.loads(REFERENCE_PROFILE.read_text())
        self.reference_hash = hashlib.sha256(REFERENCE_PROFILE.read_bytes()).hexdigest()
        self.write('boot_image_inspect.json', [{'RepoDigests': [self.profile['period_image']],
                                               'Os': 'linux', 'Architecture': 'amd64'}])
        daemon = {'os_type': 'linux', 'architecture': 'x86_64', 'kernel_release': self.profile['kernel_release'],
                  'server_version': self.profile['docker_version'], 'cpus': self.profile['virtual_cpus']}
        self.host_preflight = {'passed': True, 'problems': [], 'scope': 'host', 'profile_sha256': self.reference_hash,
            'machine': {'system': 'Linux', 'architecture': 'x86_64', 'kernel_release': self.profile['kernel_release'],
                        'os_release': {'ID': 'ubuntu', 'VERSION_ID': self.profile['guest_os_version']},
                        'logical_cpus': self.profile['virtual_cpus']},
            'docker_daemon': daemon,
            'commands': {name: {'exit_code': 0, 'stdout': output} for name, output in [
                ('git', 'git version fixture'), ('timeout', 'timeout fixture'),
                ('docker_info', json.dumps(daemon)),
                ('docker_version', json.dumps({'Server': {'Version': self.profile['docker_version']}}))]}}
        self.write('guest_host_preflight.json', self.host_preflight)
        for name in ('host_exit.json', 'guest_exit.json'):
            self.write(name, {'stage': 'finished', 'exit_code': 0})

    def write(self, name, value):
        (self.vm / name).write_text(json.dumps(value))

    def problems(self):
        return check_vm(self.case, self.profile, self.profile_hash, measurement=False)

    def measured_fixture(self):
        """Version-observation fixtures only; there are no synthetic workload results."""
        expected = self.reference['container']
        checked = {'passed': True, 'problems': [], 'scope': 'container', 'profile_sha256': self.reference_hash,
            'machine': {'system': 'Linux', 'architecture': 'x86_64', 'kernel_release': self.profile['kernel_release'],
                'python_version': expected['python_version'], 'os_release': {
                    key: expected[field] for key, field in [('ID', 'os_id'), ('VERSION_ID', 'os_version_id'), ('VERSION', 'os_version')]}},
            'commands': {name: {'exit_code': 0, 'stdout': output} for name, output in [
                ('clang', 'clang version ' + expected['clang_version']), ('gcc', expected['gcc_version']),
                ('source', self.profile['upstream_commit']), ('make', 'synthetic make'), ('cmake', 'synthetic cmake')]}}
        (self.case / 'container_profile_check.json').write_text(json.dumps(checked))
        (self.case / 'environment_profile.json').write_bytes(REFERENCE_PROFILE.read_bytes())
        (self.case / 'environment.json').write_text(json.dumps({
            'platform': 'Linux-' + self.profile['kernel_release'] + '-fixture',
            'cpu_affinity': list(range(self.profile['virtual_cpus']))}))
        return checked

    def test_complete_synthetic_boot_provenance_passes_only_boot_check(self):
        self.assertEqual(self.problems(), [])
        self.assertTrue(check_vm(self.case, self.profile, self.profile_hash, measurement=True))

    def test_os_boolean_cannot_hide_the_wrong_os(self):
        self.before['os_release'] = 'ID=fedora\nVERSION_ID=40\n'
        self.write('guest_before.json', self.before)
        self.write('guest_after.json', self.before)
        self.assertTrue(any('operating system' in item for item in self.problems()))

    def test_launch_boolean_cannot_hide_missing_qemu_arguments(self):
        self.write('host_configuration.json', {'acceleration': 'kvm', 'profile_sha256': self.profile_hash, 'qemu_argv': []})
        self.assertTrue(any('QEMU launch' in item for item in self.problems()))

    def test_download_receipt_cannot_replace_the_original_manifest(self):
        (self.vm / 'canonical_packages.manifest').write_text('Changed package bytes')
        self.assertTrue(any('package manifest digest' in item for item in self.problems()))

    def test_missing_serial_or_after_kernel_is_rejected(self):
        for name in ('serial.log', 'guest_after.json'):
            path = self.vm / name
            before = path.read_bytes()
            path.unlink()
            self.assertTrue(self.problems())
            path.write_bytes(before)

    def test_kernel_drift_and_different_container_kernel_are_rejected(self):
        self.write('guest_after.json', dict(self.before, kernel_binary_sha256='b' * 64))
        (self.vm / 'container_kernel.txt').write_text('different-kernel\n')
        errors = self.problems()
        self.assertTrue(any('changed during' in item for item in errors))
        self.assertTrue(any('container did not observe' in item for item in errors))

    def test_passed_host_flag_cannot_hide_failed_command_or_wrong_daemon(self):
        self.host_preflight['commands']['git']['exit_code'] = 127
        self.host_preflight['docker_daemon']['kernel_release'] = 'wrong-kernel'
        self.write('guest_host_preflight.json', self.host_preflight)
        errors = self.problems()
        self.assertTrue(any('command failed' in item for item in errors))
        self.assertTrue(any('Docker daemon fields' in item for item in errors))

    def test_image_inspect_must_bind_the_booted_image_digest(self):
        self.write('boot_image_inspect.json', [{'RepoDigests': ['wrong@sha256:' + '0' * 64],
                                               'Os': 'linux', 'Architecture': 'amd64'}])
        self.assertTrue(any('image inspect' in item for item in self.problems()))

    def test_measured_tool_versions_and_profile_bytes_are_independently_checked(self):
        self.measured_fixture()
        check = lambda: check_vm(self.case, self.profile, self.profile_hash, measurement=True)
        self.assertEqual(check(), [])
        for field in ('clang', 'gcc', 'source'):
            with self.subTest(field=field):
                checked = self.measured_fixture()
                checked['commands'][field]['stdout'] = 'unregistered-version'
                (self.case / 'container_profile_check.json').write_text(json.dumps(checked))
                self.assertTrue(any(field.lower() in item.lower() for item in check()))
        checked = self.measured_fixture()
        checked['machine']['os_release']['ID'] = 'fedora'
        checked['machine']['python_version'] = '3.99'
        (self.case / 'container_profile_check.json').write_text(json.dumps(checked))
        errors = check()
        self.assertTrue(any('operating system' in item for item in errors))
        self.assertTrue(any('Python' in item for item in errors))
        self.measured_fixture()
        (self.case / 'environment_profile.json').write_text('{"synthetic": "different profile"}')
        self.assertTrue(any('profile bytes' in item for item in check()))
        checked = self.measured_fixture()
        checked['profile_sha256'] = '0' * 64
        (self.case / 'container_profile_check.json').write_text(json.dumps(checked))
        self.assertTrue(any('profile bytes' in item for item in check()))

    def test_archive_flattens_measurements_and_preserves_exact_vm_bytes(self):
        inputs = self.root / 'artifacts'
        folder = inputs / 'period-fixed-vm-account-123-attempt1'
        (folder / 'measurement').mkdir(parents=True)
        (folder / 'vm').mkdir()
        payload = b'synthetic raw log\r\n'
        (folder / 'measurement/records.json').write_bytes(payload)
        (folder / 'vm/serial.log').write_bytes(b'synthetic serial\n')
        dest = self.root / 'fixed-vm-123-attempt1'
        self.assertEqual(preserve_artifacts(inputs, dest, '123', 1, 'c' * 40), ['account'])
        self.assertEqual((dest / 'account/records.json').read_bytes(), payload)
        self.assertTrue((dest / 'account/vm/serial.log').is_file())
        self.assertFalse((dest / 'account/measurement').exists())
        manifest = json.loads((dest / 'archive_manifest.json').read_text())
        self.assertEqual(manifest['protocol_commit'], 'c' * 40)
        with self.assertRaisesRegex(ValueError, 'overwrite'):
            preserve_artifacts(inputs, dest, '123', 1, 'c' * 40)

    def test_boot_only_evidence_cannot_pass_full_publication_gate(self):
        inputs = self.root / 'artifacts'
        artifact = inputs / 'period-fixed-vm-boot-123-attempt1'
        artifact.mkdir(parents=True)
        import shutil
        shutil.copytree(self.vm, artifact / 'vm')
        (artifact / 'vm/study_commit.txt').write_text('c' * 40 + '\n')
        dest = self.root / 'fixed-vm-123-attempt1'
        preserve_artifacts(inputs, dest, '123', 1, 'c' * 40)
        boot, _ = assess_fixed(dest, self.profile_path, boot_only=True)
        self.assertTrue(boot['accepted'], boot['problems'])
        receipt_path = self.root / 'fixed_vm_acceptance.json'
        receipt_path.write_text(json.dumps(boot))
        before = {p: p.read_bytes() for p in dest.rglob('*') if p.is_file()}
        with self.assertRaisesRegex(ValueError, 'full acceptance failed'):
            check_archived(dest, receipt_path, self.profile_path)
        self.assertEqual(before, {p: p.read_bytes() for p in dest.rglob('*') if p.is_file()})


if __name__ == '__main__':
    unittest.main()
