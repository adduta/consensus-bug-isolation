# xrpl_new implementation architecture

Implementation snapshot: 2026-10-28. These diagrams describe the code that
produced the provisional 977-case evaluation. They do not propose a new design.
All recording inputs are read-only. There are no live XRPL nodes in this pipeline.

## 1. Processes, modules and persisted boundaries

```mermaid
flowchart TB
    CFG["configs/xrpl-new.json<br/>roots, index, policies, comparisons=3, workers=4"]
    RAW[("Immutable part-00 and part-01<br/>index, CSVs, YAML, validator logs")]
    INV["xrpl_new_inventory.inventory()<br/>join index to physically present cases<br/>validate metadata and trust evidence"]
    IC[("Inventory checkpoint<br/>cohort.jsonl + summary.json + provenance.json<br/>985 cases = 978 candidates + 7 indexed invalid")]
    MAIN["xrpl_new_isolation.main() / run_analysis()<br/>fresh output directory; provenance; source snapshot<br/>validate policy and cohort; build catalog"]
    CAT[("catalog.json<br/>3,136 base predicates<br/>21,952 observer-wrapped predictors")]
    POOL["ordered_case_results()<br/>ProcessPoolExecutor: four workers<br/>initialize_worker() loads immutable catalog"]
    WORK["analyze_worker() → analyze_case()<br/>one case / iteration per task<br/>decode, trust-filter, evaluate, aggregate"]
    PARENT["Parent consumes executor.map in input order<br/>flush states and case statuses<br/>collect explicit errors"]
    CASEFILES[("Per-case evidence<br/>audit-NNNN.jsonl.gz<br/>inputs-NNNN.json<br/>witness-candidates-NNNN.json.gz")]
    STATES[("states.jsonl.gz<br/>case ID, observed indices, true indices<br/>evidence key, row counts")]
    GATE{"Any blocked cases?"}
    BLOCK[("Preserved blocked run<br/>adapter-dispositions.json<br/>no ranking")]
    FINAL["finalize_xrpl_new.finalize()<br/>explicit exclusion authorization<br/>validate partition, source hashes, versions and catalog<br/>copy and hash-check reused evidence into fresh output"]
    RANK["select_and_score()<br/>shared ISOLATION selection<br/>then category scoring"]
    VERIFY["Ordinary-set selection comparison<br/>saved-state replay<br/>literal packet-witness verification"]
    OUT[("selection.json + metrics.json<br/>analysis-cohort.json + selected-witnesses.jsonl.gz<br/>REPORT.md + verification.json + resources.json")]
    CFG --> MAIN
    RAW --> INV --> IC
    IC -->|"--inventory: reuse checkpoint"| MAIN
    MAIN --> CAT
    MAIN --> POOL --> WORK --> PARENT
    CAT --> WORK
    RAW -->|"per-case input reads"| WORK
    WORK --> CASEFILES
    PARENT --> STATES
    PARENT --> GATE
    GATE -->|"no"| RANK
    GATE -->|"yes: original full attempt"| BLOCK
    BLOCK -->|"user-approved one-case exclusion"| FINAL
    STATES --> FINAL
    CASEFILES --> FINAL
    FINAL -->|"actual provisional path: 977 cases"| RANK
    RANK --> VERIFY --> OUT
```

Without `--inventory`, the runner calls inventory itself. The inventory stores
case availability, metadata and provenance, not decoded histories or predicate
states. The source run's audits stay in its original directory; the finalizer
copies the state, input and candidate-witness files needed for finalization.

The normal run refuses ranking if any candidate is blocked. The separate
finalizer does not alter that rule or the original artifacts: it validates an
explicit reduced cohort. Current accounting is 902 failures + 75 successes +
1 provisional adapter exclusion + 7 indexed invalid = 985 available cases.

## 2. Inside one analyze_case() worker

