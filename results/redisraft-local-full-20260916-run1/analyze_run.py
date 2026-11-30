"""Stream saved observations to verify native selections and score diagnoses.

This reuses the established RQ2 label/score helpers, never loads the full
cases-by-candidates matrix, and refuses to overwrite an analysis directory.
"""
import argparse
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
spec = importlib.util.spec_from_file_location('rq2_helpers', ROOT/'results/redisraft-rq2-fresh-20260913/analyze.py')
a = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a)
from src.analysis.rq2_metrics import partition_metrics, fscore


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    path, out = args.run.resolve(), args.out.resolve()
    out.mkdir(exist_ok=False)
    metadata = a.read(path/'metadata.json')
    assert metadata['status'] == 'complete'
    for relative in ('src/analysis/fault_localization.py','scripts/main.py'):
        assert metadata['source_sha256'][relative] == a.sha(ROOT/relative)
    summary = a.read(path/'summary.json')
    labels = {}
    with (path/'labels.jsonl').open(encoding='utf-8') as stream:
        for line in stream:
            row = json.loads(line)
            labels[f"run_{row['run']}/iter_{row['iteration']:05d}"] = row
    names = []
    with (path/'cohort.jsonl').open(encoding='utf-8') as stream:
        for line in stream:
            row = json.loads(line)
            if not row['exclusions']:
                names.append(row['name'])
    run = dict(path=path,summary=summary,names=names,rows=[labels[n] for n in names],
        success=np.array([labels[n]['classification']=='no_recorded_failure' for n in names]),
        groups=a.read(path/'groups.json'),log=(path/'isolation.log').read_text(encoding='utf-8'))
    assert len(names) == len(set(names)) == summary['selected']
    selections = a.selections(run)
    catalog = a.read(path/'predicates.json')
    selected_indices = [catalog.index(s['predicate']) for s in selections]
    selected_lookup = {index:j for j,index in enumerate(selected_indices)}
    truth = np.zeros((len(names),len(selections)),dtype=bool)
    observed = np.zeros_like(truth)
    observation_path = path/(metadata.get('observations_file') or 'observations.jsonl')
    opener = gzip.open if observation_path.suffix=='.gz' else open
    count = 0
    with opener(observation_path,'rt',encoding='utf-8') as stream:
        for i,line in enumerate(stream):
            row = json.loads(line)
            assert row['name']==names[i] and row['successful']==bool(run['success'][i])
            true_set, observed_set = set(row['true']), set(row['observed'])
            assert true_set <= observed_set
            assert all(0<=j<len(catalog) for j in observed_set)
            for j in true_set & selected_lookup.keys():truth[i,selected_lookup[j]]=True
            for j in observed_set & selected_lookup.keys():observed[i,selected_lookup[j]]=True
            count += 1
            if count%1000==0:print(f'Verified observations {count}/{len(names)}',flush=True)
    assert count==len(names)
    remaining = ~run['success'].copy()
    name_array = np.array(names)
    for j,(selection,group) in enumerate(zip(selections,run['groups'])):
        t,o=truth[:,j],observed[:,j]
        mask=remaining&t
        assert set(name_array[mask])==set(group['members'])
        ft,ff=int(mask.sum()),int((remaining&o&~t).sum())
        st,sf=int((run['success']&t).sum()),int((run['success']&o&~t).sum())
        assert (ft,ff,st,sf)==tuple(selection[k] for k in ('assigned_failures','remaining_false_failures','successful_true','successful_false'))
        increase=ft/(ft+st)-(ft+ff)/(ft+ff+st+sf)
        importance=0 if ft==1 or remaining.sum()==1 else 2/(1/increase+math.log(int(remaining.sum()))/math.log(ft))
        assert math.isclose(importance,selection['importance'],abs_tol=1e-12)
        remaining &= ~mask
    assert sorted(name_array[remaining])==summary['unassigned']
    gold,excluded=a.partition_labels(run)
    metrics=partition_metrics([g['members'] for g in run['groups']],gold)
    metrics['bcubed']['f0_5']=fscore(metrics['bcubed']['precision'],metrics['bcubed']['recall'],.5)
    # Independently compute B3 by explicit per-case cluster intersections.
    membership={n:g['group'] for g in run['groups'] for n in g['members']}
    clusters=defaultdict(list)
    for n in gold:clusters[('group',membership[n]) if n in membership else ('unassigned',n)].append(n)
    support=Counter(gold.values())
    p=r=0.0
    unsplit=0
    for members in clusters.values():
        counts=Counter(gold[n] for n in members)
        for n in members:
            common=counts[gold[n]]
            p+=common/len(members)
            r+=common/support[gold[n]]
        unsplit+=sum(n*(n-1)//2 for n in counts.values())
    pairs=sum(n*(n-1)//2 for n in support.values())
    if gold:
        p/=len(gold);r/=len(gold)
        assert math.isclose(p,metrics['bcubed']['precision'],abs_tol=1e-12)
        assert math.isclose(r,metrics['bcubed']['recall'],abs_tol=1e-12)
    if pairs:assert math.isclose(1-unsplit/pairs,metrics['fragmentation_rate'],abs_tol=1e-12)
    arrays=a.label_arrays(run)
    with (out/'selected-scores.csv').open('w',newline='',encoding='utf-8') as stream:
        writer=None
        for j,(selection,group) in enumerate(zip(selections,run['groups'])):
            members=set(group['members'])
            assigned=np.array([n in members for n in names])
            for (axis,label),(positive,known) in arrays.items():
                for scope,pred,domain in [('assigned_group',assigned,np.ones(len(names),dtype=bool)),('standalone_all_runs',truth[:,j],np.ones(len(names),dtype=bool)),('standalone_failure_only',truth[:,j],~run['success'])]:
                    if not np.any(positive&domain):continue
                    row=dict(rank=selection['rank'],predicate=selection['predicate'],importance=selection['importance'],axis=axis,label=label,scope=scope,**a.score(pred[domain],positive[domain],known[domain]))
                    if writer is None:writer=csv.DictWriter(stream,fieldnames=list(row));writer.writeheader()
                    writer.writerow(row)
    result=dict(summary=summary,partition=metrics,excluded_from_partition=excluded,
        primary_supports=dict(support),selected=selections,
        groups=[dict(group=g['group'],size=len(g['members']),primary_diagnoses=dict(Counter(gold[n] for n in g['members'] if n in gold)),all_diagnoses=dict(Counter(d for n in g['members'] for d in labels[n]['root_cause_labels']))) for g in run['groups']],
        limits=['Diagnosis labels describe failure manifestations, not independently repaired defects.',
                'Full recordings include diagnostic callbacks; post-failure signatures are valid for clustering but not proof of upstream causality.'])
    a.save(out/'results.json',result)
    a.save(out/'verification.json',dict(status='passed',cases=count,native_groups_counts_scores_verified=True,
        independent_partition_verified=True,labels_used_for_selection=False,
        script_sha256=a.sha(Path(__file__)),helpers_sha256=a.sha(Path(a.__file__))))
    print(json.dumps(dict(groups=summary['groups'],failures=summary['failed'],n=metrics['n'],bcubed=metrics['bcubed'],fragmentation=metrics['fragmentation_rate']),indent=2))


if __name__=='__main__':main()
