# RQ3: Contribution of local events to diagnostic grouping

## Evaluation perspective

RQ3 examines whether local events help ISOLATION form useful groups of
labelled failures and describe execution effects that provide a sensible
direction for investigation. Precision measures the concentration of a label
within a selected group, while recall measures how much of that label the
group brings together. The selected predicate adds a description of the
recorded relationship shared by those executions. Its diagnostic value lies
in connecting a labelled effect to a concrete aspect of execution to inspect.

The quantitative comparison therefore concerns label grouping; interpretation
of the predicates explains the associated effect hints. These are complementary
forms of evidence. The interpretation is based on event and field semantics,
supported by PBFT event-pair examples and RedisRaft saved predicate memberships.
It is not a separate measurement of developer debugging effort.

## PBFT: connecting content effects to local commitment

Local commit events connect the network-level description of an operation to
the operation recorded as committed by a replica. This additional observation
allows ISOLATION to bring substantially more content-related failures into a
common diagnostic group. Operation Corruption recall increases from 42.22% to
97.78%, and Split Brain recall increases from 34.78% to 91.30%. Their F1 scores
increase from 59.38% to 84.62% and from 49.23% to 80.00%, respectively.

The representative local-event group contains 59 failures, including 44
Operation Corruption and 42 Split Brain positives. Because the labels overlap,
the group can characterize effects that occur together. It provides a common
focus for investigating those effects, without separating the two labels
within the group. Its precision is 74.58% for Operation Corruption and 71.19%
for Split Brain. These values describe the breadth of the diagnostic focus
alongside the higher coverage. Operation Corruption's precision-sensitive
F0.5 remains nearly unchanged, decreasing from 78.51% to 78.29%; Split Brain's
F0.5 increases from 65.57% to 74.47%.

The predicate relates an earlier proposal to a later local commit at the same
view and sequence number and compares different operand positions. A match
can occur when both events contain the same asymmetric operation, such as
(1,2). Against the workload's original equal-operand operations, this points
toward operand contents at commitment as a relevant effect to inspect. The
hint concerns recorded operation contents; it need not describe a value change
between the proposal and commit. Successful matches are retained in the
evidence and distinguish the predicate's broader matches from its assigned
failure group.

For Timeout after View Change, the representative network predicate and its
150-member group remain unchanged. Network observations already supply the
selected diagnostic description for this category. For Agreement Violation in
Later View, the local-event representative group contains two positives and
no other assigned failures. Precision increases from 60.00% to 100.00%, while
recall decreases from 37.50% to 25.00%; F1 changes from 46.15% to 40.00% and
F0.5 from 53.57% to 62.50%. This is a more focused group with narrower coverage.
Its predicate relates a local commit to a later different-operand proposal
at the same sequence position, directing attention to content consistency
across those observations. The category has only eight positives, so this
finding provides a small, specific example of the diagnostic effect.

## RedisRaft: local log state supplies specific and broad effect hints

RedisRaft local events expose restoration state, disk-read targets and decode
observations. These make it possible to describe effects in terms of internal
log operations, in addition to the surrounding network traffic. The three
views use the same executions and one-comparison limit, allowing the
contribution of restoration to be distinguished from the broader read/decode
vocabulary.

The clearest specific contribution is the empty-log category. Network-only
selection produces a representative group containing 61 of its 293 positives,
with 49.19% precision and 20.82% recall. Adding restoration produces a group
containing all 293 positives and one known negative: precision reaches 99.66%,
recall 100.00%, and F1 increases from 29.26% to 99.83%. No successful execution
matches that restoration predicate in this corpus.

The selected relationship, `LogRestore -> LogRestore where applied eq index`,
gives this strong concentration of the empty-log label a local execution
description. It directs inspection toward the relationship between recorded
applied and log indices in the restoration observations. That relationship is
a meaningful hint associated with the empty-log effect; the equality alone
does not require either index to be zero or establish successful restoration.

Adding read/decode events provides a broader hint associated with failures
involving log access and decoding. The leading predicate relates restoration
state to a subsequent disk-read target through `applied eq target`. Its group
contains all 2,055 RequestVote-decode positives, yielding 86.75% precision and
100.00% recall for that label. F1 increases from 39.42% with network events
alone to 58.67% with restoration and 92.90% with the full vocabulary. The
recorded restoration/read relationship gives a concrete direction to inspect
alongside the RequestVote-decode finding.

This first group contains 2,383 failures with positive findings from 20 of the
22 categories. It therefore supplies a broad local-log diagnostic focus shared
by several effects, rather than a distinct group for each caller or condition.
The difference matters when interpreting category scores. For example, the
14 AppendEntries-write positives are concentrated more specifically in the
network-only representative group: their F1 is 59.57%, compared with 1.36%
when all 14 enter the broad full-vocabulary first group. Local events are
particularly useful for some effects, while network-only descriptions remain
more discriminating for others.

The empty-log category also illustrates the interaction between local hints
and greedy assignment. Under the full vocabulary, 84 of its positives enter
the first group and 209 enter the representative second group. The second
group retains 99.52% precision with 71.33% recall and F1 of 83.10%. This is a
change in how related effects are grouped; the observations and labels remain
the same. Keeping the restoration-only view makes the more specific empty-log
hint visible alongside the broader read/decode result.

## Answer to RQ3

Local events improve ISOLATION's diagnostic usefulness by exposing recorded
execution effects that network messages alone do not directly describe. In
PBFT, local commitment observations bring together substantially more
corruption and split-brain-labelled executions and point toward operation
contents at commitment. In RedisRaft, restoration observations provide a
highly specific description associated with empty-log failures, while
read/decode observations provide a broader description covering log-decoding
effects. The contribution combines useful label grouping with interpretable
relationships that direct attention toward relevant execution behaviour.

The comparisons also show why the event vocabulary matters: a broad hint may
cover several related effects, while a narrower vocabulary can produce a more
specific group. Precision and recall make that distinction explicit. The
findings support local events as a useful source of diagnostic information
within the evaluated protocols and datasets, alongside network observations.

## Presentation and scope

Present every supported PBFT category and all 22 RedisRaft categories in the
complete tables. Use the examples above to explain both specific and broad
hints, with membership transitions where they clarify a result. Keep exact
predicate wording, supports, known/unknown denominators and successful matches
available in the appendix. Group count alone is not an effectiveness measure.

The interpretation concerns recorded effects and possible directions for
inspection. It does not require individual predicates to identify defects.
The experiment did not measure developer debugging effort or establish the
timing of every matched event relative to failure. RedisRaft selection was
rerun from fixed saved observations and reproduced exactly; fresh full-corpus
raw-event inspection was unavailable. These qualifications belong in the
methods and limitations, while the results should lead with the diagnostic
contributions demonstrated by the comparison.

Evidence: the complete PBFT and RedisRaft tables, memberships, predicates and
verification receipts are retained in `results/pbft-rq3-20261014-full/run/` and
`results/redisraft-rq3-20261017-full/run/`. No analysis, labels or experimental
results were changed to produce this writing draft.
