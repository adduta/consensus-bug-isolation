# PBFT RQ3: event eligibility ablation

Completed full existing PBFT cohort; no new simulations or labels.

Runs: 2800; failures: 420; successes: 2380.

Only candidate endpoint eligibility changes. Both views receive the complete native histories.

## Configurations

| View | Base predicates | Variants | Groups | Assigned | Unassigned |
|---|---:|---:|---:|---:|---:|
| P-N | 14184 | 56736 | 26 | 420 | 0 |
| P-NC | 28792 | 115168 | 19 | 420 | 0 |

## Best assigned group per label

All four scores use the same highest-F1 group; exact ties use earliest rank. Scores are percentages. Unknown cases are excluded from precision only. N/A denotes an undefined score or zero-support label.

| Category | Support | View | Rank | TP / known | Unknown | Precision | Recall | F1 | F0.5 |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| Operation Corruption | 45 | P-N | 4 | 19/19 | 0 | 100.00 | 42.22 | 59.38 | 78.51 |
| Operation Corruption | 45 | P-NC | 2 | 44/59 | 0 | 74.58 | 97.78 | 84.62 | 78.29 |
| Split Brain | 46 | P-N | 4 | 16/19 | 0 | 84.21 | 34.78 | 49.23 | 65.57 |
| Split Brain | 46 | P-NC | 2 | 42/59 | 0 | 71.19 | 91.30 | 80.00 | 74.47 |
| Timeout after View Change | 366 | P-N | 1 | 150/150 | 0 | 100.00 | 40.98 | 58.14 | 77.64 |
| Timeout after View Change | 366 | P-NC | 1 | 150/150 | 0 | 100.00 | 40.98 | 58.14 | 77.64 |
| Agreement Violation in Later View | 8 | P-N | 7 | 3/5 | 0 | 60.00 | 37.50 | 46.15 | 53.57 |
| Agreement Violation in Later View | 8 | P-NC | 12 | 2/2 | 0 | 100.00 | 25.00 | 40.00 | 62.50 |
| Unclassified Failure | 0 | P-N | N/A | 0/0 | 0 | N/A | N/A | N/A | N/A |
| Unclassified Failure | 0 | P-NC | N/A | 0/0 | 0 | N/A | N/A | N/A | N/A |

## Changes in percentage points

| Category | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|
| Operation Corruption | -25.42 | +55.56 | +25.24 | -0.22 |
| Split Brain | -13.02 | +56.52 | +30.77 | +8.89 |
| Timeout after View Change | +0.00 | +0.00 | +0.00 | +0.00 |
| Agreement Violation in Later View | +40.00 | -12.50 | -6.15 | +8.93 |
| Unclassified Failure | N/A | N/A | N/A | N/A |

## Selected predicate families

| View | Family | Selected predicates | Assigned failures |
|---|---|---:|---:|
| P-N | network-network | 26 | 420 |
| P-N | network-local | 0 | 0 |
| P-N | local-network | 0 | 0 |
| P-N | local-local | 0 | 0 |
| P-NC | network-network | 17 | 359 |
| P-NC | network-local | 1 | 59 |
| P-NC | local-network | 1 | 2 |
| P-NC | local-local | 0 | 0 |

## Interpretation limits

- Assigned-group precision excludes successful matches and earlier assignments.
- Labels describe overlapping recorded effects, not independent root causes.
- Small-support results are descriptive; no significance or new-campaign claim is made.
- Witnesses are deterministic examples, not an independently adjudicated sample.
- Send-position reconstruction is inferred receipt and does not prove processing order.
- Greedy selection can change category coverage through earlier assignments.
- No RedisRaft or XRPL study was performed.

Complete group memberships and native scores are in the parent view JSON files; selected event pairs are in ../witnesses.json.

![Per-label F1 and F0.5](scores.svg)
