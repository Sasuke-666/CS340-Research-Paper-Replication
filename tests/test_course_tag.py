"""Verify that course-tag migration preserves originals and fails closed."""
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import test_final_submission as fixtures

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import finalize_course_tag as course
from package_final_submission import package


class ReleaseService:
    """A local boundary with explicit observable state and interrupted operations."""
    def __init__(self, baseline, expected, notes, target):
        self.expected = expected
        self.target = target
        self.main = target
        self.refs = {course.COURSE_TAG: course.ORIGINAL_COMMIT, course.VERSION_TAG: target}
        self.old = dict(copy.deepcopy(baseline), id=course.ORIGINAL_RELEASE_ID,
                        draft=False, prerelease=False)
        self.version = {'id': 800, 'tag_name': course.VERSION_TAG, 'draft': False,
                        'prerelease': False, 'published_at': '2026-11-30T10:00:00Z',
                        'body': notes, 'assets': [self.asset(name) for name in expected]}
        self.canonical = None
        self.mutations = []
        self.fail_at = None
        self.corrupt_backup = False
        self.race_before_push = False

    def asset(self, name):
        row = self.expected[name]
        return {'id': 1000 + list(self.expected).index(name), 'name': name,
                'size': row['size'], 'digest': row['digest'], 'state': 'uploaded'}

    def release(self, tag):
        if tag == course.VERSION_TAG:
            return self.version
        if self.old['tag_name'] == tag:
            return self.old
        if tag == course.COURSE_TAG:
            return self.canonical
        return None

    def original(self):
        return self.old

    def ref(self, name):
        if name == 'heads/main':
            return self.main
        return self.refs.get(name.split('/', 1)[1])

    def version_commit(self):
        return self.refs.get(course.VERSION_TAG)

    def mutation(self, name):
        self.mutations.append(name)
        if self.fail_at == name:
            raise ValueError('Simulated interrupted stage: ' + name)

    def create_archive_tag(self):
        self.mutation('backup')
        if course.ARCHIVE_TAG in self.refs:
            raise AssertionError('Attempted to overwrite the archive tag')
        self.refs[course.ARCHIVE_TAG] = course.ORIGINAL_COMMIT

    def archive_release(self, body):
        self.mutation('archive')
        if self.refs.get(course.ARCHIVE_TAG) != course.ORIGINAL_COMMIT:
            raise AssertionError('Release changed before verified tag backup')
        self.old.update(tag_name=course.ARCHIVE_TAG, body=body)
        if self.corrupt_backup:
            self.old['assets'][0]['digest'] = 'sha256:' + '0' * 64

    def move_course_tag(self, target):
        self.mutation('move')
        if self.old['tag_name'] != course.ARCHIVE_TAG:
            raise AssertionError('Tag moved before preserving original release')
        if self.race_before_push:
            self.refs[course.COURSE_TAG] = 'f' * 40
        course.require(self.refs[course.COURSE_TAG] == course.ORIGINAL_COMMIT,
                       'Exact-old-SHA lease rejected the concurrent change')
        self.refs[course.COURSE_TAG] = target

    def create_draft(self, target, body):
        self.mutation('create')
        if self.canonical is not None or self.refs[course.COURSE_TAG] != target:
            raise AssertionError('Draft would overwrite an existing release or reference wrong source')
        self.canonical = {'id': 900, 'tag_name': course.COURSE_TAG, 'body': body,
                          'draft': True, 'prerelease': False, 'published_at': None, 'assets': []}

    def upload(self, path):
        self.mutation('upload')
        if not self.canonical['draft']:
            raise AssertionError('Uploading into an already published release')
        if any(row['name'] == path.name for row in self.canonical['assets']):
            raise AssertionError('Attempted to clobber an existing asset')
        self.canonical['assets'].append(self.asset(path.name))

    def publish_draft(self, release_id):
        self.mutation('publish')
        if release_id != self.canonical['id'] or len(self.canonical['assets']) != 7:
            raise AssertionError('Publishing incomplete or different release')
        self.canonical.update(draft=False, published_at='2026-11-30T10:30:00Z')


