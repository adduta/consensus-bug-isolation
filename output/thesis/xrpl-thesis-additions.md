# XRPL additions to the thesis

> Insertion draft, 9 November 2026. Placement notes identify where each passage belongs. Main results use any_observer_v1 on the provisional 977-case cohort. The threshold-observer results belong to RQ4 only. All scores in tables are percentages unless identified as Increase or Importance.

## Integration edits to the surrounding text

### Introduction

We additionally evaluate supplied XRP Ledger recordings using network-message predicates over Proposal and Validation messages. This case study contributes to protocol adaptation, category grouping, and the observation-context ablation. The PRED comparison and the local-event evaluation remain restricted to PBFT and RedisRaft.

### RQ2 wording

> Suggested replacement to accommodate XRPL without implying an unavailable PRED comparison.

**RQ2. How effectively does ISOLATION group recorded failure categories across protocols?** How precisely and completely do selected groups capture the evaluated categories, and how does ISOLATION compare with PRED for PBFT and RedisRaft?

### Dataset-section opening

The evaluation uses execution traces from PBFT, RedisRaft, and XRPL. Each retained dataset contains executions with and without recorded failures, allowing ISOLATION to compare patterns across these outcomes. For PBFT and RedisRaft, ISOLATION and PRED use the same retained executions. XRPL is evaluated using ISOLATION alone. The datasets differ in how executions were generated, which events were recorded, and how evaluation labels were obtained.

### Evaluation and result-section scope

PBFT and RedisRaft retain overlapping effect and diagnostic labels. XRPL retains the supplied categories, which partition its included failures. All category labels are used only after predicate selection. The same group-evaluation measures apply to all three datasets. The comparison with PRED is restricted to PBFT and RedisRaft.

### Local-event evaluation scope

XRPL is excluded from the local-event comparison because the evaluated adapter uses only network messages and does not include local ledger events. Its network-only results do not establish whether adding such observations would improve isolation.

## XRPL Executions

> Placement: After Section 4.2, RedisRaft Executions.

The XRPL evaluation uses supplied recordings from seven-node networks, with network delays, partitions, and message mutations. The two available source parts contain 985 distinct executions. We join the supplied index to the cases present in these parts, preserving their source-part identifiers. Index entries without an available recording are outside this cohort and are not counted as executions. All available cases contain one recorded iteration.

Execution outcomes are taken from the supplied index: violation denotes a failing execution, ok denotes an execution with no recorded failure, and invalid denotes an unusable recording. The available data contain 903 failures, 75 successful executions, and seven indexed invalid cases. One additional failing execution is excluded because decoded Validation authors cannot be mapped to its recorded node identities. This exclusion is separate from indexed invalidity and remains unresolved. The reported evaluation therefore uses a provisional cohort of 977 executions, comprising 902 failures and 75 successes.

The evaluation preserves the supplied violation_type and label_source rather than deriving new diagnoses from the traces. The six categories and their supports are listed in the XRPL category table. Unlike the overlapping PBFT effects and RedisRaft diagnoses, these supplied categories partition the included XRPL failures. Their provenance includes isolated configurations, mutation presence, and recorded violation pools. They are therefore evaluated as supplied categories, not as independently verified root causes. The category rare_or_unknown is a recorded category with five included cases, not missing label status.

The analysis uses Proposal and Validation messages from the network traces. Local ledger events are not included in the XRPL predicate vocabulary. Consequently, XRPL contributes to protocol adaptation, network-based category grouping, and the observation-context ablation, but is excluded from the local-event evaluation in RQ3. No PRED baseline is evaluated for this dataset.

### XRPL supplied categories in the included cohort

| Category | Support |
| --- | --- |
| byzzfuzz_4424 | 197 |
| close_time_zero | 199 |
| flip_flags | 188 |
| insufficient_unl_overlap | 311 |
| random_ledger_hash | 2 |
| rare_or_unknown | 5 |


## XRPL Trace Adaptation and Evaluation

> Placement: Within the protocol-instantiation methodology, Section 5.1.

The XRPL reader constructs a separate history for each destination and iteration from action CSV records. Each record identifies the transport forwarder, destination, timestamp, forwarding action, copy count, and original and possibly mutated packet bytes. Decoding converts these bytes into typed message fields by reading the network frame, the protobuf message body, and, for Validation messages, the inner XRPL serialized object. Post-mutation bytes are used whenever supplied. An invalid mutated payload is reported explicitly rather than replaced with its original version.

Positive-copy forwarding records enter the history in CSV order. Dropped records are retained in audit accounting but do not enter the forwarded history. Copy counts and timestamps remain available as evidence, without treating duplicate copies as independent author support. The history represents interceptor order. Neither timestamps nor timestamps plus configured delays establish receiver-processing order, so they are not used to reorder these observations. Predicates compare an earlier message with a later message within one destination and iteration, without requiring adjacency or a common consensus round.

Public-key mappings are reconstructed from each iteration's node information. The decoded message author is kept separate from the transport forwarder and destination. Distinct-author support is accumulated for matching message bodies, so relays do not introduce additional authors. Missing fields remain unavailable. Messages with matching available identity values and the same missing-field pattern can share support, but a comparison requiring an unavailable field remains unobserved. Decoding an author does not verify a signature or establish receiver acceptance.

Author eligibility follows the destination's recorded Unique Node List (UNL). Self-authored messages are eligible when self is included. Startup evidence establishes that an empty UNL configuration in these recordings corresponds to all seven nodes being trusted, including self. The other recorded topology uses the overlapping groups {0,1,2,3,4} and {2,3,4,5,6}. All destinations remain eligible observers, including nodes designated Byzantine in the configuration. The inner predicate threshold requires one to four distinct eligible authors supporting the earlier message. The outer threshold counts nodes satisfying the complete pattern within at least one recorded observer group. The five-node groups permit observer thresholds greater than zero through four, and the seven-node group permits thresholds greater than zero through six.

The main evaluation uses the any-observer rule shared with PBFT and RedisRaft. For a topology-supported variant, an execution enters the observation context when at least one node observes the base predicate. Truth still requires the specified number of nodes satisfying the pattern in an eligible group. An observed execution that does not meet that truth threshold is false. A base predicate observed by no node, or a threshold unsupported by the recorded topology, remains unobserved. This distinction is retained in the counts used for ranking.

