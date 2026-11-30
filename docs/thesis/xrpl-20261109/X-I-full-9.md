### X-I complete category scores (9-12), percent

| ID | Predicate | Assigned | Category | TP | Prec. | Recall | F1 | F0.5 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| X-I9 | "Predicate(at least 4 Proposal -> Validation where close_time eq signing_time, previous_ledger eq ledger_hash)" > 4 | 13 | byzzfuzz_4424 | 13 | 100.00 | 6.60 | 12.38 | 26.10 |
|  |  |  | close_time_zero | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | flip_flags | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | insufficient_unl_overlap | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| X-I10 | "Predicate(at least 4 Proposal -> Proposal where peers issuperset peers, close_time ne close_time, previous_ledger eq previous_ledger)" > 0 | 10 | byzzfuzz_4424 | 8 | 80.00 | 4.06 | 7.73 | 16.88 |
|  |  |  | close_time_zero | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | flip_flags | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | insufficient_unl_overlap | 2 | 20.00 | 0.64 | 1.25 | 2.85 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| X-I11 | "Predicate(at least 1 Validation -> Validation where ledger_hash eq ledger_hash, ledger_sequence ne ledger_sequence, signing_time ne signing_time)" > 6 | 6 | byzzfuzz_4424 | 6 | 100.00 | 3.05 | 5.91 | 13.57 |
|  |  |  | close_time_zero | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | flip_flags | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | insufficient_unl_overlap | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| X-I12 | "Predicate(at least 2 Proposal -> Validation where peers issuperset peers, close_time eq signing_time, previous_ledger eq ledger_hash)" > 0 | 2 | byzzfuzz_4424 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | close_time_zero | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | flip_flags | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | insufficient_unl_overlap | 1 | 50.00 | 0.32 | 0.64 | 1.57 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 1 | 50.00 | 20.00 | 28.57 | 38.46 |
