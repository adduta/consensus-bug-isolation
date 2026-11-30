# PBFT ISOLATION Results — New 4-Class Taxonomy

> **Historical results (status updated 2026-09-06).** These tables predate the predicate-semantics repair and are not current validated PBFT results. The [controlled impact comparison](../docs/predicate-semantics-impact-2026-09-06.md) used 56 runs and the full 39,728-predicate vocabulary: 3 to 6 groups, macro F1 70.0% to 64.4%, with unchanged labels. This small-cohort result does not replace the historical full-corpus figures below. Regenerate comparable full-corpus results before citing current performance; historical baseline comparisons also require re-evaluation on matching cohorts and semantics.

Dataset: `out copy/` — 2800 runs across 14 configs (200 per config), 2380 correct, 420 failures.

Bug classes: **Operation Corruption (OC)**, **View-Change Fault (VCF)**, **Quorum Stall (QS)**, **Split Brain (SB)**.

Iterations: 12 (every failure isolated).

## Iteration summary

| # | Predicate | Tol. | Tarantula | f_true | f_false | s_true | s_false | Removed | Best class | P | R | F1 | F0.5 |
|---|-----------|------|-----------|--------|---------|--------|---------|---------|-----------|---|---|-----|------|
| 1 | `at least 2 ViewChange -> NewView where new_view_no gt new_view_no, pp_seq_set ne pp_seq_set, prep_replica_set issubset prep_replica_set` | >0 | 0.8358 | 92 | 91 | 4 | 1013 | 92 |  | 0.0% | 0.0% | 0.0% | 0.0% |
| 2 | `at least 1 PrePrepare -> ReplicaCommit where view_no eq view_no, seq_no eq seq_no, operation_first ne operation_first` | >0 | 0.7993 | 27 | 64 | 1 | 1016 | 27 |  | 0.0% | 0.0% | 0.0% | 0.0% |
| 3 | `at least 1 ViewChange -> ViewChange where new_view_no ne new_view_no, proof_count gt proof_count, prep_replica_set isdisjoint prep_replica_set` | >0 | 0.7382 | 27 | 37 | 9 | 1008 | 27 |  | 0.0% | 0.0% | 0.0% | 0.0% |
| 4 | `at least 1 ViewChange -> ViewChange where new_view_no gt new_view_no, proof_count ne proof_count, prep_replica_set issuperset prep_replica_set` | >1 | 0.7213 | 8 | 29 | 0 | 1017 | 8 |  | 0.0% | 0.0% | 0.0% | 0.0% |
| 5 | `at least 1 NewView -> NewView where num_vc_proofs eq num_vc_proofs, num_prepared_proofs gt num_prepared_proofs, vc_replica_set eq vc_replica_set` | >2 | 0.5783 | 8 | 21 | 6 | 1011 | 8 |  | 0.0% | 0.0% | 0.0% | 0.0% |
| 6 | `at least 3 Commit -> Commit where view_no eq view_no, seq_no gt seq_no, peers ne peers` | >2 | 0.5343 | 4 | 17 | 2 | 1015 | 4 |  | 0.0% | 0.0% | 0.0% | 0.0% |
| 7 | `at least 1 NewView -> ViewChange where peers eq peers, pp_seq_set ne pp_seq_set, prep_replica_set isdisjoint prep_replica_set` | >3 | 0.3918 | 2 | 15 | 0 | 1017 | 2 |  | 0.0% | 0.0% | 0.0% | 0.0% |
| 8 | `at least 1 NewView -> NewView where num_vc_proofs eq num_vc_proofs, num_prepared_proofs eq num_prepared_proofs, prep_replica_set ne prep_replica_set` | >3 | 0.2453 | 2 | 13 | 6 | 1011 | 2 |  | 0.0% | 0.0% | 0.0% | 0.0% |
| 9 | `at least 1 PrePrepare -> ReplicaCommit where seq_no eq seq_no, operation_first ne operation_first` | >2 | 0.1513 | 2 | 11 | 15 | 1002 | 2 |  | 0.0% | 0.0% | 0.0% | 0.0% |
| 10 | `at least 2 Prepare -> ViewChange where seq_no eq last_seq_no, peers issuperset peers` | >1 | 0.0533 | 5 | 6 | 125 | 892 | 5 |  | 0.0% | 0.0% | 0.0% | 0.0% |
| 11 | `at least 1 PrePrepare -> Commit where view_no eq view_no, seq_no ne seq_no, peers eq peers` | >0 | 0.0087 | 3 | 3 | 290 | 727 | 3 |  | 0.0% | 0.0% | 0.0% | 0.0% |
| 12 | `at least 1 PrePrepare -> ReplicaCommit where view_no eq view_no, seq_no lt seq_no, operation_first ne operation_first` | >2 | 0.0026 | 3 | 0 | 706 | 311 | 3 |  | 0.0% | 0.0% | 0.0% | 0.0% |

