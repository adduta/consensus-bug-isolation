# Reproducing the RQ3 local-event ablation

The study asks what diagnostic information local events contribute beyond network
messages. Candidate eligibility changes; executions, outcomes, labels, event
histories and native Increase/Importance selection remain fixed within a protocol.
PBFT uses three field comparisons; RedisRaft uses one in all three views.
Exact best-F1 ties select the earliest group. Full methodology and commands are
in [the study ledger](../research-question-3-ablation-study.md).

## Committed scope

- Generic observation aggregation, native selection and per-label reporting.
- PBFT and RedisRaft adapters/configurations, reproducible runners and tests.
- The PBFT identity, observed-effect labels and deterministic ties used by the
  completed study, with their prerequisite regression tests and research record.
- Complete compact [PBFT results](../results/pbft-rq3-20261014-full/run/).
- Readable [RedisRaft results](../results/redisraft-rq3-20261017-full/ANALYSIS.md),
  structured selections and all per-label report tables.
- A 1.38 MiB [RedisRaft evidence archive](../results/redisraft-rq3-20261017-full/evidence-bundle-with-repeat.zip)
  containing the complete full/repeat cohort inventories, memberships, assignments,
  source snapshots, figures and verification receipts. Large duplicate cohort
  inventories and the full assignment CSV are supplied inside this archive.
- [Writing drafts](thesis/rq3-findings.md) and [PBFT LaTeX](thesis/rq3-pbft.tex).

Raw datasets, temporary caches, earlier unrelated experiments, XRPL inspection
work and the RQ1/RQ2 thesis-generation script are outside this commit's scope.
Frozen result directories have Git text conversion disabled to preserve their
recorded hashes. Historical metadata and snapshots retain the original run state;
new documentation does not rewrite that provenance.

## Environment and inputs

Recorded analysis environment: Windows, CPython 3.12.14 and NumPy 2.2.6. The
existing `requirements.txt` includes NumPy and pytest. Figure generation uses
ReportLab from the recorded bundled runtime; it is unnecessary for selection or
ordinary Markdown/CSV reporting. Runtime measurements are not benchmarks.

Required external inputs, preserved locally but not included in this commit:

- PBFT: the 2,800 recordings under `out copy/`, including 420 failures. The
  committed `cohort.json` records their paths, hashes and original labels.
- RedisRaft: the complete frozen input run at the `source_run` location in
  `configs/redisraft-rq3-ablation.json`. Keep its observations, labels, cohort,
  predicates, metadata **and original source snapshots**. The configuration pins
  input hashes; `run/REQUIRED-INPUTS.json` in the results identifies the principal
  files. There are 24,968 retained executions and 2,618 failures.

The RedisRaft RQ3 runner recomputes ISOLATION from saved per-execution states. It
does not regenerate recordings or predicate observations. The raw recordings
were unavailable here during the October 17 ablation, but were restored on
October 25 under `redisraft/local-events/`. The run-1 archive preserves the
original campaign and supplemental cases; the historical thesis cohort remains
the original 24,968 retained executions, without supplements or run 2.

A subsequent [raw-data audit](../results/redisraft-rq2-raw-verification-20261025/REPORT.md)
recomputed every predicate observation and the five full-vocabulary ISOLATION
groups directly from the restored recordings. All observations are byte-identical
after decompression; labels, memberships and all 110 ISOLATION per-category score
rows match. The complete original collection validation and 760 independent
selected-predicate witness checks also pass. This verifies the saved input used
by RQ3 without changing the historical ablation's provenance or outputs.

## Rerun selection

From the repository root, choose fresh output directories:

```powershell
.venv/Scripts/python.exe -B scripts/run_ablation_study.py --config configs/pbft-rq3-ablation.json --out results/pbft-rq3-new/run --workers 8
.venv/Scripts/python.exe -B scripts/run_redisraft_ablation_study.py --config configs/redisraft-rq3-ablation.json --out results/redisraft-rq3-new/run
```

The runners reject existing output directories and validate input/cohort guards.
For a pipeline smoke test, add `--limit` with a small positive cohort size; smoke
outputs are not the full study. No new PBFT/RedisRaft simulations are involved.

