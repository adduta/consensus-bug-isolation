# PBFT implementation audit against the paper and supplied repository

The restored PBFT implementation closely follows the supplied repository's core
algorithm, but the complete PBFT pipeline cannot be certified as a faithful
implementation of the paper. There are confirmed errors in reconstructing PBFT
received messages, a consequential message-identity abstraction, and differences
between the paper's description and the published repository itself.

No production source, raw data, labels, caches or experiment results were changed.

## References and scope

- Paper: Levin N. Winter, *Statistical Bug Isolation for Consensus Systems*, June
  25, 2023, supplied as `C:/Users/Alexandra/Downloads/Thesis (1).pdf`.
  Sections 3.2–3.4 and Algorithms 1–2 were read and visually inspected on PDF
  pages 4–5. Sections 4.3–4.4 and 5.2 provide evaluation and removal context.
- Repository: `https://github.com/levinwinter/consensus-bug-isolation`, pinned to
  `00544b714cc6f52eef6444604978c65002a30bdc`, dated October 15, 2025.
  This is the supplied repository's current version. It is not established to
  be the exact version used for the 2023 paper's experiment. Source files and
  hashes are preserved in `upstream/` and `upstream-manifest.json`.
- Local implementation: the working-tree PBFT paper baseline restored from
  `ba5b6d82`, with its historical evaluator in `src/analysis/pbft_paper.py`.
  Audited source snapshots are in `local/`.
- Corpus: all 2,800 PBFT executions, 420 failures. The frozen inventory and raw
  hashes from the prior full-cohort experiment were used. No new full ranking
  or comparison with PRED was run.

## Findings by component

| Component | Comparison with supplied repository | Comparison with paper |
|---|---|---|
| Predicate construction | Same 0–3 comparison enumeration for identical field schemas | Same Cartesian-product approach, with PBFT-specific vocabulary and one excluded type pair |
| Local ordered-pair evaluation | Same PredicateState class and equivalent evaluator on tested fresh histories | Matches literal Algorithm 2 on the tested histories and the same message-equivalence relation |
| Sender thresholds | Same distinct-sender set mechanism | Matches the mechanism, but PBFT message equality can combine different bodies |
| Process tolerance | Four-replica counting replaces XRPL UNL-specific counting | Appropriate protocol adaptation, no cross-node event pairing |
| Failure, context, Increase, Importance | Numeric agreement in all 400 count configurations | Formula agrees, but inputs to context do not always follow the paper's observed-only definition |
| Greedy selection/removal | Identical scores, selected predicates and groups in 40 synthetic cohorts | Matches failing-run removal described in Section 5.2, while Section 3.4's wording about all runs is broader |
| Unobserved predicates | Both implementations turn these into false report entries | Does not preserve the three-valued run semantics of Sections 3.2–3.4 |
| PBFT inbox reconstruction | PBFT-specific, absent from upstream | Confirmed violations of the received-history input requirement |
| ReplicaCommit local event | PBFT-specific extension | Compatible with a declared local-event extension, not part of the original network-only vocabulary |
| Evaluation labels | Separate from selection, which uses binary outcomes | PBFT heuristic diagnoses are not independently validated defect identities |

## 1. The core algorithm is not a new PBFT ranking implementation

The upstream grammar generated 4,496 predicates for its own field schema. The
restored generic builder produced exactly the same predicate multiset when given
that schema. The configured PBFT vocabulary produces 19,864 base predicates and
79,456 run-level tolerance variants.

There were 32,736 predicate evaluations across 341 fresh synthetic histories,
including same-type and cross-type pairs, repeated sends, distinct senders,
thresholds 1–3 and sender-set comparisons. Local results matched both the
upstream evaluator and an independently written occurrence-based Algorithm 2
reference in every case. This is bounded verification, not a proof over every
possible trace or equality definition.

Failure probability, context and Increase agreed for 400 configurations of
failing/passing true/false counts. Importance agreed wherever Increase was
positive. Forty synthetic cohorts produced identical greedy choices, scores and
assigned memberships. Replacing upstream passing-run sets with counts preserves
these scores when run identities are unique, as they are in this cohort.

