# Full PBFT repair comparison

Controlled comparison of commit `32167ad5` and repair commit `8deae2d7` with the additional omission-filter correction.

All 2,800 PBFT runs were evaluated, including 420 failures. The same raw logs, binary outcomes, labels, 39,728 base predicates and 158,912 replica-tolerance variants were used for both versions. Predicates have up to three comparisons. No labels enter selection.

The intermediate `fixed_old_context` variant uses the repaired evaluator while retaining the old treatment of absent predicates. It separates the context correction from the combined identity, sender and observer changes.

## Whole-partition comparison

B-cubed scores below use single-label failures under the four-family thesis taxonomy. Partition Timeout and Non-PP Mutation map to Quorum Stall. Failures with overlapping labels remain in selection but are excluded from these partition metrics. Unassigned failures become separate singleton clusters and are also reported explicitly.

| Version | Groups | Unassigned | Scored failures | Precision | Recall | F1 | F0.5 | Same-label pair fragmentation |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| before | 20 | 0 | 416 | 90.11% | 46.64% | 61.46% | 75.95% | 57.27% |
| fixed_old_context | 26 | 0 | 416 | 90.20% | 30.56% | 45.66% | 64.88% | 68.95% |
| fixed | 30 | 0 | 416 | 90.92% | 22.63% | 36.24% | 56.70% | 77.32% |

## Best-group performance per diagnosis

These scores choose the best F1 group independently for each diagnosis. They retain multi-label failures and are not equivalent to B-cubed. A diagnosis can be split across many groups despite a good best-group score.

| Diagnosis | Support | Before F1 | Fixed F1 | Before fragments | Fixed fragments |
|---|---:|---:|---:|---:|---:|
| Operation Corruption | 52 | 92.78% | 47.06% | 4 | 11 |
| Quorum Stall | 345 | 75.56% | 58.59% | 18 | 21 |
| Split Brain | 5 | 8.00% | 28.57% | 4 | 5 |
| View-Change Fault | 22 | 13.95% | 16.67% | 5 | 9 |

## Measured effect

Whole-partition F1 changes from 61.46% to 36.24% (-25.23 percentage points). Precision changes by +0.80 points and recall by -24.01 points. These measure the net effect of the committed repairs on this corpus.

Four-family best-group macro F1 changes from 47.58% to 37.72%. This weights each diagnosis equally, whereas B-cubed weights executions equally. The two metrics can disagree because Quorum Stall accounts for most failures.

The intermediate variant isolates the effect of excluding unobserved predicates from statistical context. The remaining before/intermediate difference combines message identity, sender accumulation and client separation. It cannot establish the contribution of any one of those changes independently.

## Selected predicates

### before

