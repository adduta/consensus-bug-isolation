# PBFT RQ3: event eligibility ablation

**Smoke cohort only. Do not use as the full thesis evaluation.**

Runs: 28; failures: 5; successes: 23.

Only candidate endpoint eligibility changes. Both views receive the complete native histories.

## Configurations

| View | Base predicates | Variants | Groups | Assigned | Unassigned |
|---|---:|---:|---:|---:|---:|
| P-N | 14184 | 56736 | 2 | 5 | 0 |
| P-NC | 28792 | 115168 | 2 | 5 | 0 |

## Best assigned group per label

All four scores use the same highest-F1 group; exact ties use earliest rank. Scores are percentages. Unknown cases are excluded from precision only. N/A denotes an undefined score or zero-support label.

| Category | Support | View | Rank | TP / known | Unknown | Precision | Recall | F1 | F0.5 |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| Operation Corruption | 0 | P-N | N/A | 0/0 | 0 | N/A | N/A | N/A | N/A |
| Operation Corruption | 0 | P-NC | N/A | 0/0 | 0 | N/A | N/A | N/A | N/A |
| Split Brain | 0 | P-N | N/A | 0/0 | 0 | N/A | N/A | N/A | N/A |
| Split Brain | 0 | P-NC | N/A | 0/0 | 0 | N/A | N/A | N/A | N/A |
| Timeout after View Change | 5 | P-N | 1 | 4/4 | 0 | 100.00 | 80.00 | 88.89 | 95.24 |
| Timeout after View Change | 5 | P-NC | 1 | 4/4 | 0 | 100.00 | 80.00 | 88.89 | 95.24 |
| Agreement Violation in Later View | 0 | P-N | N/A | 0/0 | 0 | N/A | N/A | N/A | N/A |
| Agreement Violation in Later View | 0 | P-NC | N/A | 0/0 | 0 | N/A | N/A | N/A | N/A |
| Unclassified Failure | 0 | P-N | N/A | 0/0 | 0 | N/A | N/A | N/A | N/A |
| Unclassified Failure | 0 | P-NC | N/A | 0/0 | 0 | N/A | N/A | N/A | N/A |

## Changes in percentage points

| Category | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|
| Operation Corruption | N/A | N/A | N/A | N/A |
| Split Brain | N/A | N/A | N/A | N/A |
| Timeout after View Change | +0.00 | +0.00 | +0.00 | +0.00 |
| Agreement Violation in Later View | N/A | N/A | N/A | N/A |
| Unclassified Failure | N/A | N/A | N/A | N/A |

## Selected predicate families

| View | Family | Selected predicates | Assigned failures |
|---|---|---:|---:|
| P-N | network-network | 2 | 5 |
| P-N | network-local | 0 | 0 |
| P-N | local-network | 0 | 0 |
| P-N | local-local | 0 | 0 |
| P-NC | network-network | 2 | 5 |
| P-NC | network-local | 0 | 0 |
| P-NC | local-network | 0 | 0 |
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
