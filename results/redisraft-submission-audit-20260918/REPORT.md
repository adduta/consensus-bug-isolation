# RedisRaft submission-readiness review

Date: 18 September 2026. Reviewed checkout: `3e0a3d8e5716d809e66f500a3194f72e2a146c8a`, with pre-existing uncommitted changes. This audit changed no production code, raw data, labels, or historical result files.

## Assessment

**The latest reported arithmetic is reproducible. The evidence supports a retrospective diagnostic-family grouping case study, but does not yet establish reliable isolation of independent RedisRaft defects or general superiority over PRED.** The central submission risks are the meaning of the labels, the excluded evaluation population, highly unequal family sizes, and failure-consequence features. These are methodological limits even when all software checks pass.

The latest full local-event experiment materially differs from the earlier network-only experiments. It should be the explicitly named main experiment if its results are used. The beginning of `HANDOFF.md` still describes the September 8/10 results; that is not the latest RedisRaft result.

I independently recomputed all selected ranking maxima, native counts, greedy assignments and partition arithmetic for four completed configurations on the latest cohort. All matched. I also replayed 152 raw cases and ran 105 focused tests. Detailed scope and limitations appear below.

## 1. How ISOLATION is applied to RedisRaft

### Inputs and protocol adaptation

The active runner is [`scripts/redisraft_isolation.py`](../../scripts/redisraft_isolation.py). It reads the frozen scenario-label inventory, checks hashes of the log/status/model trace, applies eligibility checks, extracts observations, and calls the shared statistical selector. Diagnosis names and paper bug IDs are used for evaluation; the selector uses binary failure outcomes and observations.

There are three distinct representations:

| Representation | Events | Meaning of order |
|---|---|---|
| Legacy scheduler | Forwarding attempts and selected scheduler events | Scheduler trace order; not confirmed delivery |
| Schema-3 receiver | AppendEntries, AppendEntries responses, RequestVote, RequestVote responses, including heartbeats | Serialized pre-enqueue handoff order at the destination |
| Latest schema-5 extension | Network handoffs plus LogRestore, RestoreResult, LogRead and LogDecode | Unified serialized network/local event order per node and boot |

The latest read/decode view excludes LogPersist and LogApply. Its local fields include log indices, term, commit/applied indices, phase, context and outcome. Call/read IDs validate linkage but are not predicate fields. Local observations describe execution of instrumented implementation code; the resulting method is no longer network-message-only isolation.

[`redisraft_receipts.py`](../../src/protocols/redisraft_receipts.py) checks stream inventory, hashes, schema, node/boot/PID and sequence. [`redisraft_local_v5.py`](../../src/protocols/redisraft_local_v5.py) additionally validates local operation/call linkage. Missing lifetime streams are accepted only when also absent from the validated inventory. This prevents unnoticed later deletion, but does not prove every originally missing stream was correctly uninitialized.

Pre-enqueue handoff is not evidence of completed enqueue or completed Raft handling. Local event order is not global distributed causality. Thread-local restoration/application context can be inherited by nested diagnostic callbacks. Entry/return markers alone do not imply success; a decode NULL result alone does not imply a crash.

### Predicates and evaluation

[`SchedulerGrammar`](../../src/analysis/redisraft_grammar.py) uses the current shared predicate builder/evaluator in [`cache.py`](../../src/analysis/cache.py). It enumerates ordered pairs of event types with zero through the configured maximum number of type-compatible comparisons. It includes predicates with no field comparison. A pair requires two occurrences; this is not a check over two fields of a single occurrence.

For network messages, equal represented bodies accumulate distinct sender IDs within the destination's history. Requests retain full decoded payload identity; response identity omits correlation-only `msg_id`. Requests require one sender, responses permit one or two. Local events have occurrence identity and threshold one. These are explicit adaptation choices, not protocol invariants inferred by the algorithm.

Evaluation resets at every boot. Predicates cannot connect events across boots or nodes. A physical node counts once if any boot satisfies a predicate. Wrapping a predicate with `> 0`, `> 1`, or `> 2` requires it to hold at one, two, or three distinct nodes. Qualifying pairs whose comparisons fail are observed-false; no qualifying pair is unobserved. The statistical context therefore varies by predicate.

