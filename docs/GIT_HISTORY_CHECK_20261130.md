# Git History Check: evidence and maintenance — 30 November 2026

## Assessment scope

The instructor's `2609_CS340_Research_Paper_Replication.pdf`, pages 3–4,
assigns 30 / 25 / 25 / 10 / 10 points to the five criteria below. It gives no
per-violation deduction formula. This is a documented self-audit, not an
instructor grade or a claim that a green CI run establishes 100/100.

The initial audit was fixed to main commit
`b6f18307d7a6fd645076aeb9fc4e71fd035db947` (v1.0.3): 70 reachable commits,
93 GitHub Actions runs, all eight member PRs, every historical tree and 1,541
unique historical blobs. The visible branch union has two additional historical
maintenance commits; neither is a new student contribution or a required merge.

## Criterion-by-criterion evidence

| Criterion | Weight | Evidence and remaining limits |
| --- | ---: | --- |
| Weekly commits | 30 | Server-side push records establish meaningful work in each completed full week through 29 November; see the table below. Author/committer dates alone are not push proof. Continue under the final Git-check announcement. |
| Reproducibility and environment | 25 | Immutable upstream commit and container digest; README commands; scripted workload acquisition; real clean-host acceptance; explicit host/container checks and preserved setup failures. A provisioned fixed-kernel VM is still absent. |
| README and code quality | 25 | Purpose, prerequisites, build/run commands, expected artifacts and measured runtimes; Makefile; independent archive audits; complete upstream change inventory and MIT notice. New maintenance validation is recorded separately from old measurements. |
| Individual contributions | 10 | All three approved members have substantive commits from their actual GitHub accounts and matching report statements; eight original PRs preserved. Automated owner-requested work is separately disclosed. |
| Commit quality and repository management | 10 | Descriptive messages, .gitignore, small evidence files and no detected prohibited binaries/credentials in the scanned history. One historical full-name omission and the older v1.0 final-tag mismatch remain explicit issues. |

The baseline local `make check` completed 193 test methods (one optional report
dependency test skipped); `make audit` passed all archived evidence checks.
Those successful checks did not detect the two safeguard gaps repaired below.

## Weekly push evidence

Times use UTC+08:00 and Monday–Sunday planning windows. Each linked run has
`event=push` and `head_branch=main`; its creation time is a server-side upper
bound on when the named commit was already pushed. It is not presented as the
exact push second. Each representative patch contains substantive work.

