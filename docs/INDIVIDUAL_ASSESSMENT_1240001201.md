# Individual Git evidence: Sun Haoyang (孙皓扬, 1240001201)

## Finding and fixed scope

At main commit `f062cebb044186ae1f427be76e9bfa0900dbfcd4`, all **48 commits
associated by GitHub with the author account `Sasuke-666` contain the student's
own ID `1240001201` and full name `孙皓扬` in their complete messages**. The
snapshot also contains nine automated archive commits, nine commits associated
with `barkhorn996` and eight associated with `heboyu0714`. Automated archives are
counted separately from the student's personal submissions.

The fixed baseline has 74 commits. Its repository-wide message result remains
73/74 because one original message from `barkhorn996` omits the full name. This
document supplies individual evidence and a current identity clarification. The
instructor determines the assessment; no separate personal grade or deduction
formula is inferred from the course handout.

The [machine-readable evidence](validation/git-history-20261130/individual-1240001201.json)
contains every baseline SHA, parent list, tree, complete message, original Git
author/committer fields and recorded GitHub account associations. The snapshot
was collected on 30 November 2026. Work published after this baseline is outside
these counts and retains its actual publication date.

Course basis: `2609_CS340_Research_Paper_Replication.pdf`, pages 3–4. The rules
require meaningful weekly pushes, a student ID and full name in every commit
message, substantive contributions from each member's own account, and a
contribution statement consistent with the work. The original handout remains
with the students. See the [group audit](GIT_HISTORY_CHECK_20261130.md) for all
five weighted criteria and their remaining limits.

## Subsequent fixed-kernel VM evidence — outside the personal-count baseline

