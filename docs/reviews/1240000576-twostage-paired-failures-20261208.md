# Did both drivers fail on the same twostage requests?

**December 8–9, 2026 (UTC+8) · He Boyu (何博宇, 1240000576, `heboyu0714`) · AI-assisted archive analysis**

On the fresh host, PERIOD and the serialized driver failed on exactly the same requests in two of the three paired repeats. On the fixed-kernel VM, each pair had one additional request on which only the serialized driver reported an assertion. Request 4 failed in both drivers in every pair.

## Evidence and pairing

The team workflows archived both batches on November 30 under Sun Haoyang's authorization. The [December 3 review](1240000576-week5-twostage-hosts-20261203.md) established that all 12 calls completed and printed the same sequence of 33 distinct requests. This follow-up asks whether the assertion outcomes matched at each position. The team archive is at `f6c2d5d9cbb085ff08b86377b379698600745814`. The December 3 analysis was published from its local files in [commit ae39132](https://github.com/Sasuke-666/CS340-Research-Paper-Replication/commit/ae39132a03644479e11c655179daf87f88da8964).

Within each batch, pair `period_rNN.txt` with `author_serialized_abi16_rNN.txt` for repeats 01, 02 and 03. Check the order and contents of the numbered requests before matching their one-based indices. Assign each recorded assertion to its preceding request. The input files and their hashes are listed in the [fresh-host register](../../results/2026-11-30/acceptance-46355299466-attempt1/twostage/records.json) and the [fixed-VM register](../../results/2026-11-30/fixed-vm-46416490256-attempt1/twostage/records.json).

## Results by repeat

The three failure columns list request indices. A dash denotes an empty set. “Neither failed” counts requests for which neither call reported an assertion. “Same outcome” counts both the shared failures and those with no assertion in either call.

| Batch | Repeat | Both failed | PERIOD only | Serialized only | Neither failed | Same outcome / requests |
|---|---:|---|---|---|---:|---:|
| Fresh host | 1 | 4, 17 | — | — | 31 | 33 / 33 |
| Fresh host | 2 | 4 | — | 17, 29 | 30 | 31 / 33 |
| Fresh host | 3 | 4, 17 | — | — | 31 | 33 / 33 |
| Fixed VM | 1 | 4, 17 | — | 3 | 30 | 32 / 33 |
| Fixed VM | 2 | 4, 17 | — | 13 | 30 | 32 / 33 |
| Fixed VM | 3 | 4, 17 | — | 13 | 30 | 32 / 33 |

The fresh-host pairs agreed on **97 of 99** request observations (33 + 31 + 33). Repeat 2 accounts for both disagreements. Its PERIOD call reported only request 4, while its serialized call also reported requests 17 and 29. [PERIOD repeat 2](../../results/2026-11-30/acceptance-46355299466-attempt1/twostage/period_r02.txt) · [Serialized repeat 2](../../results/2026-11-30/acceptance-46355299466-attempt1/twostage/author_serialized_abi16_r02.txt)

The fixed-VM pairs agreed on **96 of 99** request observations (32 + 32 + 32). The extra serialized failure in repeat 1 was at request 3, which moved the first failure earlier. In repeats 2 and 3 the extra failure was at request 13, so both drivers still first failed at request 4. Comparing first-failure indices alone would miss those latter disagreements. [Serialized repeat 1](../../results/2026-11-30/fixed-vm-46416490256-attempt1/twostage/author_serialized_abi16_r01.txt) · [Serialized repeat 2](../../results/2026-11-30/fixed-vm-46416490256-attempt1/twostage/author_serialized_abi16_r02.txt) · [Serialized repeat 3](../../results/2026-11-30/fixed-vm-46416490256-attempt1/twostage/author_serialized_abi16_r03.txt)

Each denominator of 99 comes from observing the **same 33 requests three times** on one host. The drivers ran separately, and the logs identify requested schedules and assertion outcomes. They do not record every executed memory access. No pair showed a PERIOD-only failure in these two batches. Six pairs from one benchmark leave the drivers' relative detection performance on other workloads unresolved.

## Reproduce the table

From the repository root, run:

```sh
python scripts/audit_twostage_hosts.py
python -m unittest discover -s tests -p test_twostage_paired_failures.py -v
```

The first command reads the archived comparison logs and reports the six pairs. The second checks the report table against the recount and exercises the comparison on synthetic examples. He Boyu requested this follow-up. AI assistance implemented the calculation, checked the records and drafted the text. Personal sign-off remains pending.
