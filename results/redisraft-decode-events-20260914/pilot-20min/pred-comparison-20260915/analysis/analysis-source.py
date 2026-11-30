"""Audit native PRED and its fixed site-observed sensitivity on the frozen pilot.

Run after run_capture.py --baseline has written a NEW pred-current directory.
Pass --base pilot/pred-comparison-NEW. Existing analysis is never overwritten.
"""
import argparse
from collections import Counter
from datetime import datetime, timezone
import importlib.util
from itertools import combinations
import json
import math
from pathlib import Path
import re
import shutil
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
spec = importlib.util.spec_from_file_location('audit_helpers', ROOT/'results/redisraft-rq2-fresh-20260913/analyze.py')
a = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a)
from src.analysis.rq2_metrics import partition_metrics, fscore


def check_partition(groups, gold, metrics):
    membership = {n:g['group'] for g in groups for n in g['members']}
    assert len(membership) == sum(len(g['members']) for g in groups)
    ids = {n:('assigned', membership[n]) if n in membership else ('unassigned', n) for n in gold}
    supports = Counter(gold.values())
    p = r = 0
    for n, diagnosis in gold.items():
        members = [m for m in gold if ids[m] == ids[n]]
        common = sum(gold[m] == diagnosis for m in members)
        p += common / len(members)
        r += common / supports[diagnosis]
    p /= len(gold)
    r /= len(gold)
    calculated = dict(precision=p, recall=r, f1=2*p*r/(p+r), f0_5=1.25*p*r/(.25*p+r))
    pairs = [(x,y) for x,y in combinations(gold,2) if gold[x] == gold[y]]
    fragmentation = sum(ids[x] != ids[y] for x,y in pairs) / len(pairs)
    for key, value in calculated.items():
        assert math.isclose(value, metrics['bcubed'][key], abs_tol=1e-12)
    assert math.isclose(fragmentation, metrics['fragmentation_rate'], abs_tol=1e-12)
    return dict(bcubed=calculated, fragmentation=fragmentation,
                group_diagnoses={str(g['group']):dict(Counter(gold[n] for n in g['members'] if n in gold)) for g in groups})


