"""Bounded scheduler-event feasibility pilot; never fuzzes or mines full archives.

Frozen one-assertion grammar, run 2 development / run 5 evaluation. Labels are
multi-label. Balanced sample metrics are NOT prevalence estimates. No i.i.d. CIs.
"""
import argparse
import collections
import itertools
import json
import operator
import time
import tracemalloc
from pathlib import Path

from src.analysis.cache import build_predicates, OPERATORS_BY_TYPE
from src.protocols.redisraft import RedisRaftProtocol, _parse_events
from src.protocols.redisraft_evidence import digest, pred_features

TARGETS = ('first_log_index_assertion', 'log_entry_read')


def catalog():
    fields = [f for f in RedisRaftProtocol().get_fields() if f[1] != 'peers']
    types = sorted({f[0] for f in fields}, key=lambda t:t.__name__)
    result = []
    for l,r in itertools.product(types,repeat=2):
        result.append((l,r,None,None,None,f'{l.__name__}->{r.__name__}:exists'))
        for lf,rf in itertools.product([f for f in fields if f[0]==l],[f for f in fields if f[0]==r]):
            if lf[2] == rf[2]:
                for op in OPERATORS_BY_TYPE[lf[2]]:
                    result.append((l,r,lf[1],rf[1],op,f'{l.__name__}->{r.__name__}:{lf[1]} {op.__name__} {rf[1]}'))
    return result


def evaluate(events, grammar):
    p=RedisRaftProtocol()
    messages=_parse_events(events)
    true=set()
    observed=set()
    for node in range(3):
        active=collections.defaultdict(list)
        for l,r,lf,rf,op,name in grammar:
            active[l,r].append((lf,rf,op,name))
        previous=[]
        for current in p.filter_messages(messages,node):
            for left in previous:
                key=(type(left),type(current))
                remaining=[]
                for lf,rf,op,name in active[key]:
                    observed.add(name)
                    if op is None or op(getattr(left,lf),getattr(current,rf)):
                        true.add(name)
                    else:
                        remaining.append((lf,rf,op,name))
                active[key]=remaining
            previous.append(current)
    return true,observed


def metrics(rows, target, selected):
    positives=[r for r in rows if target in r['families']]
    hits=[r for r in rows if r['id'] in selected]
    tp=sum(target in r['families'] for r in hits)
    fp=len(hits)-tp;fn=len(positives)-tp;tn=len(rows)-tp-fp-fn
    failures=[r for r in hits if r['outcome']=='observed_target_crash']
    return dict(n=len(rows),support=len(positives),tp=tp,fp=fp,fn=fn,tn=tn,
        family_precision=tp/len(hits) if hits else None,
        family_recall=tp/len(positives) if positives else None,
        binary_failure_precision=len(failures)/len(hits) if hits else None,
        failure_cluster_purity=tp/len(failures) if failures else None,
        balanced_accuracy=((tp/len(positives))+(tn/(len(rows)-len(positives))))/2 if positives and len(rows)>len(positives) else None)


