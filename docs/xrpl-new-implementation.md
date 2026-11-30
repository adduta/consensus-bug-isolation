# xrpl_new network-trace adapter

## 2026-10-30: Any-observer context is now the default

The user requested consistency with PBFT/RedisRaft. An execution now enters a
base predicate's context when any node observed it, shared across all thresholds
supported by its recorded topology. Truth and trust filtering are unchanged.
The former threshold-on-observed-nodes convention remains available explicitly
as `threshold_observers_v1` for comparison; the default is `any_observer_v1`.
Historical results below used the former convention and are preserved.
Controlled 977-case replay: `docs/xrpl-new-context-ablation.md`.

Replay COMPLETE (exit 0): 13 selected predicates, all 902 failures assigned,
27/75 successes matching; original rule selected 18 with 24/75 success matches.
21 cases gain 15,288 observed variants, with no true-state/catalog/cohort changes.
Baseline replay, ordinary-set selection, saved-state replay and literal witness
verification passed; independent audit verified all 78 metric rows. Strong old
category separation is not preserved universally: flip_flags best F1 .981333 ->
.540338; insufficient_unl_overlap .787524 -> .376884. Full results and all literal
predicates: `results/xrpl-new-context-ablation-20261030/run/SUMMARY.md`.
Elapsed 1729.970 s; peak working set 4,513,927,168 bytes; retained 1,690,330,812
bytes at receipt, zero temporary staging. Complete tables/resources/commands
are in the ablation document. The any-observer default remains active.

Last updated: 2026-10-28. This is a separate protocol. Legacy XRPL, PBFT and
RedisRaft classes, identity tables, caches, predicate grammar and ranking code
are unchanged. The only existing pipeline edit is routing in `run_analysis.py`.
No PRED baseline, local ledger events, new executions, archive extraction or
recording modifications are included.

## 2026-10-28 provisional exclusion and retained-state finalization

The researcher approved ignoring the blocked case for now. The explicit
configuration `configs/xrpl-new-provisional-finalization.json` excludes that
single case from a provisional evaluation of 977 cases: 902 failed and 75
successful. Seven indexed invalid executions remain separate. The excluded
case keeps its supplied outcome/category/provenance; rare_or_unknown support
is five rather than six. No unmapped author is reinterpreted or substituted.

`scripts/finalize_xrpl_new.py` validates the exact evaluated/blocked/invalid
partition, requires explicit exclusion reasons/authorization, and rejects
duplicates or missing states. It verifies unchanged analysis source hashes,
dependency versions and catalog before reusing retained states. Reused evidence
is copied into a fresh output directory with SHA-256 verification and a source
manifest. Original run artifacts and raw recordings remain unchanged. Selection,
category scoring and witness verification use the existing independent runner.

Commands actually executed:
```powershell
.venv/Scripts/python.exe -m pytest tests/test_finalize_xrpl_new.py tests/test_xrpl_new_isolation.py -q --basetemp tmp/xrpl-new-finalize-tests-20261028
.venv/Scripts/python.exe -u -B scripts/finalize_xrpl_new.py --config configs/xrpl-new-provisional-finalization.json --out results/xrpl-new-provisional-20261028/run
```
Tests: 13 passed in 6.97 seconds. The finalization command completed with exit 0;
parent `finalization.log` and `exit-code.txt` are retained. Completion evidence:
`cohort-accounting.json`, `provisional-exclusions.json`, `verification.json`,
`selection.json`, `metrics.json`, `selected-witnesses.jsonl.gz`, and `resources.json`.
The report labels this explicitly as a provisional reduced-cohort evaluation.
The deferred investigation of the additional public keys is still unresolved.

### Completed provisional results

All 977 included cases were evaluated; 18 selected predicates assign all 902
failures, zero unassigned. Across those predicates, 24 of 75 successful cases
also match. Unknown category-label status among included failures is zero;
rare_or_unknown is a supplied category, not a missing label.
These are in-cohort descriptive category-separation results, not held-out scores.
Category precision is calculated on greedy assigned failure groups; successful
matches are reported separately. Representatives maximize exact unrounded F1,
with earliest selection round breaking ties.

