# XRPL dataset to ISOLATION adaptation map

Date: 2026-10-21. Design only; no adapter implementation or experiment.
Evidence: eight complete executions extracted from `isolation_data.zip` part 0,
the dataset's index/documentation/helper source, and the current project code.
The archived helpers were read, not executed. Inspection artifacts are under
`data/external/xrpl-isolation-20261021/`.

## Every execution file and its role

The sampled execution has 19 files: seven root files, five iteration CSVs and
seven validator logs. The table groups the seven logs by their shared schema.

| File | Recorded information | Intended use |
|---|---|---|
| `network_input.yaml` | Node count, Byzantine-node IDs, network/UNL configuration, port settings and transaction workload. Explicit per-node UNLs occur in the insufficient-overlap sample; other samples have `unl_partition: []`. | Construct per-run topology and validate node IDs. Workload is interpretation/provenance. Byzantine designations are evaluation context, not predicate features or an automatic observer exclusion. Verify the empty-UNL default against harness behavior/logs. |
| `strategy_input.yaml` | Enabled and configured mutation rules, sequence windows, target nodes, delays, partitions, random seed and timeout configuration. | Preserve fault-injection provenance and validate interpretation of trace actions. Do not introduce mutation names, fitness or scenario names as predicate fields. Configured rules are not evidence that a specific mutation executed. |
| `aggregated_spec_check_log.json` | Iteration counts, correct runs, termination/agreement failures, startup timeouts and errors. | Cross-check the index's binary outcome and preserve failure-effect evidence. Do not make verdict counters predicate features. |
| `spec_check_log.csv` | Per-iteration goal-ledger, ledger-hash/index consistency and final-goal checks. | Cross-check outcomes at iteration level. Keep the iteration boundary explicit. |
| `error.log` | Short run summary such as `CORRECT RUN` or `FAILED RUN`. | Consistency check and readable evidence; not a sufficient replacement for the index/spec reports. |
| `rocket_stdout.log` | Harness/interceptor standard output; empty in the inspected examples. | Collection diagnostics and completeness checks. Empty output alone does not invalidate a run. |
| `rocket_stderr.log` | Harness configuration/startup/progress diagnostics and runtime errors. The invalid sample records closed message queues and broken-pipe failures. | Explain/verify invalidity and trace completeness. Do not interpret every ERROR as a consensus bug or convert harness failures into consensus failures. |
| `iteration-1/action-1.csv` | Timestamp, forwarding delay, copy count, transport source/destination, message type and original/mutated packet bytes; some older files also have decoded-text columns. | Primary network-event source. Validate framing, decode bodies, retain provenance, and construct per-observer histories using an explicit observation policy. This drives predicate states. |
| `iteration-1/node_info-1.csv` | Node IDs, public identities, test private keys and endpoint/configuration details. | Build per-execution public/signing-key identity maps and cross-check node IDs. Private keys are unnecessary for analysis and should not be copied into normalized output. |
| `iteration-1/result-1.csv` | Multiple rows per validator: observed ledger sequence/index/hash, target ledger, close time, relative time to validation. | Validate and explain ledger progress and specification results. It has no absolute event timestamp; do not merge it directly into the network timeline. Preserve sentinel/missing values, including observed close time `-1`. |
| `iteration-1/subscribe_event_log.csv` | Observer timestamp, node ID and JSON subscription responses/events, including `ledgerClosed`. | Corroborate ledger outcomes. A later, explicit local-event view could use raw `ledgerClosed` observations after defining their boundary, fields and ordering. Subscription responses are not ledger-close events. |
| `iteration-1/transaction-1.csv` | Node, account aliases, amount, transaction hash, sequence and validated status. | Workload/transaction-outcome interpretation and witness checks. Do not treat final validation status as a timestamped event or inject it as a network predicate. |
| `iteration-1/validator_logs/*_validator_0_log.txt` through `*_validator_6_log.txt` | Each validator's logs, timestamps, built-ledger records, trust/quorum diagnostics and errors. | Cross-check identities/topology, decoding interpretation and local ledger effects; provide witnesses. They lack the received-message and PRED markers expected by the legacy parser in these examples. Additional local events require a declared schema and ordering rule. |

