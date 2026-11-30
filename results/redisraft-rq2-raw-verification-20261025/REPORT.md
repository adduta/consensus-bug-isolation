# RedisRaft RQ2: verification from restored raw recordings

Status: **PASSED**, completed 2026-10-25T14:59:22.858138+00:00.

The ISOLATION result was recomputed from the restored original run-1 recordings,
using the same 24,968 retained executions and frozen binary outcomes. Independent
relabelling from those raw logs also matches every original label record. The
32 later supplemental executions and run 2 are outside this historical replay.
PRED was not executed in this audit.

| Check | Result |
|---|---|
| Run-1 bundle payloads | All 335,860 files match their inventory hashes |
| Historical raw artifact hashes | All 334,017 match |
| Labels rederived from raw logs | All 24,968 records match |
| Predicate catalog | 6,708 definitions, identical |
| Raw-recomputed observations | Every true, false and unobserved state matches for all 24,968 executions |
| Selected predicates and groups | All 5 rounds, memberships, counts and scores match |
| Failed executions assigned | 2,618; 0 unassigned |
| Independent candidate-ranking check | Every selected round has maximum Importance with the recorded counts |
| Per-category evaluation | All 110 rows reproduce the saved confusion counts and P/R/F1/F0.5 |
| Independent raw pair witnesses | 152 cases; 760 evaluations match |
| Original collection validation | All 25,000 attempts reproduce the 24,968 retained / 32 excluded split and event totals |

The following totals come from fresh structural validation of the retained raw
streams and match the original collection audit:

| Event family | Recorded events |
|---|---:|
| Network message handoffs | 953,518 |
| LogRestore, entry / return | 95,524 / 93,813 |
| LogRead, entry / return | 1,365,158 / 1,340,169 |
| LogDecode, entry / return | 1,549,463 / 1,549,249 |
| RestoreResult | 93,815 |
| LogPersist / LogApply | 0 / 0 |

The validator checks schema 5, finalized manifests, file hashes, node/boot/PID
identity, contiguous receive sequences, process-start markers, event fields,
entry/return outcomes and read/decode call linkage. Incomplete calls and absent
uninitialized lifetime streams remain recorded explicitly under the original
policy; they are not silently converted into completed operations. The ordering
boundary is serialized network/local handoff, not completed handler execution.

These checks support reproducibility and computational consistency of the
reported ISOLATION results. Replaying the labeller establishes agreement with
the recorded diagnostic rules, not independent proof of underlying root causes.

## Reproduction and evidence

The restored immutable bundles and inventories are in `redisraft/local-events/`.
Original campaign extraction: `data/redisraft-local-events-restored-20261025/`.
Historical results remain in `results/redisraft-local-full-20260916-run1/`.

This audit directory contains:

- `archive-verification.json`: archive/payload/historical hash verification.
- `isolation-verification-r2.json`: machine-readable final comparisons.
- `read-decode-one-comparison-20260916/run/metadata.json`: exact raw ISOLATION command, environment and source hashes.
- `labels-replayed/metadata.json`: exact independent relabelling command and source hashes.
- `local-event-validation/validation.json`: full structural validation and exclusions.
- `verified-isolation-category-scores.csv`: all 110 verified per-category rows.
- `independent-isolation-witnesses.json`: raw occurrence-pair evidence.
- `local-event-examples.json`: file/line examples of the four local event families.
- `isolation-only-scope.json`: scope change excluding PRED; the earlier partial controller output is marked superseded.

Final comparison command, after the raw replay, labelling and collection validator
have completed in fresh directories:

```powershell
.venv/Scripts/python.exe -B scripts/check_redisraft_isolation_raw.py --audit results/redisraft-rq2-raw-verification-20261025 --reference results/redisraft-local-full-20260916-run1 --raw-parent data/redisraft-local-events-restored-20261025
```

The checker refuses to overwrite its final receipt. For an independent new run,
use fresh audit/extraction directories and the recorded generation commands.
The initial checker receipt remains as `isolation-verification.json`: it stopped
on `/` versus `\` in relative artifact-map keys. The second comparison normalizes
only these separators; all file hashes, recordings and experiment results remain
unchanged. `--receipt-name isolation-verification-r2.json` preserves both attempts.

## Additional integrity evidence

`gzip-content-comparison.json` confirms that the full freshly recomputed and
historical observation files have identical **uncompressed bytes**, with SHA256
`51031ec1101b9c76ef76694dac40a81ee6ab82d40f1aa267d4cc095fc9b52e7e`.
Their gzip containers have different timestamp headers. All five protected
historical RQ3 input hashes were rechecked after the audit and remain unchanged.

`compact-evidence.zip` preserves the reports, comparisons, complete selected
groups/predicates, score rows, independent witnesses, source snapshots and logs.
`compact-evidence.json` records its checksum. The full local validation ledger,
duplicate observation cache, duplicate label inventory, and raw datasets remain
outside this compact ZIP. The raw bundles under `redisraft/local-events/` must
be preserved and supplied separately for complete reproduction.
