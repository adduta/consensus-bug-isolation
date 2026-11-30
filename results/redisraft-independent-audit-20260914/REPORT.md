# Independent RedisRaft PRED versus ISOLATION audit

Date: 2026-09-14. Scope: the two latest complete, comparable receiver-logging campaigns, September 8 and September 10. This is a fresh audit of existing executions, not a new fuzzing campaign.

## Assessment

**PRED with site-observed semantics is the strongest of the evaluated variants for separating the recorded diagnostic families and providing useful implementation-level clues. Neither method currently establishes the underlying causal bugs.** The current production PRED baseline mostly detects crash reporting and merges failures. ISOLATION offers some useful distinctions but substantially fragments families. Adding a second comparison makes its overall partition worse on both campaigns.

Do not interpret the current baseline's higher aggregate F1 as successful root-cause separation: its score is almost identical to assigning every failure to one group.

## How this audit avoided inheriting previous conclusions

I did not use existing README, HANDOFF, RESEARCH or result-report conclusions as evidence. I inspected the implementations, captured per-execution observations, group memberships, frozen labels, instrumentation source and sampled raw logs/receipts. Existing runner and evaluator scripts were inspected to understand the artifact formats. New ranking and metric checks were written independently, without importing the repository's ranking or metric implementation.

The audit verified every selected predicate's score, maximality among eligible candidates, residual counts and exact group membership across all eight campaign/variant combinations. Tied maxima are permitted and recorded; this validates the saved selection, without assuming a particular alternative tie order. Cohort identities, binary outcomes and label hashes agree between methods within each campaign. Saved source snapshots match their recorded hashes and the current production files.

An additional fixed-seed, stratified sample of **94 raw executions, 47 per campaign**, covers primary diagnostic families and successes. For these I checked raw input hashes, independently reconstructed PRED occurrences using a regular expression, validated receipt hashes and reran the current message feature extractor. All captured truth and observation sets matched. Receipt re-extraction shares the production parser/evaluator, so it is a reproducibility check, not an independent proof of their semantics.

## Population and measurement

| Campaign | Available valid executions | Recorded failures | Complete single-primary diagnostic failures | Diagnostic families |
|---|---:|---:|---:|---:|
| September 8 | 24,808 | 2,010 | 1,516 | 13 |
| September 10 | 24,534 | 2,348 | 1,720 | 13 |

Both campaigns targeted 25,000 executions. The evaluated cohorts omit 192 and 466 scenarios respectively under the existing input-validation/extraction policy. I did not independently re-audit every omitted scenario. Within each admitted cohort neither method receives additional exclusions.

All recorded failures participate in ranking/grouping. Partition scoring excludes 494 and 628 failures with incomplete or non-single-primary diagnoses. A label called `confirmed` is the labeller's confidence in a diagnostic witness, not intervention-based confirmation of a root cause. Multi-primary cases are not forced into a single class. Success means no recorded failure under this pipeline, not proof that every consensus property held.

B-cubed F1 measures how well each case stays with its own family while avoiding other families. Merge rate is the proportion of differently labelled pairs placed together; fragmentation is the proportion of same-family pairs separated. Lower merge and fragmentation are better. Unassigned scored failures are singleton clusters; total unassigned failures are also retained in audit.json. Family metrics are conditional on the labelled subset.

| Variant | Groups Sep 8 / Sep 10 | B-cubed F1 Sep 8 / Sep 10 | Cross-family merge % Sep 8 / Sep 10 | Within-family fragmentation % Sep 8 / Sep 10 |
|---|---:|---:|---:|---:|
| Current PRED, absent sites false | 4 / 7 | .571 / .623 | 99.6 / 99.4 | 0.6 / 0.5 |
| PRED, unvisited sites unobserved | 18 / 21 | **.759 / .761** | 14.5 / 12.3 | 23.6 / 23.4 |
| ISOLATION, one comparison | 33 / 26 | .298 / .440 | 13.3 / 33.0 | 79.1 / 62.7 |
| ISOLATION, two comparisons | 47 / 66 | .230 / .203 | 7.6 / 6.5 | 86.8 / 89.8 |
| Trivial single group containing every failure | 1 / 1 | .571 / .622 | 100 / 100 | 0 / 0 |

