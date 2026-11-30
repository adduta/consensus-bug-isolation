"""Independent descriptive audit: no imports from repository analysis code.

Uses captured observations, native assignments and frozen diagnostic labels.
Recomputes ranking validity, partition metrics, family scores and representation
collisions. Labels are used only after ranking. This is not a new fuzz campaign.
"""
import collections
import hashlib
import json
import math
from pathlib import Path
import re
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / 'results/redisraft-rq2-fresh-20260913'
TWO = ROOT / 'results/redisraft-two-comparison-controlled-20260913'
OUT = Path(__file__).resolve().parent

def read(p):
    return json.loads(p.read_text(encoding='utf-8'))

def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def partition(groups, labels):
    assignment = {name: i for i,g in enumerate(groups) for name in g}
    assert len(assignment) == sum(map(len,groups))
    cells = collections.Counter((assignment.get(n, n), label) for n,label in labels.items())
    sizes = collections.Counter(assignment.get(n,n) for n in labels)
    support = collections.Counter(labels.values())
    n = len(labels)
    p = sum(v*v/sizes[g] for (g,l),v in cells.items())/n
    r = sum(v*v/support[l] for (g,l),v in cells.items())/n
    pairs = lambda x: x*(x-1)//2
    both = sum(pairs(v) for v in cells.values())
    predicted = sum(pairs(v) for v in sizes.values())
    truth = sum(pairs(v) for v in support.values())
    best = {}
    for label,total in support.items():
        scores = [(2*cells[i,label]/(sizes[i]+total),i) for i in range(len(groups))]
        f,i = max(scores, default=(0, None))
        best[label] = dict(support=total, best_group=i+1 if i is not None else None, f1=f,
            precision=cells[i,label]/sizes[i] if i is not None and sizes[i] else 0,
            recall=cells[i,label]/total if i is not None else 0,
            groups_containing_family=sum(cells[j,label]>0 for j in range(len(groups))))
    return dict(n=n, families=len(support), precision=p, recall=r, f1=2*p*r/(p+r),
        cross_family_merge_rate=(predicted-both)/(pairs(n)-truth),
        within_family_fragmentation=1-both/truth,
        unassigned=sum(n not in assignment for n in labels),
        macro_best_group_f1=sum(v['f1'] for v in best.values())/len(best),
        family_best=best,
        contingency=[dict(group=i+1,total_failures=len(g),diagnoses=dict(collections.Counter(labels[n] for n in g if n in labels))) for i,g in enumerate(groups)])

def load(path):
    catalog = read(path/'predicates.json')
    rows = [json.loads(x) for x in (path/'labels.jsonl').open()]
    labels = {f"run_{r['run']}/iter_{r['iteration']:05d}":r for r in rows}
    names, success = [], []
    t = np.zeros((len(rows),len(catalog)),dtype=bool)
    o = np.zeros_like(t)
    for i,line in enumerate((path/'observations.jsonl').open()):
        row = json.loads(line)
        names.append(row['name']); success.append(row['successful'])
        t[i,row['true']] = True
        if row['observed']=='all': o[i,:] = True
        else: o[i,row['observed']] = True
    assert len(names)==len(rows)==len(set(names))
    assert set(names)==set(labels)
    assert not (t & ~o).any()
    assert all(s==(labels[n]['classification']=='no_recorded_failure') for n,s in zip(names,success))
    return catalog,names,np.array(success),t,o,labels

