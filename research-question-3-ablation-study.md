# Research question 3: event ablation study

## 2026-10-25: Three-view raw-recording rerun completed

User requested rerunning RedisRaft RQ3 directly from restored raw recordings.
Added `scripts/run_redisraft_raw_ablation.py` and the frozen raw-input config
`configs/redisraft-rq3-raw-ablation.json`. The original 24,968-case cohort,
2,618 failures, 22 overlapping labels, one-comparison bound and candidate
vocabularies remain unchanged. No supplements, run 2 or PRED are included.

Each original raw history is validated and evaluated with the full native
catalog, then its freshly computed states are restricted to each candidate
vocabulary. Histories are not filtered differently between views. Projection
equivalence passed synthetic native tests and six real-raw comparisons on a
successful and a failing execution. All 58 targeted tests and the eight-case
raw smoke passed. These are implementation checks, not final study results.

Completed full command (fresh output):

```powershell
.venv/Scripts/python.exe -B scripts/run_redisraft_raw_ablation.py --config configs/redisraft-rq3-raw-ablation.json --out results/redisraft-rq3-raw-20261025-full/run --workers 6
```

Metadata records `input_mode=raw_schema5_recordings`, raw/label/validation/archive
hashes, source snapshots and the exact command/environment. Newly generated
states are retained as output, alongside every selected predicate, membership,
score, native ordinary-set replay and raw event-pair witness. Historical results
are used only after selection for comparison. Final tables/independent witness
checks/compact evidence are produced by `scripts/finalize_redisraft_raw_ablation.py`.
Final status: **passed**. All three view JSON files have exactly the same SHA256
as the October 17 results: 38/34/5 groups, with 2/0/0 unassigned failures. Every
one of the 77 chosen predicates, memberships, selection-time counts/scores and
1,694 group/category score rows is reproduced. All 66 representative-group rows
and 7,854 failure/view assignments are retained. The raw-recomputed full-catalog
observation contents are byte-identical after decompression to the old input,
with SHA256 `51031ec1101b9c76ef76694dac40a81ee6ab82d40f1aa267d4cc095fc9b52e7e`.
The old observation file was read only in post-selection verification.

Every selected round has an assigned raw event-pair witness. All 152 exported
assigned/successful witness roles passed independent occurrence-pair evaluation
and literal source-file/line verification. Production ordinary-set ISOLATION
reproduced every bitset selection round, and the reporter independently verified
all denominators and representative-group choices. The shared report's one
PBFT-specific ordering sentence was corrected for this raw RedisRaft output,
with before/after report hashes; no score or table value changed.

Results and full evidence index:
`results/redisraft-rq3-raw-20261025-full/run/RAW-REPORT.md`.
Machine receipt: `raw-reproduction-verification.json`. Fresh raw observations,
all selected predicates, complete group/label tables, all assignments and raw
witnesses remain in that run directory. The compact evidence ZIP has 69 verified
payloads, 755,242 bytes, SHA256
`0b29ea5805abc6da342e2b2b4be033041c95914a9e9670276697fa6673bc687d`.
It excludes the raw dataset and duplicate full observation output, both retained
separately. Historical inputs/results remain unchanged; no data was deleted.

## 2026-10-25: Original RedisRaft raw recordings restored and verified

User restored schema-5 bundles under `redisraft/local-events/` and requested a
raw-data correctness audit of the thesis ISOLATION result. Scope was narrowed
explicitly to ISOLATION; PRED was not executed. The historical run-1 cohort stays
at 24,968 executions / 2,618 failures; supplemental completion cases and run 2
were not added.

All 335,860 run-1 bundle payloads and 334,017 historical artifact hashes match.
The original campaign was extracted into a fresh directory. Full relabelling
produces the identical labels SHA256, and native ISOLATION recomputed all 6,708
predicate states for every case directly from raw network/local streams. The
resulting observations are byte-identical after decompression to the frozen
input used by RQ3. All five full-vocabulary predicates/groups, assignments,
selection-time counts/scores and 110 per-category score rows match. Independent
all-candidate maxima, full collection validation and 152 raw witness cases
(760 predicate checks) pass. No original result or input was rewritten.

Evidence: `results/redisraft-rq2-raw-verification-20261025/REPORT.md` and
`isolation-verification-r2.json`. The first checker attempt is preserved: it
stopped on platform-specific directory separators in artifact-map keys, while
all hashes and result comparisons matched. Normalizing only those separators
resolved the audit-format difference; no experiment was rerun to fix it.
Both attempts and the gzip content comparison remain available.

## 2026-10-24: RQ3 Git package prepared

Prepared the RQ3 code, configurations, tests, study/writing documentation and
compact evidence for a focused commit. Included prerequisite PBFT semantic
identity, observed-effect labels and lexical tie handling used by the recorded
study. New entry point for artifact users: `docs/rq3-reproduction.md`.
The working-tree handoff contains unrelated XRPL/cleanup sections; only the
RQ3/prerequisite sections are selected for the commit. XRPL inspection files,
raw datasets, unrelated historical outputs and the RQ1/RQ2 table generator
remain outside its scope.

