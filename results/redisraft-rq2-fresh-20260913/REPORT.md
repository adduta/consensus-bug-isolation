# RedisRaft ISOLATION and PRED: September 8 and September 10

**Conclusion:** These experiments support a limited, dataset-specific answer to RQ2. ISOLATION finds some repeatable fault-associated communication patterns, including a useful high-recall clue for the small AppendEntries file-write family. It does **not** reliably separate the broader set of primary failure diagnoses. The current PRED runner mostly produces a broad failure indicator, but preserving PRED's unobserved-site distinction substantially improves its discrimination and outperforms ISOLATION on the evaluated partition metrics. Neither method establishes the upstream cause of persisted-log corruption or a repair.

All four native runs completed successfully on fresh inputs. The statistical core, current grammar, and v2.3 labels were not changed. The additional PRED run is an explicitly named observation-semantics sensitivity replay, not a silent replacement of the requested baseline.

Read [METHOD.md](METHOD.md) for thesis context, exact evaluation definitions, exclusions, provenance, and reproduction commands. [TABLES.md](TABLES.md) lists **every returned predicate**, its importance and diagnosis metrics, and the source conditions/excerpts for every PRED site. [All scores](analysis/all-scores.csv) includes every supported label, confusion counts, unknowns, and F0.5, rather than only the most frequent label.

## Completed runs

| Dataset | Method | Retained scenarios | Failures | Groups | Unassigned failures |
|---|---|---:|---:|---:|---:|
| Sep 8 | ISOLATION | 24,808 | 2,010 | 33 | 5 |
| Sep 10 | ISOLATION | 24,534 | 2,348 | 26 | 2 |
| Sep 8 | PRED-current | 24,808 | 2,010 | 4 | 0 |
| Sep 10 | PRED-current | 24,534 | 2,348 | 7 | 0 |
| Sep 8 | PRED-site-observed | 24,808 | 2,010 | 18 | 0 |
| Sep 10 | PRED-site-observed | 24,534 | 2,348 | 21 | 0 |

There were no further exclusions during these runs. The original 25,000-scenario campaigns had already lost 192 and 466 scenarios to startup or receipt-measurement failures. Pass means **no recorded failure in the bounded scenario**, not proof of correctness.

## The first predicate actually selected

These are the first selections by importance, not predicates chosen afterwards for the best F1. Scores below evaluate their assigned failing-run group against the **named diagnosis**. Different targets are shown because their diagnostic associations differ; this table alone is not a head-to-head accuracy comparison. Precision excludes explicitly unknown labels.

| Method / day | Diagnosis evaluated | Importance | Group size | TP / support | Precision | Recall | F1 | F0.5 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| ISOLATION / Sep 8 | AppendEntries file-write failure | 0.221227 | 40 | 17 / 17 | 43.59% | 100.00% | 60.71% | 49.13% |
| ISOLATION / Sep 10 | AppendEntries file-write failure | 0.264476 | 43 | 22 / 22 | 52.38% | 100.00% | 68.75% | 57.89% |
| PRED-current / Sep 8 | RequestVote last-entry read failure | 0.957538 | 2,002 | 1,321 / 1,324 | 66.52% | 99.77% | 79.82% | 71.27% |
| PRED-current / Sep 10 | RequestVote last-entry read failure | 0.949371 | 2,333 | 1,665 / 1,668 | 71.86% | 99.82% | 83.56% | 76.12% |
| PRED-site-observed / Sep 8 | RequestVote last-entry read failure | 0.911010 | 964 | 949 / 1,324 | 98.65% | 71.68% | 83.03% | 91.74% |
| PRED-site-observed / Sep 10 | RequestVote last-entry read failure | 0.910241 | 1,228 | 1,215 / 1,668 | 99.02% | 72.84% | 83.94% | 92.38% |

### ISOLATION: a repeatable triage clue, but not the write-failure mechanism

Both days select:

```text
at least 1 RequestVote -> AppendEntries
where RequestVote.log_term > AppendEntries.log_term
observed at more than 0 processes
```

The fields are respectively the candidate's **last-log term** and AppendEntries' **previous-log term**. They are not necessarily terms of entries at the same index. This relationship can occur legitimately with different log prefixes, delayed requests, and changing leaders. It does not express a failed file write, invalid buffer state, or corrupted persisted entry.

Nevertheless, the result is useful: the same small groups retrieve every recorded AppendEntries file-write diagnosis on both days. The stack-based diagnosis identifies the `FileWrite -> LogAppend -> raft_append_entry -> raft_recv_appendentries` path. The predicate therefore provides a repeatable context in which to inspect that path. It does not explain the underlying memory/I/O defect, and only 17/40 and 22/43 members have that recorded diagnosis; each group also contains one unknown case for this label.

