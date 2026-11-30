import json
from fractions import Fraction
from pathlib import Path

parent = Path(__file__).resolve().parent
run = parent / 'verified'
read = lambda name: json.loads((run / name).read_bytes())
cohort = read('cohort.json')
failed = {c['id']: c for c in cohort if not c['successful']}
rows_checked = 0
arms = [read(p + '.json') for p in ('any_observer_v1', 'threshold_observers_v1')]
assert arms[0] == arms[1]
for arm in arms:
    groups = {g['rank']: set(g['assigned']) for g in arm['selection']['groups']}
    assert set.union(*groups.values()) == set(failed)
    assert sum(map(len, groups.values())) == len(failed) == 2618
    for row in arm['scores']['per_group']:
        label = row['label']
        members = groups[row['rank']]
        positives = {i for i,c in failed.items() if label in c['labels']}
        known = {i for i,c in failed.items() if label in c['known_labels']}
        tp = len(members & positives)
        fp = len((members & known) - positives)
        fn = len(positives - members)
        assert (tp,fp,fn,len(members-known)) == tuple(row[k] for k in ('tp','fp','fn','unknown'))
        values = (tp/(tp+fp), tp/len(positives), 2*tp/(2*tp+fp+fn), 5*tp/(5*tp+4*fp+fn)) if tp+fp else (None,tp/len(positives),None,None)
        assert values == tuple(row[k] for k in ('precision','recall','f1','f0_5'))
        rows_checked += 1
    for label, best in arm['scores']['best'].items():
        rows = [r for r in arm['scores']['per_group'] if r['label']==label and r['f1'] is not None]
        assert best == max(rows,key=lambda r:(Fraction(2*r['tp'],2*r['tp']+r['fp']+r['fn']),-r['rank']))
receipt = dict(exact_selection_membership_and_score_equality=True, category_group_rows_checked=rows_checked,
               category_representatives_per_arm=22, raw_witness_records=len(read('raw-witnesses.json')))
with (parent/'completion-audit.json').open('x') as stream:
    json.dump(receipt,stream,indent=2)
print(receipt)
