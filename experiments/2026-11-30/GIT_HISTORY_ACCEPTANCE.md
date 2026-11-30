# Git History maintenance acceptance — 30 November 2026

## Purpose and registered scope

Validate the maintained README execution path after adding environment checks,
bounded source download and wrapper failure receipts. This is an engineering
acceptance of the new revision. Earlier measurements, denominators and report
conclusions retain their original dates and scopes.

## Fixed design

- Five cases: reorder_3, reorder_4, account, lazy01 and twostage.
- One clean hosted x86_64 Linux machine per case, Ubuntu 24.04 runner.
- Source and image: the immutable pins in
  `experiments/environment/period-reference.json`.
- Ordinary `new-host` mode: actual host/kernel/daemon versions recorded;
  the container source, OS and compiler versions checked before building.
- Exactly three paired repetitions per case; six comparison calls per case,
  30 overall, with depth 3, 10,000-schedule budget and 240-second outer watchdog.
- Existing AB/BA pairing and original inner limits remain unchanged.
- The existing reorder_3 diagnostic contributes 40 separate process calls.
- No additional repeats selected after seeing results. Preserve every attempted
  case, failed setup, censored run and raw log.

The case command is the README's three-pair completion design:

```bash
bash scripts/period_container_compatible.sh CASE FRESH_DIRECTORY 3 240
```

## Pass criteria and publication

Each of the five cases must build and complete all six comparisons, yielding
15 complete method pairs overall. There must be no inner timeout or budget
truncation. The 40 diagnostic process calls must complete. The existing
`scripts/check_acceptance.py` independently enforces these criteria and validates
all evidence bytes against an outer archive manifest. New wrapper environment
and failure receipts are also preserved by that manifest.

The `Git History clean-host validation` workflow runs on this protocol's push
to the isolated audit branch. It uploads all case artifacts even if a job fails,
then preserves the exact evidence and independent acceptance receipt in
`results/2026-11-30/acceptance-RUN_ID-attemptATTEMPT/`. It writes only to the
triggering branch, never force-pushes, and does not change release tags or assets.
The source SHA and run ID distinguish this acceptance from the 22 November run.

A passing batch establishes the tested new-host execution path. It does not
supply a fixed-kernel VM, repair a historical commit-message omission, establish
future weekly pushes, or guarantee an instructor's score.
