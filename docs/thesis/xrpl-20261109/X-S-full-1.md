### X-S complete category scores (1-4), percent

| ID | Predicate | Assigned | Category | TP | Prec. | Recall | F1 | F0.5 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| X-S1 | "Predicate(at least 4 Validation -> Validation where flags ne flags, ledger_hash ne ledger_hash, ledger_sequence gt ledger_sequence)" > 4 | 187 | byzzfuzz_4424 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | close_time_zero | 3 | 1.60 | 1.51 | 1.55 | 1.58 |
|  |  |  | flip_flags | 184 | 98.40 | 97.87 | 98.13 | 98.29 |
|  |  |  | insufficient_unl_overlap | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| X-S2 | "Predicate(at least 4 Validation -> Validation where ledger_hash ne ledger_hash, ledger_sequence ne ledger_sequence, signing_time eq signing_time)" > 4 | 103 | byzzfuzz_4424 | 33 | 32.04 | 16.75 | 22.00 | 27.09 |
|  |  |  | close_time_zero | 68 | 66.02 | 34.17 | 45.03 | 55.65 |
|  |  |  | flip_flags | 1 | 0.97 | 0.53 | 0.69 | 0.83 |
|  |  |  | insufficient_unl_overlap | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 1 | 0.97 | 20.00 | 1.85 | 1.20 |
| X-S3 | "Predicate(at least 2 Proposal -> Validation where peers issubset peers, close_time eq signing_time)" > 5 | 45 | byzzfuzz_4424 | 17 | 37.78 | 8.63 | 14.05 | 22.55 |
|  |  |  | close_time_zero | 24 | 53.33 | 12.06 | 19.67 | 31.66 |
|  |  |  | flip_flags | 2 | 4.44 | 1.06 | 1.72 | 2.72 |
|  |  |  | insufficient_unl_overlap | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | random_ledger_hash | 2 | 4.44 | 100.00 | 8.51 | 5.49 |
|  |  |  | rare_or_unknown | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| X-S4 | "Predicate(at least 4 Proposal -> Validation where peers isdisjoint peers, close_time eq signing_time, previous_ledger eq ledger_hash)" > 6 | 24 | byzzfuzz_4424 | 19 | 79.17 | 9.64 | 17.19 | 32.42 |
|  |  |  | close_time_zero | 5 | 20.83 | 2.51 | 4.48 | 8.47 |
|  |  |  | flip_flags | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | insufficient_unl_overlap | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
