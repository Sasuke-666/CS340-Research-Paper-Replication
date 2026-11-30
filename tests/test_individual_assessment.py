"""Reject changes that would overstate a student's dated Git evidence."""
import copy
from datetime import datetime, timedelta, timezone
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest import mock


SPEC = importlib.util.spec_from_file_location(
    'individual_checker', Path(__file__).resolve().parents[1] / 'scripts/check_individual_assessment.py')
checker = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(checker)


class IndividualEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='cs340-individual-test-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        env = {key: value for key, value in os.environ.items() if not key.startswith('GIT_')}
        env.update(GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL=os.devnull,
                   GIT_TERMINAL_PROMPT='0', PYTHONDONTWRITEBYTECODE='1')
        patcher = mock.patch.dict(os.environ, env, clear=True)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.git('init', '-q')
        self.git('config', 'commit.gpgsign', 'false')
        self.roster = [
            {'student_id': 'A2345', 'full_name': 'Alice Example', 'github_login': 'alice'},
            {'student_id': 'B2345', 'full_name': 'Bob Example', 'github_login': 'bob'},
        ]
        (self.root / 'docs').mkdir()
        (self.root / 'docs/TEAM.csv').write_text(
            'student_id,full_name,github_login\nA2345,Alice Example,alice\nB2345,Bob Example,bob\n')
        self.first = self.commit('Alice Example', '[A2345] Alice Example: register test roster')
        (self.root / 'bob.txt').write_text('Synthetic member evidence\n')
        self.omission = self.commit('Bob Example', '[B2345] Add evidence without full name')
        (self.root / 'archive.txt').write_text('Synthetic archive\n')
        self.bot = self.commit('archive[bot]', '[A2345] Alice Example: preserve synthetic archive')
        (self.root / 'checks.py').write_text('print("synthetic check")\n')
        self.baseline = self.commit('Alice Example', '[A2345] Alice Example: add audit implementation')
        actual = checker.history(self.root, self.baseline)
        rows = []
        logins = {'Alice Example': 'alice', 'Bob Example': 'bob', 'archive[bot]': 'archive[bot]'}
        for sha, obj in actual.items():
            row = {key: obj[key] for key in ('sha', 'tree_sha', 'parents', 'message')}
            row.update(author_login=logins[obj['author_name']],
                       committer_login=logins[obj['committer_name']],
                       author_type='Bot' if obj['author_name'] == 'archive[bot]' else 'User',
                       html_url='https://github.com/example/course-audit/commit/' + sha)
            for role in ('author', 'committer'):
                row['git_' + role] = {'name': obj[role + '_name'], 'email': obj[role + '_email'],
                    'date': datetime.fromtimestamp(obj[role + '_epoch'], timezone.utc).isoformat()}
            rows.append(row)
        moment = datetime.now(timezone.utc)
        local = moment.astimezone(timezone(timedelta(hours=8))).date()
        monday = local - timedelta(days=local.weekday())
        self.data = {
            'schema_version': 1, 'repository': 'example/course-audit',
            'audit_baseline_commit': self.baseline, 'student': self.roster[0],
            'roster': self.roster, 'commits': rows,
            'counts': {'main_reachable_commits': 4, 'owner_author_account_commits': 2,
                'owner_message_identity_compliant': 2, 'owner_message_identity_noncompliant': 0,
                'other_student_author_account_commits': 1,
                'automated_archive_commits_excluded_from_owner_personal_count': 1,
                'all_message_identity_compliant': 3, 'all_message_identity_noncompliant': 1,
                'author_account_counts': {'alice': 2, 'bob': 1, 'archive[bot]': 1}},
            'historical_identity_clarification': {'commit': self.omission,
                'original_message': actual[self.omission]['message'], 'author_login': 'bob',
                'committer_login': 'bob', 'roster_student_id': 'B2345',
                'roster_full_name': 'Bob Example', 'violation': 'missing_full_name',
                'original_commit_message_changed': False},
            'weekly_push_upper_bounds': [{'id': 123, 'window_start': str(monday),
                'window_end': str(monday + timedelta(days=6)), 'created_at_utc': moment.isoformat(),
                'event': 'push', 'head_branch': 'main', 'actor_login': 'alice',
                'head_sha': self.baseline, 'html_url': 'https://github.com/example/course-audit/actions/runs/123'}],
            'substantive_owner_examples': [{'commit': self.baseline, 'author_login': 'alice',
                                             'paths': ['checks.py']}],
        }
        self.path = self.root / 'individual.json'

    def git(self, *args):
        return subprocess.check_output(['git', '-C', str(self.root), *args],
                                       stderr=subprocess.PIPE).decode().strip()

    def commit(self, name, message):
        self.git('config', 'user.name', name)
        self.git('config', 'user.email', name.split()[0].lower() + '@example.invalid')
        self.git('add', '.')
        self.git('commit', '-qm', message)
        return self.git('rev-parse', 'HEAD')

    def verify(self, data=None):
        self.path.write_text(json.dumps(self.data if data is None else data))
        return checker.verify(self.root, self.path, 'A2345')

    def test_verified_counts_are_derived_from_a_different_sized_graph(self):
        result = self.verify()
        self.assertEqual(result['counts']['owner_message_identity_compliant'], 2)
        self.assertEqual(result['counts']['automated_archive_commits_excluded_from_owner_personal_count'], 1)
        self.assertEqual(result['counts']['all_message_identity_noncompliant'], 1)
        self.assertFalse(result['account_observations_live_reauthenticated'])

    def test_changed_original_message_is_rejected(self):
        row = next(row for row in self.data['commits'] if row['sha'] == self.omission)
        row['message'] = '[B2345] Bob Example: retrospectively insert missing identity'
        with self.assertRaisesRegex(ValueError, 'message differs from Git'):
            self.verify()

    def test_omitted_or_duplicate_ancestor_is_rejected(self):
        original = copy.deepcopy(self.data)
        for records in (original['commits'][1:], original['commits'] + [original['commits'][0]]):
            modified = copy.deepcopy(original)
            modified['commits'] = records
            with self.assertRaisesRegex(ValueError, 'omits, duplicates or adds'):
                self.verify(modified)

    def test_bot_cannot_be_relabelled_as_a_personal_commit(self):
        row = next(row for row in self.data['commits'] if row['sha'] == self.bot)
        row['author_login'] = 'alice'
        row['author_type'] = 'User'
        with self.assertRaisesRegex(ValueError, 'Automated authorship classification'):
            self.verify()

    def test_inflated_personal_count_is_rejected(self):
        self.data['counts']['owner_message_identity_compliant'] = 999
        with self.assertRaisesRegex(ValueError, 'Reported counts differ'):
            self.verify()

    def test_historical_violation_cannot_be_presented_as_amended(self):
        self.data['historical_identity_clarification']['original_commit_message_changed'] = True
        with self.assertRaisesRegex(ValueError, 'clarification is inaccurate'):
            self.verify()

    def test_author_timestamp_cannot_be_backdated_in_the_snapshot(self):
        self.data['commits'][0]['git_author']['date'] = '2001-01-01T00:00:00Z'
        with self.assertRaisesRegex(ValueError, 'Git author differs'):
            self.verify()

    def test_weekly_evidence_requires_a_push_within_its_stated_week(self):
        original = copy.deepcopy(self.data)
        for changes in ({'event': 'workflow_dispatch'}, {'created_at_utc': '2001-01-01T00:00:00Z'},
                        {'actor_login': 'bob'}):
            modified = copy.deepcopy(original)
            modified['weekly_push_upper_bounds'][0].update(changes)
            with self.assertRaises(ValueError):
                self.verify(modified)

    def test_unchanged_path_cannot_support_a_claimed_code_contribution(self):
        self.data['substantive_owner_examples'][0]['paths'] = ['docs/TEAM.csv']
        with self.assertRaisesRegex(ValueError, 'substantive path was not changed'):
            self.verify()

    def test_personal_roster_cannot_be_swapped(self):
        self.data['student'] = self.roster[1]
        with self.assertRaisesRegex(ValueError, 'another student'):
            self.verify()

    def test_new_commits_do_not_silently_change_the_fixed_snapshot(self):
        (self.root / 'later.txt').write_text('Later work stays outside the recorded baseline.\n')
        self.commit('Alice Example', '[A2345] Alice Example: add later work')
        self.assertEqual(self.verify()['counts']['main_reachable_commits'], 4)


if __name__ == '__main__':
    unittest.main()
