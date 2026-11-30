"""Fixed-seed raw sample: label replay and independent selected pair witnesses.

Uses production receipt parsing, but an occurrence-pair reference independent of
the production evaluator. Reusing the labeller tests replay, not label accuracy.
"""
from collections import Counter, defaultdict
from datetime import datetime, timezone
import copy
import importlib.util
import json
from pathlib import Path
import random
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from scripts import label_redisraft as labeller
from src.analysis.cache import build_predicates
from src.protocols.redisraft_local_v5 import LocalAugmentedProtocol, read_local_events, project_local_events
from audit import BASE, OUT, gold_labels, jsonl, read, sha


def witness(streams, pred, tolerance):
    observed_nodes, true_nodes, examples = set(), set(), []
    for (node, boot), stream in sorted(streams.items()):
        lefts = []
        prefix = {}
        for right_event in stream:
            right = copy.copy(right_event)
            right.peers = prefix.get(right_event, set()) | right_event.peers
            for left_event in lefts:
                if not isinstance(left_event, pred.typeL) or not isinstance(right, pred.typeR):
                    continue
                left = copy.copy(left_event)
                left.peers = prefix[left_event]
                if len(left.peers) < pred.threshold:
                    continue
                observed_nodes.add(node)
                if all(a.op(getattr(left,a.fieldL),getattr(right,a.fieldR)) for a in pred.assertions):
                    if node not in true_nodes:
                        seq = right.raw_event['receive_seq']
                        nulls = [e.raw_event['receive_seq'] for e in stream
                                 if type(e).__name__=='LogDecode' and e.phase==1 and e.outcome==0
                                 and e.raw_event['receive_seq'] < seq]
                        examples.append(dict(node=node,boot=boot,left=left.raw_event,right=right.raw_event,
                                             preceding_decode_null_sequences=nulls))
                    true_nodes.add(node)
                    break
            prefix[right_event] = right.peers
            lefts.append(right_event)
    return bool(observed_nodes), len(true_nodes)>tolerance, examples


def main():
    run = BASE/'read-decode-one-comparison-20260916/run'
    rows = {f"run_{r['run']}/iter_{r['iteration']:05d}":r for r in jsonl(run/'labels.jsonl')}
    gold, _ = gold_labels(rows)
    strata = defaultdict(list)
    for name,r in rows.items():
        strata[gold.get(name, 'excluded_'+r['review_status'] if r['failure_detected'] else 'success')].append(name)
    rng = random.Random(20260918)
    sample = set()
    for label, names in sorted(strata.items()):
        sample.update(rng.sample(sorted(names),min(len(names),20 if label=='success' or label.startswith('excluded_') else 3)))
    groups = read(run/'groups.json')
    for g in groups:
        sample.update(rng.sample(g['members'],min(3,len(g['members']))))
    catalog = read(run/'predicates.json')
    chosen = [x[1] for x in re.findall(r'^([\d.eE+\-]+) (.+) \(f_true:',
                       (run/'isolation.log').read_text(encoding='utf-8'),re.M)]
    selected_indices = [catalog.index(p) for p in chosen]
    saved = {}
    for r in jsonl(run/'observations.jsonl.gz'):
        # Include all observed successes matching the leading predicate.
        if r['successful'] and selected_indices[0] in r['true']:
            sample.add(r['name'])
        if r['name'] in sample:
            saved[r['name']] = r
    assert set(saved)==sample
    pred_path = BASE/'pred-comparison-20260916-full/pred-current'
    pred_catalog = read(pred_path/'predicates.json')
    pred_saved = {r['name']:r for r in jsonl(pred_path/'observations.jsonl') if r['name'] in sample}
    predicate_objects = {str(p):p for p in build_predicates(LocalAugmentedProtocol(),max_assertions=1)[0]}
    raw_root = Path(read(run/'metadata.json')['data_dir'])
    hashes = read(BASE/'validation.json')['receipt_sha256']
    checked = []
    for name in sorted(sample):
        row = rows[name]
        raw = {}
        for kind, info in row['files'].items():
            path = raw_root/info['member']
            assert sha(path)==info['sha256'],str(path)
            if kind in ('log','status.json'):
                raw[kind] = path.read_bytes()
        text = raw['log'].decode('utf-8',errors='replace')
        status = json.loads(raw['status.json'])
        reports = [labeller.analyze_report(r) for r in labeller.parse_log(text)] if labeller.FAIL.search(text) else []
        findings = labeller.scenario_root_cause_findings(reports,status,bool(labeller.FAIL.search(text)))
        assert findings == row['root_cause_findings'], ('label_replay', name)
        assert sorted({f['bug_id'] for r in reports for f in r['findings']}) == row['bug_ids']
        assert labeller.scenario_failure_labels(reports,status,bool(labeller.FAIL.search(text))) == row['failure_labels']
        raw_pred = set(re.findall(r'^PRED \S+ \S+ [01][ \t]*$',text,re.M))
        raw_pred = {p.strip() for p in raw_pred}
        assert raw_pred=={pred_catalog[i] for i in pred_saved[name]['true']}, ('pred_replay',name)
        inbox = raw_root/'0'/f"tlc_{row['iteration']}.receipts"
        streams = project_local_events(read_local_events(inbox,row['iteration'],hashes[str(row['iteration'])]),'read-decode')
        witnesses = []
        for j,expression in zip(selected_indices,chosen):
            base, tolerance = expression.rsplit(' > ',1)
            observed,true,examples = witness(streams,predicate_objects[base.strip('"')],int(tolerance))
            assert observed == (j in saved[name]['observed']) and true == (j in saved[name]['true']), (name,expression)
            witnesses.append(dict(predicate=expression,observed=observed,true=true,examples=examples))
        checked.append(dict(name=name,diagnosis=gold.get(name),review_status=row['review_status'],
            failure_detected=row['failure_detected'],log=str(raw_root/row['files']['log']['member']),
            log_sha256=row['files']['log']['sha256'],
            interleaved=any(w['interleaved'] for r in reports for w in r['stacks']),
            selected_predicate_checks=witnesses))
        if len(checked)%20==0:
            print(f'{len(checked)}/{len(sample)} raw samples verified',flush=True)
    summary = dict(status='passed',seed=20260918,cases=len(checked),
                   failures=sum(r['failure_detected'] for r in checked),
                   selected_predicate_evaluations=len(checked)*len(chosen),
                   sample_strata=dict(Counter(r['diagnosis'] or ('excluded_'+r['review_status'] if r['failure_detected'] else 'success') for r in checked)),
                   first_match_after_decode_null=sum(bool(r['selected_predicate_checks'][0]['examples']) and
                       all(w['preceding_decode_null_sequences'] for w in r['selected_predicate_checks'][0]['examples']) for r in checked),
                   completed_at=datetime.now(timezone.utc).isoformat(),script_sha256=sha(Path(__file__)),
                   limit='Stratified and targeted replay, not an unbiased label-accuracy estimate; production receipt parser and labeller reused.',
                   checked=checked)
    (OUT/'raw-check.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in summary.items() if k!='checked'},indent=2))


if __name__=='__main__':
    main()