The condition also holds in **94 and 87 successful scenarios**. Applied to all retained runs, its precision for the write diagnosis drops to **12.78% and 17.05%**, with F1 **22.67% and 29.14%**. Failure-group triage and standalone diagnosis are different claims.

The other selected ISOLATION predicates compare terms, log indices, vote/append response outcomes, or sender sets. They identify election, replication, and response-order contexts. None directly tests the persisted decoder, membership reconstruction state, file-write error, or test-harness memory condition identified by the diagnoses. Comparing unequal terms or different senders is not itself a consensus invariant violation.

### Later ISOLATION groups: partial enrichment and substantial fragmentation

For the dominant RequestVote read diagnosis, the best assigned group by post-hoc F1 is rank 21 on Sep 8 and rank 15 on Sep 10:

| Day / rank | Predicate | TP / support | Precision | Recall | F1 | F0.5 |
|---|---|---:|---:|---:|---:|---:|
| Sep 8 / 21 | RequestVote -> AppendEntriesResp; equal sender sets; tolerance > 0 | 592 / 1,324 | 76.09% | 44.71% | 56.33% | 66.73% |
| Sep 10 / 15 | AppendEntriesResp -> AppendEntriesResp; unequal sender sets; tolerance > 0 | 958 / 1,668 | 72.52% | 57.43% | 64.10% | 68.90% |

These describe communication contexts rather than the reason a log read fails. They also differ between campaigns. Independently applied to all runs, their RequestVote-diagnosis precision is only **7.50% and 8.11%**. Their more favorable group scores partly rely on knowing that the run failed and removing earlier groups.

Many early and late groups contain only two or three failures. A 100% precision result on such a group often has less than 1% recall. The full tables retain these selections; they are not robust bug predictors simply because they are pure. Several large later groups still mix restoration, voting, and other diagnoses.

### PRED-current: the INFO callback overwhelms discrimination

Both days select:

```c
// PRED BRANCH redisraft/src/redisraft.c:1782:5 1
if (rr->raft) { ... }  // inside handleInfo
```

This tests whether a Raft object exists while generating INFO output. It is a diagnostic/reporting path, not a condition explaining the fault. It occurs in 2,002/2,010 and 2,333/2,348 failures and no successes, merging almost all failure diagnoses. The remaining groups contain only 1-5 cases. The second predicate is a read-error check, but only 2/3 failures remain for it because the first group has already removed the others.

This is the kind of broad failure predictor Winter distinguishes from a bug-isolating predictor. Its high RequestVote F1 reflects that diagnosis's prevalence and near-total failure coverage, not successful separation of causes.

Numbered paper-bug scores are particularly misleading without unknown counts. For Bug 3, this group's conditional precision is **93.63% / 93.98%**, but it contains **1,029 / 1,287 members with unknown Bug-3 status**. Only **45.50% / 42.13%** of all group members have a recorded Bug-3 match. Unknowns must not disappear from the interpretation.

### PRED with site observations preserved: stronger diagnostic value

With unvisited sites kept unobserved, the INFO predicate no longer gains importance merely from site visitation. Both days instead select:

```c
// PRED BRANCH redisraft/src/log.c:235:5 1, in pageReadEntry
FileRead(&p->file, e->data, length) != length ||
FileRead(&p->file, crlf, 2) != 2 ||
crlf[0] != '\r' || crlf[1] != '\n'
```

This is a concrete read/format error condition. It causes `pageReadEntry` to return NULL; `pageGet` then asserts `ety != NULL` in the diagnosed caller paths. It tells a developer more about the immediate failure than the selected message-order predicates. It still cannot determine which disjunct failed or why the entry/offset/buffer became invalid, and the same reader is shared by multiple callers. The strong association with RequestVote is empirical, not encoded in this branch.

Other source predicates also offer useful but bounded clues:

- `test_network_wrapper.c:407`, value 0, means the polling-loop signal condition became false. Its second group captures 345/365 and 283/297 post-restoration empty-index diagnoses, with F1 **72.33% / 65.43%**. This is a lifecycle/shutdown correlate; it does not itself identify the bad log index.
- `util.c:393`, `util.c:398`, and `log.c:212/223` identify malformed or unreadable persisted-entry components. Several small groups are subcases of the same read-failure family, not evidence of distinct bugs.
- `file.c:95`, value 1, is `write()` returning a negative result during `FileFlush`. Its assigned group retrieves the AppendEntries file-write diagnosis with P/R/F1/F0.5 **93.33/82.35/87.50/90.91%** on Sep 8 and **57.58/86.36/69.09/61.69%** on Sep 10. This is an I/O error clue, but neither co-occurrence nor the combined log's line order proves it initiated the diagnosed crash.
- Other selected membership/normal protocol branches and tiny tail groups remain weak, mixed, or low-recall correlates. All their conditions and scores are retained in the complete tables.

