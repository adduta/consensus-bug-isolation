### X-I best labels (5-8), percent

| ID | Predicate | Assigned | Best label | Prec. | Recall | F1 | F0.5 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| X-I5 | "Predicate(at least 1 Validation -> Validation where peers eq peers, ledger_hash eq ledger_hash, signing_time ne signing_time)" > 0 | 27 | byzzfuzz_4424 | 66.67 | 9.14 | 16.07 | 29.51 |
| X-I6 | "Predicate(at least 4 Proposal -> Proposal where peers issubset peers, previous_ledger ne previous_ledger, propose_seq lt propose_seq)" > 3 | 79 | byzzfuzz_4424 | 75.95 | 30.46 | 43.48 | 58.48 |
| X-I7 | "Predicate(at least 2 Validation -> Validation where ledger_hash ne ledger_hash, ledger_sequence eq ledger_sequence, signing_time eq signing_time)" > 1 | 60 | insufficient_unl_overlap | 61.67 | 11.90 | 19.95 | 33.58 |
| X-I8 | "Predicate(at least 1 Validation -> Validation where ledger_hash ne ledger_hash, ledger_sequence ne ledger_sequence, signing_time eq signing_time)" > 0 | 47 | close_time_zero | 59.57 | 14.07 | 22.76 | 36.18 |