## Detailed iteration breakdown

### Iteration 1 — Tarantula 0.8358

**Predicate**: `at least 2 ViewChange -> NewView where new_view_no gt new_view_no, pp_seq_set ne pp_seq_set, prep_replica_set issubset prep_replica_set` > 0

**Aggregation**: f_true=92, f_false=91, s_true=4, s_false=1013

**Pipeline state at iteration start**: 1200 reports, 220416 aggregations, 53435 filtered aggregations, 183 failed reports.

**Removed runs**: 92

<details><summary>Removed run paths</summary>

- `out copy/tests-D1-C2-ss/out157.txt`
- `out copy/tests-D1-C2-ss/out99.txt`
- `out copy/tests-D2-C2-ss/out132.txt`
- `out copy/tests-D1-C1-ss/out90.txt`
- `out copy/tests-D2-C1-ss/out196.txt`
- `out copy/tests-D1-C1-ss/out170.txt`
- `out copy/tests-D1-C1-ss/out15.txt`
- `out copy/tests-D1-C1-ss/out178.txt`
- `out copy/tests-D1-C1-ss/out195.txt`
- `out copy/tests-D2-C1-ss/out52.txt`
- `out copy/tests-D1-C2-ss/out19.txt`
- `out copy/tests-D1-C2-ss/out93.txt`
- `out copy/tests-D2-C1-ss/out19.txt`
- `out copy/tests-D2-C2-ss/out190.txt`
- `out copy/tests-D1-C1-ss/out56.txt`
- `out copy/tests-D2-C1-ss/out37.txt`
- `out copy/tests-D1-C2-ss/out156.txt`
- `out copy/tests-D2-C2-ss/out140.txt`
- `out copy/tests-D1-C2-ss/out123.txt`
- `out copy/tests-D2-C2-ss/out56.txt`
- `out copy/tests-D1-C2-ss/out116.txt`
- `out copy/tests-D1-C2-ss/out149.txt`
- `out copy/tests-D2-C1-ss/out58.txt`
- `out copy/tests-D1-C2-ss/out140.txt`
- `out copy/tests-D1-C2-ss/out36.txt`
- `out copy/tests-D1-C1-ss/out115.txt`
- `out copy/tests-D2-C1-ss/out77.txt`
- `out copy/tests-D1-C2-ss/out56.txt`
- `out copy/tests-D2-C2-ss/out27.txt`
- `out copy/tests-D1-C1-ss/out27.txt`
- `out copy/tests-D1-C2-ss/out11.txt`
- `out copy/tests-D2-C2-ss/out3.txt`
- `out copy/tests-D1-C2-ss/out44.txt`
- `out copy/tests-D2-C1-ss/out110.txt`
- `out copy/tests-D2-C2-ss/out153.txt`
- `out copy/tests-D0-C2-ss/out191.txt`
- `out copy/tests-D2-C1-ss/out175.txt`
- `out copy/tests-D2-C1-ss/out20.txt`
- `out copy/tests-D2-C2-ss/out53.txt`
- `out copy/tests-D2-C2-ss/out77.txt`
- `out copy/tests-D2-C1-ss/out151.txt`
- `out copy/tests-D1-C1-ss/out37.txt`
- `out copy/tests-D2-C1-ss/out162.txt`
- `out copy/tests-D2-C1-ss/out40.txt`
- `out copy/tests-D2-C2-ss/out194.txt`
- `out copy/tests-D2-C1-ss/out191.txt`
- `out copy/tests-D2-C2-ss/out20.txt`
- `out copy/tests-D1-C1-ss/out103.txt`
- `out copy/tests-D1-C2-ss/out60.txt`
- `out copy/tests-D1-C1-ss/out44.txt`
- `out copy/tests-D2-C2-ss/out51.txt`
- `out copy/tests-D2-C1-ss/out137.txt`
- `out copy/tests-D1-C1-ss/out137.txt`
- `out copy/tests-D2-C2-ss/out36.txt`
- `out copy/tests-D2-C1-ss/out6.txt`
- `out copy/tests-D2-C1-ss/out178.txt`
- `out copy/tests-D2-C2-ss/out151.txt`
- `out copy/tests-D1-C2-ss/out73.txt`
- `out copy/tests-D1-C2-ss/out66.txt`
- `out copy/tests-D2-C2-ss/out7.txt`
- `out copy/tests-D1-C2-ss/out94.txt`
- `out copy/tests-D2-C2-ss/out196.txt`
- `out copy/tests-D2-C2-ss/out89.txt`
- `out copy/tests-D2-C1-ss/out51.txt`
- `out copy/tests-D1-C1-ss/out49.txt`
- `out copy/tests-D1-C1-ss/out79.txt`
- `out copy/tests-D2-C2-ss/out178.txt`
- `out copy/tests-D1-C1-ss/out145.txt`
- `out copy/tests-D2-C1-ss/out12.txt`
- `out copy/tests-D2-C2-ss/out79.txt`
- `out copy/tests-D2-C2-ss/out163.txt`
- `out copy/tests-D2-C1-ss/out123.txt`
- `out copy/tests-D2-C2-ss/out19.txt`
- `out copy/tests-D1-C2-ss/out196.txt`
- `out copy/tests-D2-C2-ss/out58.txt`
- `out copy/tests-D2-C1-ss/out174.txt`
- `out copy/tests-D2-C1-ss/out11.txt`
- `out copy/tests-D1-C2-ss/out41.txt`
- `out copy/tests-D2-C2-ss/out45.txt`
- `out copy/tests-D2-C2-ss/out104.txt`
- `out copy/tests-D1-C1-ss/out119.txt`
- `out copy/tests-D1-C1-ss/out7.txt`
- `out copy/tests-D2-C1-ss/out26.txt`
- `out copy/tests-D2-C1-ss/out44.txt`
- `out copy/tests-D2-C2-ss/out60.txt`
- `out copy/tests-D1-C1-ss/out94.txt`
- `out copy/tests-D1-C1-ss/out186.txt`
- `out copy/tests-D2-C2-ss/out129.txt`
- `out copy/tests-D2-C2-ss/out57.txt`
- `out copy/tests-D1-C1-ss/out199.txt`
- `out copy/tests-D2-C2-ss/out186.txt`
- `out copy/tests-D1-C1-ss/out93.txt`