The grammar permits up to three field comparisons and excludes comparisons involving consensus_hash before selection. This follows the upstream implementation, whose code comments describe these predicates as producing less useful fault-localization results [X1]. This is a retained vocabulary restriction, rather than a finding established by the present evaluation. The field remains part of message identity when available. The resulting grammar produces 3,136 base predicates and 21,952 observer-threshold variants. Scenario names, configured mutations, Byzantine designations, fitness values, and specification verdict details are excluded from predicate features. Only binary execution outcomes enter ranking. The existing Increase, Importance, and greedy failure-assignment procedure is retained. Replayed saved states, ordinary-set selection, and literal witnesses verify the reported results.

The category scores use the measures defined in Section 5.4. All 902 included failures have known status for each supplied category. Each group's best label maximizes its exact F1, and each category's representative group maximizes exact F1 with ties resolved by the earliest selection round. Displayed precision, recall, F1, and F0.5 are percentages rounded to two decimals. Successful matches are reported separately from assigned failures and do not enter category precision.

## XRPL: Adapting New Network Recordings

> Placement: After the RedisRaft subsection in Section 6.1.

The new XRPL recordings provide an additional test of the separation between protocol-specific observations and the statistical analysis. The implementation registers a separate xrpl_new adapter while preserving the existing XRPL implementation. Its principal requirements are packet decoding, dynamic author identification, recipient-directed histories, and trust-dependent aggregation. In particular, a transport forwarder cannot substitute for the author of a relayed message, and an observer threshold must be interpreted against the topology recorded for that execution.

These definitions allow the new recordings to use the existing predicate-ranking and greedy-assignment semantics. The main network-only configuration selects 13 predicates and assigns all 902 included failures. This demonstrates that the recordings can be processed under explicit identity, ordering, availability, and trust rules. It does not establish that the resulting groups correspond to distinct defects. XRPL was already the protocol supported by the original method, so this contribution is a new recording adapter and an explicit treatment of its observation semantics, rather than a claim to introduce a new consensus family.

## XRPL: Network-Based Grouping of Supplied Categories

> Placement: After the RedisRaft results in Section 6.2. This is the ISOLATION-only XRPL evaluation.

ISOLATION evaluates the 977 included executions and assigns all 902 failures to 13 groups, leaving no failures unassigned. The first five groups contain 345, 182, 87, 42, and 27 executions. The main summary table follows the PBFT presentation by showing the first five selected predicates with their highest-F1 category. The appendix reports all 13 predicates, selection scores, and all 78 group/category score combinations. Across the selected predicates, 27 of the 75 successful executions match at least one pattern. These results evaluate ISOLATION alone and do not extend the comparison with PRED to XRPL.

Predicate X-I1: A proposal followed by a related validation. The first predicate relates a Proposal to a later Validation with equal close and signing times, equality between the proposal's previous-ledger hash and the validation's ledger hash, and inclusion of the earlier author set in the later author set. It requires at least two authors for the earlier body and at least two observers within an eligible group. Its 345 assigned failures include 144 of the 188 flip_flags cases, giving 41.74% precision, 76.60% recall, and F1 of 54.03%. The group also includes 119 insufficient_unl_overlap, 42 close_time_zero, 38 byzzfuzz_4424, and both random_ledger_hash cases. The predicate therefore captures a broad association with failure rather than isolating the flag-mutation category. It does not compare flags, and the cross-message relationships can occur during ordinary ledger communication. Zero successful matches in this cohort does not make the pattern a sufficient failure condition.

Predicate X-I2: Different validation ledgers with equal signing time. The second predicate compares Validation messages with different ledger hashes and ledger sequences but equal signing times, requiring four authors for the earlier body and at least one observer. It assigns 182 failures, including 85 of the 199 close_time_zero cases, yielding 46.70% precision, 42.71% recall, and F1 of 44.62%. The group is mixed, and the selected predicate neither contains a Proposal nor directly checks that its close time is zero. It provides a possible timing-and-ledger effect hint associated with the supplied category, rather than direct evidence of the mutation or its causal consequences.

Predicate X-I3: A lower validation sequence later in the history. The third predicate requires equal flags and signing times while the earlier Validation has a greater ledger sequence than the later Validation. It requires two authors for the earlier body and at least one observer. Of its 87 assigned failures, 75 belong to insufficient_unl_overlap, giving 86.21% precision, 24.12% recall, F1 of 37.69%, and F0.5 of 56.90%. This is a comparatively concentrated but incomplete group. Since the order is the interceptor's recorded order, the comparison does not demonstrate that a receiver processed ledgers backwards or reverted its local ledger.

Later groups and category coverage. X-I4 and X-I5 add smaller groups associated with flip_flags and byzzfuzz_4424. X-I6 is the highest-F1 group for byzzfuzz_4424: it compares proposals with different previous-ledger hashes and an increasing proposal sequence, with an earlier author set contained in the later set. It assigns 79 failures, including 60 of the 197 category positives, giving 75.95% precision, 30.46% recall, and F1 of 43.48%. The comparison describes changes across the history and does not require the messages to belong to the same round. It should therefore be investigated as a diagnostic pattern rather than treated as proof of equivocation.

The two smallest categories illustrate the limitations of aggregate coverage. Both random_ledger_hash cases occur in X-I1, but its 343 other failures reduce category precision to 0.58% and F1 to 1.15%. For rare_or_unknown, the best group is X-I12, containing one of five positives among two assigned failures, with F1 of 28.57%. These supports are too small to support strong conclusions about general discrimination. The category-best table reports every category rather than selecting only those with favourable scores.

Overall, the network predicates provide partial separation of the supplied categories. Complete assignment of failures does not imply complete diagnosis: several categories are distributed across groups, and some groups mix several categories. Interpretation is additionally limited by the supplied configuration- and mutation-based label provenance. The evaluation supports descriptive comparisons within this cohort, without establishing root causes, receiver acceptance, or performance on unseen executions.

### XRPL ISOLATION: best labels for the first five selected predicates (percent)

| ID | Predicate | Assigned | Best label | Prec. | Recall | F1 | F0.5 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| X-I1 | "Predicate(at least 2 Proposal -> Validation where peers issubset peers, close_time eq signing_time, previous_ledger eq ledger_hash)" > 1 | 345 | flip_flags | 41.74 | 76.60 | 54.03 | 45.92 |
| X-I2 | "Predicate(at least 4 Validation -> Validation where ledger_hash ne ledger_hash, ledger_sequence ne ledger_sequence, signing_time eq signing_time)" > 0 | 182 | close_time_zero | 46.70 | 42.71 | 44.62 | 45.85 |
| X-I3 | "Predicate(at least 2 Validation -> Validation where flags eq flags, ledger_sequence gt ledger_sequence, signing_time eq signing_time)" > 0 | 87 | insufficient_unl_overlap | 86.21 | 24.12 | 37.69 | 56.90 |
| X-I4 | "Predicate(at least 2 Validation -> Validation where flags ne flags, ledger_sequence gt ledger_sequence, signing_time ne signing_time)" > 0 | 42 | flip_flags | 57.14 | 12.77 | 20.87 | 33.71 |
| X-I5 | "Predicate(at least 1 Validation -> Validation where peers eq peers, ledger_hash eq ledger_hash, signing_time ne signing_time)" > 0 | 27 | byzzfuzz_4424 | 66.67 | 9.14 | 16.07 | 29.51 |


