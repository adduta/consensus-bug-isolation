"""Build an evidence synthesis from completed runs; never rerun experiments.

Run with --out NEW_DIRECTORY. Add --append-research to append the narrative
once to RESEARCH.md. Existing results and source code are read-only inputs.
"""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / 'results/redisraft-local-full-20260916-run1'
RAW = Path('C:/modelfuzz_artifact/results/local-events-integration-20260915/isolation_local_events_run_1')
TITLE = '## 2026-09-16: Thesis synthesis — RedisRaft local events and paired PRED comparison'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def link(path, label=None):
    return f'[{label or path.name}]({path.resolve().as_posix()})'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--append-research', action='store_true')
    args = parser.parse_args()
    if args.out.exists():
        raise FileExistsError(args.out)
    research = ROOT / 'RESEARCH.md'
    original = research.read_bytes()
    if args.append_research and TITLE in original.decode('utf-8'):
        raise ValueError('Synthesis already appended')
    iso_dir = BASE / 'read-decode-one-comparison-20260916'
    pred_dir = BASE / 'pred-comparison-20260916-full'
    sources = {
        'isolation': iso_dir / 'interpreted-result-summary.json',
        'raw_witness_audit': iso_dir / 'completion-audit.json',
        'isolation_verification': iso_dir / 'analysis/verification.json',
        'pred_comparison': pred_dir / 'final-results.json',
        'pred_verification': pred_dir / 'analysis/verification.json',
        'restoration': BASE / 'restoration-analysis/results.json',
        'collection': BASE / 'collection-config.json',
        'collection_audit': BASE / 'collection-audit.json',
        'labels_summary': BASE / 'labels/summary.json',
        'native_metadata': iso_dir / 'run/metadata.json',
        'source_hashes': RAW / 'provenance/source-sha256.json',
        'paper_text': ROOT / 'tmp/pdfs/2410.02307v3.txt',
        'thesis_text': ROOT / 'tmp/pdfs/alexandra-thesis.txt',
    }
    data = {k: read(p) for k, p in sources.items() if p.suffix == '.json'}
    iso, pred, restore = data['isolation'], data['pred_comparison'], data['restoration']
    labels, collection = data['labels_summary'], data['collection']
    assert data['raw_witness_audit']['status'] == 'passed'
    assert data['isolation_verification']['status'] == 'passed'
    assert pred['verification']['status'] == 'passed'
    assert iso['cohort']['retained'] == collection['retained'] == 24968
    assert iso['cohort']['recorded_failures'] == 2618
    assert iso['current']['partition']['n'] == 1609
    assert sum(g['size'] for g in iso['current']['groups']) == 2618
    assert sum(sum(g['primary_diagnoses'].values()) for g in iso['current']['groups']) == 1609
    # Verify the actual collection-built source, not today's working checkout.
    instrumentation = [
        'redis-instrumented/redisraft/deps/raft/src/raft_server.c',
        'redis-instrumented/redisraft/src/log.c',
        'redis-instrumented/redisraft/src/test_network_wrapper.c',
        'redis-instrumented/redisraft/deps/test_network/receipts.c',
        'redisraft-fuzzing/receipts.go',
    ]
    for name in instrumentation:
        assert sha(RAW / 'provenance/built-source' / name) == data['source_hashes'][name]
    # Independent arithmetic from the saved contingency table, no feature rerun.
    groups = iso['current']['groups']
    support = Counter()
    for group in groups:
        support.update(group['primary_diagnoses'])
    n = sum(support.values())
    p = sum(v*v/sum(g['primary_diagnoses'].values()) for g in groups for v in g['primary_diagnoses'].values()) / n
    r = sum(v*v/support[d] for g in groups for d,v in g['primary_diagnoses'].items()) / n
    metrics = dict(precision=p, recall=r, f1=2*p*r/(p+r), f0_5=1.25*p*r/(.25*p+r))
    for key,value in metrics.items():
        assert abs(value-iso['current']['partition']['bcubed'][key]) < 1e-12
    choose2 = lambda x: x*(x-1)//2
    total_pairs = sum(choose2(v) for v in support.values())
    together = sum(choose2(v) for g in groups for v in g['primary_diagnoses'].values())
    assert (total_pairs, total_pairs-together) == (650813, 5971)
    excluded = [x for x in data['collection_audit']['ledger'] if not x['retained']]
    assert len(excluded) == 32

    parts = [TITLE, '''
This section consolidates completed evidence for thesis writing. It supersedes
the running-status statements in the preceding September 16 entry. The completed
full read/decode result uses ONE comparison; the old two-comparison read/decode
run is incomplete and must not be cited as a completed result. Existing results
remain unchanged. This synthesis starts no collection or analysis run.

### Thesis argument and scope

The defensible argument is that a common predicate-generation and ranking
framework can accommodate RedisRaft when its protocol specification includes
useful local observations. Protocol-specific observation design matters: simply
increasing the number of network-field comparisons did not solve discrimination.
On the completed full campaign, local-event ISOLATION preserves diagnosis
families better than site-observed PRED and obtains higher B-cubed F1; PRED obtains
greater purity and higher precision-weighted F0.5. Neither dominates.

We evaluate retrospective grouping of recorded failures. An aftermath signature
can legitimately help RQ2; it must still be penalized if it merges different
diagnoses. Detection of previously unseen failures, recovery of an upstream
causal chain, and clustering by independently confirmed defects are stronger
claims not established here. The labels named `root_cause_labels` in the files
often identify the failing mechanism/caller, not distinct patched defects.

### How the experiments reached this configuration

| Stage | Evidence | Conclusion and control |
| --- | --- | --- |
| Network-only, Sep 8 and Sep 10 | 24,808 / 24,534 retained tests; 2,010 / 2,348 failures. One-comparison B3 F1 29.78% / 43.99%. | Weak discrimination, especially fragmentation. These are separate campaigns from the new full dataset. |
| Experiment 1: exhaustive candidate audit | No candidate achieved both precision and recall >=80% for any recorded diagnosis on either day. Greedy removal lost additional family coverage. Only 10 / 16 scored failures belonged to mixed-diagnosis identical-vector sets. | Strong single predicates were not simply waiting to be selected; exact observation collisions explain little of the overall poor partition. Diagnosis-guided candidate scoring was an audit, never the selector. |
| Experiment 2: two network comparisons | Fixed cohorts, labels, receiver semantics and ranking. F1 fell to 22.98% / 20.28%; fragmentation rose to 86.81% / 89.83%. | More conjunctions did not fix the missing diagnostic signal. This is a controlled expressiveness comparison. |
| Experiment 3a: messages/restoration/application ablation | 815 retained tests, 39 failures, 27 scored; messages F1 42.00%, +restoration 53.80%, +application 39.09%, +both 48.28%. | Original restoration useful; application not supported by this pilot. All four views used the same recordings and two-comparison bound. |
| Experiment 3b: read/decode pilot | 1,252 retained tests, 127 failures, 83 scored; original restoration F1 52.52%, extended 83.00%; precision 80.55% ->72.07%, recall 38.96% ->97.83%. | A controlled vocabulary comparison at two comparisons. Large reduction in fragmentation, with additional merging. Many extended witnesses followed an earlier decoding failure. |
| Full local-event campaign | 24,968 retained tests, 2,618 failures, 1,609 scored; full restoration completed at two comparisons; extended analysis completed at one. | Confirms behavior on a larger campaign, but the two full ISOLATION views change both vocabulary and comparison bound. They are not a clean event-only ablation. |
| Paired full PRED comparison | Both PRED policies evaluated on the identical retained cohort and identical scored failures. | Site-observed is the observation-policy match to PBFT; use it as the primary baseline. Preserve the old default as a sensitivity result. |

The first local-event pilot was deliberately stopped early after roughly 14
minutes. It attempted 1,126 tests and excluded 311 (253 missing artifacts, 58
logger errors); seven excluded tests contained failure markers. The read/decode
pilot ran its full 20 minutes, attempted 1,605 and excluded 353; seven excluded
tests contained failure markers. Their exclusion rates limit inference. Earlier
startup failures (including TLC heap exhaustion) are preserved and are not
experimental evidence of method effectiveness.

The full two-comparison extended grammar contained 128,400 features and stopped
without completing; its saved state was stale and the process exit cause was
not established. Local event occurrences increase ordered-pair work, and most
features were two-comparison conjunctions. The 3-versus-6-worker benchmark gave
about 1.48x speedup on the fixed sample, with concurrent-work limitations. The
authorized one-comparison configuration has 6,708 features and completed in
25m26s (26m01s including scoring/verification). This is a documented configuration
change, not a claim that the two-comparison run was accelerated to completion.

### What changed in ModelFuzz and RedisRaft

Changes were made to the instrumented system and its recording path, not to the
TLA+ correctness specification as a way to manufacture a fault. ModelFuzz
chooses schedules, crashes/restarts and requests. It does not select a paper
bug implementation; injected crashes are inputs, unexpected assertions/crashes
are observed failures. The initial pilots used isolated source overlays; the
full campaign uses the integrated build captured under its provenance directory.

| Component | Concrete extension | Purpose and limits |
| --- | --- | --- |
| Raft library `raft_server.c` | Wrap `raft_restore_log` with entry/return scalar observations; emit its actual return code and log summary; set and restore thread-local restoration/application context. | Observe local recovery and distinguish the dynamic caller context without embedding diagnoses. The full build emits restoration boundaries, but its application wrapper sets context only. |
| RedisRaft `log.c` | Wrap disk-backed `LogGet` and active main-log `pageReadEntry` with begin/end records; include target index, pointer-versus-NULL outcome and linkage IDs. | Observe disk access and decoding that network messages do not reveal. Cache hits and command-payload decoders are outside this scope. CRC checks outside `pageReadEntry` are not separate decoder events. |
| `test_network_wrapper.c` | Observer serializes scalar state and context; reads no extra entries and avoids the asserting first-entry accessor. | Avoid making observation itself call the failure-prone diagnostic operations. No new PRED sites or bug IDs in the observer. Logging still has overhead; timing neutrality was not established. |
| C transport `deps/test_network/receipts.c` | Local and receiver-message events share a sequence counter and mutex; use Unix sequenced-packet socket handoff to an external collector. | Order records inside one node lifetime and retain successfully handed-off packets despite Redis termination. Receipt order is not a proof of completed handler execution or global causal order. |
| Go harness `redisraft-fuzzing/receipts.go` | Validate packets, PID and contiguous sequence; write per-node/per-boot JSONL; drain on process exit, fsync, publish finalized schema-v5 manifest; retain error markers. | Detect missing/corrupt measurements rather than silently accept them. Successful socket handoff is not a claim of per-event durable fsync. |
| Collection validation and provenance | Validate hashes, finalized manifests, lifetimes and call linkage; retain original artifacts and record exclusions, commands, source/binary hashes. | Preserve auditability. A begin without an end is allowed when a process terminates; it is not automatically an instrumentation error or a failure predicate. |

The original v4 pilot recorded append/persistence and application boundary
families as well as restoration. The actual full campaign's built source and
event tally have NO LogPersist or LogApply events; these types remain in the
reader for compatibility and are excluded from both evaluated projections.
No explicit snapshot-loading event was added. Do not describe this experiment
as complete snapshot, persistence or application instrumentation.

### Exact event vocabulary and grammar

| Event | Meaning | Fields exposed to this grammar |
| --- | --- | --- |
| `LogRestore` (original restoration) | Entry/return of `raft_restore_log`; recovery of the Raft log/configuration state. | index, term, commit, applied, phase |
| `RestoreResult` | Actual return from restoration, with scalar log summary. | index, term, commit, applied, first, count, outcome |
| `LogRead` | Begin/end of disk-backed `LogGet`. | index, term, commit, applied, target, phase, context, outcome |
| `LogDecode` | Begin/end of `pageReadEntry` for an active main-log page. | index, term, commit, applied, target, phase, context, outcome |

`index` is the current log index at that observation; `target` is the requested
entry index, not necessarily the current index. `applied` and `commit` are the
local Raft indices. Phase 0 means entry and phase 1 means return, not success.
For read/decode returns, outcome 1 means an entry pointer and 0 means NULL; entry
records use -1. NULL can be a legal unavailable-index/EOF result. RestoreResult
outcome is the actual return code: zero means normal return, not a nonempty or
otherwise valid restored log. Context 0/1/2 denotes other/restoration/application;
diagnostic callbacks can inherit that context. Target -1 means unknown outside
a read scope, not an actual negative entry read. These numeric sentinels remain
part of the recorded representation and require care in interpreting comparisons.

Records also include node, boot, PID and receive_seq. Call/read IDs validate
recording linkage but are not grammar fields. The grammar therefore permits
ordered pairs from different operations in the same node lifetime; it does NOT
require them to belong to one read/decode call. It uses compatible typed fields
and existing equality/inequality/order operators. There are no hand-written
empty-log or decode-error predicates and no diagnosis labels in selection.

The final vocabulary is four network types (AppendEntries, AppendEntriesResp,
RequestVote, RequestVoteResp) plus the four local types above. Pairs are evaluated
inside one receiving node and one boot. Cross-node local pairs and cross-boot
pairs are forbidden. The existing outer tolerances count distinct physical
nodes with a match: `>0`, `>1`, `>2`. The final catalog is 2,236 base predicates
times three tolerances = 6,708 (up to one comparison, including zero-comparison
templates). All five selected predicates have outer tolerance `>0`.

`A -> B` means an earlier A and a later B, not necessarily adjacent events and
not necessarily causally linked. Inner `at least k` retains the existing sender
threshold semantics. A local event has its own node as its singleton source;
the response threshold 2 below concerns distinct earlier message senders in
the receiver-prefix semantics, not local observations from two different nodes.

The implementation adds the schema-v5 reader/protocol field specifications and
CLI projections `restoration` / `read-decode`. Shared statistical ranking and
greedy removal remain unchanged. Selection uses binary failure/success outcomes,
so it is diagnosis-label-free, not independent of failure labels. Native
importance combines failure-association increase with logarithmic failing-test
coverage, recalculated after removing assigned failures. It is neither precision
nor F1 and need not decrease monotonically across selection ranks.

### Full dataset and evaluation denominators
''']
    parts.append(f"Raw campaign: {link(RAW, 'isolation_local_events_run_1')}. Collection ran from {collection['fuzzing_started_at']} to {collection['collection_finished_at']} (about six hours), with three nodes, five client requests, horizon 100, four collection workers, one campaign/repetition and no recorded explicit random seed. The analysis used six workers; collection and analysis worker counts are different settings.\n")
    parts.append('''
25,000 attempted; 24,968 retained (99.872%); 32 excluded. All 24,968 are used by
ISOLATION and PRED: 22,350 have no recorded failure and 2,618 have a failure.
No additional analysis exclusions. Collection rejection reasons overlap:
25 tests have logger-error markers, eight lack required message/trace artifacts,
three have invalid boot inventories, and one has invalid context/identity.
The union is 32, not the sum of these counts. Detailed excluded IDs and reasons
are saved with this synthesis. Exclusion bias is possible even with a small rate.

The v2.3 labeler uses status/crash/assertion evidence, not a client-history
correctness oracle. Labels and raw inputs were frozen across analysis views.
Only 1,609 failures have complete, supported/confirmed single-primary diagnoses
and enter the partition metrics: 347 incomplete and 662 zero/multiple-primary
cases are excluded from scoring, but all 2,618 participate in selection.
The scored set includes harness failures; it is not a RedisRaft-only defect set.

B-cubed precision is the per-execution average fraction of its cluster sharing
its diagnosis. Recall is the per-execution average fraction of its diagnosis
placed in its cluster. F1 and F0.5 are calculated from these aggregate precision
and recall values. Fragmentation counts same-diagnosis pairs put in different
clusters. These metrics weight executions, so the dominant 1,109-case diagnosis
strongly influences the result. They are not a macro-average over distinct bugs.
''')
    parts.append('| Recorded event | Count |\n| --- | ---: |\n' + '\n'.join(f'| `{k}` | {v:,} |' for k,v in collection['event_counts'].items()) + '\n\nSuffix 0/1 denotes entry/return. Unequal begin/end counts are compatible with interrupted operations.\n')
    parts.append('''
### Bug taxonomy: paper IDs versus observed diagnoses

The paper reports 13 bugs overall, of which IDs 3–13 are new and described in
Table 3. Its ModelFuzz trials found 12; ID 7 was found by other compared guidance
methods. IDs 1/2 below use the previously audited local crosswalk to issues
52/53; Table 3 itself does not define that mapping. Counts are overlapping
scenario-level paper-signature labels, not 13 independently injected mutants.

| Paper ID | Reported mechanism / failure class | Full-dataset labeled scenarios | What the current events can establish |
| --- | --- | ---: | --- |
''')
    bugs = [
        (1,'Inconsistent client histories / lost visible operations (local crosswalk)','Needs client invocation/results and an appropriate oracle; not established by scalar log events.'),
        (2,'Conflict at a committed log position (local crosswalk)','Needs actual committed-entry and conflicting-entry evidence; neither generic truncation nor a restart proves it.'),
        (3,'Crash during recovery of the persisted log/snapshot state','Local restoration/read/decode events reveal immediate states; this broad ID contains several diagnoses.'),
        (4,'Crash while inspecting/polling a peer connection','Would need connection-object lifecycle evidence for a concrete cause.'),
        (5,'Crash marking a newly added node as added','Membership identity and configuration/application state are needed; generic applied index alone is insufficient.'),
        (6,'Redis crash while checking client connections','Client-object lifetime is outside the present observation vocabulary.'),
        (7,'Crash deleting existing log entries during AppendEntries processing','Would need truncation target/configuration rollback evidence; legal uncommitted truncation is not itself a bug.'),
        (8,'Crash reading the log while preparing AppendEntries; mapped flush-error manifestation','Local read/decode can expose the failing mechanism, not the origin of corruption.'),
        (9,'Crash transitioning to follower on a leader message','Would need handler-associated role/term before and after.'),
        (10,'Crash transitioning to follower after a higher-term message','Same; inbound message terms alone are not local state.'),
        (11,'Term-update failure on higher-term AppendEntries','Artifact classes are crash-stack signatures; surviving stale-term behavior was not established.'),
        (12,'Term-update failure on higher-term RequestVote','Same, and pre-vote requests need distinct semantics.'),
        (13,'Term-update failure on higher-term RequestVoteResponse','Needs term-persistence/handler context; not established by the current event set.'),
    ]
    for ident,meaning,limit in bugs:
        parts.append(f'| {ident} | {meaning} | {labels["per_bug_scenarios"][str(ident)]:,} | {limit} |')
    parts.append('''

Zero positives mean no recorded matching witness; they do not demonstrate that
the bug is absent. In particular, the current campaign cannot support claims
about discrimination of all 13 paper bugs. Most failures lack a direct numbered
paper-ID match, and many share a persisted-entry decode assertion across different
callers. RequestVote decoding must not be silently relabeled as paper Bug 8,
whose description concerns sending AppendEntries.

The full diagnosis inventory below is reproduced from the label summary. Counts
in the first numeric column may overlap and include secondary/unresolved
findings. The second column is the disjoint partition-scoring support. Technical
names identify observed mechanisms: they do not prove that each is a distinct
upstream defect.

| Diagnosis label | All recorded scenarios | Single-primary scored cases |
| --- | ---: | ---: |
''')
    for name,count in labels['per_root_cause_scenarios'].items():
        parts.append(f'| `{name}` | {count:,} | {support[name]:,} |')
    parts.append('''

The key distinctions are: entry decoding while restoring; rebuilding membership
during restoration; accessing the first entry after an empty restoration; and
decoding while processing RequestVote, sending/receiving AppendEntries, applying
entries or enumerating INFO. An INFO failure can be secondary to an earlier
failure. Harness HTTP, message-ID registry, queue and deserialization crashes
are distinct from RedisRaft protocol mechanisms. Unknown-caller decoding and
allocator corruption retain explicit unresolved causality.

### Paired final results

Percentages; all rows use the same 1,609 scored failures. Group counts refer to
all 2,618 selected failures. Lower fragmentation is better, but low fragmentation
alone can be achieved by merging everything.

| Method | Groups | Precision | Recall | F1 | F0.5 | Fragmentation |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
''')
    for name,key in [('ISOLATION read/decode, max 1','isolation-read-decode-one-comparison'),('PRED site-observed (primary comparator)','pred-site-observed'),('PRED absent-as-false (legacy sensitivity)','pred-current')]:
        v=pred['methods'][key]
        parts.append(f'| {name} | {v["groups"]} | ' + ' | '.join(f'{100*v[k]:.2f}' for k in ('precision','recall','f1','f0_5','fragmentation')) + ' |')
    v=restore['partition']
    parts.append(f'| ISOLATION original restoration, max 2 (confounded configuration reference) | 45 | ' + ' | '.join(f'{100*v["bcubed"][k]:.2f}' for k in ('precision','recall','f1','f0_5'))+f' | {100*v["fragmentation_rate"]:.2f} |')
    parts.append('''

Against site-observed PRED, extended ISOLATION gains 5.37 percentage points F1
and 24.57 recall, while losing 9.34 precision and 3.85 F0.5. It produces five
groups instead of 21, with fragmentation 0.92% instead of 30.64%. All methods
assign every recorded failure. The full restoration comparison is descriptive:
the missing full same-bound ablation prevents attributing that whole difference
to added events. The controlled 20-minute pilot supplies the event-only evidence.

### Every predicate selected by the final ISOLATION run

The table gives native greedy-step importance, disjoint assigned failures and
successful tests matching the condition. Success matches are not members of
the failure clusters. Native importance is not diagnostic purity. Earlier groups
remove failures before later selections; a later predicate's standalone coverage
may differ from its assigned group.

| Rank | Predicate (all have outer `>0`) | Native importance | Assigned failures | Matching successes |
| --- | --- | ---: | ---: | ---: |
''')
    for s in iso['current']['selected']:
        parts.append(f'| {s["rank"]} | `{s["predicate"]}` | {s["importance"]:.10f} | {s["assigned_failures"]:,} | {s["successful_true"]:,} |')
    parts.append('''

**1. LogRestore -> LogRead, earlier applied = later target.**
At least one node records restoration and later requests a log entry whose index
equals the earlier applied index. It does not require a failed read, phase,
context, a particular value, or one linked operation. Iteration 18, node 1/boot 2:
restore sequence 15 has applied=0; LogRead sequence 39 requests target=0 while
the current log index is 4. A decoder NULL return at sequence 34 for target 4
precedes that match, and the diagnosed stack is the RequestVote last-log-term
path. Other inspected examples include restoration (iteration 181), application
(709) and empty-log-labeled execution (1616), all with the equality 0=0 at a
later read. In 1616 the witness node's current log index is 5: a scenario-level
diagnosis need not be localized to the matching node by this grammar.

Among the group's 1,401 scored members, 1,109 are RequestVote-decode and 292 have
other diagnoses (156 restore-decode, 39 apply-decode, 27 membership restoration,
21 missing membership on apply, 18 empty-log, 13 writes, 9 AE-receive decode,
6 flush, 3 AE-send decode). For RequestVote on this scored subset, group purity
is 79.16% and family coverage 100%. This is excellent consolidation of that
family but merges ten diagnoses. Diagnostic INFO callbacks can enumerate entries
from index zero after another failure and inherit context; the predicate is
consistent with this shared path. Do not infer from a NULL alone that a crash
already occurred. The pilot's 103/105 post-decoder-failure observation is not an
established percentage for the full campaign. This is a broad retrospective
signature, not a reconstruction of why a log entry became unreadable.

**2. LogDecode -> LogRestore, earlier applied = later index.**
A decode observation precedes restoration, and its applied index equals the
later current log index. Iteration 371, node 3/boot 2: decode entry at sequence 5
has applied=0, index=0, count=0, target=-1; restoration entry at sequence 7 has
index=0. A NULL decode return is recorded between them. This is an empty-state
witness, not evidence of a request for entry -1 or proof that decoding emptied
the log. The predicate itself checks equality, not zero/count/outcome.

Of 184 scored assigned members, 183 are empty-log failures and one is a harness
HTTP lifecycle failure (iteration 10292 has a similar zero-state witness).
Empty-log purity is 99.46%; coverage of its 201 scored failures is 91.04%.
The other 18 empty-log failures were already absorbed by group 1. This is the
strongest specific diagnostic grouping in the extended result. It identifies
an immediate empty-state/recovery condition, not its upstream provenance.

**3. LogRead -> LogDecode, earlier current index < later target.**
This compares different times, not necessarily the same disk access. Iteration
1553, node 1/boot 2: a read at sequence 9 sees index=3 (target=2); a later decode
at sequence 32 targets 4 when the current index is already 5. Thus 3<4 is true,
but the later request is not beyond its contemporary log end. It can express
ordinary log growth. The 21 scored members comprise 16 restore-decode, four
message-ID registry and one peer-connection failure. For restore-decode, purity
76.19% but coverage only 9.25% (16/173). It also matches 130 successes. It is a
residual context pattern, not a demonstrated storage invariant violation.

**4. At least 2 AppendEntriesResp -> LogDecode, response index < later applied.**
The inner threshold reflects two distinct earlier response senders in the
receiver-prefix semantics. All observations are still evaluated at one node.
Iteration 7969, node 1/boot 1 has an earlier response index 0 and later decoder
observation with applied=5. Peer progress lagging local application can be normal;
the condition has no term, success/reject or decode-outcome check. It assigns
two residual failures, only one eligible for scoring (message-ID registry), and
matches 169 successes. Its score 0.0211 and tiny support do not justify calling
it a diagnostic explanation of that concurrency failure.

**5. RestoreResult -> AppendEntries, earlier count = later entries_count.**
A restored local entry count equals a later received batch size. Iteration 18889,
node 3/boot 2: restoration result at sequence 44 has count=6 and return code 0;
the later AppendEntries at sequence 66 contains six entries. Iteration 22019
has the same relation with four entries. Equal counts do not establish equal
entry identities, terms, contents or correct restoration. The two scored members
have different diagnoses (restore-decode and message-ID registry); 2,547 successes
match. Native importance is 0.001329. Treat it as a weak residual association,
not a specific causal clue.

### Original restoration predicate worth retaining

The original-restoration view selected
`"Predicate(at least 1 LogRestore -> LogRestore where applied eq index)" > 0`
first, native importance 0.7992382150. It groups 294 failures, matches no success,
and contains all 293 known empty-log diagnoses plus one other failure in the
individual-label audit (precision 99.66%, recall 100%, F1 99.83%, F0.5 99.73%).
That audit excludes unknown diagnoses and permits multiple labels; it is NOT the
1,609-case partition denominator. In the scored subset the same group contains
201 empty-log cases and one harness case.

The typical witness is a restore entry/return pair with applied=0 and index=0.
This extends the earlier three-case and twenty-case observations to a larger
campaign, without held-out validation. Source inspection supports an unchecked
post-restoration assumption: an empty restoration can return normally, followed
by a first-entry-index accessor that requires a nonempty log and asserts. The
predicate identifies the immediate state. How that log became empty is still
unresolved; the paper's Bug 3 description does not supply that causal chain.
Also, the grammar does not require the two restore records to be the entry and
return of the same call, even when the audited witnesses have that shape.

### PRED: observation policy, evidence and comparison

PBFT's parser creates both Boolean-outcome observations only after a site is
visited; unvisited sites are unobserved. The old RedisRaft adapter instead
initializes every manifest outcome to false and marks occurring outcomes true.
This is an outcome-occurrence representation, not proof that an unexecuted C
condition evaluated false. The September 6 runner preserved it for reproducibility;
the original reason for differing from PBFT is not documented. Site-observed
RedisRaft PRED restores the PBFT observation policy and should be the primary
comparison. Neither the production default nor old results was rewritten here.
Other scope differences remain: PBFT excludes PropertyChecker oracle sites,
while the RedisRaft manifest contains harness/INFO sites. Matching observation
policy alone does not establish identical instrumentation scope across protocols.

The full manifest has 1,521 sites and 3,042 outcome features; IDs/locations and
33 instrumented source files were checked against collection provenance.
Site-observed selection uses the same occurrence records and native ranking;
both policies were established before this full run, not chosen using its
diagnosis scores.

Site-observed PRED's top condition is `PRED BRANCH redisraft/src/log.c:235:5 1`,
native importance 0.9157323850. The compound C condition checks a short payload
read, a short two-byte delimiter read, or an invalid CR/LF delimiter in
`pageReadEntry`. It gives a more specific implementation-level failure clue
than ISOLATION's first equality, but does not identify which clause failed or
why the bytes/offset became invalid. Its 1,605 assigned failures include 924
scored members: 914 RequestVote-decode and ten other diagnoses. It therefore
has 98.92% purity but covers 82.42% of the 1,109 scored RequestVote cases;
ISOLATION's top group has 79.16% purity and 100% coverage. This illustrates
the precision/fragmentation trade-off without mixing scoring denominators.

The second PRED predicate (`test_network_wrapper.c:407:5 0`, importance
0.9217657735) records exit from `n_wrapper->signal == 0` polling and assigns
471 failures. It mixes empty-log, restoration and other diagnoses; not every
PRED source condition explains a specific bug. Later selections include header
parsing, length/delimiter checks and CRC mismatch. The complete selected list,
source excerpts and counts are in the paired comparison artifacts.

Legacy PRED selects `rr->raft` in the INFO callback first (importance
0.9446505570), grouping 2,617 of 2,618 failures. Its near-perfect recall is
mainly merging, not evidence of effective multi-bug discrimination. PRED records
also lack timestamps: concatenated log position cannot establish a global
pre-crash/post-crash ordering.

### Thesis-ready interpretation of RQ1 and RQ2

RQ1 draft: “The RedisRaft case study supports separating the shared ISOLATION
analysis from protocol-specific observations. We added recovery and disk-access
events through typed protocol specifications while retaining ordered local
observations, predicate generation and statistical selection. Each predicate
was evaluated within a node lifetime; process tolerances aggregated matches
across nodes without comparing their local states directly. The unsuccessful
network-only expressiveness experiment indicates that a reusable analysis
framework still requires a semantically useful observation vocabulary.”

RQ2 draft: “On the 24,968-test RedisRaft campaign, extended ISOLATION grouped
2,618 recorded failures into five clusters. Evaluation on 1,609 complete
single-primary-diagnosis failures yielded B-cubed precision 68.03%, recall
95.86% and F1 79.58%, compared with 77.37%, 71.29% and 74.21% for site-observed
PRED. ISOLATION reduced same-diagnosis fragmentation from 30.64% to 0.92%,
while PRED retained higher precision and F0.5. Local observations supported
specific isolation of an empty-log restoration condition, but the dominant
ISOLATION cluster merged several failure mechanisms. The findings establish
a diagnosis-grouping trade-off on this campaign, rather than universal
superiority or recovery of independently validated root causes.”

The existing PBFT thesis example (PrePrepare -> ReplicaCommit with matching
view/sequence and differing operation) compares semantically related protocol
content. RedisRaft's scalar restoration/read/decode events mostly expose
storage/recovery state and shared execution paths. This provides a plausible
explanation for differing diagnostic specificity, not a controlled proof that
leader structure or crash faults make ISOLATION unsuitable. Both Raft and PBFT
use leaders/primaries; “leader-based versus PBFT” is not an adequate distinction.
Do not compare PBFT per-predicate classification F1 directly with RedisRaft
B-cubed partition F1. A quantitative cross-protocol claim requires compatible
metrics and label granularity.

Keep the original restoration vocabulary and read/decode extension as measured
variants, the unchanged shared algorithm, the site-observed primary baseline,
and all raw/provenance/exclusion evidence. Do not promote application events
as beneficial from the small ablation, claim all 13 paper bugs were evaluated,
present read/decode signatures as proven upstream causes, or use legacy PRED
alone to claim superiority. Nothing should be deleted to simplify the narrative.

The most direct missing ablation is a full-cohort original-restoration run with
one comparison (and ideally messages-only at the same bound), followed by an
independent campaign or held-out evaluation. This is a proposed next step, not
an experiment performed by this synthesis. A RedisRaft-only scoring sensitivity
and reporting per-diagnosis performance would clarify the influence of harness
failures and the dominant diagnosis. The full result remains one adaptively
developed campaign with no significance or generalization claim.

### Evidence, verification and reproduction

The native source snapshots, cohort/label/receipt hashes, selected memberships
and scores were verified in the completed analyses. The full PRED audit checked
all raw occurrence sets. The independent ISOLATION audit replayed twelve raw
witness cases across all five selected groups. This synthesis additionally
checks the five collection-built instrumentation source hashes and recalculates
B-cubed metrics from the saved group contingency table. Its fragmentation
arithmetic finds 5,971 split pairs out of 650,813 same-diagnosis pairs.

The analysis ran from commit 60e61eb9a91f7da77ca5acd765fbee0e3a8043b1 with a
dirty working tree; the commit alone is insufficient for reproduction. Use the
saved source snapshots/hashes. Raw data, labels, selected outputs and earlier
failed/incomplete runs are preserved. Exact collection and analysis commands,
Python/platform and binary hashes are in the linked metadata. This writing
task changes documentation and adds synthesis artifacts only.
''')
    for label,path in sources.items():
        parts.append(f'- {label}: {link(path)}')
    parts.append('\nCollection-built instrumentation references:\n')
    for name in instrumentation:
        parts.append(f'- {link(RAW / "provenance/built-source" / name, name)}')
    parts.append(f'\nPRED semantics: {link(ROOT / "src/protocols/pbft.py", "PBFT parser")}; {link(ROOT / "src/protocols/redisraft.py", "legacy RedisRaft parser")}; {link(ROOT / "results/redisraft-rq2-fresh-20260913/analyze.py", "site-observed replay")}.\n')
    parts.append(f'Synthesis generator: {link(Path(__file__))}. Machine-readable evidence: {link(args.out / "summary.json")}. Rebuild with this script and `--out NEW_DIRECTORY`; omit `--append-research` to avoid changing the narrative record.\n')
    narrative = '\n'.join(parts)
    summary = {
        'status': 'verified_evidence_synthesis',
        'created_at': datetime.now(timezone.utc).isoformat(),
        'source_artifacts': {k: {'path': str(v.resolve()), 'sha256': sha(v)} for k,v in sources.items()},
        'research_sha256_before': hashlib.sha256(original).hexdigest(),
        'cohort': iso['cohort'],
        'configuration': iso['configuration'],
        'methods': pred['methods'],
        'restoration_reference': {'partition': restore['partition'], 'selected': restore['selected'], 'comparison_bound': 2},
        'paper_bug_counts': labels['per_bug_scenarios'],
        'diagnosis_counts': labels['per_root_cause_scenarios'],
        'partition_supports': dict(support),
        'excluded_collection_cases': [{'iteration': x['iteration'], 'reasons': x['reasons']} for x in excluded],
        'raw_event_counts': collection['event_counts'],
        'native_collection_commands': {k: collection[k] for k in ('fuzzer_command','server_command')},
        'native_analysis_command': data['native_metadata']['command'],
        'binary_sha256': collection['build']['binary_sha256'],
        'verified_instrumentation_sources': instrumentation,
        'independent_metrics': metrics,
        'same_diagnosis_pairs': total_pairs,
        'split_same_diagnosis_pairs': total_pairs-together,
        'witnesses': data['raw_witness_audit']['raw_witnesses'],
        'limitations': pred['limitations'] + ['Full original-restoration versus extended comparison changes comparison bound as well as vocabulary.', 'Full instrumentation emits no LogApply, LogPersist or explicit snapshot-loading event.', 'Observation-policy parity with PBFT does not imply identical instrumentation scope.'],
        'research_section_text': narrative,
        'generator_sha256': sha(Path(__file__)),
    }
    args.out.mkdir(parents=True, exist_ok=False)
    (args.out / 'summary.json').write_text(json.dumps(summary, indent=2, ensure_ascii=False)+'\n',encoding='utf-8')
    if args.append_research:
        with research.open('ab') as stream:
            stream.write(('\n\n'+narrative+'\n').encode('utf-8'))
        assert research.read_bytes().startswith(original)
    print(json.dumps({'status':'complete','summary':str((args.out/'summary.json').resolve()),'research_appended':args.append_research,'words':len(narrative.split()),'metrics':metrics}))


if __name__ == '__main__':
    main()
