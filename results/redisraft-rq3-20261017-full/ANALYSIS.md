# RedisRaft RQ3: completed fixed-cohort observation ablation

The numerical ablation is complete. ISOLATION was rerun on the same 24,968
existing executions, including 2,618 failures and 22,350 successes. No new
RedisRaft executions or labels were generated. With explicit user approval,
the rerun uses frozen per-execution predicate observations because the full
raw recordings are absent on this machine. It does not reuse old selected
groups or scores as results. Fresh raw-event witness verification is unavailable.

## Method

Three views restrict candidate endpoints against the identical recorded
true/false/unobserved states. R-N uses the four network types; R-NR adds
LogRestore; R-NRD also adds RestoreResult, LogRead and LogDecode. Application
and persistence-boundary event types remain ineligible. All views allow one
comparison and retain existing sender thresholds, physical-node tolerances,
Increase/Importance ranking, lexical catalogue order and greedy assignment.

All 22 original overlapping diagnosis labels and supports are fixed before
selection. Recorded positives remain positive. Absent labels are known
negatives only under the existing confirmed/supported evidence-status rules;
other absent diagnoses remain unknown. Successes affect ranking but are not
members of the failure groups. No single-diagnosis filtering, B-cubed or macro
scoring is used. Each label's representative group maximizes exact F1, with
earliest-rank ties; the same group supplies precision, recall, F1 and F0.5.

The original collection attempted 25,000 executions and retained 24,968 after
32 recording/artifact exclusions. This rerun introduces no further exclusions.
Unassigned failures remain part of recall denominators.

## Completed configurations

| View | Base predicates | Observer variants | Selected groups | Assigned failures | Unassigned |
|---|---:|---:|---:|---:|---:|
| R-N | 420 | 1,260 | 38 | 2,616 | 2 |
| R-NR | 633 | 1,899 | 34 | 2,618 | 0 |
| R-NRD | 2,236 | 6,708 | 5 | 2,618 | 0 |

The two network-only unassigned executions are `run_0/iter_16925` and
`run_0/iter_22449`; both remain in the fixed corpus and evaluation.
Group counts are descriptive, not an additional effectiveness measure.

## What the local observations contribute

Local events expose log-restoration state, disk-read targets and decode
observations that are not fields of network messages. R-NR selects 11
network-network, 15 network-local, seven local-network and one local-local
predicate. Every R-NRD selection involves a local event: three local-local,
one network-local and one local-network predicate. This establishes their
participation in selection; it does not establish causal or temporal precedence.

Restoration provides the clearest category-specific improvement. Its first
predicate is `LogRestore -> LogRestore where applied eq index`, with observer
condition `> 0`. The 294-member assigned group contains all 293 supported
empty-log positives and one known negative; it has no successful matches.
The selected equality describes a recorded scalar relationship, not successful
restoration or a proven explanation for an empty log.

Read/decode observations produce a broader first pattern,
`LogRestore -> LogRead where applied eq target`, with condition `> 0`.
It assigns 2,383 failures, includes positive findings from 20 of the 22
categories, and also matches 26 successful executions. It covers all 2,055
RequestVote-decode positives. This is a strong coverage result, but the pattern
does not separate those diagnoses from every other failure condition.

## Representative examples of the trade-offs

Values are percentages. These categories illustrate the findings; all 22
categories and every group are retained in the linked complete tables.

| Category | View | TP / known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---|---:|---:|---:|---:|---:|---:|
| Empty log after restoration | R-N | 61/124 | 9 | 49.19 | 20.82 | 29.26 | 38.66 |
| Empty log after restoration | R-NR | 293/294 | 0 | 99.66 | 100.00 | 99.83 | 99.73 |
| Empty log after restoration | R-NRD | 209/210 | 0 | 99.52 | 71.33 | 83.10 | 92.23 |
| RequestVote decode | R-N | 531/639 | 4 | 83.10 | 25.84 | 39.42 | 57.58 |
| RequestVote decode | R-NR | 888/972 | 1 | 91.36 | 43.21 | 58.67 | 74.71 |
| RequestVote decode | R-NRD | 2055/2369 | 14 | 86.75 | 100.00 | 92.90 | 89.11 |
| AppendEntries log write | R-N | 14/33 | 5 | 42.42 | 100.00 | 59.57 | 47.95 |
| AppendEntries log write | R-NR | 12/29 | 2 | 41.38 | 85.71 | 55.81 | 46.15 |
| AppendEntries log write | R-NRD | 14/2044 | 339 | 0.68 | 100.00 | 1.36 | 0.85 |