### XRPL ISOLATION: best groups by exact F1 (scores in percent)

| Category | Support | Group | TP/Assigned | Prec. | Recall | F1 | F0.5 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| byzzfuzz_4424 | 197 | X-I6 | 60/79 | 75.95 | 30.46 | 43.48 | 58.48 |
| close_time_zero | 199 | X-I2 | 85/182 | 46.70 | 42.71 | 44.62 | 45.85 |
| flip_flags | 188 | X-I1 | 144/345 | 41.74 | 76.60 | 54.03 | 45.92 |
| insufficient_unl_overlap | 311 | X-I3 | 75/87 | 86.21 | 24.12 | 37.69 | 56.90 |
| random_ledger_hash | 2 | X-I1 | 2/345 | 0.58 | 100.00 | 1.15 | 0.72 |
| rare_or_unknown | 5 | X-I12 | 1/2 | 50.00 | 20.00 | 28.57 | 38.46 |


## XRPL: Sensitivity to Observation Context

> Placement: The first paragraph defines the RQ4 method; the remaining paragraphs and comparison table report its XRPL results.

The observation-context ablation compares the any-observer rule used in the main evaluation with a stricter threshold-observer rule. Under the stricter rule, the required number of nodes within an eligible group must observe the base predicate before the execution enters the variant's context. Under either rule, exactly the same threshold is applied to true observations. The 977-case cohort, exclusions, author eligibility, trust groups, history order, candidate catalogue, true states, outcomes, labels, and ranking procedure remain fixed. Only the distinction between observed-false and unobserved executions changes.

The any-observer rule adds 15,288 observed execution/predicate states across 21 executions. Despite unchanged true states, the selected partition changes from 18 groups under the stricter rule to 13 under the main rule. Both assign all 902 failures. The number of unique successful executions matching a selected predicate changes from 24 to 27. The category comparison table reports each arm's best group, selected independently by exact F1.

The largest category differences concern flip_flags and insufficient_unl_overlap. Their best-group F1 values are 54.03% and 37.69% under the main rule, compared with 98.13% and 78.75% under the stricter rule. The change is not uniformly favourable to the stricter rule: byzzfuzz_4424 has F1 of 43.48% under the main rule and 37.26% under the stricter rule. A change in observed-false counts changes Increase and Importance, even though true matches stay fixed. When the first selected predicate changes, greedy removal also changes the composition of later groups.

This ablation demonstrates sensitivity to observation context in the XRPL cohort. It does not establish the stricter rule as universally preferable. The shared any-observer policy remains the main configuration for methodological consistency with PBFT and RedisRaft, and the stricter policy is reported separately. These scores are measured on the same executions used for selection and do not estimate held-out accuracy. The absence of local ledger events does not prevent this ablation, because the candidate network predicates remain fixed in both arms.

### XRPL observation-context ablation: category-best groups (percent)

| Category | Policy | Group | Prec. | Recall | F1 | F0.5 |
| --- | --- | --- | --- | --- | --- | --- |
| byzzfuzz_4424 | Any observer | X-I6 | 75.95 | 30.46 | 43.48 | 58.48 |
| byzzfuzz_4424 | Threshold observers | X-S7 | 74.24 | 24.87 | 37.26 | 53.15 |
| close_time_zero | Any observer | X-I2 | 46.70 | 42.71 | 44.62 | 45.85 |
| close_time_zero | Threshold observers | X-S2 | 66.02 | 34.17 | 45.03 | 55.65 |
| flip_flags | Any observer | X-I1 | 41.74 | 76.60 | 54.03 | 45.92 |
| flip_flags | Threshold observers | X-S1 | 98.40 | 97.87 | 98.13 | 98.29 |
| insufficient_unl_overlap | Any observer | X-I3 | 86.21 | 24.12 | 37.69 | 56.90 |
| insufficient_unl_overlap | Threshold observers | X-S13 | 100.00 | 64.95 | 78.75 | 90.26 |
| random_ledger_hash | Any observer | X-I1 | 0.58 | 100.00 | 1.15 | 0.72 |
| random_ledger_hash | Threshold observers | X-S3 | 4.44 | 100.00 | 8.51 | 5.49 |
| rare_or_unknown | Any observer | X-I12 | 50.00 | 20.00 | 28.57 | 38.46 |
| rare_or_unknown | Threshold observers | X-S17 | 33.33 | 20.00 | 25.00 | 29.41 |


## XRPL Scope and Threats to Validity

> Placement: Within Section 7, Discussion and threats to validity.

The XRPL results are provisional because one failing recording remains excluded owing to unmapped authors. This exclusion may affect the rare_or_unknown category and cannot be assumed random. The available source parts also form a subset of the supplied global index. The retained cohort is dominated by failures, with only 75 successful executions, and its categories have heterogeneous provenance and highly unequal supports. These properties limit generalisation and the interpretation of apparent category specificity.

Network records expose intercepted forwarding activity rather than confirmed receiver processing or local ledger outcomes. No local-event comparison is performed for XRPL, and no conclusion about the benefit of such events follows from its network-only results. No PRED evaluation is available for XRPL. Differences between XRPL, PBFT, and RedisRaft scores should therefore be read in the context of different datasets, labels, event vocabularies, and predicate-complexity bounds, rather than as a controlled ranking of protocol difficulty.

## Appendix: complete XRPL main results

These tables report every selected predicate and every category score, including zero scores. L and R denote earlier and later interceptor observations for the same destination and iteration. The peers field contains distinct eligible decoded authors, not transport forwarders. The inner threshold counts authors supporting the earlier body; observers > t requires at least t+1 nodes within one eligible group. Assigned counts newly grouped failures; All F counts all failure matches; S counts successful matches; FF and SF are observed-false counts at selection. Successful matches can overlap across rows. Increase and Importance are selection-time scores, after earlier failure assignments have been removed. All category statuses are known. Precision, recall, F1 and F0.5 are percentages. Category precision is not standalone failure-detector precision.