| Group | Predicate | Native importance | Increase | Failures | Diagnosis counts |
|---|---|---:|---:|---:|---|
| 1 | `"Predicate(at least 2 ViewChange -> NewView where new_view_no gt new_view_no, peers ne peers, pp_seq_set ne pp_seq_set)" > 0` | 0.848289 | 0.800820 | 232 | {'Quorum Stall': 218, 'Operation Corruption': 1, 'Split Brain': 1, 'View-Change Fault': 13} |
| 2 | `"Predicate(at least 1 Reply -> Reply where seq_no eq seq_no, result ne result)" > 0` | 0.814800 | 0.926791 | 45 | {'Operation Corruption': 45, 'Split Brain': 2} |
| 3 | `"Predicate(at least 1 NewView -> PrePrepare where peers isdisjoint peers)" > 3` | 0.735632 | 0.689590 | 50 | {'Quorum Stall': 45, 'Split Brain': 1, 'View-Change Fault': 4} |
| 4 | `"Predicate(at least 1 ViewChange -> ViewChange where new_view_no gt new_view_no, peers issubset peers, proof_count eq proof_count)" > 2` | 0.704272 | 0.740172 | 21 | {'Quorum Stall': 18, 'View-Change Fault': 3, 'Split Brain': 1} |
| 5 | `"Predicate(at least 1 NewView -> NewView where new_view_no eq new_view_no, num_vc_proofs lt num_vc_proofs, vc_replica_set eq vc_replica_set)" > 3` | 0.622255 | 0.788818 | 9 | {'Quorum Stall': 9} |
| 6 | `"Predicate(at least 1 ViewChange -> ViewChange where new_view_no gt new_view_no, pp_seq_set ne pp_seq_set, prep_replica_set eq prep_replica_set)" > 0` | 0.604830 | 0.849212 | 7 | {'Quorum Stall': 7} |
| 7 | `"Predicate(at least 1 PrePrepare -> PrePrepare where seq_no eq seq_no, operation_first ne operation_first, peers eq peers)" > 0` | 0.567437 | 0.977011 | 5 | {'Operation Corruption': 5} |
| 8 | `"Predicate(at least 2 Prepare -> Reply where view_no gt view_no, peers isdisjoint peers)" > 0` | 0.526987 | 0.479021 | 10 | {'Quorum Stall': 10} |
| 9 | `"Predicate(at least 1 ReplicaCommit -> Commit where view_no lt view_no, seq_no gt seq_no)" > 3` | 0.446207 | 0.554493 | 4 | {'View-Change Fault': 1, 'Quorum Stall': 3} |
| 10 | `"Predicate(at least 1 ViewChange -> ViewChange where new_view_no gt new_view_no, last_seq_no eq last_seq_no, proof_count gt proof_count)" > 0` | 0.373834 | 0.484692 | 3 | {'Quorum Stall': 3} |
| 11 | `"Predicate(at least 3 Commit -> Commit where view_no eq view_no, seq_no gt seq_no, peers ne peers)" > 2` | 0.352356 | 0.319249 | 4 | {'Quorum Stall': 4} |
| 12 | `"Predicate(at least 1 ReplicaCommit -> PrePrepare where seq_no eq seq_no, operation_first ne operation_first)" > 1` | 0.321943 | 0.320885 | 3 | {'Operation Corruption': 1, 'Quorum Stall': 2} |
| 13 | `"Predicate(at least 2 Reply -> Prepare where view_no eq view_no, seq_no eq seq_no, peers isdisjoint peers)" > 0` | 0.327629 | 0.322116 | 3 | {'Quorum Stall': 3} |
| 14 | `"Predicate(at least 1 NewView -> NewView where num_vc_proofs gt num_vc_proofs, num_prepared_proofs ne num_prepared_proofs, prep_replica_set eq prep_replica_set)" > 3` | 0.301854 | 0.490017 | 2 | {'Quorum Stall': 2} |
| 15 | `"Predicate(at least 2 Prepare -> Commit where view_no eq view_no, seq_no gt seq_no, peers isdisjoint peers)" > 2` | 0.300668 | 0.226135 | 4 | {'Quorum Stall': 4} |
| 16 | `"Predicate(at least 1 NewView -> NewView where num_vc_proofs lt num_vc_proofs, num_prepared_proofs eq num_prepared_proofs, vc_replica_set ne vc_replica_set)" > 3` | 0.123576 | 0.070925 | 4 | {'Quorum Stall': 4} |
| 17 | `"Predicate(at least 1 Reply -> Reply where view_no eq view_no, seq_no lt seq_no, peers isdisjoint peers)" > 0` | 0.073496 | 0.040306 | 3 | {'Quorum Stall': 3} |
| 18 | `"Predicate(at least 2 ViewChange -> ViewChange where new_view_no lt new_view_no, pp_seq_set eq pp_seq_set, prep_replica_set eq prep_replica_set)" > 3` | 0.071590 | 0.040854 | 2 | {'View-Change Fault': 1, 'Quorum Stall': 1} |
| 19 | `"Predicate(at least 3 Reply -> ViewChange where seq_no gt last_seq_no, peers isdisjoint peers)" > 0` | 0.060192 | 0.033270 | 2 | {'Quorum Stall': 2} |
| 20 | `"Predicate(at least 1 PrePrepare -> Commit where view_no eq view_no, seq_no lt seq_no, peers eq peers)" > 0` | 0.025480 | 0.012905 | 7 | {'Quorum Stall': 7} |
### fixed_old_context

