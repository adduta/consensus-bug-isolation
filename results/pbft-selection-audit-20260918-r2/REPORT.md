# Why corrected PBFT ISOLATION fragments diagnoses

This is a read-only, diagnosis-guided audit of the completed 2,800-run experiment.
All 158,912 run-level candidates were scored independently from saved observations.
No observations, labels, production grammar or ranking rules were modified.
Diagnosis scores here describe candidate quality among failures and are not a
replacement for label-free selection.

## Verified selection behavior

An independent count-array replay using native Importance and Increase reproduced
all 30 chosen candidate IDs, scores and assigned groups exactly. The saved scores
are consistent with the current ranking implementation. This does not establish
that every parser, message-identity or observer-model choice is uniquely correct.

| Candidate | Failed matches | Passing matches | Quorum Stall matches | Diagnosis precision | Diagnosis recall | Diagnosis F1 | Initial native importance | Initial rank |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Selected first: PrePrepare -> Commit, view greater, sequence greater, sender subset, tolerance >2 | 150 | 3 | 145 | 96.67% | 42.03% | 58.59% | 0.829966 | 1 |
| NewView -> PrePrepare, unequal sender sets, tolerance >3 | 218 | 17 | 207 | 94.95% | 60.00% | 73.53% | 0.742131 | 327 |
| PrePrepare -> Commit, unequal sequences, equal sender sets, tolerance >0 | 375 | 994 | 342 | 91.20% | 99.13% | 95.00% | 0.220054 | 17264 |

The diagnosis-guided best Quorum Stall candidate is common in passing runs, so
its strong within-failure diagnosis score does not imply strong failure prediction.
The ranking optimizes failure association and logarithmic failure coverage, not
gold-label F1 or partition quality.

The first candidate is true in 150 failing and three passing executions. Its
failure probability is 98.04% and its observed-context failure probability is
15.00%, giving Increase 83.04 percentage points. The broader NewView candidate
is true in 218 failing and 17 passing executions. Its failure probability is
92.77%, but its observed-context failure probability is already 29.20%, giving
Increase 63.57 points. Thus view-change observations have a higher baseline
failure risk, which reduces the additional predictive value of this comparison.

Greedy removal reduces the broader NewView candidate from 218 failing matches
to 75 after group 1, then 58 after group 2, then eight after group 3. Its native
importance moves from 0.7421 to 0.6860, 0.6848 and 0.2817. It is never selected.
Its matches are ultimately spread across nine selected groups.

## Representation and vocabulary limits

Only 12,790 of 39,728 base predicates are observed anywhere in this corpus.
Unobserved candidates are excluded from scoring, so their presence wastes work
but does not itself explain a changed selected group.

- Reply predicates are unobserved because clients are excluded from replica
  mining. The pre-repair controlled run selected Reply -> Reply with equal
  sequence and unequal result, grouping 45 Operation Corruption cases. That
  information could be investigated in a separate client observer stream. It
  must not be reintroduced by mixing clients with replica 0. Client-reply loss
  filtering would also need to be checked for that separate analysis.
- Higher sender thresholds on PrePrepare, NewView and ReplicaCommit are never
  observed in this corpus. Leader-originated messages and local events do not
  provide the same multiple-sender support as votes.
- The PBFT schema does not expose client identity or digest comparisons, and
  proof-derived set comparisons currently support only equality/inequality.
  The three-comparison bound limits how much request context can be combined
  with a mismatch check. The audit does not establish which extension would help.
- On the initial full failure set, the best Operation Corruption candidate with
  positive Increase achieves only 44.44% diagnosis F1. It matches 24 of 52 such
  failures among 56 failing matches and also occurs in 245 passing executions.
  The best candidate without the Increase constraint reaches 66.18% F1 but
  occurs in 1,631 passing executions and has negative Increase. Ranking alone
  cannot turn these into a high-purity, high-recall failure signature.
- The best available View-Change Fault candidate reaches only 30.77% F1 on the
  initial full failure set. Split Brain has only five labelled cases, four of
  them overlapping another diagnosis, so strong conclusions about it are unsafe.

There are no exactly identical complete observation profiles shared by failures
with different exclusive diagnoses. This rules out complete profile identity
as a forced ambiguity on these 416 cases. It does not establish that one legal
predicate or the current greedy procedure can separate them.

## Interpretation and next controlled tests

For Quorum Stall, useful candidates exist but native ranking and irreversible
greedy assignment fragment their matches. For Operation Corruption and
View-Change Fault, current candidate quality is also limited. PRED observes
internal branch decisions that need not be recoverable from this message grammar.
There is no theorem that ISOLATION must outperform that information source.

The first useful representation test is a separately defined client-observer
variant with the same outcomes and ranking. A separate selection test could
measure whether a label-free treatment of overlapping predicates reduces
fragmentation. Do not tune selection against these diagnosis labels and report
the result as an independent evaluation. Protocol-specific body normalization
needs semantic justification before testing it as another single-factor change.

The original paper's prose says to remove all matching runs, whereas the current
shared implementation removes failing matches and retains passing executions.
This is a further specification question to resolve against the original code
before claiming complete paper fidelity. It affects both methods and has not
been established as the source of their performance difference. No behavior
was changed on that basis in this audit.

## Reproduction and artifacts

```powershell
.venv/Scripts/python.exe scripts/audit_pbft_selection.py --run results/pbft-full-omissions-20260918 --out results/pbft-selection-audit-NEW
```

`candidate-quality.json` contains the best diagnosis-scoring candidates without
ranking eligibility constraints. `eligible-candidate-quality.json` restricts
to positive initial Increase. Each list retains five distinct failing-hit sets.
`historical-predicates.json`, `selection-trace.json` and `grammar-coverage.json`
record the exact evidence discussed above. `summary.json` records verification
and runtime. The successful audit took 17.3 seconds. The first audit directory
is preserved as an incomplete attempt: its independent replay initially failed
to exclude nonpositive-Increase candidates when all remaining native importance
scores were zero. Correcting that audit-only screening reproduced the final
native selection as well. Production selection was never changed.