The latest completed run uses at most one comparison and 6,708 wrapped predicates. The restoration-only control uses two comparisons and 15,975 predicates. The unfinished read/decode configuration uses two comparisons and 128,400 predicates. Earlier schema-3 network runs use 1,260 or 9,336 predicates at the respective bounds.

### Statistical objective

For a predicate at a greedy step, let `fT`/`fF` count remaining failed runs observing true/false, and `sT`/`sF` count successful runs observing true/false. Unobserved runs contribute to neither bucket.

```text
Failure  = fT / (fT + sT)
Context  = (fT + fF) / (fT + fF + sT + sF)
Increase = Failure - Context
Coverage = log(fT) / log(number of remaining failures)
Importance = harmonic_mean(Increase, Coverage)
```

[`fault_localization.py`](../../src/analysis/fault_localization.py) filters for positive Increase, chooses maximum Importance, assigns all remaining matching failures to that group, removes those failures from every candidate's statistics, and repeats. Successful cases remain. Singleton support is assigned zero Importance but can still be selected if eligible. There is no confidence-bound stopping rule or multiple-comparison correction.

Consequences: the objective rewards failure association and coverage, not diagnosis purity. Removal is irreversible. A strong generic failure marker can merge different diagnoses before later candidates get a chance to separate them. Reported group precision is also different from the precision of applying that predicate independently to all runs.

## 2. Labelling: useful evidence inventory, limited ground truth

The active labeller is version **2.3**, [`scripts/label_redisraft.py`](../../scripts/label_redisraft.py), invoked for extracted data by [`label_redisraft_directory.py`](../../scripts/label_redisraft_directory.py). Its hash matches the frozen latest label summary. The README's description of the current labeller as unchanged v1.1 is stale.

The labeller separates node sections, stdout/stderr, detected process lifetimes, crash-report envelopes and stack windows. It retains raw line references, assertions, named frames, unmatched evidence and multiple findings. It assigns operational paper IDs from stack/assertion rules, plus a richer taxonomy naming observed conditions and caller paths. It distinguishes primary and secondary findings and assigns confidence statuses automatically.

These are meaningful strengths: labels are not assigned from the learned isolation predicate, execution number or observed campaign frequency; incomplete cases are retained; paper IDs and additional diagnoses are separate; raw evidence and hashes permit review.

### Material threats to label validity

1. **Diagnostic identity is not defect identity.** A failed persisted-entry read reached through RequestVote versus restoration may have one underlying corruption cause. Conversely, one assertion/caller path may arise from several distinct defects. A stack shows where failure manifested, not necessarily where the corrupt state originated. No independent fix/replay intervention was performed in this audit.

2. **“Confirmed” is a rule-generated evidence status.** Matching a paper signature is promoted to confirmed; matching an assertion can do the same. `validate_redisraft_root_causes.py` checks coverage, preserved IDs/outcomes and optional deterministic output. It does not prove causal correctness or validate the result against an independent human oracle. Describe these as diagnostic labels, and state the meaning of confidence explicitly.

3. **Attribution can be ambiguous.** Concurrent or nested backtraces lack full thread correlation, and stderr assertions are node-scoped rather than reliably PID-scoped. The code explicitly preserves those limits. In the latest inventory, 515 confirmed/supported failures still carry an interleaving warning; **23 of the 1,609 partition-scored cases** carry that warning. “Complete diagnosis” does not mean independently deinterleaved ground truth. There is no demonstrated blinded double annotation or inter-rater agreement result here.

