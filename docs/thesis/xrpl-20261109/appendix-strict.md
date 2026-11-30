# Complete X-S results

These tables report every selected predicate and every category score, including zero scores. L and R denote earlier and later interceptor observations for the same destination and iteration. The peers field contains distinct eligible decoded authors, not transport forwarders. The inner threshold counts authors supporting the earlier body; observers > t requires at least t+1 nodes within one eligible group. Assigned counts newly grouped failures; All F counts all failure matches; S counts successful matches; FF and SF are observed-false counts at selection. Successful matches can overlap across rows. Increase and Importance are selection-time scores, after earlier failure assignments have been removed. All category statuses are known. Precision, recall, F1 and F0.5 are percentages. Category precision is not standalone failure-detector precision.

### X-S selection-time counts and ranking scores

| ID | Assigned | All F | S | FF | SF | Increase | Importance |
| --- | --- | --- | --- | --- | --- | --- | --- |
| X-S1 | 187 | 187 | 0 | 698 | 75 | 0.078125000 | 0.141835946 |
| X-S2 | 103 | 140 | 0 | 595 | 75 | 0.097024580 | 0.170579799 |
| X-S3 | 45 | 172 | 0 | 256 | 43 | 0.125000000 | 0.206490869 |
| X-S4 | 24 | 102 | 0 | 232 | 43 | 0.143812709 | 0.223500321 |
| X-S5 | 17 | 49 | 0 | 215 | 43 | 0.156363636 | 0.232073696 |
| X-S6 | 15 | 117 | 0 | 200 | 43 | 0.166666667 | 0.240570136 |
| X-S7 | 66 | 223 | 2 | 134 | 41 | 0.147542968 | 0.241949055 |
| X-S8 | 44 | 220 | 2 | 90 | 41 | 0.199459592 | 0.301886434 |
| X-S9 | 26 | 152 | 2 | 64 | 41 | 0.251879699 | 0.344242261 |
| X-S10 | 28 | 410 | 5 | 36 | 38 | 0.250354007 | 0.346438883 |
| X-S11 | 9 | 51 | 1 | 27 | 42 | 0.444303797 | 0.407095290 |
| X-S12 | 11 | 144 | 6 | 16 | 37 | 0.261344538 | 0.319756202 |
| X-S13 | 202 | 283 | 0 | 125 | 75 | 0.186567164 | 0.310041765 |
| X-S14 | 38 | 345 | 0 | 87 | 75 | 0.375000000 | 0.500750287 |
| X-S15 | 73 | 621 | 6 | 14 | 69 | 0.387013596 | 0.551757426 |
| X-S16 | 9 | 382 | 6 | 5 | 69 | 0.442696629 | 0.578039694 |
| X-S17 | 3 | 393 | 6 | 2 | 69 | 0.270833333 | 0.387801230 |
| X-S18 | 2 | 103 | 10 | 0 | 33 | 0.122222222 | 0.217821782 |

### X-S best labels (1-4), percent

| ID | Predicate | Assigned | Best label | Prec. | Recall | F1 | F0.5 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| X-S1 | "Predicate(at least 4 Validation -> Validation where flags ne flags, ledger_hash ne ledger_hash, ledger_sequence gt ledger_sequence)" > 4 | 187 | flip_flags | 98.40 | 97.87 | 98.13 | 98.29 |
| X-S2 | "Predicate(at least 4 Validation -> Validation where ledger_hash ne ledger_hash, ledger_sequence ne ledger_sequence, signing_time eq signing_time)" > 4 | 103 | close_time_zero | 66.02 | 34.17 | 45.03 | 55.65 |
| X-S3 | "Predicate(at least 2 Proposal -> Validation where peers issubset peers, close_time eq signing_time)" > 5 | 45 | close_time_zero | 53.33 | 12.06 | 19.67 | 31.66 |
| X-S4 | "Predicate(at least 4 Proposal -> Validation where peers isdisjoint peers, close_time eq signing_time, previous_ledger eq ledger_hash)" > 6 | 24 | byzzfuzz_4424 | 79.17 | 9.64 | 17.19 | 32.42 |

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

### X-S best labels (5-8), percent

| ID | Predicate | Assigned | Best label | Prec. | Recall | F1 | F0.5 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| X-S5 | "Predicate(at least 1 Validation -> Validation where peers eq peers, ledger_hash eq ledger_hash, signing_time ne signing_time)" > 5 | 17 | byzzfuzz_4424 | 100.00 | 8.63 | 15.89 | 32.08 |
| X-S6 | "Predicate(at least 2 Validation -> Validation where flags ne flags, ledger_hash ne ledger_hash, signing_time eq signing_time)" > 5 | 15 | close_time_zero | 93.33 | 7.04 | 13.08 | 27.03 |
| X-S7 | "Predicate(at least 4 Proposal -> Proposal where peers issubset peers, previous_ledger ne previous_ledger, propose_seq lt propose_seq)" > 5 | 66 | byzzfuzz_4424 | 74.24 | 24.87 | 37.26 | 53.15 |
| X-S8 | "Predicate(at least 3 Validation -> Validation where flags eq flags, ledger_hash ne ledger_hash, signing_time eq signing_time)" > 6 | 44 | close_time_zero | 50.00 | 11.06 | 18.11 | 29.33 |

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

### X-S best labels (9-12), percent

