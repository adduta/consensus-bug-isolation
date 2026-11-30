# PBFT with separate client observations

All 2,800 runs, 420 failures and the frozen diagnosis labels are unchanged. Partition metrics score 416 single-label failures. Four overlapping diagnoses remain in selection.

| Method | Groups | Precision | Recall | F1 | F0.5 | Fragmentation |
|---|---:|---:|---:|---:|---:|---:|
| Replica observations | 30 | 90.92% | 22.63% | 36.24% | 56.70% | 77.32% |
| Replica and client observations | 26 | 88.56% | 22.80% | 36.26% | 56.16% | 77.33% |
| PRED | 7 | 80.97% | 58.32% | 67.80% | 75.14% | 39.06% |

Precision and recall are B-cubed partition metrics. Fragmentation is the fraction of same-diagnosis pairs separated into different groups.

## Selected client predicates

| Selection | Predicate | Native importance | Assigned failures | Diagnoses |
|---|---|---:|---:|---|
| 14 | `client "Predicate(at least 2 Reply -> Reply where seq_no eq seq_no, result ne result)" > 0` | 0.359994 | 18 | {'Operation Corruption': 15, 'Quorum Stall': 3, 'Split Brain': 1} |
| 21 | `client "Predicate(at least 1 Reply -> Reply where seq_no eq seq_no, result ne result)" > 0` | 0.170233 | 15 | {'Operation Corruption': 11, 'Quorum Stall': 4} |

## Semantics and verification

- Each client has its own received-message history. Predicates never pair events across observers.
- Client results are combined with OR after local evaluation. Their observed context is separate from replicas.
- Clients do not contribute to replica tolerance. Sender thresholds within a client history still count distinct sending replicas.
- Dropped and omitted replies are excluded. Mutated replies use the delivered body. Client callbacks are checked until the next send, including callbacks beyond 24 lines.
- Missing client identity fails explicitly during mining rather than combining unknown clients.
- The three-comparison grammar, native ranking, greedy removal, replica observations, outcomes and diagnosis labels are unchanged.
- Reply records before delivery filtering: 33693. Retained: 33611. Excluded: 82.
- All 2,800 raw hashes and replica histories were verified before reusing replica masks. Removing the client columns exactly reproduces all 30 earlier selections, scores and assignments.
- Independent calculations reproduce B-cubed metrics. Every failure assigned by a client predicate has a literal local-history witness saved in client-witnesses.json.

## Limitations

These are in-sample grouping results against heuristic diagnoses. A conflicting reply is an externally visible disagreement, not by itself proof of the upstream cause. Receipt order is reconstructed from send records and delivery callbacks, not independently timestamped client receipts. Reply sequence numbers retain the existing fallback to request timestamp when seq-number is absent. Client inclusion also requires correctly applying logged reply mutations and losses, so it is not a pure change to observer enumeration. No diagnosis labels guide selection.

Focused tests: 45 passed and eight legacy PBFT fixture tests skipped. Additional shared tests: 13 passed and three failed for pre-existing reasons. Two base-interface tests omit the existing parse_baseline_observations abstract method, reproduced against HEAD. One XRPL analysis test requires an absent data directory.

## Reproduction

```powershell
.venv/Scripts/python.exe scripts/compare_pbft_clients.py --cohort-run results/pbft-full-omissions-20260918 --out results/pbft-client-observers-NEW
.venv/Scripts/python.exe scripts/report_pbft_clients.py --run results/pbft-client-observers-NEW --pred-run results/pbft-pred-comparison-20260918
```