4. **The numeric paper mapping is operational, not recovered author ground truth.** Only IDs 3, 4, 5 and 8 are positive in the latest data, with supports 1,224, 2, 24 and 12; supports overlap. The 13 scored diagnostic families are not 13 independently rediscovered paper bugs. In particular, the paper describes IDs 11–13 as term-update failures; the script uses a crash stack containing `raft_set_current_term` and the relevant receive caller. That does not check the full higher-term input/state/persistence behavior. [ModelFuzz paper, Table 3](https://arxiv.org/html/2410.02307v3).

5. **An issue signature is useful corroboration, not a repair oracle.** The `handleBeforeSleep`/`e == 0` signature assigned to paper ID 8 is present in [upstream issue #648](https://github.com/RedisLabs/redisraft/issues/648). Matching this report does not establish the originating cause of every local execution with that assertion.

6. **Binary outcomes measure recorded failure, not complete consensus correctness.** Of 2,618 failures, 1,890 have crash/assertion evidence while the harness status says success; only 728 are also status-flagged failures. The union policy deliberately recovers these failures and is reproducible. It is not a client-history safety/linearizability/liveness oracle. “No recorded failure” must not be reported as a proved-correct execution.

7. **The corpus includes harness and diagnostic failures.** There are 22 recorded diagnosis labels across all failures, including test-network and secondary crash-reporter paths. The scored subset includes seven primary harness cases. Excluding these seven barely changes the aggregate comparison, but the scope must remain explicit.

## 3. Results and their reliability

### Denominators

The latest collection attempted 25,000 executions; 24,968 were retained. The 32 collection exclusions include receipt/logger errors, missing artifacts and validation failures. These are documented, not additional method-specific exclusions. All four audited configurations have identical cohort and label hashes and group all 2,618 failures.

Partition metrics score **1,609 failures (61.46%)**. They exclude 347 with incomplete diagnoses and 662 with zero or multiple eligible primary diagnoses: **38.54% of recorded failures**. All excluded failures still participate in ranking and assignment. The score is conditional on a selected diagnosis population, not an estimate for every failure. The missingness is plausibly related to failure complexity; it must not be treated as random.

The scored population has 13 families. RequestVote last-log-entry decode accounts for 1,109/1,609 (68.92%); the next families have 201 and 173 cases. Several families have just one, three or six cases. Exact raw log hashes are unique across all retained runs, but that does not establish independent schedules, independent bugs or independent statistical repetitions.

### Independently reproduced latest metrics

Percentages. Precision/recall/F1/F0.5 are B-cubed on the same 1,609 cases. Merge is the fraction of differently labelled pairs grouped together; fragmentation is the fraction of same-label pairs separated. Group counts include all failures.

| Configuration | Groups | Precision | Recall | F1 | F0.5 | Merge | Fragmentation |
|---|---:|---:|---:|---:|---:|---:|---:|
| ISOLATION read/decode, max 1 | 5 | 68.03 | 95.86 | **79.58** | 72.22 | 54.90 | 0.92 |
| PRED, site observed | 21 | **77.37** | 71.29 | 74.21 | **76.07** | **10.08** | 30.64 |
| PRED, absent as false | 2 | 50.42 | 99.88 | 67.01 | 55.96 | 99.78 | 0.03 |
| ISOLATION restoration, max 2 | 45 | 75.27 | 38.95 | 51.34 | 63.44 | 10.35 | 66.60 |
| One group containing every failure | 1 | — | 100.00 | 66.97 | — | 100.00 | 0.00 |

ISOLATION gains 5.37 percentage points of F1 over site-observed PRED, while losing 9.34 points of precision and 3.85 points of F0.5. This is a precision/recall trade-off, not an unconditional win. Current absent-as-false PRED performs almost identically to putting every failure in one group.

The leading ISOLATION predicate is:

```text
LogRestore -> LogRead, with LogRestore.applied == LogRead.target,
at at least one physical node.
```

It matches 2,383 failures and 26 successes: binary failure precision 98.92%, recall 91.02%. Nevertheless, its assigned group combines **ten scored diagnosis families**. Of its 2,383 members, 982 are excluded from partition scoring. Among the 1,401 scored members, 1,109 are the dominant RequestVote decode family, but restoration decode, membership, append/write, apply, flush and other diagnoses are also present. Strong failure association is not strong bug separation.

The second group contains 210 failures, of which 184 are scored and 183 have the post-restore empty-log-index diagnosis. This is a useful concentrated diagnostic group. Its selected predicate has 18 candidates tied within 1e-12 in the saved residual cohort; the specific predicate text is not a uniquely supported explanation.

### Additional sensitivity checks from this audit

Restricting to confirmed single-primary cases gives F1 81.46% for read/decode ISOLATION and 75.18% for site-observed PRED (1,560 cases). Removing primary harness diagnoses gives 79.93% and 74.52% (1,602 cases). Thus those two restrictions do not remove the aggregate F1 advantage.

An exploratory macro average of each diagnosis's best-group F1 instead gives **19.97% for ISOLATION and 34.26% for site-observed PRED**. This equally weights the 13 families and uses the same scored domain. It permits different labels to choose the same group and is optimistic post-hoc group selection, not a replacement accuracy metric. Its value here is to show how the conclusion changes when rare families receive equal weight.

Merging decode caller labels into one broad condition changes F1 to 92.30% for ISOLATION and 67.64% for site-observed PRED. This is a taxonomy sensitivity, not a justified causal relabelling. It shows why the definition of “bug family” is central to the result.

### Baselines, temporal interpretation and experiment design

The native PRED policy observes every manifest site/value in every execution, treating absence as false. Site-observed PRED observes both Boolean outcomes only when the site executes. Both retain the same true occurrences and share the statistical selector. The policies materially change the ranking context.

Native PRED first selects an INFO callback branch matching 2,617/2,618 failures and no successes. Site-observed PRED first selects a failed payload/terminator-read branch. These source mappings were checked against the saved instrumented build, not assumed from today's source line numbers.

The latest local-event predicates also need temporal caution. In the new raw sample, every matching case's first saved node-level witness of the leading pair occurs after a decode NULL return: 85 sampled failures and all 26 matching successes. This supports an observed sequence, not failure onset or causality. NULL can be nonfatal; local streams and concatenated logs have no demonstrated common crash-relative clock. Both PRED and the local extension can see diagnostic consequences. This is legitimate for explicitly retrospective triage, but unsuitable evidence for a pre-failure predictor or causal diagnosis without an ablation.

The restoration-to-read/decode full-run improvement is **confounded by changing both vocabulary and comparison bound**. A full matched-bound restoration-1 versus read/decode-1 comparison is absent from the inspected completed artifacts. The read/decode-2 run stopped progressing at 5,600/24,968 in its saved log and has no completed result; metadata still says running. Do not treat it as a completed negative result or omit its resource limitation from the experiment history.

The full schema-5 collection records three nodes, five requests, horizon 100, four collection workers, one repetition and `seed: null`. Analysis is deterministic/replayable from the artifacts, but collection is not a seeded independent replication. No held-out selection/evaluation or independently repeated campaign-level uncertainty estimate was established in this audit. Individual fuzz executions are not automatically independent experimental units.

For context, the earlier independent audit of September 8/10 network-only campaigns reports B-cubed F1 29.78/43.99% for one-comparison ISOLATION versus 75.95/76.14% for site-observed PRED. This review inspected those reports and implementations but did not freshly recompute those historical cohorts. Their contrasting results should remain in the submission. Differences across campaigns cannot be attributed solely to the local vocabulary. [Earlier audit](../redisraft-independent-audit-20260914/REPORT.md).

## 4. What was verified here

- **All four latest configurations:** every selected predicate is a maximal eligible candidate within numeric tolerance; all 73 selections, counts, Importance values, greedy memberships, unassigned sets and saved partition metrics reproduce independently from the saved observations. All saved source snapshot hashes match their manifests.
- **Common cohort:** identical cohort/label hashes; 25,000 collection-ledger identities reconcile to exactly the 24,968 retained labels; exclusion and diagnosis counts recomputed independently.
- **Raw sample:** fixed seed 20260918; 152 cases, comprising 106 failures and 46 successes, stratified by diagnosis/status and augmented with group examples and all 26 successes matching the leading predicate. Four input hashes per case and receipt hashes validated; paper IDs, failure labels and diagnosis findings replay exactly. Independently parsed PRED occurrences match. An occurrence-pair reference matches all five selected predicates, including true/false/unobserved states: 760 evaluations.
- **Source provenance:** all 33 saved PRED instrumentation source hashes match current accessible copies of the collection build; the v2.3 labeller matches the saved label hash.
- **Tests:** 105 passed in 16.78 seconds, Python 3.12.10, NumPy 2.2.6, pytest 8.3.5.

Independence limits: ranking and metric checks do not import the production selector or metric functions. The raw pair reference reuses the predicate definitions and receipt parser; raw label replay reuses the production labeller. These establish implementation consistency, not independent semantic or causal correctness. The sample is deliberately stratified/targeted and is not an unbiased estimate of label accuracy. No new fuzz campaign, repair intervention, exhaustive raw relabelling, or rehash of every raw input was performed.

The first version of the audit-only PRED regex omitted `WHILE` sites and failed on the first sampled case. The auditor was corrected to accept recorded site kinds and the entire sample rerun successfully. Both attempt logs are preserved; no production behavior was changed.

## 5. Submission priorities

1. **Fix the claim and terminology first.** Report diagnostic-family grouping under the defined crash/assertion oracle. Reserve “root cause,” “distinct bug” and “confirmed defect” for cases with stronger evidence. Show the scored/total denominator and exclusions beside every headline score.
2. **Validate labels independently.** Freeze the taxonomy/rules; have reviewers blinded to method assignments annotate a stratified sample including uncertain, interleaved and multi-primary cases. Report agreement/adjudication and retain unknowns. Use minimized replay and source-fix interventions for the major claimed defect families.
3. **Use a fair, explicit comparison.** Treat site-observed PRED as an explicit baseline variant and show absent-as-false as well. Include the trivial single-group comparator, per-family support, precision/recall/F0.5, merging and fragmentation. Do not rely on a single sample-weighted F1 ranking.
4. **Separate representation, search bound and observation timing.** Complete a fixed-cohort, fixed-bound local-event ablation and test sensitivity to diagnostic/post-failure observations. Preserve incomplete attempts. Measure instrumentation effects because serialization, locking and extra event traffic can change schedules.
5. **Obtain independent repetitions.** Freeze the chosen configuration before new campaigns, record seeds/build/runtime details, and report campaign-level variation. Do not present execution-level resampling as independent evidence of superiority across campaigns or real defects.
6. **Package the artifact.** Designate canonical latest outputs, include the frozen build/data manifests, correct stale v1.1 instructions and stale running statuses, and supply a portable dependency specification. Several analysis helpers require old hashes of current checkout files and will reject today's PBFT-only source changes; run from the recorded source snapshot or make version selection explicit. Do not silently substitute current code for historical snapshots.

Suggested defensible result statement:

> On one retained three-node RedisRaft fuzzing cohort of 24,968 executions, the local-event ISOLATION configuration grouped all 2,618 recorded failures into five groups. Among 1,609 failures with complete single-primary heuristic diagnoses, it achieved B-cubed F1 79.58%, versus 74.21% for site-observed PRED, with lower precision and F0.5 and more cross-family merging. These results characterize retrospective grouping of diagnostic signatures; they do not establish independent defect identities or out-of-sample superiority.

## Reproduction and artifacts

Run from the repository root. These scripts write only their own audit outputs; historical inputs remain read-only. Required packages for these audit scripts are NumPy and, for the test command, pytest plus the existing project environment.

```powershell
.venv/Scripts/python.exe -B results/redisraft-submission-audit-20260918/audit.py
.venv/Scripts/python.exe -B results/redisraft-submission-audit-20260918/raw_check.py
.venv/Scripts/python.exe -B results/redisraft-submission-audit-20260918/inventory_check.py
.venv/Scripts/python.exe -m pytest tests/test_redisraft_grammar.py tests/test_redisraft_labeller.py tests/test_redisraft_labels.py tests/test_redisraft_local_events.py tests/test_redisraft_local_v5.py tests/test_redisraft_protocol.py tests/test_redisraft_receipts.py tests/test_validate_redisraft_root_causes.py tests/test_rq2_metrics.py -q --basetemp results/redisraft-submission-audit-tests-NEW
```

- [audit.json](audit.json): ranking, metrics, ties, label-policy sensitivities, snapshot/current-source differences and input hashes.
- [raw-check.json](raw-check.json): sample identities, raw paths/hashes and per-predicate witnesses.
- [inventory-check.json](inventory-check.json): population, exclusions, label confidence, build source verification and temporal witness counters.
- [audit.py](audit.py), [raw_check.py](raw_check.py), [inventory_check.py](inventory_check.py): reproducible checks.
- [Latest native output](../redisraft-local-full-20260916-run1/read-decode-one-comparison-20260916/run/summary.json), [paired comparison](../redisraft-local-full-20260916-run1/pred-comparison-20260916-full/analysis/comparison.json), [collection configuration](../redisraft-local-full-20260916-run1/collection-config.json).

The latest source snapshots differ from today's shared entry/cache/base files and PBFT adapter. The restoration snapshot also predates the change to the RedisRaft grammar's default comparison bound; its explicit saved bound remains two. These differences were recorded, not silently declared unchanged. No mismatch was found within the saved source snapshots themselves.
