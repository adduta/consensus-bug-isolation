# PBFT observer-context comparison

Both variants use identical native message histories, three comparisons, and ReplicaCommit events.
Best fit uses exact F1; overlapping effect labels are preserved. Assigned-group precision excludes successful matches.
These are in-cohort descriptive results, not verified root-cause labels.

## any_observer_v1

| Round | Predicate | Assigned | Success matches | Best label(s) | Precision | Recall | F1 | F0.5 | Increase | Importance |
|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | `"Predicate(at least 1 Commit -> Commit where seq_no gt seq_no, peers isdisjoint peers)" > 3` | 2 | 0 | Timeout after View Change | 1.000000 | 1.000000 | 1.000000 | 1.000000 | 0.750000000 | 0.857142857 |

Unassigned failures: 0.

## threshold_observers_v1

| Round | Predicate | Assigned | Success matches | Best label(s) | Precision | Recall | F1 | F0.5 | Increase | Importance |
|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | `"Predicate(at least 1 Commit -> Commit where seq_no gt seq_no, peers isdisjoint peers)" > 3` | 2 | 0 | Timeout after View Change | 1.000000 | 1.000000 | 1.000000 | 1.000000 | 0.750000000 | 0.857142857 |

Unassigned failures: 0.

## Best group per category

| Label | Any-observer F1 | Threshold-observer F1 |
|---|---:|---:|
| Operation Corruption | None | None |
| Split Brain | None | None |
| Timeout after View Change | 1.0 | 1.0 |
| Agreement Violation in Later View | None | None |
| Unclassified Failure | None | None |
