#!/usr/bin/env python3
"""Preserve the original release, then bind course tag v1.0 to verified v1.0.4.

Default/--check is read-only and reports verified or needs_mutation. --apply
performs the bounded migration only after the strict current-source gate and
seven published v1.0.4 asset digests agree. A failed stage is retained for a
checked rerun; no release/asset is deleted or overwritten and no branch moves.

Git authentication must already be configured for the exact repository. An
old-release metadata update can additionally require Workflows:write; the
Actions GITHUB_TOKEN cannot acquire that permission. HTTP 403/404 stops this
script without a workaround. An authorized operator can perform that exact
archive metadata update and rerun; its result must still match the baseline.

API contracts: https://docs.github.com/en/rest/releases/releases#update-a-release
https://git-scm.com/docs/git-push (--force-with-lease=<refname>:<expect>)
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

from check_final_submission import check, checked_path, require
from package_final_submission import package
from publish_final_release import REPOSITORY, gh_json, remote_release, remote_tag_commit
import check_fixed_vm_acceptance as fixed_vm


COURSE_TAG = 'v1.0'
VERSION_TAG = 'v1.0.4'
ARCHIVE_TAG = 'v1.0-original-20261124'
ORIGINAL_COMMIT = '7634e7e381983d5092f9a3e764d0b84f2e4263b7'
ORIGINAL_RELEASE_ID = 456449405
REMOTE_URL = 'https://github.com/' + REPOSITORY + '.git'
BASELINE_PATH = '.github/course-release-original.json'
FIXED_VM_SCOPE = 'Fixed-kernel VM five-case engineering acceptance'


def digest(data):
    return 'sha256:' + hashlib.sha256(data).hexdigest()


def asset_map(rows):
    require(isinstance(rows, list), 'Release assets must be an array')
    result = {}
    for row in rows:
        require(isinstance(row, dict), 'Release assets must be records')
        name = row.get('name')
        require(isinstance(name, str) and name and name not in result,
                'Release asset names must be distinct')
        require(row.get('state') == 'uploaded' and isinstance(row.get('size'), int)
                and row['size'] > 0 and isinstance(row.get('digest'), str)
                and re.fullmatch(r'sha256:[0-9a-f]{64}', row['digest']),
                'Every release asset needs an uploaded state, size and SHA256 digest: ' + name)
        result[name] = row
    return result


def load_baseline(root):
    baseline = json.loads(checked_path(root, BASELINE_PATH).read_text(encoding='utf-8'))
    require(baseline.get('schema_version') == 1 and baseline.get('repository') == REPOSITORY
            and baseline.get('old_commit') == ORIGINAL_COMMIT
            and baseline.get('release_id') == ORIGINAL_RELEASE_ID
            and baseline.get('tag_name') == COURSE_TAG,
            'The original-release baseline does not match this authorized migration')
    body = baseline.get('body')
    require(isinstance(body, str) and digest(body.encode()) == 'sha256:' + baseline.get('body_sha256', ''),
            'The original release body differs from its recorded digest')
    rows = asset_map(baseline.get('assets'))
    require(len(rows) == 7 and len({row.get('id') for row in rows.values()}) == 7,
            'The original-release baseline must preserve seven distinct asset IDs')
    return baseline


def archive_body(baseline):
    return baseline['body'] + (
        '\n\n---\n## Historical archive notice\n\n'
        'This original 24 November 2026 release was formerly published as `v1.0`. '
        'Its original release ID, publication date and all seven asset IDs/bytes are preserved. '
        'The original text and files above retain their historical references to `v1.0`. '
        'To inspect that historical source, use `' + ARCHIVE_TAG + '` at commit `'
        + ORIGINAL_COMMIT + '`. The course final `v1.0` is a separate release of the '
        'same verified snapshot as `v1.0.4`; see its manifest and release evidence.\n')


def course_body(notes, target):
    return notes + ('\n\n---\n## Course tag binding\n\n'
                    '`v1.0` and `v1.0.4` identify commit `' + target + '` and the same '
                    'seven SHA256-verified assets. The unchanged manifest inside both '
                    'bundles records version `v1.0.4`. The original 24 November release '
                    'is preserved at `' + ARCHIVE_TAG + '`.\n')


def verify_original(release, baseline):
    require(release and release.get('id') == ORIGINAL_RELEASE_ID,
            'The original release ID is missing or different')
    require(release.get('tag_name') in (COURSE_TAG, ARCHIVE_TAG)
            and release.get('draft') is False and release.get('prerelease') is False,
            'The original release is in an unexpected state')
    for field in ('name', 'created_at', 'published_at'):
        require(release.get(field) == baseline.get(field), 'Original release metadata changed: ' + field)
    require(release.get('body') in (baseline['body'], archive_body(baseline)),
            'Original release notes changed outside the documented archive notice')
    actual, expected = asset_map(release.get('assets')), asset_map(baseline['assets'])
    require(actual.keys() == expected.keys(), 'Original release assets are missing or unexpected')
    for name, row in expected.items():
        for field in ('id', 'size', 'digest', 'state', 'created_at', 'content_type'):
            require(actual[name].get(field) == row.get(field),
                    'Original asset metadata or bytes changed: ' + name + ' (' + field + ')')


def verify_assets(release, expected, complete=True):
    actual = asset_map(release.get('assets'))
    require(actual.keys() <= expected.keys(), 'Unexpected asset in the course/version release')
    if complete:
        require(actual.keys() == expected.keys(), 'Course/version release is missing required assets')
    for name, row in actual.items():
        require(row['size'] == expected[name]['size'] and row['digest'] == expected[name]['digest'],
                'Course/version asset bytes differ: ' + name)
    return actual


def validate_fixed_vm(root, manifest):
    """Require the independently recounted full experiment, never boot-only status."""
    validation = manifest.get('technical_validation')
    require(isinstance(validation, dict), 'Final manifest is missing fixed-VM technical validation')
    receipt_name = validation.get('fixed_vm_receipt')
    raw_name = validation.get('fixed_vm_raw')
    require(isinstance(receipt_name, str) and isinstance(raw_name, str) and raw_name
            and not raw_name.endswith('/'), 'Final manifest needs fixed_vm_receipt and fixed_vm_raw paths')
    receipt = checked_path(root, receipt_name)
    raw = checked_path(root, raw_name + '/archive_manifest.json').parent
    result = fixed_vm.check_archived(raw, receipt, root / 'experiments/environment/period-fixed-vm.json')
    require(result.get('scope') == FIXED_VM_SCOPE and result.get('accepted') is True,
            'A successful full fixed-VM experiment is required; a boot-only receipt cannot pass')
    measurement = result.get('measurement_acceptance')
    require(isinstance(measurement, dict) and measurement.get('accepted') is True,
            'The fixed-VM main experiment has not passed its independent acceptance')
    require(measurement.get('cases') == list(fixed_vm.CASES)
            and measurement.get('repeats_per_method') == 3
            and measurement.get('outer_timeout_seconds') == 240
            and measurement.get('complete_pairs') == 15
            and measurement.get('diagnostic_eligible') == 40,
            'Fixed-VM acceptance differs from the registered five-case protocol')
    counts = measurement.get('comparison_counts', {})
    require(all(counts.get(key) == 30 for key in ('comparison_attempts', 'comparison_complete', 'comparison_eligible'))
            and counts.get('diagnostic_attempts') == 40,
            'Fixed-VM acceptance must include all 30 comparisons and 40 diagnostics')
    return result


def local_inputs(root, bundle, target):
    require(re.fullmatch(r'[0-9a-f]{40}', target or ''), 'Use the exact 40-character release commit')
    head = subprocess.check_output(['git', '-C', str(root), 'rev-parse', 'HEAD'], text=True).strip()
    require(head == target, 'Checkout differs from the requested course release commit')
    subprocess.run(['git', '-C', str(root), 'merge-base', '--is-ancestor', ORIGINAL_COMMIT, target],
                   check=True, capture_output=True)
    receipt = check(root)  # Always the strict current-source gate; never --published.
    require(receipt['git_commit_verified'] and receipt['tag'] == VERSION_TAG,
            'The course tag requires the strictly verified v1.0.4 snapshot')
    manifest = json.loads((root / 'submission/FINAL_RELEASE.json').read_text(encoding='utf-8'))
    vm_receipt = validate_fixed_vm(root, manifest)
    expected_name = 'CS340_Final_Deliverables_' + receipt['report_revision'].replace('-', '') + '.zip'
    require(bundle.is_file() and bundle.name == expected_name, 'Missing or incorrectly named delivery ZIP')
    with tempfile.TemporaryDirectory(prefix='course-tag-package-') as temp:
        rebuilt = package(root, Path(temp) / expected_name)
        require(bundle.stat().st_size == rebuilt['size_bytes']
                and digest(bundle.read_bytes()) == 'sha256:' + rebuilt['sha256'],
                'Delivery ZIP differs from the strictly checked source snapshot')
    paths = [checked_path(root, row['path']) for row in manifest['artifacts']] + [bundle]
    expected = {path.name: {'path': path, 'size': path.stat().st_size,
                            'digest': digest(path.read_bytes())} for path in paths}
    require(len(expected) == 7, 'Exactly seven final assets are required')
    baseline = load_baseline(root)
    notes = checked_path(root, 'submission/RELEASE_NOTES.md').read_text(encoding='utf-8')
    return baseline, expected, notes, vm_receipt


class GitHub:
    def __init__(self, root):
        self.root = root

    def release(self, tag):
        return remote_release(REPOSITORY, tag)

    def original(self):
        return gh_json(REPOSITORY, 'releases/' + str(ORIGINAL_RELEASE_ID))

    def ref(self, name):
        data = gh_json(REPOSITORY, 'git/ref/' + name, missing=True)
        if data is None:
            return None
        require(data.get('ref') == 'refs/' + name and data.get('object', {}).get('type') == 'commit',
                'Expected the original lightweight Git reference: ' + name)
        return data['object']['sha']

    def version_commit(self):
        return remote_tag_commit(REPOSITORY, VERSION_TAG)

    def change(self, method, endpoint, payload, expected_status):
        result = subprocess.run(['gh', 'api', '--method', method, '--include',
                                 'repos/' + REPOSITORY + '/' + endpoint, '--input', '-'],
                                input=json.dumps(payload), capture_output=True, text=True)
        headers, separator, body = result.stdout.partition('\n\n')
        status = re.match(r'HTTP/\S+\s+(\d{3})\b', headers)
        code = int(status[1]) if status else None
        require(result.returncode == 0 and separator and code == expected_status,
                'GitHub {} stopped (HTTP {}). No permission workaround or rollback was attempted; '
                'the original snapshot remains recoverable. Old-release updates may require '
                'Workflows:write, which GITHUB_TOKEN cannot acquire.'.format(method, code))
        return json.loads(body)

    def create_archive_tag(self):
        self.change('POST', 'git/refs', {'ref': 'refs/tags/' + ARCHIVE_TAG,
                                       'sha': ORIGINAL_COMMIT}, 201)

    def archive_release(self, body):
        self.change('PATCH', 'releases/' + str(ORIGINAL_RELEASE_ID),
                    {'tag_name': ARCHIVE_TAG, 'body': body, 'make_latest': 'false'}, 200)

    def move_course_tag(self, target):
        command = ['git', '-C', str(self.root), 'push',
                   '--force-with-lease=refs/tags/' + COURSE_TAG + ':' + ORIGINAL_COMMIT,
                   REMOTE_URL, target + ':refs/tags/' + COURSE_TAG]
        result = subprocess.run(command, capture_output=True, text=True,
                                env=dict(os.environ, GIT_TERMINAL_PROMPT='0'))
        require(result.returncode == 0,
                'The exact-old-SHA course tag lease failed; no unconditional force push was attempted')

    def create_draft(self, target, body):
        self.change('POST', 'releases', {'tag_name': COURSE_TAG, 'target_commitish': target,
                    'name': 'CS340 PERIOD final submission v1.0 (v1.0.4 snapshot)',
                    'body': body, 'draft': True, 'prerelease': False, 'make_latest': 'false'}, 201)

    def upload(self, path):
        # --clobber deletes existing bytes before uploading; it is never permitted.
        result = subprocess.run(['gh', 'release', 'upload', COURSE_TAG, str(path),
                                 '--repo', REPOSITORY], capture_output=True, text=True)
        require(result.returncode == 0,
                'Course asset upload failed; the draft and all existing assets were retained')

    def publish_draft(self, release_id):
        self.change('PATCH', 'releases/' + str(release_id),
                    {'draft': False, 'make_latest': 'true'}, 200)


def inspect_state(api, baseline, expected, notes, target):
    require(api.ref('heads/main') == target, 'Remote main advanced or differs from the approved release commit')
    version = api.release(VERSION_TAG)
    require(version and version.get('tag_name') == VERSION_TAG and version.get('draft') is False
            and version.get('prerelease') is False and version.get('published_at')
            and version.get('body') == notes and api.version_commit() == target,
            'Publish and verify the exact v1.0.4 release before changing any course tag')
    verify_assets(version, expected)
    original = api.original()
    verify_original(original, baseline)
    archive_ref = api.ref('tags/' + ARCHIVE_TAG)
    require(archive_ref in (None, ORIGINAL_COMMIT), 'Archive tag already points to unexpected content')
    archived_release = api.release(ARCHIVE_TAG)
    require(archived_release is None or archived_release.get('id') == ORIGINAL_RELEASE_ID,
            'An unrelated archive release already exists')
    if original['tag_name'] == ARCHIVE_TAG:
        require(archived_release and archived_release.get('id') == ORIGINAL_RELEASE_ID,
                'Original archive release is not resolvable by its tag')
    course_ref = api.ref('tags/' + COURSE_TAG)
    require(course_ref in (ORIGINAL_COMMIT, target), 'Course tag is missing or changed by another actor')
    course = api.release(COURSE_TAG)
    if original['tag_name'] == COURSE_TAG:
        require(course and course.get('id') == ORIGINAL_RELEASE_ID and course_ref == ORIGINAL_COMMIT,
                'Course tag moved before the original release was preserved')
        course = None
    elif course is not None:
        require(course.get('id') != ORIGINAL_RELEASE_ID and course_ref == target
                and course.get('tag_name') == COURSE_TAG and course.get('prerelease') is False
                and course.get('body') == course_body(notes, target),
                'Existing course release does not match the authorized snapshot')
        require(isinstance(course.get('draft'), bool), 'Course release has an invalid draft state')
        verify_assets(course, expected, complete=not course['draft'])
        require(course['draft'] or course.get('published_at'), 'Course release publication is incomplete')
    pending = []
    if archive_ref is None:
        pending.append('create_original_archive_tag')
    if original['tag_name'] != ARCHIVE_TAG or original['body'] != archive_body(baseline):
        require(original.get('immutable') is False,
                'Original release is immutable; its tag or release association cannot be migrated')
        pending.append('preserve_original_release_under_archive_tag')
    if course_ref != target:
        pending.append('move_course_tag_with_exact_old_sha_lease')
    if course is None:
        pending.extend(['create_course_draft', 'upload_seven_course_assets', 'publish_verified_course_release'])
    elif course['draft']:
        if len(course['assets']) < 7:
            pending.append('upload_missing_course_assets')
        pending.append('publish_verified_course_release')
    return {'pending': pending, 'course': course, 'original': original,
            'archive_ref': archive_ref, 'course_ref': course_ref}


def finalize(root, bundle, target, apply=False, api=None):
    root, bundle = Path(root).resolve(), Path(bundle).resolve()
    baseline, expected, notes, vm_receipt = local_inputs(root, bundle, target)
    api = api or GitHub(root)
    state = inspect_state(api, baseline, expected, notes, target)
    if apply and state['pending']:
        if state['archive_ref'] is None:
            api.create_archive_tag()
        require(api.ref('tags/' + ARCHIVE_TAG) == ORIGINAL_COMMIT,
                'The original tag backup could not be verified; release metadata was left untouched')
        original = api.original()
        verify_original(original, baseline)
        if original['tag_name'] != ARCHIVE_TAG or original['body'] != archive_body(baseline):
            require(original.get('immutable') is False, 'Original release became immutable')
            api.archive_release(archive_body(baseline))
        original = api.original()
        verify_original(original, baseline)
        require(original['tag_name'] == ARCHIVE_TAG and original['body'] == archive_body(baseline),
                'Original release archive verification failed; course tag was left untouched')
        state = inspect_state(api, baseline, expected, notes, target)
        if state['course_ref'] == ORIGINAL_COMMIT:
            api.move_course_tag(target)
        require(api.ref('tags/' + COURSE_TAG) == target, 'Course tag update could not be verified')
        state = inspect_state(api, baseline, expected, notes, target)
        if state['course'] is None:
            api.create_draft(target, course_body(notes, target))
        state = inspect_state(api, baseline, expected, notes, target)
        course = state['course']
        require(course is not None, 'Course draft creation could not be verified')
        if course['draft']:
            release_id = course['id']
            existing = verify_assets(course, expected, complete=False)
            for name in sorted(expected.keys() - existing.keys()):
                api.upload(expected[name]['path'])
            state = inspect_state(api, baseline, expected, notes, target)
            course = state['course']
            require(course and course.get('id') == release_id and course.get('draft') is True,
                    'Course draft changed during upload')
            verify_assets(course, expected)
            api.publish_draft(release_id)
        state = inspect_state(api, baseline, expected, notes, target)
        require(not state['pending'], 'Course finalization is incomplete; preserved state is safe to inspect')
    return {'status': 'needs_mutation' if state['pending'] else 'verified',
            'course_tag': COURSE_TAG, 'version_tag': VERSION_TAG, 'commit': target,
            'archive_tag': ARCHIVE_TAG, 'original_commit': ORIGINAL_COMMIT,
            'original_release_id': ORIGINAL_RELEASE_ID, 'verified_original_assets': 7,
            'verified_version_assets': 7,
            'verified_course_assets': 7 if not state['pending'] else 0,
            'fixed_vm_run_id': vm_receipt['run_id'],
            'fixed_vm_profile_sha256': vm_receipt['profile_sha256'],
            'fixed_vm_full_acceptance_verified': True,
            'pending_actions': state['pending']}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--bundle', type=Path, required=True)
    parser.add_argument('--target', default=os.environ.get('GITHUB_SHA'))
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--check', action='store_true', help='Read-only check; reports needs_mutation until complete')
    mode.add_argument('--apply', action='store_true', help='Apply only the verified, bounded course-tag migration')
    args = parser.parse_args()
    try:
        print(json.dumps(finalize(args.root, args.bundle, args.target, args.apply), indent=2))
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print('COURSE TAG STOPPED: ' + str(error), file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