def rank(train,target,feature_sets):
    best=None
    for name,ids in sorted(feature_sets.items()):
        m=metrics(train,target,ids)
        # Development selection fixed in advance: balanced accuracy, minimum 10 hits.
        if m['tp']+m['fp']<10 or m['balanced_accuracy'] is None:
            continue
        score=m['balanced_accuracy']
        if best is None or score>best[0]:
            best=(score,name,ids,m)
    return best


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--audit',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--estimate-only',action='store_true')
    args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=False)
    samples=[]
    for run in ((2,) if args.estimate_only else (2,5)):
        for path in sorted((args.audit/'samples'/f'run_{run}').glob('iter_*')):
            row=json.loads((path/'derived.json').read_text())
            row['id']=f'run_{run}/{path.name}'
            row['path']=path
            samples.append(row)
    train_all=[r for r in samples if r['campaign']=='run_2']
    tracemalloc.start();start=time.perf_counter()
    full,_=build_predicates(RedisRaftProtocol())
    build_seconds=time.perf_counter()-start
    _,peak=tracemalloc.get_traced_memory();tracemalloc.stop()
    grammar=catalog()
    pilot=[]
    for category in ('first','read','contrast','mixed'):
        row=next(r for r in train_all if r['sample_category']==category)
        events=json.loads((row['path']/'trace.json').read_bytes())['event_trace']['Events']
        start=time.perf_counter();truth,observed=evaluate(events,grammar);elapsed=time.perf_counter()-start
        messages=_parse_events(events);pairs=0;predicate_visits=0
        grouped=collections.Counter((x.typeL,x.typeR) for x in full)
        for node in range(3):
            msgs=RedisRaftProtocol().filter_messages(messages,node)
            for i,m in enumerate(msgs):
                for l in msgs[:i]:
                    pairs+=1;predicate_visits+=grouped[type(l),type(m)]
        pilot.append(dict(id=row['id'],category=category,events=len(events),selected_events=len(messages),pairs=pairs,
                          full_grammar_max_visits=predicate_visits,bounded_seconds=elapsed,
                          sparse_bytes=len(json.dumps(sorted(truth)))))
    mean=sum(r['bounded_seconds'] for r in pilot)/len(pilot)
    estimate=dict(grammar=len(grammar),full_grammar=len(full),full_build_seconds=build_seconds,
                  full_catalog_tracemalloc_peak_bytes=peak,measurements=pilot,
                  bounded_sample_seconds_linear=mean*len(samples),bounded_100000_seconds_linear=mean*100000,
                  sparse_100000_bytes_linear=sum(r['sparse_bytes'] for r in pilot)/len(pilot)*100000,
                  limitations='Four episodes, warm process; not a full mining runtime measurement. Exhaustive visits are upper bounds before early removal. No full mining authorized.')
    (args.out/'estimate.json').write_text(json.dumps(estimate,indent=2))
    print(json.dumps(estimate),flush=True)
    if args.estimate_only:
        return
    del full
    # An estimate must exist before traversing the bounded sample.
    train_hashes={r['choices_hash'] for r in train_all}
    train_events={r.get('event_hash') for r in train_all}
    excluded=[];rows=[];sets=collections.defaultdict(set);predsets=collections.defaultdict(set)
    manifests={}
    for run in (2,5):
        obj=json.loads((args.audit/f'run_{run}_predicates.json').read_text())
        manifests[run]=obj if isinstance(obj,list) else obj['predicates']
    if digest(manifests[2])!=digest(manifests[5]):
        raise ValueError('PRED manifests differ: do not pool baseline vocabulary')
    seen={run:{'choices':set(),'events':set()} for run in ('run_2','run_5')}
    start=time.perf_counter()
    invalid_pred=collections.Counter()
    with (args.out/'features.jsonl').open('w') as f:
        for r in samples:
            reason=list(r['exclusions'])
            if r['campaign']=='run_5' and (r['choices_hash'] in train_hashes or r.get('event_hash') in train_events):
                reason.append('exact_train_schedule_or_event_duplicate')
            group=seen[r['campaign']]
            if r['choices_hash'] in group['choices'] or r.get('event_hash') in group['events']:
                reason.append('within_campaign_exact_duplicate')
            if reason:
                excluded.append({'id':r['id'],'reasons':reason});continue
            group['choices'].add(r['choices_hash']);group['events'].add(r.get('event_hash'))
            events=json.loads((r['path']/'trace.json').read_bytes())['event_trace']['Events']
            truth,observed=evaluate(events,grammar)
            pred,unknown=pred_features((r['path']/'log').read_bytes(),manifests[int(r['campaign'][-1])])
            invalid_pred.update(unknown)
            for name in truth:sets[name].add(r['id'])
            for name in pred:predsets[name].add(r['id'])
            rows.append(r)
            f.write(json.dumps({'id':r['id'],'families':r['families'],'true':sorted(truth),'observed':sorted(observed),'pred':sorted(pred)})+'\n')
    train=[r for r in rows if r['campaign']=='run_2'];test=[r for r in rows if r['campaign']=='run_5']
    baselines={}
    for field in ('event_count','message_count','deliver_count','duration_ms'):
        for threshold in sorted({r[field] for r in train}):
            for direction in ('le','gt'):
                baselines[f'{field} {direction} {threshold}']={r['id'] for r in rows if getattr(operator,direction)(r[field],threshold)}
    results=[]
    for target in TARGETS:
        for group,features in [('scheduler_predicate',sets),('size_baseline',baselines),('PRED_baseline',predsets)]:
            best=rank(train,target,features)
            if best is None:continue
            _,name,ids,development=best
            results.append(dict(target=target,group=group,feature=name,development=development,
                                evaluation=metrics(test,target,ids),
                                exclusive_evaluation=metrics([r for r in test if not all(t in r['families'] for t in TARGETS)],target,ids)))
    summary=dict(version='rr-pilot-v2-single-assert',selection_sha256=digest(json.loads((args.audit/'selection.json').read_text())),
                 elapsed_seconds=time.perf_counter()-start,train=len(train),test=len(test),excluded=excluded,
                 invalid_pred=dict(invalid_pred),pred_manifest_hash=digest(manifests[2]),results=results,
                 uncertainty='Descriptive campaign transfer only: two dependent adaptive campaigns; no independent-episode confidence intervals or significance claims. Unknown lineage remains.',
                 prefix_analysis='Unavailable: no verified common epoch linking untimestamped event trace to first implementation failure. Post-failure leakage cannot be ruled out.')
    (args.out/'summary.json').write_text(json.dumps(summary,indent=2))
    print(json.dumps(summary),flush=True)


if __name__=='__main__':
    main()
