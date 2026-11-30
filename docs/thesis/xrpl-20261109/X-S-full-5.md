### X-S complete category scores (5-8), percent

| ID | Predicate | Assigned | Category | TP | Prec. | Recall | F1 | F0.5 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| X-S5 | "Predicate(at least 1 Validation -> Validation where peers eq peers, ledger_hash eq ledger_hash, signing_time ne signing_time)" > 5 | 17 | byzzfuzz_4424 | 17 | 100.00 | 8.63 | 15.89 | 32.08 |
|  |  |  | close_time_zero | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | flip_flags | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | insufficient_unl_overlap | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| X-S6 | "Predicate(at least 2 Validation -> Validation where flags ne flags, ledger_hash ne ledger_hash, signing_time eq signing_time)" > 5 | 15 | byzzfuzz_4424 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | close_time_zero | 14 | 93.33 | 7.04 | 13.08 | 27.03 |
|  |  |  | flip_flags | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | insufficient_unl_overlap | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 1 | 6.67 | 20.00 | 10.00 | 7.69 |
| X-S7 | "Predicate(at least 4 Proposal -> Proposal where peers issubset peers, previous_ledger ne previous_ledger, propose_seq lt propose_seq)" > 5 | 66 | byzzfuzz_4424 | 49 | 74.24 | 24.87 | 37.26 | 53.15 |
|  |  |  | close_time_zero | 17 | 25.76 | 8.54 | 12.83 | 18.36 |
|  |  |  | flip_flags | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | insufficient_unl_overlap | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| X-S8 | "Predicate(at least 3 Validation -> Validation where flags eq flags, ledger_hash ne ledger_hash, signing_time eq signing_time)" > 6 | 44 | byzzfuzz_4424 | 21 | 47.73 | 10.66 | 17.43 | 28.15 |
|  |  |  | close_time_zero | 22 | 50.00 | 11.06 | 18.11 | 29.33 |
|  |  |  | flip_flags | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | insufficient_unl_overlap | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 1 | 2.27 | 20.00 | 4.08 | 2.76 |