```mermaid
flowchart TB
    META["Recorded case metadata<br/>one iteration; metadata hashes; trust evidence"]
    KEYS["node_info-N.csv public columns<br/>identity_map(): normalized public key → node ID"]
    TRUST["network_input.yaml + validator startup evidence<br/>topology(): per-destination author groups<br/>and distinct observer groups"]
    CSV["iteration-N/action-N.csv<br/>action_stream() / csv.DictReader<br/>recorded CSV order"]
    ROW{"Valid metadata and<br/>Proposal or Validation?"}
    AUD[("Per-row audit<br/>outside vocabulary, drops, decode errors<br/>row references and packet hashes")]
    BYTES["Use post-mutation bytes when nonempty<br/>otherwise use original bytes<br/>never fallback after a decoding error"]
    FRAME["xrpl_new_codec.decode_packet()<br/>hex → six-byte frame header<br/>length, flags and message-type checks"]
    PROTO["Pinned protobuf decoder<br/>TMProposeSet or TMValidation"]
    INNER["Validation only: XRPL binarycodec<br/>decode inner validation; canonical roundtrip"]
    DECODED["Decoded(kind, fields, author_key, missing)<br/>missing values remain None"]
    AUTHOR["Resolve decoded author through identity_map<br/>unmapped author is an explicit status"]
    MESSAGE["Proposal or Validation dataclass<br/>peers = decoded author singleton<br/>Occurrence(message, reference)"]
    HIST["Positive-copy rows only<br/>histories[destination].append(occurrence)<br/>retain copy count; do not expand copies or sort"]
    ERR{"Any blocking row errors?"}
    FAIL["Return blocked case disposition<br/>retain audit and input evidence"]
    FILTER["For each destination:<br/>retain only authors in that destination's UNL"]
    EVAL["evaluate_history() → xrpl_new_evaluator.evaluate()<br/>one destination history at a time"]
    NODES["node_states[node] = observed, true<br/>earliest author-row witnesses per base predicate"]
    AGG["aggregate_observers()<br/>for each base predicate and threshold t:<br/>any recorded group has more than t supporting nodes"]
    STATE["Case state<br/>observed indices + true indices<br/>candidate witnesses stored separately"]
    META --> TRUST
    KEYS --> TRUST
    CSV --> ROW
    ROW -->|"invalid / outside vocabulary"| AUD
    ROW -->|"candidate"| BYTES --> FRAME --> PROTO
    PROTO -->|"Proposal"| DECODED
    PROTO -->|"Validation"| INNER --> DECODED
    DECODED --> AUTHOR
    KEYS --> AUTHOR
    AUTHOR -->|"mapped"| MESSAGE --> HIST
    AUTHOR -->|"unmapped"| AUD
    FRAME -.->|"decode error"| AUD
    INNER -.->|"decode error"| AUD
    MESSAGE -->|"send_amount = 0: audit only"| AUD
    HIST -->|"after reading complete CSV"| ERR
    AUD -.->|"error counters"| ERR
    ERR -->|"yes"| FAIL
    ERR -->|"no"| FILTER
    TRUST --> FILTER
    FILTER --> EVAL --> NODES --> AGG --> STATE
    TRUST -->|"observer groups"| AGG
```

Malformed row metadata blocks the case. Candidate decoding/identity errors block
analysis when the row was forwarded; dropped-packet decoding errors remain audit
statuses. All rows are consumed before the worker approves or blocks the case.
Only positive-copy occurrences are appended to histories. A dropped action value
4294967295 has no forwarding delay. Destination, transport forwarder and decoded
author remain separate fields.

## 3. Inside the optimized destination-history evaluator

```mermaid
flowchart TB
    CATALOG["compile_catalog(predicates)<br/>group by left/right message types<br/>compile atomic comparisons and predicate masks"]
    TABLE["HistoryIndex per message type<br/>positions: content identity → row<br/>values: int64 field arrays, None = -1<br/>peers: uint64 author masks<br/>refs: first CSV reference per author"]
    NEXT["Next trusted occurrence in CSV order"]
    RIGHT["Right snapshot = earlier support for this content<br/>plus current decoded author<br/>left tables still contain only prior occurrences"]
    ATOM["Compare right against earlier left identities<br/>atomic availability mask<br/>atomic truth mask<br/>left-author support capped at 4"]
    MEMO{"Novel comparison signature<br/>for this message-type pair?"}
    APPLY["For each still-not-true predicate:<br/>eligible = all fields available AND support meets threshold<br/>hit = eligible AND all required comparison bits true"]
    OBS["observed[p] OR= any eligible pair<br/>true[p] OR= any hit<br/>retain earliest witness on first hit"]
    PUT["HistoryIndex.put()<br/>update content's distinct-author support and references<br/>increment history version when content/support changes"]
    OUTPUT["Destination result<br/>observed bool[3136]<br/>true bool[3136]<br/>witness map"]
    CATALOG --> TABLE
    TABLE --> NEXT --> RIGHT --> ATOM --> MEMO
    TABLE -->|"earlier left snapshots"| ATOM
    MEMO -->|"yes"| APPLY --> OBS --> PUT
    MEMO -->|"no: state cannot change"| PUT
    PUT -->|"more occurrences"| NEXT
    PUT -->|"end of history"| OUTPUT
```

The implementation also skips a repeated right-content occurrence when neither
its author support nor the global history version changed. Byte-valued hashes
are interned into integer equality tokens shared across fields in one evaluation;
this does not introduce hash ordering comparisons. The fast evaluator is bounded
to node IDs 0..63 and author thresholds at most four; this cohort has seven nodes.