PBFT evidence is committed as its compact complete result directory. RedisRaft
readable reports/selections accompany the existing 1.38 MiB evidence archive,
which preserves the full and repeat cohorts, assignments, source snapshots,
figures and receipts. Large duplicate unpacked files remain local. Added scoped
Git attributes to preserve exact frozen evidence bytes across line-ending modes.
Historical results and their metadata were not changed.

Verification: 155 targeted tests passed; 8 absent-legacy-fixture tests skipped.
Independent reporting checks passed for all five protocol/configuration result
files. ZIP integrity and all 72 payload hashes passed; the three RedisRaft
full/repeat result JSON files remain byte-identical. No new protocol executions
or study selection run was performed to prepare this commit.
The documented archive restore, report regeneration and deterministic repeat
verification commands also passed in a fresh temporary folder.

## 2026-10-21: Four obsolete RedisRaft intermediates removed

On explicit user instruction, deleted exactly four older files totalling
4,745,295,685 bytes (4.42 GiB of logical file sizes): the unfinished two-comparison
`read-decode/observations.jsonl.gz`, the September 6 runs-2/5 `pred-features.jsonl`,
the September 14 decode pilot's `processed/all/observations.jsonl`, and the
September 6 two-comparison `data/features.jsonl`. Exact paths, sizes and pre-delete
SHA-256 hashes are in
`results/obsolete-redisraft-intermediates-cleanup-20261021/manifest.json`.
No raw data, labels, catalogues, final groups, scores, tables or source snapshots
were deleted. Verified all five required RedisRaft RQ3 input hashes and the
current PRED observation hash against saved provenance before and after deletion.
The deleted files are not inputs to the current thesis analysis workflows.
Historical analyses that read these intermediates need regeneration; the
unfinished local-event two-comparison observations cannot currently be rebuilt
from their missing raw recordings. No experiments were rerun. C: reported
34.66 GiB free immediately afterward; logical sizes are not a measurement of
physical space reclaimed.

## 2026-10-21: Disposable cache cleanup

The user clarified that cleanup should target PBFT/RedisRaft run caches.
Removed another 16,803 files (101,641,157 bytes): 16,800 regenerable PBFT
per-execution `.npz` observation caches from the two client-observer studies,
full-omissions study and full-repair repeat; and three redundant RedisRaft
worker-benchmark `observations.jsonl.gz` copies. The four worker benchmark
files had identical decompressed SHA-256
`ff92beb4949e65138c3f7f94c6caa69f69c20642be33313c330dbf0d30f365f3`;
the `trial-1-workers-3` copy remains. Container hashes differed because the
gzip files differ, so comparison used decompressed content. Benchmark timing
results and metadata remain. Receipt: `results/run-cache-cleanup-20261021/manifest.json`.
All 2,800 PBFT raw input files were present before and after cleanup; cohort
manifests, source snapshots and analysis results remain for regenerating caches.
The five RedisRaft RQ3 required input hashes were verified before and after.
No final RQ3 result, unique RedisRaft observation input or raw log was removed.
Analysis/audit commands that read the deleted PBFT caches require regeneration
first. No experiments were rerun during cleanup.

At the user's request, removed only 41 disposable cache files (201,028 bytes):
test predicate caches, project Python bytecode and pytest cache contents.
Exact paths and sizes are recorded in `results/cache-cleanup-20261021/manifest.json`.
Deletion used individually resolved, untracked files within this workspace,
rejecting reparse points and predicate caches outside verified test directories.
Preserved raw data, results, tables, evidence, source snapshots and observation
inputs. All five RedisRaft RQ3 required inputs matched their recorded SHA-256
hashes before and after cleanup. No experiments were rerun.

## 2026-10-18: Reframe findings around diagnostic grouping and effect hints

The user clarified that success means useful separation/concentration of
recorded labels and a logically interpretable effect hint for investigation.
Uniform root-cause identification is not the evaluation target. This is a
writing clarification; metrics, observations, labels, ranking and results
remain unchanged. Do not introduce a new hint-quality score or imply measured
debugging-time gains.

Added `docs/thesis/rq3-findings.md`, a combined PBFT/RedisRaft findings draft.
It leads with coverage/concentration gains and interpretable local-state
relationships, explains specific versus broad hints, retains the recorded
regressions/unknown denominators and places causal/timing scope in a short
limitations discussion. Updated the existing PBFT LaTeX fragment in place
(`docs/thesis/rq3-pbft.tex`) to use the same framing. Its complete numerical
table and method are unchanged. Frozen experimental artifacts and evidence
archives are not edited or regenerated. No experiments are rerun.
Verification: the combined draft's 38 reported percentage values match saved
scores; the cited RedisRaft leading-group sizes and zero successful restoration
matches were checked. PBFT LaTeX braces, environments and the internal table
reference remain balanced. The fragment was not compiled within the full thesis.