| Week | Commit | Server observation | Meaningful work and evidence |
| --- | --- | --- | --- |
| 26 Oct–1 Nov | 99ec61a | 30 Oct 06:49:21 | Repository safeguards, regressions and CI: [40968740864](https://github.com/Sasuke-666/CS340-Research-Paper-Replication/actions/runs/40968740864) |
| 2–8 Nov | 7affd30 | 7 Nov 23:24:32 | Experiment analysis, comparison audits and figures: [42386236242](https://github.com/Sasuke-666/CS340-Research-Paper-Replication/actions/runs/42386236242) |
| 9–15 Nov | bddb831 | 14 Nov 15:19:28 | Registered capacity diagnostic and implementation: [43570556197](https://github.com/Sasuke-666/CS340-Research-Paper-Replication/actions/runs/43570556197) |
| 16–22 Nov | c85b56a | 16 Nov 19:02:47 | Member evidence integration and executable audits: [43854224918](https://github.com/Sasuke-666/CS340-Research-Paper-Replication/actions/runs/43854224918) |
| 23–29 Nov | 0940ffb | 25 Nov 04:20:00 | Member audits, parser/path repairs and CI: [45479682950](https://github.com/Sasuke-666/CS340-Research-Paper-Replication/actions/runs/45479682950) |

The initial 24 October commit `1829541` added 19 files and 666 lines. The
existing weekly ledger also records the initial branch-creation event. That
activity endpoint was unavailable to this audit, so its exact recorded second
was not independently re-fetched. No missed initial week is inferred from
that access limitation or from an unspecified first check date.

The 24 November classroom transcript mentions two remaining Sunday checks and
6 December, with uncertain surrounding wording. The written handout says checks
continue until the final deadline. The new work belongs to the current week;
it cannot recover any missed past week. The precise final Git checkpoint should
follow the instructor's announcement. The report deadline is 15 December.

## Actual member-account contributions

The instructor-approved roster has three members. At the baseline, GitHub
associates 45 commits with Sasuke-666, nine with barkhorn996, eight with
heboyu0714 and eight with github-actions[bot]. Commit counts describe the
history; the content and ownership evidence support contribution credit.

| Member | Substantive evidence | Report consistency |
| --- | --- | --- |
| 孙皓扬 / 1240001201 / Sasuke-666 | Safeguards 99ec61a, registered diagnostic bddb831, integration c85b56a, fresh-host acceptance registration 2de3787 | Coordination, authorized implementation, analysis, integration and delivery; assistance disclosed |
| 李扬烁 / 1240001156 / barkhorn996 | Independent account batch 8ce522d; parser repairs a7bb3ff; acceptance metrics and validation 69484e3; [PR #2](https://github.com/Sasuke-666/CS340-Research-Paper-Replication/pull/2), [#3](https://github.com/Sasuke-666/CS340-Research-Paper-Replication/pull/3), [#5](https://github.com/Sasuke-666/CS340-Research-Paper-Replication/pull/5), [#8](https://github.com/Sasuke-666/CS340-Research-Paper-Replication/pull/8) | Independent measurements distinguished from later secondary review and synthetic tests |
| 何博宇 / 1240000576 / heboyu0714 | Four-thread review b02adef; twostage source study and five replays 6f186dd; recount tests 95731d9; [PR #1](https://github.com/Sasuke-666/CS340-Research-Paper-Replication/pull/1), [#4](https://github.com/Sasuke-666/CS340-Research-Paper-Replication/pull/4), [#6](https://github.com/Sasuke-666/CS340-Research-Paper-Replication/pull/6), [#7](https://github.com/Sasuke-666/CS340-Research-Paper-Replication/pull/7) | New replays, review of six existing logs and synthetic regression fixtures retain separate scopes |

See [CONTRIBUTIONS.csv](CONTRIBUTIONS.csv), [AI_USAGE.md](AI_USAGE.md), and the
English report's contribution statement. The new history script verifies
message format; it does not authenticate account ownership or certify personal
understanding. Those judgments require the linked GitHub records and actual
student participation.

## Confirmed historical omission

[9c9af456fd98bfc7e8053fd609f46e4d2e83dd9b](https://github.com/Sasuke-666/CS340-Research-Paper-Replication/commit/9c9af456fd98bfc7e8053fd609f46e4d2e83dd9b)
has the complete message:

```text
[1240001156] Add native Windows parser regression evidence
```

GitHub identifies barkhorn996 as author and committer. This substantive
43-line change contains the correct student ID but omits 李扬烁. It therefore
fails the instructor's full-name requirement. The other 69 baseline messages,
including real merges and automated archive commits, contain matching IDs and
names. Earlier alternative message layouts remain valid under the written
“include” rule; they need not adopt the newer hook's preferred prefix.

`make audit-git` reports this violation and exits 1. The CI mode uses the
exact SHA/message in `.github/commit-identity-exceptions.json`, prints the
historical violation and fails on any new violation. An exception is not
retrospective compliance. No original message, date or author is rewritten.
CI failure is not a claim that remote branch protection has been enabled.

## Repairs implemented in this maintenance

1. Detect compiled artifacts by content as well as name, including renamed ELF,
   PE, Mach-O, Java class, LLVM bitcode and archive objects. Synthetic working-tree
   and staged-blob regressions verify rejection while ordinary research figures,
   PDF/Office documents and scripts remain permitted.
2. Audit every reachable commit message, including all merge parents and bot
   commits, against the real roster. Reject shallow history and new violations;
   strengthen the local commit hook's roster check.
3. Centralize immutable source/image and recorded tool versions in the
   [environment reference](../experiments/environment/period-reference.json).
   Check the Docker daemon and actual container versions; retain distinct
   new-host and reference-kernel modes.
4. Bound source cloning and preserve the last stage and real exit status on
   setup failure. Preserve existing output directories without alteration.
5. Add direct grader navigation, the complete upstream modification inventory,
   source/license links and updated course instructions.
6. Verify old published documents against their exact original tag/source.
   The strict current-source publication and packaging gates remain unchanged;
   maintained README text is not misrepresented as part of an old export.

## Environment and execution evidence

The [22 November run](https://github.com/Sasuke-666/CS340-Research-Paper-Replication/actions/runs/45015126850)
contains five successful builds, 30 complete comparisons, 15 pairs and 40
separate completed diagnostic calls. Its original artifacts and estimates
are unchanged. The new maintenance acceptance was registered in
[GIT_HISTORY_ACCEPTANCE.md](../experiments/2026-11-30/GIT_HISTORY_ACCEPTANCE.md)
before execution. [Run 46355299466](https://github.com/Sasuke-666/CS340-Research-Paper-Replication/actions/runs/46355299466)
completed successfully on the exact maintained source
`27f06f53e76a0b6319be0e688680a6c67f25f84c`.
All five clean-host builds succeeded. Its independently checked
[receipt](../results/2026-11-30/summaries/acceptance-46355299466-attempt1/acceptance.json)
has `accepted: true`, no problems, 30/30 complete comparisons, 15 complete
pairs and 40 complete diagnostic process calls. The archive commit is
`c3e31525477fe15f18181f9def3cb0691dc35460`.

Every case's host preflight and container version/source check passed, and
every wrapper recorded exit 0 at stage `finished`. The new account host used
kernel `7.0.0-1018-aws`; the other four used `7.0.0-1020-azure`. Those actual
differences remain recorded under the declared new-host mode. No results are
pooled with the historical report. `make audit-git-history-acceptance`, also
included in `make audit` and Linux/Windows CI, rechecks the new archive.

[Repository check run 46355299250](https://github.com/Sasuke-666/CS340-Research-Paper-Replication/actions/runs/46355299250)
passed on Linux Python 3.9, Linux Python 3.12 and native Windows. The maintained
suite has 221 methods. One optional report-export test initially skipped without
dependencies then passed after the documented dependencies were installed;
the dedicated three-test export suite passed as well. All historical evidence
audits and the six-document/37-source published snapshot verification passed.
See [PR #9](https://github.com/Sasuke-666/CS340-Research-Paper-Replication/pull/9)
for the final integration checks.

The local maintenance environment lacks Docker. Its real preflight correctly
failed with exit 2 at `host_preflight`, with failure receipts preserved; this
does not substitute for a fresh successful build.

The image pins Ubuntu 18.04.5, Clang 10.0.0, GCC 7.5.0 and Python 3.6.9.
Docker shares its daemon host's kernel. The previous five-case acceptance used
7.0.0-1014-aws for reorder_4 and 7.0.0-1017-azure for the other cases. The new
strict-reference option checks the latter kernel and rejects differences; it
does not install or freeze a VM. A provisioned fixed-kernel VM remains a gap
under a literal reading of the environment criterion.

## Historical file-management review

All 70 historical main trees contain `.gitignore`. The 1,541 unique blobs total
17,354,518 bytes; the largest is a 499,767-byte evidence manifest. The scan found
no file over 50,000,000 bytes, forbidden build/disk-image path, compiled-binary
signature or tested credential pattern. Non-merge commits were not empty.
These results have a stated scanner scope and are not proof that every possible
form of secret is absent. Small raw logs and the intended submission documents
are retained deliberately.

## Final-tag issue and immutable releases

`v1.0` points to `7634e7e381983d5092f9a3e764d0b84f2e4263b7`.
The audited v1.0.3 points to `b6f18307d7a6fd645076aeb9fc4e71fd035db947`.
There are 14 later commits, with 83 changed files and substantive member/parser
fixes between them. The latest final version is therefore not tagged exactly
`v1.0`. Creating another patch tag alone would not resolve that literal rule.

Published tags and their assets are preserved consistently. A final hand-in
must identify its exact current SHA and settle whether the instructor accepts
the later immutable tag. Retargeting an already published tag and replacing
its assets requires a deliberate, consistent release decision. It is not
silently performed as part of this maintenance.

The historical message omission, fixed-kernel limitation and final-tag decision
are reported openly. The supplied rubric does not justify assigning an exact
deduction or claiming these issues have already been waived.
