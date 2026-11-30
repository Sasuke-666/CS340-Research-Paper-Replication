#!/usr/bin/env python3
"""Verify dated individual evidence against the complete, fixed Git baseline.

Git object facts are checked locally. GitHub account associations and push events
remain dated API observations; this command performs no fresh authentication and
does not override the repository-wide strict identity audit.
"""
from __future__ import annotations

import argparse
from collections import Counter
import csv
from datetime import date, datetime, timedelta, timezone
import io
import json
from pathlib import Path
import re
import subprocess
import sys


DEFAULT_EVIDENCE = 'docs/validation/git-history-20261130/individual-1240001201.json'


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def git(root: Path, *args: str) -> str:
    return subprocess.check_output(
        ['git', '--no-replace-objects', '-C', str(root), *args],
        stderr=subprocess.PIPE).decode('utf-8')


def epoch(value: str) -> int:
    parsed = datetime.fromisoformat(value.replace('Z', '+00:00'))
    require(parsed.tzinfo is not None, 'A timestamp lacks its timezone.')
    return int(parsed.timestamp())


def identity_present(message: str, member: dict) -> bool:
    return (re.search(r'(?<![A-Za-z0-9_-])' + re.escape(member['student_id'])
                      + r'(?![A-Za-z0-9_-])', message) is not None
            and member['full_name'] in message)


def history(root: Path, baseline: str) -> dict[str, dict]:
    require(re.fullmatch(r'[0-9a-f]{40}', baseline) is not None,
            'The baseline must be a complete commit SHA.')
    require(git(root, 'rev-parse', '--is-shallow-repository').strip() == 'false',
            'Complete Git history is required.')
    require(git(root, 'rev-parse', '--verify', baseline + '^{commit}').strip() == baseline,
            'The baseline does not identify the expected commit.')
    fields = git(root, 'log', baseline,
                 '--format=%H%x00%T%x00%P%x00%an%x00%ae%x00%at%x00%cn%x00%ce%x00%ct%x00%B%x00').split('\0')
    require(len(fields[:-1]) % 10 == 0, 'Could not parse the complete Git graph.')
    records = {}
    for i in range(0, len(fields) - 1, 10):
        sha, tree, parents, an, ae, at, cn, ce, ct, message = fields[i:i + 10]
        sha = sha.strip()
        require(re.fullmatch(r'[0-9a-f]{40}', sha) is not None,
                'A Git history entry has an invalid SHA.')
        records[sha] = {'sha': sha, 'tree_sha': tree, 'parents': parents.split(),
                        'author_name': an, 'author_email': ae, 'author_epoch': int(at),
                        'committer_name': cn, 'committer_email': ce,
                        'committer_epoch': int(ct), 'message': message.rstrip('\n')}
    require(bool(records), 'The baseline history is empty.')
    return records