## 2026-10-17: Deterministic full rerun verified

In response to the user's reproducibility concern, executed the same full
RedisRaft ablation again in a fresh output directory. No new RedisRaft
executions, labels or observation extraction. The immutable observation input,
configuration and analysis-source hashes match the first run exactly.

```powershell
.venv/Scripts/python.exe -B -u scripts/run_redisraft_ablation_study.py --config configs/redisraft-rq3-ablation.json --out results/redisraft-rq3-20261017-repeat/run
.venv/Scripts/python.exe -B scripts/verify_ablation_repeat.py --first results/redisraft-rq3-20261017-full/run --second results/redisraft-rq3-20261017-repeat/run --out results/redisraft-rq3-20261017-repeat/repeat-verification.json
```

Verification **passed**: R-N.json, R-NR.json and R-NRD.json are byte-identical,
including every predicate, rank, assigned/full failure membership, unassigned
case, count, native ranking score, per-group label metric and representative
group. All 77 rounds per run match. Config, cohort and native production replay
receipts are also byte-identical. Summary values match apart from elapsed time
(80.984 vs 60.969 seconds); execution timestamps and output paths naturally
differ. Text logs can display set members in a different order without changing
structured group memberships. This is reproducibility verification, not a
runtime benchmark or an additional independent dataset.

Added `scripts/verify_ablation_repeat.py`, which refuses comparison of the
same directory, incomplete/smoke runs, changed inputs/sources or any differing
deterministic result. Original study outputs and the first evidence archive
remain unchanged. Repeat logs/metadata/results and the explicit verification
receipt are retained under `results/redisraft-rq3-20261017-repeat/`.

## 2026-10-17: RedisRaft ablation completed

Completed on the unchanged 24,968-execution / 2,618-failure cohort using the
explicitly approved frozen observation input. No new executions or labels.
Full findings, limitations, evidence index and reproduction:
[RedisRaft analysis](results/redisraft-rq3-20261017-full/ANALYSIS.md).

| View | Base predicates | Observer variants | Groups | Assigned | Unassigned |
|---|---:|---:|---:|---:|---:|
| R-N | 420 | 1,260 | 38 | 2,616 | 2 |
| R-NR | 633 | 1,899 | 34 | 2,618 | 0 |
| R-NRD | 2,236 | 6,708 | 5 | 2,618 | 0 |

All 77 rounds exactly match independent production recursive ISOLATION replay.
The report independently verifies confusion counts and exact best-group choices.
The full rerun took 80.984 seconds; all input/source hashes remained unchanged.
Tables retain all 22 categories, 1,694 group-label rows, 66 best-group rows,
66 pairwise difference rows, all 77 chosen predicates/native scores and 7,854
failure/view assignments. JSON files retain full assigned/standalone failure
memberships and unassigned IDs. Fixed-seed sampled evidence checks 464 cached
predicate memberships from 361 unique executions. Fresh raw-event witness
verification is unavailable and is not claimed.

Key observations: empty-log F1 is 29.26/99.83/83.10% across R-N/R-NR/R-NRD;
RequestVote-decode F1 is 39.42/58.67/92.90%. Full read/decode's first group
contains 2,383 failures and positive findings from 20 categories; lower group
count is not uniform diagnostic improvement. AppendEntries-write F1 falls
59.57/55.81/1.36%. Of the 293 empty-log positives in R-NR round 1, 84 move to
R-NRD round 1 and 209 to round 2. State these assignment effects and precision/
recall trade-offs; do not infer event timing, cause or debugging-time benefit.

Final implementation changes:

- `src/analysis/ablation_redisraft.py`: native schema-5 candidate views and
  boot-local evaluation/witness support, tested on synthetic streams. Full
  study uses saved observations, not fresh event evaluation.
- `scripts/run_redisraft_ablation_study.py`: pinned saved-input validation,
  streaming aggregation, native selection, all memberships/label scores,
  independent ordinary-set production replay and immutable provenance.
- `configs/redisraft-rq3-ablation.json`: preselection views, all original label
  supports and exact input hashes, common one-comparison bound.
- `src/analysis/ablation.py`: export TN in addition to existing TP/FP/FN;
  no change to selection or score formulas.
- `scripts/report_ablation_study.py`: arbitrary labels/views, all pairwise
  differences, full confusion counts and every selected round in Markdown/CSV.
  Existing PBFT outputs remain readable and unchanged.
- `scripts/summarize_redisraft_ablation.py`: complete readable group-label
  tables, all assignments, positive transitions, fixed-seed verified cached
  membership examples, SVG/PDF scientific figure and a separate receipt.
- `tests/test_ablation_redisraft.py` and extended report tests: malformed
  inputs, native catalogue/boot semantics, observer counting, no history
  mutation, ordinary-set replay and three-view multi-label output.
- `HANDOFF.md`: current state and limitations. No XRPL implementation/run.

