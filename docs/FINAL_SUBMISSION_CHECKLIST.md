# Final submission and rubric map

Updated 30 November 2026 (Macau/Beijing time). The group leader relayed the
instructor's confirmation that 孙皓扬, 李扬烁 and 何博宇 form the complete
group. New maintenance and validation on 30 November are recorded in their actual week.
The [requirements record](COURSE_REQUIREMENTS.md) identifies the source for
each course requirement and the limits of the available course evidence.

## 1. Final deliverables

| Deliverable | Required outcome | Maintained entry point |
| --- | --- | --- |
| Final report | English PDF with numbered/referenced figures and tables, citations, contribution statement and AI usage statement | [Report source](../report/EXPANDED_REPORT.md), [export instructions](../report/README.md) |
| Final presentation | Five-minute English talk, two-minute English Q&A, every member participates | [Presentation source and notes](../presentation/SLIDES.md), [delivery instructions](../presentation/README.md) |
| Final repository | Reproducible code/evidence, genuine dated contributions and final version tagged `v1.0` | [README](../README.md), [contributions](CONTRIBUTIONS.csv), [weekly progress](WEEKLY_PROGRESS.md) |

Editable documents, rehearsal timing and additional review maps support group
preparation. The supplied project document fixes the report's PDF format; the
classroom transcripts identify 1 December for the presentation and 15 December for the report. Exact upload time and portal require the course notice.

## 2. Report evidence against the recorded rubric

| Criterion | Weight | Evidence to inspect |
| --- | ---: | --- |
| Reproduction results | 30% | Report §§1–4: two scoped claims; paper comparison in Tables 2–3; mean and sample SD; explicit n; Figures 1–2; [primary summary](../results/2026-11-07/summaries/comparison-42381922637/SUMMARY.md) and [four-thread follow-up](../results/2026-11-07/summaries/comparison-42384122902/SUMMARY.md) |
| Critical analysis | 30% | Report §§3–5 and §8: C1 partially supported; C2 supported within the stated released-driver comparison; signed/relative gaps, censoring, compatibility probes, failure frequencies, controlled capacity intervention and limits |
| Reproduction setup | 15% | Report §2 and Appendix A: upstream source/image pins, case/host scopes, each driver's depth definition, modified files and the complete consequential [deviations table](DEVIATIONS.csv) |
| Extension | 15% | Report §6: `reorder_3` depth 1/2/3, n=3 per condition, balanced order, fixed input/host/binary and a source-backed interpretation; [archived extension](../results/2026-11-07/followup/) |
| Writing | 10% | Report structure, numbered figures/tables and narrative callouts; references; §10 contribution/usage disclosure; [report audit](../scripts/audit_report.py) and [document validation](FINAL_VALIDATION_V1_0_4.md) |

Overall conclusion: **partially reproduced**. Exact schedule-count agreement
and discrepancies in failure-related observations are both retained. Each
interpretation uses its stated evidence scope. This map records supporting
evidence; the teaching team assigns the mark.

## 3. Repository evidence against the recorded rubric