def verify_selection(run, site_observed):
    selected = a.selections(run)
    truth = run['truth']
    observed = np.repeat(truth.reshape(len(truth), -1, 2).any(axis=2), 2, axis=1) if site_observed else np.ones_like(truth)
    remaining = ~run['success'].copy()
    names = np.array(run['names'])
    for sel, group in zip(selected, run['groups']):
        j = run['catalog'].index(sel['predicate'])
        t, o = truth[:,j], observed[:,j]
        mask = remaining & t
        assert set(names[mask]) == set(group['members'])
        ft, ff = int(mask.sum()), int((remaining & o & ~t).sum())
        st, sf = int((run['success'] & t).sum()), int((run['success'] & o & ~t).sum())
        assert (ft,ff,st,sf) == tuple(sel[k] for k in ('assigned_failures','remaining_false_failures','successful_true','successful_false'))
        increase = ft/(ft+st) - (ft+ff)/(ft+ff+st+sf)
        importance = 0 if ft == 1 or remaining.sum() == 1 else 2/(1/increase + math.log(int(remaining.sum()))/math.log(ft))
        assert math.isclose(importance, sel['importance'], abs_tol=1e-12)
        remaining &= ~mask
    assert sorted(names[remaining]) == run['summary']['unassigned']
    return selected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', type=Path, required=True)
    args = parser.parse_args()
    base = args.base.resolve()
    data = base.parent/'processed'
    out = base/'analysis'
    out.mkdir(exist_ok=False)
    current = a.load_run(base/'pred-current')
    assert len(current['names']) == 1252 and int((~current['success']).sum()) == 127
    control_rows = [json.loads(line) for line in (data/'network/observations.jsonl').read_text().splitlines()]
    assert [(r['name'], r['successful']) for r in control_rows] == list(zip(current['names'], current['success']))
    assert a.sha(base/'pred-current/labels.jsonl') == a.sha(data/'network/labels.jsonl')
    assert a.sha(base/'pred-current/cohort.jsonl') == a.sha(data/'network/cohort.jsonl')
    manifest_path = Path('C:/modelfuzz_artifact/predicate_instrumentation/predicates.json')
    manifest = a.read(manifest_path)['predicates']
    site_lookup = {f"PRED {s['kind']} {s['file']}:{s['line']}:{s['column']}":s for s in manifest}
    # Check exact instrumented source used in the pilot, including overlay files.
    build = a.read(data.parent.parent/'build/source-sha256.json')
    source_audit = {}
    for filename in sorted({s['file'] for s in manifest}):
        relative = 'redis-instrumented/'+filename
        overlay = data.parent.parent/'overlay-final'/relative
        path = overlay if overlay.exists() else Path('C:/modelfuzz_artifact')/relative
        assert a.sha(path) == build[relative], path
        source_audit[filename] = dict(path=str(path), sha256=a.sha(path))
    # Independently recover occurrence sets by tokenizing raw lines, not the runner regex.
    raw_witnesses = {}
    for i, row in enumerate(current['rows']):
        log_path = data/'cohort'/row['files']['log']['member']
        content = log_path.read_bytes()
        found = set()
        for line_no, line in enumerate(content.splitlines(), 1):
            if not line.startswith(b'PRED '):
                continue
            tokens = line.split()
            if len(tokens) != 4 or tokens[-1] not in (b'0',b'1'):
                continue
            feature = b' '.join(tokens).decode('ascii')
            assert feature in current['catalog'], feature
            found.add(feature)
            raw_witnesses.setdefault((current['names'][i],feature), dict(path=str(log_path),line=line_no,text=feature))
        assert found == {current['catalog'][j] for j in np.flatnonzero(current['truth'][i])}
    site = a.site_replay(current, base/'pred-site-observed')
    gold, excluded = a.partition_labels(current)
    assert len(gold) == 83
    comparison = a.read(data/'analysis/comparison.json')
    checks = {}
    for view, directory in [('control','network'), ('extended','all')]:
        assert comparison[view]['excluded_from_partition'] == excluded
        checks[view] = check_partition(a.read(data/directory/'groups.json'), gold, comparison[view])
    rows = []
    witnesses = []
    arrays = a.label_arrays(current)
    name_index = {n:i for i,n in enumerate(current['names'])}
    for variant, run in [('pred-current',current), ('pred-site-observed',site)]:
        selected = verify_selection(run, variant == 'pred-site-observed')
        metrics = partition_metrics([g['members'] for g in run['groups']], gold)
        metrics['bcubed']['f0_5'] = fscore(metrics['bcubed']['precision'],metrics['bcubed']['recall'],.5)
        checks[variant] = check_partition(run['groups'], gold, metrics)
        for sel, group in zip(selected, run['groups']):
            site_key = sel['predicate'].rsplit(' ',1)[0]
            entry = site_lookup[site_key]
            sel['source_site'] = entry
            path = Path(source_audit[entry['file']]['path'])
            source_lines = path.read_text(encoding='utf-8').splitlines()
            marker = f'RR_PREDICATE({entry["id"]},'
            hits = [i for i,line in enumerate(source_lines) if marker in line]
            assert len(hits) == 1, (entry,hits)
            line = hits[0]
            sel['built_source_path'] = str(path)
            sel['built_source_line'] = line+1
            sel['source_excerpt'] = '\n'.join(source_lines[max(0,line-4):line+5])
            assigned = np.array([n in group['members'] for n in run['names']])
            true = run['truth'][:,run['catalog'].index(sel['predicate'])]
            for (axis,label),(positive,known) in arrays.items():
                for scope,predicted,domain in [('assigned_group',assigned,np.ones(len(assigned),dtype=bool)),('standalone_failure_only',true,~run['success']),('standalone_all_runs',true,np.ones(len(assigned),dtype=bool))]:
                    if np.any(positive & domain):
                        rows.append(dict(variant=variant,rank=sel['rank'],predicate=sel['predicate'],importance=sel['importance'],axis=axis,label=label,scope=scope,**a.score(predicted[domain],positive[domain],known[domain])))
            for n in group['members']:
                witness = raw_witnesses[n,sel['predicate']]
                witnesses.append(dict(variant=variant,rank=sel['rank'],name=n,diagnoses=run['rows'][name_index[n]]['root_cause_labels'],**witness))
        metrics.update(summary=run['summary'],excluded_from_partition=excluded,selected=selected)
        comparison[variant] = metrics
    a.save(out/'comparison.json', comparison)
    a.csv_save(out/'selected-scores.csv', rows)
    a.save(out/'selected-raw-witnesses.json', witnesses)
    a.save(out/'verification.json', dict(status='passed',created_at=datetime.now(timezone.utc).isoformat(),cases=1252,failures=127,partition_cases=83,
        cohort_and_labels_identical=True,raw_pred_occurrences_verified_all_cases=True,
        native_selected_counts_and_scores_verified=True,independent_partition_checks=checks,
        manifest_sha256=a.sha(manifest_path),source_audit=source_audit,
        labels_used_for_selection=False,script_sha256=a.sha(Path(__file__)),
        timing_limit='PRED lines lack timestamps and logs concatenate output streams; line positions are witnesses, not pre/post-crash timing evidence.'))
    shutil.copyfile(__file__, out/'analysis-source.py')
    for variant, result in comparison.items():
        print(json.dumps(dict(variant=variant,groups=result['summary']['groups'],bcubed=result['bcubed'],fragmentation=result['fragmentation_rate'],top=result['selected'][0])))


if __name__ == '__main__':
    main()