Executed post-analysis commands:

```powershell
.venv/Scripts/python.exe -B scripts/report_ablation_study.py --run results/redisraft-rq3-20261017-full/run
& 'C:\Users\carut\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -B scripts/summarize_redisraft_ablation.py --run results/redisraft-rq3-20261017-full/run --seed 20261017 --figures
.venv/Scripts/python.exe -B -m pytest -q tests/test_ablation.py tests/test_ablation_report.py tests/test_ablation_review.py tests/test_ablation_redisraft.py tests/test_redisraft_local_v5.py tests/test_redisraft_grammar.py tests/test_redisraft_receipts.py tests/test_pbft_paper_baseline.py tests/test_pbft_ties.py --basetemp tmp/rq3-combined-20261017-tests --tb=short
```

Final combined tests: **96 passed**. Independent read-only validation of both
existing PBFT result files also passed under the extended reporter. The
ReportLab SVG/PDF figure includes all 22 categories; its 1,800-pixel PNG preview
was rendered using bundled Node/Sharp and visually checked. No dependency was
added. A compact evidence bundle and SHA-256 artifact manifest accompany the
full output. It does not duplicate the existing observation-input cache.

The preparation history below records the corrected scope misunderstanding;
the original PBFT-only scope later in this file is historical.

The user authorized the RedisRaft study with full retained tables, selection
rounds, memberships and evidence. Preparation preserves all existing results.
The user approved three views at a common one-comparison bound and explicitly
approved rerunning ISOLATION from the complete saved observations. The user clarified
that "rerun everything" means rerun ISOLATION on the existing dataset, explicitly
without generating new RedisRaft executions. The earlier interpretation of a
fresh collection was incorrect and is superseded. Do not build a collection
environment or launch a fuzzer. Recompute selection on the same fixed cohort;
do not substitute older campaigns. Observation extraction is not rerun. The recorded raw location
`C:/modelfuzz_artifact/results/local-events-integration-20260915/isolation_local_events_run_1/run`
does not exist on this machine. No alternative cohort or fresh labels will be
substituted. The incomplete two-comparison cache cannot represent the full study.

Reporting has been extended to arbitrary protocol label sets, three or more
views, all pairwise per-label differences, explicit FP/FN counts and a complete
Markdown table of selected predicates in every round. Existing PBFT results
remain immutable. RedisRaft figures are not routed through the PBFT-specific
figure layout. Further implementation/commands/results will be recorded below.

Preparation verification (2026-10-17):

```powershell
.venv/Scripts/python.exe -B -m pytest -q tests/test_ablation.py tests/test_ablation_report.py --basetemp tmp/rq3-redisraft-preparation-20261017 --tb=short
```

Result: 26 passed, including a three-view/six-label report with unknown statuses.
No RedisRaft analysis or collection was started by these tests.

Environment inspection: Docker Desktop was installed but stopped; Ubuntu WSL
was also stopped. Sandbox WSL inspection failed with E_ACCESSDENIED; the same
read-only check outside the sandbox succeeded. Started installed Docker Desktop
with `Start-Process -WindowStyle Hidden`. The available images/containers belong
to a different project; no RedisRaft/ModelFuzz image is installed. No harness
checkout was found in the inspected Windows/Ubuntu project locations. Existing
containers were not changed or stopped. The source overlays and validation tests
are retained in the historical repository, but the external original harness
checkout is absent. Fresh generation therefore requires environment restoration.

Pinned official artifact: https://zenodo.org/records/15761960 (v2), source archive
`modelfuzz_src.zip`, 140720215 bytes, publisher MD5
`8ff99a8909efe2d359e12ebe816213cd`. Download goes to
`cache/rq3-redisraft-artifact-15761960/` with an independent SHA-256 receipt after
verification. This is source/environment recovery, not reuse of experiment
results. Approximately 19.7 GB of host disk was free before the download.
No Docker artifact was downloaded, no build was started and no collection was
launched. The source download and collection setup are outside the clarified
scope and will not be used for this rerun.
The task-created source-download directory was subsequently removed after
preserving its checksum receipt in the preflight evidence. The resolved cleanup
target was verified to remain inside this workspace. No existing input or
historical observation cache was deleted.

`src/analysis/ablation_redisraft.py` prepares a native schema-5 backend that
restricts candidate endpoints while retaining complete node/boot histories.
It supports the existing one/two-comparison bounds and native physical-node
observer aggregation. It is validated against the native grammar and observer
semantics, but raw-event replay on this full cohort remains unavailable.

### Approved RedisRaft rerun design and commands

Input: the complete existing schema-5 corpus, 24,968 executions (2,618 failures
and 22,350 successes). Freeze all 22 overlapping diagnoses, original
known/unknown rules and supports in `configs/redisraft-rq3-ablation.json` before
selection. No relabelling or single-diagnosis restriction.