## Whole-partition discrimination

These B-cubed scores evaluate the same complete, single-primary-diagnosis failures for all methods: **1,516 Sep 8 cases and 1,720 Sep 10 cases**. Approximately a quarter of failures are excluded because diagnosis is incomplete or there is not exactly one supported primary diagnosis. These are diagnosis-family scores, not validated independent-defect scores.

| Day | Method | Precision | Recall | F1 | F0.5 |
|---|---|---:|---:|---:|---:|
| Sep 8 | ISOLATION | 52.32% | 20.82% | 29.78% | 40.16% |
| Sep 8 | PRED-current | 40.06% | 99.47% | 57.12% | 45.50% |
| Sep 8 | PRED-site-observed | 73.20% | 78.91% | 75.95% | 74.28% |
| Sep 10 | ISOLATION | 51.03% | 38.65% | 43.99% | 47.96% |
| Sep 10 | PRED-current | 45.34% | 99.54% | 62.30% | 50.88% |
| Sep 10 | PRED-site-observed | 74.25% | 78.13% | 76.14% | 74.99% |

ISOLATION improves purity over the current near-single-group baseline, but fragments same-diagnosis pairs heavily: **79.13% / 62.75%** of such pairs are separated. PRED-current merges **99.55% / 99.36%** of different-diagnosis pairs; its high recall and moderate F1 should not be mistaken for good separation. PRED-site-observed has a much better balance: fragmentation **23.63% / 23.36%**, and different-diagnosis pair merging **14.45% / 12.32%**.

Removing test-harness primary diagnoses barely changes these conclusions. Coarsening all caller-specific persisted-log-read diagnoses gives ISOLATION F1 **31.20% / 48.46%** versus **70.82% / 70.44%** for site-observed PRED. Thus the gap is not removed simply by merging those caller labels. The broad current baseline scores well on some coarse metrics because one class then dominates even more; that is not a mechanism diagnosis.

Freezing one day's selected order and applying it to the other day gives ISOLATION B-cubed F1 **32.50%** (Sep 8 -> Sep 10) and **41.22%** (Sep 10 -> Sep 8). Site-observed PRED gives **76.12% / 75.94%**. This is a consistency check, not blinded held-out validation: both campaigns were already available during project development.

## What RQ2 can and cannot claim

A defensible answer is:

> On the two retained RedisRaft campaigns, ISOLATION identifies some reproducible communication patterns associated with diagnosed failures, but does not consistently cluster executions into homogeneous, complete diagnosis families. Its first predicate provides a high-recall triage clue for a small file-write family; broader read/restoration families remain mixed and fragmented. A PRED baseline that preserves the distinction between unobserved and observed-false sites achieves substantially better diagnosis-family discrimination here. These results do not establish reliable separation of independently verified root causes across consensus protocols.

It would be unsupported to claim that ISOLATION generally outperforms source predicates, that its message predicates explain the corruption mechanism, or that the current label inventory proves almost every root cause is known. Conversely, saying that ISOLATION provides **no** diagnostic value would overlook its repeatable coverage of the file-write family.

The cross-protocol part of RQ2 remains incomplete. The supplied draft's PBFT results and Winter's XRP results use different label definitions, workloads, observation mechanisms, and protocol features. This run does not revalidate PBFT or make their percentages directly comparable. Reliable causal claims would require independent fault identity/repair or controlled reproduction, clearer primary-vs-secondary attribution, and a frozen baseline/grammar evaluated on comparable protocol cohorts. Rare numbered bugs need substantially more evidence.

## Verification

- Four full native runs completed; all same-day cohorts, labels, outcomes, and analysis source snapshots match between methods.
- 54 focused tests passed; five XRPL-specific cases were deselected. The initial three integration failures were due to Git's ownership check and passed with a process-local repository setting.
- Smoke runs used 100 scenarios each. Replaying captured observations reproduced their exact native groups; unknown-label and F0.5 arithmetic checks passed.
- All **317** supported native group/numbered-bug score rows match the independently generated analysis table, including confusion counts, unknown counts, precision, recall, F1, and F0.5.
- Group disjointness, membership in the selected predicate's truth set, failure-only membership, and assigned/unassigned coverage were checked. Raw results and provenance remain available for audit.
