"""Reproduce scores, observation-semantics sensitivity, and frozen transfer checks.

No diagnosis labels are used by ISOLATION or the PRED sensitivity replay.
Group scores evaluate disjoint failing-run assignments. Predicate scores evaluate
the condition on all runs, including successes, before iterative removal.
"""
import argparse
from collections import Counter
from contextlib import redirect_stdout
import csv
import hashlib
import json
from pathlib import Path
import re
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from scripts.main import LightweightReport
from src.analysis.fault_localization import Aggregation, isolate
from src.analysis.rq2_metrics import partition_metrics, fscore

BASE = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + '\n', encoding='utf-8')


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def csv_save(path, rows):
    with path.open('w', newline='', encoding='utf-8') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def load_run(path):
    metadata = read(path/'metadata.json')
    assert metadata['status'] == 'complete', path
    for relative in ('src/analysis/fault_localization.py','scripts/main.py'):
        assert sha(ROOT/relative) == metadata['source_sha256'][relative], 'Ranking source changed since extraction'
    catalog = read(path/'predicates.json')
    summary = read(path/'summary.json')
    truth = np.zeros((summary['selected'], len(catalog)), dtype=bool)
    names, success = [], []
    with (path/'observations.jsonl').open(encoding='utf-8') as stream:
        for i, line in enumerate(stream):
            row = json.loads(line)
            names.append(row['name'])
            success.append(row['successful'])
            truth[i, row['true']] = True
    assert len(names) == summary['selected'] and len(set(names)) == len(names)
    with (path/'labels.jsonl').open(encoding='utf-8') as stream:
        labels = {f"run_{r['run']}/iter_{r['iteration']:05d}": r for r in map(json.loads, stream)}
    assert set(names) <= set(labels)
    if metadata['limit'] is None:
        assert set(names) == set(labels), 'Expected complete frozen cohort with no further exclusions'
    rows = [labels[n] for n in names]
    assert all(s == (r['classification'] == 'no_recorded_failure') for s, r in zip(success, rows))
    return dict(path=path, catalog=catalog, truth=truth, names=names, success=np.array(success),
                rows=rows, summary=summary, groups=read(path/'groups.json'),
                log=(path/'isolation.log').read_text(encoding='utf-8'))


def site_replay(run, out):
    """Observe both Boolean outcomes iff either occurred at that site in this run."""
    if out.exists():
        provenance = read(out/'provenance.json')
        assert provenance['observations_sha256'] == sha(run['path']/'observations.jsonl')
        assert provenance['ranking_sha256'] == sha(ROOT/'src/analysis/fault_localization.py')
        assert provenance['analysis_script_sha256'] == sha(Path(__file__))
        return {**run, 'groups':read(out/'groups.json'), 'log':(out/'isolation.log').read_text(encoding='utf-8'),
                'summary':read(out/'summary.json')}
    out.mkdir()
    aggregation = {p: Aggregation() for p in run['catalog']}
    reports = []
    for i, name in enumerate(run['names']):
        reports.append(LightweightReport(bool(run['success'][i]), name))
        values = run['truth'][i]
        visited = np.flatnonzero(values.reshape(-1, 2).any(axis=1))
        for site in visited:
            for j in (2*site, 2*site+1):
                agg = aggregation[run['catalog'][j]]
                if run['success'][i]:
                    if values[j]:
                        agg.successful_true_count += 1
                    else:
                        agg.successful_false_count += 1
                elif values[j]:
                    agg.failure_true.add(name)
                else:
                    agg.failure_false.add(name)
    groups = []
    with (out/'isolation.log').open('w', encoding='utf-8') as stream, redirect_stdout(stream):
        isolate(reports, aggregations=aggregation, stats_fn=lambda members: groups.append(set(members)))
    value = [dict(group=i+1, members=sorted(g)) for i, g in enumerate(groups)]
    save(out/'groups.json', value)
    save(out/'provenance.json', dict(input=str(run['path']), observations_sha256=sha(run['path']/'observations.jsonl'),
                                   semantics='Both outcomes observed only if site visited; true occurrences unchanged',
                                   ranking_sha256=sha(ROOT/'src/analysis/fault_localization.py'),
                                   analysis_script_sha256=sha(Path(__file__)),
                                   ranking='Unchanged src.analysis.fault_localization.isolate', labels_used_for_ranking=False))
    assigned = set().union(*groups) if groups else set()
    summary = {**run['summary'], 'groups':len(groups),
               'unassigned':sorted(n for i,n in enumerate(run['names']) if not run['success'][i] and n not in assigned)}
    save(out/'summary.json', summary)
    return {**run, 'groups':value, 'log':(out/'isolation.log').read_text(encoding='utf-8'), 'summary':summary}


