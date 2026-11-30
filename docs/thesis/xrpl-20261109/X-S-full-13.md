### X-S complete category scores (13-16), percent

| ID | Predicate | Assigned | Category | TP | Prec. | Recall | F1 | F0.5 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| X-S13 | "Predicate(at least 2 Validation -> Validation where flags eq flags, ledger_sequence gt ledger_sequence, signing_time eq signing_time)" > 0 | 202 | byzzfuzz_4424 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | close_time_zero | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | flip_flags | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | insufficient_unl_overlap | 202 | 100.00 | 64.95 | 78.75 | 90.26 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| X-S14 | "Predicate(at least 2 Proposal -> Validation where peers issubset peers, close_time eq signing_time, previous_ledger eq ledger_hash)" > 1 | 38 | byzzfuzz_4424 | 2 | 5.26 | 1.02 | 1.70 | 2.87 |
|  |  |  | close_time_zero | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | flip_flags | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | insufficient_unl_overlap | 36 | 94.74 | 11.58 | 20.63 | 38.88 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| X-S15 | "Predicate(at least 3 Validation -> Validation where peers isdisjoint peers, ledger_hash ne ledger_hash, ledger_sequence eq ledger_sequence)" > 0 | 73 | byzzfuzz_4424 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | close_time_zero | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | flip_flags | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | insufficient_unl_overlap | 73 | 100.00 | 23.47 | 38.02 | 60.53 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| X-S16 | "Predicate(at least 4 Proposal -> Proposal where peers issuperset peers, close_time ne close_time, previous_ledger eq previous_ledger)" > 2 | 9 | byzzfuzz_4424 | 9 | 100.00 | 4.57 | 8.74 | 19.31 |
|  |  |  | close_time_zero | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | flip_flags | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | insufficient_unl_overlap | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