def verify(root: Path, evidence_path: Path | None = None,
           expected_student_id: str | None = None) -> dict:
    path = evidence_path or root / DEFAULT_EVIDENCE
    data = json.loads(path.read_text(encoding='utf-8'))
    require(data.get('schema_version') == 1, 'Unsupported individual evidence schema.')
    baseline = data['audit_baseline_commit']
    actual = history(root, baseline)
    roster_fields = ('student_id', 'full_name', 'github_login')
    roster_text = git(root, 'show', baseline + ':docs/TEAM.csv')
    roster = [{key: row[key] for key in roster_fields}
              for row in csv.DictReader(io.StringIO(roster_text))]
    require(bool(roster), 'The baseline roster is empty.')
    require(data['roster'] == roster, 'The recorded roster differs from the baseline roster.')
    member = data['student']
    require(member in roster, 'The assessed student does not match the baseline roster.')
    if expected_student_id is not None:
        require(member['student_id'] == expected_student_id, 'The evidence concerns another student.')
    by_login = {row['github_login']: row for row in roster}
    require(len(by_login) == len(roster), 'The baseline roster contains duplicate accounts.')
    owner = member['github_login']
    rows = data['commits']
    require(isinstance(rows, list), 'Commit evidence must be a list.')
    recorded = {row['sha']: row for row in rows}
    require(len(recorded) == len(rows) and set(recorded) == set(actual),
            'Commit evidence omits, duplicates or adds baseline ancestors.')

    counts = Counter()
    bots = []
    own = []
    own_compliant = []
    group_violations = []
    for sha, row in recorded.items():
        obj = actual[sha]
        require(row['tree_sha'] == obj['tree_sha'] and row['parents'] == obj['parents'],
                'Recorded tree or parents differ from Git at ' + sha)
        require(row['message'].rstrip('\n') == obj['message'],
                'Recorded message differs from Git at ' + sha)
        for role in ('author', 'committer'):
            identity = row['git_' + role]
            require(identity['name'] == obj[role + '_name']
                    and identity['email'] == obj[role + '_email']
                    and epoch(identity['date']) == obj[role + '_epoch'],
                    'Recorded Git ' + role + ' differs from the object at ' + sha)
        login = row['author_login']
        raw_bot = obj['author_name'].endswith('[bot]')
        recorded_bot = row['author_type'] == 'Bot'
        require(raw_bot == recorded_bot, 'Automated authorship classification differs at ' + sha)
        if raw_bot:
            require(login == obj['author_name'], 'An automated archive was reassigned at ' + sha)
            bots.append(sha)
        else:
            require(row['author_type'] == 'User' and login in by_login,
                    'An account observation is outside the registered roster at ' + sha)
        counts[login] += 1
        if login == owner:
            require(not raw_bot, 'An automated archive cannot count as the student.')
            own.append(sha)
            if identity_present(obj['message'], member):
                own_compliant.append(sha)
        if not any(identity_present(obj['message'], person) for person in roster):
            group_violations.append(sha)
        require(row['html_url'] == 'https://github.com/' + data['repository'] + '/commit/' + sha,
                'A commit evidence URL differs from the recorded repository.')

    computed = {'main_reachable_commits': len(actual),
                'owner_author_account_commits': len(own),
                'owner_message_identity_compliant': len(own_compliant),
                'owner_message_identity_noncompliant': len(own) - len(own_compliant),
                'other_student_author_account_commits': len(actual) - len(own) - len(bots),
                'automated_archive_commits_excluded_from_owner_personal_count': len(bots),
                'all_message_identity_compliant': len(actual) - len(group_violations),
                'all_message_identity_noncompliant': len(group_violations),
                'author_account_counts': dict(counts)}
    require(data['counts'] == computed, 'Reported counts differ from the verified evidence.')
    require(bool(own) and len(own_compliant) == len(own),
            'The student message-compliance claim is not supported.')

    clarification = data['historical_identity_clarification']
    omission = clarification['commit']
    require(set(group_violations) == {omission},
            'The stated historical omission differs from the baseline findings.')
    missing = recorded[omission]
    person = by_login[clarification['author_login']]
    require(clarification['original_message'] == actual[omission]['message']
            and clarification['author_login'] == missing['author_login']
            and clarification['committer_login'] == missing['committer_login']
            and clarification['roster_student_id'] == person['student_id']
            and clarification['roster_full_name'] == person['full_name']
            and clarification['violation'] == 'missing_full_name'
            and person['student_id'] in actual[omission]['message']
            and person['full_name'] not in actual[omission]['message']
            and clarification['original_commit_message_changed'] is False,
            'The historical identity clarification is inaccurate.')

    events = data['weekly_push_upper_bounds']
    event_ids = set()
    for event in events:
        start = date.fromisoformat(event['window_start'])
        end = date.fromisoformat(event['window_end'])
        published = datetime.fromtimestamp(epoch(event['created_at_utc']),
                                           timezone(timedelta(hours=8))).date()
        require(start.weekday() == 0 and end - start == timedelta(days=6)
                and start <= published <= end,
                'A recorded push upper bound is outside its planning week.')
        require(event['id'] not in event_ids and event['event'] == 'push'
                and event['head_branch'] == 'main' and event['actor_login'] == owner
                and event['head_sha'] in recorded
                and recorded[event['head_sha']]['author_login'] == owner,
                'A weekly record is not the stated owner-associated main push.')
        require(event['html_url'] == 'https://github.com/' + data['repository']
                + '/actions/runs/' + str(event['id']), 'A workflow evidence URL is inconsistent.')
        event_ids.add(event['id'])

    for example in data['substantive_owner_examples']:
        sha = example['commit']
        require(sha in own and example['author_login'] == owner,
                'A substantive example is not an owner-associated baseline commit.')
        parents = actual[sha]['parents']
        changed = (git(root, 'diff', '--name-only', parents[0], sha).splitlines()
                   if parents else git(root, 'ls-tree', '-r', '--name-only', sha).splitlines())
        require(bool(example['paths']) and all(path in changed for path in example['paths']),
                'A claimed substantive path was not changed by ' + sha)

    return {'baseline': baseline, 'student_id': member['student_id'], 'owner': owner,
            'counts': computed, 'recorded_push_rows': len(events),
            'substantive_examples': len(data['substantive_owner_examples']),
            'account_observations_live_reauthenticated': False}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--evidence', default=DEFAULT_EVIDENCE)
    parser.add_argument('--student-id', default='1240001201')
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    try:
        result = verify(root, root / args.evidence, args.student_id)
    except (OSError, UnicodeError, subprocess.CalledProcessError, ValueError, TypeError, KeyError) as exc:
        print('INDIVIDUAL EVIDENCE ERROR: ' + str(exc), file=sys.stderr)
        return 1
    count = result['counts']
    print('Individual evidence verified against baseline ' + result['baseline'])
    print(f"{result['owner']}: {count['owner_message_identity_compliant']}/"
          f"{count['owner_author_account_commits']} messages contain that student's ID and full name.")
    print(f"{count['automated_archive_commits_excluded_from_owner_personal_count']} automated commits "
          f"remain separate; {count['all_message_identity_noncompliant']} repository-wide historical "
          'message violation remains recorded.')
    print('Account and push metadata are dated API observations, not fresh authentication or a grade.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