### X-I selection-time counts and ranking scores

| ID | Assigned | All F | S | FF | SF | Increase | Importance |
| --- | --- | --- | --- | --- | --- | --- | --- |
| X-I1 | 345 | 345 | 0 | 557 | 75 | 0.076765609 | 0.140933068 |
| X-I2 | 182 | 288 | 0 | 375 | 75 | 0.118670886 | 0.207434269 |
| X-I3 | 87 | 283 | 0 | 288 | 75 | 0.166666667 | 0.272957458 |
| X-I4 | 42 | 314 | 0 | 246 | 75 | 0.206611570 | 0.314707644 |
| X-I5 | 27 | 97 | 0 | 219 | 75 | 0.233644860 | 0.336112447 |
| X-I6 | 79 | 272 | 2 | 140 | 73 | 0.230410683 | 0.358845478 |
| X-I7 | 60 | 381 | 3 | 80 | 72 | 0.301218162 | 0.441813552 |
| X-I8 | 47 | 690 | 6 | 33 | 69 | 0.370663421 | 0.521375013 |
| X-I9 | 13 | 293 | 5 | 20 | 70 | 0.416666667 | 0.531464314 |
| X-I10 | 10 | 457 | 8 | 10 | 67 | 0.345029240 | 0.476265876 |
| X-I11 | 6 | 153 | 7 | 2 | 36 | 0.304675716 | 0.437897830 |
| X-I12 | 2 | 496 | 3 | 2 | 72 | 0.349367089 | 0.411326379 |
| X-I13 | 2 | 752 | 19 | 0 | 56 | 0.069264069 | 0.129554656 |

### X-I best labels (1-4), percent

| ID | Predicate | Assigned | Best label | Prec. | Recall | F1 | F0.5 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| X-I1 | "Predicate(at least 2 Proposal -> Validation where peers issubset peers, close_time eq signing_time, previous_ledger eq ledger_hash)" > 1 | 345 | flip_flags | 41.74 | 76.60 | 54.03 | 45.92 |
| X-I2 | "Predicate(at least 4 Validation -> Validation where ledger_hash ne ledger_hash, ledger_sequence ne ledger_sequence, signing_time eq signing_time)" > 0 | 182 | close_time_zero | 46.70 | 42.71 | 44.62 | 45.85 |
| X-I3 | "Predicate(at least 2 Validation -> Validation where flags eq flags, ledger_sequence gt ledger_sequence, signing_time eq signing_time)" > 0 | 87 | insufficient_unl_overlap | 86.21 | 24.12 | 37.69 | 56.90 |
| X-I4 | "Predicate(at least 2 Validation -> Validation where flags ne flags, ledger_sequence gt ledger_sequence, signing_time ne signing_time)" > 0 | 42 | flip_flags | 57.14 | 12.77 | 20.87 | 33.71 |

### X-I complete category scores (1-4), percent

| ID | Predicate | Assigned | Category | TP | Prec. | Recall | F1 | F0.5 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| X-I1 | "Predicate(at least 2 Proposal -> Validation where peers issubset peers, close_time eq signing_time, previous_ledger eq ledger_hash)" > 1 | 345 | byzzfuzz_4424 | 38 | 11.01 | 19.29 | 14.02 | 12.05 |
|  |  |  | close_time_zero | 42 | 12.17 | 21.11 | 15.44 | 13.30 |
|  |  |  | flip_flags | 144 | 41.74 | 76.60 | 54.03 | 45.92 |
|  |  |  | insufficient_unl_overlap | 119 | 34.49 | 38.26 | 36.28 | 35.19 |
|  |  |  | random_ledger_hash | 2 | 0.58 | 100.00 | 1.15 | 0.72 |
|  |  |  | rare_or_unknown | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| X-I2 | "Predicate(at least 4 Validation -> Validation where ledger_hash ne ledger_hash, ledger_sequence ne ledger_sequence, signing_time eq signing_time)" > 0 | 182 | byzzfuzz_4424 | 29 | 15.93 | 14.72 | 15.30 | 15.68 |
|  |  |  | close_time_zero | 85 | 46.70 | 42.71 | 44.62 | 45.85 |
|  |  |  | flip_flags | 18 | 9.89 | 9.57 | 9.73 | 9.83 |
|  |  |  | insufficient_unl_overlap | 47 | 25.82 | 15.11 | 19.07 | 22.62 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 3 | 1.65 | 60.00 | 3.21 | 2.05 |
| X-I3 | "Predicate(at least 2 Validation -> Validation where flags eq flags, ledger_sequence gt ledger_sequence, signing_time eq signing_time)" > 0 | 87 | byzzfuzz_4424 | 1 | 1.15 | 0.51 | 0.70 | 0.92 |
|  |  |  | close_time_zero | 9 | 10.34 | 4.52 | 6.29 | 8.23 |
|  |  |  | flip_flags | 2 | 2.30 | 1.06 | 1.45 | 1.87 |
|  |  |  | insufficient_unl_overlap | 75 | 86.21 | 24.12 | 37.69 | 56.90 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| X-I4 | "Predicate(at least 2 Validation -> Validation where flags ne flags, ledger_sequence gt ledger_sequence, signing_time ne signing_time)" > 0 | 42 | byzzfuzz_4424 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | close_time_zero | 13 | 30.95 | 6.53 | 10.79 | 17.71 |
|  |  |  | flip_flags | 24 | 57.14 | 12.77 | 20.87 | 33.71 |
|  |  |  | insufficient_unl_overlap | 5 | 11.90 | 1.61 | 2.83 | 5.22 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 0 | 0.00 | 0.00 | 0.00 | 0.00 |

### X-I best labels (5-8), percent

| ID | Predicate | Assigned | Best label | Prec. | Recall | F1 | F0.5 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| X-I5 | "Predicate(at least 1 Validation -> Validation where peers eq peers, ledger_hash eq ledger_hash, signing_time ne signing_time)" > 0 | 27 | byzzfuzz_4424 | 66.67 | 9.14 | 16.07 | 29.51 |
| X-I6 | "Predicate(at least 4 Proposal -> Proposal where peers issubset peers, previous_ledger ne previous_ledger, propose_seq lt propose_seq)" > 3 | 79 | byzzfuzz_4424 | 75.95 | 30.46 | 43.48 | 58.48 |
| X-I7 | "Predicate(at least 2 Validation -> Validation where ledger_hash ne ledger_hash, ledger_sequence eq ledger_sequence, signing_time eq signing_time)" > 1 | 60 | insufficient_unl_overlap | 61.67 | 11.90 | 19.95 | 33.58 |
| X-I8 | "Predicate(at least 1 Validation -> Validation where ledger_hash ne ledger_hash, ledger_sequence ne ledger_sequence, signing_time eq signing_time)" > 0 | 47 | close_time_zero | 59.57 | 14.07 | 22.76 | 36.18 |

