# Final submission verification for v1.0.4

Revision date: 30 November 2026, Macau/Beijing time. The fixed-kernel VM
execution, independent archive validation and local source checks below are
complete. The [release manifest](../submission/FINAL_RELEASE.json) identifies
the source and exported files for this revision. Actual publication and the
v1.0 course-tag result are established by their strict workflow/release receipts.

## Scope

The revision adds a successfully executed fixed-kernel virtual-machine path,
retains the existing fresh-host batch and all earlier scientific measurements,
and provides an independently auditable account record for Sun Haoyang. The
original missing full name in Li Yangshuo's 9c9af456 message remains visible.
The implemented course-tag finalization requires preservation of the original
v1.0 release before setting the course tag to the same validated commit and
asset contents as v1.0.4. The publication gates are specified below.

The report and presentation retain the partial-reproduction conclusion and
historical sample denominators. The handbook and talk outline now apply the
supplied five-minute English presentation and two-minute English questions.
The complete fourteen-slide deck contains the six-slide main route plus the
supporting material for questions. Human rehearsal and course upload are recorded
only when actually performed.

## Completed fixed-kernel VM validation

| Evidence | Recorded outcome |
| --- | --- |
| Actual execution | [GitHub Actions run 46416490256, attempt 1](https://github.com/Sasuke-666/CS340-Research-Paper-Replication/actions/runs/46416490256); boot, all five case jobs and archive/audit completed successfully |
| Registered protocol and executable source | [FIXED_VM_ACCEPTANCE.md](../experiments/2026-11-30/FIXED_VM_ACCEPTANCE.md), commit `2e40a0bd1bc73466c25f05bc6861b7358a139574` |
| Permanent raw archive | Commit `14a62be902acf59ef0997ee54c6eb8c51c17cc03`; [archive manifest](../results/2026-11-30/fixed-vm-46416490256-attempt1/archive_manifest.json) covers 1,179 evidence files |
| Complete measurement scope | Five successful benchmark builds; 30/30 complete eligible comparisons, 15 complete pairs and 40/40 eligible diagnostics. The separate boot check adds no comparison sample. |
| Actual kernel | All six VM scopes booted `6.8.0-147-generic`, package `6.8.0-147.147`, in Ubuntu 24.04; Docker engine 28.0.4 and the retained pinned PERIOD container/toolchain |
| Kernel continuity | Each scope's before/after records agree; all six share SHA-256 `41ba36d860aa0b0cd995f4ca8856d80249b244577e704929b55be13fbd1ebd2f` |
| Independent archive result | [Full VM receipt](../results/2026-11-30/summaries/fixed-vm-46416490256-attempt1/fixed_vm_acceptance.json): `accepted: true`, no problems; the nested measurement acceptance also passes |

The strengthened checker in the source revision identified by
`FINAL_RELEASE.json` was rerun against the permanently
archived bytes and passed. It independently checks complete outer-manifest
coverage, profile hashes, retained Canonical manifests, actual QEMU arguments,
guest serial/kernel/OS records, Docker and container tool versions, source
commit, all raw measurement logs, and the stored summary and receipt agreement.
Its full gate rejects missing kernel records, contradictory version fields,
incomplete measurements and boot-only receipts. The VM-specific regression
suite also passed. Document layout counts are recorded with the final
export verification.

The retained batch can be rechecked from the repository root:

```bash
python3 scripts/check_fixed_vm_acceptance.py \
  --check results/2026-11-30/fixed-vm-46416490256-attempt1 \
  --receipt results/2026-11-30/summaries/fixed-vm-46416490256-attempt1/fixed_vm_acceptance.json
```

This is a separate engineering acceptance. The 22 November and earlier
30 November fresh-host batches, historical paper comparisons, member rerun,
extension and witness studies retain their original denominators and dates.

## Completed local source checks

`make check` completed 264 tests successfully in 14.466 seconds, and the
repository checker passed. `make audit audit-personal` exited successfully,
including the 321 report-cell audit, scope checks, personal-account evidence
checks and the real fixed-VM archive gate. These outcomes describe the locally
validated source revision; the release manifest records the frozen source and
its CI evidence separately.

## Fixed history and personal evidence

The [personal audit record](validation/git-history-20261130/individual-1240001201.json)
is fixed to `f062cebb044186ae1f427be76e9bfa0900dbfcd4`. It covers 74 reachable
commits with 73 compliant messages. All 48 commits associated with Sun
Haoyang's account contain his ID and full name; nine automated archive commits
are separate. These are baseline counts, not a claim about commits added later.

The unique repository-wide omission remains
`9c9af456fd98bfc7e8053fd609f46e4d2e83dd9b`, whose original message contains
Li Yangshuo's ID and omits his full name. The original commit remains intact.
Strict history checking reports that failure; the maintenance exception records
the exact historical violation and blocks new ones. Neither the VM acceptance
nor the new release procedure changes that earlier message.

## Strict publication gates

1. Freeze the current source and six newly exported documents in the ready
   [manifest](../submission/FINAL_RELEASE.json), including the permanent full
   VM receipt and raw-archive paths. Require final source and visual checks.
2. Publish v1.0.4 only after the current-source, document/ZIP and complete VM
   checks pass. Verify its exact target commit and all seven remote asset digests.
3. Preserve the original v1.0 commit under `v1.0-original-20261124` and retain
   its release ID, publication date and seven asset IDs/bytes, checked against
   the [original-release baseline](../.github/course-release-original.json).
4. Move v1.0 with the exact-old-SHA lease and publish its new release only when
   all seven assets match v1.0.4. Verify both refs and both asset sets again.

The [course-tag script](../scripts/finalize_course_tag.py) defaults to read-only
checking and reports `needs_mutation` when remote stages remain to be executed.
Unexpected state or permission errors stop it with the retained releases and
assets available for review. Actual workflow/release receipts establish the
publication outcome for this revision.
