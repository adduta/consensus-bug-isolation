# PBFT PRED versus corrected ISOLATION

Same 2800 runs, 420 failures and frozen diagnosis labels. Partition metrics score 416 single-label failures. Four multi-label failures remain in selection.

| Method | Groups | Precision | Recall | F1 | F0.5 | Same-label pair fragmentation |
|---|---:|---:|---:|---:|---:|---:|
| ISOLATION | 30 | 90.92% | 22.63% | 36.24% | 56.70% | 77.32% |
| PRED | 7 | 80.97% | 58.32% | 67.80% | 75.14% | 39.06% |

PRED uses the existing site-observed policy and excludes PropertyChecker oracle locations. Selection uses native Increase and Importance with deterministic lexical ties. No labels guide selection. Independent per-execution set-intersection metrics reproduce the contingency-table calculation.

## Selected PRED predicates

| Group | Predicate | Importance | Assigned failures | Diagnosis counts |
|---|---|---:|---:|---|
| 1 | `BRANCH DefaultReplica.java:621 is false` | 0.547349 | 292 | {'Quorum Stall': 267, 'View-Change Fault': 18, 'Operation Corruption': 7, 'Split Brain': 1} |
| 2 | `BRANCH DefaultReplica.java:319 is true` | 0.160605 | 27 | {'Quorum Stall': 22, 'Operation Corruption': 5, 'Split Brain': 1} |
| 3 | `BRANCH DefaultReplica.java:292 is true` | 0.087864 | 44 | {'Split Brain': 3, 'Operation Corruption': 4, 'Quorum Stall': 37, 'View-Change Fault': 2} |
| 4 | `BRANCH DefaultReplica.java:173 is true` | 0.015879 | 32 | {'Quorum Stall': 16, 'Operation Corruption': 16} |
| 5 | `WHILE DefaultReplica.java:648 is false` | 0.022440 | 2 | {'View-Change Fault': 1, 'Quorum Stall': 1} |
| 6 | `BRANCH DefaultReplica.java:526 is true` | 0.000532 | 20 | {'Operation Corruption': 20} |
| 7 | `BRANCH DefaultReplica.java:244 is true` | 0.002898 | 3 | {'Quorum Stall': 2, 'View-Change Fault': 1} |

This comparison measures agreement with heuristic diagnosis labels on the mining corpus. It does not establish held-out generalization or validated root-cause identification. PRED observes instrumented branch outcomes, whereas ISOLATION observes message and local-event histories. Their information sources differ.