Both versions rank by the harmonic-mean Importance formula, not diagnosis F1.
Comments calling it Tarantula do not describe the actual formula. Diagnoses do
not influence candidate selection. Lack of confidence intervals is not a newly
introduced PBFT omission. Section 3.4 explicitly simplifies uncertainty handling
because predicates are evaluated on every run.

## 2. Unobserved-as-false behavior is inherited from upstream

The upstream `scripts/main.py`, lines 84–88 in the saved source, initializes
entries regardless of `result.observed`. The restored local path deliberately
does the same in `scripts/main.py:99`. Both pipelines therefore emit false
entries even when no relevant event pair occurred in a run.

The paper describes three states and conditions the context on predicate
observation. An illustrative checked configuration shows why the distinction
matters: two failures satisfy a predicate, two passing executions observe it
false, and 96 passing executions never observe it. The paper's Increase is
`1 - 2/4 = 0.50`. Counting all unobserved runs as false gives
`1 - 2/100 = 0.98`.

This is a paper-versus-code discrepancy. The site-observed variant tested earlier
is closer to the paper's written semantics, while the restored variant matches
the supplied repository. It was incorrect to imply that changing this policy was
required to match the supplied code. No policy was changed during this audit.

## 3. Failing-only removal matches the supplied code

Both implementations remove `failure_true` and retain passing runs where the
predicate is true. A direct recursive test confirms that a passing-true example
survives the first removal in both versions. See upstream
`src/analysis/fault_localization.py` around `removed` and `filtered_reports`.

Section 3.4 can be read as removing all true runs. Section 5.2 explicitly
describes removing failing runs when explaining the example. Consequently,
failing-only removal is not a confirmed PBFT bug and is not evidence of a local
departure from the supplied implementation. The earlier unresolved concern is
resolved for code fidelity.

## 4. PBFT-specific parser errors are confirmed on the real corpus

Upstream reads messages from receiver logs, using `Received ProposeSet` and
`Received Validation` markers. PBFT instead reconstructs inboxes from scheduler
send records. That can be a valid adaptation only if delivery outcomes are
accounted for correctly.

The restored parser in `src/protocols/pbft.py:200` checks only the immediately
following line for a drop or mutation and does not handle omissions. PRED logging
can occur between a send and its delivery callback. Auditing every send block up
to the next send found:

| Problem | Affected network messages | Affected executions |
|---|---:|---:|
| Dropped messages incorrectly retained | 3,995 | 1,375 |
| Omitted messages incorrectly retained | 407 | 217 |
| Delivered body-changing mutations ignored | 556 | 417 |

Execution counts overlap and must not be added. The corpus contains 535,767
numeric-endpoint network send records, 13,281 logged drops, 407 logged omissions,
and 1,269 body-changing numeric-endpoint mutations. These are recorded callback
facts, not independent instrumentation of actual receiver timing.

Concrete examples:

- `out copy/tests-D1-C0/out1.txt:305` sends PrePrepare from 0 to 3. The drop is
  at line 311, after five PRED records. The parser retains it.
- `out copy/tests-D0-C1-as/out11.txt:99` sends Commit from 3 to 1. The very next
  line records an omission. The parser retains it because it checks only Dropped.
- `out copy/tests-D0-C1-as/out102.txt:493` sends Commit with view 0. Line 501
  changes the delivered view to -445609560. The parser uses view 0.

These errors can create sender support from undelivered messages, change message
comparisons, and remove evidence of the actual injected fault. Their exact effect
on a new full ranking has not been measured in this audit. They are sufficient
to withhold end-to-end validation, regardless of the historical table's scores.

## 5. PBFT equality is a consequential abstraction

The paper requires the left-hand messages to have the same body. Upstream does
not enforce literal equality of every raw JSON byte or key. Its Proposal and
Validation classes compare their represented semantic fields and exclude sender
identity. Therefore, full raw JSON equality must not be presented as the only
implementation mandated by upstream.

