"""Verify omission filtering and loss adjacency against all frozen PBFT logs."""
from pathlib import Path
import sys
import json
import re
from collections import Counter

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from scripts.compare_pbft_full import context, save, sha

out=Path(__file__).resolve().parent
parent=ROOT/'results/pbft-full-repair-20260918-r2'
cohort=json.loads((parent/'cohort.json').read_text())
old=context(parent/'source/fixed','omission_audit_old',False)[0]
fixed=context(out/'source/fixed','omission_audit_fixed',False)[0]
reference=context(ROOT/'results/predicate-semantics-2026-09-06/after','omission_audit_reference',False)[0]
counts=Counter()
examples=[]
changed=[]
maxima=Counter()
def streams(adapter,path):
    parsed=adapter.parse_log(str(path))
    return [[(type(m).__name__,[(s,getattr(m,s)) for s in type(m).__slots__])
             for m in adapter.filter_messages(parsed,node)] for node in range(4)]

for row in cohort:
    path=ROOT/row['path']
    assert sha(path)==row['sha256']
    assert fixed.is_successful(str(path))==row['successful']
    assert sorted(fixed.classify_run(str(path)))==row['labels']
    before=streams(old,path)
    after=streams(fixed,path)
    expected=streams(reference,path)
    assert after==expected, row['path']
    if before!=after:
        removed=sum(map(len,before))-sum(map(len,after))
        assert removed>0
        counts['removed_replica_events']+=removed
        changed.append(dict(path=row['path'],removed=removed,successful=row['successful']))
    lines=path.read_text().splitlines()
    last=None
    for i,line in enumerate(lines):
        if line.startswith(('Sent:','Sent reply:')):
            last=(i,line)
        match=re.match(r'^\s*-\s*(Dropped|Omitted):',line)
        if not match or last is None:
            continue
        category='client' if last[1].startswith('Sent reply:') else 'replica'
        distance=i-last[0]
        counts[category+':'+match.group(1)]+=1
        counts[category+':not_immediate']+=distance!=1
        counts[category+':beyond_24']+=distance>24
        maxima[category]=max(maxima[category],distance)
        if category=='replica' and distance>1 and len(examples)<3:
            examples.append(dict(path=row['path'],send_line=last[0]+1,loss_line=i+1,lines=lines[last[0]:i+1]))
assert counts['removed_replica_events']==counts['replica:Omitted']
save(out/'input-verification.json',dict(passed=True,runs=len(cohort),counts=dict(counts),
    maximum_distance=dict(maxima),changed_runs=changed,counter_examples=examples,
    checks=['All raw hashes unchanged','All outcomes and diagnosis labels unchanged',
            'All four replica streams equal independently archived loss-parser streams',
            'Removed event count equals all replica-message omissions']))
print(json.dumps(dict(counts,changed_runs=len(changed)),indent=2))