def selections(run):
    pattern = re.compile(r'^([0-9.eE+-]+) (.+) \(f_true: (\d+), f_false: (\d+), s_true: (\d+), s_false: (\d+)\)$', re.M)
    chosen = []
    for rank, match in enumerate(pattern.finditer(run['log']), 1):
        importance, predicate, ft, ff, st, sf = match.groups()
        ft, ff, st, sf = map(int, (ft, ff, st, sf))
        assert len(run['groups'][rank-1]['members']) == ft
        chosen.append(dict(rank=rank, predicate=predicate, importance=float(importance),
                           assigned_failures=ft, remaining_false_failures=ff,
                           successful_true=st, successful_false=sf,
                           increase=ft/(ft+st)-(ft+ff)/(ft+ff+st+sf)))
    assert len(chosen) == len(run['groups'])
    return chosen


def score(predicted, positive, known):
    tp = int(np.count_nonzero(predicted & positive))
    fp = int(np.count_nonzero(predicted & known & ~positive))
    fn = int(np.count_nonzero(~predicted & positive))
    tn = int(np.count_nonzero(~predicted & known & ~positive))
    unknown = int(np.count_nonzero(~known))
    unknown_selected = int(np.count_nonzero(predicted & ~known))
    return dict(TP=tp, FP=fp, FN=fn, TN=tn, support=tp+fn,
                unknown=unknown, unknown_selected=unknown_selected,
                precision=tp/(tp+fp) if tp+fp else None,
                recall=tp/(tp+fn) if tp+fn else None,
                f1=2*tp/(2*tp+fp+fn) if tp+fn else None,
                f0_5=1.25*tp/(1.25*tp+fp+.25*fn) if tp+fn else None,
                precision_lower_bound=tp/(tp+fp+unknown_selected) if tp+fp+unknown_selected else None)


def label_arrays(run):
    rows = run['rows']
    complete = np.array([r['review_status'] in ('confirmed','supported','not_applicable') for r in rows])
    roots = sorted({label for r in rows for label in r['root_cause_labels']})
    arrays = {}
    for label in roots:
        positive = np.array([label in r['root_cause_labels'] for r in rows])
        arrays['diagnosis', label] = positive, complete | positive
    primary_sets = [{f['label'] for f in r['root_cause_findings']
                     if f['role'] == 'primary' and f['confidence'] in ('confirmed','supported')} for r in rows]
    for label in sorted(set().union(*primary_sets)):
        positive = np.array([label in values for values in primary_sets])
        arrays['primary_diagnosis', label] = positive, complete | positive
    for bug in sorted({b for r in rows for b in r['bug_ids']}):
        positive = np.array([bug in r['bug_ids'] for r in rows])
        known = np.array([r['classification'] in ('paper_matched','no_recorded_failure') for r in rows]) | positive
        arrays['paper_bug', str(bug)] = positive, known
    arrays['binary_failure','any_failure'] = ~run['success'], np.ones(len(rows), dtype=bool)
    return arrays


