"""Read-only audit of frozen RedisRaft artifacts; no production metric imports.

Run from the project root: .venv/Scripts/python.exe -B results/redisraft-submission-audit-20260918/audit.py
Writes only audit.json beside this script. Raw collection and saved runs are immutable.
"""
from collections import Counter, defaultdict
from datetime import datetime, timezone
import gzip
import hashlib
import json
import math
from pathlib import Path
import platform
import re
import subprocess

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
BASE = ROOT / 'results/redisraft-local-full-20260916-run1'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def jsonl(path):
    opener = gzip.open if path.suffix == '.gz' else open
    with opener(path, 'rt', encoding='utf-8') as f:
        for line in f:
            yield json.loads(line)


def gold_labels(rows, confirmed_only=False, coarsen=False, keep_harness=True):
    gold, excluded = {}, Counter()
    for name, r in rows.items():
        if not r['failure_detected']:
            continue
        if r['review_status'] not in (('confirmed',) if confirmed_only else ('confirmed', 'supported')):
            excluded['incomplete_diagnosis'] += 1
            continue
        primary = {f['label'] for f in r['root_cause_findings']
                   if f['role'] == 'primary' and f['confidence'] in ('confirmed', 'supported')}
        if len(primary) != 1:
            excluded['zero_or_multiple_primary_diagnoses'] += 1
            continue
        label = next(iter(primary))
        if not keep_harness and label.startswith('model_fuzz_'):
            excluded['harness_diagnosis'] += 1
            continue
        if coarsen and 'log_entry_decode_failure' in label:
            label = 'persisted_log_entry_decode_failure_any_caller'
        gold[name] = label
    return gold, dict(excluded)


def metrics(groups, gold):
    member = {}
    for i, g in enumerate(groups):
        for name in g['members']:
            assert name not in member
            member[name] = i
    clusters = defaultdict(Counter)
    for name, label in gold.items():
        clusters[('group', member[name]) if name in member else ('unassigned', name)][label] += 1
    support = Counter(gold.values())
    n = len(gold)
    p = sum(sum(v*v for v in c.values()) / sum(c.values()) for c in clusters.values()) / n
    r = sum(sum(v*v / support[k] for k, v in c.items()) for c in clusters.values()) / n
    choose2 = lambda x: x*(x-1)//2
    same_total = sum(choose2(v) for v in support.values())
    preserved = sum(choose2(v) for c in clusters.values() for v in c.values())
    cluster_pairs = sum(choose2(sum(c.values())) for c in clusters.values())
    families = {}
    for label, count in sorted(support.items()):
        scores = [(2*c[label]/(sum(c.values())+count), c[label]/sum(c.values()), c[label]/count, key)
                  for key, c in clusters.items()]
        best = max(scores, key=lambda x:x[0])
        families[label] = dict(support=count, best_f1=best[0], precision=best[1], recall=best[2], group=best[3])
    return dict(n=n, bcubed=dict(precision=p, recall=r, f1=2*p*r/(p+r), f0_5=1.25*p*r/(.25*p+r)),
                merge_rate=(cluster_pairs-preserved)/(choose2(n)-same_total),
                fragmentation_rate=1-preserved/same_total,
                best_group_macro_f1=sum(v['best_f1'] for v in families.values())/len(families),
                family_best_groups=families,
                group_composition=[dict(group=i+1, all_members=len(g['members']),
                    scored_members=sum(name in gold for name in g['members']),
                    diagnoses=dict(Counter(gold[name] for name in g['members'] if name in gold)))
                    for i,g in enumerate(groups)])