[Run 46416490256, attempt 1](https://github.com/Sasuke-666/CS340-Research-Paper-Replication/actions/runs/46416490256)
executed the fixed-VM protocol registered in
[`2e40a0bd1bc73466c25f05bc6861b7358a139574`](https://github.com/Sasuke-666/CS340-Research-Paper-Replication/commit/2e40a0bd1bc73466c25f05bc6861b7358a139574).
The original evidence and derived summaries were preserved in
[`14a62be902acf59ef0997ee54c6eb8c51c17cc03`](https://github.com/Sasuke-666/CS340-Research-Paper-Replication/commit/14a62be902acf59ef0997ee54c6eb8c51c17cc03).
The [VM acceptance receipt](../results/2026-11-30/summaries/fixed-vm-46416490256-attempt1/fixed_vm_acceptance.json)
records `accepted: true` and an empty `problems` list, with **30/30 complete
comparison calls, 15 complete pairs and 40/40 eligible diagnostic calls**.
The comparison denominator is five cases × two methods × three repetitions.
The 40 diagnostic calls and the preliminary boot check have separate purposes
and are counted separately.

All six scopes — boot, reorder_3, reorder_4, account, lazy01 and twostage —
record the guest and observed container kernel as **6.8.0-147-generic**,
with kernel package version **6.8.0-147.147**. Every scope retains identical
before/after guest kernel records, including its kernel binary digest. For
example, see account's [guest before](../results/2026-11-30/fixed-vm-46416490256-attempt1/account/vm/guest_before.json),
[guest after](../results/2026-11-30/fixed-vm-46416490256-attempt1/account/vm/guest_after.json)
and [container observation](../results/2026-11-30/fixed-vm-46416490256-attempt1/account/vm/container_kernel.txt).
The [registered protocol](../experiments/2026-11-30/FIXED_VM_ACCEPTANCE.md)
states the image and userland pins, virtual resources and retained physical-host
and host-QEMU differences.

This successful scope supplies additional fixed-kernel build/run evidence.
The original paper-replication batches retain their existing observations,
sample denominators and partial-reproduction conclusion. The new VM results
are reported separately. Protocol work, hosted execution, archive preservation
and AI-assisted maintenance retain their stated provenance; an automated run
does not establish that the student has rehearsed or can personally explain it.
Final release publication is a separate operation documented by its actual
receipt when completed.

These later commits do **not** change the fixed `f062ceb` personal result of
48/48, the nine separately counted automated archives or the baseline group's
73/74 message result. The machine-readable baseline remains unchanged.

## Account attribution and substantive work

GitHub REST `author.login` supplies the recorded account association; Git's
locally configurable author name alone is insufficient. The account evidence
and [baseline roster](https://github.com/Sasuke-666/CS340-Research-Paper-Replication/blob/f062cebb044186ae1f427be76e9bfa0900dbfcd4/docs/TEAM.csv)
map Sun Haoyang to `Sasuke-666`. GitHub web merges can have `web-flow` as their
committer while retaining this author association. No bot archive is relabelled
as a personal commit.

The work below is traceable to actual changed files. Its implementation,
execution and drafting assistance remains disclosed in [AI_USAGE.md](AI_USAGE.md)
and the dated [contribution record](CONTRIBUTIONS.csv). Coordination and
AI-assisted maintenance are described at their actual scope.

| Area | Owner-associated commit | Concrete evidence |
| --- | --- | --- |
| Repository safeguards | [`99ec61a`](https://github.com/Sasuke-666/CS340-Research-Paper-Replication/commit/99ec61af7788b43f94f17632c551cd46f3a7d9fa) | Staged-file checker repairs, executable regression tests and CI |
| Controlled diagnostic preparation | [`bddb831`](https://github.com/Sasuke-666/CS340-Research-Paper-Replication/commit/bddb831319679c30586d9bbe689fb11b897f1a14) | Preregistered layout protocol, isolated runner and tests |
| Member evidence integration | [`c85b56a`](https://github.com/Sasuke-666/CS340-Research-Paper-Replication/commit/c85b56a4168a277d451cf5761a31a16fc7212efa) | Preserved original member work and added executable offline evidence checks |
| Reproducibility acceptance | [`2de3787`](https://github.com/Sasuke-666/CS340-Research-Paper-Replication/commit/2de378771adbeeced2709f9bc4ca436799848197) | Repaired workflow entry points and registered the 22 November acceptance before execution |
| Maintainer fixes and integration | [`0940ffb`](https://github.com/Sasuke-666/CS340-Research-Paper-Replication/commit/0940ffbebb7556d515c85281adc2a8d87449eb34) | Integrated PR #8 with original authors retained and applied parser/path fixes |
| Git History maintenance | [`27f06f5`](https://github.com/Sasuke-666/CS340-Research-Paper-Replication/commit/27f06f53e76a0b6319be0e688680a6c67f25f84c) | Complete-message audit, repository safeguards and a registered five-case clean-host check |
| New validation evidence | [`91d222d`](https://github.com/Sasuke-666/CS340-Research-Paper-Replication/commit/91d222d018f876c623dd68621061a9680492cfc7) and [`f062ceb`](https://github.com/Sasuke-666/CS340-Research-Paper-Replication/commit/f062cebb044186ae1f427be76e9bfa0900dbfcd4) | Bound the newly archived results to Linux/Windows checks and integrated PR #9 after recorded automated checks |

The other two students retain their own submissions. Li Yangshuo's account
`barkhorn996` submitted PRs #2, #3, #5 and #8, including the independent account
batch and later review/parser work. He Boyu's account `heboyu0714` submitted PRs
#1, #4, #6 and #7, including the four-thread review, fixed-witness study,
acceptance recount and synthetic regression tests. Their account records,
submission dates and merge SHAs appear in the JSON evidence. These contributions
remain attributed to those members in Table 13 of the report.

## Weekly publication evidence

Each selected Actions record has `event=push`, `head_branch=main` and
`actor=Sasuke-666`. Its creation time establishes an upper bound on when the
listed revision reached GitHub. Author and committer dates are separate fields
and do not prove push time. Times below use UTC+08:00 for planning; the handout
does not state the timezone of its Sunday 23:59 check.

| Planning week | Server creation time | Owner-associated revision and record |
| --- | --- | --- |
| 26 Oct–1 Nov | 30 Oct 06:49:21 | `99ec61a`, [run 40968740864](https://github.com/Sasuke-666/CS340-Research-Paper-Replication/actions/runs/40968740864) |
| 2–8 Nov | 7 Nov 23:24:32 | `7affd30`, [run 42386236242](https://github.com/Sasuke-666/CS340-Research-Paper-Replication/actions/runs/42386236242) |
| 9–15 Nov | 14 Nov 15:19:28 | `bddb831`, [run 43570556197](https://github.com/Sasuke-666/CS340-Research-Paper-Replication/actions/runs/43570556197) |
| 16–22 Nov | 16 Nov 19:02:47 | `c85b56a`, [run 43854224918](https://github.com/Sasuke-666/CS340-Research-Paper-Replication/actions/runs/43854224918) |
| 23–29 Nov | 25 Nov 04:20:00 | `0940ffb`, [run 45479682950](https://github.com/Sasuke-666/CS340-Research-Paper-Replication/actions/runs/45479682950) |
| 30 Nov–6 Dec | 30 Nov 12:58:35 | `f062ceb`, [run 46356567805](https://github.com/Sasuke-666/CS340-Research-Paper-Replication/actions/runs/46356567805) |

The 24 October initialization is separately retained as `1829541`. Its earlier
branch-creation timestamp is recorded in [WEEKLY_PROGRESS.md](WEEKLY_PROGRESS.md).
That activity endpoint could not be retrieved again by the current connector,
so the older entry is distinguished from the directly retrieved Actions records
above. No missed-week conclusion is invented from this retrieval limit.

The weekly rule applies to the group. This table additionally shows the owner's
actual publication activity; it does not introduce a one-commit-per-member-per-week
grading rule or claim that a week has already ended.

## Current clarification of the historical missing name

Original commit:
[`9c9af456fd98bfc7e8053fd609f46e4d2e83dd9b`](https://github.com/Sasuke-666/CS340-Research-Paper-Replication/commit/9c9af456fd98bfc7e8053fd609f46e4d2e83dd9b).
Its original complete message remains:

```text
[1240001156] Add native Windows parser regression evidence
```

The GitHub API associates both author and committer with `barkhorn996`; the
registered roster identifies that account as **Li Yangshuo, 李扬烁, 1240001156**.
This dated clarification resolves the identity for review. It is prepared as
owner-requested, AI-assisted maintenance, with no claim that Li Yangshuo has
personally approved or signed it. The original message, SHA, dates, contribution
and server push evidence are preserved.

The old message still lacks the required full name. The
[exact historical exception](../.github/commit-identity-exceptions.json) permits
future maintenance while warning about the violation; the strict audit remains
noncompliant. Neither this clarification nor the owner's 48/48 result converts
the group's historical message result into full compliance. Any assessment
treatment belongs to the instructor.

## Offline verification

From the repository root, with complete Git history available:

```sh
python scripts/check_individual_assessment.py
python scripts/audit_git_history.py --revision f062cebb044186ae1f427be76e9bfa0900dbfcd4
```

The first command compares all recorded SHAs, parents, trees, complete messages
and original author/committer fields with actual Git objects. It checks the
baseline roster, derives the personal and automated counts, retains the stated
group violation, checks the recorded push windows and confirms that the cited
contribution paths changed in the stated commits. Its counts are calculated
from the evidence, with no passing total hard-coded.

The second command intentionally reports the retained group-wide violation and
returns failure in strict mode. The personal checker does not change that
result. Both commands are read-only. The first validates a dated API snapshot's
consistency and Git bindings; a fresh account or push verification requires
reading the linked GitHub endpoints again.

## Six explanations the student should personally be able to give

These are preparation targets. No completed human rehearsal, oral understanding
or personal sign-off is certified by this document.

1. **Problem and scope.** Explain the concurrency-testing problem addressed by
   PERIOD and how period constraints and execution feedback guide exploration.
   Introduce C1/C2 and the five selected Table 2 programs within the slide 3
   time allocation. Locate the paper claims and the starting upstream commit
   in the report and source record, and state what this reduced scope establishes.
2. **Meaning of a run.** Distinguish an experiment invocation, a requested
   schedule, a failing request and a fixed-witness replay. Explain why timeouts,
   setup failures and separate diagnostic calls have separate denominators.
   Derive the new VM batch's 30 comparison calls and 15 pairs, then identify
   its separately recorded 40 diagnostics and six environment scopes.
3. **Trace one result.** Starting from a report table row, locate the source
   batch, raw log, manifest entry, parser output and summary calculation. Explain
   account's 65 versus 136 requests and `(136 - 65) / 136 = 52.21%`, then the
   original main batch's first-error mean of 10.1 versus the paper's 2. Explain
   the sample count, mean and sample standard deviation. Keep the original
   main batch, the member's independent host and the new VM results identifiable.
4. **Explain one discrepancy.** Describe the controlled capacity-layout
   diagnostic and the evidence supporting its limited interpretation. Explain
   which observed gaps it resolves and which remain unexplained, using the
   report's claim verdicts rather than speculation.
5. **Reproduce the setup.** Walk through the README's build/run entry points,
   pinned userland and upstream inputs. Explain how Docker shares its running
   host kernel and why an actually booted VM fixes the guest kernel for this
   new scope. Open the receipt for run 46416490256 and trace its protocol SHA,
   six guest/container kernel records and 30/30, 15-pair, 40/40 results. State
   the remaining physical-host/QEMU differences and explain how failed or
   incomplete attempts remain preserved with their actual outcomes.
6. **Explain responsibility and history.** Identify the owner's coordination and
   AI-assisted maintenance, each member's separate submissions, the difference
   between commit date and server push evidence, and the retained name omission.
   Explain how the final course tag is verified against its published commit
   and asset digests using the final release record when that operation finishes.

## Personal presentation route and English questions

The formal presentation is **five minutes in English**, followed by **two
minutes of English questions**, with all three students participating. The
editable fourteen-slide PPTX selects the native custom show
`CS340 five-minute presentation`: **1, 3, 5, 10, 11, 14**. The eight other slides
remain in the file for supporting questions; the PDF contains all fourteen.
Check the default show on the presentation computer before the session.

| Time | Speaker and evidence task |
| --- | --- |
| 0:00–0:20 | Sun, slide 1: identify the paper and group; state partial reproduction |
| 0:20–1:10 | Sun, slide 3: explain the PERIOD mechanism in about twenty seconds, then C1/C2, five cases and the recorded environment |
| 1:10–2:10 | Sun, slide 5: explain four reductions and one tie; account 65/136 and the original 10.1/paper 2 gap |
| 2:10–3:10 | Li, slide 10: explain his independent account sample and host limits |
| 3:10–4:10 | He, slide 11: explain shared state, the necessary ordering and five fixed-witness replays |
| 4:10–4:45 | Sun, slide 14: restate the claim verdicts and main limits |
| 4:45–5:00 | Allow time for handoffs and the final sentence |

Sun should practise a brief English answer to each of the six explanations
above, followed by opening one supporting file. For the new environment result,
the essential answer is: “The fixed-kernel VM acceptance completed all thirty
comparisons and forty diagnostics. The boot check and all five cases recorded
kernel 6.8.0-147-generic. We report this new batch separately from the original
paper comparison.” Explain the difference between a successful engineering
acceptance and the paper's scientific claim verdict when asked.

Before presenting, personally run the read-only recount command
`python3 scripts/recount_twostage_acceptance.py`, identify its six source logs,
and agree which teammate answers the statistical calculation and the assertion
mechanism. This demo reads the earlier acceptance logs; it does not rerun or
represent the new fixed-VM measurements. Then complete one timed group rehearsal
and a two-minute question round. Record these human preparations only after
they occur; the passing automated evidence checks do not certify completion.

Preparation sources: [report](../report/EXPANDED_REPORT.md),
[registered sources](SOURCES.md), [deviations](DEVIATIONS.csv),
[current Git audit](GIT_HISTORY_CHECK_20261130.md), and
[member responsibilities](MEMBER_ACTIONS_ZH.md).
