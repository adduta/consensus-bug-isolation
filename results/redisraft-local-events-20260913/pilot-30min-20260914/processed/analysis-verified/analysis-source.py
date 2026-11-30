"""Verify paired observations and audit fixed event-family projections on pilot labels."""
import argparse
from collections import Counter
from contextlib import redirect_stdout
from datetime import datetime, timezone
import importlib.util
from itertools import zip_longest
import json
import math
from pathlib import Path
import shutil
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
spec = importlib.util.spec_from_file_location('rq2_analysis', ROOT/'results/redisraft-rq2-fresh-20260913/analyze.py')
a = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a)
from scripts.main import LightweightReport, aggregate_predicate_observations
from scripts.redisraft_isolation import score_groups
from src.analysis.fault_localization import Report, isolate
from src.analysis.rq2_metrics import partition_metrics, fscore

def project(source, out, allowed):
    out.mkdir()
    full = a.read(source/'predicates.json')
    local_types = {'LogPersist', 'LogRestore', 'LogApply'}
    chosen = [i for i, name in enumerate(full)
              if not any(kind in name for kind in local_types-allowed)]
    catalog = [full[i] for i in chosen]
    mapping = {old:new for new, old in enumerate(chosen)}
    aggregation = {}
    reports = []
    with (source/'observations.jsonl').open() as original, (out/'observations.jsonl').open('w') as dest:
        for line in original:
            row = json.loads(line)
            row['true'] = [mapping[i] for i in row['true'] if i in mapping]
            row['observed'] = [mapping[i] for i in row['observed'] if i in mapping]
            true = set(row['true'])
            report = Report(row['successful'], {catalog[i]:i in true for i in row['observed']}, row['name'])
            aggregate_predicate_observations([report], aggregation)
            reports.append(LightweightReport(report.successful, report.name))
            dest.write(json.dumps(row, separators=(',', ':'))+'\n')
    groups = []
    with (out/'isolation.log').open('w', encoding='utf-8') as log, redirect_stdout(log):
        isolate(reports, aggregations=aggregation, stats_fn=lambda members: groups.append(set(members)))
    labels = {}
    for line in (source/'labels.jsonl').read_text().splitlines():
        row = json.loads(line)
        labels[f"run_{row['run']}/iter_{row['iteration']:05d}"] = row
    summary = a.read(source/'summary.json')
    assigned = set().union(*groups) if groups else set()
    summary.update(groups=len(groups), predicate_count=len(catalog),
        unassigned=sorted(r.name for r in reports if not r.successful and r.name not in assigned))
    metadata = a.read(source/'metadata.json')
    metadata.update(representation='Fixed projection of the same schema-v4 observations',
        local_event_projection=sorted(allowed), projection_source=str(source),
        projection_observations_sha256=a.sha(source/'observations.jsonl'),
        analysis_sha256=a.sha(Path(__file__)), labels_used_for_ranking=False)
    for name, value in [('predicates.json', catalog), ('summary.json', summary),
                        ('metadata.json', metadata), ('metrics.json', score_groups(groups, labels)),
                        ('groups.json', [dict(group=i+1, members=sorted(g)) for i,g in enumerate(groups)])]:
        a.save(out/name, value)
    for name in ('labels.jsonl', 'cohort.jsonl', 'receipt-validation.json'):
        shutil.copyfile(source/name, out/name)