## Dataset-level files and directory metadata

`index.csv` records `run_id`, `path`, `scenario`, `outcome`, `is_violation`,
`violation_type`, and `label_source`. Use stable IDs for joins, paths for input
lookup, binary outcomes for successful/failed reports, and supplied category
labels/provenance only for evaluation after selection. Exclude indexed invalid
cases explicitly. Invalid runs may still contain failed-termination reports;
do not reclassify them from the specification counters. Conflicting evidence
requires an explicit recorded resolution, not silent relabelling.

Directory components record campaign time, rippled image/version, fault strategy,
fitness and generation/individual IDs. Preserve them as provenance and possible
stratification variables, not executable predicate fields. Label semantics and
provenance must remain distinct from root-cause claims.

Supporting files: `scripts/README.md` explains the supplied format;
`build_index.py` is a reference for index construction; `show_trace.py` is a
reference viewer/partial packet decoder; `ripple_pb2.py` provides protobuf
definitions; `Dockerfile` describes the helper environment. None is a recorded
execution event. Review/version any decoder definitions reused in the project.
The viewer leaves validation payload bytes opaque, so it is not a complete
decoder for the current ISOLATION validation fields.

## Pipeline mapping

1. **Cohort inventory:** join the supplied index to actually available archive
   members; detect duplicate IDs and preserve missing/unloaded versus invalid
   distinctions. Retain the original labels and reasons. The eight examples are
   for smoke checks, not a final evaluation cohort.
2. **Run context:** public identity map, actual node set, UNLs, image/version,
   iteration and trace provenance. Replace fixed legacy key maps and topology.
3. **Packet normalization:** record row ID, timestamp, transport source/recipient,
   message type, both payloads, delay/copy count, decoding status, and decoded
   author identity. A forwarding peer and a signed-message author need not be
   the same node. Retain both; do not silently substitute one for the other.
4. **Event history and predicates:** define the observation boundary/order first.
   Build `Proposal` fields from `closeTime`, `previousledger`, `proposeSeq` and
   `currentTxHash`; decode validation's inner XRPL serialized object for the
   validation fields. Validate message identity and distinct-sender counting.
   Missing required fields remain unavailable, not invented zero values or
   silently false observations. Keep iterations separate. Initially propose the
   existing proposal/validation vocabulary; other network/local types are explicit
   extensions rather than incidental input additions.
5. **Observed/true state aggregation:** reuse generic evaluation where its
   assumptions hold, then run-level observation wrapping using declared observer
   groups/tolerances. Emit true, observed-false or unobserved states. Preserve
   repeated occurrences; duplicates do not create additional distinct authors.
6. **Ranking and selection:** reuse `Aggregation`, Increase, Importance, and
   deterministic greedy failure removal. Binary success/failure is required here;
   category labels, injected mutation names and GA fitness are not.
7. **Evaluation/evidence:** join selected memberships to supplied labels; reuse
   per-category precision/recall/F1/F0.5 reporting and exact representative-group
   choice. Preserve label provenance, every selection round, memberships, counts,
   exclusions, hashes/configuration and raw row references for selected witnesses.

## Proposed code boundaries

- `src/protocols/xrpl_trace.py` (new): dataset inventory, run context, event
  schema/history construction and dataset-specific predicate/observation policy.
- `src/protocols/xrpl_codec.py` (new): reviewed, tested framing/protobuf/XRPL
  serialized-object decoding; explicit decode status and field availability.
- `scripts/xrpl_isolation.py` (new): reproducible runner, streaming per-run
  aggregation, fresh outputs, frozen configuration and evidence/provenance.
- `scripts/run_analysis.py`: optional routing to the new format and functioning
  data-directory/output arguments. Preserve the older XRPL adapter's behavior.
- Reuse `src/analysis/cache.py` predicate machinery and generic accumulator/native
  selection/reporting where applicable. Avoid changes to PBFT/RedisRaft semantics
  and avoid large per-validator caches. Full archive processing must respect the
  available disk space; full part 0 is 60.1 GiB.

