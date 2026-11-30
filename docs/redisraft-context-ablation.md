# RedisRaft observer-context ablation

Verified completion on 2026-10-31. Recovery exited 0. Both policies selected the same five predicates in the same order, assigned all 2,618 failures identically, and matched 2,837 of 22,350 successes. All winners require one observer, where both policies agree. Stricter observation removed 37,038,243 execution/predicate observations across all 24,968 cases. No altered candidate overtook a winner. The 22 categories have identical representative scores. Original any-observer states and baseline selection/metrics reproduced exactly. Ordinary-set ranking, saved-state replay, raw witnesses and source/input hash checks passed. Independent audit of 220 group/category rows preserved overlapping positives and unknown denominators. All selections, scores and group memberships compare equal.

Retained evidence: `results/redisraft-context-ablation-20261031/verified/SUMMARY.md`, both policy JSONs, raw-witnesses.json and verification.json. Audit command: `.venv/Scripts/python.exe -B results/redisraft-context-ablation-20261031/completion_audit.py`. Receipt: parent completion-audit.json. First attempt elapsed 7,236.77 s, parent peak 1,039,769,600 bytes, maximum individual worker peak 154,742,784 bytes, retained 154,960,165 bytes. Recovery elapsed 83.01 s, parent peak 1,050,009,600 bytes, retained 156,019,621 bytes. Both reported zero temporary staging. Completion monitoring stopped.

2026-10-31. User requested the same strict-versus-any-observer comparison as XRPL
and PBFT. Production RedisRaft remains any-observer; this runner changes no
production evaluator, parser, labels or default.

Baseline: `results/redisraft-rq3-raw-20261025-full/run/R-NRD.json`, independently
reproduced from the restored schema-5 recordings. Fixed full cohort: 24,968
executions, 2,618 failures and 22,350 successes. Fixed vocabulary: network plus
restoration, restoration result, read and decode. One comparison, 2,236 base
predicates, 6,708 observer variants, three physical nodes. Any-observer baseline
has five selected groups. This does not rerun the event-vocabulary ablation or
PRED and does not add new fault-injection executions.

The former retained states record any-node observation, not the count of nodes
able to evaluate each base. Re-evaluate immutable recordings once with the native
per-stream evaluator. Keep boots separate, OR observed/true separately across
boots per physical node, then count physical nodes. Repeated boots cannot inflate
support or create cross-boot pairs. Both policies use the same saved true counts:

- any_observer_v1: base observed at one or more nodes; shared context for all thresholds.
- threshold_observers_v1: base observed at more than t nodes for threshold t.
- Both: true at more than t nodes. Fully unobserved bases remain excluded.

Labels are preserved as overlapping diagnostic conditions, including the existing
known-label policy: absent uncertain labels remain unknown. Cohort and label
support are not redefined for this study. Precision concerns assigned failures,
not successful matches. No root-cause or held-out-performance claim follows.

## Correctness gates

Input labels and receipt-validation manifest hashes must match the baseline.
Native parser/evaluator/selector source hashes must match the baseline snapshots.
Every raw log/status/model trace and receipt stream is verified against pinned
hashes when read. The archive remains immutable and is not re-extracted or
rehashed; its existing provenance hash is retained separately as such.

Any-observer states must match the retained baseline per execution, for every
predicate, before ranking. Full baseline selection and all category metrics must
reproduce exactly. Both policies are checked against native ordinary-set
selection and replayed from saved node-count arrays. Deterministic assigned and
successful example witnesses are reconstructed from raw receipt streams, with
source-file and line references. Original outputs are preserved.

Output includes configs, dirty-tree/revision/dependencies, source snapshots,
input manifests, compressed node-counts.npz, both selections/memberships, all
category/group scores, best-fit labels (exact F1 with tied labels retained),
per-label best groups (exact F1 then earliest round), raw witnesses, verification,
progress, and parent/worker resource measurements. No automatic case exclusions.

## Commands

Executed tests: 62 passed in 9.44 seconds.

```powershell
.venv/Scripts/python.exe -B -m pytest tests/test_redisraft_context.py tests/test_redisraft_raw_ablation.py tests/test_redisraft_local_v5.py tests/test_redisraft_protocol.py tests/test_ablation.py -q -p no:cacheprovider --basetemp tmp/r1031a --tb=short
.venv/Scripts/python.exe -u -B scripts/ablate_redisraft_context.py --config configs/redisraft-context-ablation.json --out results/redisraft-context-smoke-20261031/run --limit 8
```

Two workers are configured to limit memory pressure. Full output is planned at
`results/redisraft-context-ablation-20261031/run`; full launch and smoke outcome
are recorded below when verified. Check long-running work every 20 minutes;
notify completion, failure or required action, not routine progress.

## Smoke outcome and full launch

Eight-case smoke completed exit 0. All eight original any-observer state vectors
matched the retained source; both variants passed ordinary-set selection,
saved-array replay and raw witness checks. The full-cohort baseline-selection
flag is intentionally false for a smoke subset. Runtime 33.189 seconds, parent
peak working set 392,929,280 bytes, retained 1,142,581 bytes, temporary staging 0.

Full run launched, executor **43220**. Heartbeat
`redisraft-context-ablation-completion` active every 20 minutes. Actual command:

```powershell
New-Item -ItemType Directory -Path results/redisraft-context-ablation-20261031 -ErrorAction Stop | Out-Null
.venv/Scripts/python.exe -u -B scripts/ablate_redisraft_context.py --config configs/redisraft-context-ablation.json --out results/redisraft-context-ablation-20261031/run 2>&1 | Tee-Object -FilePath results/redisraft-context-ablation-20261031/ablation.log
$redisContextExit = $LASTEXITCODE
$redisContextExit | Set-Content results/redisraft-context-ablation-20261031/exit-code.txt
exit $redisContextExit
```

No completed full result is claimed at launch. Compare all 22 diagnostic
categories, preserving unknown denominators; complete scores remain in each
policy JSON even when a label is never a group's best fitting category.

## Recovery after the raw evaluation

All 24,968 recordings were evaluated and their any-observer vectors matched the
saved baseline. The first selection check exited 1. Inspection showed the original
runner decorates each group with base, left, right, tolerance and family before
serialization. The comparison omitted those fields in its newly generated groups.
The revised check reconstructs the same description from the catalog and requires
exact equality for the whole original selection and all scores. The eight-case
smoke did not exercise this full-cohort check.

The raw phase recorded 7,236.77 seconds, 1,039,769,600 bytes peak parent memory,
154,742,784 bytes maximum individual worker peak and 154,960,165 retained bytes.
The failed attempt is preserved. A separate finalization reuses its node counts,
checks the input manifests and evaluator implementation, and rechecks every
any-observer vector against the original baseline before attempting both rankings.
Command executed (executor 84033, parent verified.log and verified-exit-code.txt):

```powershell
.venv/Scripts/python.exe -u -B scripts/ablate_redisraft_context.py --config configs/redisraft-context-ablation.json --out results/redisraft-context-ablation-20261031/verified --counts-from results/redisraft-context-ablation-20261031/run
```