The PRED sensitivity variant changes observation availability only: both Boolean outcomes are observed if that site executes, and neither is observed if it does not. The recorded true occurrences, cohorts, labels and statistical algorithm remain the same. This is a separate evaluated variant; the production baseline still uses absent-as-false semantics.

Using only fully confirmed single-primary cases preserves the main result: site-observed PRED F1 is .772/.774, versus .290/.437 for one-comparison ISOLATION. Coarsening all known log-decode call paths into a shared mechanism family also leaves site-observed PRED above ISOLATION (.666/.657 versus .321/.496), although the one-large-group baseline benefits strongly from that more imbalanced taxonomy. This coarsening is a sensitivity test, not a claim that the decode failures share one causal defect.

## What the predicates explain

### Current PRED: mostly a crash-report signal

The first selected predicate in both campaigns is `PRED BRANCH redisraft/src/redisraft.c:1782:5 1`. The campaign-matching instrumented source places it at `if (rr->raft)` inside `handleInfo`, registered as the Redis module INFO callback. It is true in **2,002/2,010** and **2,333/2,348** failures, and zero recorded successes. Raw crash logs contain this INFO-path instrumentation.

This says that an initialized Raft context was seen in the INFO path; it does not say why a crash occurred. The full-log, absent-as-false representation rewards the occurrence of a crash-report-only site. Greedy removal then assigns almost all failures to it and prevents later predicates from separating those cases. With site-observed semantics, an INFO site that is true whenever it is visited has failure probability equal to its observed context probability and gains no ranking advantage.

### Site-observed PRED: a concrete local failure condition

Its leading predicate is `redisraft/src/log.c:235:5 1`: the `pageReadEntry` branch detecting a short payload read, short CRLF read, or invalid CRLF bytes. This gives a concrete condition to inspect, although it does not distinguish those alternatives or explain how the file became inconsistent.

Among complete single-primary failures, this condition has precision **98.4% / 98.8%** and F1 **.914 / .924** for the RequestVote last-log-entry decode family. It occurs in no recorded successes. There are also **197 / 255 excluded diagnostic failures** satisfying it: the quoted family precision must not be generalized to all failures. Treating every excluded case as a nonmatching case would lower precision to **78.3% / 78.3%**.

The evidence is concrete: raw failures show `ety != NULL` at `src/log.c:509`, with `raft_get_last_log_term` and `raft_recv_requestvote` in the stack; the instrumentation identifies a failed payload/terminator read in the decoder. Together these point to decoder failure. Run-level occurrence flags cannot establish which occurrence belongs to which stack, or whether it preceded the primary failure. This is a better debugging clue than a generic message-order correlation. Other selected PRED conditions, such as the test-network polling loop terminating, are still lifecycle symptoms rather than full explanations.

### ISOLATION: useful associations, weak overall explanations

The top one-comparison condition is the same in both campaigns: an ordered RequestVote then AppendEntries pair with the former's last-log term greater than the latter's, witnessed at at least one physical node. It captures all **16 / 19** complete single-primary AppendEntries file-write failures. This is useful triage evidence and shows that ISOLATION is not uniformly ineffective.

However, it is also true in **94 / 87 successful executions** and other failure families. The best-group F1 for that write-failure family is .627/.745 when scoring only diagnostic failures; the actual condition's F1 falls to **.221/.275** when successful executions are included. A good removed-group score cannot be presented as the explanatory accuracy of the condition itself.

The same comparison does not establish that a receiver processed a stale message, had a corrupt local file, or violated a Raft rule. The streams record pre-enqueue handoffs, not completed processing. Temporal comparisons can also occur during normal term changes.

## Why ISOLATION performs poorly here