## Methodological decisions before implementation

### Fault-injection evidence from the inspected examples (2026-10-24)

Additional read-only byte inspection is saved in
`data/external/xrpl-isolation-20261021/decoded-mutation-examples.json`.
In close-time-zero CSV record 2248, `closeTime` changes from 845417766 to 0;
`currentTxHash`, `previousledger`, author public key and proposal sequence stay
equal. Signature bytes also change; signature validity was not checked. The
mutation changes proposal metadata, not a transaction's close time or its
transaction-set hash. Ledger headers include their agreed close time, so a
different resulting ledger close time can affect the ledger hash later; a
mutated zero proposal does not establish a final ledger close time of zero.
Protocol reference: https://xrpl.org/docs/concepts/ledgers/ledger-close-times

In the flip-flags example, record 2630 changes validation `Flags` from
`0x80000001` to `0x88000001`. This does not toggle the full-validation bit;
do not describe all flip-flags mutations as full/partial validation switching.
The first serialized field (`0x22`) was checked as UInt32 field 2, `Flags`,
against the official binary-codec definitions. This inspection is not a full
validation decoder implementation.

The known historical bug associated with `byzzfuzz_4424` is documented in the
ByzzFuzz paper and the fix https://github.com/XRPLF/rippled/pull/4424 . The
fix matches validations on both ledger hash and sequence, rather than ledger
hash alone. The paper describes increasing a validation's ledger sequence
while retaining its ledger hash, causing a vulnerable implementation to record
an inconsistent last-valid-ledger pair and subsequently stop progressing.
Paper: https://burcuku.github.io/home/assets/pdf/oopsla23-byzzfuzz.pdf (section 5.3).
This explains the benchmark's public reference, not a verification of the exact
patch inside the dataset's image. The referenced notes for `bug5_txset_consensus`
and `bug6_closetime_consensus` have not been read; do not infer exact mechanisms
for those two labels from their names alone.

The eight extracted strategy/network configurations show Byzantine message
mutations (proposal close time/sequence, validation flags/hash/sequence,
ledger request/reply fields, transaction-set advertisements), packet drops,
delays, temporary network partitions, variable UNLs, and one explicitly
bug-injected rippled image family (`byzzfuzz_4424`). In all eight examples the
network has seven nodes and `byzz_nodes: [3]`; this is not a census of all parts.

The close-time-zero example configures only `set_close_time_zero` proposal rules,
with delay/partition modes disabled. Its trace has 66 changed proposals and no
dropped or delayed packets. Other named families can combine several mutations
and network faults. The inspected successful example still has 54 changed
validation packets and delayed packets: successful does not mean fault-free.
`rare_or_unknown` is an outcome-classification bucket, not a single injector.
The exact code patch inside the bug-injected image was not inspected.

Trace counts are in
`data/external/xrpl-isolation-20261021/sample-fault-observations.json`.
The flip-flags example has 18 explicit zero-copy drops; the random-hash example
has four. All 22 have `action=4294967295`, while forwarded rows' maximum action
values in those examples are 999 and 993 respectively. Thus those dropped
rows must not become approximately 49-day delayed receive events. The exact
interceptor sentinel implementation has not been inspected. No copy count above
one occurs in these eight examples; duplication should not be claimed as an
observed injection on this evidence.

**Observation boundary:** the packet CSV records interceptor observations and
forwarding decisions, not confirmed receiver processing. A conservative proposed
view is recipient-directed forwarding decisions with the post-mutation body
when present, excluding explicit drops from the forwarded stream and retaining
their audit records. Preserve recorded order as such; do not label it arrival
order. Timestamp plus delay gives only an estimated schedule. The treatment of
copies and the chosen ordering must be explicit before calling this a receiver
history. This proposal requires agreement before implementation.

Comparison checked against the current adapters on 2026-10-24:

| Dataset | History reconstructed from | Recorded boundary/order |
|---|---|---|
| Legacy XRPL | Each validator's `Received ProposeSet` / `Received Validation` log entries | Validator-log observation order, rather than a trace of all handler completions. |
| PBFT | Sends grouped by destination, matched drop/omission/mutation callbacks; local commits in log position | Inferred delivery with send-position ordering. The adapter explicitly does not claim independent receipt acknowledgement. |
| Final RedisRaft schema 5 | Node/boot streams containing network and local events with contiguous `receive_seq` | Serialized receiver-side network/local handoff order, before completed enqueue/processing. This is stronger ordering evidence than scheduler attempts. |
| New XRPL | Interceptor CSV rows grouped by `to_node_id`, with recorded forwarding decisions and mutated bytes | Recipient-directed interceptor observations. Arrival and protocol-processing order are not established by the CSV. |

The new XRPL data can therefore supply one stream per destination for ISOLATION,
but its ordering claim must match its earlier observation boundary. Positive
copy counts retain forwarding occurrences; zero-copy rows remain outside that
forwarded view. Preserve transport forwarder and signed author separately.
Neither copies nor multiple relays automatically create distinct message authors.
`timestamp + action` is only the helper's estimated arrival time for ordinary
forwarded rows; it is not proof of actual arrival order. For instance, independent
delay scheduling and a FIFO writer with head-of-line blocking could give different
orders for the same timestamp/delay pairs. The actual interceptor implementation
has not been inspected, so neither scheduling model is assumed. UNL membership
does not determine the destination; it is a separate observer/trust policy.
Local ledger notifications and validator logs do not provide a verified one-to-one
receipt/order record for every intercepted packet in the inspected examples.

**Identity/topology and thresholds:** use per-run identity/UNL evidence. Empty
UNL configuration is displayed as fully trusted by the supplied viewer, but its
exact default must be verified rather than guessed. Define distinct-author versus
forwarder counting and observer groups/tolerances; do not silently retain the old
two overlapping observer sets for every run.

**Vocabulary and labels:** initially propose network-only proposals/validations,
with the supplied `violation_type` and `label_source` retained for evaluation.
Retain rare/unclassified cases under their supplied labels and report their
provenance; do not invent a more specific diagnosis. A local-ledger extension is a
separate, explicit vocabulary decision; do not turn specification verdicts or
injection labels into candidate predicates.

## Verification before a full run

Check a small complete success/failure/invalid sample. Validate packet framing and
decoded field values, public-key mapping, author versus forwarder, mutation/drop/
copy handling, ordering/iteration boundaries, per-run topology, observed versus
false semantics and invalid-run exclusion. Check complete coverage accounting,
label independence of ranking, exact deterministic repetition and equality with
the native ordinary-set selection on the same states. Retain checksums and
witness references. A passing smoke test validates the adapter, not diagnostic
quality over the full dataset. No PRED baseline is assumed.

## Implementation plan (2026-10-24)

Status: proposed work only. No adapter, dependency installation, or experiment
was started when preparing this plan. Current base: `dfbf0e85` on
`research-question-3-ablation-study`.

### Objective and fixed requirements

Run the existing ISOLATION method on the supplied XRPL recordings through a
separate trace adapter. Keep the legacy XRPL, PBFT and RedisRaft paths working.
The initial proposed vocabulary is proposals and validations. A subsequent
local-event ablation would need its own declared vocabulary and comparison;
getting this adapter running does not by itself complete an XRPL RQ3 study.

The README already settles outcome handling: `violation` means failed, `ok`
means successful, and `invalid` means unusable and excluded with its reason.
Keep supplied failure categories and label provenance unchanged. Missing files,
decoder failures and incomplete extraction are separate accounting categories,
not newly inferred successful/failed/invalid outcomes. A conflict blocks final
cohort approval until resolved; never silently relabel or drop it.

Use the existing recordings only. Do not run new XRPL executions. No PRED
implementation is included. Candidate predicates must not use specification
verdicts, scenario names, configured mutations, Byzantine designations, fitness
or category labels. Those remain outcome/provenance/evaluation information.