</details>

### Iteration 2 — Tarantula 0.7993

**Predicate**: `at least 1 PrePrepare -> ReplicaCommit where view_no eq view_no, seq_no eq seq_no, operation_first ne operation_first` > 0

**Aggregation**: f_true=27, f_false=64, s_true=1, s_false=1016

**Pipeline state at iteration start**: 1108 reports, 220415 aggregations, 50644 filtered aggregations, 91 failed reports.

**Removed runs**: 27

<details><summary>Removed run paths</summary>

- `out copy/tests-D2-C1-ss/out41.txt`
- `out copy/tests-D0-C2-ss/out148.txt`
- `out copy/tests-D1-C2-ss/out120.txt`
- `out copy/tests-D1-C2-ss/out109.txt`
- `out copy/tests-D0-C2-ss/out95.txt`
- `out copy/tests-D2-C2-ss/out143.txt`
- `out copy/tests-D1-C2-ss/out167.txt`
- `out copy/tests-D2-C2-ss/out100.txt`
- `out copy/tests-D0-C2-ss/out126.txt`
- `out copy/tests-D0-C2-ss/out100.txt`
- `out copy/tests-D1-C2-ss/out43.txt`
- `out copy/tests-D2-C2-ss/out40.txt`
- `out copy/tests-D1-C1-ss/out143.txt`
- `out copy/tests-D1-C2-ss/out7.txt`
- `out copy/tests-D0-C1-ss/out108.txt`
- `out copy/tests-D0-C2-ss/out93.txt`
- `out copy/tests-D2-C1-ss/out100.txt`
- `out copy/tests-D1-C1-ss/out136.txt`
- `out copy/tests-D2-C2-ss/out181.txt`
- `out copy/tests-D0-C1-ss/out143.txt`
- `out copy/tests-D1-C2-ss/out130.txt`
- `out copy/tests-D0-C1-ss/out121.txt`
- `out copy/tests-D1-C1-ss/out109.txt`
- `out copy/tests-D2-C2-ss/out16.txt`
- `out copy/tests-D1-C2-ss/out126.txt`
- `out copy/tests-D0-C2-ss/out91.txt`
- `out copy/tests-D2-C2-ss/out176.txt`

</details>

### Iteration 3 — Tarantula 0.7382

