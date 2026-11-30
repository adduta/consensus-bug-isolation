# PBFT observer-context comparison

Both variants use identical native message histories, three comparisons, and ReplicaCommit events.
Best fit uses exact F1; overlapping effect labels are preserved. Assigned-group precision excludes successful matches.
These are in-cohort descriptive results, not verified root-cause labels.

## any_observer_v1

| Round | Predicate | Assigned | Success matches | Best label(s) | Precision | Recall | F1 | F0.5 | Increase | Importance |
|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | `"Predicate(at least 1 PrePrepare -> Commit where view_no gt view_no, seq_no gt seq_no, peers issubset peers)" > 2` | 150 | 3 | Timeout after View Change | 1.000000 | 0.409836 | 0.581395 | 0.776398 | 0.830392157 | 0.829966059 |
| 2 | `"Predicate(at least 1 PrePrepare -> ReplicaCommit where view_no eq view_no, seq_no eq seq_no, operation_first ne operation_second)" > 0` | 59 | 3 | Operation Corruption | 0.745763 | 0.977778 | 0.846154 | 0.782918 | 0.849726111 | 0.784362715 |
| 3 | `"Predicate(at least 1 ViewChange -> NewView where new_view_no gt new_view_no, peers isdisjoint peers)" > 2` | 62 | 5 | Timeout after View Change | 1.000000 | 0.169399 | 0.289720 | 0.504886 | 0.757582241 | 0.764310408 |
| 4 | `"Predicate(at least 1 PrePrepare -> PrePrepare where seq_no eq seq_no)" > 3` | 47 | 18 | Timeout after View Change | 0.978723 | 0.125683 | 0.222760 | 0.415162 | 0.664532619 | 0.713141247 |
| 5 | `"Predicate(at least 1 ViewChange -> ViewChange where new_view_no gt new_view_no, last_seq_no eq last_seq_no, peers eq peers)" > 2` | 15 | 6 | Agreement Violation in Later View | 0.066667 | 0.125000 | 0.086957 | 0.073529 | 0.630649351 | 0.607251550 |
| 6 | `"Predicate(at least 1 PrePrepare -> NewView where peers eq peers)" > 3` | 35 | 35 | Timeout after View Change | 1.000000 | 0.095628 | 0.174564 | 0.345850 | 0.430254477 | 0.558609930 |
| 7 | `"Predicate(at least 3 Commit -> Commit where view_no eq view_no, seq_no gt seq_no, peers ne peers)" > 2` | 6 | 8 | Timeout after View Change | 1.000000 | 0.016393 | 0.032258 | 0.076923 | 0.408689872 | 0.429915754 |
| 8 | `"Predicate(at least 2 Prepare -> Commit where view_no eq view_no, seq_no gt seq_no, peers isdisjoint peers)" > 2` | 7 | 13 | Timeout after View Change | 1.000000 | 0.019126 | 0.037534 | 0.088832 | 0.331038747 | 0.400936034 |
| 9 | `"Predicate(at least 1 NewView -> NewView where new_view_no eq new_view_no, num_vc_proofs gt num_vc_proofs, num_prepared_proofs gt num_prepared_proofs)" > 3` | 4 | 5 | Timeout after View Change | 1.000000 | 0.010929 | 0.021622 | 0.052356 | 0.418470418 | 0.397428141 |
| 10 | `"Predicate(at least 1 ViewChange -> ViewChange where last_seq_no lt last_seq_no)" > 0` | 2 | 0 | Timeout after View Change | 1.000000 | 0.005464 | 0.010870 | 0.026738 | 0.975798645 | 0.324987407 |
| 11 | `"Predicate(at least 2 Prepare -> Commit where view_no gt view_no, seq_no lt seq_no, peers isdisjoint peers)" > 0` | 9 | 31 | Timeout after View Change | 1.000000 | 0.024590 | 0.048000 | 0.111940 | 0.211324078 | 0.316285662 |
| 12 | `"Predicate(at least 1 ReplicaCommit -> PrePrepare where seq_no eq seq_no, operation_first ne operation_first)" > 1` | 2 | 6 | Agreement Violation in Later View | 1.000000 | 0.250000 | 0.400000 | 0.625000 | 0.240416667 | 0.228717601 |
| 13 | `"Predicate(at least 2 ViewChange -> Prepare where last_seq_no lt seq_no, peers isdisjoint peers)" > 3` | 2 | 7 | Timeout after View Change | 1.000000 | 0.005464 | 0.010870 | 0.026738 | 0.204814098 | 0.214089027 |
| 14 | `"Predicate(at least 2 Commit -> NewView where peers isdisjoint peers)" > 3` | 4 | 33 | Timeout after View Change | 1.000000 | 0.010929 | 0.021622 | 0.052356 | 0.099969756 | 0.164419743 |
| 15 | `"Predicate(at least 1 ViewChange -> ViewChange where new_view_no gt new_view_no, last_seq_no eq last_seq_no, peers isdisjoint peers)" > 2` | 2 | 37 | Timeout after View Change | 1.000000 | 0.005464 | 0.010870 | 0.026738 | 0.045364892 | 0.076794658 |
| 16 | `"Predicate(at least 2 Prepare -> Commit where view_no gt view_no, seq_no eq seq_no, peers issuperset peers)" > 0` | 2 | 67 | Timeout after View Change | 1.000000 | 0.005464 | 0.010870 | 0.026738 | 0.023137554 | 0.042528638 |
| 17 | `"Predicate(at least 3 Prepare -> Commit where view_no eq view_no, seq_no gt seq_no, peers ne peers)" > 1` | 2 | 75 | Operation Corruption | 0.500000 | 0.022222 | 0.042553 | 0.094340 | 0.020929890 | 0.038938139 |
| 18 | `"Predicate(at least 1 PrePrepare -> Commit where view_no eq view_no, seq_no lt seq_no, peers eq peers)" > 0` | 9 | 443 | Timeout after View Change | 1.000000 | 0.024590 | 0.048000 | 0.111940 | 0.015727404 | 0.030944790 |
| 19 | `"Predicate(at least 1 Commit -> Commit where )" > 3` | 1 | 2375 | Timeout after View Change | 1.000000 | 0.002732 | 0.005450 | 0.013514 | 0.000000884 | 0.000000000 |

