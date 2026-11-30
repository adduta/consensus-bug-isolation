# Provisional predicate interpretation, 2026-10-28

This is a post-analysis reading of the existing 977-case results. No grammar,
states, labels, ranking, exclusions or metrics were changed. Interpretations are
hypotheses, not proof of causation, valid signatures or receiver acceptance.

## Evidence and reproduction

The actual 18 predicates, thresholds and selection scores remain in
`results/xrpl-new-provisional-20261028/SUMMARY.md` and `run/selection.json`.
New retained evidence: `predicate-interpretation-evidence.json` in that parent.
It records all-predicate success/observability counts and category distributions
before/after greedy assignment, plus six illustrative original/post-payload
witness pairs, full fields, source parts and CSV references. Selection of examples
is deterministic (first matching retained witness), not representative sampling.

Command executed:
```powershell
.venv/Scripts/python.exe -B results/xrpl-new-provisional-20261028/inspect_predicate_examples.py
```
The script reads retained literal network packets and never reads private-key
columns or alters recordings. It refuses to overwrite its evidence output.

## Important interpretation distinctions

1. A recorded successful execution is not necessarily clean traffic. Rank 11 has
   a successful-case witness with a directly mutated ledger-sequence field.
2. A selected predicate expresses a pair in interceptor CSV order. The pair need
   not be adjacent, from the same author, in the same consensus round, or causally
   connected. High observer thresholds do not establish acceptance.
3. Decoded author sets represent claimed authors with keys mapped to the recorded
   validators. They do not establish signatures or voting behavior.
4. Greedy assigned group purity differs from standalone predicate specificity.
5. Timing and full-network observer conditions can encode scheduling/topology
   differences. All selected predicates with more than five observers have 43
   observed successful cases; the other 32 successes are unobserved for those
   predicates and are not negative examples.

## Concrete observations and tentative interpretations

### Ranks 11 and 12: same ledger hash, different ledger sequences

Both compare Validation to Validation with equal ledger hash, increasing ledger
sequence and different signing time. Rank 11 requires at least three left authors
and all seven observers; rank 12 requires one left author and all seven observers.

Actual successful case for rank 11:
`byzzfuzz_4424/2026_10_14_08h44m_37s/xrpld_2.6.0-byzz-bug-injected-local/random-delay-sparse_set_rules__partition-open_late_part_groups__byzz-sparse_set_rules/no_fitness/G2T5`.
At destination 0, left row 5292 has ledger sequence 8. Right row 5737 has the same
full ledger hash but post-mutation sequence 9. Decoding the original right packet
shows sequence 8: the recorded mutation changes 8 to 9 without changing the hash.
The right signing time differs by one second from the earlier content.

Interpretation: this is concrete malformed/inconsistent ledger-claim input, not
ordinary progression of a single ledger hash. It is a useful fault-injection
diagnostic. However, the execution is labelled ok, so observing this input does
not establish an execution failure or a failure of receiver validation. Whether
the receiver rejects, ignores or processes it remains untested by this adapter.

Rank 12 also has an ok witness with same hash / sequence 5 versus 6. That row has
equal original and post bytes, which does not establish absence of an earlier
mutation before relay. Rank 11 matches 51 failed and 1/43 observed successful
cases; rank 12 matches 144 failed and 6/43 observed successful cases.

### Rank 15: different hashes at the same ledger sequence

It compares disjoint author groups' Validations with different ledger hashes but
equal sequences; requires three left authors and at least one observer.
An insufficient_unl_overlap witness at destination 0 has sequence 13 on both
sides, hashes starting `6f87d669...` versus `d6f8a23b...`, author sets {1,2,3}
versus {4}, and signing times 18 seconds apart. Both inspected packets have full
validation flags 0x80000001 and unchanged bytes on their respective rows.

Interpretation: a direct diagnostic of divergent ledger claims. This is more
semantically specific than a generic timestamp equality. It does not establish
that two ledgers finalized or that a single validator equivocated. Disagreement
can be temporary and recover; source mutations and partial validations must also
be considered for other witnesses. It hits all 311 insufficient_unl_overlap
failures but also 310 other failures and 6/75 successes. Its assigned group is
only the remaining 73 insufficient_unl_overlap failures after earlier rounds.