class CourseTagTests(unittest.TestCase):
    def setUp(self):
        fixture = fixtures.FinalSubmissionTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        self.root, self.data = fixture.root, fixture.data
        self.data['tag'] = course.VERSION_TAG
        # The VM checker has its own raw-log negative tests. This boundary fixture
        # exercises the release's mandatory full-scope gate with explicit results.
        self.vm_receipt = {
            'scope': course.FIXED_VM_SCOPE, 'accepted': True, 'run_id': 'fixture-run',
            'profile_sha256': 'a' * 64,
            'measurement_acceptance': {'accepted': True, 'cases': list(course.fixed_vm.CASES),
                'repeats_per_method': 3, 'outer_timeout_seconds': 240, 'complete_pairs': 15,
                'diagnostic_eligible': 40, 'comparison_counts': {'comparison_attempts': 30,
                    'comparison_complete': 30, 'comparison_eligible': 30, 'diagnostic_attempts': 40}}}
        receipt_name = 'results/fixed-vm/fixed_vm_acceptance.json'
        raw_name = 'results/fixed-vm/raw'
        for name, value in ((receipt_name, self.vm_receipt), (raw_name + '/archive_manifest.json', {})):
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(value), encoding='utf-8')
            self.data['sources'].append({'path': name, 'size_bytes': path.stat().st_size,
                                         'sha256': hashlib.sha256(path.read_bytes()).hexdigest()})
        self.data['technical_validation'] = {'fixed_vm_receipt': receipt_name, 'fixed_vm_raw': raw_name}
        vm_patch = patch.object(course.fixed_vm, 'check_archived', create=True, return_value=self.vm_receipt)
        self.vm_checker = vm_patch.start()
        self.addCleanup(vm_patch.stop)
        self.git = fixtures.commit_fixture(self.root, self.data)
        self.original_commit = self.data['source_commit']
        patcher = patch.object(course, 'ORIGINAL_COMMIT', self.original_commit)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.baseline = json.loads((ROOT / course.BASELINE_PATH).read_text())
        self.baseline['old_commit'] = self.original_commit
        baseline_path = self.root / course.BASELINE_PATH
        baseline_path.parent.mkdir(exist_ok=True)
        baseline_path.write_text(json.dumps(self.baseline), encoding='utf-8')
        self.git('add', course.BASELINE_PATH)
        self.git('commit', '--quiet', '-m', 'Record synthetic original-release baseline')
        self.target = self.git('rev-parse', 'HEAD')
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.bundle = Path(temporary.name) / 'CS340_Final_Deliverables_20261124.zip'
        package(self.root, self.bundle)
        self.baseline, self.expected, self.notes, _ = course.local_inputs(self.root, self.bundle, self.target)
        self.service = self.new_service()

    def new_service(self):
        return ReleaseService(self.baseline, self.expected, self.notes, self.target)

    def finalize(self, apply=False):
        return course.finalize(self.root, self.bundle, self.target, apply=apply, api=self.service)

    def test_read_only_check_reports_needs_mutation_without_changing_anything(self):
        old = copy.deepcopy(self.service.old)
        result = self.finalize()
        self.assertEqual(result['status'], 'needs_mutation')
        self.assertEqual(result['verified_course_assets'], 0)
        self.assertEqual(self.service.mutations, [])
        self.assertEqual(self.service.old, old)

    def test_complete_migration_preserves_original_assets_and_reruns_read_only(self):
        original_assets = copy.deepcopy(self.service.old['assets'])
        original_published = self.service.old['published_at']
        result = self.finalize(apply=True)
        self.assertEqual(result['status'], 'verified')
        self.assertEqual(result['verified_course_assets'], 7)
        self.assertEqual(self.service.old['id'], course.ORIGINAL_RELEASE_ID)
        self.assertEqual(self.service.old['assets'], original_assets)
        self.assertEqual(self.service.old['published_at'], original_published)
        self.assertTrue(self.service.old['body'].startswith(self.baseline['body']))
        self.assertEqual(self.service.refs[course.ARCHIVE_TAG], self.original_commit)
        self.assertEqual(self.service.refs[course.COURSE_TAG], self.target)
        self.assertEqual(self.service.refs[course.VERSION_TAG], self.target)
        self.assertEqual(self.service.main, self.target)
        self.assertEqual(self.service.canonical['assets'],
                         [self.service.asset(name) for name in sorted(self.expected)])
        mutations = list(self.service.mutations)
        self.assertEqual(self.finalize(apply=True)['status'], 'verified')
        self.assertEqual(self.finalize()['status'], 'verified')
        self.assertEqual(self.service.mutations, mutations)

    def test_every_interrupted_stage_can_resume_without_overwriting_originals(self):
        for stage in ('backup', 'archive', 'move', 'create', 'upload', 'publish'):
            with self.subTest(stage=stage):
                self.service = self.new_service()
                self.service.fail_at = stage
                assets = copy.deepcopy(self.service.old['assets'])
                with self.assertRaisesRegex(ValueError, 'interrupted stage'):
                    self.finalize(apply=True)
                self.assertEqual(self.service.old['assets'], assets)
                self.assertEqual(self.service.main, self.target)
                self.service.fail_at = None
                self.assertEqual(self.finalize(apply=True)['status'], 'verified')
                self.assertEqual(self.service.old['assets'], assets)

    def test_partial_draft_upload_resumes_only_missing_assets(self):
        self.service.fail_at = 'publish'
        with self.assertRaises(ValueError):
            self.finalize(apply=True)
        self.service.fail_at = None
        self.service.canonical['assets'] = self.service.canonical['assets'][:2]
        self.service.mutations.clear()
        self.assertEqual(self.finalize(apply=True)['status'], 'verified')
        self.assertEqual(self.service.mutations.count('upload'), 5)
        self.assertNotIn('create', self.service.mutations)

    def test_unpublished_or_mismatched_version_blocks_every_mutation(self):
        for issue in ('missing', 'draft', 'wrong_tag', 'missing_asset', 'missing_digest', 'wrong_digest', 'wrong_notes'):
            with self.subTest(issue=issue):
                self.service = self.new_service()
                if issue == 'missing':
                    self.service.version = None
                elif issue == 'draft':
                    self.service.version['draft'] = True
                elif issue == 'wrong_tag':
                    self.service.refs[course.VERSION_TAG] = 'a' * 40
                elif issue == 'missing_asset':
                    self.service.version['assets'].pop()
                elif issue == 'missing_digest':
                    self.service.version['assets'][0].pop('digest')
                elif issue == 'wrong_digest':
                    self.service.version['assets'][0]['digest'] = 'sha256:' + 'a' * 64
                else:
                    self.service.version['body'] = 'Unrelated release notes'
                with self.assertRaises(ValueError):
                    self.finalize(apply=True)
                self.assertEqual(self.service.mutations, [])

    def test_changed_or_immutable_original_is_never_mutated(self):
        for issue in ('asset_id', 'digest', 'size', 'name', 'body', 'published_at', 'immutable'):
            with self.subTest(issue=issue):
                self.service = self.new_service()
                if issue == 'asset_id':
                    self.service.old['assets'][0]['id'] += 1
                elif issue == 'digest':
                    self.service.old['assets'][0]['digest'] = None
                elif issue == 'size':
                    self.service.old['assets'][0]['size'] += 1
                elif issue == 'immutable':
                    self.service.old['immutable'] = True
                else:
                    self.service.old[issue] = 'Changed by another actor'
                with self.assertRaises(ValueError):
                    self.finalize(apply=True)
                self.assertEqual(self.service.mutations, [])

    def test_corrupt_archive_is_detected_before_moving_course_tag(self):
        self.service.corrupt_backup = True
        with self.assertRaisesRegex(ValueError, 'Original asset'):
            self.finalize(apply=True)
        self.assertEqual(self.service.refs[course.COURSE_TAG], self.original_commit)
        self.assertNotIn('move', self.service.mutations)
        self.assertIsNone(self.service.canonical)

    def test_unexpected_archive_or_course_ref_is_not_overwritten(self):
        for tag in (course.ARCHIVE_TAG, course.COURSE_TAG):
            with self.subTest(tag=tag):
                self.service = self.new_service()
                self.service.refs[tag] = 'a' * 40
                with self.assertRaises(ValueError):
                    self.finalize(apply=True)
                self.assertEqual(self.service.mutations, [])

    def test_concurrent_tag_change_fails_lease_after_preserving_backup(self):
        self.service.race_before_push = True
        with self.assertRaisesRegex(ValueError, 'lease rejected'):
            self.finalize(apply=True)
        self.assertEqual(self.service.refs[course.ARCHIVE_TAG], self.original_commit)
        self.assertEqual(self.service.refs[course.COURSE_TAG], 'f' * 40)
        self.assertEqual(self.service.old['tag_name'], course.ARCHIVE_TAG)
        self.assertIsNone(self.service.canonical)

    def test_changed_main_is_rejected_without_mutation(self):
        self.service.main = 'a' * 40
        with self.assertRaisesRegex(ValueError, 'Remote main'):
            self.finalize(apply=True)
        self.assertEqual(self.service.mutations, [])

    def test_existing_bad_draft_asset_is_retained_and_never_clobbered(self):
        self.service.fail_at = 'publish'
        with self.assertRaises(ValueError):
            self.finalize(apply=True)
        self.service.fail_at = None
        self.service.canonical['assets'][0]['digest'] = 'sha256:' + '0' * 64
        before = copy.deepcopy(self.service.canonical)
        self.service.mutations.clear()
        with self.assertRaisesRegex(ValueError, 'asset bytes differ'):
            self.finalize(apply=True)
        self.assertEqual(self.service.canonical, before)
        self.assertEqual(self.service.mutations, [])

    def test_stale_source_or_zip_fails_before_remote_mutation(self):
        original = self.bundle.read_bytes()
        self.bundle.write_bytes(original + b'stale')
        with self.assertRaisesRegex(ValueError, 'ZIP differs'):
            self.finalize(apply=True)
        self.bundle.write_bytes(original)
        (self.root / 'report/EXPANDED_REPORT.md').write_text('Changed source')
        with self.assertRaises(ValueError):
            self.finalize(apply=True)
        self.assertEqual(self.service.mutations, [])

    def test_vm_boot_only_failed_or_incomplete_experiment_never_reaches_remote_mutation(self):
        for issue in ('boot_only', 'failed', 'no_measurement', 'short_comparisons', 'short_diagnostics'):
            with self.subTest(issue=issue):
                result = copy.deepcopy(self.vm_receipt)
                if issue == 'boot_only':
                    result['scope'] = 'Fixed-kernel VM boot check'
                elif issue == 'failed':
                    result['accepted'] = False
                elif issue == 'no_measurement':
                    result['measurement_acceptance'] = None
                elif issue == 'short_comparisons':
                    result['measurement_acceptance']['comparison_counts']['comparison_complete'] = 29
                else:
                    result['measurement_acceptance']['diagnostic_eligible'] = 39
                self.vm_checker.return_value = result
                with self.assertRaises(ValueError):
                    self.finalize(apply=True)
                self.assertEqual(self.service.mutations, [])

    def test_vm_archive_is_recomputed_with_manifest_paths_and_current_profile(self):
        self.vm_checker.reset_mock()
        self.finalize()
        self.vm_checker.assert_called_once_with(
            self.root / 'results/fixed-vm/raw', self.root / 'results/fixed-vm/fixed_vm_acceptance.json',
            self.root / 'experiments/environment/period-fixed-vm.json')
        self.vm_checker.side_effect = ValueError('Missing post-kernel or main-experiment evidence')
        with self.assertRaisesRegex(ValueError, 'Missing post-kernel'):
            self.finalize(apply=True)
        self.assertEqual(self.service.mutations, [])

    def test_missing_vm_manifest_paths_or_path_escape_fail_before_remote_mutation(self):
        for validation in (None, {}, {'fixed_vm_receipt': '../outside.json',
                                     'fixed_vm_raw': 'results/fixed-vm/raw'}):
            with self.subTest(validation=validation):
                candidate = copy.deepcopy(self.data)
                candidate['technical_validation'] = validation
                (self.root / 'submission/FINAL_RELEASE.json').write_text(json.dumps(candidate))
                with self.assertRaises(ValueError):
                    self.finalize(apply=True)
                self.assertEqual(self.service.mutations, [])

    def test_api_403_or_404_is_not_retried_or_reinterpreted_as_missing(self):
        for status in (403, 404):
            with self.subTest(status=status):
                response = subprocess.CompletedProcess(['gh'], 1,
                    'HTTP/2.0 {} Fixture\n\n{{"message":"Denied"}}'.format(status), '')
                api = course.GitHub(self.root)
                with patch.object(course.subprocess, 'run', return_value=response) as run:
                    with self.assertRaisesRegex(ValueError, 'HTTP ' + str(status)):
                        api.archive_release(course.archive_body(self.baseline))
                self.assertEqual(run.call_count, 1)
                payload = json.loads(run.call_args.kwargs['input'])
                self.assertNotIn('target_commitish', payload)
                self.assertEqual(payload['tag_name'], course.ARCHIVE_TAG)

    def test_real_git_lease_updates_only_expected_tag_and_rejects_a_changed_ref(self):
        bare = self.bundle.parent / 'remote.git'
        subprocess.run(['git', 'init', '--bare', '--quiet', str(bare)], check=True)
        self.git('push', '--quiet', str(bare), self.target + ':refs/heads/main',
                 self.original_commit + ':refs/tags/' + course.COURSE_TAG)
        api = course.GitHub(self.root)
        with patch.object(course, 'REMOTE_URL', str(bare)):
            api.move_course_tag(self.target)
            self.git('commit', '--quiet', '--allow-empty', '-m', 'Concurrent fixture change')
            changed = self.git('rev-parse', 'HEAD')
            with self.assertRaisesRegex(ValueError, 'lease failed'):
                api.move_course_tag(changed)
        actual_tag = subprocess.check_output(['git', '-C', str(bare), 'rev-parse',
                                              'refs/tags/' + course.COURSE_TAG], text=True).strip()
        actual_main = subprocess.check_output(['git', '-C', str(bare), 'rev-parse',
                                               'refs/heads/main'], text=True).strip()
        self.assertEqual(actual_tag, self.target)
        self.assertEqual(actual_main, self.target)


if __name__ == '__main__':
    unittest.main()