def analyze(path, site=False):
    catalog,names,success,t,o,rows = load(path)
    output_path = BASE/(path.name+'-site-observed') if site else path
    if site:
        assert all(catalog[i].rsplit(' ',1)[0]==catalog[i+1].rsplit(' ',1)[0] for i in range(0,len(catalog),2))
        o = np.repeat(t.reshape(len(names),-1,2).any(axis=2),2,axis=1)
    groups = [g['members'] for g in read(output_path/'groups.json')]
    pattern = r'^([0-9.eE+-]+) (.+) \(f_true: (\d+), f_false: (\d+), s_true: (\d+), s_false: (\d+)\)$'
    selections = list(re.finditer(pattern,(output_path/'isolation.log').read_text(),re.M))
    assert len(selections)==len(groups)
    remaining = ~success.copy()
    active = np.ones(len(catalog),dtype=bool)
    st = t[success].sum(axis=0); so = o[success].sum(axis=0)
    selected = []
    for match,group in zip(selections,groups):
        score,pred,ft0,ff0,st0,sf0 = match.groups()
        j = catalog.index(pred)
        ft = t[remaining].sum(axis=0); fo = o[remaining].sum(axis=0)
        failure = np.divide(ft,ft+st,out=np.zeros(len(catalog)),where=(ft+st)>0)
        context = np.divide(fo,fo+so,out=np.zeros(len(catalog)),where=(fo+so)>0)
        inc = failure-context
        importance = np.zeros(len(catalog))
        eligible = active & (inc>0)
        positive = eligible & (ft>1)
        total = int(remaining.sum())
        if total>1:
            importance[positive] = 2/(1/inc[positive]+math.log(total)/np.log(ft[positive]))
        assert eligible[j]
        assert math.isclose(float(importance[j]),float(score),abs_tol=1e-12)
        assert math.isclose(float(importance[j]),float(importance[eligible].max()),abs_tol=1e-12), (path,pred)
        assert tuple(map(int,(ft[j],fo[j]-ft[j],st[j],so[j]-st[j])))==tuple(map(int,(ft0,ff0,st0,sf0)))
        mask = remaining & t[:,j]
        assert set(np.array(names)[mask])==set(group)
        selected.append(dict(predicate=pred,importance=float(score),increase=float(inc[j]),
            assigned=len(group),true_failures=int(t[~success,j].sum()),true_successes=int(st[j]),
            tied_maxima=int(np.isclose(importance,importance[j],rtol=0,atol=1e-12)[eligible].sum())))
        remaining &= ~mask; active[j] = False
    policies = {}
    for policy in ('complete_primary','confirmed_primary','coarse_mechanism'):
        labels = {}
        for name,row in rows.items():
            if not row['failure_detected'] or row['review_status'] not in ('confirmed','supported'): continue
            findings = [f for f in row['root_cause_findings'] if f['role']=='primary' and f['confidence'] in ('confirmed','supported')]
            if policy=='confirmed_primary' and (row['review_status']!='confirmed' or any(f['confidence']!='confirmed' for f in findings)): continue
            values = {f['label'] for f in findings}
            if policy=='coarse_mechanism':
                values = {'persisted_log_decode_failure' if 'log_entry_decode_failure' in x else x for x in values}
            if len(values)==1: labels[name] = next(iter(values))
        policies[policy] = partition(groups,labels)
    labels = {}
    for name,row in rows.items():
        if row['failure_detected'] and row['review_status'] in ('confirmed','supported'):
            values = {f['label'] for f in row['root_cause_findings'] if f['role']=='primary' and f['confidence'] in ('confirmed','supported')}
            if len(values)==1: labels[name] = next(iter(values))
    buckets = collections.defaultdict(list)
    for i,n in enumerate(names):
        if n in labels: buckets[np.packbits(np.concatenate((t[i],o[i]))).tobytes()].append(n)
    mixed = [v for v in buckets.values() if len({labels[n] for n in v})>1]
    collision = dict(distinct_vectors=len(buckets),mixed_vectors=len(mixed),
        cases_in_mixed_vectors=sum(map(len,mixed)),
        minimum_errors=sum(len(v)-max(collections.Counter(labels[n] for n in v).values()) for v in mixed),
        examples=[dict(names=v[:8],labels=[labels[n] for n in v[:8]]) for v in mixed[:4]])
    result = dict(path=str(path.relative_to(ROOT)),site_observed=site,cases=len(names),failures=int((~success).sum()),
        predicates=len(catalog),groups=len(groups),unassigned=int(remaining.sum()),
        labels_sha256=sha(path/'labels.jsonl'),observations_sha256=sha(path/'observations.jsonl'),
        all_selected_rankings_and_memberships_verified=True,selections=selected,policies=policies,collision=collision)
    print(json.dumps(dict(path=path.name,site=site,cases=len(names),failures=result['failures'],groups=len(groups),
        metrics={k:{f:v[f] for f in ('n','precision','recall','f1','cross_family_merge_rate','within_family_fragmentation','macro_best_group_f1')} for k,v in policies.items()},collision={k:v for k,v in collision.items() if k!='examples'})),flush=True)
    return result, (names,success)

def main():
    output = dict(python=sys.version,numpy=np.__version__,script_sha256=sha(Path(__file__)),runs={})
    for day in ('08','10'):
        reference = None
        for method,path,site in [('PRED',BASE/f'sep{day}-pred',False),
                ('PRED-site',BASE/f'sep{day}-pred',True),
                ('ISOLATION-1',BASE/f'sep{day}-isolation',False),
                ('ISOLATION-2',TWO/f'sep{day}-isolation',False)]:
            result,cohort = analyze(path,site)
            if reference is None: reference = cohort,result['labels_sha256']
            else:
                assert cohort[0]==reference[0][0] and np.array_equal(cohort[1],reference[0][1])
                assert result['labels_sha256']==reference[1]
            output['runs'][f'{day}-{method}'] = result
            (OUT/'audit.json').write_text(json.dumps(output,indent=2)+'\n')
    output['same_cohorts_outcomes_labels_verified'] = True
    (OUT/'audit.json').write_text(json.dumps(output,indent=2)+'\n')

if __name__=='__main__': main()