### X-I complete category scores (5-8), percent

| ID | Predicate | Assigned | Category | TP | Prec. | Recall | F1 | F0.5 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| X-I5 | "Predicate(at least 1 Validation -> Validation where peers eq peers, ledger_hash eq ledger_hash, signing_time ne signing_time)" > 0 | 27 | byzzfuzz_4424 | 18 | 66.67 | 9.14 | 16.07 | 29.51 |
|  |  |  | close_time_zero | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | flip_flags | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | insufficient_unl_overlap | 9 | 33.33 | 2.89 | 5.33 | 10.74 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| X-I6 | "Predicate(at least 4 Proposal -> Proposal where peers issubset peers, previous_ledger ne previous_ledger, propose_seq lt propose_seq)" > 3 | 79 | byzzfuzz_4424 | 60 | 75.95 | 30.46 | 43.48 | 58.48 |
|  |  |  | close_time_zero | 19 | 24.05 | 9.55 | 13.67 | 18.45 |
|  |  |  | flip_flags | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | insufficient_unl_overlap | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| X-I7 | "Predicate(at least 2 Validation -> Validation where ledger_hash ne ledger_hash, ledger_sequence eq ledger_sequence, signing_time eq signing_time)" > 1 | 60 | byzzfuzz_4424 | 20 | 33.33 | 10.15 | 15.56 | 22.88 |
|  |  |  | close_time_zero | 3 | 5.00 | 1.51 | 2.32 | 3.42 |
|  |  |  | flip_flags | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | insufficient_unl_overlap | 37 | 61.67 | 11.90 | 19.95 | 33.58 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| X-I8 | "Predicate(at least 1 Validation -> Validation where ledger_hash ne ledger_hash, ledger_sequence ne ledger_sequence, signing_time eq signing_time)" > 0 | 47 | byzzfuzz_4424 | 3 | 6.38 | 1.52 | 2.46 | 3.90 |
|  |  |  | close_time_zero | 28 | 59.57 | 14.07 | 22.76 | 36.18 |
|  |  |  | flip_flags | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | insufficient_unl_overlap | 15 | 31.91 | 4.82 | 8.38 | 15.03 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 1 | 2.13 | 20.00 | 3.85 | 2.59 |

### X-I best labels (9-12), percent

| ID | Predicate | Assigned | Best label | Prec. | Recall | F1 | F0.5 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| X-I9 | "Predicate(at least 4 Proposal -> Validation where close_time eq signing_time, previous_ledger eq ledger_hash)" > 4 | 13 | byzzfuzz_4424 | 100.00 | 6.60 | 12.38 | 26.10 |
| X-I10 | "Predicate(at least 4 Proposal -> Proposal where peers issuperset peers, close_time ne close_time, previous_ledger eq previous_ledger)" > 0 | 10 | byzzfuzz_4424 | 80.00 | 4.06 | 7.73 | 16.88 |
| X-I11 | "Predicate(at least 1 Validation -> Validation where ledger_hash eq ledger_hash, ledger_sequence ne ledger_sequence, signing_time ne signing_time)" > 6 | 6 | byzzfuzz_4424 | 100.00 | 3.05 | 5.91 | 13.57 |
| X-I12 | "Predicate(at least 2 Proposal -> Validation where peers issuperset peers, close_time eq signing_time, previous_ledger eq ledger_hash)" > 0 | 2 | rare_or_unknown | 50.00 | 20.00 | 28.57 | 38.46 |

### X-I complete category scores (9-12), percent

| ID | Predicate | Assigned | Category | TP | Prec. | Recall | F1 | F0.5 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| X-I9 | "Predicate(at least 4 Proposal -> Validation where close_time eq signing_time, previous_ledger eq ledger_hash)" > 4 | 13 | byzzfuzz_4424 | 13 | 100.00 | 6.60 | 12.38 | 26.10 |
|  |  |  | close_time_zero | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | flip_flags | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | insufficient_unl_overlap | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| X-I10 | "Predicate(at least 4 Proposal -> Proposal where peers issuperset peers, close_time ne close_time, previous_ledger eq previous_ledger)" > 0 | 10 | byzzfuzz_4424 | 8 | 80.00 | 4.06 | 7.73 | 16.88 |
|  |  |  | close_time_zero | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | flip_flags | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | insufficient_unl_overlap | 2 | 20.00 | 0.64 | 1.25 | 2.85 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| X-I11 | "Predicate(at least 1 Validation -> Validation where ledger_hash eq ledger_hash, ledger_sequence ne ledger_sequence, signing_time ne signing_time)" > 6 | 6 | byzzfuzz_4424 | 6 | 100.00 | 3.05 | 5.91 | 13.57 |
|  |  |  | close_time_zero | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | flip_flags | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | insufficient_unl_overlap | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| X-I12 | "Predicate(at least 2 Proposal -> Validation where peers issuperset peers, close_time eq signing_time, previous_ledger eq ledger_hash)" > 0 | 2 | byzzfuzz_4424 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | close_time_zero | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | flip_flags | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | insufficient_unl_overlap | 1 | 50.00 | 0.32 | 0.64 | 1.57 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 1 | 50.00 | 20.00 | 28.57 | 38.46 |

### X-I best labels (13-13), percent

| ID | Predicate | Assigned | Best label | Prec. | Recall | F1 | F0.5 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| X-I13 | "Predicate(at least 1 Proposal -> Proposal where peers isdisjoint peers, close_time eq close_time, transaction_hash eq transaction_hash)" > 1 | 2 | byzzfuzz_4424 | 50.00 | 0.51 | 1.01 | 2.44 |

### X-I complete category scores (13-13), percent

| ID | Predicate | Assigned | Category | TP | Prec. | Recall | F1 | F0.5 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| X-I13 | "Predicate(at least 1 Proposal -> Proposal where peers isdisjoint peers, close_time eq close_time, transaction_hash eq transaction_hash)" > 1 | 2 | byzzfuzz_4424 | 1 | 50.00 | 0.51 | 1.01 | 2.44 |
|  |  |  | close_time_zero | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | flip_flags | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | insufficient_unl_overlap | 1 | 50.00 | 0.32 | 0.64 | 1.57 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 0 | 0.00 | 0.00 | 0.00 | 0.00 |