| Group | Predicate | Native importance | Increase | Failures | Diagnosis counts |
|---|---|---:|---:|---:|---|
| 1 | `"Predicate(at least 1 ViewChange -> ViewChange where new_view_no gt new_view_no, last_seq_no eq last_seq_no, pp_seq_set ne pp_seq_set)" > 3` | 0.831022 | 0.820060 | 162 | {'Quorum Stall': 154, 'View-Change Fault': 8} |
| 2 | `"Predicate(at least 1 PrePrepare -> NewView where peers eq peers)" > 3` | 0.765330 | 0.683449 | 125 | {'Quorum Stall': 115, 'Operation Corruption': 1, 'Split Brain': 1, 'View-Change Fault': 9} |
| 3 | `"Predicate(at least 1 PrePrepare -> ReplicaCommit where operation_first eq operation_first, operation_second ne operation_second)" > 0` | 0.675108 | 0.947075 | 13 | {'Operation Corruption': 13, 'Split Brain': 1} |
| 4 | `"Predicate(at least 1 ViewChange -> ViewChange where new_view_no gt new_view_no, peers eq peers, pp_seq_set eq pp_seq_set)" > 1` | 0.654341 | 0.752000 | 16 | {'Quorum Stall': 13, 'View-Change Fault': 3, 'Split Brain': 1} |
| 5 | `"Predicate(at least 1 PrePrepare -> ReplicaCommit where view_no eq view_no, seq_no eq seq_no, operation_first ne operation_first)" > 0` | 0.567228 | 0.708132 | 9 | {'Operation Corruption': 9} |
| 6 | `"Predicate(at least 2 ViewChange -> NewView where new_view_no gt new_view_no, peers ne peers, pp_seq_set ne pp_seq_set)" > 0` | 0.531501 | 0.818759 | 6 | {'Quorum Stall': 6} |
| 7 | `"Predicate(at least 1 ViewChange -> NewView where new_view_no gt new_view_no, pp_seq_set ne pp_seq_set, prep_replica_set eq prep_replica_set)" > 0` | 0.512058 | 0.713953 | 6 | {'Quorum Stall': 5, 'View-Change Fault': 1} |
| 8 | `"Predicate(at least 1 NewView -> NewView where new_view_no eq new_view_no, num_vc_proofs lt num_vc_proofs, vc_replica_set eq vc_replica_set)" > 3` | 0.474507 | 0.680587 | 5 | {'Quorum Stall': 5} |
| 9 | `"Predicate(at least 1 NewView -> NewView where num_vc_proofs lt num_vc_proofs, vc_replica_set eq vc_replica_set, prep_replica_set ne prep_replica_set)" > 3` | 0.440712 | 0.434934 | 7 | {'Quorum Stall': 7} |
| 10 | `"Predicate(at least 3 Prepare -> ViewChange where )" > 3` | 0.434746 | 0.392085 | 8 | {'Quorum Stall': 8} |
| 11 | `"Predicate(at least 1 ReplicaCommit -> PrePrepare where operation_first ne operation_first, operation_second eq operation_second)" > 0` | 0.416865 | 0.974212 | 3 | {'Operation Corruption': 3} |
| 12 | `"Predicate(at least 1 Commit -> PrePrepare where view_no lt view_no, seq_no eq seq_no, peers isdisjoint peers)" > 2` | 0.332262 | 0.255410 | 7 | {'Quorum Stall': 6, 'Split Brain': 1} |
| 13 | `"Predicate(at least 1 NewView -> NewView where new_view_no eq new_view_no, num_vc_proofs eq num_vc_proofs, num_prepared_proofs gt num_prepared_proofs)" > 3` | 0.274779 | 0.644883 | 2 | {'Quorum Stall': 2} |
| 14 | `"Predicate(at least 1 NewView -> NewView where num_vc_proofs gt num_vc_proofs, num_prepared_proofs ne num_prepared_proofs, prep_replica_set eq prep_replica_set)" > 3` | 0.240651 | 0.379021 | 2 | {'Quorum Stall': 2} |
| 15 | `"Predicate(at least 1 ViewChange -> NewView where peers eq peers, pp_seq_set eq pp_seq_set)" > 0` | 0.213206 | 0.265541 | 2 | {'View-Change Fault': 1, 'Quorum Stall': 1} |
| 16 | `"Predicate(at least 2 Prepare -> Commit where view_no eq view_no, seq_no gt seq_no, peers isdisjoint peers)" > 2` | 0.211592 | 0.168135 | 3 | {'Quorum Stall': 3} |
| 17 | `"Predicate(at least 2 Commit -> NewView where peers isdisjoint peers)" > 3` | 0.144444 | 0.089956 | 4 | {'Quorum Stall': 4} |
| 18 | `"Predicate(at least 2 Prepare -> Commit where view_no gt view_no, seq_no eq seq_no, peers isdisjoint peers)" > 1` | 0.120543 | 0.088734 | 2 | {'Operation Corruption': 2} |
| 19 | `"Predicate(at least 1 ReplicaCommit -> PrePrepare where view_no eq view_no, seq_no lt seq_no)" > 3` | 0.062942 | 0.035132 | 3 | {'Operation Corruption': 2, 'Split Brain': 1, 'Quorum Stall': 1} |
| 20 | `"Predicate(at least 2 Prepare -> Commit where view_no gt view_no, seq_no eq seq_no, peers issuperset peers)" > 0` | 0.026980 | 0.014493 | 2 | {'Quorum Stall': 2} |
| 21 | `"Predicate(at least 2 Commit -> Commit where view_no lt view_no, seq_no ne seq_no, peers isdisjoint peers)" > 3` | 0.018774 | 0.009853 | 2 | {'Operation Corruption': 2} |
| 22 | `"Predicate(at least 1 PrePrepare -> Commit where view_no eq view_no, seq_no lt seq_no, peers eq peers)" > 0` | 0.013954 | 0.007054 | 9 | {'Quorum Stall': 9} |
| 23 | `"Predicate(at least 2 Prepare -> Commit where view_no eq view_no, seq_no gt seq_no, peers isdisjoint peers)" > 0` | 0.016747 | 0.008698 | 2 | {'Quorum Stall': 2} |
| 24 | `"Predicate(at least 1 Prepare -> Prepare where view_no eq view_no, seq_no lt seq_no, peers isdisjoint peers)" > 2` | 0.013464 | 0.006934 | 2 | {'Operation Corruption': 2} |
| 25 | `"Predicate(at least 3 Commit -> ReplicaCommit where view_no eq view_no, seq_no lt seq_no)" > 3` | 0.008739 | 0.004390 | 16 | {'Operation Corruption': 16} |
| 26 | `"Predicate(at least 1 PrePrepare -> ReplicaCommit where view_no eq view_no, seq_no lt seq_no, operation_first eq operation_first)" > 2` | 0.009207 | 0.004625 | 2 | {'Operation Corruption': 2} |
### fixed