| Criterion | Weight | Evidence and remaining limits |
| --- | ---: | --- |
| Weekly commits | 30% | [Dated progress](WEEKLY_PROGRESS.md) links server evidence for the initial stage and five subsequent completed planning weeks. Main push f062cebb was observed on 30 November in [run 46356567805](https://github.com/Sasuke-666/CS340-Research-Paper-Replication/actions/runs/46356567805), within the ongoing 30 November–6 December week. |
| Reproducibility/environment | 25% | README provisioning/build/run commands and pinned source, VM image, kernel, Docker and container tools. [Fixed-VM run 46416490256](https://github.com/Sasuke-666/CS340-Research-Paper-Replication/actions/runs/46416490256) completed the boot scope and all five case VMs, 30/30 comparisons, 15 pairs and 40/40 diagnostics; the [full archived receipt](../results/2026-11-30/summaries/fixed-vm-46416490256-attempt1/fixed_vm_acceptance.json) passed independent offline rechecking. |
| README/code quality | 25% | README purpose/setup/build/run/output/runtime guidance; [Makefile](../Makefile), [source credit](SOURCES.md), retained upstream license and documented modifications |
| Individual contributions | 10% | [Roster](TEAM.csv), [Sun Haoyang account audit](INDIVIDUAL_ASSESSMENT_1240001201.md), [contribution ledger](CONTRIBUTIONS.csv), report Table 13 and original member-account PRs #1–#8. At the fixed f062cebb baseline, all 48 Sun-account messages contain his ID and full name; nine automation commits are separate. The [closeout map](PROJECT_CLOSEOUT_20261125.md) distinguishes original measurements, secondary review, tests and maintainer fixes. |
| Commit/repository management | 10% | Tracked-file checks, `.gitignore` and preserved history. At the 74-commit f062cebb baseline, 73 messages comply; [9c9af456](https://github.com/Sasuke-666/CS340-Research-Paper-Replication/commit/9c9af456fd98bfc7e8053fd609f46e4d2e83dd9b) still omits the full name. PR #8 establishes its author. The strict [course-tag gate](../scripts/finalize_course_tag.py) requires v1.0.4 and v1.0 to share the verified commit and assets; actual publication is established by workflow/release receipts. |

The group weekly-push rule and the per-member substantive-contribution rule
have separate evidence. The assignment adds no per-person weekly quota or
mandatory internal sign-off form. Historical missed checks, if any, cannot be
repaired by relabelling later work.

## 4. Denominators to preserve during final checks

| Scope | Count and interpretation |
| --- | --- |
| Historical compatible comparison and registered four-thread follow-up | 106 attempts, 96 complete calls, 43 complete pairs; ten original outer-timeout prefixes remain censored |
| Independent member `account` host | 20 complete calls, ten pairs, separately analysed |
| Depth-bound extension | Nine calls, three per bound on `reorder_3` |
| Readable capacity diagnostic | Original `lazy01` and recovery `account`: 20 complete calls and ten pairs each; original missing `account` outcomes stay unknown |
| Member `twostage` witness study | Five replays of one selected input, five observed matching assertions |
| Fresh-host acceptance, 22 November | 30 complete eligible comparison calls / 15 pairs, plus 40 complete diagnostic calls and five builds; retained as a separate engineering batch |
| Fresh-host maintenance acceptance, 30 November, run 46355299466 | 30/30 complete eligible comparisons / 15 pairs, plus 40 complete diagnostics and five builds; actual host kernels are recorded separately |
| Fixed-kernel VM acceptance, 30 November, run 46416490256 | 30/30 complete eligible comparisons / 15 pairs, plus 40/40 eligible diagnostics and five builds; six VM scopes including the separate boot check share the verified kernel and unchanged before/after binary digest |

The [acceptance receipt](../results/2026-11-22/summaries/acceptance-45015126850-attempt1/acceptance.json)
and [case summaries](../results/2026-11-22/summaries/acceptance-45015126850-attempt1/SUMMARY.md)
preserve the newer host scopes. Whole-driver timing differs from time to first
failure; failure-producing schedules count executions exposing a failure.
Requested schedules and source-derived partial orders keep their stated scope;
a unique measured instruction trace is unavailable.

The later [fresh-host receipt](../results/2026-11-30/summaries/acceptance-46355299466-attempt1/acceptance.json)
and [fixed-VM receipt](../results/2026-11-30/summaries/fixed-vm-46416490256-attempt1/fixed_vm_acceptance.json)
remain separate from those 22 November observations and all historical
paper-comparison tables. The VM protocol is commit `2e40a0b`; its permanent
archive is commit `14a62be`. The [validation record](FINAL_VALIDATION_V1_0_4.md)
links the actual execution and independent full-archive check.

## 5. Release and course submission

| Item | Evidence and status |
| --- | --- |
| Report, slides and handbook | The ready [document manifest](../submission/FINAL_RELEASE.json) binds this revision's source, six exported-file digests and complete VM receipt before publication. [Revision validation](FINAL_VALIDATION_V1_0_4.md) records the completed 264-test local check, repository/evidence audits and required publication gates. |
| Release history | The strict workflow must publish `v1.0.4`, preserve the original `v1.0` release and assets under `v1.0-original-20261124`, then verify that the new `v1.0` has the same commit and seven asset hashes as `v1.0.4`. Revisions `v1.0.1`–`v1.0.3` retain their original snapshots. The actual [release records](https://github.com/Sasuke-666/CS340-Research-Paper-Replication/releases) and workflow receipts determine the publication outcome. |
| Course registration | Three-person grouping confirmed, as relayed by the leader. The form showed a closed status on 25 November. A registration receipt for group/paper/repository has not been verified. |
| Upload | The classroom transcripts identify 15 December for the English PDF report. Exact upload time, route, naming convention and a real submission receipt require the course notice and actual upload. |
| Presentation | The 17/24 November classroom records identify 1 December. The supplied Presentation Instruction fixes a five-minute English talk and two-minute English questions, with every member participating. [Slides](../presentation/SLIDES.md) and the [handbook](MEMBER_ACTIONS_ZH.md) provide the six-slide timed route. Oral delivery and joint rehearsal require the three students themselves. |

The contribution ledger and the PRs distinguish the original measurements
from the member rerun, secondary recounts and maintenance tests. The
[closeout](PROJECT_CLOSEOUT_20261125.md) gives the three members' roles.
