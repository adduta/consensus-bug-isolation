# Complete X-I results

These tables report every selected predicate and every category score, including zero scores. L and R denote earlier and later interceptor observations for the same destination and iteration. The peers field contains distinct eligible decoded authors, not transport forwarders. The inner threshold counts authors supporting the earlier body; observers > t requires at least t+1 nodes within one eligible group. Assigned counts newly grouped failures; All F counts all failure matches; S counts successful matches; FF and SF are observed-false counts at selection. Successful matches can overlap across rows. Increase and Importance are selection-time scores, after earlier failure assignments have been removed. All category statuses are known. Precision, recall, F1 and F0.5 are percentages. Category precision is not standalone failure-detector precision.

### X-I selection-time counts and ranking scores

| ID | Assigned | All F | S | FF | SF | Increase | Importance |
| --- | --- | --- | --- | --- | --- | --- | --- |
| X-I1 | 345 | 345 | 0 | 557 | 75 | 0.076765609 | 0.140933068 |
| X-I2 | 182 | 288 | 0 | 375 | 75 | 0.118670886 | 0.207434269 |
| X-I3 | 87 | 283 | 0 | 288 | 75 | 0.166666667 | 0.272957458 |
| X-I4 | 42 | 314 | 0 | 246 | 75 | 0.206611570 | 0.314707644 |
| X-I5 | 27 | 97 | 0 | 219 | 75 | 0.233644860 | 0.336112447 |
| X-I6 | 79 | 272 | 2 | 140 | 73 | 0.230410683 | 0.358845478 |
| X-I7 | 60 | 381 | 3 | 80 | 72 | 0.301218162 | 0.441813552 |
| X-I8 | 47 | 690 | 6 | 33 | 69 | 0.370663421 | 0.521375013 |
| X-I9 | 13 | 293 | 5 | 20 | 70 | 0.416666667 | 0.531464314 |
| X-I10 | 10 | 457 | 8 | 10 | 67 | 0.345029240 | 0.476265876 |
| X-I11 | 6 | 153 | 7 | 2 | 36 | 0.304675716 | 0.437897830 |
| X-I12 | 2 | 496 | 3 | 2 | 72 | 0.349367089 | 0.411326379 |
| X-I13 | 2 | 752 | 19 | 0 | 56 | 0.069264069 | 0.129554656 |

### X-I best labels (1-4), percent

| ID | Predicate | Assigned | Best label | Prec. | Recall | F1 | F0.5 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| X-I1 | "Predicate(at least 2 Proposal -> Validation where peers issubset peers, close_time eq signing_time, previous_ledger eq ledger_hash)" > 1 | 345 | flip_flags | 41.74 | 76.60 | 54.03 | 45.92 |
| X-I2 | "Predicate(at least 4 Validation -> Validation where ledger_hash ne ledger_hash, ledger_sequence ne ledger_sequence, signing_time eq signing_time)" > 0 | 182 | close_time_zero | 46.70 | 42.71 | 44.62 | 45.85 |
| X-I3 | "Predicate(at least 2 Validation -> Validation where flags eq flags, ledger_sequence gt ledger_sequence, signing_time eq signing_time)" > 0 | 87 | insufficient_unl_overlap | 86.21 | 24.12 | 37.69 | 56.90 |
| X-I4 | "Predicate(at least 2 Validation -> Validation where flags ne flags, ledger_sequence gt ledger_sequence, signing_time ne signing_time)" > 0 | 42 | flip_flags | 57.14 | 12.77 | 20.87 | 33.71 |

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

### X-I best labels (5-8), percent

| ID | Predicate | Assigned | Best label | Prec. | Recall | F1 | F0.5 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| X-I5 | "Predicate(at least 1 Validation -> Validation where peers eq peers, ledger_hash eq ledger_hash, signing_time ne signing_time)" > 0 | 27 | byzzfuzz_4424 | 66.67 | 9.14 | 16.07 | 29.51 |
| X-I6 | "Predicate(at least 4 Proposal -> Proposal where peers issubset peers, previous_ledger ne previous_ledger, propose_seq lt propose_seq)" > 3 | 79 | byzzfuzz_4424 | 75.95 | 30.46 | 43.48 | 58.48 |
| X-I7 | "Predicate(at least 2 Validation -> Validation where ledger_hash ne ledger_hash, ledger_sequence eq ledger_sequence, signing_time eq signing_time)" > 1 | 60 | insufficient_unl_overlap | 61.67 | 11.90 | 19.95 | 33.58 |
| X-I8 | "Predicate(at least 1 Validation -> Validation where ledger_hash ne ledger_hash, ledger_sequence ne ledger_sequence, signing_time eq signing_time)" > 0 | 47 | close_time_zero | 59.57 | 14.07 | 22.76 | 36.18 |

