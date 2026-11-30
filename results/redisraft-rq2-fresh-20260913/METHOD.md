# RedisRaft RQ2 evaluation: method and interpretation limits

## Thesis context

Alexandra's supplied nine-page draft proposes a protocol specification containing message vocabulary, comparable fields, observer groups, and a pass/fail oracle while retaining ISOLATION's statistical back end. RQ2 explicitly asks whether faulty executions are clustered by root cause across protocols. The draft currently reports PBFT results; the dataset and methodology sections are incomplete, and RedisRaft results are absent. Its PBFT tables are claims in that draft, not results revalidated by this experiment. The repository research record also identifies historical PBFT results that must not be treated as current validation.

Winter's supplied eleven-page 2023 thesis, *Statistical Bug Isolation for Consensus Systems*, uses three-valued predicate observations, ranks by increase and log-scaled coverage, and evaluates the resulting failure groups against bugs. Sections 5.2-5.3 distinguish a broad failure predictor from a useful bug predictor and manually compare predicates with bug mechanisms. It explicitly groups related XRP symptoms when they share a cause. That distinction is essential here: many RedisRaft caller-specific diagnoses may share an upstream defect.

The draft's equation `P(fail | predicate true) - P(fail)` should specify the observed-predicate context if it is intended to describe the current code and Winter's method. The implementation subtracts `P(fail | predicate observed)`. Unvisited sites therefore matter. This experiment runs the existing implementation rather than silently changing the thesis formulation or algorithm.

## Frozen experiment

The four native runs start from commit `60e61eb9a91f7da77ca5acd765fbee0e3a8043b1` with the pre-existing dirty working tree. Each run copies and hashes its source files, labels, manifest/validation inputs, and records its command and environment. No protocol, labeller, or statistical ranking implementation was changed for this experiment. `run_capture.py` delegates to the current runner and additionally records its actual input observations; smoke replay verifies that recording preserves the native groups.

| Campaign | Originally attempted | Retained | No recorded failure | Failures | Startup exclusions | Receipt-measurement exclusions |
|---|---:|---:|---:|---:|---:|---:|
| September 8 | 25,000 | 24,808 | 22,798 | 2,010 | 53 | 139 |
| September 10 | 25,000 | 24,534 | 22,186 | 2,348 | 355 | 111 |

Both original collection jobs report validation failure. The evaluation uses their previously certified retained subsets, not all 25,000 attempted scenarios. Native runners verify retained log/status/model hashes; receiver runs additionally validate the receipt inventories, hashes, schemas, and sequences. Native methods use exactly the same retained cohort and binary outcomes within each day.

The collection configurations use three nodes, five client requests, horizon 100, four collection workers, and one campaign per date. An explicit collection seed is not recorded. Analysis is deterministic with fixed input order and uses one full run per method/date; repeating that computation would not provide independent experimental repetitions.

ISOLATION uses receiver grammar `receiver-handoff-v3-response-identity-ordered-pairs-v3`, 1,260 features, zero or one cross-message comparison, request sender threshold 1, response sender thresholds 1/2, and process tolerances 0/1/2. It uses four network message types, includes heartbeats, and has no within-message predicates. Receiver histories restart at each boot; tolerance counts physical nodes. A recorded pre-enqueue handoff does not prove message-handler execution. Earlier saved runs using extended grammars were not reused as current results.

PRED uses the matching manifest's 1,521 branch/loop sites and 3,042 site/value features. Source and dependency instrumentation includes the test-network wrapper and diagnostic paths. The 33 source files referenced by the manifest match the supplied September 8 build source hashes. This is source provenance, not an independent rebuild or binary equivalence proof.

Two PRED observation policies are reported:

1. **PRED-current:** the unchanged repository runner. Every manifest outcome is present in every run; absent occurrences are false, including outcomes at unvisited sites.
2. **PRED-site-observed:** a sensitivity replay of the exact same extracted true occurrences and unchanged ranking core. Both outcomes are observed only if either outcome occurred at that site. No sites are removed and no diagnosis labels are used for selection. This implements the distinction between unvisited and observed-false sites required by the original statistical context.

No label is used to choose predicates. Both native methods retain successful-run counters while removing explained failures. The implementation can select zero-importance singletons at its tail when increase remains positive; those selections are preserved and must not be interpreted as strong evidence.

## Scores

`analysis/selected-predicates.csv` records every selected predicate in actual iterative order, its importance, increase, group size, and successful-run matches. Importance is the harmonic mean of increase and log-scaled remaining-failure coverage; it is not F1 and need not decrease between iterations because the population changes.

`analysis/all-scores.csv` reports precision, recall, F1, F0.5, TP/FP/FN/TN, support, and unknown-label counts for every selected predicate and supported diagnosis/numbered bug. It includes three distinct evaluation modes:

