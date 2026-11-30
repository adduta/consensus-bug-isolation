### XRPL ISOLATION: best labels for the first five selected predicates (percent)

| ID | Predicate | Assigned | Best label | Prec. | Recall | F1 | F0.5 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| X-I1 | "Predicate(at least 2 Proposal -> Validation where peers issubset peers, close_time eq signing_time, previous_ledger eq ledger_hash)" > 1 | 345 | flip_flags | 41.74 | 76.60 | 54.03 | 45.92 |
| X-I2 | "Predicate(at least 4 Validation -> Validation where ledger_hash ne ledger_hash, ledger_sequence ne ledger_sequence, signing_time eq signing_time)" > 0 | 182 | close_time_zero | 46.70 | 42.71 | 44.62 | 45.85 |
| X-I3 | "Predicate(at least 2 Validation -> Validation where flags eq flags, ledger_sequence gt ledger_sequence, signing_time eq signing_time)" > 0 | 87 | insufficient_unl_overlap | 86.21 | 24.12 | 37.69 | 56.90 |
| X-I4 | "Predicate(at least 2 Validation -> Validation where flags ne flags, ledger_sequence gt ledger_sequence, signing_time ne signing_time)" > 0 | 42 | flip_flags | 57.14 | 12.77 | 20.87 | 33.71 |
| X-I5 | "Predicate(at least 1 Validation -> Validation where peers eq peers, ledger_hash eq ledger_hash, signing_time ne signing_time)" > 0 | 27 | byzzfuzz_4424 | 66.67 | 9.14 | 16.07 | 29.51 |