### X-I complete category scores (5-8), percent

| ID | Predicate | Assigned | Category | TP | Prec. | Recall | F1 | F0.5 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| X-I5 | "Predicate(at least 1 Validation -> Validation where peers eq peers, ledger_hash eq ledger_hash, signing_time ne signing_time)" > 0 | 27 | byzzfuzz_4424 | 18 | 66.67 | 9.14 | 16.07 | 29.51 |
|  |  |  | close_time_zero | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | flip_flags | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | insufficient_unl_overlap | 9 | 33.33 | 2.89 | 5.33 | 10.74 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| X-I6 | "Predicate(at least 4 Proposal -> Proposal where peers issubset peers, previous_ledger ne previous_ledger, propose_seq lt propose_seq)" > 3 | 79 | byzzfuzz_4424 | 60 | 75.95 | 30.46 | 43.48 | 58.48 |
|  |  |  | close_time_zero | 19 | 24.05 | 9.55 | 13.67 | 18.45 |
|  |  |  | flip_flags | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | insufficient_unl_overlap | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| X-I7 | "Predicate(at least 2 Validation -> Validation where ledger_hash ne ledger_hash, ledger_sequence eq ledger_sequence, signing_time eq signing_time)" > 1 | 60 | byzzfuzz_4424 | 20 | 33.33 | 10.15 | 15.56 | 22.88 |
|  |  |  | close_time_zero | 3 | 5.00 | 1.51 | 2.32 | 3.42 |
|  |  |  | flip_flags | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | insufficient_unl_overlap | 37 | 61.67 | 11.90 | 19.95 | 33.58 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| X-I8 | "Predicate(at least 1 Validation -> Validation where ledger_hash ne ledger_hash, ledger_sequence ne ledger_sequence, signing_time eq signing_time)" > 0 | 47 | byzzfuzz_4424 | 3 | 6.38 | 1.52 | 2.46 | 3.90 |
|  |  |  | close_time_zero | 28 | 59.57 | 14.07 | 22.76 | 36.18 |
|  |  |  | flip_flags | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | insufficient_unl_overlap | 15 | 31.91 | 4.82 | 8.38 | 15.03 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 1 | 2.13 | 20.00 | 3.85 | 2.59 |

### X-I best labels (9-12), percent

| ID | Predicate | Assigned | Best label | Prec. | Recall | F1 | F0.5 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| X-I9 | "Predicate(at least 4 Proposal -> Validation where close_time eq signing_time, previous_ledger eq ledger_hash)" > 4 | 13 | byzzfuzz_4424 | 100.00 | 6.60 | 12.38 | 26.10 |
| X-I10 | "Predicate(at least 4 Proposal -> Proposal where peers issuperset peers, close_time ne close_time, previous_ledger eq previous_ledger)" > 0 | 10 | byzzfuzz_4424 | 80.00 | 4.06 | 7.73 | 16.88 |
| X-I11 | "Predicate(at least 1 Validation -> Validation where ledger_hash eq ledger_hash, ledger_sequence ne ledger_sequence, signing_time ne signing_time)" > 6 | 6 | byzzfuzz_4424 | 100.00 | 3.05 | 5.91 | 13.57 |
| X-I12 | "Predicate(at least 2 Proposal -> Validation where peers issuperset peers, close_time eq signing_time, previous_ledger eq ledger_hash)" > 0 | 2 | rare_or_unknown | 50.00 | 20.00 | 28.57 | 38.46 |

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

### X-I best labels (13-13), percent

| ID | Predicate | Assigned | Best label | Prec. | Recall | F1 | F0.5 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| X-I13 | "Predicate(at least 1 Proposal -> Proposal where peers isdisjoint peers, close_time eq close_time, transaction_hash eq transaction_hash)" > 1 | 2 | byzzfuzz_4424 | 50.00 | 0.51 | 1.01 | 2.44 |

### X-I complete category scores (13-13), percent

| ID | Predicate | Assigned | Category | TP | Prec. | Recall | F1 | F0.5 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| X-I13 | "Predicate(at least 1 Proposal -> Proposal where peers isdisjoint peers, close_time eq close_time, transaction_hash eq transaction_hash)" > 1 | 2 | byzzfuzz_4424 | 1 | 50.00 | 0.51 | 1.01 | 2.44 |
|  |  |  | close_time_zero | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | flip_flags | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | insufficient_unl_overlap | 1 | 50.00 | 0.32 | 0.64 | 1.57 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