**Predicate**: `at least 1 ViewChange -> ViewChange where new_view_no ne new_view_no, proof_count gt proof_count, prep_replica_set isdisjoint prep_replica_set` > 0

**Aggregation**: f_true=27, f_false=37, s_true=9, s_false=1008

**Pipeline state at iteration start**: 1081 reports, 220414 aggregations, 50433 filtered aggregations, 64 failed reports.

**Removed runs**: 27

<details><summary>Removed run paths</summary>

- `out copy/tests-D2-C2-ss/out11.txt`
- `out copy/tests-D1-C1-ss/out53.txt`
- `out copy/tests-D2-C2-ss/out184.txt`
- `out copy/tests-D2-C1-ss/out179.txt`
- `out copy/tests-D2-C2-ss/out185.txt`
- `out copy/tests-D2-C2-ss/out87.txt`
- `out copy/tests-D1-C2-ss/out145.txt`
- `out copy/tests-D1-C1-ss/out3.txt`
- `out copy/tests-D2-C1-ss/out59.txt`
- `out copy/tests-D2-C2-ss/out141.txt`
- `out copy/tests-D2-C1-ss/out186.txt`
- `out copy/tests-D2-C2-ss/out199.txt`
- `out copy/tests-D1-C1-ss/out174.txt`
- `out copy/tests-D2-C2-ss/out43.txt`
- `out copy/tests-D2-C1-ss/out140.txt`
- `out copy/tests-D2-C2-ss/out197.txt`
- `out copy/tests-D2-C2-ss/out96.txt`
- `out copy/tests-D2-C1-ss/out121.txt`
- `out copy/tests-D2-C1-ss/out129.txt`
- `out copy/tests-D2-C2-ss/out175.txt`
- `out copy/tests-D2-C2-ss/out182.txt`
- `out copy/tests-D1-C2-ss/out146.txt`
- `out copy/tests-D2-C1-ss/out119.txt`
- `out copy/tests-D2-C1-ss/out66.txt`
- `out copy/tests-D2-C2-ss/out95.txt`
- `out copy/tests-D2-C2-ss/out119.txt`
- `out copy/tests-D2-C2-ss/out156.txt`

</details>

### Iteration 4 — Tarantula 0.7213

**Predicate**: `at least 1 ViewChange -> ViewChange where new_view_no gt new_view_no, proof_count ne proof_count, prep_replica_set issuperset prep_replica_set` > 1

**Aggregation**: f_true=8, f_false=29, s_true=0, s_false=1017

**Pipeline state at iteration start**: 1054 reports, 220413 aggregations, 47506 filtered aggregations, 37 failed reports.

**Removed runs**: 8

<details><summary>Removed run paths</summary>

- `out copy/tests-D1-C1-ss/out112.txt`
- `out copy/tests-D1-C2-ss/out170.txt`
- `out copy/tests-D2-C2-ss/out31.txt`
- `out copy/tests-D2-C1-ss/out159.txt`
- `out copy/tests-D2-C1-ss/out99.txt`
- `out copy/tests-D2-C2-ss/out166.txt`
- `out copy/tests-D2-C1-ss/out79.txt`
- `out copy/tests-D2-C2-ss/out137.txt`

</details>

### Iteration 5 — Tarantula 0.5783

**Predicate**: `at least 1 NewView -> NewView where num_vc_proofs eq num_vc_proofs, num_prepared_proofs gt num_prepared_proofs, vc_replica_set eq vc_replica_set` > 2

**Aggregation**: f_true=8, f_false=21, s_true=6, s_false=1011

**Pipeline state at iteration start**: 1046 reports, 220412 aggregations, 46761 filtered aggregations, 29 failed reports.

**Removed runs**: 8

<details><summary>Removed run paths</summary>

- `out copy/tests-D2-C1-ss/out73.txt`
- `out copy/tests-D2-C1-ss/out18.txt`
- `out copy/tests-D2-C1-ss/out9.txt`
- `out copy/tests-D2-C2-ss/out136.txt`
- `out copy/tests-D2-C1-ss/out30.txt`
- `out copy/tests-D1-C1-ss/out85.txt`
- `out copy/tests-D2-C1-ss/out95.txt`
- `out copy/tests-D2-C2-ss/out4.txt`

</details>

### Iteration 6 — Tarantula 0.5343

**Predicate**: `at least 3 Commit -> Commit where view_no eq view_no, seq_no gt seq_no, peers ne peers` > 2

**Aggregation**: f_true=4, f_false=17, s_true=2, s_false=1015