### Rank 1: flag difference plus different hash and decreasing sequence

It matches 184/188 flip_flags failures plus 3 close_time_zero failures and zero
of 75 successful cases. In an inspected flip_flags witness, left flags are
0x80000001 and right flags 0x8040c049, with ledger sequence 7 versus 6. Original
and post bytes match on both inspected rows; this does not locate the first
mutation or establish that the packet was never mutated before being relayed.

Interpretation: a strong empirical diagnostic in this cohort, and the unusual
flag value is worth tracing. The predicate itself merely tests inequality,
however: full versus partial validation flags also differ legitimately. An
earlier high-sequence message followed in CSV order by an older low-sequence
message can arise through delay. This does not prove a node rolled back.

### Rank 13: decreasing sequence with equal flags and signing time

It matches 283 failures, not just its 202 assigned insufficient_unl_overlap cases:
the other 81 matches are 7 byzzfuzz_4424, 22 close_time_zero and 52 flip_flags.
There are zero matches among 75 observed successful cases.

Interpretation: a candidate lag/reordering or progress-divergence symptom. It
contains no UNL-overlap test and does not identify a particular root cause.
Different authors and entire-iteration pairing weaken any rollback interpretation.

### Rank 16: changing proposal close time on the same previous ledger

It requires earlier author-set superset, different close times, equal previous
ledger, at least four left authors and three observers. A successful witness has
close time 845366484 then 845366480, proposal sequence 0 then 1, the same previous
ledger and transaction-set hash, and no mutation on the inspected rows.

Interpretation: consistent with an ordinary close-time position revision during
consensus. It matches 382 failures and 6/75 successes, so it should not by itself
be described as faulty behavior. It does not test whether close time is zero.

### Remaining families

Ranks 2, 6, 8 and 10 combine same signing time with different ledger hashes,
sometimes different ledger sequences or flags. Equal timestamps do not establish
the same ledger round. Potential diagnostics of timing/progress disagreement,
but insufficient to establish inconsistency by themselves.

Ranks 3, 4, 14 and 17 compare proposal close time with validation signing time;
some also match a proposal's previous ledger to a later-recorded validation hash.
Delayed parent-ledger validations and overlapping phases are plausible benign
explanations. They are temporal/cohort associations pending witness analysis,
not established root-cause indicators.

Rank 5 repeats a ledger hash at different signing times with equal observed author
sets. This may reflect repeated ledger claims rather than a conflict; its lack
of successful matches is descriptive only. Rank 7 compares different proposal
previous-ledger hashes and increased proposal sequence with an author subset
relation. Cross-round pairs can satisfy it without a mid-round branch switch.
Rank 9 compares equal proposal close times with increased proposal sequence and
disjoint observed author sets; different validators can naturally have different
revision progress. Rank 18 tests only equal author sets and different validation
flags: this is broad and matches 10/43 observed successes. None of these alone
establishes an execution fault.

## Protocol references and limits

These primary references explain protocol semantics; the exact local modified
binary source revisions used in each recording were not verified in this review.

* [XRPL validation flags and full/partial meaning](https://xrpl.org/docs/references/http-websocket-apis/public-api-methods/subscription-methods/subscribe#validations-stream)
* [Ledger header, including index and identifying hash](https://xrpl.org/docs/references/protocol/ledger-data/ledger-header)
* [Consensus structure and recovery from divergent results](https://xrpl.org/docs/concepts/consensus-protocol/consensus-structure)
* [Proposal updates and effective close time](https://github.com/XRPLF/rippled/blob/develop/docs/consensus.md)

Useful next investigations, not performed here: trace earliest original/mutated
occurrence and relays; determine receiver acceptance/rejection with independent
evidence; align with the first outcome violation; distinguish transient from
persistent disagreement; compare against matched successful configurations.
Counterfactual execution or signature verification is outside this inspection.
