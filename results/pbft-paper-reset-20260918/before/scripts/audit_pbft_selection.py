"""Post-hoc candidate and greedy-selection audit. Labels never alter selection."""
import argparse
from collections import Counter,defaultdict
import hashlib
import json
import re
from pathlib import Path
import sys
import time

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.analysis.fault_localization import Aggregation
from scripts.compare_pbft_full import save,sha


def native(ft,fo,st,so,total):
    a=Aggregation()
    a.failure_true=range(int(ft));a.failure_false=range(int(fo-ft))
    a.successful_true_count=int(st);a.successful_false_count=int(so-st)
    inc=a.increase()
    return (a.importance(total) if inc>0 else 0.0,inc,a.failure(),a.context())


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args();out=args.out.resolve();out.mkdir(parents=True,exist_ok=False)
    start=time.monotonic()
    rows=json.loads((args.run/'cohort.json').read_text());names=json.loads((args.run/'predicates.json').read_text())
    result=json.loads((args.run/'fixed-groups.json').read_text())
    failures=[r for r in rows if not r['successful']];path_id={r['path']:i for i,r in enumerate(failures)}
    nf=len(failures);nb=len(names);width=nb*4
    ft=np.zeros((nf,width),dtype=bool);fo=np.zeros((nf,nb),dtype=bool)
    st=np.zeros(width,dtype=np.int64);so=np.zeros(nb,dtype=np.int64)
    pops=np.array([x.bit_count() for x in range(16)],dtype=np.uint8)
    profiles=defaultdict(list);by_types=defaultdict(lambda:Counter())
    for i,row in enumerate(rows):
        with np.load(args.run/'observations'/f'fixed-{i:04d}.npz') as data:
            obs=data['observed']!=0;counts=pops[data['true']]
        truth=(counts[:,None]>np.arange(4)).reshape(-1)
        if row['successful']:
            st+=truth;so+=obs
        else:
            j=path_id[row['path']];ft[j]=truth;fo[j]=obs
            signature=hashlib.sha256(np.packbits(obs).tobytes()+counts.tobytes()).hexdigest()
            profiles[signature].append(j)
        if (i+1)%700==0:print(f'Loaded {i+1}/{len(rows)}',flush=True)
    fcounts=ft.sum(axis=0);ocounts=np.repeat(fo.sum(axis=0),4);scounts=np.repeat(so,4)
    initial=np.array([native(f,o,s,ss,nf) for f,o,s,ss in zip(fcounts,ocounts,st,scounts)])
    assert abs(initial[result['groups'][0]['key'],0]-result['groups'][0]['importance'])<1e-12
    labels=sorted({label for row in failures for label in row['thesis_labels']})
    picked={g['key']:i+1 for i,g in enumerate(result['groups'])}
    selected_names={name for name in picked}
    def description(k):
        return f'"{names[k//4]}" > {k%4}'
    def details(k,label=None):
        answer=dict(key=int(k),predicate=description(k),selected_group=picked.get(k),
            failed_true=int(fcounts[k]),passed_true=int(st[k]),failed_observed=int(ocounts[k]),
            passed_observed=int(scounts[k]),importance=float(initial[k,0]),increase=float(initial[k,1]),
            failure_probability=float(initial[k,2]),context=float(initial[k,3]),
            initial_rank=1+int(np.count_nonzero(initial[:,0]>initial[k,0])))
        hits=[failures[i]['path'] for i in np.flatnonzero(ft[:,k])]
        answer['hits_by_selected_group']=[dict(group=i+1,count=len(set(hits)&set(g['assigned'])))
                                         for i,g in enumerate(result['groups']) if set(hits)&set(g['assigned'])]
        if label:
            positives=np.array([label in row['thesis_labels'] for row in failures])
            tp=int(np.count_nonzero(ft[:,k]&positives));support=int(positives.sum())
            p=tp/int(fcounts[k]) if fcounts[k] else 0;r=tp/support
            answer.update(diagnosis=label,tp=tp,support=support,precision=p,recall=r,
                          f1=2*p*r/(p+r) if p+r else 0)
        return answer
    candidates={};eligible_candidates={};tracked={g['key'] for g in result['groups'][:8]}
    for label in labels:
        positive=np.array([label in row['thesis_labels'] for row in failures])
        tp=ft[positive].sum(axis=0)
        f1=2*tp/(positive.sum()+fcounts)
        order=np.lexsort((np.arange(width),-initial[:,0],-f1))
        top=[];seen=set()
        for k in order:
            signature=np.packbits(ft[:,k]).tobytes()
            if signature in seen:continue
            seen.add(signature);top.append(details(int(k),label));tracked.add(int(k))
            if len(top)==5:break
        candidates[label]=top
        eligible=[];seen=set()
        for k in order:
            if initial[k,1]<=0:continue
            signature=np.packbits(ft[:,k]).tobytes()
            if signature in seen:continue
            seen.add(signature);eligible.append(details(int(k),label));tracked.add(int(k))
            if len(eligible)==5:break
        eligible_candidates[label]=eligible
    historical=[
        ('quorum','Predicate(at least 2 ViewChange -> NewView where new_view_no gt new_view_no)',0,'Quorum Stall'),
        ('operation','Predicate(at least 1 PrePrepare -> ReplicaCommit where view_no eq view_no, seq_no eq seq_no, operation_first ne operation_first)',0,'Operation Corruption'),
        ('newview_preprepare','Predicate(at least 1 NewView -> PrePrepare where peers ne peers)',3,'Quorum Stall'),
        ('commit','Predicate(at least 1 ReplicaCommit -> Commit where view_no ne view_no, seq_no gt seq_no)',3,'View-Change Fault')]
    historic={}
    for key,predicate,tol,label in historical:
        k=names.index(predicate)*4+tol;tracked.add(k);historic[key]=details(k,label)
    save(out/'candidate-quality.json',candidates)
    save(out/'eligible-candidate-quality.json',eligible_candidates)
    save(out/'historical-predicates.json',historic)
    remaining=np.ones(nf,dtype=bool);available=np.ones(width,dtype=bool);traces=[]
    cf=fcounts.copy();co=ocounts.copy()
    for iteration,g in enumerate(result['groups'],1):
        total=int(remaining.sum())
        def eligible_score(k,f,o,s,ss):
            if not available[k]:return -1
            value,inc,_,_=native(f,o,s,ss,total)
            return value if inc>0 else -1
        scores=np.array([eligible_score(k,f,o,s,ss)
                         for k,(f,o,s,ss) in enumerate(zip(cf,co,st,scounts))])
        best=int(np.argmax(scores));assert best==g['key'],(iteration,best,g['key'])
        assert abs(scores[best]-g['importance'])<1e-12
        tracked_rows=[]
        for k in sorted(tracked):
            if not available[k]:continue
            values=native(cf[k],co[k],st[k],scounts[k],total)
            tracked_rows.append(dict(key=k,remaining_failure_hits=int(cf[k]),importance=values[0],
                increase=values[1],context=values[3],rank=1+int(np.count_nonzero(scores>scores[k]))))
        traces.append(dict(iteration=iteration,selected_key=best,selected_predicate=description(best),
                           selected_score=float(scores[best]),tracked=tracked_rows))
        removed=np.array([path_id[p] for p in g['assigned']]);assert remaining[removed].all()
        assert set(np.flatnonzero(ft[:,best]&remaining))==set(removed)
        cf-=ft[removed].sum(axis=0);co-=np.repeat(fo[removed].sum(axis=0),4)
        remaining[removed]=False;available[best]=False
    save(out/'selection-trace.json',traces)
    collisions=[]
    for ids in profiles.values():
        single=[j for j in ids if len(failures[j]['thesis_labels'])==1]
        if len({failures[j]['thesis_labels'][0] for j in single})>1:
            collisions.append([dict(path=failures[j]['path'],labels=failures[j]['thesis_labels']) for j in single])
    coverage=Counter()
    observed_base=(ocounts.reshape(nb,4)[:,0]+so)>0
    for i,name in enumerate(names):
        match=re.match(r'Predicate\(at least (\d+) (\w+) -> (\w+) where',name)
        types=f'{match[2]} -> {match[3]}, threshold={match[1]}'
        by_types[types]['base_candidates']+=1
        by_types[types]['ever_observed']+=bool(observed_base[i])
    for key,counts in by_types.items():coverage[key]=dict(counts)
    save(out/'grammar-coverage.json',dict(coverage))
    save(out/'summary.json',dict(candidates=width,base_candidates=nb,ever_observed_base=int(observed_base.sum()),
        positive_initial_increase=int((initial[:,1]>0).sum()),all_native_selections_verified=True,
        initial_top=details(result['groups'][0]['key'],'Quorum Stall'),
        observational_collisions=collisions,seconds=time.monotonic()-start,
        caveat='Diagnosis-guided candidate scores are an exploratory audit. No algorithm or labels changed.'))
    (out/'audit-script.py').write_bytes(Path(__file__).read_bytes())
    print(json.dumps({label:values[0] for label,values in candidates.items()},indent=2),flush=True)
    print('All selected keys, native scores and assigned groups independently reproduced.',flush=True)


if __name__=='__main__':main()
