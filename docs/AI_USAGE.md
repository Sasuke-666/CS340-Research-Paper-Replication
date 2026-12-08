# AI usage statement and verification record

This project used an AI assistant for repository scaffolding, code generation,
experiment planning, execution through development tools, log analysis and draft
technical writing. This statement is retained for the course's required AI
usage disclosure. The original paper and its authors' implementation are cited
separately; their work is not attributed to the group.

| Date | Assistance used | Evidence / affected work | Human contribution and review status |
| --- | --- | --- | --- |
| 2026-10-24 | Prepared project structure, documentation and local checks; assisted repository initialization | Initial commit 1829541 and its files | Owner supplied identity and authorized creation. Independent code review is not recorded. |
| 2026-10-30 | Wrote regression tests, repaired repository-checking defects and prepared continuous checks | Commit 99ec61a; docs/REPOSITORY_CHECKS.md and retained before/after logs | Owner specified and authorized the task. Independent human review remains unrecorded. |
| 2026-11-07 | Prepared the PERIOD protocols and wrappers; initiated hosted experiments; inspected actual logs; computed statistics and drafted the report | Commits bf5e6de and 5970167; experiments/2026-11-07; results/2026-11-07; report/PILOT_REPORT.md | Owner confirmed the selected paper and requested implementation. Group review, explanation and independent rerunning are still required. |
| 2026-11-07, second verification | Independently recounted original logs, reproduced and repaired an evidence-output overwrite risk, added regression tests and exported the existing stage report to PDF/Word | scripts/audit_period_results.py; tests/test_period_output.py; docs/VALIDATION_20261107.md; scripts/export_stage_report.py | Owner requested the work. This automated verification does not replace individual group review or rerunning. |
| 2026-11-07, expanded study | Registered five-case comparisons; diagnosed original serialized-driver IPC failure; prepared a minimal compatibility copy; executed repeated comparisons, a predeclared censored-run completion check, and controlled replay studies; independently audited logs; drafted expanded analysis and a separate member checklist | Comparison protocols, run-specific archives, `report/EXPANDED_REPORT.md`, `docs/MEMBER_ACTIONS_ZH.md` | Requested by the owner. Suggested member assignments are not completed contributions; independent rerun and human review remain pending. |
| 2026-11-08 | Prepared a disposable Ubuntu WSL2 and Docker environment, completed the `account` comparison with ten repetitions per method, preserved the failed image-pull attempt and all successful raw logs, independently audited the summary, and drafted the member review | `docs/reviews/1240001156-clean-run.md`; `results/member-reruns/1240001156-account-20261108T122201Z`; network-failure attempt `1240001156-account-20261108T113548Z` | Requested by member Li Yangshuo and submitted through that member's account. Personal explanation and cross-review remain pending. |
| 2026-11-08, four-thread member review | Recounted archived logs and drafted the four-thread evidence review at the member's request | `docs/reviews/1240000576-evidence-audit.md`; member commit `b02adef5d66f6dd3cee6c6215338ac0792d9bb0f` | Submitted through He Boyu's own account. Personal explanation and sign-off remain unrecorded. |
| 2026-11-08, repository integration | Verified submitted evidence, corrected two source references and overstrong causal wording, integrated member PRs, reconciled contribution records and used generic assistance terminology | PRs #1 and #2; `docs/CONTRIBUTIONS.csv`; `docs/WEEKLY_PROGRESS.md` | Owner authorized integration. Original member authors and commits are preserved; this automated check is not a new member experiment or a claim of human sign-off. |
| 2026-11-14, controlled diagnostic and report revision | Prepared and published the capacity-only protocol and runner, initiated the registered hosted study, independently recounted raw evidence, added member-batch verification, revised the report and complete deviations table, prepared the editable rehearsal presentation, registered a separately scoped recovery after the original account evidence was unavailable, and exported revised documents | Registrations `bddb831` and `ea273fe4`; workflows `43570556202` and `43575584325`; `experiments/2026-11-14`; run-specific results; `docs/VALIDATION_20261114.md` | Owner requested current-stage completion and stronger quality. All observed failures and incomplete calls remain reported. This work does not certify another member's independent execution, personal explanation or human approval. |
| 2026-11-15, twostage witness study | An AI assistant traced the assertion to the pinned C source, compared archived schedules, launched five fresh replays and verified the transcripts, then drafted the English report, trace table and Chinese summary. | Run [43681034375](https://github.com/Sasuke-666/CS340-Research-Paper-Replication/actions/runs/43681034375); commit `6f186ddcd8f2a9bc58cea5937e83471d05ca54d7`; `docs/reviews/1240000576-twostage-witness-review.md` | Requested by He Boyu and submitted through his account. Personal oral explanation and human sign-off remain open. |
| 2026-11-14–15, supplementary account review | Assisted cross-batch comparison, printed-request normalization and drafting; clarified primary versus secondary evidence | PR #3; commits `94a35c3` and `d907517`; `docs/reviews/1240001156-account-supplement.md` | Submitted through Li Yangshuo's account. No new experimental batch or authorship of the prior group capacity study is claimed. |
| 2026-11-16, member integration | Merged the accepted submissions, reconciled contribution classifications and report references, added executable sequence checks and strict replay-evidence validation with synthetic regression tests | Merge commits `94d0e9b` and `9bb7e6c`; `docs/INTEGRATION_20261116.md`; `scripts/audit_member_reviews.py` | Owner requested and authorized this closeout. No new workload execution, another member's authorship or personal oral approval is claimed. |
| 2026-11-22, report traceability and current-stage completion | Verified and merged PR #5, clarified one raw-log locator, added report-table and reference validation with synthetic negative tests, synchronized dated exports and updated the rehearsal materials | PR #5 and merge `7ba2d8f`; `scripts/audit_report.py`; `docs/VALIDATION_20261122.md`; `presentation/SLIDES.md` | Owner authorized completion. Member submission authors and historical measurement dates are preserved. No new workload or personal oral approval is claimed. |
| 2026-11-22, strict acceptance review | Reviewed likely grading weaknesses against the supplied requirements, repaired pilot/layout/archive entry points, independently recounted evidence for deeper scientific explanations, corrected current navigation, registered and executed a bounded fresh-host acceptance batch, and preserved clickable report-export evidence links | Registration `2de3787`; run `45015126850`; archive `7284180`; `experiments/2026-11-22/ACCEPTANCE_PROTOCOL.md`; `scripts/check_acceptance.py`; `report/EXPANDED_REPORT.md`; dated validation record | Owner requested these improvements. The first acceptance attempt produced 30 complete comparison calls and 40 separate complete diagnostic calls, preserved with new host scopes. No invented instructor requirement, guaranteed mark, another member's work or personal approval is claimed. |
| 2026-11-22, twostage acceptance review | Ran the two archive checks, traced a Windows path comparison failure, independently counted six raw logs, compared sample statistics with the published table, and revised the English rehearsal text and Chinese notes. | [Member review](reviews/1240000576-presentation-check-20261122.md), [audit transcript](reviews/1240000576-audit-20261122.txt), commit `9b0f26532723a82994830841feb1f35fa6472a02` | Requested by He Boyu and submitted through his account. Measurements remain attributed to the group acceptance batch. Personal rehearsal and human sign-off remain pending. |
| 2026-11-24, final integration and delivery | Verified and normally merged PR #6; repaired portable path/text serialization and added native Windows archive checks; finalized the English report, editable presentation and Chinese handbook; checked document/source integrity and prepared the v1.0 release | Merge `7941e2b`; `docs/FINAL_VALIDATION_20261124.md`; `submission/FINAL_RELEASE.json`; final document sources | Owner requested final-week completion. Original member authors and measurement dates remain intact. This maintenance adds no workload measurements and does not certify personal rehearsal or course-platform submission. |
| 2026-11-24, twostage recount regression tests | Assisted three synthetic-log tests for first-error position, distinct failing schedules and a required end marker | He Boyu PR #7; commits `95731d9` and `e4db8da`; `tests/test_recount_twostage_acceptance.py` | Submitted through He Boyu's account with assistance disclosed in the PR and contribution ledger. Human review and personal explanation remain unrecorded. |
| 2026-11-25, final member integration | Reviewed PRs #7 and #8, repaired three remaining parser/path boundaries with negative tests, clarified dates and validation scope, added continuous evidence checks and synchronized v1.0.2 documents | `docs/FINAL_VALIDATION_20261125.md`; `docs/PROJECT_CLOSEOUT_20261125.md`; final source and document manifest | Owner authorized the work. Original member commits, raw logs and historical releases are retained. Automated review does not establish a student's oral understanding or course-platform submission. |

Experimental measurements come from the archived process output, not invented
values. Automation-generated tests use explicitly synthetic fixtures; those
fixtures are not research observations. The group must check the interpretation,
understand the code and record actual review dates and reviewers before final
submission. No statement here asserts that another member personally executed,
independently authored, or approved work without evidence.

On 25 November the group leader relayed the instructor's three-member decision and authorized assisted maintenance for v1.0.3. The assistant audited archived records, corrected software and documentation, prepared the six exports and checked the delivery. This work added no benchmark observations or independent student review.

Repository commits made through the owner's authenticated connection identify
that account and the course-required student name/ID. Automated archive commits
identify the automation account and name the requesting owner in the subject;
they must not be counted as another student's independent contribution.

No history was rewritten to remove earlier disclosures. This concise statement
replaces repetitive tool-specific narration in the current document. Exact
historical assistance details and logs remain available in Git history. Any
additional disclosure requested by the instructor takes precedence over this
summary. The final documents record their revision and verification separately;
actual human rehearsal and course-platform submission are not certified by this record.

## 30 November Git History maintenance

At the group leader's request, an AI assistant checked the official rubric,
complete reachable Git history, GitHub account associations, weekly push
evidence, historical blobs and current code. It implemented and tested
binary-content safeguards, roster/commit-message checks, explicit environment
validation and failure receipts, and separate verification of the unchanged
published document snapshot. It registered and executed the five-case clean-host validation in run
46355299466: five builds, 30 complete comparisons, 15 pairs and 40 separate
diagnostic calls passed. The exact source and archived outcomes are recorded
in `docs/GIT_HISTORY_CHECK_20261130.md`.
The original omission in commit `9c9af456` remains disclosed. Original member
authorship, dates, measurements, releases and tags are preserved. This work
does not certify a student's personal understanding or an instructor's grade.

## Fixed-kernel VM and course-release finalization

On 30 November the group leader requested completion of the remaining Git
History issues, with particular attention to his own evidence. The assistant
prepared the pinned VM provisioning scripts, independent account verification,
regression checks, and the revised report/presentation/handbook export. Actual
VM execution outcomes and source commits are recorded in the separate protocol
and validation record. Personal understanding and rehearsal are not inferred
from automated validation.

The assistant executed the protocol registered in `2e40a0b` through run
`46416490256`. The actual boot and five-case VM results passed: five builds,
30 complete comparisons, 15 complete pairs and 40 complete diagnostic calls.
Automation preserved all outcomes in `14a62be`; a stricter read-only audit
independently verified the real kernel, operating-system, compiler, source and
image records against the pinned profile. Synthetic regression fixtures are
separate from the archived measurements. The assistant also prepared the
six-slide native PowerPoint show and revised the six deliverable documents;
the frozen manifest records the reviewed artifact bytes.

The course-release finalizer archives the original v1.0 release and verifies its
unchanged asset IDs and hashes before updating the course tag to the new frozen
revision. It uses an exact expected old SHA and stops on any unexpected remote
state or permission failure. Original Git commits, authors, dates and historical
measurements remain intact. The missing full name in 9c9af456 is disclosed with
its real account association; an added identity explanation does not rewrite that
message or claim instructor acceptance.

## December 3, 2026 — Week 5 twostage comparison

He Boyu (何博宇, 1240000576, `heboyu0714`) requested a Week 5 task building on his
earlier twostage work. AI assistance selected the cross-host comparison, wrote
the offline checker, read the 12 archived logs, verified the published
statistics and drafted the report. Sun Haoyang authorized the original
November 30 runs, which the team workflows executed. Personal review and
sign-off remain pending. [Review and per-call evidence](reviews/1240000576-week5-twostage-hosts-20261203.md)

## December 8–9, 2026 — Paired twostage outcomes

He Boyu requested a follow-up and authorized publication through his account
for teammate review. AI assistance paired the twelve archived calls by batch
and repeat, compared assertion outcomes at matching request positions, wrote
the report and checked its six rows against the logs with automated tests.
The November 30 measurement credits remain with the original team workflows.
The December 3 analysis and this follow-up were submitted together on
December 9 (UTC+8). Personal sign-off remains pending.
[Paired results and reproduction commands](reviews/1240000576-twostage-paired-failures-20261208.md)