However, PBFT equality discards important information:

- `ViewChange.__eq__` at `src/protocols/pbft.py:87` compares only new view and
  last sequence. Prepared and checkpoint proofs do not affect identity.
- `NewView.__eq__` at line 151 compares the view and proof counts, not proof
  contents.
- PrePrepare equality omits timestamp, client and digest. Prepare and Commit
  equality omit digest. The relevance of each omission depends on protocol
  semantics and the available data, rather than all omissions being equally bad.

For example, two ViewChange messages with equal view and last sequence but
different prepared proofs supply a two-sender threshold under current equality.
They do not have identical bodies in the literal definition from Section 3.2.

The historical first predicate is
`at least 2 ViewChange -> NewView where new_view_no gt new_view_no`, tolerance
greater than zero. On unchanged historical delivery reconstruction, it matches
233 failing executions. Requiring the complete recorded ViewChange body to match,
excluding only its outer replica ID, reduces this to 128. This is a single-predicate
sensitivity check, not a new full-run result or a claim that JSON equality is the
best PBFT definition. Proof order and semantic proof equivalence require an
explicit decision. The evidence establishes that identity materially affects
the published predicate.

## 6. Adaptations and lesser limitations

- A four-replica observer population and tolerance levels 0–3 are sensible PBFT
  adaptations of XRPL's UNL-specific population and 0–4 tolerance. Algorithm 1's
  printed 1–n tolerance range is not identical to the zero-based upstream code.
  The operative rule remains that the observer count must exceed tolerance.
- Restricting comparisons to fields with compatible meanings follows Section
  3.3. The particular PBFT field categories remain protocol-specific choices.
- `ReplicaCommit` exposes a node-local application event. It does not merge
  histories across nodes. This is an extension, not an implementation error.
- Excluding `ReplicaCommit -> ReplicaCommit` removes 2,984 base candidates. The
  code's rationale that self-comparisons add noise is not experimentally
  established here. The grammar is exhaustive only within this chosen exclusion.
- Reply observations are not required by the supplied XRPL code or the paper's
  restricted consensus-message vocabulary. The restored PBFT version contains
  no Reply type or client-observer stream. Whether to extend it is a separate
  research choice.
- Both upstream and local evaluators mutate message peer sets. Re-evaluating the
  same objects can change results. A three-event example changes from unobserved
  to true on a second evaluation in both implementations. Fresh-trace tests
  agree with Algorithm 2. No evidence here establishes that this reuse hazard
  caused the historical full-run result.
- Equal native scores use first encounter as a tie-break. PBFT constructs its
  message-type list from a set, so tied choices need not be reproducible across
  processes. This is an additional reproducibility concern, not evidence of
  incorrect score arithmetic.
- The original paper reports per-predicate precision, recall and F-scores. Later
  B-cubed partition metrics in this project answer a different aggregation
  question and must not be compared directly with the paper's per-predicate F1.

## Recommended order of work

Keep the restored baseline and this audit as separate evidence. The first change
to consider is only PBFT inbox reconstruction: filter recorded drops/omissions
and use the delivered mutated body across intervening PRED records. Keep message
equality, grammar, ranking and labels fixed for that comparison.

Then define what constitutes the same PBFT message for sender support. Test that
single choice separately. Finally, if useful for the thesis, compare upstream
unobserved-as-false semantics with the paper's observed-only context, naming
them explicitly instead of silently treating one as the unique original method.

## Reproduction

```powershell
.venv/Scripts/python.exe results/pbft-paper-code-audit-20260918/audit.py
.venv/Scripts/python.exe results/pbft-paper-code-audit-20260918/additional_checks.py
```

`verification.json` contains raw examples, body-identity witnesses, differential
results and the immutable-source check. `additional-verification.json` records
generation and upstream aggregation checks. The first synthetic test attempt
used a subclass for the second message type, which did not model independent
protocol verbs. The audit fixture was corrected to use distinct types before
the reported verification. Production code was never modified.
