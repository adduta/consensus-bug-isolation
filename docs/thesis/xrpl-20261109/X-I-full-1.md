### X-I complete category scores (1-4), percent

| ID | Predicate | Assigned | Category | TP | Prec. | Recall | F1 | F0.5 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| X-I1 | "Predicate(at least 2 Proposal -> Validation where peers issubset peers, close_time eq signing_time, previous_ledger eq ledger_hash)" > 1 | 345 | byzzfuzz_4424 | 38 | 11.01 | 19.29 | 14.02 | 12.05 |
|  |  |  | close_time_zero | 42 | 12.17 | 21.11 | 15.44 | 13.30 |
|  |  |  | flip_flags | 144 | 41.74 | 76.60 | 54.03 | 45.92 |
|  |  |  | insufficient_unl_overlap | 119 | 34.49 | 38.26 | 36.28 | 35.19 |
|  |  |  | random_ledger_hash | 2 | 0.58 | 100.00 | 1.15 | 0.72 |
|  |  |  | rare_or_unknown | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| X-I2 | "Predicate(at least 4 Validation -> Validation where ledger_hash ne ledger_hash, ledger_sequence ne ledger_sequence, signing_time eq signing_time)" > 0 | 182 | byzzfuzz_4424 | 29 | 15.93 | 14.72 | 15.30 | 15.68 |
|  |  |  | close_time_zero | 85 | 46.70 | 42.71 | 44.62 | 45.85 |
|  |  |  | flip_flags | 18 | 9.89 | 9.57 | 9.73 | 9.83 |
|  |  |  | insufficient_unl_overlap | 47 | 25.82 | 15.11 | 19.07 | 22.62 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 3 | 1.65 | 60.00 | 3.21 | 2.05 |
| X-I3 | "Predicate(at least 2 Validation -> Validation where flags eq flags, ledger_sequence gt ledger_sequence, signing_time eq signing_time)" > 0 | 87 | byzzfuzz_4424 | 1 | 1.15 | 0.51 | 0.70 | 0.92 |
|  |  |  | close_time_zero | 9 | 10.34 | 4.52 | 6.29 | 8.23 |
|  |  |  | flip_flags | 2 | 2.30 | 1.06 | 1.45 | 1.87 |
|  |  |  | insufficient_unl_overlap | 75 | 86.21 | 24.12 | 37.69 | 56.90 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| X-I4 | "Predicate(at least 2 Validation -> Validation where flags ne flags, ledger_sequence gt ledger_sequence, signing_time ne signing_time)" > 0 | 42 | byzzfuzz_4424 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | close_time_zero | 13 | 30.95 | 6.53 | 10.79 | 17.71 |
|  |  |  | flip_flags | 24 | 57.14 | 12.77 | 20.87 | 33.71 |
|  |  |  | insufficient_unl_overlap | 5 | 11.90 | 1.61 | 2.83 | 5.22 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
