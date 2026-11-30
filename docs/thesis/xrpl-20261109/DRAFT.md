# XRPL additions to the thesis


Draft based on the supplied 33-page PDF, reviewed 2026-11-09. Main results use any_observer_v1. X-I identifies main selections; X-S identifies stricter ablation selections. Placement and integration edits are in README.md.


## XRPL Executions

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

The XRPL reader constructs a separate history for each destination and iteration from action CSV records. Each record identifies the transport forwarder, destination, timestamp, forwarding action, copy count, and original and possibly mutated packet bytes. Decoding converts these bytes into typed message fields by reading the network frame, the protobuf message body, and, for Validation messages, the inner XRPL serialized object. Post-mutation bytes are used whenever supplied. An invalid mutated payload is reported explicitly rather than replaced with its original version.

Positive-copy forwarding records enter the history in CSV order. Dropped records are retained in audit accounting but do not enter the forwarded history. Copy counts and timestamps remain available as evidence, without treating duplicate copies as independent author support. The history represents interceptor order. Neither timestamps nor timestamps plus configured delays establish receiver-processing order, so they are not used to reorder these observations. Predicates compare an earlier message with a later message within one destination and iteration, without requiring adjacency or a common consensus round.

Public-key mappings are reconstructed from each iteration's node information. The decoded message author is kept separate from the transport forwarder and destination. Distinct-author support is accumulated for matching message bodies, so relays do not introduce additional authors. Missing fields remain unavailable. Messages with matching available identity values and the same missing-field pattern can share support, but a comparison requiring an unavailable field remains unobserved. Decoding an author does not verify a signature or establish receiver acceptance.

Author eligibility follows the destination's recorded Unique Node List (UNL). Self-authored messages are eligible when self is included. Startup evidence establishes that an empty UNL configuration in these recordings corresponds to all seven nodes being trusted, including self. The other recorded topology uses the overlapping groups {0,1,2,3,4} and {2,3,4,5,6}. All destinations remain eligible observers, including nodes designated Byzantine in the configuration. The inner predicate threshold requires one to four distinct eligible authors supporting the earlier message. The outer threshold counts nodes satisfying the complete pattern within at least one recorded observer group. The five-node groups permit observer thresholds greater than zero through four, and the seven-node group permits thresholds greater than zero through six.

The main evaluation uses the any-observer rule shared with PBFT and RedisRaft. For a topology-supported variant, an execution enters the observation context when at least one node observes the base predicate. Truth still requires the specified number of nodes satisfying the pattern in an eligible group. An observed execution that does not meet that truth threshold is false. A base predicate observed by no node, or a threshold unsupported by the recorded topology, remains unobserved. This distinction is retained in the counts used for ranking.

The grammar permits up to three field comparisons and excludes comparisons involving consensus_hash before selection. This follows the upstream implementation, whose code comments describe these predicates as producing less useful fault-localization results [X1]. This is a retained vocabulary restriction, rather than a finding established by the present evaluation. The field remains part of message identity when available. The resulting grammar produces 3,136 base predicates and 21,952 observer-threshold variants. Scenario names, configured mutations, Byzantine designations, fitness values, and specification verdict details are excluded from predicate features. Only binary execution outcomes enter ranking. The existing Increase, Importance, and greedy failure-assignment procedure is retained. Replayed saved states, ordinary-set selection, and literal witnesses verify the reported results.

The category scores use the measures defined in Section 5.4. All 902 included failures have known status for each supplied category. Each group's best label maximizes its exact F1, and each category's representative group maximizes exact F1 with ties resolved by the earliest selection round. Displayed precision, recall, F1, and F0.5 are percentages rounded to two decimals. Successful matches are reported separately from assigned failures and do not enter category precision.



## XRPL: Adapting New Network Recordings

The new XRPL recordings provide an additional test of the separation between protocol-specific observations and the statistical analysis. The implementation registers a separate xrpl_new adapter while preserving the existing XRPL implementation. Its principal requirements are packet decoding, dynamic author identification, recipient-directed histories, and trust-dependent aggregation. In particular, a transport forwarder cannot substitute for the author of a relayed message, and an observer threshold must be interpreted against the topology recorded for that execution.

These definitions allow the new recordings to use the existing predicate-ranking and greedy-assignment semantics. The main network-only configuration selects 13 predicates and assigns all 902 included failures. This demonstrates that the recordings can be processed under explicit identity, ordering, availability, and trust rules. It does not establish that the resulting groups correspond to distinct defects. XRPL was already the protocol supported by the original method, so this contribution is a new recording adapter and an explicit treatment of its observation semantics, rather than a claim to introduce a new consensus family.



## XRPL: Network-Based Grouping of Supplied Categories

ISOLATION evaluates the 977 included executions and assigns all 902 failures to 13 groups, leaving no failures unassigned. The first five groups contain 345, 182, 87, 42, and 27 executions. The main summary table follows the PBFT presentation by showing the first five selected predicates with their highest-F1 category. The appendix reports all 13 predicates, selection scores, and all 78 group/category score combinations. Across the selected predicates, 27 of the 75 successful executions match at least one pattern. These results evaluate ISOLATION alone and do not extend the comparison with PRED to XRPL.

