"""Independent partition arithmetic and raw witnesses for the selected local predicates."""
from collections import Counter
from datetime import datetime, timezone
import hashlib
from itertools import combinations
import json
import math
from pathlib import Path
import sys

BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[1]
sys.path.insert(0,str(ROOT))
from local_v5 import read_local_events

PILOT=BASE/'pilot-20min'
DATA=PILOT/'processed'
OUT=DATA/'independent-verification'
OUT.mkdir(exist_ok=False)
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
comparison=read(DATA/'analysis/comparison.json')
assert read(DATA/'analysis/verification.json')['status']=='passed'
assert read(PILOT/'analysis-pipeline.json')['status']=='complete'
labels={f"run_{r['run']}/iter_{r['iteration']:05d}":r for r in
        map(json.loads,(DATA/'labels/scenarios.jsonl').read_text().splitlines())}
gold={};excluded=Counter()
for name,row in labels.items():
    if not row['failure_detected']:continue
    if row['review_status'] not in ('confirmed','supported'):
        excluded['incomplete_diagnosis']+=1;continue
    primary={f['label'] for f in row['root_cause_findings']
             if f['role']=='primary' and f['confidence'] in ('confirmed','supported')}
    if len(primary)!=1:
        excluded['zero_or_multiple_primary_diagnoses']+=1;continue
    gold[name]=next(iter(primary))
same_pairs=[(x,y) for x,y in combinations(gold,2) if gold[x]==gold[y]]
supports=Counter(gold.values())
checks={}
for view,directory in [('control','network'),('extended','all')]:
    groups=read(DATA/directory/'groups.json')
    membership={name:g['group'] for g in groups for name in g['members']}
    assert len(membership)==sum(len(g['members']) for g in groups)==127
    p=r=0.0
    for name,diagnosis in gold.items():
        cluster=[x for x in gold if membership[x]==membership[name]]
        intersection=sum(gold[x]==diagnosis for x in cluster)
        p+=intersection/len(cluster)
        r+=intersection/supports[diagnosis]
    p/=len(gold);r/=len(gold)
    metrics=dict(precision=p,recall=r,f1=2*p*r/(p+r),f0_5=1.25*p*r/(.25*p+r))
    split=sum(membership[x]!=membership[y] for x,y in same_pairs)
    fragmentation=split/len(same_pairs)
    for key,value in metrics.items():assert math.isclose(value,comparison[view]['bcubed'][key],abs_tol=1e-12)
    assert math.isclose(fragmentation,comparison[view]['fragmentation_rate'],abs_tol=1e-12)
    assert dict(excluded)==comparison[view]['excluded_from_partition']
    checks[view]=dict(n=len(gold),bcubed=metrics,same_diagnosis_pairs=len(same_pairs),
        split_pairs=split,fragmentation=fragmentation,
        group_diagnoses={str(g['group']):dict(Counter(gold[n] for n in g['members'] if n in gold)) for g in groups},
        group_all_diagnoses={str(g['group']):dict(Counter(d for n in g['members'] for d in labels[n]['root_cause_labels'])) for g in groups})

specs=[('LogRestore','LogRead',lambda a,b:a.applied==b.target),
       ('LogDecode','LogRead',lambda a,b:a.applied==b.index and a.context!=b.context),
       ('LogRead','LogDecode',lambda a,b:a.index<b.index and a.applied>b.target)]
validation=read(DATA/'validation.json')
groups=read(DATA/'all/groups.json')
witnesses=[];temporal=Counter()
for rank,(left_type,right_type,test) in enumerate(specs,1):
    for name in groups[rank-1]['members']:
        iteration=labels[name]['iteration']
        streams=read_local_events(DATA/'cohort/0'/f'tlc_{iteration}.receipts',iteration,
                                  validation['receipt_sha256'][str(iteration)])
        found=[]
        for lifetime,events in streams.items():
            # In pageGet, a NULL pageReadEntry return is immediately followed by
            # the ety != NULL assertion. Require an enclosing LogGet call; EOF
            # during LogLoadEntries is not treated as an assertion boundary.
            boundary=next((i for i,e in enumerate(events) if type(e).__name__=='LogDecode'
                and e.phase==1 and e.outcome==0 and e.read_id!=0),None)
            left=[]
            for j,event in enumerate(events):
                if type(event).__name__==right_type:
                    prior=next(((i,e) for i,e in left if test(e,event)),None)
                    if prior:
                        i,a=prior
                        found.append(dict(lifetime=lifetime,left=a.raw_event,right=event.raw_event,
                            first_decoder_assertion_boundary=events[boundary].raw_event if boundary is not None else None,
                            right_after_decoder_failure=boundary is not None and j>boundary))
                        break
                if type(event).__name__==left_type:left.append((j,event))
        assert found,(rank,name)
        only_after=all(w['right_after_decoder_failure'] for w in found)
        temporal[f'rank_{rank}/all_matching_lifetimes_after_decoder_failure={only_after}']+=1
        witnesses.append(dict(rank=rank,name=name,diagnoses=labels[name]['root_cause_labels'],
            only_after_known_local_decoder_failure=only_after,witnesses=found))

report=dict(status='passed',created_at=datetime.now(timezone.utc).isoformat(),
    single_primary_supports=dict(supports),excluded_from_partition=dict(excluded),partition=checks,
    temporal_summary=dict(temporal),
    temporal_limit='This flags provably later observations in the same lifetime. It cannot certify global pre-failure order across nodes, or detect every other crash boundary.',
    source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
(OUT/'verification.json').write_text(json.dumps(report,indent=2)+'\n')
(OUT/'selected-local-witnesses.json').write_text(json.dumps(witnesses,indent=2)+'\n')
print(json.dumps(dict(n=len(gold),supports=dict(supports),partition={k:v['bcubed'] for k,v in checks.items()},
                     temporal_summary=dict(temporal)),indent=2))
