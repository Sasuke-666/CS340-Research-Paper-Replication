#!/usr/bin/env python3
"""Check the pinned PERIOD userland and record the actual execution host.

Compatible with the pinned container's Python 3.6. This is environment evidence,
not a workload run or a claim that a different host reproduces historical data.
"""
import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import subprocess

DEFAULT_PROFILE = Path(__file__).resolve().parent.parent / 'experiments/environment/period-reference.json'


def load_profile(path):
    profile = json.loads(path.read_text(encoding='utf-8'))
    if profile.get('schema_version') != 1:
        raise ValueError('Unsupported environment profile schema')
    if not re.fullmatch(r'[0-9a-f]{40}', profile.get('upstream_commit', '')):
        raise ValueError('The upstream commit must be a full immutable SHA')
    if not re.fullmatch(r'wcventure/period@sha256:[0-9a-f]{64}', profile.get('image', '')):
        raise ValueError('The authors image must be pinned by SHA256 digest')
    if profile.get('upstream_url') != 'https://github.com/wcventure/PERIOD.git':
        raise ValueError('Unexpected upstream repository')
    return profile


def observe(command):
    try:
        result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                universal_newlines=True, timeout=20)
        return {'command': command, 'exit_code': result.returncode,
                'stdout': result.stdout.strip(), 'stderr': result.stderr.strip()}
    except (OSError, subprocess.TimeoutExpired) as error:
        return {'command': command, 'exit_code': None, 'error': type(error).__name__}


def os_release():
    path = Path('/etc/os-release')
    if not path.is_file():
        return {}
    return {key: value.strip('"') for key, value in
            (line.split('=', 1) for line in path.read_text(encoding='utf-8').splitlines()
             if '=' in line and not line.startswith('#'))}


def machine():
    details = {'system': platform.system(), 'architecture': platform.machine(),
               'kernel_release': platform.release(), 'kernel_version': platform.version(),
               'os_release': os_release(), 'python_version': platform.python_version(),
               'logical_cpus': os.cpu_count()}
    if hasattr(os, 'sched_getaffinity'):
        details['cpu_affinity'] = sorted(os.sched_getaffinity(0))
    for filename, key, prefix in [('/proc/cpuinfo', 'cpu_models', 'model name'),
                                  ('/proc/meminfo', 'memory_total', 'MemTotal:')]:
        path = Path(filename)
        if path.is_file():
            details[key] = sorted(set(line.split(':', 1)[1].strip()
                                     for line in path.read_text(encoding='utf-8').splitlines()
                                     if line.startswith(prefix)))
    return details


def check_kernel(actual, profile, strict, problems):
    reference = profile['host']['reference_kernel_release']
    matches = actual == reference
    if strict and not matches:
        problems.append('Kernel differs from strict reference: expected {}, observed {}'.format(reference, actual))
    return {'reference_release': reference, 'observed_release': actual,
            'matches_reference': matches, 'strict_reference_required': strict,
            'kernel_is_pinned_by_container': False}


def check_host(profile, strict):
    actual = machine()
    problems = []
    if actual['system'] != profile['host']['system'] or actual['architecture'] != profile['host']['architecture']:
        problems.append('The experiment requires an x86_64 Linux host')
    commands = {name: observe(command) for name, command in [
        ('git', ['git', '--version']), ('timeout', ['timeout', '--version']),
        ('docker_version', ['docker', 'version', '--format', '{{json .}}'])]}
    for name, result in commands.items():
        if result['exit_code'] != 0:
            problems.append('{} is unavailable or failed'.format(name))
    # Request a bounded, non-secret subset rather than dump Docker's full config.
    template = ('{"os_type":{{json .OSType}},"architecture":{{json .Architecture}},'
                '"kernel_release":{{json .KernelVersion}},"operating_system":{{json .OperatingSystem}},'
                '"cpus":{{json .NCPU}},"memory_bytes":{{json .MemTotal}},'
                '"server_version":{{json .ServerVersion}},"storage_driver":{{json .Driver}}}')
    info = observe(['docker', 'info', '--format', template])
    commands['docker_info'] = info
    daemon = {}
    if info['exit_code'] == 0:
        try:
            daemon = json.loads(info['stdout'])
        except (ValueError, TypeError):
            problems.append('Docker daemon information is not valid JSON')
    else:
        problems.append('The Docker daemon is unavailable or access is denied')
    if daemon and (daemon.get('os_type') != 'linux' or daemon.get('architecture') not in ('x86_64', 'amd64')):
        problems.append('The Docker daemon must run x86_64 Linux containers')
    kernel = check_kernel(daemon.get('kernel_release'), profile, strict, problems)
    return {'machine': actual, 'commands': commands, 'docker_daemon': daemon,
            'kernel_check': kernel, 'problems': problems}


def check_container(profile, strict, root):
    actual = machine()
    problems = []
    expected = profile['container']
    for key, field in [('ID', 'os_id'), ('VERSION_ID', 'os_version_id'), ('VERSION', 'os_version')]:
        if actual['os_release'].get(key) != expected[field]:
            problems.append('Container {} differs from the profile'.format(key))
    if actual['python_version'] != expected['python_version']:
        problems.append('Container Python version differs from the profile')
    commands = {name: observe(command) for name, command in [
        ('clang', ['clang', '--version']), ('gcc', ['gcc', '-dumpfullversion', '-dumpversion']),
        ('source', ['git', '-C', str(root), 'rev-parse', 'HEAD']),
        ('make', ['make', '--version']), ('cmake', ['cmake', '--version'])]}
    clang = re.search(r'\bclang version\s+(\S+)', commands['clang'].get('stdout', ''))
    if commands['clang']['exit_code'] != 0 or not clang or clang.group(1) != expected['clang_version']:
        problems.append('Container Clang version differs from the profile')
    if commands['gcc']['exit_code'] != 0 or commands['gcc'].get('stdout') != expected['gcc_version']:
        problems.append('Container GCC version differs from the profile')
    if commands['source']['exit_code'] != 0 or commands['source'].get('stdout') != profile['upstream_commit']:
        problems.append('Container source checkout differs from the immutable upstream commit')
    kernel = check_kernel(actual['kernel_release'], profile, strict, problems)
    return {'machine': actual, 'commands': commands, 'kernel_check': kernel, 'problems': problems}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--profile', type=Path, default=DEFAULT_PROFILE)
    parser.add_argument('--scope', choices=('host', 'container'), default='host')
    parser.add_argument('--root', type=Path, help='Pinned checkout; required for container checks')
    parser.add_argument('--strict-reference', action='store_true',
                        help='Also require the reference Docker daemon/container kernel; does not install it')
    parser.add_argument('--print-pin', choices=('upstream_url', 'upstream_commit', 'image'))
    args = parser.parse_args()
    try:
        profile = load_profile(args.profile)
    except (OSError, ValueError, KeyError) as error:
        parser.error(str(error))
    if args.print_pin:
        print(profile[args.print_pin])
        return 0
    if args.scope == 'container' and args.root is None:
        parser.error('--root is required for container checks')
    result = (check_host(profile, args.strict_reference) if args.scope == 'host' else
              check_container(profile, args.strict_reference, args.root))
    result.update({'schema_version': 1, 'scope': args.scope,
                   'captured_at_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
                   'mode': 'strict-reference' if args.strict_reference else 'new-host',
                   'profile_sha256': hashlib.sha256(args.profile.read_bytes()).hexdigest(),
                   'kernel_policy': profile['kernel_policy'],
                   'passed': not result['problems']})
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result['passed'] else 2


if __name__ == '__main__':
    raise SystemExit(main())