| Full category | Support | Best round | TP / assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| byzzfuzz_4424 | 197 | 7 | 49 / 66 | 0.742424 | 0.248731 | 0.372624 | 0.531453 |
| close_time_zero | 199 | 2 | 68 / 103 | 0.660194 | 0.341709 | 0.450331 | 0.556465 |
| flip_flags | 188 | 1 | 184 / 187 | 0.983957 | 0.978723 | 0.981333 | 0.982906 |
| insufficient_unl_overlap | 311 | 13 | 202 / 202 | 1.000000 | 0.649518 | 0.787524 | 0.902592 |
| random_ledger_hash | 2 | 3 | 2 / 45 | 0.044444 | 1.000000 | 0.085106 | 0.054945 |
| rare_or_unknown | 5 | 17 | 1 / 3 | 0.333333 | 0.200000 | 0.250000 | 0.294118 |

Representative predicates (literal adapter spelling):

* Round 1: `"Predicate(at least 4 Validation -> Validation where flags ne flags, ledger_hash ne ledger_hash, ledger_sequence gt ledger_sequence)" > 4`
* Round 2: `"Predicate(at least 4 Validation -> Validation where ledger_hash ne ledger_hash, ledger_sequence ne ledger_sequence, signing_time eq signing_time)" > 4`
* Round 3: `"Predicate(at least 2 Proposal -> Validation where peers issubset peers, close_time eq signing_time)" > 5`
* Round 7: `"Predicate(at least 4 Proposal -> Proposal where peers issubset peers, previous_ledger ne previous_ledger, propose_seq lt propose_seq)" > 5`
* Round 13: `"Predicate(at least 2 Validation -> Validation where flags eq flags, ledger_sequence gt ledger_sequence, signing_time eq signing_time)" > 0`
* Round 17: `"Predicate(at least 3 Proposal -> Validation where close_time eq signing_time, previous_ledger eq ledger_hash)" > 4`

The inner threshold counts distinct eligible authors supporting the left message;
the outer threshold counts observer nodes within an eligible recorded UNL group.
The strong flip_flags result suggests flag/ledger differences as an effect hint,
not proof of root cause. insufficient_unl_overlap has a pure but incomplete
representative group. byzzfuzz_4424 and close_time_zero remain mixed/fragmented.
random_ledger_hash has only two failures and shares its group with 43 others;
recall 1 therefore does not imply good separation. rare_or_unknown has just five
included cases, with the sixth explicitly deferred.

Supplied provenance (unchanged): byzzfuzz_4424 = 184 ga_recorded_violation_pool_merge
and 13 isolated_configuration; close_time_zero = 164 ga_recorded_violation_pool_merge
and 35 isolated_configuration; flip_flags = 188 mutation_presence_no_rand_hash;
insufficient_unl_overlap = 309 ga_recorded_violation_unclassified and 2
isolated_configuration; random_ledger_hash = 2 isolated_configuration;
rare_or_unknown = 5 ga_recorded_violation_backup_merge.

All 18 predicates, round scores and match counts are in
`results/xrpl-new-provisional-20261028/SUMMARY.md`; all 108 category/group metric
rows are in `CATEGORY-SCORES.md` and unrounded in `run/metrics.json`. Full case and
configuration identifiers remain in `run/REPORT.md`. Machine-verifiable results
include `run/verification.json` and parent `score-audit.json`: saved-state replay,
ordinary-set selection, literal witnesses, all 108 score rows and exact-F1
representative choice checks passed. No signature or receiver-order claim follows.

Finalization measured 1101.472 seconds (18.36 minutes), peak working set
3,780,194,304 bytes, retained output 1,616,250,680 bytes at receipt time, temporary
staging 0 bytes. Original trace processing measured 5297.666 seconds (88.29 min).
The completion automation is stopped. Independent summary/audit command executed:

```powershell
.venv/Scripts/python.exe -B results/xrpl-new-provisional-20261028/summarize.py
```