| Group | Predicate | Native importance | Increase | Failures | Diagnosis counts |
|---|---|---:|---:|---:|---|
| 1 | `"Predicate(at least 1 PrePrepare -> Commit where view_no gt view_no, seq_no gt seq_no, peers issubset peers)" > 2` | 0.829966 | 0.830392 | 150 | {'Quorum Stall': 145, 'View-Change Fault': 5} |
| 2 | `"Predicate(at least 1 ViewChange -> NewView where new_view_no gt new_view_no, peers isdisjoint peers, pp_seq_set ne pp_seq_set)" > 2` | 0.745381 | 0.753750 | 62 | {'Quorum Stall': 56, 'Operation Corruption': 1, 'Split Brain': 1, 'View-Change Fault': 5} |
| 3 | `"Predicate(at least 1 PrePrepare -> PrePrepare where seq_no eq seq_no)" > 3` | 0.703031 | 0.666463 | 53 | {'Quorum Stall': 49, 'Split Brain': 1, 'View-Change Fault': 3} |
| 4 | `"Predicate(at least 1 PrePrepare -> ReplicaCommit where operation_first eq operation_first, operation_second ne operation_second)" > 0` | 0.659758 | 0.938856 | 13 | {'Operation Corruption': 13, 'Split Brain': 1} |
| 5 | `"Predicate(at least 1 ViewChange -> ViewChange where new_view_no gt new_view_no, pp_seq_set ne pp_seq_set, prep_replica_set eq prep_replica_set)" > 0` | 0.650287 | 0.834943 | 14 | {'Quorum Stall': 13, 'View-Change Fault': 1} |
| 6 | `"Predicate(at least 1 NewView -> NewView where new_view_no eq new_view_no, num_vc_proofs lt num_vc_proofs, vc_replica_set eq vc_replica_set)" > 3` | 0.615159 | 0.770064 | 12 | {'Quorum Stall': 11, 'View-Change Fault': 1} |
| 7 | `"Predicate(at least 1 ViewChange -> ViewChange where new_view_no gt new_view_no, peers eq peers, pp_seq_set eq pp_seq_set)" > 1` | 0.619564 | 0.700855 | 14 | {'Quorum Stall': 11, 'View-Change Fault': 3, 'Split Brain': 1} |
| 8 | `"Predicate(at least 1 PrePrepare -> ReplicaCommit where view_no eq view_no, seq_no eq seq_no, operation_first ne operation_first)" > 0` | 0.568902 | 0.708904 | 9 | {'Operation Corruption': 9} |
| 9 | `"Predicate(at least 3 Commit -> Commit where view_no eq view_no, seq_no gt seq_no, peers ne peers)" > 2` | 0.461080 | 0.463410 | 8 | {'Quorum Stall': 8} |
| 10 | `"Predicate(at least 1 NewView -> NewView where new_view_no eq new_view_no, num_vc_proofs eq num_vc_proofs, vc_replica_set eq vc_replica_set)" > 3` | 0.468572 | 0.386867 | 14 | {'Quorum Stall': 13, 'View-Change Fault': 1} |
| 11 | `"Predicate(at least 1 ReplicaCommit -> PrePrepare where operation_first ne operation_first, operation_second eq operation_second)" > 0` | 0.407443 | 0.972188 | 3 | {'Operation Corruption': 3} |
| 12 | `"Predicate(at least 1 NewView -> NewView where num_vc_proofs lt num_vc_proofs, vc_replica_set eq vc_replica_set, prep_replica_set ne prep_replica_set)" > 3` | 0.408701 | 0.393918 | 6 | {'Quorum Stall': 6} |
| 13 | `"Predicate(at least 3 Prepare -> Commit where view_no eq view_no, seq_no gt seq_no)" > 2` | 0.393338 | 0.474475 | 4 | {'Quorum Stall': 3, 'View-Change Fault': 1} |
| 14 | `"Predicate(at least 1 ViewChange -> ViewChange where last_seq_no lt last_seq_no)" > 0` | 0.290455 | 0.972973 | 2 | {'View-Change Fault': 2} |
| 15 | `"Predicate(at least 2 ViewChange -> Commit where last_seq_no eq seq_no, peers isdisjoint peers)" > 1` | 0.286253 | 0.300952 | 3 | {'Quorum Stall': 3} |
| 16 | `"Predicate(at least 1 NewView -> NewView where new_view_no eq new_view_no, num_vc_proofs eq num_vc_proofs, num_prepared_proofs gt num_prepared_proofs)" > 3` | 0.274842 | 0.645582 | 2 | {'Quorum Stall': 2} |
| 17 | `"Predicate(at least 1 NewView -> NewView where new_view_no lt new_view_no, num_vc_proofs gt num_vc_proofs, vc_replica_set eq vc_replica_set)" > 3` | 0.241025 | 0.380885 | 2 | {'Quorum Stall': 2} |
| 18 | `"Predicate(at least 2 ViewChange -> ViewChange where new_view_no lt new_view_no, proof_count eq proof_count, pp_seq_set ne pp_seq_set)" > 1` | 0.213485 | 0.266409 | 2 | {'Quorum Stall': 2} |
| 19 | `"Predicate(at least 2 Commit -> ViewChange where peers eq peers)" > 1` | 0.169292 | 0.120346 | 3 | {'Quorum Stall': 3} |
| 20 | `"Predicate(at least 2 Prepare -> Commit where view_no gt view_no, seq_no eq seq_no, peers isdisjoint peers)" > 1` | 0.118071 | 0.087111 | 2 | {'Operation Corruption': 2} |
| 21 | `"Predicate(at least 2 Commit -> NewView where peers isdisjoint peers)" > 3` | 0.114600 | 0.071175 | 3 | {'Quorum Stall': 3} |
| 22 | `"Predicate(at least 1 NewView -> NewView where num_vc_proofs eq num_vc_proofs, num_prepared_proofs gt num_prepared_proofs, vc_replica_set eq vc_replica_set)" > 2` | 0.114182 | 0.081763 | 2 | {'Quorum Stall': 2} |
| 23 | `"Predicate(at least 1 NewView -> NewView where num_vc_proofs lt num_vc_proofs, num_prepared_proofs eq num_prepared_proofs, prep_replica_set eq prep_replica_set)" > 3` | 0.036666 | 0.020269 | 2 | {'Operation Corruption': 1, 'Split Brain': 1, 'Quorum Stall': 1} |
| 24 | `"Predicate(at least 2 Prepare -> Commit where view_no gt view_no, seq_no eq seq_no, peers issuperset peers)" > 0` | 0.026980 | 0.014493 | 2 | {'Quorum Stall': 2} |
| 25 | `"Predicate(at least 2 Commit -> Commit where view_no lt view_no, seq_no ne seq_no, peers isdisjoint peers)" > 3` | 0.018774 | 0.009853 | 2 | {'Operation Corruption': 2} |
| 26 | `"Predicate(at least 1 Prepare -> Prepare where view_no eq view_no, seq_no lt seq_no, peers isdisjoint peers)" > 2` | 0.019148 | 0.009870 | 3 | {'Operation Corruption': 3} |
| 27 | `"Predicate(at least 1 PrePrepare -> Commit where view_no eq view_no, seq_no lt seq_no, peers eq peers)" > 0` | 0.016362 | 0.008284 | 9 | {'Quorum Stall': 9} |
| 28 | `"Predicate(at least 3 Commit -> ReplicaCommit where view_no eq view_no, seq_no lt seq_no)" > 3` | 0.008556 | 0.004298 | 16 | {'Operation Corruption': 16} |
| 29 | `"Predicate(at least 1 Commit -> Commit where view_no eq view_no, seq_no lt seq_no, peers isdisjoint peers)" > 2` | 0.019282 | 0.009791 | 2 | {'Quorum Stall': 1, 'Operation Corruption': 1} |
| 30 | `"Predicate(at least 1 Commit -> Commit where )" > 3` | 0.000000 | 0.000001 | 1 | {'Operation Corruption': 1} |