### XRPL included failure-label provenance

| Category | Supplied label_source | Count |
| --- | --- | --- |
| byzzfuzz_4424 | ga_recorded_violation_pool_merge | 184 |
| byzzfuzz_4424 | isolated_configuration | 13 |
| close_time_zero | ga_recorded_violation_pool_merge | 164 |
| close_time_zero | isolated_configuration | 35 |
| flip_flags | mutation_presence_no_rand_hash | 188 |
| insufficient_unl_overlap | ga_recorded_violation_unclassified | 309 |
| insufficient_unl_overlap | isolated_configuration | 2 |
| random_ledger_hash | isolated_configuration | 2 |
| rare_or_unknown | ga_recorded_violation_backup_merge | 5 |


## Appendix: complete XRPL observation-context ablation results

X-S identifies the independently selected threshold-observer arm. X-I identifies the any-observer main arm reported above. The same numerical rank across arms does not imply the same predicate or membership.

These tables report every selected predicate and every category score, including zero scores. L and R denote earlier and later interceptor observations for the same destination and iteration. The peers field contains distinct eligible decoded authors, not transport forwarders. The inner threshold counts authors supporting the earlier body; observers > t requires at least t+1 nodes within one eligible group. Assigned counts newly grouped failures; All F counts all failure matches; S counts successful matches; FF and SF are observed-false counts at selection. Successful matches can overlap across rows. Increase and Importance are selection-time scores, after earlier failure assignments have been removed. All category statuses are known. Precision, recall, F1 and F0.5 are percentages. Category precision is not standalone failure-detector precision.

### X-S selection-time counts and ranking scores

| ID | Assigned | All F | S | FF | SF | Increase | Importance |
| --- | --- | --- | --- | --- | --- | --- | --- |
| X-S1 | 187 | 187 | 0 | 698 | 75 | 0.078125000 | 0.141835946 |
| X-S2 | 103 | 140 | 0 | 595 | 75 | 0.097024580 | 0.170579799 |
| X-S3 | 45 | 172 | 0 | 256 | 43 | 0.125000000 | 0.206490869 |
| X-S4 | 24 | 102 | 0 | 232 | 43 | 0.143812709 | 0.223500321 |
| X-S5 | 17 | 49 | 0 | 215 | 43 | 0.156363636 | 0.232073696 |
| X-S6 | 15 | 117 | 0 | 200 | 43 | 0.166666667 | 0.240570136 |
| X-S7 | 66 | 223 | 2 | 134 | 41 | 0.147542968 | 0.241949055 |
| X-S8 | 44 | 220 | 2 | 90 | 41 | 0.199459592 | 0.301886434 |
| X-S9 | 26 | 152 | 2 | 64 | 41 | 0.251879699 | 0.344242261 |
| X-S10 | 28 | 410 | 5 | 36 | 38 | 0.250354007 | 0.346438883 |
| X-S11 | 9 | 51 | 1 | 27 | 42 | 0.444303797 | 0.407095290 |
| X-S12 | 11 | 144 | 6 | 16 | 37 | 0.261344538 | 0.319756202 |
| X-S13 | 202 | 283 | 0 | 125 | 75 | 0.186567164 | 0.310041765 |
| X-S14 | 38 | 345 | 0 | 87 | 75 | 0.375000000 | 0.500750287 |
| X-S15 | 73 | 621 | 6 | 14 | 69 | 0.387013596 | 0.551757426 |
| X-S16 | 9 | 382 | 6 | 5 | 69 | 0.442696629 | 0.578039694 |
| X-S17 | 3 | 393 | 6 | 2 | 69 | 0.270833333 | 0.387801230 |
| X-S18 | 2 | 103 | 10 | 0 | 33 | 0.122222222 | 0.217821782 |

### X-S best labels (1-4), percent

| ID | Predicate | Assigned | Best label | Prec. | Recall | F1 | F0.5 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| X-S1 | "Predicate(at least 4 Validation -> Validation where flags ne flags, ledger_hash ne ledger_hash, ledger_sequence gt ledger_sequence)" > 4 | 187 | flip_flags | 98.40 | 97.87 | 98.13 | 98.29 |
| X-S2 | "Predicate(at least 4 Validation -> Validation where ledger_hash ne ledger_hash, ledger_sequence ne ledger_sequence, signing_time eq signing_time)" > 4 | 103 | close_time_zero | 66.02 | 34.17 | 45.03 | 55.65 |
| X-S3 | "Predicate(at least 2 Proposal -> Validation where peers issubset peers, close_time eq signing_time)" > 5 | 45 | close_time_zero | 53.33 | 12.06 | 19.67 | 31.66 |
| X-S4 | "Predicate(at least 4 Proposal -> Validation where peers isdisjoint peers, close_time eq signing_time, previous_ledger eq ledger_hash)" > 6 | 24 | byzzfuzz_4424 | 79.17 | 9.64 | 17.19 | 32.42 |

### X-S complete category scores (1-4), percent

| ID | Predicate | Assigned | Category | TP | Prec. | Recall | F1 | F0.5 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| X-S1 | "Predicate(at least 4 Validation -> Validation where flags ne flags, ledger_hash ne ledger_hash, ledger_sequence gt ledger_sequence)" > 4 | 187 | byzzfuzz_4424 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | close_time_zero | 3 | 1.60 | 1.51 | 1.55 | 1.58 |
|  |  |  | flip_flags | 184 | 98.40 | 97.87 | 98.13 | 98.29 |
|  |  |  | insufficient_unl_overlap | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| X-S2 | "Predicate(at least 4 Validation -> Validation where ledger_hash ne ledger_hash, ledger_sequence ne ledger_sequence, signing_time eq signing_time)" > 4 | 103 | byzzfuzz_4424 | 33 | 32.04 | 16.75 | 22.00 | 27.09 |
|  |  |  | close_time_zero | 68 | 66.02 | 34.17 | 45.03 | 55.65 |
|  |  |  | flip_flags | 1 | 0.97 | 0.53 | 0.69 | 0.83 |
|  |  |  | insufficient_unl_overlap | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 1 | 0.97 | 20.00 | 1.85 | 1.20 |
| X-S3 | "Predicate(at least 2 Proposal -> Validation where peers issubset peers, close_time eq signing_time)" > 5 | 45 | byzzfuzz_4424 | 17 | 37.78 | 8.63 | 14.05 | 22.55 |
|  |  |  | close_time_zero | 24 | 53.33 | 12.06 | 19.67 | 31.66 |
|  |  |  | flip_flags | 2 | 4.44 | 1.06 | 1.72 | 2.72 |
|  |  |  | insufficient_unl_overlap | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | random_ledger_hash | 2 | 4.44 | 100.00 | 8.51 | 5.49 |
|  |  |  | rare_or_unknown | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| X-S4 | "Predicate(at least 4 Proposal -> Validation where peers isdisjoint peers, close_time eq signing_time, previous_ledger eq ledger_hash)" > 6 | 24 | byzzfuzz_4424 | 19 | 79.17 | 9.64 | 17.19 | 32.42 |
|  |  |  | close_time_zero | 5 | 20.83 | 2.51 | 4.48 | 8.47 |
|  |  |  | flip_flags | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | insufficient_unl_overlap | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 0 | 0.00 | 0.00 | 0.00 | 0.00 |