| ID | Predicate | Assigned | Best label | Prec. | Recall | F1 | F0.5 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| X-S9 | "Predicate(at least 4 Proposal -> Proposal where peers isdisjoint peers, close_time eq close_time, propose_seq lt propose_seq)" > 6 | 26 | close_time_zero | 84.62 | 11.06 | 19.56 | 36.30 |
| X-S10 | "Predicate(at least 1 Validation -> Validation where ledger_hash ne ledger_hash, ledger_sequence lt ledger_sequence, signing_time eq signing_time)" > 5 | 28 | close_time_zero | 85.71 | 12.06 | 21.15 | 38.59 |
| X-S11 | "Predicate(at least 3 Validation -> Validation where ledger_hash eq ledger_hash, ledger_sequence lt ledger_sequence, signing_time ne signing_time)" > 6 | 9 | byzzfuzz_4424 | 100.00 | 4.57 | 8.74 | 19.31 |
| X-S12 | "Predicate(at least 1 Validation -> Validation where ledger_hash eq ledger_hash, ledger_sequence lt ledger_sequence, signing_time ne signing_time)" > 6 | 11 | byzzfuzz_4424 | 100.00 | 5.58 | 10.58 | 22.82 |

### X-S complete category scores (9-12), percent

| ID | Predicate | Assigned | Category | TP | Prec. | Recall | F1 | F0.5 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| X-S9 | "Predicate(at least 4 Proposal -> Proposal where peers isdisjoint peers, close_time eq close_time, propose_seq lt propose_seq)" > 6 | 26 | byzzfuzz_4424 | 4 | 15.38 | 2.03 | 3.59 | 6.64 |
|  |  |  | close_time_zero | 22 | 84.62 | 11.06 | 19.56 | 36.30 |
|  |  |  | flip_flags | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | insufficient_unl_overlap | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| X-S10 | "Predicate(at least 1 Validation -> Validation where ledger_hash ne ledger_hash, ledger_sequence lt ledger_sequence, signing_time eq signing_time)" > 5 | 28 | byzzfuzz_4424 | 2 | 7.14 | 1.02 | 1.78 | 3.24 |
|  |  |  | close_time_zero | 24 | 85.71 | 12.06 | 21.15 | 38.59 |
|  |  |  | flip_flags | 1 | 3.57 | 0.53 | 0.93 | 1.67 |
|  |  |  | insufficient_unl_overlap | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 1 | 3.57 | 20.00 | 6.06 | 4.27 |
| X-S11 | "Predicate(at least 3 Validation -> Validation where ledger_hash eq ledger_hash, ledger_sequence lt ledger_sequence, signing_time ne signing_time)" > 6 | 9 | byzzfuzz_4424 | 9 | 100.00 | 4.57 | 8.74 | 19.31 |
|  |  |  | close_time_zero | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | flip_flags | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | insufficient_unl_overlap | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| X-S12 | "Predicate(at least 1 Validation -> Validation where ledger_hash eq ledger_hash, ledger_sequence lt ledger_sequence, signing_time ne signing_time)" > 6 | 11 | byzzfuzz_4424 | 11 | 100.00 | 5.58 | 10.58 | 22.82 |
|  |  |  | close_time_zero | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | flip_flags | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | insufficient_unl_overlap | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 0 | 0.00 | 0.00 | 0.00 | 0.00 |

### X-S best labels (13-16), percent

| ID | Predicate | Assigned | Best label | Prec. | Recall | F1 | F0.5 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| X-S13 | "Predicate(at least 2 Validation -> Validation where flags eq flags, ledger_sequence gt ledger_sequence, signing_time eq signing_time)" > 0 | 202 | insufficient_unl_overlap | 100.00 | 64.95 | 78.75 | 90.26 |
| X-S14 | "Predicate(at least 2 Proposal -> Validation where peers issubset peers, close_time eq signing_time, previous_ledger eq ledger_hash)" > 1 | 38 | insufficient_unl_overlap | 94.74 | 11.58 | 20.63 | 38.88 |
| X-S15 | "Predicate(at least 3 Validation -> Validation where peers isdisjoint peers, ledger_hash ne ledger_hash, ledger_sequence eq ledger_sequence)" > 0 | 73 | insufficient_unl_overlap | 100.00 | 23.47 | 38.02 | 60.53 |
| X-S16 | "Predicate(at least 4 Proposal -> Proposal where peers issuperset peers, close_time ne close_time, previous_ledger eq previous_ledger)" > 2 | 9 | byzzfuzz_4424 | 100.00 | 4.57 | 8.74 | 19.31 |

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

### X-S best labels (17-18), percent

| ID | Predicate | Assigned | Best label | Prec. | Recall | F1 | F0.5 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| X-S17 | "Predicate(at least 3 Proposal -> Validation where close_time eq signing_time, previous_ledger eq ledger_hash)" > 4 | 3 | rare_or_unknown | 33.33 | 20.00 | 25.00 | 29.41 |
| X-S18 | "Predicate(at least 4 Validation -> Validation where peers eq peers, flags ne flags)" > 6 | 2 | byzzfuzz_4424 | 100.00 | 1.02 | 2.01 | 4.88 |

### X-S complete category scores (17-18), percent

| ID | Predicate | Assigned | Category | TP | Prec. | Recall | F1 | F0.5 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| X-S17 | "Predicate(at least 3 Proposal -> Validation where close_time eq signing_time, previous_ledger eq ledger_hash)" > 4 | 3 | byzzfuzz_4424 | 2 | 66.67 | 1.02 | 2.00 | 4.78 |
|  |  |  | close_time_zero | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | flip_flags | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | insufficient_unl_overlap | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 1 | 33.33 | 20.00 | 25.00 | 29.41 |
| X-S18 | "Predicate(at least 4 Validation -> Validation where peers eq peers, flags ne flags)" > 6 | 2 | byzzfuzz_4424 | 2 | 100.00 | 1.02 | 2.01 | 4.88 |
|  |  |  | close_time_zero | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | flip_flags | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | insufficient_unl_overlap | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