### Decisions to settle before implementing event semantics

1. **History order.** Recommended first view: recipient-directed forwarding
   observations in recorded CSV order, with explicit row references and delays
   retained. Exclude zero-copy rows from this view. Describe the sequence as
   interceptor order, not receiver arrival or processing order. Do not sort by
   timestamp plus delay unless interceptor scheduling semantics are established.
   This matters because an ordered predicate can change when packets reorder.
2. **Identity and trust.** Recommended distinct-peer identity: decoded signed
   author, with the transport forwarder stored separately. Repeated copies and
   relays do not add authors. Validate dynamic key mapping and each recipient's
   UNL; unresolved authors/default UNLs require explicit handling. Observer
   groups, eligible message authors (including self and Byzantine nodes), and
   count thresholds must be specified separately. Do not inherit the legacy
   hard-coded overlapping groups. Establish the actual empty-UNL default from
   available evidence before choosing a fallback.
3. **Initial grammar.** Recommend Proposal and Validation fields corresponding
   to the existing XRPL grammar, with field availability made explicit. Confirm
   the maximum comparison bound and whether the legacy exclusion of
   `consensus_hash` predicates remains part of the intended baseline. A
   one-comparison smoke configuration is a performance/correctness check, not
   automatic approval of the final evaluation bound.
4. **Run boundaries.** Recommend one indexed case as the report/evaluation unit.
   Evaluate histories separately within iterations and any established process
   lifetimes; never construct event pairs across resets. Define case-level
   aggregation explicitly after inventorying multi-iteration cases. Do not infer
   a process restart merely from a quiet interval or a ledger change.

These choices affect predicate meaning and will be confirmed before dependent
code is implemented. They do not reopen the README's outcome policy.

### Phase 1: Account for the complete input

- Stream archive inventories for all three parts and join paths to `index.csv`.
  Check unique IDs, duplicate contents, case completeness, iterations and schema
  variants. The index contains 7,883 rows (7,231 violation, 602 ok, 50 invalid);
  these are expected index counts, not verified archive coverage.
- Preserve source hashes and produce a manifest distinguishing usable, indexed
  invalid, missing and conflicting cases. Record image/campaign/label-source
  distributions so pooled results remain interpretable.
- Implement archive-aware access or bounded per-case staging. Do not fully
  extract part 0 (about 60.1 GiB). Handle Windows long paths and reject unsafe
  archive paths. Keep the supplied ZIP immutable.

Acceptance: every index row has a recorded disposition and every used case has
traceable input members. No silent exclusions or duplicate execution weighting.

### Phase 2: Decode packets and construct run context

Implement `src/protocols/xrpl_codec.py` and the context/input portion of
`src/protocols/xrpl_trace.py`. Review the supplied protobuf definitions, choose
and pin compatible decoder dependencies, and use a tested XRPL binary-object
decoder for the validation payload rather than parsing only its flags prefix.

Validate packet framing/type, original versus mutated payload presence, required
and optional fields, hashes, integer values and public-key representations.
Prefer post-mutation bytes when genuinely present. A corrupt supplied mutated
payload must not silently fall back to its original. Preserve explicit decode
statuses and field presence; a missing field is not numeric zero. Decoding a
claimed author is not verification of its signature or receiver acceptance.

Build node/public-key/UNL context per case and iteration, without copying private
keys into outputs. Keep normalization independent of evaluation labels.

Acceptance: decoded values match manually checked raw packets, including the
known close-time-zero and flags examples. Unknown types are counted explicitly;
unusable candidate messages cannot silently become observed-false states.

### Phase 3: Build histories and evaluate predicates

Complete `xrpl_trace.py` using the agreed policy. Keep destination, author,
forwarder, row number, payload identity, copy count and observation order
separate. Preserve occurrences while deduplicating author support correctly.
Treat `send_amount=0` as an explicit drop; its observed UINT32_MAX action value
must not become a roughly 49-day delay.

