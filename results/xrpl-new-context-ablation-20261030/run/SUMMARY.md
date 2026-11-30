# XRPL observed-context ablation

Provisional cohort: 902 failures and 75 successes; one adapter exclusion and seven indexed invalid cases.
Only observation context changes. Truth, trust, catalog, ordering, outcomes and labels stay fixed.
Best fit means highest exact category F1 within each assigned group; label ties are retained.
Category precision uses assigned failures, not successful matches. These are in-cohort scores.

| Round | Actual selected predicate | Assigned | Successful matches | Best label(s) | Precision | Recall | F1 | F0.5 | Increase | Importance |
|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | `"Predicate(at least 2 Proposal -> Validation where peers issubset peers, close_time eq signing_time, previous_ledger eq ledger_hash)" > 1` | 345 | 0 | flip_flags | 0.417391 | 0.765957 | 0.540338 | 0.459184 | 0.076765609 | 0.140933068 |
| 2 | `"Predicate(at least 4 Validation -> Validation where ledger_hash ne ledger_hash, ledger_sequence ne ledger_sequence, signing_time eq signing_time)" > 0` | 182 | 0 | close_time_zero | 0.467033 | 0.427136 | 0.446194 | 0.458468 | 0.118670886 | 0.207434269 |
| 3 | `"Predicate(at least 2 Validation -> Validation where flags eq flags, ledger_sequence gt ledger_sequence, signing_time eq signing_time)" > 0` | 87 | 0 | insufficient_unl_overlap | 0.862069 | 0.241158 | 0.376884 | 0.569044 | 0.166666667 | 0.272957458 |
| 4 | `"Predicate(at least 2 Validation -> Validation where flags ne flags, ledger_sequence gt ledger_sequence, signing_time ne signing_time)" > 0` | 42 | 0 | flip_flags | 0.571429 | 0.127660 | 0.208696 | 0.337079 | 0.206611570 | 0.314707644 |
| 5 | `"Predicate(at least 1 Validation -> Validation where peers eq peers, ledger_hash eq ledger_hash, signing_time ne signing_time)" > 0` | 27 | 0 | byzzfuzz_4424 | 0.666667 | 0.091371 | 0.160714 | 0.295082 | 0.233644860 | 0.336112447 |
| 6 | `"Predicate(at least 4 Proposal -> Proposal where peers issubset peers, previous_ledger ne previous_ledger, propose_seq lt propose_seq)" > 3` | 79 | 2 | byzzfuzz_4424 | 0.759494 | 0.304569 | 0.434783 | 0.584795 | 0.230410683 | 0.358845478 |
| 7 | `"Predicate(at least 2 Validation -> Validation where ledger_hash ne ledger_hash, ledger_sequence eq ledger_sequence, signing_time eq signing_time)" > 1` | 60 | 3 | insufficient_unl_overlap | 0.616667 | 0.118971 | 0.199461 | 0.335753 | 0.301218162 | 0.441813552 |
| 8 | `"Predicate(at least 1 Validation -> Validation where ledger_hash ne ledger_hash, ledger_sequence ne ledger_sequence, signing_time eq signing_time)" > 0` | 47 | 6 | close_time_zero | 0.595745 | 0.140704 | 0.227642 | 0.361757 | 0.370663421 | 0.521375013 |
| 9 | `"Predicate(at least 4 Proposal -> Validation where close_time eq signing_time, previous_ledger eq ledger_hash)" > 4` | 13 | 5 | byzzfuzz_4424 | 1.000000 | 0.065990 | 0.123810 | 0.261044 | 0.416666667 | 0.531464314 |
| 10 | `"Predicate(at least 4 Proposal -> Proposal where peers issuperset peers, close_time ne close_time, previous_ledger eq previous_ledger)" > 0` | 10 | 8 | byzzfuzz_4424 | 0.800000 | 0.040609 | 0.077295 | 0.168776 | 0.345029240 | 0.476265876 |
| 11 | `"Predicate(at least 1 Validation -> Validation where ledger_hash eq ledger_hash, ledger_sequence ne ledger_sequence, signing_time ne signing_time)" > 6` | 6 | 7 | byzzfuzz_4424 | 1.000000 | 0.030457 | 0.059113 | 0.135747 | 0.304675716 | 0.437897830 |
| 12 | `"Predicate(at least 2 Proposal -> Validation where peers issuperset peers, close_time eq signing_time, previous_ledger eq ledger_hash)" > 0` | 2 | 3 | rare_or_unknown | 0.500000 | 0.200000 | 0.285714 | 0.384615 | 0.349367089 | 0.411326379 |
| 13 | `"Predicate(at least 1 Proposal -> Proposal where peers isdisjoint peers, close_time eq close_time, transaction_hash eq transaction_hash)" > 1` | 2 | 19 | byzzfuzz_4424 | 0.500000 | 0.005076 | 0.010050 | 0.024390 | 0.069264069 | 0.129554656 |

## Best group per category

| Category | Old round | Old F1 | New round | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|
| byzzfuzz_4424 | 7 | 0.372624 | 6 | 0.759494 | 0.304569 | 0.434783 | 0.584795 |
| close_time_zero | 2 | 0.450331 | 2 | 0.467033 | 0.427136 | 0.446194 | 0.458468 |
| flip_flags | 1 | 0.981333 | 1 | 0.417391 | 0.765957 | 0.540338 | 0.459184 |
| insufficient_unl_overlap | 13 | 0.787524 | 3 | 0.862069 | 0.241158 | 0.376884 | 0.569044 |
| random_ledger_hash | 3 | 0.085106 | 1 | 0.005797 | 1.000000 | 0.011527 | 0.007236 |
| rare_or_unknown | 17 | 0.250000 | 12 | 0.500000 | 0.200000 | 0.285714 | 0.384615 |

Unassigned failures: 0. Unique successful matches: 27/75.

## Label provenance

- byzzfuzz_4424: ga_recorded_violation_pool_merge (184).
- byzzfuzz_4424: isolated_configuration (13).
- close_time_zero: ga_recorded_violation_pool_merge (164).
- close_time_zero: isolated_configuration (35).
- flip_flags: mutation_presence_no_rand_hash (188).
- insufficient_unl_overlap: ga_recorded_violation_unclassified (309).
- insufficient_unl_overlap: isolated_configuration (2).
- random_ledger_hash: isolated_configuration (2).
- rare_or_unknown: ga_recorded_violation_backup_merge (5).
