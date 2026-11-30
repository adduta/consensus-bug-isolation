# PBFT observer-context ablation

2026-10-30. User requested the same observation-context comparison performed for
XRPL. PBFT already defaults to any-observer context; production PBFT is unchanged.
Compare `any_observer_v1` with `threshold_observers_v1` on the identical cohort,
catalog, true states, native evaluator, message identities, histories and labels.
This is not the earlier absent-as-false sensitivity study. Fully unobserved base
predicates are excluded under both arms.

Baseline is the verified P-NC view from
`results/pbft-rq3-20261014-full/run`: 2,800 executions, 420 failures, 2,380 successes,
28,792 base predicates, 115,168 threshold variants and 19 selected groups. Preserve
the six existing event types including ReplicaCommit, sender thresholds 1-4,
three comparisons and deterministic native lexical tie order. No event ablation
or PRED rerun is included. Labels overlap: Operation Corruption 45, Split Brain
46, Timeout after View Change 366, Agreement Violation in Later View 8,
Unclassified Failure 0. They are observed effects, not independently verified
defect identities. Original classify_run labels and raw hashes are checked.

Retained baseline did not save counts of observable nodes, so native evaluation
is repeated once per recording. Four independent histories yield per-base counts
of observed and true nodes. Those arrays are retained in node-counts.npz and feed
both arms. Any-observer means observed count >0 for every threshold; stricter
means observed count >t. Both use true count >t. No raw recordings are modified.

Native source hashes must match the baseline. The only allowed shared-module
difference is the additional true-negative metric field, which does not alter
selection or other metrics. The any-observer arm must exactly reproduce baseline
selection, memberships, scores and metrics (ignoring that additional field).
Failure blocks a valid comparison. Inputs/source hashes are checked again at end.

Independent verification recomputes every candidate's buckets each round from
count arrays, resolves close ties with exact scalar arithmetic, and compares
selected memberships using ordinary sets. Unit tests also compare this checker
against ordinary-set selection on synthetic cohorts. Both selections are replayed
from saved arrays. Deterministic first assigned and successful witnesses for each
selected predicate are reconstructed with the unchanged native evaluator; they
retain recording paths, source hashes, history positions and represented fields.
This does not establish cross-node causal order or a shared request.

Best-fitting labels per group maximize exact F1, retaining ties. Each label's best
group uses highest exact F1 then earliest round. Report all four metrics, native
Increase/Importance, success matches, memberships and unassigned failures.
Zero-support Unclassified Failure metrics remain undefined. Category precision
uses assigned failures; successes enter selection but are not category-group members.

## Commands actually executed

```powershell
.venv/Scripts/python.exe -B -m pytest tests/test_pbft_context.py tests/test_ablation.py tests/test_pbft_protocol.py tests/test_pbft_paper_baseline.py tests/test_pbft_semantic_identity.py -q -p no:cacheprovider --basetemp tmp/p1030a --tb=short
.venv/Scripts/python.exe -u -B scripts/ablate_pbft_context.py --config configs/pbft-context-ablation.json --out results/pbft-context-smoke-20261030/run --limit 8
```

45 passed, 8 legacy missing-data skips. Eight-case smoke completed exit 0 under
both policies, including independent ranking, saved-state replay and selected
witness reconstruction. Smoke results are not population estimates.

Full execution command:
```powershell
.venv/Scripts/python.exe -u -B scripts/ablate_pbft_context.py --config configs/pbft-context-ablation.json --out results/pbft-context-ablation-20261030/run
```

The wrapper captures parent ablation.log and exit-code.txt. Inspect run/progress.json,
verification.json, resources.json, worker-resources.json, summary.json and SUMMARY.md.
Per-policy JSON files contain every group/category score. Fresh output directories
are required. Completion was checked at 20-minute intervals, quiet while progressing.

Full run launched in executor 12886. Completion heartbeat
`pbft-context-ablation-completion` checked every 20 minutes and stopped on completion. Smoke resources:
10.992 seconds, parent peak 181,882,880 bytes, retained 19,327,307 bytes,
zero temporary staging. These are bounded smoke measurements, not full results.

Actual launch wrapper:
```powershell
New-Item -ItemType Directory -Path results/pbft-context-ablation-20261030 -ErrorAction Stop | Out-Null
.venv/Scripts/python.exe -u -B scripts/ablate_pbft_context.py --config configs/pbft-context-ablation.json --out results/pbft-context-ablation-20261030/run 2>&1 | Tee-Object -FilePath results/pbft-context-ablation-20261030/ablation.log
$pbftContextExit = $LASTEXITCODE
$pbftContextExit | Set-Content results/pbft-context-ablation-20261030/exit-code.txt
exit $pbftContextExit
```

## Completed full results

Exit 0. 2,800 executions (420 failed, 2,380 successful), no exclusions or changed
labels. Any-observer reproduces all 19 baseline groups exactly; the stricter
policy selects 20. Both assign all 420 failures. The first three predicates and
their assigned memberships match. Every true state is shared between policies.
The stricter context removes 15,175,604 observed variants across all 2,800 cases.

Best-category metrics are identical between policies:

| Label | Support | Any round | Strict round | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Operation Corruption | 45 | 2 | 2 | .745763 | .977778 | .846154 | .782918 |
| Split Brain | 46 | 2 | 2 | .711864 | .913043 | .800000 | .744681 |
| Timeout after View Change | 366 | 1 | 1 | 1.000000 | .409836 | .581395 | .776398 |
| Agreement Violation in Later View | 8 | 12 | 13 | 1.000000 | .250000 | .400000 | .625000 |
| Unclassified Failure | 0 | — | — | undefined | undefined | undefined | undefined |

OC and SB share their representative group and overlap; this is not separation
between those effects. Unique successes matching any selected predicate are
2,375/2,380 for any-observer and 2,346/2,380 for strict. Broad late residual
predicates account for much of this: the final any-observer predicate has no
field comparisons and matches 2,375 successes; the final strict predicate checks
equal author sets on Commit -> Commit and matches 2,304 successes. Neither
coverage of all failures nor group purity establishes useful standalone detection.

Unlike XRPL, PBFT's leading group assignments and best-category scores are stable
under this context change. Later predicates and fragmentation change. This is
evidence of robustness of these particular best-group results, not invariance
of the method or a reason to choose policies by best label agreement. The
any-observer default stays unchanged across PBFT and current XRPL.

Verification: native baseline exactly reproduced; independent full-candidate
count-based ranking checks passed in every round of both policies; saved-state
replay passed; selected assigned/successful witnesses reconstructed; raw and
source hashes unchanged. Independent completion audit checks all 195 metric
rows, all 39 group-best labels, category representatives, first-three group
equality and preserved undefined zero-support scores. Command executed:

```powershell
.venv/Scripts/python.exe -B results/pbft-context-ablation-20261030/completion_audit.py
```

Resources: 695.748 seconds (11.60 min), parent peak working set 649,441,280 bytes
(619.36 MiB), maximum individual worker peak 128,176,128 bytes (122.24 MiB;
not simultaneous total), retained output 23,625,609 bytes (22.53 MiB) at receipt,
zero temporary staging. Four workers; one execution of the full study. Runtime
includes extraction, both selectors, verification and witness reconstruction.

All 39 literal predicates, four category metrics, Increase/Importance, failure
and success counts: `results/pbft-context-ablation-20261030/run/SUMMARY.md`.
All scores and memberships: both policy JSON files. Original label provenance
is the unchanged native classify_run function, with code snapshots, raw hashes
and labels retained in the run. Completion-audit.json is in the parent directory.