## 2026-10-27 full run blocked after complete candidate processing

The user requested full-cohort analysis after reviewing the pilot. Current run:
`results/xrpl-new-full-20261027-fast/run/`, supervised by a pipeline that captures
`run.log`, invokes saved-state/literal-witness verification on success, and writes
`verification.log` on success and `exit-code.txt`. The run exited 1 after all
978 candidates were processed: 977 evaluated (902 failures, 75 successes), one
blocked. Seven indexed invalid cases are separately excluded; all 985 available
cases are accounted for exactly once. No ranking, full-category metrics or
selected-witness verification was performed. Pilot results below are not full
results. The 20-minute completion heartbeat was deleted after terminal inspection.

The blocked part-01 case is
`rare_or_unknown/2026_06_15_08h32m_00s/xrpld_3.1.0-local/delay-random__partition-random_bipart__byzz-random/no_fitness/G38T6`.
Its supplied label remains `rare_or_unknown`, outcome `violation`, provenance
`ga_recorded_violation_backup_merge`. A read-only packet diagnostic found 19,657
forwarded Validation rows with 35 decoded public author keys absent from its
seven-node identity map. Their post-mutation bytes equal the originals. The
first affected CSV row is 2 in `iteration-1/action-1.csv`. These are unmapped
authors, not malformed packets. Their origin and signature validity are not
established. No author was replaced with a transport forwarder.

Retained terminal evidence in the full-run parent: `blocked-case-diagnostic.json`
and `terminal-accounting.json`. The run retains `audit-0975.jsonl.gz`,
`inputs-0975.json`, all 977 compressed states, and per-case dispositions.
Saved state IDs match dispositions without duplicates and true states are subsets
of observed states. These checks are not saved-state selection or literal-witness
verification. Treating unmapped authors as outside recorded UNLs or excluding the
case requires an explicit methodological decision before ranking resumes.

Measured full attempt: 5297.666 seconds (88.29 minutes); parent peak working set
1,454,784,512 bytes; sum of individual process peaks 3,052,617,728 bytes (an upper
bound, not simultaneous usage); retained output 3,286,388,131 bytes at receipt
time; temporary staging 0 bytes. Worker peaks are in `run/resources.json`.
Diagnostic command actually executed:

```powershell
.venv/Scripts/python.exe -B results/xrpl-new-full-20261027-fast/diagnose_blocked_case.py
```

This retained script emits only public identities and safe metadata and refuses
to overwrite its receipt. All input recordings and previous run outputs remain
unchanged.

The initial full run `results/xrpl-new-full-20261027/run/` completed nine cases
and was interrupted to address measured scaling costs (large cases took
115–165 seconds). It remains as auditable, incomplete evidence. The replacement
run starts fresh and uses exactly the same cohort, grammar and approved policies.

`src/protocols/xrpl_new_evaluator.py` now stores numeric field/author snapshots
and memoizes atomic comparison signatures. For each fixed type pair, predicate
truth depends only on atomic comparison outcomes, operand availability and left
support (capped at four, the largest author threshold). Repeated signatures cannot
change monotone true/observed states or their earliest witnesses. Global snapshot
versions also skip repeated occurrences when neither history nor right author
support changed. Histories and literal witnesses retain original occurrence order.
The original vector evaluator is retained as `evaluate_history_arrays_v1` and
ordinary loops remain available with `optimized=False`.

32 adapter tests passed before the replacement launch, including five seeded
randomized full-grammar comparisons against both original evaluators, plus exact
single-worker/two-worker result equivalence. The accelerated four-case pilot
matches the previous baseline pilot byte-for-byte for catalog, states, selection,
metrics, cohort and literal witnesses. The first nine full-run cases likewise
match original states and earliest witnesses. Receipts:

* `results/xrpl-new-fast-pilot-20261027/`
* `results/xrpl-new-large-case-check-20261027/comparison.json`: 68,044 candidate
  rows; 17.301 seconds and identical states/witnesses versus the original
  164.732-second case. These are observed timings, not a controlled benchmark.
