# Final submission documents

Revision: 30 November 2026. The `v1.0.4` release contains these six reviewed files:

| File | Use |
| --- | --- |
| [English report PDF](CS340_PERIOD_Final_Report_20261130.pdf) | Required report submission format |
| [Editable report](CS340_PERIOD_Final_Report_20261130.docx) | Editable Word copy with the same scientific content |
| [Editable presentation](CS340_PERIOD_Final_Presentation_20261130.pptx) | Fourteen English slides with Chinese speaker notes, native tables and chart |
| [Presentation PDF](CS340_PERIOD_Final_Presentation_20261130.pdf) | Portable slide preview and offline fallback |
| [Chinese submission handbook](CS340_Final_Submission_Handbook_20261130.docx) | Editable submission, member preparation and defence guide |
| [Handbook PDF](CS340_Final_Submission_Handbook_20261130.pdf) | Portable copy of the guide |

The [release page](https://github.com/Sasuke-666/CS340-Research-Paper-Replication/releases/tag/v1.0.4)
also supplies one ZIP with all six documents and the complete tracked repository,
including protocols, failed/censored outcomes and raw evidence. Git metadata,
credentials and compiled benchmark outputs are excluded. `DELIVERY.json` in the
bundle identifies its repository commit and the document hashes.

`FINAL_RELEASE.json` records each document's SHA-256 hash and the source commit
used to produce it. From a checkout, verify the files and build the bundle with:

```sh
python3 scripts/check_final_submission.py
python3 scripts/package_final_submission.py --output /tmp/CS340_Final_Deliverables_20261130.zip
```

This revision integrates the 30 November Git History maintenance and current
course requirements. The course-required [v1.0](https://github.com/Sasuke-666/CS340-Research-Paper-Replication/releases/tag/v1.0)
finalization verifies the same commit and seven asset hashes as v1.0.4. The original
v1.0 release and its seven assets are preserved under `v1.0-original-20261124`
before the course tag moves. Revisions v1.0.1 through v1.0.3 retain their original
commits and assets. Publication receipts determine which phase has completed.

Readable sources are in `report/`, `presentation/` and `docs/`. Regenerating the
reports creates working copies in `report/export/`; timestamps and evidence
links can differ if exported at another commit. Use the files above for the
reviewed version. The report includes the course-required assistance statement
and credits the original authors.

Publication follows successful Linux Python and Windows archive checks. The
ordinary publisher rejects an existing tag or asset mismatch. The separate,
explicit course-tag finalizer preserves and verifies the original archive before
updating v1.0, uses an exact old-SHA lease and verifies every uploaded asset. The
[validation record](../docs/FINAL_VALIDATION_V1_0_4.md) documents the checks,
and the [rubric map](../docs/FINAL_SUBMISSION_CHECKLIST.md) links the course
criteria to the submitted work.