Unassigned failures: 0.

## threshold_observers_v1

| Round | Predicate | Assigned | Success matches | Best label(s) | Precision | Recall | F1 | F0.5 | Increase | Importance |
|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | `"Predicate(at least 1 PrePrepare -> Commit where view_no gt view_no, seq_no gt seq_no, peers issubset peers)" > 2` | 150 | 3 | Timeout after View Change | 1.000000 | 0.409836 | 0.581395 | 0.776398 | 0.830392157 | 0.829966059 |
| 2 | `"Predicate(at least 1 PrePrepare -> ReplicaCommit where view_no eq view_no, seq_no eq seq_no, operation_first ne operation_second)" > 0` | 59 | 3 | Operation Corruption | 0.745763 | 0.977778 | 0.846154 | 0.782918 | 0.849726111 | 0.784362715 |
| 3 | `"Predicate(at least 1 ViewChange -> NewView where new_view_no gt new_view_no, peers isdisjoint peers)" > 2` | 62 | 5 | Timeout after View Change | 1.000000 | 0.169399 | 0.289720 | 0.504886 | 0.758284527 | 0.764667652 |
| 4 | `"Predicate(at least 1 PrePrepare -> PrePrepare where seq_no eq seq_no, operation_first eq operation_first)" > 2` | 46 | 19 | Timeout after View Change | 0.978261 | 0.122951 | 0.218447 | 0.409091 | 0.649061721 | 0.702330410 |
| 5 | `"Predicate(at least 1 ReplicaCommit -> Commit where view_no lt view_no, seq_no gt seq_no)" > 3` | 11 | 3 | Agreement Violation in Later View | 0.090909 | 0.125000 | 0.105263 | 0.096154 | 0.747269361 | 0.611426774 |
| 6 | `"Predicate(at least 1 ViewChange -> ViewChange where new_view_no gt new_view_no, last_seq_no eq last_seq_no, peers eq peers)" > 2` | 13 | 6 | Timeout after View Change | 1.000000 | 0.035519 | 0.068602 | 0.155502 | 0.610681115 | 0.588160704 |
| 7 | `"Predicate(at least 3 Commit -> Commit where view_no eq view_no, seq_no gt seq_no, peers ne peers)" > 2` | 10 | 8 | Timeout after View Change | 1.000000 | 0.027322 | 0.053191 | 0.123153 | 0.522418924 | 0.524686540 |
| 8 | `"Predicate(at least 2 Prepare -> Commit where view_no gt view_no, seq_no lt seq_no, peers isdisjoint peers)" > 0` | 19 | 31 | Timeout after View Change | 1.000000 | 0.051913 | 0.098701 | 0.214932 | 0.351825235 | 0.467254633 |
| 9 | `"Predicate(at least 1 NewView -> NewView where new_view_no eq new_view_no, num_vc_proofs eq num_vc_proofs, num_prepared_proofs gt num_prepared_proofs)" > 3` | 4 | 1 | Timeout after View Change | 1.000000 | 0.010929 | 0.021622 | 0.052356 | 0.719315403 | 0.474818157 |
| 10 | `"Predicate(at least 1 PrePrepare -> Commit where view_no lt view_no, seq_no eq seq_no, peers eq peers)" > 3` | 15 | 36 | Timeout after View Change | 1.000000 | 0.040984 | 0.078740 | 0.176056 | 0.259709045 | 0.379920247 |
| 11 | `"Predicate(at least 1 ViewChange -> ViewChange where last_seq_no lt last_seq_no)" > 1` | 2 | 0 | Timeout after View Change | 1.000000 | 0.005464 | 0.010870 | 0.026738 | 0.981499513 | 0.334837562 |
| 12 | `"Predicate(at least 3 Prepare -> Prepare where seq_no gt seq_no, peers eq peers)" > 2` | 2 | 0 | Timeout after View Change | 1.000000 | 0.005464 | 0.010870 | 0.026738 | 0.960714286 | 0.339047804 |
| 13 | `"Predicate(at least 1 ReplicaCommit -> PrePrepare where seq_no eq seq_no, operation_first ne operation_first)" > 1` | 2 | 6 | Agreement Violation in Later View | 1.000000 | 0.250000 | 0.400000 | 0.625000 | 0.239535370 | 0.223973288 |
| 14 | `"Predicate(at least 2 ViewChange -> Prepare where last_seq_no lt seq_no, peers isdisjoint peers)" > 3` | 2 | 7 | Timeout after View Change | 1.000000 | 0.005464 | 0.010870 | 0.026738 | 0.198600175 | 0.206630814 |
| 15 | `"Predicate(at least 1 PrePrepare -> Commit where view_no gt view_no, seq_no gt seq_no)" > 0` | 3 | 26 | Timeout after View Change | 1.000000 | 0.008197 | 0.016260 | 0.039683 | 0.093876907 | 0.148079079 |
| 16 | `"Predicate(at least 3 Prepare -> Commit where view_no eq view_no, seq_no gt seq_no, peers ne peers)" > 1` | 6 | 75 | Operation Corruption | 0.166667 | 0.022222 | 0.039216 | 0.072464 | 0.065368960 | 0.117856910 |
| 17 | `"Predicate(at least 1 Commit -> Commit where view_no eq view_no, seq_no gt seq_no, peers isdisjoint peers)" > 1` | 2 | 45 | Timeout after View Change | 1.000000 | 0.005464 | 0.010870 | 0.026738 | 0.036705238 | 0.064409287 |
| 18 | `"Predicate(at least 2 Prepare -> Commit where view_no gt view_no, seq_no eq seq_no, peers issuperset peers)" > 0` | 2 | 67 | Timeout after View Change | 1.000000 | 0.005464 | 0.010870 | 0.026738 | 0.023968785 | 0.044144368 |
| 19 | `"Predicate(at least 1 PrePrepare -> Commit where view_no eq view_no, seq_no lt seq_no, peers eq peers)" > 0` | 9 | 443 | Timeout after View Change | 1.000000 | 0.024590 | 0.048000 | 0.111940 | 0.015727404 | 0.030944790 |
| 20 | `"Predicate(at least 1 Commit -> Commit where peers eq peers)" > 0` | 1 | 2304 | Timeout after View Change | 1.000000 | 0.002732 | 0.005450 | 0.013514 | 0.000013848 | 0.000000000 |

Unassigned failures: 0.

## Best group per category

| Label | Any-observer F1 | Threshold-observer F1 |
|---|---:|---:|
| Operation Corruption | 0.8461538461538461 | 0.8461538461538461 |
| Split Brain | 0.8 | 0.8 |
| Timeout after View Change | 0.5813953488372093 | 0.5813953488372093 |
| Agreement Violation in Later View | 0.4 | 0.4 |
| Unclassified Failure | None | None |