**Pipeline state at iteration start**: 1038 reports, 220411 aggregations, 44543 filtered aggregations, 21 failed reports.

**Removed runs**: 4

<details><summary>Removed run paths</summary>

- `out copy/tests-D2-C2-ss/out41.txt`
- `out copy/tests-D2-C1-ss/out185.txt`
- `out copy/tests-D1-C1-ss/out182.txt`
- `out copy/tests-D2-C1-ss/out153.txt`

</details>

### Iteration 7 — Tarantula 0.3918

**Predicate**: `at least 1 NewView -> ViewChange where peers eq peers, pp_seq_set ne pp_seq_set, prep_replica_set isdisjoint prep_replica_set` > 3

**Aggregation**: f_true=2, f_false=15, s_true=0, s_false=1017

**Pipeline state at iteration start**: 1034 reports, 220410 aggregations, 42092 filtered aggregations, 17 failed reports.

**Removed runs**: 2

<details><summary>Removed run paths</summary>

- `out copy/tests-D2-C1-ss/out33.txt`
- `out copy/tests-D2-C1-ss/out136.txt`

</details>

### Iteration 8 — Tarantula 0.2453

**Predicate**: `at least 1 NewView -> NewView where num_vc_proofs eq num_vc_proofs, num_prepared_proofs eq num_prepared_proofs, prep_replica_set ne prep_replica_set` > 3

**Aggregation**: f_true=2, f_false=13, s_true=6, s_false=1011

**Pipeline state at iteration start**: 1032 reports, 220409 aggregations, 26010 filtered aggregations, 15 failed reports.

**Removed runs**: 2

<details><summary>Removed run paths</summary>

- `out copy/tests-D2-C2-ss/out48.txt`
- `out copy/tests-D2-C2-ss/out52.txt`

</details>

### Iteration 9 — Tarantula 0.1513

**Predicate**: `at least 1 PrePrepare -> ReplicaCommit where seq_no eq seq_no, operation_first ne operation_first` > 2

**Aggregation**: f_true=2, f_false=11, s_true=15, s_false=1002

**Pipeline state at iteration start**: 1030 reports, 220408 aggregations, 8541 filtered aggregations, 13 failed reports.

**Removed runs**: 2

<details><summary>Removed run paths</summary>

- `out copy/tests-D2-C2-ss/out64.txt`
- `out copy/tests-D2-C2-ss/out15.txt`

</details>

### Iteration 10 — Tarantula 0.0533

**Predicate**: `at least 2 Prepare -> ViewChange where seq_no eq last_seq_no, peers issuperset peers` > 1

**Aggregation**: f_true=5, f_false=6, s_true=125, s_false=892

**Pipeline state at iteration start**: 1028 reports, 220407 aggregations, 4876 filtered aggregations, 11 failed reports.

**Removed runs**: 5

<details><summary>Removed run paths</summary>

- `out copy/tests-D1-C1-ss/out151.txt`
- `out copy/tests-D2-C1-ss/out43.txt`
- `out copy/tests-D2-C2-ss/out146.txt`
- `out copy/tests-D2-C2-ss/out102.txt`
- `out copy/tests-D2-C2-ss/out98.txt`

</details>

### Iteration 11 — Tarantula 0.0087

**Predicate**: `at least 1 PrePrepare -> Commit where view_no eq view_no, seq_no ne seq_no, peers eq peers` > 0

**Aggregation**: f_true=3, f_false=3, s_true=290, s_false=727

**Pipeline state at iteration start**: 1023 reports, 220406 aggregations, 11546 filtered aggregations, 6 failed reports.

**Removed runs**: 3

<details><summary>Removed run paths</summary>

- `out copy/tests-D1-C2-ss/out174.txt`
- `out copy/tests-D2-C2-ss/out91.txt`
- `out copy/tests-D2-C2-ss/out71.txt`

</details>

### Iteration 12 — Tarantula 0.0026

**Predicate**: `at least 1 PrePrepare -> ReplicaCommit where view_no eq view_no, seq_no lt seq_no, operation_first ne operation_first` > 2

**Aggregation**: f_true=3, f_false=0, s_true=706, s_false=311

**Pipeline state at iteration start**: 1020 reports, 220405 aggregations, 2077 filtered aggregations, 3 failed reports.

**Removed runs**: 3

<details><summary>Removed run paths</summary>

- `out copy/tests-D0-C1-ss/out95.txt`
- `out copy/tests-D1-C2-ss/out100.txt`
- `out copy/tests-D2-C1-ss/out181.txt`

</details>