Predicate X-I1: A proposal followed by a related validation. The first predicate relates a Proposal to a later Validation with equal close and signing times, equality between the proposal's previous-ledger hash and the validation's ledger hash, and inclusion of the earlier author set in the later author set. It requires at least two authors for the earlier body and at least two observers within an eligible group. Its 345 assigned failures include 144 of the 188 flip_flags cases, giving 41.74% precision, 76.60% recall, and F1 of 54.03%. The group also includes 119 insufficient_unl_overlap, 42 close_time_zero, 38 byzzfuzz_4424, and both random_ledger_hash cases. The predicate therefore captures a broad association with failure rather than isolating the flag-mutation category. It does not compare flags, and the cross-message relationships can occur during ordinary ledger communication. Zero successful matches in this cohort does not make the pattern a sufficient failure condition.

Predicate X-I2: Different validation ledgers with equal signing time. The second predicate compares Validation messages with different ledger hashes and ledger sequences but equal signing times, requiring four authors for the earlier body and at least one observer. It assigns 182 failures, including 85 of the 199 close_time_zero cases, yielding 46.70% precision, 42.71% recall, and F1 of 44.62%. The group is mixed, and the selected predicate neither contains a Proposal nor directly checks that its close time is zero. It provides a possible timing-and-ledger effect hint associated with the supplied category, rather than direct evidence of the mutation or its causal consequences.

Predicate X-I3: A lower validation sequence later in the history. The third predicate requires equal flags and signing times while the earlier Validation has a greater ledger sequence than the later Validation. It requires two authors for the earlier body and at least one observer. Of its 87 assigned failures, 75 belong to insufficient_unl_overlap, giving 86.21% precision, 24.12% recall, F1 of 37.69%, and F0.5 of 56.90%. This is a comparatively concentrated but incomplete group. Since the order is the interceptor's recorded order, the comparison does not demonstrate that a receiver processed ledgers backwards or reverted its local ledger.

Later groups and category coverage. X-I4 and X-I5 add smaller groups associated with flip_flags and byzzfuzz_4424. X-I6 is the highest-F1 group for byzzfuzz_4424: it compares proposals with different previous-ledger hashes and an increasing proposal sequence, with an earlier author set contained in the later set. It assigns 79 failures, including 60 of the 197 category positives, giving 75.95% precision, 30.46% recall, and F1 of 43.48%. The comparison describes changes across the history and does not require the messages to belong to the same round. It should therefore be investigated as a diagnostic pattern rather than treated as proof of equivocation.

The two smallest categories illustrate the limitations of aggregate coverage. Both random_ledger_hash cases occur in X-I1, but its 343 other failures reduce category precision to 0.58% and F1 to 1.15%. For rare_or_unknown, the best group is X-I12, containing one of five positives among two assigned failures, with F1 of 28.57%. These supports are too small to support strong conclusions about general discrimination. The category-best table reports every category rather than selecting only those with favourable scores.

Overall, the network predicates provide partial separation of the supplied categories. Complete assignment of failures does not imply complete diagnosis: several categories are distributed across groups, and some groups mix several categories. Interpretation is additionally limited by the supplied configuration- and mutation-based label provenance. The evaluation supports descriptive comparisons within this cohort, without establishing root causes, receiver acceptance, or performance on unseen executions.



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

The XRPL results are provisional because one failing recording remains excluded owing to unmapped authors. This exclusion may affect the rare_or_unknown category and cannot be assumed random. The available source parts also form a subset of the supplied global index. The retained cohort is dominated by failures, with only 75 successful executions, and its categories have heterogeneous provenance and highly unequal supports. These properties limit generalisation and the interpretation of apparent category specificity.

Network records expose intercepted forwarding activity rather than confirmed receiver processing or local ledger outcomes. No local-event comparison is performed for XRPL, and no conclusion about the benefit of such events follows from its network-only results. No PRED evaluation is available for XRPL. Differences between XRPL, PBFT, and RedisRaft scores should therefore be read in the context of different datasets, labels, event vocabularies, and predicate-complexity bounds, rather than as a controlled ranking of protocol difficulty.



## First five selected predicates

### XRPL ISOLATION: best labels for the first five selected predicates (percent)

| ID | Predicate | Assigned | Best label | Prec. | Recall | F1 | F0.5 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| X-I1 | "Predicate(at least 2 Proposal -> Validation where peers issubset peers, close_time eq signing_time, previous_ledger eq ledger_hash)" > 1 | 345 | flip_flags | 41.74 | 76.60 | 54.03 | 45.92 |
| X-I2 | "Predicate(at least 4 Validation -> Validation where ledger_hash ne ledger_hash, ledger_sequence ne ledger_sequence, signing_time eq signing_time)" > 0 | 182 | close_time_zero | 46.70 | 42.71 | 44.62 | 45.85 |
| X-I3 | "Predicate(at least 2 Validation -> Validation where flags eq flags, ledger_sequence gt ledger_sequence, signing_time eq signing_time)" > 0 | 87 | insufficient_unl_overlap | 86.21 | 24.12 | 37.69 | 56.90 |
| X-I4 | "Predicate(at least 2 Validation -> Validation where flags ne flags, ledger_sequence gt ledger_sequence, signing_time ne signing_time)" > 0 | 42 | flip_flags | 57.14 | 12.77 | 20.87 | 33.71 |
| X-I5 | "Predicate(at least 1 Validation -> Validation where peers eq peers, ledger_hash eq ledger_hash, signing_time ne signing_time)" > 0 | 27 | byzzfuzz_4424 | 66.67 | 9.14 | 16.07 | 29.51 |


## Supplied category provenance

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


Complete tables are in appendix-main.md (13 groups, 78 score rows) and appendix-strict.md (18 groups, 108 score rows).