- R-N: AppendEntries, AppendEntriesResp, RequestVote, RequestVoteResp.
- R-NR: the same network types plus LogRestore.
- R-NRD: the same types plus RestoreResult, LogRead and LogDecode.
- One comparison in every view; unchanged sender thresholds, node tolerances,
  Increase/Importance, greedy assignment and native catalogue tie order.
- LogApply/LogPersist stay ineligible. Restrict candidate endpoints against
  the same saved true/false/unobserved states. No prior selected groups or
  scores are used as results.
- Per-label precision, recall, F1/F0.5 use the exact highest-F1 group, earliest
  exact tie, and the same representative group for every metric. Export full
  TP/FP/FN/TN and known/unknown denominators. No B-cubed or macro scores.
- Independently replay production recursive ISOLATION with ordinary sets and
  compare every predicate, membership, count, Increase and Importance exactly.
- Verify pinned inputs, all 26 original source snapshots, saved record
  identities/outcomes, native catalogue identity, original supports and current
  source/input stability. No new observation caches are generated.

New runner: `scripts/run_redisraft_ablation_study.py`. Refuses incomplete or
modified sources, invalid indices, missing/duplicate observations, changed
cohort/support, and existing output directories. Raw-event witnesses cannot be
freshly verified; saved membership examples are explicitly distinguished.

```powershell
.venv/Scripts/python.exe -B -m pytest -q tests/test_ablation.py tests/test_ablation_report.py tests/test_ablation_redisraft.py tests/test_redisraft_local_v5.py tests/test_redisraft_grammar.py --basetemp tmp/rq3-redisraft-20261017-final-tests --tb=short
.venv/Scripts/python.exe -B -u scripts/run_redisraft_ablation_study.py --config configs/redisraft-rq3-ablation.json --out results/redisraft-rq3-20261017-smoke/run --limit 28
.venv/Scripts/python.exe -B -u scripts/run_redisraft_ablation_study.py --config configs/redisraft-rq3-ablation.json --out results/redisraft-rq3-20261017-full/run
```

Tests: **64 passed**. Native grammar/boot semantics, unchanged histories,
unobserved vs false states, invalid indices, singleton selection and production
replay are covered. All 26 original source snapshot hashes match. The 6,708-name
native full catalogue exactly matches the saved input vocabulary. The 28-case
smoke has three failures, all assigned in every view (2/2/1 groups). All 24,968
saved observation rows are validated even for the smoke. Smoke source snapshots
predate explicit TN export; the final version adds TN without affecting scores.
Stdout/stderr for both commands is retained in each parent `execution.log`.
Full-run results and post-analysis interpretation will be recorded below.

## Scope and decisions

Started: 2026-10-14. Branch: `research-question-3-ablation-study`, created from
`codex/redisraft-root-cause-labels-v22` at `b3023e5a4b207f87a2e457f315e30528813ab774`.

Implement and run PBFT only. Provide reusable event eligibility, native-score
selection and per-label reporting for future protocol backends. RedisRaft and
XRPL studies are not started. Preserve all pre-existing working-tree changes.

The two PBFT configurations are P-N (five network event types) and P-NC (those
events plus ReplicaCommit), both with at most three comparisons, sender
thresholds 1-4, and the existing four observer tolerances. Keep all 2,800
recordings, binary outcomes, overlapping labels, histories, equality, and
historical evaluator semantics unchanged. Restrict candidate event pairs only.
Do not change the protocol classes, parser, labels, or production ranking.
Separate application and persistence-boundary events are outside this study.
The user explicitly waived the proposed common-predicate state-equivalence check.

User decisions on 2026-10-14:

- Retain compact JSON/CSV results, figures, provenance and selected witnesses;
  remove large temporary observation caches. Streaming aggregation is preferred
  when it avoids creating those caches at all.
- Select each label's representative group by exact count-based maximum F1;
  ties select the earliest group. This reporting rule does not affect ranking.

## Implementation log

- `src/analysis/ablation.py`: generic immutable event views, native-catalog
  eligibility filtering, streamed aggregation, native Increase/Importance
  selection with exact membership bitsets, and overlapping per-label metrics.
  Observation vectors and adapter-owned tie rules avoid assuming PBFT's
  observer topology in the reusable layer.
- `src/analysis/ablation_pbft.py`: native PBFT catalogs restricted by endpoint
  event type. All history events remain in the evaluator; fresh message copies
  prevent its historical peer mutation from leaking between views. Selected
  predicates can be replayed for local ordered-pair witnesses.
- `scripts/run_ablation_study.py`: PBFT-only configurable runner, fixed-cohort
  outcome/support guards, bounded worker queue, streaming aggregation, immutable
  input/source hashes, exact selection outputs, witnesses and source snapshots.
- `configs/pbft-rq3-ablation.json`: the two agreed event views and existing
  cohort counts, label supports, and three-comparison bound.
- `tests/test_ablation.py`: native-selection differential test, candidate-only
  restrictions, label uncertainty/overlap and exact reporting ties, input
  validation, unchanged history input and concrete local-predicate witnesses.
