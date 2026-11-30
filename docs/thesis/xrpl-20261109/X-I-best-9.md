### X-I best labels (9-12), percent

| ID | Predicate | Assigned | Best label | Prec. | Recall | F1 | F0.5 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| X-I9 | "Predicate(at least 4 Proposal -> Validation where close_time eq signing_time, previous_ledger eq ledger_hash)" > 4 | 13 | byzzfuzz_4424 | 100.00 | 6.60 | 12.38 | 26.10 |
| X-I10 | "Predicate(at least 4 Proposal -> Proposal where peers issuperset peers, close_time ne close_time, previous_ledger eq previous_ledger)" > 0 | 10 | byzzfuzz_4424 | 80.00 | 4.06 | 7.73 | 16.88 |
| X-I11 | "Predicate(at least 1 Validation -> Validation where ledger_hash eq ledger_hash, ledger_sequence ne ledger_sequence, signing_time ne signing_time)" > 6 | 6 | byzzfuzz_4424 | 100.00 | 3.05 | 5.91 | 13.57 |
| X-I12 | "Predicate(at least 2 Proposal -> Validation where peers issuperset peers, close_time eq signing_time, previous_ledger eq ledger_hash)" > 0 | 2 | rare_or_unknown | 50.00 | 20.00 | 28.57 | 38.46 |
