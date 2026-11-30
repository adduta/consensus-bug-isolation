# Provisional xrpl_new ISOLATION results

977 cases: 902 failed, 75 successful. One user-approved unmapped-author exclusion and seven
indexed invalid cases remain separate. All 985 available recordings are accounted for.
This is not the complete 978-candidate evaluation. No category label was changed.

18 predicates assign all 902 failures; zero unassigned. 24/75 successful cases match at least
one selected predicate. Unknown category-label status among included failures: zero.

Category metrics below score greedy assigned failure groups; successful matches are reported
separately. Best groups maximize exact unrounded F1, breaking ties by earliest round.

| Category | Support | Round | TP / assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|
| byzzfuzz_4424 | 197 | 7 | 49 / 66 | 0.742424 | 0.248731 | 0.372624 | 0.531453 |
| close_time_zero | 199 | 2 | 68 / 103 | 0.660194 | 0.341709 | 0.450331 | 0.556465 |
| flip_flags | 188 | 1 | 184 / 187 | 0.983957 | 0.978723 | 0.981333 | 0.982906 |
| insufficient_unl_overlap | 311 | 13 | 202 / 202 | 1.000000 | 0.649518 | 0.787524 | 0.902592 |
| random_ledger_hash | 2 | 3 | 2 / 45 | 0.044444 | 1.000000 | 0.085106 | 0.054945 |
| rare_or_unknown | 5 | 17 | 1 / 3 | 0.333333 | 0.200000 | 0.250000 | 0.294118 |

## All selected predicates

`at least k` is distinct-author support for the left message. The trailing `> n` is
observer-node support within an eligible recorded UNL group. Comparisons are left-to-right.
Peer sets contain decoded eligible authors, not transport forwarders.

| Round | Actual selected predicate | Assigned failures | Successful matches | Increase | Importance |
|---:|---|---:|---:|---:|---:|
| 1 | `"Predicate(at least 4 Validation -> Validation where flags ne flags, ledger_hash ne ledger_hash, ledger_sequence gt ledger_sequence)" > 4` | 187 | 0 | 0.078125000 | 0.141835946 |
| 2 | `"Predicate(at least 4 Validation -> Validation where ledger_hash ne ledger_hash, ledger_sequence ne ledger_sequence, signing_time eq signing_time)" > 4` | 103 | 0 | 0.097024580 | 0.170579799 |
| 3 | `"Predicate(at least 2 Proposal -> Validation where peers issubset peers, close_time eq signing_time)" > 5` | 45 | 0 | 0.125000000 | 0.206490869 |
| 4 | `"Predicate(at least 4 Proposal -> Validation where peers isdisjoint peers, close_time eq signing_time, previous_ledger eq ledger_hash)" > 6` | 24 | 0 | 0.143812709 | 0.223500321 |
| 5 | `"Predicate(at least 1 Validation -> Validation where peers eq peers, ledger_hash eq ledger_hash, signing_time ne signing_time)" > 5` | 17 | 0 | 0.156363636 | 0.232073696 |
| 6 | `"Predicate(at least 2 Validation -> Validation where flags ne flags, ledger_hash ne ledger_hash, signing_time eq signing_time)" > 5` | 15 | 0 | 0.166666667 | 0.240570136 |
| 7 | `"Predicate(at least 4 Proposal -> Proposal where peers issubset peers, previous_ledger ne previous_ledger, propose_seq lt propose_seq)" > 5` | 66 | 2 | 0.147542968 | 0.241949055 |
| 8 | `"Predicate(at least 3 Validation -> Validation where flags eq flags, ledger_hash ne ledger_hash, signing_time eq signing_time)" > 6` | 44 | 2 | 0.199459592 | 0.301886434 |
| 9 | `"Predicate(at least 4 Proposal -> Proposal where peers isdisjoint peers, close_time eq close_time, propose_seq lt propose_seq)" > 6` | 26 | 2 | 0.251879699 | 0.344242261 |
| 10 | `"Predicate(at least 1 Validation -> Validation where ledger_hash ne ledger_hash, ledger_sequence lt ledger_sequence, signing_time eq signing_time)" > 5` | 28 | 5 | 0.250354007 | 0.346438883 |
| 11 | `"Predicate(at least 3 Validation -> Validation where ledger_hash eq ledger_hash, ledger_sequence lt ledger_sequence, signing_time ne signing_time)" > 6` | 9 | 1 | 0.444303797 | 0.407095290 |
| 12 | `"Predicate(at least 1 Validation -> Validation where ledger_hash eq ledger_hash, ledger_sequence lt ledger_sequence, signing_time ne signing_time)" > 6` | 11 | 6 | 0.261344538 | 0.319756202 |
| 13 | `"Predicate(at least 2 Validation -> Validation where flags eq flags, ledger_sequence gt ledger_sequence, signing_time eq signing_time)" > 0` | 202 | 0 | 0.186567164 | 0.310041765 |
| 14 | `"Predicate(at least 2 Proposal -> Validation where peers issubset peers, close_time eq signing_time, previous_ledger eq ledger_hash)" > 1` | 38 | 0 | 0.375000000 | 0.500750287 |
| 15 | `"Predicate(at least 3 Validation -> Validation where peers isdisjoint peers, ledger_hash ne ledger_hash, ledger_sequence eq ledger_sequence)" > 0` | 73 | 6 | 0.387013596 | 0.551757426 |
| 16 | `"Predicate(at least 4 Proposal -> Proposal where peers issuperset peers, close_time ne close_time, previous_ledger eq previous_ledger)" > 2` | 9 | 6 | 0.442696629 | 0.578039694 |
| 17 | `"Predicate(at least 3 Proposal -> Validation where close_time eq signing_time, previous_ledger eq ledger_hash)" > 4` | 3 | 6 | 0.270833333 | 0.387801230 |
| 18 | `"Predicate(at least 4 Validation -> Validation where peers eq peers, flags ne flags)" > 6` | 2 | 10 | 0.122222222 | 0.217821782 |