- `scripts/report_ablation_study.py`: independent per-label count/denominator
  and exact best-group validation, reproducible CSV and LaTeX tables, per-label
  percentage-point differences, selected-predicate family reporting, and an
  optional SVG chart using the bundled ReportLab chart library. No dependencies
  were added to the repository environment. Reports refuse incomplete runs and
  existing output directories.
- `tests/test_ablation_report.py`: deliberate corruption of counts, scores,
  category coverage and standalone failure memberships is rejected by reporting.
- `tests/test_ablation_review.py`: stratified sampling retains existing labels
  and refuses modified raw inputs.
- `scripts/review_ablation_witnesses.py`: fixed-seed (20261014) label-stratified
  review evidence for each representative group. Inspect all assigned members
  for groups of at most five; otherwise sample up to three positives and three
  known negatives, plus a saved successful match. Verify input/source hashes;
  retain existing labels and distinguish examples from causal adjudication.

## Verification and experiments

Initial focused verification:

```powershell
.venv/Scripts/python.exe -B -m pytest -q tests/test_ablation.py tests/test_pbft_paper_baseline.py tests/test_pbft_ties.py --basetemp tmp/rq3-pytest-20261014-1 --tb=short
```

Result: 28 passed. The first attempt without `--basetemp` had 25 passes and
three setup errors because pytest could not create its sandbox-default temporary
directory. No failed test assertion was hidden; the workspace-local rerun passed.

Smoke command (stdout/stderr in `results/pbft-rq3-20261014-smoke/execution.log`):

```powershell
.venv/Scripts/python.exe -B -u scripts/run_ablation_study.py --config configs/pbft-rq3-ablation.json --out results/pbft-rq3-20261014-smoke/run --workers 2 --limit 28
```

Completed on 28 evenly spaced existing logs, including five failures. Both arms
assigned all five failures. P-N has 14,184 bases / 56,736 tolerance variants;
P-NC has 28,792 bases / 115,168 variants. Input and source hashes verified.
This is a smoke result, not the full evaluation. No observation caches were
created. The runner drops completed observation payloads after aggregation.

Broader verification:

```powershell
.venv/Scripts/python.exe -B -m pytest -q tests/test_ablation.py tests/test_pbft_paper_baseline.py tests/test_pbft_ties.py tests/test_pbft_protocol.py tests/test_pbft_effect_labels.py tests/test_pbft_operand_fields.py tests/test_pbft_semantic_identity.py tests/test_pbft_view_outcomes.py tests/test_pbft_delivery.py --basetemp tmp/rq3-pytest-20261014-2 --tb=short
```

Result: 87 passed, eight skips for absent legacy fixtures. The native PBFT
evaluator, protocol class, parser and labels are not edited by this study.

Full PBFT evaluation completed, with stdout/stderr retained:

```powershell
.venv/Scripts/python.exe -B -u scripts/run_ablation_study.py --config configs/pbft-rq3-ablation.json --out results/pbft-rq3-20261014-full/run --workers 8
```

Log: `results/pbft-rq3-20261014-full/execution.log`. All 2,800 logs and original
labels were retained, including 420 failures and 2,380 successes. There were no
excluded inputs or failed workers. Input and analysis-source hashes verified
after execution. Elapsed time was 881.782 seconds, including deterministic
witness extraction; this is provenance, not a performance benchmark. Python
3.12.14, NumPy 2.2.6, Windows, eight observation workers. No observation caches
were created, so there are no large temporary matrices to delete.

Reporting verification: seven independent report-validation tests passed. The
smoke SVG chart was generated with bundled ReportLab; a transparent background
made dark text hard to inspect in the image preview, so the chart now has an
explicit white background. Two headless Edge preview attempts returned without
a screenshot; their workspace-local profiles were safely removed. Bundled Sharp
successfully rendered the SVG for preview without adding project dependencies.
These presentation attempts did not rerun or modify any observation analysis.

Final verification:

```powershell
.venv/Scripts/python.exe -B -m pytest -q tests/test_ablation.py tests/test_ablation_report.py tests/test_ablation_review.py tests/test_pbft_paper_baseline.py tests/test_pbft_ties.py tests/test_pbft_protocol.py tests/test_pbft_effect_labels.py tests/test_pbft_operand_fields.py tests/test_pbft_semantic_identity.py tests/test_pbft_view_outcomes.py tests/test_pbft_delivery.py --basetemp tmp/rq3-pytest-20261014-final --tb=short
```

Result: **98 passed, 8 absent-legacy-fixture skips**. This also checks that
positive-Increase singleton groups remain selectable at zero Importance, and
that an unobserved success does not become negative evidence.

## Completed PBFT results

| View | Base predicates | Observer variants | Selected groups | Assigned failures | Unassigned |
|---|---:|---:|---:|---:|---:|
| P-N: network only | 14,184 | 56,736 | 26 | 420 | 0 |
| P-NC: network + ReplicaCommit | 28,792 | 115,168 | 19 | 420 | 0 |

