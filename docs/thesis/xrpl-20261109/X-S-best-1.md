### X-S best labels (1-4), percent

| ID | Predicate | Assigned | Best label | Prec. | Recall | F1 | F0.5 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| X-S1 | "Predicate(at least 4 Validation -> Validation where flags ne flags, ledger_hash ne ledger_hash, ledger_sequence gt ledger_sequence)" > 4 | 187 | flip_flags | 98.40 | 97.87 | 98.13 | 98.29 |
| X-S2 | "Predicate(at least 4 Validation -> Validation where ledger_hash ne ledger_hash, ledger_sequence ne ledger_sequence, signing_time eq signing_time)" > 4 | 103 | close_time_zero | 66.02 | 34.17 | 45.03 | 55.65 |
| X-S3 | "Predicate(at least 2 Proposal -> Validation where peers issubset peers, close_time eq signing_time)" > 5 | 45 | close_time_zero | 53.33 | 12.06 | 19.67 | 31.66 |
| X-S4 | "Predicate(at least 4 Proposal -> Validation where peers isdisjoint peers, close_time eq signing_time, previous_ledger eq ledger_hash)" > 6 | 24 | byzzfuzz_4424 | 79.17 | 9.64 | 17.19 | 32.42 |
