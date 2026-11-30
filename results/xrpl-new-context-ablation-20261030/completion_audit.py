import gzip
import hashlib
import json
from fractions import Fraction
from pathlib import Path

base = Path(__file__).resolve().parent
run = base / 'run'
read = lambda name: json.loads((run/name).read_text(encoding='utf-8'))
cohort, metrics, selection = read('analysis-cohort.json'), read('metrics.json'), read('selection.json')
failures = {c['id']:c['violation_type'] for c in cohort if c['outcome']=='violation'}
assert len(cohort)==977 and len(failures)==902
assert len({c['id'] for c in cohort})==977
groups = {g['rank']:set(g['assigned']) for g in selection['groups']}
assert sum(map(len,groups.values())) == len(set().union(*groups.values())) == 902
assert not selection['unassigned']
for row in metrics['per_group']:
    positives = {i for i,label in failures.items() if label==row['label']}
    members = groups[row['rank']]
    tp, fp, fn = len(members & positives),len(members-positives),len(positives-members)
    assert (tp,fp,fn)==(row['tp'],row['fp'],row['fn'])
    expected = dict(precision=tp/len(members),recall=tp/len(positives),
                    f1=2*tp/(2*tp+fp+fn),f0_5=5*tp/(5*tp+4*fp+fn))
    assert all(row[k]==v for k,v in expected.items())
exact = lambda r: Fraction(2*r['tp'],2*r['tp']+r['fp']+r['fn'])
for label,best in metrics['best'].items():
    assert best == max((r for r in metrics['per_group'] if r['label']==label),key=lambda r:(exact(r),-r['rank']))
for fit in read('best-fit-labels.json'):
    rows = [r for r in metrics['per_group'] if r['rank']==fit['rank']]
    maximum = max(map(exact,rows))
    assert fit['tied_best_labels']==sorted(r['label'] for r in rows if exact(r)==maximum)
with gzip.open(run/'states.jsonl.gz','rt') as a, gzip.open(run/'baseline-states.jsonl.gz','rt') as b:
    states, baseline = [json.loads(x) for x in a],[json.loads(x) for x in b]
assert len(states)==len(baseline)==977
changed=added=0
for new,old in zip(states,baseline):
    assert new['id']==old['id'] and new['true']==old['true']
    assert set(old['observed'])<=set(new['observed'])
    changed += new['observed']!=old['observed']
    added += len(new['observed'])-len(old['observed'])
assert (changed,added)==(21,15288)
source = Path(read('reused-evidence-manifest.json')['source_run'])
for name in ('catalog.json','analysis-cohort.json','cohort-accounting.json','provisional-exclusions.json'):
    assert hashlib.sha256((run/name).read_bytes()).digest()==hashlib.sha256((source/name).read_bytes()).digest()
result=dict(category_group_rows_verified=len(metrics['per_group']),best_fit_groups_verified=len(groups),
    category_representatives_verified=len(metrics['best']),true_states_unchanged=True,
    catalog_cohort_exclusions_unchanged=True,changed_cases=changed,added_observed_states=added,
    unknown_failure_labels=sum(not x for x in failures.values()))
with (base/'completion-audit.json').open('x',encoding='utf-8') as stream:
    json.dump(result,stream,indent=2)
print(json.dumps(result))
