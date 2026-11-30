# Consensus Bug Isolation

## PBFT implementation (2026-09-28)

PBFT retains the historical evaluator in `src/analysis/pbft_paper.py`, with corrected delivery reconstruction, observed-only context, and compatible addition operands. Its 28,792 base predicates use 1–4 supporting senders and up to three comparisons; four replica tolerances produce 115,168 candidates. Native Increase, Importance and greedy failure removal are unchanged.

Message equality is defined in `src/protocols/pbft_identity.py`: retain body fields and nested signer identities, exclude the outer sender ID, ignore object-key order, and normalize only uniquely keyed ViewChange prepared-proof maps. Other proof ordering and duplicates remain significant. Equality is not proof validation. PBFT now breaks exact Importance ties by the full predicate string in lexical order.

Labels describe observed outcomes: Operation Corruption, Split Brain, Timeout after View Change, Agreement Violation in Later View, and Unclassified Failure. The timeout label records nonfaulty view-change activity before a terminal timeout; it does not identify its cause. The fallback does not claim a missing quorum. The success/failure gate is unchanged. See [RESEARCH.md](RESEARCH.md) for definitions, controlled ablations and limitations; earlier results use earlier definitions.

Run on the installed PBFT logs with `.venv/Scripts/python.exe -B scripts/run_analysis.py --protocol pbft --data-dir "out copy"`. The regular entry point writes node and aggregate caches. The RQ3 runners stream observations and retain compact results, memberships and evidence. The frozen RedisRaft observation input is required for reproduction and must be retained.

## RQ3 local-event ablation

The completed study compares network-only and local-event predicate vocabularies
on fixed PBFT and RedisRaft cohorts. See [the reproduction guide](docs/rq3-reproduction.md)
for commands, required external inputs and the compact evidence archive;
[the study ledger](research-question-3-ablation-study.md) records the methodology
and verification, and [the findings draft](docs/thesis/rq3-findings.md) explains
the results. No new protocol executions are required. Raw datasets and saved
RedisRaft observation inputs are retained separately from this Git commit.

Statistical fault localization tool for analyzing distributed consensus failures in Ripple protocol. Processes validator logs from a 7-node network to identify patterns that correlate with consensus failures.

## Installation

```bash
pip install tqdm rich
```

## Usage

### RedisRaft with the current labelling methodology

The supplied evidence-preserving labeller v1.1 is included unchanged as
`scripts/label_redisraft.py`. Generate a new inventory from the original archives:

```powershell
.venv/Scripts/python.exe -B scripts/label_redisraft.py redisraft/run_2.tar.gz redisraft/run_5.tar.gz --out results/paper-labels-new
```

Use its `scenarios.jsonl` with the scheduler grammar and native isolation:

```powershell
.venv/Scripts/python.exe -B scripts/run_analysis.py --protocol redisraft --data-dir redisraft/runs_2_5 --labels C:/modelfuzz_artifact/results/paper_labels_v2/scenarios.jsonl --out results/redisraft-labelled-new --workers 4
```

Add `--limit 100` for a smoke run; `--max-comparisons 2` selects up to two
comparisons (default: up to one comparison, 3,348 features). Both use the shared
current shared evaluator, separate from the restored PBFT paper evaluator: identical network bodies accumulate distinct senders within
each destination stream, with sender thresholds 1/2/3 and process tolerances
0/1/2 (the number of processes where the predicate holds must exceed tolerance).
Sender comparisons use `peers` sets, not scalar endpoints. This does not turn
scheduler forwarding attempts into confirmed receipts. The input
directory must contain the archive layout `run_N/0/tlc_N.*` and
`run_N/tlc_traces/tlc_N.json`. Each output directory must be new.

Add `--baseline` to run PRED with the same labels and input-validity checks:

```powershell
.venv/Scripts/python.exe -B scripts/run_analysis.py --protocol redisraft --baseline --data-dir redisraft/runs_2_5 --labels C:/modelfuzz_artifact/results/paper_labels_v2/scenarios.jsonl --out results/redisraft-pred-labelled-new --workers 4
```

PRED uses the archived `run_N/predicates.json` manifests. Its existing features
record whether each site/value occurred anywhere in the log; absent values are
false. Unknown sites stop the run, and scenarios without any PRED records are
excluded explicitly. Compare `cohort.jsonl` files before comparing methods.

Outputs include `isolation.log`, `groups.json`, per-group `metrics.json`, a cohort
and exclusion ledger, input labels, source snapshots and run metadata. Partial
and unmatched crashes remain failures; absent IDs on incomplete evidence are
unknown in evaluation. Scores are conditional on known labels and are reported
for every group, with no best-group matching. The full scheduler traces retain
the existing representation's limitations; see [RESEARCH.md](RESEARCH.md).

### RedisRaft receiver-handoff input (schema v3)

