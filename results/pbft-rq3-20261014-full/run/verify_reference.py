"""Read-only reference and assignment-flow audit for the completed PBFT ablation."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT))
from scripts.build_thesis_results import pbft_records

run=Path(__file__).resolve().parent
old=pbft_records()['B-I']
current=json.loads((run/'P-NC.json').read_text())
cohort=json.loads((run/'cohort.json').read_text())
new=current['selection']['groups']
assert len(old)==len(new)==19
for a,b in zip(old,new):
    assert a['predicate']==b['predicate']
    for key,newkey in [('assigned_failures','failure_true'),('all_failure_hits','all_failure_hits'),
                       ('successful_true','successful_true'),('remaining_false_failures','failure_false'),
                       ('successful_false','successful_false')]:
        value=len(b[newkey]) if newkey=='all_failure_hits' else b[newkey]
        assert a[key]==value
    assert abs(a['increase']-b['increase'])<1e-9
    assert abs(a['importance']-b['importance'])<1e-9
    for row in current['scores']['per_group']:
        if row['rank']==b['rank']:
            assert row['tp']==a['counts'].get(row['label'],0)
network=json.loads((run/'P-N.json').read_text())
local_rank={name:g['rank'] for g in new for name in g['assigned']}
by_id={row['id']:row for row in cohort}
flow={}
for label,best in network['scores']['best'].items():
    if best['rank'] is None:
        continue
    group=network['selection']['groups'][best['rank']-1]
    positive_members=[name for name in group['assigned'] if label in by_id[name]['labels']]
    flow[label]=dict(network_best_rank=group['rank'],positive_members=positive_members,
                     destination_local_ranks=dict(Counter(local_rank[name] for name in positive_members)))
receipt=dict(thesis_reference='RESEARCH.md',reference_sha256=hashlib.sha256((ROOT/'RESEARCH.md').read_bytes()).hexdigest(),
             reference_predicates_and_counts_reproduced=19,ranking_score_tolerance=1e-9,
             all_assigned_label_counts_match=True,network_best_positive_assignment_flow=flow,
             audit_source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
(run/'reference-verification.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
print('Verified all 19 reference predicates/counts, printed ranking scores and assigned-label counts.')
