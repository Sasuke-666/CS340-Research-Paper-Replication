# Independent comparison summary

Batch: `fixed-vm-46416490256-attempt1`.

Integrity validation: **PASS**.

Values are arithmetic mean ± sample SD. First-error statistics are conditional on a completed trial detecting an error; other metrics use all eligible completed trials.

| Case | Method | Complete / attempts | First error | Schedules | Buggy schedules | Wall time (s) |
|---|---|---:|---:|---:|---:|---:|
| account | author_serialized_abi16 | 3 / 3 | 4.0000 ± 0.0000 (n=3) | 136.0000 ± 0.0000 (n=3) | 46.3333 ± 3.7859 (n=3) | 7.4206 ± 0.3344 (n=3) |
| account | period | 3 / 3 | 7.0000 ± 2.6458 (n=3) | 65.0000 ± 0.0000 (n=3) | 26.3333 ± 0.5774 (n=3) | 3.8931 ± 0.0774 (n=3) |
| lazy01 | author_serialized_abi16 | 3 / 3 | 4.0000 ± 0.0000 (n=3) | 60.0000 ± 0.0000 (n=3) | 19.6667 ± 0.5774 (n=3) | 3.4431 ± 0.0773 (n=3) |
| lazy01 | period | 3 / 3 | 6.3333 ± 2.3094 (n=3) | 39.0000 ± 0.0000 (n=3) | 12.6667 ± 1.5275 (n=3) | 2.1561 ± 0.1266 (n=3) |
| reorder_3 | author_serialized_abi16 | 3 / 3 | 10.0000 ± 0.0000 (n=3) | 30.0000 ± 0.0000 (n=3) | 10.0000 ± 0.0000 (n=3) | 1.7360 ± 0.0285 (n=3) |
| reorder_3 | period | 3 / 3 | 6.0000 ± 0.0000 (n=3) | 27.0000 ± 0.0000 (n=3) | 6.0000 ± 0.0000 (n=3) | 1.2510 ± 0.0289 (n=3) |
| reorder_4 | author_serialized_abi16 | 3 / 3 | 47.6667 ± 1.1547 (n=3) | 384.0000 ± 0.0000 (n=3) | 85.6667 ± 3.0551 (n=3) | 19.0488 ± 1.3293 (n=3) |
| reorder_4 | period | 3 / 3 | 9.0000 ± 0.0000 (n=3) | 100.0000 ± 0.0000 (n=3) | 12.0000 ± 0.0000 (n=3) | 3.1901 ± 0.0584 (n=3) |
| twostage | author_serialized_abi16 | 3 / 3 | 3.6667 ± 0.5774 (n=3) | 33.0000 ± 0.0000 (n=3) | 3.0000 ± 0.0000 (n=3) | 1.3690 ± 0.0873 (n=3) |
| twostage | period | 3 / 3 | 4.0000 ± 0.0000 (n=3) | 33.0000 ± 0.0000 (n=3) | 2.0000 ± 0.0000 (n=3) | 1.1518 ± 0.0287 (n=3) |

## Paired comparisons

Each row uses complete repetition pairs from one case on one matrix-job host.

| Case | Pairs | Schedule reduction (%) | Serialized − PERIOD time (s) | Serialized / PERIOD time |
|---|---:|---:|---:|---:|
| account | 3 | 52.2059 ± 0.0000 (n=3) | 3.5275 ± 0.4096 (n=3) | 1.9077 ± 0.1218 (n=3) |
| lazy01 | 3 | 35.0000 ± 0.0000 (n=3) | 1.2871 ± 0.1054 (n=3) | 1.5999 ± 0.0823 (n=3) |
| reorder_3 | 3 | 10.0000 ± 0.0000 (n=3) | 0.4850 ± 0.0293 (n=3) | 1.3880 ± 0.0291 (n=3) |
| reorder_4 | 3 | 73.9583 ± 0.0000 (n=3) | 15.8587 ± 1.2789 (n=3) | 5.9681 ± 0.3272 (n=3) |
| twostage | 3 | 0.0000 ± 0.0000 (n=3) | 0.2172 ± 0.1046 (n=3) | 1.1897 ± 0.0942 (n=3) |

Detailed paper gaps, diagnostic outcomes, Wilson intervals, paired discordances and provenance are in `summary.json`; every attempted trial is in `all_trials.csv`.

## Limits and integrity findings

- Runtime summaries are per case and batch only. CPU labels are not host identifiers; there is no pooled cross-host speedup.
- Paper gaps are descriptive reproduction gaps. The ABI-adapted released serialized driver has not been proven identical to the historical Table 2 executable.
- Wilson and exact McNemar outputs are optional model-based diagnostics. Independence of repeated trials or pairs is not established by AB/BA ordering; all-hit outcomes do not prove equality. Descriptive counts and mean/sample SD are the primary results.
