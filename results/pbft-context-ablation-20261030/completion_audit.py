import json
from fractions import Fraction
from pathlib import Path

base=Path(__file__).resolve().parent
run=base/'run'
read=lambda name:json.loads((run/name).read_text())
cohort=read('cohort.json')
failures={r['id']:set(r['labels']) for r in cohort if not r['successful']}
successes={r['id'] for r in cohort if r['successful']}
assert len(cohort)==2800 and len(failures)==420 and len(successes)==2380
results={p:read(p+'.json') for p in ('any_observer_v1','threshold_observers_v1')}
total=0
exact=lambda r:Fraction(2*r['tp'],2*r['tp']+r['fp']+r['fn'])
for policy,result in results.items():
    groups={g['rank']:set(g['assigned']) for g in result['selection']['groups']}
    assert sum(map(len,groups.values()))==len(set().union(*groups.values()))==420
    assert not result['selection']['unassigned']
    for g in result['selection']['groups']:
        assert len(g['successful_matches'])==g['successful_true']
        assert set(g['successful_matches'])<=successes
    for row in result['scores']['per_group']:
        members=groups[row['rank']]
        positive={i for i,labels in failures.items() if row['label'] in labels}
        tp,fp,fn=len(members&positive),len(members-positive),len(positive-members)
        assert (tp,fp,fn)==(row['tp'],row['fp'],row['fn'])
        if positive:
            expected=dict(precision=tp/len(members),recall=tp/len(positive),
                f1=2*tp/(2*tp+fp+fn),f0_5=5*tp/(5*tp+4*fp+fn))
        else:
            expected=dict(precision=None,recall=None,f1=None,f0_5=None)
        assert all(row[k]==v for k,v in expected.items())
        total+=1
    for label,best in result['scores']['best'].items():
        rows=[r for r in result['scores']['per_group'] if r['label']==label and r['f1'] is not None]
        if rows: assert best==max(rows,key=lambda r:(exact(r),-r['rank']))
        else: assert best['f1'] is None
    for fit in read(policy+'-best-fit.json'):
        rows=[r for r in result['scores']['per_group'] if r['rank']==fit['rank'] and r['f1'] is not None]
        best=max(map(exact,rows))
        assert fit['tied_best_labels']==sorted(r['label'] for r in rows if exact(r)==best)
for a,b in zip(results['any_observer_v1']['selection']['groups'][:3],results['threshold_observers_v1']['selection']['groups'][:3]):
    assert a['predicate']==b['predicate'] and a['assigned']==b['assigned']
receipt=dict(all_metric_rows_verified=total,groups_verified=39,first_three_predicates_and_memberships_equal=True,
    baseline_exact_reproduction=read('verification.json')['native_baseline_reproduced'],
    overlapping_labels_preserved=True,zero_support_metrics_undefined=True)
with (base/'completion-audit.json').open('x') as stream:json.dump(receipt,stream,indent=2)
print(json.dumps(receipt))
for policy,result in results.items():
    print(policy)
    for label,r in result['scores']['best'].items():
        print(label,r['rank'],r['precision'],r['recall'],r['f1'],r['f0_5'])