1. **The objective is failure correlation, not causal-family separation.** Both methods share the same importance function and greedy removal. It optimizes increase in failure probability plus failure coverage, using only binary outcomes. Once a broad predicate removes a case, no later predicate can reassign it. Similar failures occurring under different schedules are split, while unrelated failures sharing traffic patterns can be merged.
2. **The message features omit the most directly diagnostic local state.** The receiver grammar compares message fields and sender sets across ordered pairs. It has no direct predicate for failed file reads, decoder state, restoration state or completed handler execution. Several frequent failures are local persistence/recovery problems or harness failures. This mismatch is supported by the code and raw stacks, but it is not a proof that useful message predictors cannot exist.
3. **Increasing expressiveness worsens greedy fragmentation.** Moving from 1,260 to 9,336 predicates increases groups from 33 to 47 and from 26 to 66. Fragmentation rises to 86.8%/89.8%. Extra comparisons reduce merging while splitting existing families more aggressively; they do not improve overall separation in these campaigns.
4. **Missing representational distinctions are not the dominant demonstrated barrier.** Full truth-plus-observed vectors collide across diagnostic families in only 10/1,516 and 16/1,720 one-comparison cases, with minimum forced errors of 4 and 7. With two comparisons these become zero and two cases, with minimum errors of zero and one. Distinct vectors do not guarantee generalizable classifiers, but these counts rule out identical-vector collisions as the explanation for most measured errors.
5. **The selector has no meaningful statistical stopping safeguard.** It screens on positive increase without a confidence bound or multiple-testing correction. The recursion can continue through extremely weak associations, even selecting a zero-importance singleton when no stronger eligible choice remains. More candidate predicates create more opportunities for such selections. This is a code-level concern; I did not run a new significance-control experiment.

## Research interpretation and next experiment

The defensible claim is: **on these two inspected campaigns, site-observed PRED provides the best measured diagnostic-family separation and the most concrete leading implementation clue. Current PRED merges; ISOLATION fragments.** Current PRED can outperform ISOLATION on sample-weighted F1 while providing virtually no separation. ISOLATION can outperform that baseline for some rarer families. Neither result warrants an unconditional winner across RedisRaft bugs.

The diagnostic labels are generated from assertions and stacks. Multiple decode callers may expose the same corruption mechanism, and one caller may encounter several defects. No fix/replay intervention here identifies the originating corruption. There are two inspected campaigns, no fresh held-out evaluation and no independent repetitions supporting a statistical superiority claim. Both methods also see full execution evidence, potentially including consequences of failure; this is retrospective diagnosis, not prediction before failure.

The next useful controlled experiment should hold cohort, feature extraction and observation semantics fixed, compare the current greedy grouping with a method that permits overlapping explanations or reassignment, and separately ablate post-failure/diagnostic observations. Evaluate on newly collected held-out executions with fault families validated through source fixes or replay interventions. Add receiver-local file/recovery/handler observations only as an explicitly separate representation experiment. Simply expanding message conjunctions is not supported as the next fix by these data.

The original [ISOLATION thesis](https://repository.tudelft.nl/record/uuid%3A41945f0a-39a8-4562-80bc-b33087380548) evaluated XRP Ledger. Its reported advantage should not be assumed to transfer to these RedisRaft faults.

## Reproduction and artifacts

From the repository root in PowerShell:

```powershell
$auditPython = 'C:/Users/Alexandra/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe'
& $auditPython -B results/redisraft-independent-audit-20260914/audit.py
& $auditPython -B results/redisraft-independent-audit-20260914/raw_check.py
& $auditPython -B results/redisraft-independent-audit-20260914/explanations.py
```

Executed with Python 3.12.14 and NumPy 2.3.5 on Windows. Git HEAD: `60e61eb9a91f7da77ca5acd765fbee0e3a8043b1`; the working tree was already dirty. No production source, input data, existing result or existing conclusions were changed. The scripts overwrite only their own JSON audit outputs when rerun.

- [audit.py](audit.py): independently implemented ranking and partition checks.
- [audit.json](audit.json): all eight evaluations, memberships summarized by family, sensitivity policies, source input hashes and vector collisions.
- [raw_check.py](raw_check.py), [raw-check.json](raw-check.json): reproducible sample, raw evidence excerpts with line numbers, hashes and extraction checks.
- [explanations.py](explanations.py), [explanations.json](explanations.json): selected-condition scores including successes and excluded cases; source snapshot checks.

Inputs: `results/redisraft-rq2-fresh-20260913/sep{08,10}-{pred,isolation}`, its `pred-site-observed` variants, and `results/redisraft-two-comparison-controlled-20260913/sep{08,10}-isolation`. Frozen labels are version 2.3. Raw paths are recorded per case in raw-check.json. The 94-case sample does not validate every existing ground-truth label or every receipt in the full campaigns.
