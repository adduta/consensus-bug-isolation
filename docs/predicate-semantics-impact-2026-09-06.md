# PBFT predicate semantics repair and impact comparison

## Changes

- All six wire-message classes now compare immutable canonical JSON bodies, excluding only the outer replica-id. Dictionary key order is normalized; proof list order, nested replica IDs, checkpoint proofs and missing/default distinctions are retained. This deliberately avoids assuming proof lists are unordered. ReplicaCommit identity now includes timestamp.
- The evaluator records sender sets separately. Left senders precede the current receipt; right senders include it. Parsed messages are never mutated by evaluation.
- Client replies are retained in `client:<identity>` streams, or `client:unknown` when no identity is logged. Only integer replica IDs 0-3 participate in mining/tolerance. Local commits remain local replica events, an explicit extension beyond network messages. Reply predicates remain in the fixed vocabulary for comparison but are unobserved in replica mining. No separate client mining method is claimed.
- Report aggregation excludes unobserved predicates rather than counting them as false. Observation still requires only one replica; truth requires strictly more true-observing replicas than tolerance.
- PBFT predicate-cache version is `body-observer-v2-outcomes-v2`; aggregate/report names include `observed-v2`. Old caches and historical outputs were preserved. Comparison caches were freshly recomputed in an isolated directory.
- Bug classifiers and binary outcome rules were not changed by this repair.

## Ordering limitation

The available repository search found no matching Java/harness source. The parser still uses archived send-record order after applying logged delivery losses/mutations. It has NOT been established that this equals receive order. No sort by round/view/sequence was introduced. Reconstructed-stream tests validate evaluator ordering, not the harness's delivery semantics. Exact receipt-order fidelity remains an evidence gap.

## Experiment

Question: do the repaired semantics change ISOLATION observations and grouping on identical logs and labels?

Deterministic SHA256(path) selection: two successful and two failing runs per campaign, 14 campaigns, 56 total runs and 28 failures. This is a deliberately balanced exploratory cohort, not the natural full-corpus distribution. No predicate results were used in selection. Failure labels overlap. Full current grammar: 39,728 predicates, 0-3 assertions, inner thresholds 1-4; 4 outer tolerances (0-3), up to 158,912 run-level features. No reduced predicate vocabulary was used.

Before evaluation executes the preserved pre-edit loop and PBFT adapter, not an approximation based on historical result caches. Fixed evaluation calls the production evaluator. The intermediate variant uses fixed message/evaluator/observer semantics but preserves the old all-runs statistical context. All variants use the repository's Increase/Importance rules and greedy removal, with deterministic lexical ties. The comparison grouping implementation is tested against the repository grouping backend. Reference labels are used only after selection for evaluation.

| Variant | Groups | Unassigned failures | Macro F1 |
|---|---:|---:|---:|
| Before | 3 | 0 | 70.0% |
| Fixed bodies/evaluator/observers, old context | 5 | 0 | 51.1% |
| Complete repair | 6 | 0 | 64.4% |

Macro F1 is the average over supported labels, choosing the best-F1 assigned group independently for each label (many-to-one matching). It is descriptive on the same cohort used for mining, not held-out generalization. A label with only one example is particularly unstable.

| Label | Support | Before F1 | Complete repair F1 |
|---|---:|---:|---:|
| Agreement Violation | 7 | 66.7% | 46.2% |
| Execution Timeout | 14 | 81.5% | 81.5% |
| Operation Corruption | 13 | 91.7% | 63.2% |
| Unclassified Error | 0 | 0.0% | 0.0% |
| View-Change Fault | 1 | 40.0% | 66.7% |

All 56 runs changed at least one per-predicate observer mask. Across run/predicate pairs, 395,918 observation masks and 117,999 truth masks changed. These count different node bitmasks, not necessarily a change in run-level truth at every tolerance. The first selected predicate and its 13 assigned runs are identical before/after the complete repair; subsequent grouping differs. Reference labels and raw input hashes were verified unchanged. Execution completed successfully in 210 seconds; no selected run was omitted.

The decrease in macro F1 does not justify retaining incorrect semantics. These results establish impact of the combined repairs, not a causal attribution to ViewChange equality alone. The intermediate variant separates the context correction from the other repairs. They do not establish full-corpus performance, validated defect identities, or a new final thesis result.

## Reproduction

From the repository root in PowerShell, with the existing virtual environment:

```powershell
& ./.venv/Scripts/python.exe -m scripts.compare_predicate_semantics --out results/predicate-semantics-repeat --before results/predicate-semantics-2026-09-06/before --per-stratum 2
```

The output directory must not exist. Use `--per-stratum 0` and a new output directory for a full-corpus comparison, after budgeting runtime/memory. The 56-run comparison does not regenerate all 2,800 runs or overwrite production thesis tables. The runner prints progress and preserves intermediate per-run caches if interrupted; failed/interrupted runs do not receive a success summary.

Artifacts are in `results/predicate-semantics-2026-09-06/`: before/after source snapshots, repair.patch, original commit/source manifest; comparison/cohort.json with paths, labels and input hashes; metadata.json with command, runtime/platform and source hashes; predicates.json; compressed per-run observer masks; changed-runs.json; three group/quality reports and summary.json. Source hashes were verified against the tested checkout at completion. Before refers to the dirty working tree at the start of this task, not the Git HEAD checkout.

## Verification

- Independent occurrence-based Algorithm 2 oracle versus the production evaluator on all 341 traces of length 0-4 over four sender/body combinations, for 12 predicates, evaluated twice: 8,184 predicate-state comparisons. Includes repeated object reuse and immutable input checks.
- Body/hash tests, nested proof identities, duplicate senders, threshold boundaries, observation states, tolerance boundaries, separate clients, cache-to-report integration, and grouping backend equivalence.
- Focused tests: 52 passed, 8 skipped.
- Final full test suite: 126 passed, 8 skipped, 6 known failures (four absent XRPL data checks and two stale abstract-interface expectations). Full output is saved in results/predicate-semantics-2026-09-06/pytest-full.txt.
- Scoped git diff --check passed.

## Remaining work

Verify receipt order against the exact harness; review the conservative proof-list normalization policy against protocol semantics; run the full cohort before updating thesis metrics. No new RedisRaft/XRPL experiment or client-based predicate variant was run.

## Commit and reproduction scope

The repair is committed separately from pre-existing classifier, delivery-loss and RedisRaft edits. The experiment used the saved dirty-tree versions of those prerequisites. The comparison runner now explicitly loads both `before/` and sibling `after/` snapshots so the saved experiment remains reproducible even when the current checkout has different labels or parser prerequisites. `--after` can override the fixed snapshot directory. Original metadata records the original runner; `after/scripts/compare_predicate_semantics.py` preserves that exact original source. This snapshot-loading follow-up does not alter the recorded results.

Scoped commit verification: 13 repair regression tests passed from an isolated staged checkout. Before/fixed snapshot replay of the first deterministic cohort member exactly matched both saved observer-mask caches. Archived source bytes were verified against the Git index; .gitattributes preserves them without line-ending normalization.
