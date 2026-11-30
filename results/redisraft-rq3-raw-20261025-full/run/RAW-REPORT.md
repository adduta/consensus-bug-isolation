# RedisRaft RQ3 rerun from raw recordings

**Status: passed.**

All three configurations were recomputed from the restored original schema-5 recordings. The original 24,968 executions, including 2,618 failures, 22 overlapping labels and one-comparison bound were retained. Supplemental cases, run 2 and PRED were not used.

| Configuration | Groups | Assigned failures | Unassigned failures | Matches previous results |
|---|---:|---:|---:|---|
| Network only | 38 | 2616 | 2 | Yes, every result field |
| Network + restoration | 34 | 2618 | 0 | Yes, every result field |
| Network + restoration, read and decode | 5 | 2618 | 0 | Yes, every result field |

All **77 selected rounds**, **1,694 group/category score rows**, **66 representative-group rows** and **7,854 failure/view assignments** were retained. All three view JSON files are identical to their previous results.

## What was recomputed

Each raw execution was parsed and validated, then evaluated once with the full native predicate catalog. The freshly computed states were projected into the three candidate vocabularies without filtering their shared histories. Tests compare this projection with separate native evaluations. No previous observation file or selected group fed selection. Native Increase/Importance selection, greedy failure removal and earliest-round exact best-F1 reporting were preserved.

After selection, the historical observation file was read for verification only. The full newly generated observation contents are byte-identical after decompression; SHA256: `51031ec1101b9c76ef76694dac40a81ee6ab82d40f1aa267d4cc095fc9b52e7e`.

Production ordinary-set ISOLATION independently reproduced all 77 bitset selection rounds. Every selected round has a raw assigned-execution witness; 152 assigned/successful witness roles also pass independent occurrence-pair evaluation and literal file/line verification.

## Evidence

- `metadata.json`, `config.json`, `source/`: raw inputs, exact command, environment and source hashes.
- `observations-from-raw.jsonl.gz`: fresh output of raw predicate evaluation.
- View JSON files and `native-verification.json`: every selection, membership and score.
- `selected-predicates.csv`: full chosen predicate for every round.
- `all-category-scores.csv`, `best-category-scores.csv`: complete readable category tables.
- `failure-assignments.csv`: all failure/view assignments, including unassigned cases.
- `raw-event-witnesses.json`, `independent-raw-witness-verification.json`: raw event-pair evidence.
- `historical-comparison.json`, `raw-reproduction-verification.json`: complete reproduction checks.
- `report/`: independently validated standard tables, representative groups and pairwise changes.

## Interpretation

The raw replay reproduces the previous findings: restoration provides a focused empty-log effect hint, while adding read/decode events gives broad coverage of RequestVote decoding failures. Some smaller categories are absorbed into that broad group. The added events change available diagnostic relationships and the specificity of groups; these recorded associations do not establish a unique root cause. The ordering boundary is serialized handoff, not completed message handling.