The drop in empty-log recall after adding read/decode events has a directly
observed assignment explanation: 84 of the 293 positives move to R-NRD round
1, while 209 move to round 2, its representative empty-log group. None is
dropped from the dataset. The membership-transition table records this split.

For AppendEntries log writes, all 14 positives enter the large R-NRD first
group. Its much lower label precision outweighs the retained recall. Therefore
fewer groups and more local predicates cannot be presented as uniform
improvement. Rare categories with one or two positives especially limit inference.

## Verification and evidence

- All 24,968 observation identities, outcomes and true/false/unobserved states
  were validated. Input and current-source hashes matched before and after.
- All 26 original source snapshots passed their recorded hashes. The native
  full vocabulary exactly matched all 6,708 saved predictor names.
- Production recursive ISOLATION, using ordinary sets, independently replayed
  all 77 rounds. Predicates, assigned members, counts, Increase and Importance
  matched the generic bitset implementation exactly.
- Reporting independently reconstructed confusion counts, denominators and
  exact best-group choices. Complete output contains 1,694 group-label score
  rows, 66 representative rows and 66 pairwise label-difference rows.
- The assignment table contains all 2,618 failures in each of the three views
  (7,854 rows), including unassigned network-only cases.
- Fixed-seed stratified evidence contains 464 examples from 361 unique
  executions. Their predicate membership was verified against the saved
  observations. These are not raw-event witnesses or an independent label review.
- Final combined checks: 96 tests passed. Existing PBFT artifacts still validate
  under the extended reporter and were not regenerated or modified.
- Full rerun: 80.984 seconds including validation, selection and production
  replay. This is provenance, not a runtime benchmark or repeated measurement.
- The SVG/PDF figure uses the complete 22-category table; its PNG preview was
  visually checked. No repository dependencies were added.

## Files

- [Complete overview, representative scores and all 77 predicates](run/report/REPORT.md).
- [Every group-label confusion matrix and score](run/report/all-group-label-scores.csv).
- [Readable full group-label tables](run/evidence/GROUP-SCORES.md).
- [Every chosen predicate and native score](run/report/predicate-catalogue.csv).
- [Every failure assignment](run/evidence/all-failure-assignments.csv).
- [All pairwise label differences](run/report/deltas.csv).
- [Positive membership transitions](run/evidence/positive-membership-transitions.csv).
- [Stratified cached membership evidence](run/evidence/stratified-membership-examples.json).
- [Production selection replay receipts](run/native-verification.json); complete
  production logs are `run/R-N-native-isolation.log`, `run/R-NR-native-isolation.log`
  and `run/R-NRD-native-isolation.log`.
- [Run provenance](run/metadata.json), [summary](run/summary.json),
  [report verification](run/report/verification.json), and
  [supplement verification](run/evidence/verification.json).
- [Vector figure](run/evidence/scores.svg) and [PDF figure](run/evidence/scores.pdf).

Full group memberships and full-corpus failure matches are in `run/R-N.json`,
`run/R-NR.json` and `run/R-NRD.json`. Source snapshots, configuration and the
fixed cohort inventory are retained beside them. The source observation file
remains an immutable existing input; it is not a disposable temporary cache.

## Reproduce

Run from the repository root with fresh output paths. The required immutable
observation source is pinned by path and SHA-256 in the configuration. The
evidence bundle includes results and code, not a duplicate of that source data.

```powershell
.venv/Scripts/python.exe -B -u scripts/run_redisraft_ablation_study.py --config configs/redisraft-rq3-ablation.json --out results/redisraft-rq3-REPEAT/run
.venv/Scripts/python.exe -B scripts/report_ablation_study.py --run results/redisraft-rq3-REPEAT/run
```

Supplementary tables and figures require a Python environment with ReportLab
when `--figures` is supplied; without that flag only the standard library is used.

```powershell
& 'C:\Users\carut\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -B scripts/summarize_redisraft_ablation.py --run results/redisraft-rq3-REPEAT/run --seed 20261017 --figures
```

## Limits of the conclusion

This is a deterministic retrospective analysis of one fixed corpus and grammar.
Labels describe overlapping observed effects and caller paths under heuristic
evidence rules. It supplies no new causal intervention, held-out campaign,
independent label adjudication or significance claim. Cached states cannot
establish whether the selected local events preceded failure or occurred in
diagnostic callbacks afterward. Assigned-group precision excludes successful
matches and previously assigned failures; it is not standalone diagnostic
accuracy. These limits apply even when a category has high F1.
