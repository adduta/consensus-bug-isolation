### X-S best labels (13-16), percent

| ID | Predicate | Assigned | Best label | Prec. | Recall | F1 | F0.5 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| X-S13 | "Predicate(at least 2 Validation -> Validation where flags eq flags, ledger_sequence gt ledger_sequence, signing_time eq signing_time)" > 0 | 202 | insufficient_unl_overlap | 100.00 | 64.95 | 78.75 | 90.26 |
| X-S14 | "Predicate(at least 2 Proposal -> Validation where peers issubset peers, close_time eq signing_time, previous_ledger eq ledger_hash)" > 1 | 38 | insufficient_unl_overlap | 94.74 | 11.58 | 20.63 | 38.88 |
| X-S15 | "Predicate(at least 3 Validation -> Validation where peers isdisjoint peers, ledger_hash ne ledger_hash, ledger_sequence eq ledger_sequence)" > 0 | 73 | insufficient_unl_overlap | 100.00 | 23.47 | 38.02 | 60.53 |
| X-S16 | "Predicate(at least 4 Proposal -> Proposal where peers issuperset peers, close_time ne close_time, previous_ledger eq previous_ledger)" > 2 | 9 | byzzfuzz_4424 | 100.00 | 4.57 | 8.74 | 19.31 |