def verify_native(run):
    selected = a.selections(run)
    observed = np.zeros_like(run['truth'])
    for i, line in enumerate((run['path']/'observations.jsonl').read_text().splitlines()):
        observed[i, json.loads(line)['observed']] = True
    assert not np.any(run['truth'] & ~observed)
    remaining = ~run['success'].copy()
    names = np.array(run['names'])
    for selection, group in zip(selected, run['groups']):
        j = run['catalog'].index(selection['predicate'])
        true, obs = run['truth'][:,j], observed[:,j]
        mask = remaining & true
        assert set(names[mask]) == set(group['members'])
        ft, ff = int(mask.sum()), int((remaining & obs & ~true).sum())
        st, sf = int((run['success'] & true).sum()), int((run['success'] & obs & ~true).sum())
        assert (ft,ff,st,sf) == (selection['assigned_failures'],selection['remaining_false_failures'],
                               selection['successful_true'],selection['successful_false'])
        increase = ft/(ft+st)-(ft+ff)/(ft+ff+st+sf)
        assert increase > 0
        total = int(remaining.sum())
        importance = 0 if ft == 1 or total == 1 else 2/(1/increase+1/(math.log(ft)/math.log(total)))
        assert math.isclose(importance, selection['importance'], abs_tol=1e-12)
        remaining &= ~mask
    assert sorted(names[remaining]) == run['summary']['unassigned']
    return selected

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', type=Path, required=True, help='Folder containing network/ and all/')
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    base, out = args.base.resolve(), args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    network, full = a.load_run(base/'network'), a.load_run(base/'all')
    assert network['names'] == full['names']
    for filename in ('labels.jsonl', 'cohort.jsonl', 'receipt-validation.json'):
        assert a.sha(base/'network'/filename) == a.sha(base/'all'/filename)
    for field in ('max_comparisons','algorithm','source_sha256','labels_sha256','observation_semantics'):
        assert a.read(base/'network'/'metadata.json')[field] == a.read(base/'all'/'metadata.json')[field]
    old_index = {p:i for i,p in enumerate(network['catalog'])}
    shared = {i:old_index[p] for i,p in enumerate(full['catalog']) if p in old_index}
    assert len(shared) == len(network['catalog']) == 9336
    count = 0
    with (base/'network'/'observations.jsonl').open() as left, (base/'all'/'observations.jsonl').open() as right:
        for before, after in zip_longest(left,right):
            assert before is not None and after is not None
            b,c = json.loads(before),json.loads(after)
            assert (b['name'],b['successful']) == (c['name'],c['successful'])
            for field in ('true','observed'):
                assert set(b[field]) == {shared[i] for i in c[field] if i in shared}
            count += 1
    assert all('LogPersist' not in p for p in full['catalog']), 'Requested pilot excludes append observations'
    for name, allowed in [('network-replay',set()), ('restoration',{'LogRestore'}),
                          ('application',{'LogApply'})]:
        project(base/'all', out/name, allowed)
    for filename in ('groups.json','isolation.log','predicates.json','observations.jsonl'):
        # Formatting may differ for JSON; compare content or parsed records.
        if filename.endswith('.json'):
            assert a.read(out/'network-replay'/filename) == a.read(base/'network'/filename)
        elif filename.endswith('.jsonl'):
            assert [json.loads(s) for s in (out/'network-replay'/filename).read_text().splitlines()] == [json.loads(s) for s in (base/'network'/filename).read_text().splitlines()]
        else:
            def canonical_log(path):
                lines = []
                for line in path.read_text().splitlines():
                    if line.startswith('removed '):
                        prefix, count, members = line.split(' ', 2)
                        line = prefix+' '+count+' '+', '.join(sorted(m.strip() for m in members.split(',')))
                    lines.append(line)
                return lines
            # Native diagnostics print a set of removed names in arbitrary
            # process hash order; membership, counts, selection and scores must match.
            assert canonical_log(out/'network-replay'/filename) == canonical_log(base/'network'/filename)
    variants = [('network',network), ('restoration-application',full)] + [(name,a.load_run(out/name)) for name in
        ('restoration','application')]
    metrics = {}
    score_rows = []
    for name, run in variants:
        selected = verify_native(run)
        partition, excluded = a.partition_labels(run)
        result = partition_metrics([g['members'] for g in run['groups']], partition)
        result['bcubed']['f0_5'] = fscore(result['bcubed']['precision'],result['bcubed']['recall'],.5)
        result.update(summary=run['summary'], excluded_from_partition=excluded, selected=selected)
        metrics[name] = result
        label_arrays = a.label_arrays(run)
        index = {n:i for i,n in enumerate(run['names'])}
        for sel, group in zip(selected, run['groups']):
            mask = np.zeros(len(run['names']), dtype=bool)
            mask[[index[n] for n in group['members']]] = True
            true = run['truth'][:,run['catalog'].index(sel['predicate'])]
            for (axis,label),(positive,known) in label_arrays.items():
                for scope, predictions, domain in [('assigned_group',mask,np.ones(len(mask),dtype=bool)),
                    ('standalone_failure_only',true,~run['success']),('standalone_all_runs',true,np.ones(len(mask),dtype=bool))]:
                    if not np.any(positive & domain):
                        continue
                    score_rows.append(dict(variant=name,rank=sel['rank'],predicate=sel['predicate'],
                        importance=sel['importance'],axis=axis,label=label,scope=scope,
                        **a.score(predictions[domain],positive[domain],known[domain])))
    a.save(out/'comparison.json',metrics)
    if score_rows:
        a.csv_save(out/'selected-scores.csv',score_rows)
    a.save(out/'verification.json',dict(status='passed',cases=count,shared_predicates=len(shared),
        shared_true_and_observed_identical=True, native_network_replay_identical=True,
        native_group_assignments_and_scores_verified=True, labels_used_for_selection=False,
        created_at=datetime.now(timezone.utc).isoformat(), analysis_sha256=a.sha(Path(__file__)),
        helpers_sha256=a.sha(ROOT/'results/redisraft-rq2-fresh-20260913/analyze.py')))
    shutil.copyfile(__file__,out/'analysis-source.py')
    print(json.dumps({name:dict(groups=m['summary']['groups'],bcubed=m['bcubed'],
        fragmentation=m['fragmentation_rate'],n=m['n']) for name,m in metrics.items()},indent=2))

if __name__ == '__main__':
    main()