All scores below are percentages. The same highest-F1 group supplies all four
scores; exact count-based F1 ties use earliest rank. Group precision uses newly
assigned failures, not successful matches or previously assigned failures.

| Category | Support | View / rank | TP / assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---|---:|---:|---:|---:|---:|
| Operation Corruption | 45 | P-N / 4 | 19/19 | 100.00 | 42.22 | 59.38 | 78.51 |
| Operation Corruption | 45 | P-NC / 2 | 44/59 | 74.58 | 97.78 | 84.62 | 78.29 |
| Split Brain | 46 | P-N / 4 | 16/19 | 84.21 | 34.78 | 49.23 | 65.57 |
| Split Brain | 46 | P-NC / 2 | 42/59 | 71.19 | 91.30 | 80.00 | 74.47 |
| Timeout after View Change | 366 | P-N / 1 | 150/150 | 100.00 | 40.98 | 58.14 | 77.64 |
| Timeout after View Change | 366 | P-NC / 1 | 150/150 | 100.00 | 40.98 | 58.14 | 77.64 |
| Agreement Violation in Later View | 8 | P-N / 7 | 3/5 | 60.00 | 37.50 | 46.15 | 53.57 |
| Agreement Violation in Later View | 8 | P-NC / 12 | 2/2 | 100.00 | 25.00 | 40.00 | 62.50 |

Unclassified Failure has zero support and is unscored in both arms. All PBFT
label statuses are known; no unknown cases are removed from denominators.

| Category | Precision change (pp) | Recall change (pp) | F1 change (pp) | F0.5 change (pp) |
|---|---:|---:|---:|---:|
| Operation Corruption | -25.42 | +55.56 | +25.24 | -0.22 |
| Split Brain | -13.02 | +56.52 | +30.77 | +8.89 |
| Timeout after View Change | 0.00 | 0.00 | 0.00 | 0.00 |
| Agreement Violation in Later View | +40.00 | -12.50 | -6.15 | +8.93 |

The P-NC arm independently reproduces all 19 current-thesis predicate strings,
assigned/full failure counts, successful/false counts, and all assigned label
counts recorded in RESEARCH.md. Increase and Importance agree within 1e-9,
matching the printed reference precision. The read-only reference audit is
retained as `run/verify_reference.py` and `run/reference-verification.json`.

## Interpretation and witness evidence

**Operation Corruption and Split Brain:** the network-only best group compares
two proposals and contains 19 failures, all OC and 16 SB. With ReplicaCommit,
the dominant content-related group compares an earlier proposal to a later
local commit at the same view and sequence, using earlier operation_first !=
later operation_second. Its 59 assigned failures include 44 OC and 42 SB.
Higher F1 is driven by much greater recall with lower precision. For OC, the
precision-sensitive F0.5 actually decreases slightly; do not describe a uniform
improvement across all measures. OC and SB still share a group, rather than
being independently separated.

**What the local event adds:** predicates can refer to the recorded local
commit outcome, which a network Commit message alone does not establish.
However, the selected cross-operand comparison is not necessarily a difference
between the proposed operation and the committed operation. In sampled positive
cases, both events can carry the same asymmetric operation, such as (1,2), while
the earlier first operand differs from the later second operand. This is a
workload-dependent relationship against normally equal operands. Do not write
that every witness proves an operation changed between proposal and commit.
The predicate also has known-label-negative and successful matches.

Concrete sampled evidence is retained, including:

- `tests-D0-C1-ss/out108.txt`: at node 3, proposal and local commit both contain
  (1,2), at view 0 / sequence 1. This supports local commitment of the asymmetric
  operation, not a proposal-to-commit value change.
- `tests-D2-C1-as/out48.txt`: a successful match compares proposal (2,2) and
  local commit (1,1), at view 3 / sequence 2. The predicate does not constrain
  request timestamp and is not a sufficient failure condition.
- Network-only sampled positives can compare different sequence positions;
  for example, `tests-D0-C1-ss/out121.txt` compares (1,1) at sequence 0 to (1,2)
  at sequence 1. These patterns expose proposal contents without directly
  observing commitment.

**Timeout after View Change:** the same first network predicate and 150-member
assigned group are retained in both arms, with identical scores. Adding the
local commit event does not improve this category's best group on this corpus.

**Later-view agreement:** network-only rank 7 contains three positives among
five failures. With local commits, rank 12 contains two positives and no other
assigned failures. Precision and F0.5 improve, while recall and F1 decrease.
All three positives from the network-only best group are already assigned to
P-NC rank 2. This directly demonstrates a greedy-assignment effect rather than
loss of the original network observations. The new local predicate describes a
commit followed by a different-operand proposal at the same sequence position
at more than one replica; its eight-case category support and two-case group
limit the inference. Across the complete corpus it matches 12 failures and six
successes, so its assigned-group purity is not standalone diagnostic accuracy.

