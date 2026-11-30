#!/usr/bin/env python3
"""Preserve fixed-VM artifacts, then independently check kernels and 5-case runs."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil

import check_acceptance
import summarize_comparison as audit

CASES = ('reorder_3', 'reorder_4', 'account', 'lazy01', 'twostage')
PROFILE = Path(__file__).resolve().parents[1] / 'experiments/environment/period-fixed-vm.json'
REFERENCE_PROFILE = PROFILE.with_name('period-reference.json')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def preserve_artifacts(source, destination, run_id, attempt, protocol_commit=None):
    """Flatten measurement/, retaining all VM provenance next to each case."""
    if destination.exists():
        raise ValueError('Refuse to overwrite a fixed-VM archive')
    destination.mkdir(parents=True)
    prefix = 'period-fixed-vm-'
    suffix = '-{}-attempt{}'.format(run_id, attempt)
    seen = set()
    for folder in sorted(source.iterdir()) if source.is_dir() else []:
        if not folder.is_dir() or folder.is_symlink() or not folder.name.startswith(prefix) or not folder.name.endswith(suffix):
            raise ValueError('Unexpected artifact directory: ' + folder.name)
        case = folder.name[len(prefix):-len(suffix)]
        if case not in ('boot',) + CASES or case in seen:
            raise ValueError('Unexpected or duplicate artifact case: ' + case)
        seen.add(case)
        for path in sorted(folder.rglob('*')):
            if path.is_symlink():
                raise ValueError('Refuse a symlink in the VM artifact')
            if not path.is_file():
                continue
            if path.stat().st_size > 50_000_000:
                raise ValueError('Oversized evidence file: ' + str(path))
            relative = path.relative_to(folder)
            if relative.parts[0] == 'measurement':
                relative = Path(*relative.parts[1:])
            elif relative.parts[0] != 'vm':
                relative = Path('transport') / relative
            target = destination / case / relative
            if target.exists():
                raise ValueError('Evidence path collision: ' + str(target))
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, target)
    files = [{'path': p.relative_to(destination).as_posix(), 'bytes': p.stat().st_size,
              'sha256': digest(p)} for p in sorted(destination.rglob('*')) if p.is_file()]
    (destination / 'archive_manifest.json').write_text(json.dumps({
        'run_id': str(run_id), 'run_attempt': int(attempt), 'protocol_commit': protocol_commit,
        'scope': 'Fixed-kernel VM acceptance; separate from historical estimates',
        'files': files}, indent=2) + '\n', encoding='utf-8')
    return sorted(seen)


def check_vm(directory, profile, profile_hash, measurement, protocol_commit=None):
    """Require real guest/container provenance, not a host kernel inventory."""
    vm = directory / 'vm'
    problems = []
    def read(name):
        return json.loads((vm / name).read_text(encoding='utf-8'))
    try:
        if protocol_commit is not None and (vm / 'study_commit.txt').read_text().strip() != protocol_commit:
            problems.append('VM source commit differs from the triggering protocol commit')
        if digest(vm / 'profile.json') != profile_hash:
            problems.append('VM profile bytes differ from the registered profile')
        downloads = read('download_receipt.json')
        if downloads.get('verified') is not True or downloads.get('profile_sha256') != profile_hash:
            problems.append('VM downloads were not verified against this profile')
        for key in ('cloud_image', 'cloud_image_manifest', 'docker'):
            item = downloads.get('files', {}).get(key, {})
            if item.get('matched') is not True or item.get('sha256') != profile[key + '_sha256']:
                problems.append('Incorrect immutable download: ' + key)
        if downloads.get('canonical_image_sha256') != profile['cloud_image_sha256']:
            problems.append('Canonical image checksum differs from the profile')
        if digest(vm / 'canonical_packages.manifest') != profile['cloud_image_manifest_sha256']:
            problems.append('Retained Canonical package manifest digest differs from its pin')
        filename = profile['cloud_image_url'].rsplit('/', 1)[1]
        checksums = [line.split() for line in (vm / 'canonical_SHA256SUMS').read_text().splitlines()]
        recorded_checksum = next((row[0] for row in checksums if len(row) == 2 and row[1].lstrip('*') == filename), None)
        if recorded_checksum != profile['cloud_image_sha256']:
            problems.append('Retained Canonical checksum list does not bind the VM image')
        host = read('host_configuration.json')
        if host.get('acceleration') != 'kvm' or host.get('profile_sha256') != profile_hash:
            problems.append('VM launch is not bound to the declared KVM profile')
        argv = host.get('qemu_argv', [])
        expected_options = {'-machine': profile['qemu_machine'] + ',accel=kvm', '-cpu': profile['qemu_cpu'],
                            '-smp': str(profile['virtual_cpus']), '-m': str(profile['memory_mib'])}
        for option, value in expected_options.items():
            if not isinstance(argv, list) or argv.count(option) != 1 or argv.index(option) + 1 >= len(argv) or argv[argv.index(option) + 1] != value:
                problems.append('Actual QEMU launch differs from profile: ' + option)
        before, after = read('guest_before.json'), read('guest_after.json')
        if before != after:
            problems.append('Guest kernel changed during execution')
        if before.get('kernel_release') != profile['kernel_release'] or before.get('kernel_package_version') != profile['kernel_package_version']:
            problems.append('The actual booted kernel/package differs from the pin')
        if before.get('kernel_matches_profile') is not True or not re.fullmatch('[0-9a-f]{64}', before.get('kernel_binary_sha256', '')):
            problems.append('Missing actual guest kernel binary digest')
        os_fields = {key: value.strip('"') for key, value in
                     (line.split('=', 1) for line in before.get('os_release', '').splitlines() if '=' in line)}
        if before.get('os_matches_profile') is not True or os_fields.get('ID') != 'ubuntu' or os_fields.get('VERSION_ID') != profile['guest_os_version']:
            problems.append('The guest operating system differs from the pinned Ubuntu release')
        if 'CS340_FIXED_VM_BOOT ' + profile['kernel_release'] not in (vm / 'serial.log').read_text(errors='replace'):
            problems.append('Missing actual guest kernel marker in the QEMU serial boot log')
        if (vm / 'container_kernel.txt').read_text().strip() != profile['kernel_release']:
            problems.append('The container did not observe the fixed guest kernel')
        if read('docker_version.json').get('Server', {}).get('Version') != profile['docker_version']:
            problems.append('The guest Docker engine version differs from its pin')
        reference = json.loads(REFERENCE_PROFILE.read_text(encoding='utf-8'))
        reference_hash = digest(REFERENCE_PROFILE)
        if reference['image'] != profile['period_image'] or reference['upstream_commit'] != profile['upstream_commit']:
            problems.append('The container reference differs from the fixed-VM source/image pins')
        inspected = read('boot_image_inspect.json')
        if (not isinstance(inspected, list) or len(inspected) != 1 or
                profile['period_image'] not in inspected[0].get('RepoDigests', []) or
                inspected[0].get('Os') != 'linux' or inspected[0].get('Architecture') != 'amd64'):
            problems.append('The booted container image inspect differs from its immutable pin')
        preflight = read('guest_host_preflight.json')
        if (preflight.get('passed') is not True or preflight.get('problems') != [] or
                preflight.get('scope') != 'host' or preflight.get('profile_sha256') != reference_hash):
            problems.append('Guest Git/timeout/Docker prerequisites were not verified')
        guest = preflight.get('machine', {})
        if (guest.get('system') != 'Linux' or guest.get('architecture') != 'x86_64' or
                guest.get('kernel_release') != profile['kernel_release'] or
                guest.get('os_release', {}).get('ID') != 'ubuntu' or
                guest.get('os_release', {}).get('VERSION_ID') != profile['guest_os_version'] or
                guest.get('logical_cpus') != profile['virtual_cpus']):
            problems.append('Guest preflight actual machine fields differ from the VM profile')
        host_commands = preflight.get('commands', {})
        for name in ('git', 'timeout', 'docker_version', 'docker_info'):
            result = host_commands.get(name, {})
            if result.get('exit_code') != 0 or not result.get('stdout', '').strip():
                problems.append('Guest prerequisite command failed or is absent: ' + name)
        daemon = preflight.get('docker_daemon', {})
        if (daemon.get('os_type') != 'linux' or daemon.get('architecture') not in ('x86_64', 'amd64') or
                daemon.get('kernel_release') != profile['kernel_release'] or
                daemon.get('server_version') != profile['docker_version'] or
                daemon.get('cpus') != profile['virtual_cpus'] or
                daemon != json.loads(host_commands.get('docker_info', {}).get('stdout', '{}')) or
                json.loads(host_commands.get('docker_version', {}).get('stdout', '{}')).get('Server', {}).get('Version') != profile['docker_version']):
            problems.append('Actual guest Docker daemon fields differ from the fixed profile or command output')
        for name in ('host_exit.json', 'guest_exit.json'):
            result = read(name)
            if result.get('exit_code') != 0 or result.get('stage') != 'finished':
                problems.append('Unsuccessful VM execution: ' + name)
        if measurement:
            checked = json.loads((directory / 'container_profile_check.json').read_text())
            environment = json.loads((directory / 'environment.json').read_text())
            if digest(directory / 'environment_profile.json') != reference_hash or checked.get('profile_sha256') != reference_hash:
                problems.append('The measured container check is not bound to the registered userland profile bytes')
            actual = checked.get('machine', {})
            if (checked.get('passed') is not True or checked.get('problems') != [] or
                    checked.get('scope') != 'container' or actual.get('kernel_release') != profile['kernel_release']):
                problems.append('The measured container is not on the fixed guest kernel')
            expected = reference['container']
            for key, field in [('ID', 'os_id'), ('VERSION_ID', 'os_version_id'), ('VERSION', 'os_version')]:
                if actual.get('os_release', {}).get(key) != expected[field]:
                    problems.append('Actual measured container operating system differs from its pin: ' + key)
            if (actual.get('python_version') != expected['python_version'] or
                    actual.get('system') != 'Linux' or actual.get('architecture') != 'x86_64'):
                problems.append('Actual measured container Python or architecture differs from its pin')
            commands = checked.get('commands', {})
            for name in ('clang', 'gcc', 'source', 'make', 'cmake'):
                if commands.get(name, {}).get('exit_code') != 0:
                    problems.append('Measured container prerequisite command failed or is absent: ' + name)
            clang = re.search(r'\bclang version\s+(\S+)', commands.get('clang', {}).get('stdout', ''))
            if not clang or clang.group(1) != expected['clang_version']:
                problems.append('Actual measured container Clang differs from its pin')
            if commands.get('gcc', {}).get('stdout') != expected['gcc_version']:
                problems.append('Actual measured container GCC differs from its pin')
            if commands.get('source', {}).get('stdout') != profile['upstream_commit']:
                problems.append('Actual measured container source checkout differs from its pin')
            if not environment.get('platform', '').startswith('Linux-' + profile['kernel_release'] + '-'):
                problems.append('The measured environment kernel differs from the VM pin')
            if len(environment.get('cpu_affinity', [])) != profile['virtual_cpus']:
                problems.append('The measured CPU count differs from the VM configuration')
    except (OSError, ValueError, KeyError, TypeError) as error:
        problems.append('Missing or invalid VM evidence: {}: {}'.format(type(error).__name__, error))
    return problems


def assess_fixed(raw, profile_path=PROFILE, boot_only=False):
    """Pure read-only recount; boot_only is never used by the release gate."""
    raw, profile_path = Path(raw), Path(profile_path)
    profile = json.loads(profile_path.read_text(encoding='utf-8'))
    profile_hash = digest(profile_path)
    manifest = json.loads((raw / 'archive_manifest.json').read_text(encoding='utf-8'))
    problems = []
    entries = audit.verify_manifest(raw / 'archive_manifest.json', problems)
    actual_files = {p.relative_to(raw).as_posix() for p in raw.rglob('*')
                    if p.is_file() and p != raw / 'archive_manifest.json'}
    if set(entries) != actual_files:
        problems.append('Outer manifest does not cover exactly the retained raw evidence')
    present = sorted(p.name for p in raw.iterdir() if p.is_dir())
    expected = ('boot',) if boot_only else ('boot',) + CASES
    if set(present) != set(expected):
        problems.append('Missing or unexpected VM scopes: ' + repr(present))
    protocol_commit = manifest.get('protocol_commit')
    if not isinstance(protocol_commit, str) or re.fullmatch('[0-9a-f]{40}', protocol_commit) is None:
        problems.append('Missing exact triggering protocol commit')
    kernel_digests = set()
    for case in expected:
        problems.extend(case + ': ' + item for item in check_vm(raw / case, profile, profile_hash, case != 'boot', protocol_commit))
        try:
            kernel_digests.add(json.loads((raw / case / 'vm/guest_before.json').read_text())['kernel_binary_sha256'])
        except (OSError, ValueError, KeyError, TypeError):
            pass  # check_vm records the missing or invalid record.
    if len(kernel_digests) != 1:
        problems.append('The VM scopes do not share one verified kernel binary digest')
    measurement_receipt = None
    summary = None
    if not boot_only:
        try:
            summary = audit.summarize_batch(raw, expected_repeats=profile['repetitions_per_method'], expected_cases=CASES)
            measurement_receipt = check_acceptance.assess(raw, summary, CASES, profile['repetitions_per_method'], profile['comparison_timeout_seconds'])
            problems.extend(measurement_receipt['problems'])
        except (OSError, ValueError, KeyError, TypeError) as error:
            problems.append('Measurement evidence could not be assessed: {}: {}'.format(type(error).__name__, error))
    receipt = {'schema_version': 1, 'scope': 'Fixed-kernel VM boot check' if boot_only else 'Fixed-kernel VM five-case engineering acceptance',
               'run_id': manifest.get('run_id'), 'run_attempt': manifest.get('run_attempt'), 'profile_sha256': profile_hash,
               'protocol_commit': protocol_commit,
               'kernel_release': profile['kernel_release'], 'cloud_image_sha256': profile['cloud_image_sha256'],
               'docker_version': profile['docker_version'], 'accepted': not problems,
               'measurement_acceptance': measurement_receipt, 'problems': problems}
    return receipt, summary


def check_archived(raw_path, receipt_path, profile_path=PROFILE):
    """Read-only publication gate: recompute a full batch and compare all receipts."""
    raw, target = Path(raw_path), Path(receipt_path)
    receipt, summary = assess_fixed(raw, profile_path, boot_only=False)
    if receipt['accepted'] is not True or not receipt['measurement_acceptance'] or receipt['measurement_acceptance']['accepted'] is not True:
        raise ValueError('Fixed-VM full acceptance failed: ' + '; '.join(receipt['problems']))
    stored = json.loads(target.read_text(encoding='utf-8'))
    if stored != receipt:
        raise ValueError('Stored fixed-VM receipt differs from the independent full recount')
    audit.check_outputs(summary, target.parent)
    if json.loads((target.parent / 'acceptance.json').read_text(encoding='utf-8')) != receipt['measurement_acceptance']:
        raise ValueError('Stored measurement acceptance differs from the independent recount')
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--artifacts', type=Path)
    mode.add_argument('--check', type=Path, metavar='RAW_BATCH', help='Read-only full five-case audit of an archived batch')
    parser.add_argument('--receipt', type=Path, help='Stored full receipt; only for --check')
    parser.add_argument('--output', type=Path)
    parser.add_argument('--run-id')
    parser.add_argument('--attempt', type=int)
    parser.add_argument('--protocol-commit')
    parser.add_argument('--profile', type=Path, default=PROFILE)
    parser.add_argument('--boot-only', action='store_true')
    args = parser.parse_args()
    if args.check:
        if args.boot_only or args.output or args.run_id or args.attempt or args.protocol_commit:
            parser.error('--check is a read-only full acceptance gate; creation and boot-only options are not accepted')
        target = args.receipt or args.check.parent / 'summaries' / args.check.name / 'fixed_vm_acceptance.json'
        print(json.dumps(check_archived(args.check, target, args.profile), indent=2))
        return 0
    if args.receipt or not args.output or not args.run_id or not args.attempt or not args.protocol_commit:
        parser.error('--artifacts requires --output, --run-id, --attempt and --protocol-commit')
    raw = args.output / ('fixed-vm-{}-attempt{}'.format(args.run_id, args.attempt))
    preserve_artifacts(args.artifacts, raw, args.run_id, args.attempt, args.protocol_commit)
    receipt, summary = assess_fixed(raw, args.profile, args.boot_only)
    if summary is not None:
        audit.write_outputs(summary, args.output / 'summary', receipt=receipt['measurement_acceptance'])
    (args.output / 'summary').mkdir(parents=True, exist_ok=True)
    encoded = json.dumps(receipt, indent=2) + '\n'
    (args.output / 'fixed_vm_acceptance.json').write_text(encoded, encoding='utf-8')
    (args.output / 'summary/fixed_vm_acceptance.json').write_text(encoded, encoding='utf-8')
    print(json.dumps(receipt, indent=2))
    return 0 if receipt['accepted'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
