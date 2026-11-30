#!/usr/bin/env python3
"""Audit every reachable commit message against the registered team roster.

Strict mode reports historical violations as failures. The CI option accepts
only exact, recorded historical exceptions and still reports them as violations.
This checks message identity format, not GitHub account ownership, contribution
quality, or weekly push dates. Merge and automated commits are included.
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
import re
import subprocess
import sys

from check_repository import validate_identity


def load_roster(path: Path) -> list[dict[str, str]]:
    with path.open(encoding='utf-8-sig', newline='') as handle:
        reader = csv.DictReader(handle)
        if not {'student_id', 'full_name', 'github_login'}.issubset(reader.fieldnames or []):
            raise ValueError('TEAM.csv must include student_id, full_name, and github_login.')
        members = list(reader)
    if not members:
        raise ValueError('TEAM.csv must contain the registered team members.')
    for member in members:
        validate_identity(member['student_id'], member['full_name'])
        if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9-]{0,38}', member['github_login'] or ''):
            raise ValueError('TEAM.csv contains an invalid GitHub login.')
    for key in ('student_id', 'full_name', 'github_login'):
        values = [member[key].casefold() for member in members]
        if len(set(values)) != len(values):
            raise ValueError(f'TEAM.csv contains duplicate {key} values.')
    return members


def require_roster_identity(student_id: str, full_name: str,
                            roster: list[dict[str, str]]) -> None:
    if not any(member['student_id'] == student_id and member['full_name'] == full_name
               for member in roster):
        raise ValueError('Configured student ID and full name must match one TEAM.csv member.')


def message_violations(message: str, roster: list[dict[str, str]]) -> list[str]:
    """The course requires ID and full name in the message, not a fixed prefix."""
    members = [member for member in roster
               if re.search(r'(?<![A-Za-z0-9_-])' + re.escape(member['student_id'])
                            + r'(?![A-Za-z0-9_-])', message)]
    if not members:
        return ['missing_student_id']
    if not any(member['full_name'] in message for member in members):
        return ['missing_full_name']
    return []


def git(root: Path, *args: str) -> bytes:
    return subprocess.run(['git', '--no-replace-objects', '-C', str(root), *args],
                          check=True, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE).stdout


def read_history(root: Path, revision: str) -> tuple[str, dict[str, str]]:
    if git(root, 'rev-parse', '--is-shallow-repository').strip() != b'false':
        raise ValueError('Complete history is required; fetch with --unshallow or fetch-depth: 0.')
    resolved = git(root, 'rev-parse', '--verify', '--end-of-options',
                   revision + '^{commit}').decode().strip()
    # All ancestors, including every merge parent; never use --first-parent.
    fields = git(root, 'log', resolved, '--format=%H%x00%B%x00').decode('utf-8').split('\0')
    commits = {}
    for index in range(0, len(fields) - 1, 2):
        sha, message = fields[index].strip(), fields[index + 1].rstrip('\n')
        if not re.fullmatch(r'[0-9a-f]{40}', sha):
            raise ValueError('Could not parse the complete commit history.')
        commits[sha] = message
    if not commits:
        raise ValueError('No commits were available to audit.')
    return resolved, commits


def load_exceptions(path: Path, roster: list[dict[str, str]]) -> dict[str, dict]:
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(data, dict) or data.get('schema_version') != 1:
        raise ValueError('Historical exception file must use schema_version 1.')
    entries = data.get('exceptions')
    if not isinstance(entries, list):
        raise ValueError('Historical exception file must contain an exceptions list.')
    exceptions = {}
    for entry in entries:
        if not isinstance(entry, dict):
            raise ValueError('Each historical exception must be a record.')
        sha = entry.get('commit', '')
        if not isinstance(sha, str) or not re.fullmatch(r'[0-9a-f]{40}', sha) or sha in exceptions:
            raise ValueError('Each historical exception needs a unique, complete commit SHA.')
        if not any(entry.get('student_id') == member['student_id']
                   and entry.get('github_login') == member['github_login'] for member in roster):
            raise ValueError('Historical exception account and student ID must match TEAM.csv.')
        if (not isinstance(entry.get('message'), str)
                or not isinstance(entry.get('reason'), str) or not entry['reason'].strip()
                or not isinstance(entry.get('violations'), list) or not entry['violations']
                or any(code not in {'missing_student_id', 'missing_full_name'}
                       for code in entry['violations'])):
            raise ValueError('Historical exception needs an exact message, violations, and reason.')
        exceptions[sha] = entry
    return exceptions


def audit(root: Path, revision: str = 'HEAD') -> dict:
    roster = load_roster(root / 'docs' / 'TEAM.csv')
    exceptions = load_exceptions(root / '.github' / 'commit-identity-exceptions.json', roster)
    resolved, commits = read_history(root, revision)
    findings = []
    for sha, message in commits.items():
        violations = message_violations(message, roster)
        exception = exceptions.get(sha)
        if exception and (exception['message'] != message
                          or set(exception['violations']) != set(violations)):
            raise ValueError(f'Historical exception does not match the actual violation at {sha}.')
        if violations:
            findings.append({'commit': sha, 'violations': violations, 'exception': exception})
    return {'revision': resolved, 'checked': len(commits), 'findings': findings}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--revision', default='HEAD', help='Audit all ancestors of this commit (default: HEAD).')
    parser.add_argument('--allow-known-exceptions', action='store_true',
                        help='CI gate: warn on exact recorded violations; fail on every new violation.')
    args = parser.parse_args()
    try:
        result = audit(Path(__file__).resolve().parents[1], args.revision)
    except (OSError, UnicodeError, subprocess.CalledProcessError, ValueError, TypeError) as exc:
        print(f'HISTORY AUDIT ERROR: {exc}', file=sys.stderr)
        return 2
    findings = result['findings']
    known = sum(finding['exception'] is not None for finding in findings)
    new = len(findings) - known
    for finding in findings:
        exception = finding['exception']
        label = 'WARNING: KNOWN HISTORICAL VIOLATION' if exception else 'FAIL: NEW VIOLATION'
        print(f"{label}: {finding['commit']}: {', '.join(finding['violations'])}", file=sys.stderr)
        if exception:
            print(f"  Account: {exception['github_login']}. {exception['reason']}", file=sys.stderr)
    compliant = result['checked'] - len(findings)
    print(f"Message identity format: {compliant}/{result['checked']} compliant commits; "
          f'{known} known historical violations; {new} new violations.')
    if new or (known and not args.allow_known_exceptions):
        print('FAIL: strict history compliance has not been met.', file=sys.stderr)
        return 1
    if known:
        print('CI GATE: no new violations; recorded historical violations remain noncompliant.')
    else:
        print('PASS: every reachable commit message includes a registered ID and full name.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