def partition_labels(run):
    # Do not force incomplete, multi-primary, or secondary findings into one label.
    labels = {}
    reasons = Counter()
    for name, row in zip(run['names'], run['rows']):
        if not row['failure_detected']:
            continue
        if row['review_status'] not in ('confirmed', 'supported'):
            reasons['incomplete_diagnosis'] += 1
            continue
        primary = {f['label'] for f in row['root_cause_findings']
                   if f['role'] == 'primary' and f['confidence'] in ('confirmed','supported')}
        if len(primary) != 1:
            reasons['zero_or_multiple_primary_diagnoses'] += 1
            continue
        labels[name] = next(iter(primary))
    return labels, dict(reasons)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    all_scores, selected_rows, partitions, overview, verification, transfer = [], [], {}, {}, {}, []
    datasets = {}
    for day in ('08','10'):
        iso = load_run(BASE/f'sep{day}-isolation')
        pred = load_run(BASE/f'sep{day}-pred')
        assert iso['names'] == pred['names']
        assert sha(iso['path']/'labels.jsonl') == sha(pred['path']/'labels.jsonl')
        assert np.array_equal(iso['success'], pred['success'])
        assert read(iso['path']/'metadata.json')['source_sha256'] == read(pred['path']/'metadata.json')['source_sha256']
        site = site_replay(pred, BASE/f'sep{day}-pred-site-observed')
        for method, run in [('ISOLATION',iso),('PRED-current',pred),('PRED-site-observed',site)]:
            key = f'sep{day}-{method}'
            datasets[day,method] = run
            chosen = selections(run)
            run['chosen'] = chosen
            index = {p:i for i,p in enumerate(run['catalog'])}
            arrays = label_arrays(run)
            name_index = {n:i for i,n in enumerate(run['names'])}
            assigned = set()
            for group, chosen_row in zip(run['groups'], chosen):
                assert not assigned.intersection(group['members'])
                assigned.update(group['members'])
                group_mask = np.zeros(len(run['names']), dtype=bool)
                group_mask[[name_index[n] for n in group['members']]] = True
                condition = run['truth'][:,index[chosen_row['predicate']]]
                assert np.all(condition[group_mask]) and not np.any(run['success'][group_mask])
                root_counts = Counter(label for i in np.flatnonzero(group_mask) for label in run['rows'][i]['root_cause_labels'])
                selected_rows.append(dict(dataset=day, method=method, **chosen_row,
                                          condition_true_all=int(condition.sum()),
                                          condition_true_failures=int((condition & ~run['success']).sum()),
                                          diagnosis_counts=json.dumps(dict(root_counts.most_common()))))
                for mode, mask in [('assigned_group',group_mask),('predicate_all_runs',condition),
                                   ('predicate_failing_runs',condition & ~run['success'])]:
                    for (kind,label), (positive,known) in arrays.items():
                        all_scores.append(dict(dataset=day,method=method,rank=chosen_row['rank'],
                                               predicate=chosen_row['predicate'],importance=chosen_row['importance'],
                                               mode=mode,label_kind=kind,label=label,predicted=int(mask.sum()),
                                               **score(mask,positive,known)))
            assert len(assigned) + len(run['summary']['unassigned']) == run['summary']['failed']
            single, excluded = partition_labels(run)
            partition = partition_metrics([g['members'] for g in run['groups']],single)
            partition['bcubed']['f0_5'] = fscore(partition['bcubed']['precision'],partition['bcubed']['recall'],.5)
            partition['excluded_failures'] = excluded
            partition['family_support'] = dict(Counter(single.values()))
            partitions[key] = partition
            coarse = {n:('persisted_log_entry_decode_failure' if label.endswith('_log_entry_decode_failure') else label)
                      for n,label in single.items()}
            partitions[key+'-coarse-log-read-sensitivity'] = partition_metrics([g['members'] for g in run['groups']],coarse)
            protocol_only = {n:label for n,label in single.items() if label.startswith('redisraft_')}
            partitions[key+'-redisraft-only'] = partition_metrics([g['members'] for g in run['groups']],protocol_only)
            overview[key] = {**run['summary'],'review_status':dict(Counter(r['review_status'] for r in run['rows'])),
                             'single_primary_evaluation_n':len(single)}
        verification[day] = dict(cohort_equal=True, labels_equal=True, failures_equal=True,
                                 labels_sha256=sha(iso['path']/'labels.jsonl'),
                                 isolation_observations_sha256=sha(iso['path']/'observations.jsonl'),
                                 pred_observations_sha256=sha(pred['path']/'observations.jsonl'))
    # Freeze the complete selected predicate list and its order on one campaign,
    # then apply it without re-ranking to the other campaign's failures.
    for train,test in [('08','10'),('10','08')]:
        for method in ('ISOLATION','PRED-current','PRED-site-observed'):
            source, target = datasets[train,method], datasets[test,method]
            index = {p:i for i,p in enumerate(target['catalog'])}
            remaining = ~target['success'].copy()
            groups = []
            for row in source['chosen']:
                mask = target['truth'][:,index[row['predicate']]]
                members = mask & remaining
                groups.append([target['names'][i] for i in np.flatnonzero(members)])
                remaining &= ~members
                if row['rank'] <= 3:
                    for (kind,label),(positive,known) in label_arrays(target).items():
                        transfer.append(dict(train=train,test=test,method=method,train_rank=row['rank'],
                                             predicate=row['predicate'],label_kind=kind,label=label,
                                             **score(mask,positive,known)))
            single, excluded = partition_labels(target)
            partitions[f'transfer-{train}-to-{test}-{method}'] = partition_metrics(groups,single)
    best = {}
    for row in all_scores:
        if row['mode'] != 'assigned_group' or row['label_kind'] == 'binary_failure':
            continue
        key = row['dataset'],row['method'],row['label_kind'],row['label']
        if key not in best or (row['f1'] or 0) > (best[key]['f1'] or 0):
            best[key] = row
    csv_save(args.out/'all-scores.csv',all_scores)
    csv_save(args.out/'selected-predicates.csv',selected_rows)
    csv_save(args.out/'best-groups-descriptive.csv',list(best.values()))
    csv_save(args.out/'frozen-top-predicate-transfer.csv',transfer)
    save(args.out/'overview.json',overview)
    save(args.out/'partition-metrics.json',partitions)
    save(args.out/'verification.json',verification)
    save(args.out/'analysis-provenance.json',dict(script_sha256=sha(Path(__file__)),
         score_policy='Missing diagnosis is unknown in partial/unresolved scenarios; recorded positives always count. Complete confirmed/supported diagnoses provide negatives. Paper-ID negatives use the native runner policy.',
         best_group_policy='Post-hoc descriptive maximum F1 only; not algorithm selection or held-out performance',
         partition_policy='Complete failures with exactly one supported/confirmed primary diagnosis; secondary findings do not define cluster truth',
         transfer_policy='Selection/order frozen on source day; no re-ranking or target diagnosis use',
         files={p.name:sha(p) for p in args.out.iterdir() if p.is_file()}))
    print(json.dumps({k:{'groups':v['groups'],'failed':v['failed'],'unassigned':len(v['unassigned'])}
                      for k,v in overview.items()},indent=2))


if __name__ == '__main__':
    main()