- `assigned_group`: the actual disjoint failure group after earlier groups have been removed, matching the thesis's group-evaluation use.
- `predicate_all_runs`: the selected condition applied independently to the entire retained campaign, including successful runs. This measures the condition's standalone diagnostic selectivity.
- `predicate_failing_runs`: the condition applied to all known failures before iterative removal.

For each label, precision is TP/(TP+FP), recall is TP/(TP+FN), F1 is 2TP/(2TP+FP+FN), and F0.5 is 1.25TP/(1.25TP+FP+0.25FN). Unknowns are excluded explicitly. Recorded positives are always included; missing diagnoses in partial/unresolved cases are unknown, while complete confirmed/supported cases provide negatives. Numbered paper bugs retain the native runner's stricter unknown policy. Undefined values remain missing. `precision_lower_bound` includes all unknown group members in the denominator and shows the minimum fraction with a recorded match.

The diagnosis fields include all recorded diagnoses and a separate `primary_diagnosis` evaluation. Secondary INFO and crash-reporter failures are not silently promoted to primary defects. The descriptive best-group table chooses maximum F1 after seeing the labels; it is explicitly not the algorithm's choice or held-out performance.

Partition metrics use the identical subset of complete failures with exactly one confirmed/supported primary diagnosis: 1,516 September 8 cases and 1,720 September 10 cases. The exclusions are respectively 85/135 incomplete cases and 409/493 cases with zero or multiple supported primary diagnoses. Thus these partition scores cover only 75.4%/73.3% of failures. B-cubed precision measures group purity, recall penalizes splitting a family, and F1/F0.5 combine them. Unassigned cases are singleton clusters for B-cubed; assignment coverage and one-to-one matching are recorded separately. This convention can reward unassigned purity, so unassigned counts must remain visible.

Additional checks keep only RedisRaft primary diagnoses, coarsen caller-specific persisted-log-read diagnoses into one family, and apply each day's selected predicate order unchanged to the other day's failures. The latter freezes selection and order but is not a blinded generalization experiment: these datasets have already been used in project development, share the implementation/harness, and may contain related adaptive-fuzzing schedules.

## Evidence limits

The v2.3 labels identify observed implementation conditions through assertions and stacks. Their `confirmed` confidence does not establish an upstream corruption mechanism, an independent defect identity, or a validated repair. A failed log-entry decoder reached during restoration and the same decoder reached during voting can be two manifestations of one defect. Conversely, identical assertions can have different upstream causes. The coarse-label sensitivity is not a declaration that all such cases share one bug.

Both methods inspect complete scenarios, including activity after earlier failures, other-node activity, and restarts. The assembled logs concatenate stdout before stderr for each node (`cluster.go:393-395`); PRED writes to stderr and includes no timestamps. Physical line position relative to a crash report cannot establish pre-failure timing even within a node. The files named `predicate-timing.json` in the audit preserve an exploratory count of physical file positions and explicitly warn that those counts are not event times. They are not used to claim causality.

The numbered rare classes have too little support for a reliability claim: Bug 4 has 4/3 examples, Bug 5 has 16/17, Bug 7 has 1/0, and Bug 8 has 50/48. Numbered Bug 3 has 912/983 examples but combines several restoration-related diagnoses. Many failures have no supported numbered paper ID. Do not infer excellent bug discrimination from conditional metrics that omit those cases.

## Reproduction and files

Run from the repository root in PowerShell, with the existing source state and datasets:

```powershell
./results/redisraft-rq2-fresh-20260913/reproduce.ps1 -OutputRoot results/redisraft-rq2-repeat-NEW
```

The script requires a new directory directly under `results/` and the existing project dependencies. It uses bundled Python 3.12.14 and `.venv/Lib/site-packages`, records native run commands, and fails on invalid input. The initial execution used three workers per ISOLATION run and two per PRED run concurrently; worker count does not change the ordered aggregation. Reproduction runs sequentially with three workers to reduce concurrent I/O load.

To rebuild only derived analysis, use a new derived directory:

```powershell
$env:PYTHONPATH='C:/thesis/consensus-bug-isolation/.venv/Lib/site-packages'
& 'C:/Users/Alexandra/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe' -B results/redisraft-rq2-fresh-20260913/analyze.py --out results/redisraft-rq2-fresh-20260913/analysis-repeat-NEW
```

`REPORT.md` contains conclusions and selected numerical comparisons. `TABLES.md` contains every returned predicate with metrics for its most frequent recorded diagnosis and source excerpts for every PRED site. The CSV retains every label rather than just the dominant one. Native groups, metrics, cohort ledgers, observations, source snapshots, and stdout/stderr are preserved under each run directory.