For extracted receiver-logging campaigns, label the retained scenarios with
`scripts/label_redisraft_directory.py` and run the receiver mode directly:

```powershell
python scripts/redisraft_isolation.py --data-dir redisraft/receiver-logging-run-20260908/full-25000/run --labels results/redisraft-receiver-labels-20260908/scenarios.jsonl --out results/redisraft-receiver-new --receiver --receipt-validation redisraft/receiver-logging-run-20260908/full-25000/validation.json --workers 4
```

Use a working Python 3.10+ environment with the project dependencies, a fresh
output directory, and `--limit 500` for a smoke test. Receipt files must match the
collection validation hashes. Invalid schemas, sequences, identities, truncated
streams, and logger errors stop processing. Missing lifetime files are allowed
only if absent from the validated inventory as well.

Receiver mode uses only the four network-message types, including empty
AppendEntries heartbeats. It preserves full decoded payload identity and repeated
deliveries; outer envelope routing and transport IDs are not message-body fields.
Each boot gets a fresh predicate evaluator. A node counts once toward tolerance
if any of its boots satisfies a predicate; messages never form pairs across boots.
The default grammar has 1,260 features and requires two ordered message
occurrences; within-message predicates are excluded. Requests use sender
threshold 1, responses use 1/2, and process tolerances are 0/1/2. Response body
identity excludes correlation-only `msg_id`; request payload identity retains it.
This is an ordered pre-enqueue handoff
history, not instantaneous queue contents or a handler-execution acknowledgement.
Scheduler and PRED modes retain their existing behavior.

For PRED on an extracted campaign, use `--baseline --pred-manifest PATH` with
the instrumentation manifest from the matching build (instead of `--receiver`).
The runner records its hash and copies the manifest into the output. Without
`--pred-manifest`, the archived `run_N/predicates.json` lookup is unchanged.

### RedisRaft local events (schema 5)

The normal runner also accepts `--receiver --local-events restoration` or
`--receiver --local-events read-decode`. The first includes network receipts and
`LogRestore`; the second also includes `RestoreResult`, `LogRead`, and `LogDecode`.
The completed full read/decode run uses `--max-comparisons 1` (6,708 features).
Two comparisons reproduce the pilot configuration (15,975 restoration and
128,400 read/decode features); the full two-comparison read/decode run did not
complete. Schema-3 network-only and legacy schema-4 readers remain available.

Each predicate is evaluated within one node and boot. Results are then counted
across distinct physical nodes; restarts do not increase that count. Entry/return
events are not success labels, and operation context can include nested diagnostic
callbacks. Call/read IDs validate linkage but are not predicate fields. The two
views exclude application and persistence events.

```powershell
python scripts/redisraft_isolation.py --data-dir RAW_RUN --labels LABELS_JSONL --out NEW_OUTPUT --receiver --receipt-validation VALIDATION_JSON --local-events read-decode --max-comparisons 1 --workers 6 --save-observations --observations-gzip
```

`VALIDATION_JSON` must contain a `receipt_sha256` mapping by iteration. The runner
checks each recording's hashes, schema, node/boot sequence and operation linkage.
Absent boot streams remain unobserved; incomplete calls do not imply a bug.
`--save-observations --observations-gzip` saves exact observations losslessly for
later verification. `--progress-every 100` provides finer progress reporting.
For audited subsets without copying raw data, the directory labeller accepts
`--iterations-file` containing a JSON list of retained iteration IDs. The full
collection audit and exclusions must be retained alongside this list.

This repository contains two equal, first-class approaches for consensus bug isolation:

### 1. Message-Based Approach (Consensus-Aware)

```bash
python3 scripts/main.py
```

Performs two-phase analysis:
1. **Cache Generation**: Evaluates predicates on message pairs from validator logs and caches results
2. **Statistical Fault Localization**: Aggregates observations across successful/failed runs, identifies suspicious predicates

Set `REGENERATE_CACHE = False` in `scripts/main.py` to skip cache regeneration and load from pickle (faster).

### 2. Baseline Approach (PRED-Based)

```bash
python3 scripts/baseline.py
```

Reads predicate observations directly from PRED annotations in validator logs and applies the same statistical fault localization algorithm.

### Statistics & Evaluation

```bash
python3 scripts/analyze.py              # Print confusion matrix for all configurations
```

Used by both approaches to evaluate prediction accuracy on failure modes (Incompatible, Insufficient, Agreement).

## Project Structure

- `src/` - Core library code shared by both approaches
  - `models/` - Message types and predicate definitions
  - `analysis/` - Statistical fault localization algorithms
  - `utils/` - Network topology and configuration
- `scripts/` - Analysis pipeline entry points
  - `main.py` - Message-based (consensus-aware) approach
  - `baseline.py` - Baseline (PRED-based) approach
  - `analyze.py` - Shared evaluation and statistics
- `cache/` - Generated pickle caches (gitignored)
- `data/` - Validator logs and results