## Supplied label provenance

| Category | Label source | Cases |
|---|---|---:|
| byzzfuzz_4424 | ga_recorded_violation_pool_merge | 184 |
| byzzfuzz_4424 | isolated_configuration | 13 |
| close_time_zero | ga_recorded_violation_pool_merge | 164 |
| close_time_zero | isolated_configuration | 35 |
| flip_flags | mutation_presence_no_rand_hash | 188 |
| insufficient_unl_overlap | ga_recorded_violation_unclassified | 309 |
| insufficient_unl_overlap | isolated_configuration | 2 |
| random_ledger_hash | isolated_configuration | 2 |
| rare_or_unknown | ga_recorded_violation_backup_merge | 5 |

## Verification and resources

Exit code 0. Saved-state selection/metrics replay, ordinary-set selection comparison and literal
witness verification passed. Independent score audit checked all 108 category/group rows and
exact-F1 representative choices. States and analysis code match the original retained evidence.

Original trace attempt: 5297.666 seconds (88.29 minutes), 3,286,388,131 retained bytes;
parent peak 1,454,784,512 bytes and process-peak sum upper bound 3,052,617,728 bytes.
Finalization: 1101.472 seconds (18.36 minutes), peak working set 3,780,194,304 bytes,
retained output 1,616,250,680 bytes at resource-receipt time; temporary staging 0 bytes.

## Interpretation and limitations

flip_flags has strong separation; its representative predicate combines a flag difference
with different ledger hashes and a decreasing ledger sequence. This is an effect hint.
insufficient_unl_overlap has a pure representative group but incomplete category recall.
close_time_zero and byzzfuzz_4424 are mixed and fragmented across groups. The two
random_ledger_hash failures share a group with 43 other failures, so recall 1 does not
indicate good separation. rare_or_unknown has only five included failures and a deferred sixth.
These are in-cohort descriptive scores, not held-out generalization estimates.
Predicates do not prove root causes, signature validity or actual receiver-processing order.

Full case/configuration names and memberships remain in run/REPORT.md and run/selection.json.
All 108 scores are also rendered in CATEGORY-SCORES.md; full precision is retained in run/metrics.json.