Use new message construction where needed instead of changing the legacy key
tables and constructors. Reuse the predicate machinery only after checking
message identity, author snapshots, field availability and observed/true
semantics against the adapter's declared policy. Apply each observer threshold
consistently to observed and true states. Make catalog ordering and native
selection ties deterministic and document the rule.

Acceptance: small hand-worked histories reproduce every expected state; relays,
copies, optional fields and iteration boundaries cannot inflate support or
create unsupported pairs. Preserve native Increase/Importance and greedy
assignment semantics.

### Phase 4: Add the runner and complete evidence outputs

Add `scripts/xrpl_isolation.py` and a checked-in configuration. Keep source,
output, grammar, observation policy and limits explicit. Refuse accidental
output overwrite. Reuse the generic accumulator, selection and label scoring in
`src/analysis/ablation.py`; add generic changes only where tests justify them.
Route through `run_analysis.py` only if useful after the independent path works.

Retain the cohort/exclusion manifest, source/code/configuration hashes,
dependency versions, catalog, replayable compressed per-case predicate states,
all selection rounds, selected predicates, scores, memberships, unassigned
failures and complete category tables. Save selected witnesses with raw member
paths and CSV row references. Successful matches and label-unknown counts must
be visible rather than hidden by a representative group's category score.

Evaluation uses precision, recall, F1 and F0.5 with supplied labels/provenance.
Choose each category's representative group by exact unrounded F1, breaking
equal scores by earliest selection round, as in the existing studies. Preserve
rare/unknown categories and do not infer mechanisms for the two labels whose
external explanatory notes are absent.

Acceptance: saved states reproduce selections and every reported metric;
readable tables include full category names and the actual chosen predicates.

### Phase 5: Verify before scaling

1. Unit tests: framing/validation decoding, malformed and missing fields, dynamic
   identities, topology, mutation/drop/copy rules, ordering and field availability.
2. Synthetic histories: author support, observer thresholds, absent event types,
   same-body relays and resets. Compare optimized evaluation/selection against
   transparent reference calculations on the same small inputs.
3. Actual-format smoke: complete successful, failed and invalid examples; compare
   observed mutations and decoded fields to the inspected raw rows. Use tiny,
   sanitized fixtures rather than adding the large sample to Git.
4. Repeat the same smoke configuration and require identical catalogs, states,
   selections, memberships and metrics. Provenance timestamps can differ.
5. Run the existing relevant regression suite for legacy XRPL, PBFT and
   RedisRaft. Check that labels are unavailable to the candidate/ranking path
   except for binary successful/failed status required by the method.
6. Measure a bounded pilot's runtime, peak memory and temporary storage before
   processing the verified full cohort. A pilot is not a final result.

### Phase 6: Full analysis and interpretation

After the earlier gates pass and the final configuration is agreed, run once
over the verified cohort, then reproduce selection/reporting from saved states.
Keep a clear record of any failures or exclusions; do not change the cohort,
labels or grammar after seeing favourable categories without identifying a new
exploratory configuration.

Interpret the resulting groups through category separation and concrete effect
hints. Explain what each selected relationship suggests inspecting and what it
actually constrains. Do not claim it proves a root cause, cryptographic validity,
or an actual receiver-processing order. Report coverage and specificity together,
including broad groups and rare categories. Local observations can be considered
as a separately planned next step once this network trace path is validated.

### Proposed command contract

The following interfaces are design targets, not currently implemented commands:

```powershell
python scripts/xrpl_isolation.py inventory --archive "C:\Users\carut\Downloads\isolation_data.zip" --output results/xrpl-inventory-<run-id>
python -m pytest tests/test_xrpl_codec.py tests/test_xrpl_trace.py tests/test_xrpl_isolation.py
python scripts/xrpl_isolation.py run --config configs/xrpl-isolation-smoke.json --output results/xrpl-smoke-<run-id>
python scripts/xrpl_isolation.py run --config configs/xrpl-isolation.json --output results/xrpl-isolation-<run-id>
python scripts/xrpl_isolation.py verify --results results/xrpl-isolation-<run-id>
```

Implementation documentation will replace these placeholders with commands
actually executed, configurations, dependency versions and verification results.