* `results/xrpl-new-full-20261027-fast/first-nine-reference-comparison.json`

The full configuration now uses four worker processes, collecting results in
the original case order. This preserves failure-bit indexing and tie ordering.
Per-case dispositions are flushed immediately in `case-status.jsonl`; progress
is available in `progress.json`. Worker peak working sets are reported separately
from the parent, with their sum explicitly labelled a conservative upper bound.
Witness CSV rereads use the same 128 MiB field limit as initial trace reads.

```powershell
.venv/Scripts/python.exe -m pytest tests/test_xrpl_new_codec.py tests/test_xrpl_new.py tests/test_xrpl_new_isolation.py -q --basetemp tmp/xrpl-new-parallel-tests-20261027
.venv/Scripts/python.exe -u -B scripts/xrpl_new_isolation.py run --config configs/xrpl-new.json --inventory results/xrpl-new-inventory-20261026-final --out results/xrpl-new-full-20261027-fast/run
```

## Inputs and inventory

The two immutable roots are `xrpl_data/part-00/bug_isolation` and
`xrpl_data/part-01/bug_isolation`. Part 1 has no index or scripts directory;
the supplied part-0 global index is joined to independently discovered case
directories relative to each root. Absent index paths are availability records,
never executions. The source ZIP and unextracted part 2 are not read by this adapter.

Inventory `results/xrpl-new-inventory-20261026-final/` accounts for all 985 cases:

| Source | Failed (`violation`) | Successful (`ok`) | Indexed invalid |
|---|---:|---:|---:|
| part-00 | 451 | 38 | 3 |
| part-01 | 452 | 37 | 4 |
| Total | 903 | 75 | 7 |

All cases have exactly one iteration. The 6,898 absent index paths are not
executions in this cohort. No duplicate identifiers, required-file
gaps, empty required CSVs, or conflicts between the checked index/specification/
error-log evidence were found. The 978 non-invalid cases remain **candidates**
until their full traces pass decoding and consistency checks. Inventory does not
claim every packet was decoded. Case dispositions, all file sizes, metadata
hashes, labels, image names, iterations and trust evidence are in `cohort.jsonl`.
The invalid reason is explicitly attributed to the supplied index and README
(interceptor panic); a failed-termination verdict does not override invalidity.

## Approved topology policy

The user approved `recorded_unl_groups_v1` on 2026-10-26, subject to evidence for
the meaning of empty UNLs. The inventory found:

* 642 empty configurations: all 4,494 validator startup logs report seven
  trusted validators and quorum six.
* 343 explicit overlapping configurations: all 2,401 startup logs report five
  trusted validators and quorum four.

The logs record an own master key and six/four configured entries respectively.
The final inventory checks every own public key against the corresponding
case/iteration identity map; each analyzed case repeats that check. Startup
scan line references and normalized-UTF-8 prefix hashes are retained;
the scan is bounded to 2,000 lines and does not claim trust remained static later.
Empty configuration means the full recorded node set, including self, for this
evidence-checked dataset. Missing/inconsistent evidence blocks analysis.

For each destination, eligible authors are that destination's UNL. Self-authored
relays are eligible when self is listed. Byzantine designations never exclude
authors or observers. Distinct-author support is separate from observer support:

* Author thresholds are the legacy 1, 2, 3, 4 distinct authors of a message body.
* Observer groups are the distinct UNL sets. The overlapping topology exactly
  recovers `{0,1,2,3,4}` and `{2,3,4,5,6}`, with `>0` through `>4` observers in
  either group. Fully trusted runs use `{0,...,6}`, with `>0` through `>6`.
* Historical October 28 results apply `>t` independently to observed and true
  node sets. From October 30 the default shares any-node observation across all
  topology-supported thresholds, matching PBFT/RedisRaft's context convention.
  A threshold unsupported by a run's groups remains unobserved under either rule.

Multiple iterations are explicitly rejected pending a case-aggregation decision;
there are none in this cohort. No pairs span iterations.

## Decoding and histories

