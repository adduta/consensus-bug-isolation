"""Independent partition arithmetic and selected-predicate raw witnesses."""
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
import copy
import csv
import hashlib
import itertools
import json
import math
import re
import sys

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[2]
sys.path.insert(0, str(ROOT))
from src.analysis.cache import build_predicates
from src.protocols.redisraft_local_v5 import LocalAugmentedProtocol, read_local_events, project_local_events


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def main():
    run = BASE/'run'
    result = read(BASE/'analysis/results.json')
    final = read(BASE/'final-results.json')
    metadata = read(run/'metadata.json')
    verification = read(BASE/'analysis/verification.json')
    assert metadata['status'] == 'complete' and verification['status'] == 'passed'
    assert metadata['max_comparisons'] == 1 and metadata['workers'] == 6
    assert final['partition'] == result['partition']
    rows = {f"run_{r['run']}/iter_{r['iteration']:05d}": r
            for r in map(json.loads, (run/'labels.jsonl').read_text().splitlines())}
    assert len(rows) == 24968
    assert sum(r['failure_detected'] for r in rows.values()) == 2618
    gold = {}
    excluded = Counter()
    for name, row in rows.items():
        if not row['failure_detected']:
            continue
        primary = {f['label'] for f in row['root_cause_findings']
                   if f['role'] == 'primary' and f['confidence'] in ('confirmed', 'supported')}
        if row['review_status'] not in ('confirmed', 'supported'):
            excluded['incomplete_diagnosis'] += 1
        elif len(primary) != 1:
            excluded['zero_or_multiple_primary_diagnoses'] += 1
        else:
            gold[name] = primary.pop()
    groups = read(run/'groups.json')
    membership = {name: g['group'] for g in groups for name in g['members']}
    assert len(membership) == sum(len(g['members']) for g in groups) == 2618
    assert set(membership) == {n for n,r in rows.items() if r['failure_detected']}
    cluster_size = Counter(membership[n] for n in gold)
    intersections = Counter((membership[n], label) for n,label in gold.items())
    supports = Counter(gold.values())
    precision = sum(intersections[membership[n], label]/cluster_size[membership[n]] for n,label in gold.items())/len(gold)
    recall = sum(intersections[membership[n], label]/supports[label] for n,label in gold.items())/len(gold)
    f1 = 2*precision*recall/(precision+recall)
    f05 = 1.25*precision*recall/(.25*precision+recall)
    # Enumerate individual same-label pairs, independently of the aggregate formula.
    label_members = defaultdict(list)
    for n,label in gold.items():
        label_members[label].append(n)
    same_pairs = split_pairs = 0
    for members in label_members.values():
        for a,b in itertools.combinations(members,2):
            same_pairs += 1
            split_pairs += membership[a] != membership[b]
    fragmentation = split_pairs/same_pairs
    measures = dict(precision=precision,recall=recall,f1=f1,f0_5=f05)
    for key,value in measures.items():
        assert math.isclose(value,result['partition']['bcubed'][key],abs_tol=1e-12)
    assert math.isclose(fragmentation,result['partition']['fragmentation_rate'],abs_tol=1e-12)
    assert dict(excluded) == result['excluded_from_partition']
    for relative in ('cohort.jsonl','labels.jsonl','receipt-validation.json'):
        assert (run/relative).read_bytes() == (BASE.parent/'restoration'/relative).read_bytes()
    for relative, expected in metadata['source_sha256'].items():
        assert hashlib.sha256((ROOT/relative).read_bytes()).hexdigest() == expected
    with (BASE/'analysis/selected-scores.csv').open(newline='',encoding='utf-8') as stream:
        scores = list(csv.DictReader(stream))
    assert {int(r['rank']) for r in scores} == set(range(1,6))
    for row in scores:
        assert row['predicate'] == result['selected'][int(row['rank'])-1]['predicate']
        assert math.isclose(float(row['importance']),result['selected'][int(row['rank'])-1]['importance'],abs_tol=1e-12)

    predicates,_ = build_predicates(LocalAugmentedProtocol(),max_assertions=1)
    lookup = {str(p):p for p in predicates}
    hashes = read(BASE.parent/'validation.json')['receipt_sha256']
    witnesses = []
    for group, selected in zip(groups,result['selected']):
        targets = {}
        for name in sorted(group['members']):
            if name in gold:
                targets.setdefault(gold[name],name)
        if group['group'] == 1:
            desired = ('redisraft_requestvote_last_log_entry_decode_failure',
                       'redisraft_restore_log_entry_decode_failure',
                       'redisraft_post_restore_empty_log_index_failure',
                       'redisraft_apply_log_entry_decode_failure')
            targets = {label:targets[label] for label in desired}
        expression = selected['predicate']
        assert expression.endswith(' > 0')
        pred = lookup[expression.split('"')[1]]
        for label,name in targets.items():
            row = rows[name]
            raw = Path(metadata['data_dir'])
            directory = (raw/row['files']['status.json']['member']).with_name(f"tlc_{row['iteration']}.receipts")
            streams = project_local_events(read_local_events(directory,row['iteration'],hashes[str(row['iteration'])]),'read-decode')
            found = None
            for (node,boot), events in sorted(streams.items()):
                seen = {}
                for event in events:
                    right = copy.copy(event)
                    right.peers = seen.get(event,set()) | event.peers
                    for previous,senders in seen.items():
                        if not isinstance(previous,pred.typeL) or not isinstance(event,pred.typeR) or len(senders)<pred.threshold:
                            continue
                        left = copy.copy(previous)
                        left.peers = senders
                        if all(a.eval(left,right) for a in pred.assertions):
                            sequence = right.raw_event['receive_seq']
                            preceding_nulls = [e.raw_event for e in events
                                if type(e).__name__ == 'LogDecode' and e.phase == 1 and e.outcome == 0
                                and e.raw_event['receive_seq'] < sequence]
                            nearby = [e.raw_event for e in events if abs(e.raw_event['receive_seq']-sequence)<=4]
                            found = dict(node=node,boot=boot,left=left.raw_event,right=right.raw_event,
                                left_senders=sorted(senders),right_senders=sorted(right.peers),
                                earlier_decode_null_returns=preceding_nulls,nearby_events=nearby)
                            break
                    seen[event] = right.peers
                    if found:
                        break
                if found:
                    break
            assert found,(name,expression)
            log_bytes = (raw/row['files']['log']['member']).read_bytes()
            assert hashlib.sha256(log_bytes).hexdigest() == row['files']['log']['sha256']
            lines = log_bytes.decode('utf-8',errors='replace').splitlines()
            excerpts = []
            for finding in row['root_cause_findings']:
                line = finding.get('stack_line')
                if isinstance(line,int):
                    excerpts.append(dict(finding=finding,lines=lines[max(0,line-3):line+8]))
            info_evidence = [dict(line=i+1,text=line) for i,line in enumerate(lines)
                if re.search(r'redisraftInfo|RedisRaftInfo|crash report|BUG REPORT START|LogGet|pageReadEntry',line,re.I)][:20]
            witnesses.append(dict(rank=group['group'],name=name,primary_diagnosis=label,predicate=expression,
                witness=found,diagnostic_stack_excerpts=excerpts,log_diagnostic_markers=info_evidence))
    output = dict(status='passed',checked_at=datetime.now(timezone.utc).isoformat(),cases=24968,
        partition_cases=len(gold),independent_metrics=measures,fragmentation=fragmentation,
        same_diagnosis_pairs=same_pairs,split_pairs=split_pairs,excluded=dict(excluded),
        cohort_labels_and_receipt_hashes_identical_to_restoration=True,
        current_sources_match_run_snapshot=True,selected_scores_csv_ranks_and_importance_verified=True,
        raw_witnesses=witnesses,
        temporal_limit='A preceding decode NULL return is an observed local result, not on its own proof of a fatal crash. Log markers do not timestamp the local stream. Diagnostic callbacks can occur after a failure and inherit context; no global ordering or upstream causality is established here.')
    with (BASE/'completion-audit.json').open('x',encoding='utf-8') as stream:
        json.dump(output,stream,indent=2)
    print(json.dumps({k:v for k,v in output.items() if k not in ('raw_witnesses',)},indent=2))
    print(json.dumps([dict(rank=w['rank'],name=w['name'],label=w['primary_diagnosis'],
        left=w['witness']['left'].get('local'),right=w['witness']['right'].get('local'),
        right_seq=w['witness']['right']['receive_seq'],
        earlier_nulls=len(w['witness']['earlier_decode_null_returns'])) for w in witnesses],indent=2))


if __name__ == '__main__':
    main()
