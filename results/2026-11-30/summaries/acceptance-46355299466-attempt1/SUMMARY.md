# Independent comparison summary

Batch: `acceptance-46355299466-attempt1`.

Integrity validation: **PASS**.

Values are arithmetic mean ± sample SD. First-error statistics are conditional on a completed trial detecting an error; other metrics use all eligible completed trials.

| Case | Method | Complete / attempts | First error | Schedules | Buggy schedules | Wall time (s) |
|---|---|---:|---:|---:|---:|---:|
| account | author_serialized_abi16 | 3 / 3 | 4.0000 ± 0.0000 (n=3) | 136.0000 ± 0.0000 (n=3) | 55.0000 ± 1.7321 (n=3) | 41.3371 ± 5.6353 (n=3) |
| account | period | 3 / 3 | 10.0000 ± 0.0000 (n=3) | 65.0000 ± 0.0000 (n=3) | 25.6667 ± 0.5774 (n=3) | 18.7605 ± 1.8187 (n=3) |
| lazy01 | author_serialized_abi16 | 3 / 3 | 8.0000 ± 6.9282 (n=3) | 60.0000 ± 0.0000 (n=3) | 17.3333 ± 3.0551 (n=3) | 16.9258 ± 2.9884 (n=3) |
| lazy01 | period | 3 / 3 | 12.0000 ± 6.9282 (n=3) | 39.0000 ± 0.0000 (n=3) | 10.3333 ± 2.0817 (n=3) | 9.7804 ± 1.8374 (n=3) |
| reorder_3 | author_serialized_abi16 | 3 / 3 | 10.3333 ± 0.5774 (n=3) | 30.0000 ± 0.0000 (n=3) | 9.3333 ± 0.5774 (n=3) | 9.3875 ± 0.2087 (n=3) |
| reorder_3 | period | 3 / 3 | 6.0000 ± 0.0000 (n=2) | 27.0000 ± 0.0000 (n=3) | 4.3333 ± 3.7859 (n=3) | 4.6173 ± 3.3056 (n=3) |
| reorder_4 | author_serialized_abi16 | 3 / 3 | 47.0000 ± 0.0000 (n=3) | 384.0000 ± 0.0000 (n=3) | 88.0000 ± 1.7321 (n=3) | 101.4252 ± 2.0231 (n=3) |
| reorder_4 | period | 3 / 3 | 9.0000 ± 0.0000 (n=3) | 100.0000 ± 0.0000 (n=3) | 12.0000 ± 0.0000 (n=3) | 15.1088 ± 1.2143 (n=3) |
| twostage | author_serialized_abi16 | 3 / 3 | 4.0000 ± 0.0000 (n=3) | 33.0000 ± 0.0000 (n=3) | 2.3333 ± 0.5774 (n=3) | 2.1577 ± 0.4288 (n=3) |
| twostage | period | 3 / 3 | 4.0000 ± 0.0000 (n=3) | 33.0000 ± 0.0000 (n=3) | 1.6667 ± 0.5774 (n=3) | 1.9076 ± 0.3049 (n=3) |

## Paired comparisons

Each row uses complete repetition pairs from one case on one matrix-job host.

| Case | Pairs | Schedule reduction (%) | Serialized − PERIOD time (s) | Serialized / PERIOD time |
|---|---:|---:|---:|---:|
| account | 3 | 52.2059 ± 0.0000 (n=3) | 22.5766 ± 6.4396 (n=3) | 2.2219 ± 0.4047 (n=3) |
| lazy01 | 3 | 35.0000 ± 0.0000 (n=3) | 7.1454 ± 4.1698 (n=3) | 1.7968 ± 0.6157 (n=3) |
| reorder_3 | 3 | 10.0000 ± 0.0000 (n=3) | 4.7702 ± 3.0979 (n=3) | 4.6723 ± 5.5566 (n=3) |
| reorder_4 | 3 | 73.9583 ± 0.0000 (n=3) | 86.3163 ± 2.2452 (n=3) | 6.7404 ± 0.5251 (n=3) |
| twostage | 3 | 0.0000 ± 0.0000 (n=3) | 0.2501 ± 0.5445 (n=3) | 1.1543 ± 0.3314 (n=3) |

Detailed paper gaps, diagnostic outcomes, Wilson intervals, paired discordances and provenance are in `summary.json`; every attempted trial is in `all_trials.csv`.

## Limits and integrity findings

- Runtime summaries are per case and batch only. CPU labels are not host identifiers; there is no pooled cross-host speedup.
- Paper gaps are descriptive reproduction gaps. The ABI-adapted released serialized driver has not been proven identical to the historical Table 2 executable.
- Wilson and exact McNemar outputs are optional model-based diagnostics. Independence of repeated trials or pairs is not established by AB/BA ordering; all-hit outcomes do not prove equality. Descriptive counts and mean/sample SD are the primary results.