`src/protocols/xrpl_new_codec.py` declares only the reviewed Proposal/Validation
protobuf schemas, using protobuf 5.29.5. The declarations were checked against
the supplied `scripts/ripple_pb2.py` (generated with 5.26.1). Dataset helper code
is not executed. XRPL-py 5.2.0 supplies the Base58Check node-key decoder and full
inner serialized-object codec. Its parser/serializer and key-decoder source were
reviewed locally; canonical round-trip checking prevents duplicate fields or
trailing-object bytes from being silently discarded. This is a format check,
not signature verification or receiver acceptance.

Dependency references: [XRPL-py 5.2.0](https://pypi.org/project/xrpl-py/5.2.0/),
[XRPL-py source](https://github.com/XRPLF/xrpl-py), and the supplied schema whose
SHA-256 is retained in each extraction-evidence manifest. Direct dependencies
are in `requirements-xrpl-new.txt`; the tested complete environment is pinned
in `requirements-xrpl-new-lock.txt`. The legacy requirements file is unchanged.

Frames must contain one exact-length uncompressed six-byte-header packet.
Unsupported flags/compression, malformed bodies, invalid hash lengths, invalid
public-key encodings and type mismatches have explicit statuses. Post-mutation
bytes are used whenever nonempty, even when corrupt; there is no fallback.
Missing fields retain `None` and cannot make a comparison observed or false.
Key identity is decoded from the message author, separately from its transport
forwarder and destination. Only public identity columns are consumed from
`node_info`; private keys, seeds and full-info strings are never retained.

Histories follow CSV record order per destination. They are **interceptor order**,
not proven arrival or processing order. A positive-copy row contributes one
recorded occurrence with its copy count; synthetic inter-copy observations are
not invented. Repeated recorded rows remain separate occurrences. Drops remain
in audit accounting and never enter histories. A drop's action sentinel
4294967295 has no forwarding-delay meaning. The same sentinel on a forwarded
row blocks analysis. CSV fields may be up to 128 MiB; larger/malformed fields
produce an explicit case error. Other message types are audited outside the
declared vocabulary.

Forwarded candidate decoding/identity errors block ranking for the selected
cohort; they are not silently removed or relabelled invalid. Dropped malformed
packets are audited separately and do not alter forwarded histories.

The user approved `matching_values_and_presence_v1` on 2026-10-26: messages
merge distinct-author support when their available identity values and their
missing-field patterns match. Missing values never become comparison operands.
Different presence patterns remain distinct identities. This decision is explicit
in all checked-in configurations and covered by a hand-worked regression test.
No missing-field candidate messages occur in the four-case real smoke.

## Predicates, selection and evidence

Separate Proposal/Validation dataclasses preserve legacy constructors. The shared
`build_predicates` generates up to three comparisons, with every predicate
mentioning `consensus_hash` removed before evaluation/selection. Consensus hash
remains part of validation content identity when available. The baseline has
3,136 base predicates (21,952 observer-threshold predictors). The explicitly
one-comparison smoke has 208 base predicates (1,456 predictors).

Evaluation follows the legacy Algorithm 2 snapshots: left author support is from
earlier occurrences; the right support includes the current occurrence. The
NumPy implementation is checked against ordinary loops and hand-worked histories.
Missing operands leave just the dependent predicate unobserved. A predicate's
true state implies its observed state; false means observed with no true witness.

The shared `ObservationAccumulator`, `select_groups` and `score_groups` preserve
Increase, Importance and greedy assignment. Native score ties use lexicographically
sorted predictor text (explicit deterministic adapter order). Category, scenario,
configured mutation, Byzantine designation, image, fitness and verdict details
are absent from messages and predicates. Only binary outcome enters ranking.
Supplied `violation_type` and `label_source` enter post-selection reporting without
more-specific diagnoses. Category representatives maximize exact Fraction F1,
with earliest selection round resolving equal F1. Precision, recall, F1, F0.5,
known/unknown counts and successful matches are retained.

Fresh output directories are mandatory and must be outside input roots. Outputs:

* Configuration, exact command, revision, full dirty status, runtime/dependency
  versions, source snapshots/hashes and extraction-evidence manifest.
* Full inventory, smoke scope, invalid exclusions, adapter dispositions and
  analyzed cohort. Used trace files and identity/configuration files are hashed.
* Stable catalog, compressed true/observed per-case states, per-row audit and
  compressed witness candidates. No raw input staging is used.
* Every greedy round, assigned/all-hit memberships, unassigned failures,
  successful matches, complete category scores and full-name readable report.
* Selected witnesses include literal original/post-mutation packets, source
  part, case, iteration, CSV record/physical-line references and distinct-author
  support rows. Their fields and observer thresholds are independently checked.
* Runtime, peak working-set memory and retained-output size. Witness candidates
  and audits are retained evidence, not hidden temporary files.

## Commands actually executed

Environment: Windows, project Python 3.12.14. Run from the repository root.

```powershell
.venv/Scripts/python.exe -m pip install --index-url https://pypi.org/simple PyYAML==6.0.3 protobuf==5.29.5 xrpl-py==5.2.0
.venv/Scripts/python.exe -m pip check
.venv/Scripts/python.exe -B scripts/xrpl_new_isolation.py inventory --config configs/xrpl-new.json --out results/xrpl-new-inventory-20261026-final
.venv/Scripts/python.exe -m pytest tests/test_xrpl_new_codec.py tests/test_xrpl_new.py tests/test_xrpl_new_isolation.py -q --basetemp tmp/xrpl-new-tests-05
.venv/Scripts/python.exe -B scripts/xrpl_new_isolation.py run --config configs/xrpl-new-smoke.json --inventory results/xrpl-new-inventory-20261026-final --out results/xrpl-new-smoke-20261026-final-a
.venv/Scripts/python.exe -B scripts/xrpl_new_isolation.py run --config configs/xrpl-new-smoke.json --inventory results/xrpl-new-inventory-20261026-final --out results/xrpl-new-smoke-20261026-final-b
.venv/Scripts/python.exe -B scripts/xrpl_new_isolation.py compare --out results/xrpl-new-smoke-20261026-final-a --other results/xrpl-new-smoke-20261026-final-b
.venv/Scripts/python.exe -B scripts/xrpl_new_isolation.py verify --out results/xrpl-new-smoke-20261026-final-a
.venv/Scripts/python.exe -B scripts/xrpl_new_isolation.py check-examples --config configs/xrpl-new.json --inventory results/xrpl-new-inventory-20261026-r2 --out results/xrpl-new-mutation-checks-20261026
.venv/Scripts/python.exe -B scripts/xrpl_new_isolation.py run --config configs/xrpl-new-pilot.json --inventory results/xrpl-new-inventory-20261026-final --out results/xrpl-new-pilot-20261026-final
.venv/Scripts/python.exe -B scripts/xrpl_new_isolation.py verify --out results/xrpl-new-pilot-20261026-final
```

These destinations already exist; choose new names when repeating commands.
The independent runner is also registered in `scripts/run_analysis.py` through
`--protocol xrpl_new --xrpl-new-config <config> --out <fresh-directory>`;
`--xrpl-new-inventory <inventory-directory>` is optional. Its grammar and inputs
are controlled by the dedicated configuration, not legacy CLI defaults.

The smoke/pilot deterministically choose the smallest action-file case per
part/outcome (ties by full path): two invalid cases are recorded as excluded;
four usable cases are analyzed. This selection favors small traces and is not a
representative evaluation cohort. Both topologies and both source parts occur.
The two known mutation witnesses are checked separately in full extracted part 0:
close time 845417766 -> 0 with both hashes preserved, and flags
0x80000001 -> 0x88000001.

Earlier failures retained: initial pip access failed DNS in the sandbox; the
authorized network installation succeeded. Pytest's default sandbox temp path
was unavailable; a fresh workspace `--basetemp` fixed test setup. The first real
smoke (`...-dev`) completed analysis but failed Windows memory reporting because
the process handle lacked an explicit ctypes argument type; that call was fixed.

## Validation status and limitations

All 27 adapter tests pass. The combined final adapter/legacy suite reported
160 passed, 8 skipped and 3 failures, all three caused by
missing historical XRPL data `data/buggy-7-1-0-6-small-scope/1686951117`.
Synthetic legacy XRPL parser/outcome/oracle tests now pass. The missing historical
data failures are not claimed fixed, and recordings were not fabricated to hide
them. No shared analysis code or legacy protocol implementation was edited.
The complete test output is `results/xrpl-new-validation-20261026/pytest.txt`.
Exact combined test invocation (exit 1 only for the three missing-data tests):

```powershell
.venv/Scripts/python.exe -m pytest tests/test_xrpl_new_codec.py tests/test_xrpl_new.py tests/test_xrpl_new_isolation.py tests/test_xrpl_protocol.py tests/test_pbft_protocol.py tests/test_pbft_paper_baseline.py tests/test_pbft_delivery.py tests/test_pbft_semantic_identity.py tests/test_redisraft_protocol.py tests/test_redisraft_grammar.py tests/test_redisraft_local_v5.py tests/test_cache_protocol.py tests/test_predicates_generic.py tests/test_ablation.py tests/test_run_analysis_cli.py -q --basetemp tmp/xrpl-new-final-tests
```

Final measurements (bytes, not MiB; retained size measured before writing the
small resource receipt itself):

| Run | Seconds | Peak working set | Retained output | Temporary staging |
|---|---:|---:|---:|---:|
| Inventory final, 985 cases | 23.912 | 84,537,344 | 8,961,074 | 0 |
| One-comparison smoke final-a | 10.995 | 126,222,336 | 10,355,786 | 0 |
| Identical smoke final-b | 10.627 | 125,034,496 | 10,355,873 | 0 |
| Three-comparison optimized pilot final | 25.759 | 467,791,872 | 16,919,888 | 0 |

The one-comparison smokes include ordinary-loop evaluation checks. The earlier
three-comparison development pilot also checked ordinary loops on every history:
153.105 seconds, 465,965,056 bytes peak working set. Its retained configuration
has `reference_check: true`. The final three-comparison pilot measures the
optimized evaluator (`reference_check: false`); its catalog, states, selections,
metrics and literal witnesses exactly match that reference-checked pilot.

Both final smoke runs have identical catalogs, decompressed states, selections,
memberships, metrics, analyzed cohorts and decompressed selected witnesses.
Receipts under `results/xrpl-new-validation-20261026/`:

* `repeat-comparison.json`: all six reproducible artifacts and SHA-256 values.
* `smoke-verification.json`, `pilot-verification.json`: state replay, ordinary-set
  selection equivalence and literal witness checks.
* `pilot-reference-comparison.json`: final optimized baseline equals the
  ordinary-loop-checked baseline on identical case histories.

Compile checks and `git diff --check` also passed. These are four-case pilot
measurements, not a full-cohort evaluation or a representative runtime estimate.
All action CSVs together occupy 95,551,782,109 bytes. Full candidate trace reading
has now been performed; the terminal identity conflict above prevents final
category results.

Topology and iteration decisions are settled for the inventoried cohort. The
full trace pass exposed unmapped authors in one case; resolve that policy before
continuing to final category analysis. For a future full run, use a fresh output
directory:

```powershell
.venv/Scripts/python.exe -B scripts/xrpl_new_isolation.py run --config configs/xrpl-new.json --inventory results/xrpl-new-inventory-20261026-final --out results/xrpl-new-full-<unique-run-id>
.venv/Scripts/python.exe -B scripts/xrpl_new_isolation.py verify --out results/xrpl-new-full-<unique-run-id>
```

Omit `--inventory` to repeat the complete physical inventory. A reused inventory
checks the index and all selected metadata/trust evidence before analysis;
it is a frozen availability cohort, so newly added cases require a new inventory.
Full analysis is gated on all selected traces passing; adapter errors retain
evidence and prevent ranking. Findings are category separation/effect hints,
never proof of a root cause, valid signatures or actual receiver-processing order.