## Best-group tie verification

The historical best-group scorer can select a later group when two exact F1 values tie but floating-point evaluation differs. For View-Change Fault in the fixed version, groups 7 and 14 both have exact F1 of 1/6. The scorer selects group 14, with precision 100% and recall 9.09%, instead of the earlier group 7, with precision 21.43% and recall 13.64%. The native per-label precision, recall and F0.5 therefore depend on this tie. Their macro averages should not be read as a unique best-F1 result. F1, group assignments and B-cubed results are unaffected. Both choices are preserved in `best-group-ties.json`.

## Effect of excluding omitted messages

Relative to the same repaired evaluator before omission filtering, B-cubed F1 changes from 36.24% to 36.24%. The number of groups changes from 30 to 30. This additional comparison holds the other repairs, labels, grammar and ranking fixed. Unchanged per-replica streams reuse verified observation files. Changed streams are freshly evaluated.

## Provenance and interpretation limits

- The user requested the repairs in the task "Validate predicate evaluation" on 6 September 2026. At 12:58 Amsterdam time: "implement the changes and run  the algorithm to see if there is any impact". At 13:16: "commit the changes specific to this. update any old document with old results". The preserved evidence is in `authorization.json`.
- The earlier 56-run audit included other uncommitted parser and classifier changes. Its 70.0% and 64.4% macro F1 figures are not comparable to this committed-pair experiment.
- Message identity preserves all JSON fields except the outer sender, including proof-list order. This prevents merging distinct bodies. It may also distinguish bodies that a protocol-specific semantic normalization would consider equivalent. That alternative was not tested.
- The logs reconstruct node inboxes from send records and logged delivery artifacts. Actual receipt order has not been independently established.
- Diagnostic labels are heuristic and some overlap. Their agreement with groups does not prove the predicates identify upstream causes or distinct implementation defects.
- This is a within-dataset implementation comparison, not held-out predictive validation. A result on this fixed corpus does not establish statistical generalization.
- Correctness and discrimination must be judged separately. A lower grouping score would not justify reintroducing false sender support or combining client and replica observations.

## Reproduction

```powershell
.venv/Scripts/python.exe -u scripts/compare_pbft_full.py --out results/pbft-full-repair-NEW --workers 3
.venv/Scripts/python.exe scripts/analyze_pbft_full.py --run results/pbft-full-repair-NEW
```