### X-S best labels (5-8), percent

| ID | Predicate | Assigned | Best label | Prec. | Recall | F1 | F0.5 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| X-S5 | "Predicate(at least 1 Validation -> Validation where peers eq peers, ledger_hash eq ledger_hash, signing_time ne signing_time)" > 5 | 17 | byzzfuzz_4424 | 100.00 | 8.63 | 15.89 | 32.08 |
| X-S6 | "Predicate(at least 2 Validation -> Validation where flags ne flags, ledger_hash ne ledger_hash, signing_time eq signing_time)" > 5 | 15 | close_time_zero | 93.33 | 7.04 | 13.08 | 27.03 |
| X-S7 | "Predicate(at least 4 Proposal -> Proposal where peers issubset peers, previous_ledger ne previous_ledger, propose_seq lt propose_seq)" > 5 | 66 | byzzfuzz_4424 | 74.24 | 24.87 | 37.26 | 53.15 |
| X-S8 | "Predicate(at least 3 Validation -> Validation where flags eq flags, ledger_hash ne ledger_hash, signing_time eq signing_time)" > 6 | 44 | close_time_zero | 50.00 | 11.06 | 18.11 | 29.33 |

### X-S complete category scores (5-8), percent

| ID | Predicate | Assigned | Category | TP | Prec. | Recall | F1 | F0.5 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| X-S5 | "Predicate(at least 1 Validation -> Validation where peers eq peers, ledger_hash eq ledger_hash, signing_time ne signing_time)" > 5 | 17 | byzzfuzz_4424 | 17 | 100.00 | 8.63 | 15.89 | 32.08 |
|  |  |  | close_time_zero | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | flip_flags | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | insufficient_unl_overlap | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| X-S6 | "Predicate(at least 2 Validation -> Validation where flags ne flags, ledger_hash ne ledger_hash, signing_time eq signing_time)" > 5 | 15 | byzzfuzz_4424 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | close_time_zero | 14 | 93.33 | 7.04 | 13.08 | 27.03 |
|  |  |  | flip_flags | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | insufficient_unl_overlap | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 1 | 6.67 | 20.00 | 10.00 | 7.69 |
| X-S7 | "Predicate(at least 4 Proposal -> Proposal where peers issubset peers, previous_ledger ne previous_ledger, propose_seq lt propose_seq)" > 5 | 66 | byzzfuzz_4424 | 49 | 74.24 | 24.87 | 37.26 | 53.15 |
|  |  |  | close_time_zero | 17 | 25.76 | 8.54 | 12.83 | 18.36 |
|  |  |  | flip_flags | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | insufficient_unl_overlap | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| X-S8 | "Predicate(at least 3 Validation -> Validation where flags eq flags, ledger_hash ne ledger_hash, signing_time eq signing_time)" > 6 | 44 | byzzfuzz_4424 | 21 | 47.73 | 10.66 | 17.43 | 28.15 |
|  |  |  | close_time_zero | 22 | 50.00 | 11.06 | 18.11 | 29.33 |
|  |  |  | flip_flags | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | insufficient_unl_overlap | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 1 | 2.27 | 20.00 | 4.08 | 2.76 |

### X-S best labels (9-12), percent

| ID | Predicate | Assigned | Best label | Prec. | Recall | F1 | F0.5 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| X-S9 | "Predicate(at least 4 Proposal -> Proposal where peers isdisjoint peers, close_time eq close_time, propose_seq lt propose_seq)" > 6 | 26 | close_time_zero | 84.62 | 11.06 | 19.56 | 36.30 |
| X-S10 | "Predicate(at least 1 Validation -> Validation where ledger_hash ne ledger_hash, ledger_sequence lt ledger_sequence, signing_time eq signing_time)" > 5 | 28 | close_time_zero | 85.71 | 12.06 | 21.15 | 38.59 |
| X-S11 | "Predicate(at least 3 Validation -> Validation where ledger_hash eq ledger_hash, ledger_sequence lt ledger_sequence, signing_time ne signing_time)" > 6 | 9 | byzzfuzz_4424 | 100.00 | 4.57 | 8.74 | 19.31 |
| X-S12 | "Predicate(at least 1 Validation -> Validation where ledger_hash eq ledger_hash, ledger_sequence lt ledger_sequence, signing_time ne signing_time)" > 6 | 11 | byzzfuzz_4424 | 100.00 | 5.58 | 10.58 | 22.82 |

### X-S complete category scores (9-12), percent

| ID | Predicate | Assigned | Category | TP | Prec. | Recall | F1 | F0.5 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| X-S9 | "Predicate(at least 4 Proposal -> Proposal where peers isdisjoint peers, close_time eq close_time, propose_seq lt propose_seq)" > 6 | 26 | byzzfuzz_4424 | 4 | 15.38 | 2.03 | 3.59 | 6.64 |
|  |  |  | close_time_zero | 22 | 84.62 | 11.06 | 19.56 | 36.30 |
|  |  |  | flip_flags | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | insufficient_unl_overlap | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| X-S10 | "Predicate(at least 1 Validation -> Validation where ledger_hash ne ledger_hash, ledger_sequence lt ledger_sequence, signing_time eq signing_time)" > 5 | 28 | byzzfuzz_4424 | 2 | 7.14 | 1.02 | 1.78 | 3.24 |
|  |  |  | close_time_zero | 24 | 85.71 | 12.06 | 21.15 | 38.59 |
|  |  |  | flip_flags | 1 | 3.57 | 0.53 | 0.93 | 1.67 |
|  |  |  | insufficient_unl_overlap | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 1 | 3.57 | 20.00 | 6.06 | 4.27 |
| X-S11 | "Predicate(at least 3 Validation -> Validation where ledger_hash eq ledger_hash, ledger_sequence lt ledger_sequence, signing_time ne signing_time)" > 6 | 9 | byzzfuzz_4424 | 9 | 100.00 | 4.57 | 8.74 | 19.31 |
|  |  |  | close_time_zero | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | flip_flags | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | insufficient_unl_overlap | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| X-S12 | "Predicate(at least 1 Validation -> Validation where ledger_hash eq ledger_hash, ledger_sequence lt ledger_sequence, signing_time ne signing_time)" > 6 | 11 | byzzfuzz_4424 | 11 | 100.00 | 5.58 | 10.58 | 22.82 |
|  |  |  | close_time_zero | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | flip_flags | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | insufficient_unl_overlap | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 0 | 0.00 | 0.00 | 0.00 | 0.00 |