Content identity uses the new dataclass fields, including the missing-field
pattern; `peers` has `compare=False`. Validation consensus_hash participates in
content identity but is excluded from predicate comparisons. Matching content
from another author increases support; relays by the same author do not.

| observed | true | Meaning |
|---|---|---|
| false | false | Unobserved: no eligible fully available comparison |
| true | false | Observed-false: eligible comparisons exist, none matched |
| true | true | True: an eligible matching pair exists |

Observation and truth accumulate existentially over the entire destination
history; comparisons are not restricted to adjacent rows. Left support is taken
before the current occurrence; right support includes the current occurrence.
Iterations never share histories. Observer aggregation applies the same `>t`
rule separately to observed-node and true-node sets. Unsupported topology
thresholds stay unobserved, rather than becoming observed-false.

## 4. Shared selection, category scoring and verification

```mermaid
flowchart TB
    STATES[("Saved case states<br/>observed/true predictor indices")]
    BINARY["Case ID + successful Boolean<br/>failure / success only"]
    ACC["ObservationAccumulator.add()<br/>ft / fo: failure-membership integer bitsets<br/>st / so: success-count arrays"]
    AGGS["Aggregation per predictor<br/>F_true, F_false, S_true, S_false<br/>unobserved cases absent from these buckets"]
    ELIG["Keep Increase > 0<br/>Importance combines Increase and failure coverage"]
    MAX["most_important()<br/>max Importance; deterministic name-order ties"]
    GROUP["Assign matching remaining failures<br/>record predicate, Increase, Importance and memberships"]
    REMOVE["Remove assigned failures from all remaining predicates<br/>successful counts remain fixed"]
    SELECT[("selection.json<br/>ordered groups, original failure hits<br/>successful matches and unassigned failures")]
    LABELS["Supplied categories + label provenance<br/>used only after ranking"]
    SCORE["score_groups() / label_metrics()<br/>all 18 × 6 group-category scores<br/>exact-F1 best group; earliest-round tie break"]
    METRICS[("metrics.json<br/>precision, recall, F1, F0.5<br/>support, confusion counts, unknown counts")]
    WIT["retain_selected_witnesses()<br/>resolve stored CSV row references<br/>retain original and mutated packet columns"]
    CHECK["verify_results()<br/>replay selection/metrics from states<br/>compare ordinary-set selection<br/>decode literal witnesses and check authors, fields, order, groups"]
    RECEIPT[("verification.json<br/>REPORT.md + resource/provenance receipts")]
    STATES --> ACC
    BINARY --> ACC --> AGGS --> ELIG --> MAX --> GROUP --> REMOVE
    REMOVE -->|"failures and eligible predicates remain"| ELIG
    REMOVE -->|"done"| SELECT
    ELIG -->|"none eligible: retain unassigned"| SELECT
    SELECT --> SCORE
    LABELS --> SCORE --> METRICS
    SELECT --> WIT
    STATES --> CHECK
    SELECT --> CHECK
    METRICS --> CHECK
    WIT --> CHECK --> RECEIPT
```

Category precision measures the composition of greedy assigned failure groups;
successful predicate matches are counted separately. This is why a predicate
with zero successful matches can still have category precision below one.

## Data contracts and retained evidence

| Object or file | Relevant contents |
|---|---|
| Inventory case | id, source_part, path, outcome, violation_type, label_source, disposition, files, iterations, network, metadata hashes, trust evidence |
| Decoded | kind, field values, normalized author key, missing-field names |
| Occurrence | message dataclass + reference dictionary |
| Reference | source part, case ID/path, iteration, CSV path/row, timestamp, destination, forwarder, author, copies, delay, payload source, packet hash |
| Case state | id, observed indices, true indices, evidence_key, counts |
| Candidate witness | earlier author-row references, current right occurrence, right author-row references, observer groups |
| Selected group | rank, predicate, assigned IDs, all_failure_hits, successful matches, four observation counts, Increase, Importance |
| Category score | label, rank, predicate, TP/FP/FN/TN, support, known/unknown counts, precision/recall/F1/F0.5 |

Witnesses establish recorded byte/field and ordering relationships. They do not
establish signature validity, actual receiver acceptance/processing, or root cause.
No private-key columns are emitted into evidence.

Code entry points: `scripts/xrpl_new_isolation.py`, `scripts/finalize_xrpl_new.py`,
`src/protocols/xrpl_new.py`, `src/protocols/xrpl_new_codec.py`,
`src/protocols/xrpl_new_evaluator.py`, `src/protocols/xrpl_new_inventory.py`,
`src/analysis/ablation.py`, and `src/analysis/fault_localization.py`.

Existing results: `results/xrpl-new-provisional-20261028/SUMMARY.md`.
Detailed implementation decisions and executed commands: `docs/xrpl-new-implementation.md`.