**Selected families:** P-NC selects 17 network-network predicates (359 assigned
failures), one network-local predicate (59 failures), and one local-network
predicate (two failures). No local-local predicate is eligible because the
existing PBFT grammar excludes ReplicaCommit -> ReplicaCommit. The reduction
from 26 to 19 groups is descriptive, not an additional effectiveness measure.

Witness review extracted 41 label-stratified examples with seed 20261014;
examples overlap across labels. These examples were inspected for event types,
node, order, compared values, and recorded labels. Their relative position to
the failure evidence was not established by this extraction. No independent
second reviewer, stability resampling, causal intervention, or exhaustive audit
of unselected candidates was performed. The conclusions are retrospective and
limited to this fixed corpus, current grammar, inferred receipt histories, and
observed-effect labels. Neither improved grouping nor a matching witness proves
a root cause or a reduction in developer debugging time.

## Retained artifacts and reproduction

The completed output is [results/pbft-rq3-20261014-full/run](results/pbft-rq3-20261014-full/run).

- `metadata.json`, `config.json`, `cohort.json`: execution/source provenance,
  configuration and the unchanged input/outcome/label inventory with raw hashes.
- `source/`: exact analysis source snapshots, including inherited uncommitted
  PBFT changes. The Git commit alone does not identify the full analysis state.
- `P-N.json`, `P-NC.json`: every selected predicate, native score, assigned/full
  failure membership, unassigned list, per-group label scores and best groups.
- [report/REPORT.md](results/pbft-rq3-20261014-full/run/report/REPORT.md): regenerated
  tables, limitations and chart; CSV tables and LaTeX table fragment are beside it.
- [report/scores.svg](results/pbft-rq3-20261014-full/run/report/scores.svg): vector
  F1/F0.5 comparison using the same representative group for both panels.
- `report/scores-preview.png`: high-resolution raster preview, visually checked.
- `report/verification.json`: independent denominator/best-group verification and
  exact report-input hashes.
- `witnesses.json`: deterministic first assigned and successful examples for
  each selected predicate; these are not a representative sample.
- `witness-review/examples.json`: the separate fixed-seed stratified review sample.
- `verify_reference.py`, `reference-verification.json`: current-thesis control
  replay check and network-best positive membership transitions.

Regenerate analysis with the full command above and a **fresh** `--out` path.
It reads the raw logs without writing caches beside them. For smoke, add
`--limit 28`; never report that subset as the full experiment.

Generate tables using the existing analysis environment:

```powershell
.venv/Scripts/python.exe -B scripts/report_ablation_study.py --run results/pbft-rq3-20261014-full/run --output-name report-repeat
.venv/Scripts/python.exe -B scripts/review_ablation_witnesses.py --run results/pbft-rq3-20261014-full/run --seed 20261014
.venv/Scripts/python.exe -B results/pbft-rq3-20261014-full/run/verify_reference.py
```

The witness-review command requires that its `witness-review` directory does
not already exist; use a fresh repeated study directory to repeat it. The
reference checker reads the current RESEARCH.md and records its hash.

The figure used bundled Python with ReportLab; it is optional and no dependency
was added to requirements.txt:

```powershell
& 'C:\Users\carut\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -B scripts/report_ablation_study.py --run results/pbft-rq3-20261014-full/run --output-name report-with-figure-repeat --figures
```

Use any Python environment with ReportLab to reproduce the SVG. The SVG is the
vector output; the PNG preview was rendered with the bundled Sharp library.

## Continuity

HANDOFF.md links this document as the canonical RQ3 implementation and result
record. No RedisRaft or XRPL execution, labelling, source adaptation, or study
was started. Further work on those protocols requires the user's instruction.

## Presentation

Use the agreed configuration/output table, all-category F1/F0.5 comparison,
complete precision/recall/denominator and delta tables, and selected-predicate
catalogues. Report every supported PBFT category and explicitly mark the
zero-support fallback. Interpret assigned-group scores separately from full
failing/successful predicate matches. Describe effects, not proven root causes.

## 2026-10-14: Thesis writing draft

Added [docs/thesis/rq3-pbft.tex](docs/thesis/rq3-pbft.tex), an insertable LaTeX
fragment with a Methodology subsection, a PBFT RQ3 Results subsection, and a
compact table containing every supported category and all four established
scores. It uses the verified P-N/P-NC outputs without rerunning experiments.
The prose distinguishes greater recall from precision gains, preserves the
small OC F0.5 decrease and AV F1 decrease, explains greedy assignment using
the observed AV membership transitions, and qualifies cross-operand inequality
using the sampled equal-operation witnesses. It makes no new causal or
out-of-sample claim. The fragment has no standalone preamble and is intended
for insertion into the existing thesis; its table reference is internal.
Verification: all eight numerical table rows match the saved analysis exactly
at the displayed precision; LaTeX environments and internal references balance.
The fragment has not been compiled within the full thesis project.