def audit_run(path, observations_from=None, site=False):
    source = observations_from or path
    metadata = read(source/'metadata.json')
    assert metadata['status'] == 'complete'
    rows = {f"run_{r['run']}/iter_{r['iteration']:05d}":r for r in jsonl(source/'labels.jsonl')}
    cohort = list(jsonl(source/'cohort.jsonl'))
    assert not any(r['exclusions'] for r in cohort)
    names = [r['name'] for r in cohort]
    assert len(names) == len(set(names)) == len(rows)
    failures = [n for n in names if rows[n]['failure_detected']]
    fi = {n:i for i,n in enumerate(failures)}
    catalog = read(source/'predicates.json')
    assert len(catalog) == len(set(catalog))
    width = len(catalog)
    truth = np.zeros((len(failures), width), dtype=bool)
    observed = np.zeros_like(truth)
    st, so = np.zeros(width, dtype=np.int64), np.zeros(width, dtype=np.int64)
    observation_path = source/(metadata.get('observations_file') or 'observations.jsonl')
    for i, row in enumerate(jsonl(observation_path)):
        name = row['name']
        assert name == names[i]
        assert row['successful'] == (rows[name]['classification'] == 'no_recorded_failure') == (name not in fi)
        t = np.asarray(row['true'], dtype=int)
        assert len(t) == len(set(t)) and np.all((t >= 0) & (t < width))
        if site:
            sites = np.unique(t//2)
            o = np.sort(np.concatenate((sites*2, sites*2+1)))
        elif row['observed'] == 'all':
            o = np.arange(width)
        else:
            o = np.asarray(row['observed'], dtype=int)
        assert set(t) <= set(o)
        if name in fi:
            truth[fi[name], t] = True
            observed[fi[name], o] = True
        else:
            st[t] += 1
            so[o] += 1
    assert i+1 == len(names)
    groups = read(path/'groups.json')
    selected = re.findall(r'^([\d.eE+\-]+) (.+) \(f_true: (\d+), f_false: (\d+), s_true: (\d+), s_false: (\d+)\)$',
                          (path/'isolation.log').read_text(encoding='utf-8'), re.M)
    assert len(groups) == len(selected)
    remaining = np.ones(len(fi), dtype=bool)
    eligible = np.ones(width, dtype=bool)
    selections = []
    failure_array = np.asarray(failures)
    for g, (saved_score, pred, *counts) in zip(groups, selected):
        ft = truth[remaining].sum(axis=0)
        fo = observed[remaining].sum(axis=0)
        fprob = np.divide(ft, ft+st, out=np.zeros(width), where=(ft+st)>0)
        context = np.divide(fo, fo+so, out=np.zeros(width), where=(fo+so)>0)
        increase = fprob-context
        scores = np.full(width, -np.inf)
        valid = eligible & (increase>0)
        scores[valid] = 0
        weighted = valid & (ft>1) & (remaining.sum()>1)
        scores[weighted] = 2/(1/increase[weighted]+math.log(int(remaining.sum()))/np.log(ft[weighted]))
        j = catalog.index(pred)
        assert valid[j] and math.isclose(scores[j], float(saved_score), abs_tol=1e-12)
        assert math.isclose(scores[j], float(scores.max()), abs_tol=1e-12), ('nonmaximum', pred)
        assert tuple(map(int, counts)) == (int(ft[j]), int(fo[j]-ft[j]), int(st[j]), int(so[j]-st[j]))
        mask = remaining & truth[:,j]
        assert set(failure_array[mask]) == set(g['members'])
        selections.append(dict(group=g['group'], predicate=pred, importance=float(scores[j]),
            tied_within_1e_12=int(np.count_nonzero(np.isclose(scores, scores[j], rtol=0, atol=1e-12))),
            residual_counts=list(map(int, counts)), all_failure_matches=int(truth[:,j].sum()),
            successful_matches=int(st[j]), full_failure_precision=float(truth[:,j].sum()/(truth[:,j].sum()+st[j])),
            full_failure_recall=float(truth[:,j].sum()/len(fi))))
        remaining[mask] = False
        eligible[j] = False
    summary = read(path/'summary.json')
    assert sorted(failure_array[remaining]) == summary['unassigned']
    assert summary['selected'] == len(names) and summary['failed'] == len(fi)
    gold, excluded = gold_labels(rows)
    result = metrics(groups, gold)
    policies = {}
    for label, kwargs in [('confirmed_only', dict(confirmed_only=True)),
                          ('decode_callers_merged', dict(coarsen=True)),
                          ('exclude_harness', dict(keep_harness=False))]:
        alt, exclusions = gold_labels(rows, **kwargs)
        policies[label] = dict(metrics=metrics(groups, alt), excluded=exclusions)
    source_check = dict(snapshot_mismatches=[], current_differences=[])
    for relative, expected in metadata['source_sha256'].items():
        snapshot = source/'source'/relative
        if sha(snapshot) != expected:
            source_check['snapshot_mismatches'].append(relative)
        if not (ROOT/relative).exists() or sha(ROOT/relative) != expected:
            source_check['current_differences'].append(relative)
    assert not source_check['snapshot_mismatches']
    return dict(path=str(path), cohort_sha256=sha(source/'cohort.jsonl'), labels_sha256=sha(source/'labels.jsonl'),
        cases=len(names), failures=len(fi), candidates=width, groups=len(groups),
        partition=result, excluded_from_partition=excluded, selections=selections,
        label_sensitivities=policies, trivial_one_group=metrics([dict(members=failures)],gold),
        source_check=source_check, verified_all_selected_maxima=True,
        hashes={f:sha(source/f) for f in ('metadata.json','predicates.json','cohort.jsonl','labels.jsonl')},
        observation_sha256=sha(observation_path))


def main():
    paths = [('read_decode_1', BASE/'read-decode-one-comparison-20260916/run', None, False),
             ('restoration_2', BASE/'restoration', None, False),
             ('pred_current', BASE/'pred-comparison-20260916-full/pred-current', None, False),
             ('pred_site', BASE/'pred-comparison-20260916-full/pred-site-observed',
              BASE/'pred-comparison-20260916-full/pred-current', True)]
    result = dict(started_at=datetime.now(timezone.utc).isoformat(), python=platform.python_version(),
                  numpy=np.__version__, git_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
                  script_sha256=sha(Path(__file__)), runs={})
    reference = read(BASE/'pred-comparison-20260916-full/analysis/comparison.json')
    for name, path, observations_from, site in paths:
        print('Auditing', name, flush=True)
        data = audit_run(path, observations_from, site)
        target = (read(BASE/'restoration-analysis/results.json')['partition'] if name=='restoration_2' else
                  reference[{'read_decode_1':'isolation-read-decode-one-comparison',
                             'pred_current':'pred-current','pred_site':'pred-site-observed'}[name]])
        for k, v in data['partition']['bcubed'].items():
            assert math.isclose(v,target['bcubed'][k],abs_tol=1e-12)
        for k in ('merge_rate','fragmentation_rate'):
            assert math.isclose(data['partition'][k],target[k],abs_tol=1e-12)
        result['runs'][name] = data
        print(name, 'verified', data['partition']['bcubed'], flush=True)
        (OUT/'audit.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    assert len({v['cohort_sha256'] for v in result['runs'].values()}) == 1
    assert len({v['labels_sha256'] for v in result['runs'].values()}) == 1
    result.update(status='passed', completed_at=datetime.now(timezone.utc).isoformat())
    (OUT/'audit.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')


if __name__ == '__main__':
    main()
