"""Exercise full-history identity checks and the bounded historical CI exception."""
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock


REPO = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('audit_git_history', REPO / 'scripts' / 'audit_git_history.py')
auditor = importlib.util.module_from_spec(SPEC)
with mock.patch.object(sys, 'path', [str(REPO / 'scripts'), *sys.path]):
    SPEC.loader.exec_module(auditor)

ROSTER = [
    {'student_id': 'A2345', 'full_name': '测试成员', 'github_login': 'test-contributor'},
    {'student_id': 'B2345', 'full_name': 'Second Member', 'github_login': 'second-member'},
]
GOOD = '[A2345] 测试成员: add meaningful test evidence'
BAD = '[A2345] Add evidence without the full name'


class MessageIdentityTests(unittest.TestCase):
    def test_subject_body_and_historical_nonprefix_formats_are_accepted(self):
        for message in (GOOD, 'Add evidence\n\nStudent: A2345, 测试成员',
                        'docs: correct Second Member (B2345) login — 测试成员 (A2345)'):
            with self.subTest(message=message):
                self.assertEqual(auditor.message_violations(message, ROSTER), [])

    def test_missing_and_mismatched_id_name_pairs_are_rejected(self):
        for message, expected in ((BAD, 'missing_full_name'),
                                  ('[A2345] Second Member: add evidence', 'missing_full_name'),
                                  ('测试成员: add evidence', 'missing_student_id'),
                                  ('[C2345] 测试成员: add evidence', 'missing_student_id'),
                                  ('[A23456] 测试成员: add evidence', 'missing_student_id'),
                                  ('prefixA2345 测试成员', 'missing_student_id')):
            with self.subTest(message=message):
                self.assertEqual(auditor.message_violations(message, ROSTER), [expected])


class HistoryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='cs340-history-test-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / 'repo'
        self.root.mkdir()
        env = {key: value for key, value in os.environ.items() if not key.startswith('GIT_')}
        env.update(GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL=os.devnull,
                   GIT_TERMINAL_PROMPT='0', PYTHONDONTWRITEBYTECODE='1')
        patcher = mock.patch.dict(os.environ, env, clear=True)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.git('init', '-q')
        self.git('config', 'user.name', 'Test Contributor')
        self.git('config', 'user.email', 'tests@example.invalid')
        self.git('config', 'commit.gpgsign', 'false')
        self.write('docs/TEAM.csv', 'student_id,full_name,github_login\n'
                   'A2345,测试成员,test-contributor\nB2345,Second Member,second-member\n')
        (self.root / 'scripts').mkdir()
        for name in ('audit_git_history.py', 'check_repository.py'):
            shutil.copyfile(REPO / 'scripts' / name, self.root / 'scripts' / name)

    def git(self, *args):
        return subprocess.check_output(['git', '-C', str(self.root), *args],
                                       stderr=subprocess.PIPE).decode().strip()

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_text(text, encoding='utf-8')

    def commit(self, message=GOOD):
        self.git('commit', '--allow-empty', '-qm', message)
        return self.git('rev-parse', 'HEAD')

    def exception(self, sha, **changes):
        entry = {'commit': sha, 'student_id': 'A2345', 'github_login': 'test-contributor',
                 'message': BAD, 'violations': ['missing_full_name'],
                 'reason': 'Historical omission retained and reported as noncompliant.'}
        entry.update(changes)
        self.write('.github/commit-identity-exceptions.json',
                   json.dumps({'schema_version': 1, 'exceptions': [entry]}))

    def cli(self, *args, root=None):
        target = self.root if root is None else root
        return subprocess.run([sys.executable, str(target / 'scripts' / 'audit_git_history.py'), *args],
                              cwd=target, capture_output=True, text=True)

    def test_old_violation_is_found_behind_valid_tip(self):
        bad = self.commit(BAD)
        self.commit()
        result = auditor.audit(self.root)
        self.assertEqual(result['checked'], 2)
        self.assertEqual([item['commit'] for item in result['findings']], [bad])

    def test_all_merge_parents_and_merge_messages_are_audited(self):
        self.commit()
        original = self.git('symbolic-ref', '--short', 'HEAD')
        self.git('checkout', '-qb', 'side')
        bad = self.commit(BAD)
        self.git('checkout', '-q', original)
        self.commit()
        self.git('merge', '--no-ff', '-qm', 'Merge side without member identity', 'side')
        result = auditor.audit(self.root)
        self.assertEqual(result['checked'], 4)
        self.assertEqual({item['commit'] for item in result['findings']},
                         {bad, self.git('rev-parse', 'HEAD')})

    def test_bot_authorship_does_not_exempt_commit_messages(self):
        self.git('config', 'user.name', 'github-actions[bot]')
        self.commit('Archive evidence without member identity')
        result = self.cli('--allow-known-exceptions')
        self.assertEqual(result.returncode, 1)
        self.assertIn('NEW VIOLATION', result.stderr)

    def test_strict_audit_fails_known_violation_and_ci_warns_without_marking_compliant(self):
        bad = self.commit(BAD)
        self.commit()
        self.exception(bad)
        strict = self.cli()
        self.assertEqual(strict.returncode, 1, strict.stderr)
        self.assertIn('KNOWN HISTORICAL VIOLATION', strict.stderr)
        self.assertIn('1/2 compliant commits', strict.stdout)
        gate = self.cli('--allow-known-exceptions')
        self.assertEqual(gate.returncode, 0, gate.stderr)
        self.assertIn('KNOWN HISTORICAL VIOLATION', gate.stderr)
        self.assertIn('remain noncompliant', gate.stdout)
        self.assertNotIn('PASS:', gate.stdout)

    def test_ci_exception_never_covers_a_new_violation(self):
        known = self.commit(BAD)
        self.exception(known)
        new = self.commit('[A2345] Another change missing the full name')
        result = self.cli('--allow-known-exceptions')
        self.assertEqual(result.returncode, 1)
        self.assertIn(known, result.stderr)
        self.assertIn(new, result.stderr)
        self.assertIn('1 known historical violations; 1 new violations', result.stdout)

    def test_exception_requires_exact_sha_message_account_and_violation(self):
        bad = self.commit(BAD)
        for changes in ({'commit': bad[:12]}, {'message': 'Different message'},
                        {'github_login': 'unrelated-account'},
                        {'violations': ['missing_student_id']}, {'reason': ''}):
            with self.subTest(changes=changes):
                self.exception(bad, **changes)
                result = self.cli('--allow-known-exceptions')
                self.assertEqual(result.returncode, 2)
                self.assertIn('HISTORY AUDIT ERROR', result.stderr)
                self.assertNotIn('CI GATE:', result.stdout)

    def test_explicit_revision_audits_that_complete_graph(self):
        valid = self.commit()
        self.commit(BAD)
        result = self.cli('--revision', valid)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('1/1 compliant commits', result.stdout)

    def test_shallow_checkout_is_rejected_even_when_its_tip_is_valid(self):
        self.git('add', '.')
        self.commit(BAD)
        self.commit()
        shallow = Path(self.temp.name) / 'shallow'
        subprocess.run(['git', 'clone', '-q', '--depth=1', self.root.as_uri(), str(shallow)],
                       check=True, capture_output=True)
        result = self.cli('--allow-known-exceptions', root=shallow)
        self.assertEqual(result.returncode, 2)
        self.assertIn('Complete history is required', result.stderr)
        self.assertNotIn('compliant commits', result.stdout)

    def test_violation_output_does_not_repeat_commit_message_content(self):
        sensitive_text = 'ghp_' + 'A' * 24
        self.commit('Unattributed message containing ' + sensitive_text)
        result = self.cli()
        self.assertEqual(result.returncode, 1)
        self.assertNotIn(sensitive_text, result.stdout + result.stderr)

    def test_invalid_or_duplicate_roster_is_rejected(self):
        self.commit()
        for content in ('full_name,github_login\n测试成员,test-contributor\n',
                        'student_id,full_name,github_login\n'
                        'A2345,测试成员,test-contributor\nA2345,Other Name,other-account\n'):
            with self.subTest(content=content):
                self.write('docs/TEAM.csv', content)
                result = self.cli()
                self.assertEqual(result.returncode, 2)
                self.assertIn('TEAM.csv', result.stderr)


if __name__ == '__main__':
    unittest.main()