### X-S best labels (13-16), percent

| ID | Predicate | Assigned | Best label | Prec. | Recall | F1 | F0.5 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| X-S13 | "Predicate(at least 2 Validation -> Validation where flags eq flags, ledger_sequence gt ledger_sequence, signing_time eq signing_time)" > 0 | 202 | insufficient_unl_overlap | 100.00 | 64.95 | 78.75 | 90.26 |
| X-S14 | "Predicate(at least 2 Proposal -> Validation where peers issubset peers, close_time eq signing_time, previous_ledger eq ledger_hash)" > 1 | 38 | insufficient_unl_overlap | 94.74 | 11.58 | 20.63 | 38.88 |
| X-S15 | "Predicate(at least 3 Validation -> Validation where peers isdisjoint peers, ledger_hash ne ledger_hash, ledger_sequence eq ledger_sequence)" > 0 | 73 | insufficient_unl_overlap | 100.00 | 23.47 | 38.02 | 60.53 |
| X-S16 | "Predicate(at least 4 Proposal -> Proposal where peers issuperset peers, close_time ne close_time, previous_ledger eq previous_ledger)" > 2 | 9 | byzzfuzz_4424 | 100.00 | 4.57 | 8.74 | 19.31 |

### X-S complete category scores (13-16), percent

| ID | Predicate | Assigned | Category | TP | Prec. | Recall | F1 | F0.5 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| X-S13 | "Predicate(at least 2 Validation -> Validation where flags eq flags, ledger_sequence gt ledger_sequence, signing_time eq signing_time)" > 0 | 202 | byzzfuzz_4424 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | close_time_zero | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | flip_flags | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | insufficient_unl_overlap | 202 | 100.00 | 64.95 | 78.75 | 90.26 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| X-S14 | "Predicate(at least 2 Proposal -> Validation where peers issubset peers, close_time eq signing_time, previous_ledger eq ledger_hash)" > 1 | 38 | byzzfuzz_4424 | 2 | 5.26 | 1.02 | 1.70 | 2.87 |
|  |  |  | close_time_zero | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | flip_flags | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | insufficient_unl_overlap | 36 | 94.74 | 11.58 | 20.63 | 38.88 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| X-S15 | "Predicate(at least 3 Validation -> Validation where peers isdisjoint peers, ledger_hash ne ledger_hash, ledger_sequence eq ledger_sequence)" > 0 | 73 | byzzfuzz_4424 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | close_time_zero | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | flip_flags | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | insufficient_unl_overlap | 73 | 100.00 | 23.47 | 38.02 | 60.53 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| X-S16 | "Predicate(at least 4 Proposal -> Proposal where peers issuperset peers, close_time ne close_time, previous_ledger eq previous_ledger)" > 2 | 9 | byzzfuzz_4424 | 9 | 100.00 | 4.57 | 8.74 | 19.31 |
|  |  |  | close_time_zero | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | flip_flags | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | insufficient_unl_overlap | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 0 | 0.00 | 0.00 | 0.00 | 0.00 |

### X-S best labels (17-18), percent

| ID | Predicate | Assigned | Best label | Prec. | Recall | F1 | F0.5 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| X-S17 | "Predicate(at least 3 Proposal -> Validation where close_time eq signing_time, previous_ledger eq ledger_hash)" > 4 | 3 | rare_or_unknown | 33.33 | 20.00 | 25.00 | 29.41 |
| X-S18 | "Predicate(at least 4 Validation -> Validation where peers eq peers, flags ne flags)" > 6 | 2 | byzzfuzz_4424 | 100.00 | 1.02 | 2.01 | 4.88 |

### X-S complete category scores (17-18), percent

| ID | Predicate | Assigned | Category | TP | Prec. | Recall | F1 | F0.5 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| X-S17 | "Predicate(at least 3 Proposal -> Validation where close_time eq signing_time, previous_ledger eq ledger_hash)" > 4 | 3 | byzzfuzz_4424 | 2 | 66.67 | 1.02 | 2.00 | 4.78 |
|  |  |  | close_time_zero | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | flip_flags | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | insufficient_unl_overlap | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 1 | 33.33 | 20.00 | 25.00 | 29.41 |
| X-S18 | "Predicate(at least 4 Validation -> Validation where peers eq peers, flags ne flags)" > 6 | 2 | byzzfuzz_4424 | 2 | 100.00 | 1.02 | 2.01 | 4.88 |
|  |  |  | close_time_zero | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | flip_flags | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | insufficient_unl_overlap | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | random_ledger_hash | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  |  | rare_or_unknown | 0 | 0.00 | 0.00 | 0.00 | 0.00 |


## Source reference for the methodology

[X1] Upstream consensus-bug-isolation implementation, commit `00544b714cc6f52eef6444604978c65002a30bdc`, [scripts/main.py, lines 232–241](https://github.com/levinwinter/consensus-bug-isolation/blob/00544b714cc6f52eef6444604978c65002a30bdc/scripts/main.py#L232-L241). The code filters consensus_hash predicates before selection and comments that they tend to produce less useful fault-localization results. This qualitative comment is not a quantitative ablation result. Replace [X1] with the corresponding bibliography citation when integrating the text.

## Editorial verification note — not thesis prose

Tables were regenerated from `results/xrpl-new-context-ablation-20261030/run/` and independently checked against saved memberships. This includes all 78 main-arm and 108 stricter-arm category/group rows, category supports, successful-match unions, and representative selection using unrounded F1. No new experiment was run. The stricter result is not substituted for the main result. Final section numbers, table references and typesetting remain to be integrated into the thesis source.