## RedisRaft rerun directly from restored raw recordings

The completed [raw-data RQ3 replay](../results/redisraft-rq3-raw-20261025-full/run/RAW-REPORT.md)
reproduces every result field in all three configurations. Use the restored
original run-1 recordings at the path pinned in the raw-input configuration.
No supplemental cases or run 2 enter this historical 24,968-case cohort.

```powershell
.venv/Scripts/python.exe -B scripts/run_redisraft_raw_ablation.py --config configs/redisraft-rq3-raw-ablation.json --out results/redisraft-rq3-raw-NEW/run --workers 6
.venv/Scripts/python.exe -B scripts/report_ablation_study.py --run results/redisraft-rq3-raw-NEW/run --output-name report
.venv/Scripts/python.exe -B scripts/finalize_redisraft_raw_ablation.py --run results/redisraft-rq3-raw-NEW/run --observation-reference results/redisraft-local-full-20260916-run1/read-decode-one-comparison-20260916/run/observations.jsonl.gz
```

The first command parses and validates raw logs/status/model traces and schema-5
event streams, regenerates all predicate states, and reruns all three selections.
It never reads an old observation file. Each common history is evaluated once
with the full catalog; independent predicate states are then projected into the
three candidate sets without filtering histories. Tests and actual raw-case
checks verify equality with separate view evaluations.

Historical view results enter only after fresh selections, for result comparison.
The last command uses the old observation file for post-selection byte comparison
only, independently checks every exported raw witness, creates full readable
tables and assignments, and packages compact evidence. The completed run has
77 identical selected rounds, 1,694 group/category score rows and 7,854 failure/view
assignments. These are deterministic replays, not new independent workloads.

## Restore archived evidence and regenerate tables

The archive contains repository-relative paths. Expand it into a **fresh** folder
to preserve the working tree and historical snapshots:

```powershell
Expand-Archive -LiteralPath results/redisraft-rq3-20261017-full/evidence-bundle-with-repeat.zip -DestinationPath tmp/rq3-evidence-restored
.venv/Scripts/python.exe -B scripts/report_ablation_study.py --run tmp/rq3-evidence-restored/results/redisraft-rq3-20261017-full/run --output-name regenerated-report
.venv/Scripts/python.exe -B scripts/verify_ablation_repeat.py --first tmp/rq3-evidence-restored/results/redisraft-rq3-20261017-full/run --second tmp/rq3-evidence-restored/results/redisraft-rq3-20261017-repeat/run --out tmp/rq3-evidence-restored/repeat-check.json
```

Archive SHA-256:

```text
fcca8636d24bb12349ae21b14bb7fe6b5e7f9482410d6d916e58fc2b84a7d0b2
```

The neighboring artifact manifest contains 72 payload hashes; archive integrity
and all payload hashes were checked before this commit. Restoring evidence and
recomputing tables do not require the external observation input.

## Verification before committing, 2026-10-24

```powershell
.venv/Scripts/python.exe -B -m pytest -q tests/test_ablation.py tests/test_ablation_report.py tests/test_ablation_review.py tests/test_ablation_redisraft.py tests/test_pbft_semantic_identity.py tests/test_pbft_ties.py tests/test_pbft_view_outcomes.py tests/test_pbft_effect_labels.py tests/test_pbft_paper_baseline.py tests/test_pbft_protocol.py tests/test_pbft_delivery.py tests/test_pbft_operand_fields.py tests/test_redisraft_local_v5.py tests/test_redisraft_grammar.py tests/test_redisraft_receipts.py -p no:cacheprovider --basetemp tmp/rq3-commit-20261024-tests --tb=short
```

Result: **155 passed, 8 skipped** (missing legacy fixtures). Independently
validated memberships, confusion counts and exact representative-group choices
for both PBFT and all three RedisRaft configurations. The three full/repeat
RedisRaft result JSON files remain byte-identical. No study was rerun to prepare
the commit; these checks inspect the existing evidence.

The archive restoration, report regeneration and repeat-check commands above
were also executed successfully in a fresh folder before committing.
