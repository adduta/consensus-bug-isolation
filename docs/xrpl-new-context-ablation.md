# XRPL any-observer context ablation

2026-10-30. User requested the PBFT/RedisRaft any-observer context as the default,
and a controlled evaluation against the previous XRPL threshold context.

Only the execution-level observation mask changes. At least one node must have
observed the base predicate, regardless of observer truth threshold. A threshold
larger than every recorded observer group remains unobserved. Truth still requires
the requested number of true observers within one recorded trust group. Author
eligibility, self handling, trust groups, message histories, three-comparison
catalog, labels, outcomes, ranking and tie order are unchanged.

`aggregate_observers` defaults to `any_observer_v1`; the old
`threshold_observers_v1` is an explicit comparison option. The ordinary runner
records the resolved policy, including when omitted from an input configuration.
Earlier retained results retain their original meaning and are not overwritten.

## Controlled replay

Source: `results/xrpl-new-provisional-20261028/run`. Cohort remains 977 cases:
902 failures and 75 successes, with one explicitly approved unmapped-author
exclusion and seven separately indexed invalid cases. All 985 remain accounted.

Retained threshold-zero observation states exactly identify bases observed by any
node because recorded observer groups cover every destination. The replay checks
this coverage per case, validates downward-closed old masks, expands observation
to all topology-supported thresholds, and leaves every true index unchanged.
This avoids repeating packet decoding while changing exactly the intended factor.
Tests compare this reconstruction with direct aggregation from generated node
states on both actual topologies. Fully unobserved bases remain unobserved.

Before new selection, the replay reproduces the old selection and metrics, and
checks ordinary-set selection. Source artifacts are copied with hash checks to a
fresh output, with original config, provenance and source manifest kept separately.
New results receive ordinary-set selection and saved-state replay checks, plus
literal packet witness verification. No new XRPL execution is launched.

Every selected group's best fitting label maximizes exact unrounded category F1;
ties are reported together. Each category's best group retains the established
exact-F1/earliest-round rule. All category/group scores remain in metrics.json.
Scores describe assigned failure groups; successful matches are reported separately.
No held-out or causal inference is implied.

## Commands and validation

Executed before launch (75 passed, 8 legacy-data skips, 15.78 seconds):

```powershell
.venv/Scripts/python.exe -B -m pytest tests/test_xrpl_new_context.py tests/test_xrpl_new.py tests/test_xrpl_new_isolation.py tests/test_ablation.py tests/test_pbft_protocol.py tests/test_redisraft_protocol.py -q -p no:cacheprovider --basetemp tmp/c1030a --tb=short
```

Full replay command:

```powershell
.venv/Scripts/python.exe -u -B scripts/ablate_xrpl_new_context.py --config configs/xrpl-new-context-ablation.json --out results/xrpl-new-context-ablation-20261030/run
```

Parent ablation.log and exit-code.txt record execution. Per-run progress.json,
resources.json, verification.json, context-change.json, SUMMARY.md, REPORT.md,
best-fit-labels.json, metrics.json and selection.json are the completion evidence.
Completion was checked at 20-minute intervals; routine progress was quiet.

Launched in executor session 5975; heartbeat `xrpl-context-ablation-completion`
created successfully with a 20-minute interval. The wrapper executed was:

```powershell
New-Item -ItemType Directory -Path results/xrpl-new-context-ablation-20261030 -ErrorAction Stop | Out-Null
.venv/Scripts/python.exe -u -B scripts/ablate_xrpl_new_context.py --config configs/xrpl-new-context-ablation.json --out results/xrpl-new-context-ablation-20261030/run 2>&1 | Tee-Object -FilePath results/xrpl-new-context-ablation-20261030/ablation.log
$xrplContextExit = $LASTEXITCODE
$xrplContextExit | Set-Content results/xrpl-new-context-ablation-20261030/exit-code.txt
exit $xrplContextExit
```

## Completed results

Exit 0; 977 cases evaluated, 13 selected predicates, all 902 failures assigned,
zero unassigned. 27 of 75 successes match one or more selected predicates.
The old rule selected 18 predicates, with 24 successful matches. No unknown
failure labels; rare_or_unknown remains an actual supplied category.

Catalog, cohort, exclusions and all true states are unchanged. Exactly 21 cases
gain observed context: 15,288 additional observed variants. This can change the
first ranking and subsequent greedy assignments despite unchanged true matches.
Saved-state replay, original baseline replay, ordinary-set selection and literal
witness verification all passed. An independent count-based check verified all
78 category/group metric rows, six category representatives and 13 best-fit labels.

| Category | Old best F1 | New best F1 | New round | Precision | Recall | F0.5 |
|---|---:|---:|---:|---:|---:|---:|
| byzzfuzz_4424 | .372624 | .434783 | 6 | .759494 | .304569 | .584795 |
| close_time_zero | .450331 | .446194 | 2 | .467033 | .427136 | .458468 |
| flip_flags | .981333 | .540338 | 1 | .417391 | .765957 | .459184 |
| insufficient_unl_overlap | .787524 | .376884 | 3 | .862069 | .241158 | .569044 |
| random_ledger_hash | .085106 | .011527 | 1 | .005797 | 1.000000 | .007236 |
| rare_or_unknown | .250000 | .285714 | 12 | .500000 | .200000 | .384615 |

Every literal selected predicate, per-group best label, assigned/success counts,
Increase and Importance are in
`results/xrpl-new-context-ablation-20261030/run/SUMMARY.md`. Complete scores:
`metrics.json`; memberships: `selection.json`; label provenance: SUMMARY.md and
REPORT.md. Config and source snapshots, copied evidence hashes and literal
witnesses remain in the run. Original outputs were not modified.

Runtime 1729.970 seconds (28.83 minutes); peak working set 4,513,927,168 bytes
(4.20 GiB), retained output 1,690,330,812 bytes (1.57 GiB) at resource receipt,
temporary staging zero. Timing includes baseline replay, evidence copying,
selection and literal witness retention/verification; it is not a raw decode
benchmark or repeated timing estimate.

Additional command executed successfully:
```powershell
.venv/Scripts/python.exe -B results/xrpl-new-context-ablation-20261030/completion_audit.py
```
Audit receipt: parent completion-audit.json. Completion automation stopped.
The less restrictive context substantially changes category separation; this
supports treating observer context as a consequential method choice. It does
not justify selecting the policy with the best in-cohort label agreement.
The user-requested any-observer policy remains the default for consistency.
