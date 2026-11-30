# Consensus Bug Isolation

## PBFT result status (2026-09-06)

Predicate body identity, sender aggregation, client/replica separation and observation context have been repaired. The consolidated [research record](RESEARCH.md) documents the controlled 56-run comparison: groups changed from 3 to 6 and macro F1 from 70.0% to 64.4%, with unchanged labels. These are exploratory results; older PBFT tables are historical and must not be presented as current full-corpus validation. Receipt-order fidelity remains unverified without the matching harness.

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
XRPL/PBFT evaluator: identical network bodies accumulate distinct senders within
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
The default grammar has 2,268 features. This is an ordered pre-enqueue handoff
history, not instantaneous queue contents or a handler-execution acknowledgement.
Scheduler and PRED modes retain their existing behavior.

For PRED on an extracted campaign, use `--baseline --pred-manifest PATH` with
the instrumentation manifest from the matching build (instead of `--receiver`).
The runner records its hash and copies the manifest into the output. Without
`--pred-manifest`, the archived `run_N/predicates.json` lookup is unchanged.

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
