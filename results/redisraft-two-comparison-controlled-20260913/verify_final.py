"""Independent contingency-table checks and final artifact integrity manifest."""
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]
OLD = ROOT/'results/redisraft-rq2-fresh-20260913'
def read(p):
    return json.loads(p.read_text())
def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

partitions = read(BASE/'analysis/partition-metrics.json')
checks = {}
for day in ('08','10'):
    path = BASE/f'sep{day}-isolation'
    meta = read(path/'metadata.json')
    assert meta['status']=='complete' and read(BASE/f'sep{day}-launch.json')['status']=='complete'
    for relative,digest in meta['source_sha256'].items():
        assert sha(ROOT/relative)==sha(path/'source'/relative)==digest
    labels = {}
    for line in (path/'labels.jsonl').open():
        r = json.loads(line)
        if not r['failure_detected'] or r['review_status'] not in ('confirmed','supported'):
            continue
        families = {f['label'] for f in r['root_cause_findings'] if f['role']=='primary' and f['confidence'] in ('confirmed','supported')}
        if len(families)==1:
            labels[f"run_{r['run']}/iter_{r['iteration']:05d}"] = next(iter(families))
    for bound,root in [(1,OLD),(2,BASE)]:
        groups = read(root/f'sep{day}-isolation/groups.json')
        assignments = {name:('group',g['group']) for g in groups for name in g['members']}
        group_sizes, family_sizes, cells = Counter(),Counter(labels.values()),Counter()
        for name,label in labels.items():
            group = assignments.get(name,('unassigned',name))
            group_sizes[group] += 1
            cells[group,label] += 1
        n = len(labels)
        precision = sum(c*c/group_sizes[g] for (g,l),c in cells.items())/n
        recall = sum(c*c/family_sizes[l] for (g,l),c in cells.items())/n
        same_both = sum(c*(c-1)//2 for c in cells.values())
        same_family = sum(c*(c-1)//2 for c in family_sizes.values())
        same_group = sum(c*(c-1)//2 for c in group_sizes.values())
        ref = partitions[f'sep{day}-comparisons-{bound}']
        for key,value in [('precision',precision),('recall',recall),
                          ('f1',2*precision*recall/(precision+recall)),
                          ('f0_5',1.25*precision*recall/(.25*precision+recall))]:
            assert math.isclose(value,ref['bcubed'][key],abs_tol=1e-12)
        assert math.isclose((same_family-same_both)/same_family,ref['fragmentation_rate'],abs_tol=1e-12)
        assert math.isclose((same_group-same_both)/(n*(n-1)//2-same_family),ref['merge_rate'],abs_tol=1e-12)
    old_groups = read(OLD/f'sep{day}-isolation/groups.json')
    new_groups = read(path/'groups.json')
    write_rank = 2 if day=='08' else 1
    checks[day] = dict(complete=True, source_snapshots_and_current_sources_match=True,
                       independent_partition_checks_passed=True,
                       file_write_group_exactly_preserved=set(old_groups[0]['members'])==set(new_groups[write_rank-1]['members']),
                       file_write_group_new_rank=write_rank)
provenance = read(BASE/'analysis/provenance.json')
for relative,digest in provenance['input_sha256'].items():
    assert sha(ROOT/relative)==digest
for relative,digest in provenance['output_sha256'].items():
    assert sha(BASE/'analysis'/relative)==digest
assert sha(BASE/'compare.py')==provenance['comparison_script_sha256']
report = dict(status='passed',completed_at=datetime.now(timezone.utc).isoformat(),checks=checks,
               outputs_sha256={str(p.relative_to(BASE)):sha(p) for p in BASE.rglob('*')
                               if p.is_file() and p.name!='final-verification.json' and '__pycache__' not in p.parts})
(BASE/'final-verification.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'status':'passed','checks':checks,'files_hashed':len(report['outputs_sha256'])}))
