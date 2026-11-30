"""Validate observation capture and metric arithmetic before full analysis."""
from contextlib import redirect_stdout
from io import StringIO
import json
import numpy as np
import analyze as m
from src.analysis.fault_localization import Report, isolate

for name in ['smoke-isolation', 'smoke-pred']:
    run = m.load_run(m.BASE/name)
    records = [json.loads(s) for s in (run['path']/'observations.jsonl').read_text().splitlines()]
    reports = []
    for r in records:
        observed = range(len(run['catalog'])) if r['observed'] == 'all' else r['observed']
        true = set(r['true'])
        reports.append(Report(r['successful'], {run['catalog'][j]:j in true for j in observed}, r['name']))
    groups = []
    with redirect_stdout(StringIO()):
        isolate(reports, stats_fn=lambda names: groups.append(sorted(names)))
    assert groups == [r['members'] for r in run['groups']]
    assert len(m.selections(run)) == len(groups)
    print(name, 'captured observations reproduce native groups')

r = m.score(np.array([True, True, False]), np.array([True, False, True]), np.array([True, False, True]))
assert r['TP'] == 1 and r['FP'] == 0 and r['FN'] == 1 and r['unknown_selected'] == 1
assert r['precision'] == 1 and r['precision_lower_bound'] == .5 and r['recall'] == .5
assert abs(r['f0_5'] - 1.25/1.5) < 1e-9
print('Unknown-label handling, F0.5 arithmetic, and group-log alignment passed')
