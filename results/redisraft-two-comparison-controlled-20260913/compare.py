"""Evaluate the controlled one-versus-two-comparison experiment on frozen labels.

Checks every old observation against the new extraction, not just selected
features. Diagnosis labels are only used for evaluation after native selection.
"""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import importlib.util
from itertools import zip_longest
import json
import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
BASE = Path(__file__).resolve().parent
OLD = ROOT/'results/redisraft-rq2-fresh-20260913'
spec = importlib.util.spec_from_file_location('previous_analysis', OLD/'analyze.py')
a = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a)


def load_and_verify(day):
    old = a.load_run(OLD/f'sep{day}-isolation')
    path = BASE/f'sep{day}-isolation'
    previous = a.read(old['path']/'metadata.json')
    current = a.read(path/'metadata.json')
    assert current['status']=='complete' and current['max_comparisons']==2
    assert previous['max_comparisons']==1
    fixed = ('data_dir','labels_sha256','receipt_validation_sha256','limit','workers',
             'baseline','receiver','representation','grammar_version','message_identity',
             'observation_semantics','restart_semantics','sender_thresholds',
             'sender_thresholds_by_left_type','process_tolerances','algorithm','source_sha256')
    for key in fixed:
        assert previous[key]==current[key], (day,key)
    for name in ('labels.jsonl','receipt-validation.json','cohort.jsonl'):
        assert a.sha(old['path']/name)==a.sha(path/name), (day,name)
    full_catalog = a.read(path/'predicates.json')
    index_old = {p:i for i,p in enumerate(old['catalog'])}
    shared = {j:index_old[p] for j,p in enumerate(full_catalog) if p in index_old}
    assert len(shared)==len(old['catalog'])==1260
    assert len(full_catalog)==len(set(full_catalog))==9336
    new = {**old, 'path':path, 'groups':a.read(path/'groups.json'),
           'summary':a.read(path/'summary.json'), 'log':(path/'isolation.log').read_text()}
    selected = a.selections(new)
    # Only selected columns need retaining; all shared columns are checked while streaming.
    new['catalog'] = [s['predicate'] for s in selected]
    selected_index = {p:i for i,p in enumerate(new['catalog'])}
    mapping = {j:selected_index[p] for j,p in enumerate(full_catalog) if p in selected_index}
    truth = np.zeros((len(old['names']),len(selected)),dtype=bool)
    observed = np.zeros_like(truth)
    old_observed = np.zeros_like(old['truth'])
    single_labels,_ = a.partition_labels(old)
    new_vectors = {}
    count = 0
    with (old['path']/'observations.jsonl').open() as left, (path/'observations.jsonl').open() as right:
        for i,(before,after) in enumerate(zip_longest(left,right)):
            assert before is not None and after is not None, 'Different observation cohort lengths'
            b,c = json.loads(before),json.loads(after)
            old_observed[i,b['observed']] = True
            assert b['name']==c['name']==old['names'][i]
            assert b['successful']==c['successful']==bool(old['success'][i])
            for field, matrix in [('true',truth),('observed',observed)]:
                assert set(b[field])=={shared[j] for j in c[field] if j in shared}, (day,i,field)
                matrix[i,[mapping[j] for j in c[field] if j in mapping]] = True
            assert set(c['true'])<=set(c['observed'])
            if c['name'] in single_labels:
                vector = np.zeros((2,len(full_catalog)),dtype=bool)
                vector[0,c['true']] = True
                vector[1,c['observed']] = True
                new_vectors[c['name']] = np.packbits(vector).tobytes()
            count += 1
    assert count==new['summary']['selected']==old['summary']['selected']
    new['truth'] = truth
    def vector_key(t, o):
        return np.packbits(t).tobytes(), np.packbits(o).tobytes()
    single_vectors = {}
    for j,predicate in enumerate(old['catalog']):
        key = vector_key(old['truth'][:,j],old_observed[:,j])
        single_vectors.setdefault(key,[]).append(predicate)
    new['single_equivalents'] = {p:single_vectors.get(vector_key(truth[:,j],observed[:,j]),[])
                                for j,p in enumerate(new['catalog'])}
    new['single_catalog'] = set(old['catalog'])
    collision = {}
    for bound in (1,2):
        buckets = defaultdict(list)
        for i,name in enumerate(old['names']):
            if name in single_labels:
                key = vector_key(old['truth'][i],old_observed[i]) if bound==1 else new_vectors[name]
                buckets[key].append(name)
        mixed = [names for names in buckets.values() if len({single_labels[n] for n in names})>1]
        collision[str(bound)] = dict(cases=len(single_labels), distinct_vectors=len(buckets),
            mixed_diagnosis_vectors=len(mixed), cases_in_mixed_vectors=sum(map(len,mixed)),
            minimum_deterministic_errors=sum(len(names)-max(Counter(single_labels[n] for n in names).values()) for names in mixed),
            mixed_vector_members=[{name:single_labels[name] for name in names} for names in mixed])
    remaining = ~old['success'].copy()
    name_index = {n:i for i,n in enumerate(old['names'])}
    for j, (row,group) in enumerate(zip(selected,new['groups'])):
        mask = np.zeros(count,dtype=bool)
        mask[[name_index[n] for n in group['members']]] = True
        assert np.array_equal(mask,remaining & truth[:,j])
        ft = int(mask.sum())
        ff = int((remaining & observed[:,j] & ~truth[:,j]).sum())
        st = int((old['success'] & truth[:,j]).sum())
        sf = int((old['success'] & observed[:,j] & ~truth[:,j]).sum())
        assert (ft,ff,st,sf)==(row['assigned_failures'],row['remaining_false_failures'],
                             row['successful_true'],row['successful_false'])
        increase = ft/(ft+st)-(ft+ff)/(ft+ff+st+sf)
        assert increase > 0
        total = int(remaining.sum())
        importance = 0 if ft==1 or total==1 else 2/(1/increase+1/(math.log(ft)/math.log(total)))
        assert math.isclose(importance,row['importance'],abs_tol=1e-12)
        remaining &= ~mask
    assert sorted(np.array(old['names'])[remaining])==new['summary']['unassigned']
    verification = dict(shared_observation_cases=count, shared_predicates=1260,
                        shared_truth_and_observed_values_identical=True,
                        added_predicates=8076, new_total_predicates=9336,
                        new_selected_two_comparison_predicates=sum(p not in index_old for p in new['catalog']),
                        selected_two_comparison_vectors_absent_from_single_catalog=sum(
                            p not in index_old and not new['single_equivalents'][p] for p in new['catalog']),
                        full_ternary_diagnosis_collisions=collision,
                        native_assignments_and_scores_verified=len(selected), fixed_metadata_fields=list(fixed),
                        labels_validation_and_cohort_hashes_identical=True)
    return old,new,verification


def evaluate(run, day, bound):
    selected = a.selections(run)
    indices = {p:i for i,p in enumerate(run['catalog'])}
    names = {n:i for i,n in enumerate(run['names'])}
    labels = a.label_arrays(run)
    single,exclusions = a.partition_labels(run)
    metrics = a.partition_metrics([g['members'] for g in run['groups']],single)
    metrics['bcubed']['f0_5'] = a.fscore(metrics['bcubed']['precision'],metrics['bcubed']['recall'],.5)
    metrics.update(excluded_failures=exclusions, family_support=dict(Counter(single.values())),
                   native_groups=len(run['groups']), all_failures=run['summary']['failed'],
                   all_unassigned=len(run['summary']['unassigned']))
    rows, predicates = [], []
    for group,choice in zip(run['groups'],selected):
        mask = np.zeros(len(run['names']),dtype=bool)
        mask[[names[n] for n in group['members']]] = True
        condition = run['truth'][:,indices[choice['predicate']]]
        common = dict(dataset=day,max_comparisons=bound,rank=choice['rank'],
                      predicate=choice['predicate'],importance=choice['importance'])
        predicates.append({**common,'assigned_failures':int(mask.sum()),
                           'condition_true_failures':int((condition & ~run['success']).sum()),
                           'condition_true_successes':int((condition & run['success']).sum()),
                           'is_added_two_comparison_predicate':bound==2 and choice['predicate'] not in run['single_catalog'],
                           'same_observation_single_predicates':json.dumps(
                               run['single_equivalents'][choice['predicate']] if bound==2 else [choice['predicate']])})
        for mode,predicted in [('assigned_group',mask),('predicate_all_runs',condition),
                               ('predicate_failing_runs',condition & ~run['success'])]:
            for (kind,label),(positive,known) in labels.items():
                rows.append(dict(**common,mode=mode,label_kind=kind,label=label,
                                 **a.score(predicted,positive,known)))
    native = a.read(run['path']/'metrics.json')
    checked = 0
    for row in rows:
        if row['mode']!='assigned_group' or row['label_kind']!='paper_bug':
            continue
        ref = native[row['rank']-1]['per_bug'][row['label']]
        for key in ('TP','FP','TN','FN','support','precision','recall','f1','f0_5'):
            assert ref[key]==row[key], (day,bound,row['rank'],row['label'],key)
        assert ref['unknown_in_group']==row['unknown_selected']
        checked += 1
    return metrics,rows,predicates,checked


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, default=BASE/'analysis')
    args = parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=False)
    partitions,verification,all_scores,predicates,table,best = {},{},[],[],[],{}
    reference = a.read(OLD/'analysis/partition-metrics.json')
    for day in ('08','10'):
        old,new,checks = load_and_verify(day)
        verification[day] = checks
        for bound,run in [(1,old),(2,new)]:
            metrics,rows,selected,native_checked = evaluate(run,day,bound)
            key = f'sep{day}-comparisons-{bound}'
            partitions[key] = metrics
            all_scores.extend(rows)
            predicates.extend(selected)
            verification[day][f'native_score_rows_verified_bound_{bound}'] = native_checked
            table.append(dict(dataset=day,max_comparisons=bound,predicates=run['summary']['predicate_count'],
                              groups=metrics['native_groups'],evaluation_n=metrics['n'],
                              **metrics['bcubed'],fragmentation_rate=metrics['fragmentation_rate'],
                              merge_rate=metrics['merge_rate'],matched_fraction=metrics['matched_fraction'],
                              all_unassigned=metrics['all_unassigned']))
            if bound==1:
                ref = reference[f'sep{day}-ISOLATION']
                for field in ('n','bcubed','fragmentation_rate','merge_rate','matched_fraction'):
                    assert metrics[field]==ref[field], (day,field)
            for row in rows:
                if row['mode']=='assigned_group' and row['label_kind']!='binary_failure':
                    k = day,bound,row['label_kind'],row['label']
                    if k not in best or (row['f1'] or 0)>(best[k]['f1'] or 0):
                        best[k] = row
    a.save(args.out/'partition-metrics.json',partitions)
    a.save(args.out/'verification.json',verification)
    a.csv_save(args.out/'comparison.csv',table)
    a.csv_save(args.out/'all-selected-scores.csv',all_scores)
    a.csv_save(args.out/'selected-predicates.csv',predicates)
    a.csv_save(args.out/'best-groups-descriptive.csv',list(best.values()))
    a.save(args.out/'provenance.json',dict(status='complete',completed_at=datetime.now(timezone.utc).isoformat(),
           numpy_version=np.__version__,
           comparison_script_sha256=a.sha(Path(__file__)), prior_analysis_sha256=a.sha(OLD/'analyze.py'),
           metric_source_sha256=a.sha(ROOT/'src/analysis/rq2_metrics.py'),
           changed_factor='max_comparisons: 1 -> 2; no production source changes',
           partition_policy='Same complete single-primary-diagnosis failures as previous evaluation',
           diagnostic_scores='Frozen multi-label/unknown policy; descriptive post-hoc best groups only',
           inference='Two inspected campaigns; no fresh held-out validation or independent repetitions',
           input_sha256={str(p.relative_to(ROOT)):a.sha(p) for day in ('08','10')
                         for root in (OLD,BASE) for name in ('metadata.json','observations.jsonl','predicates.json',
                                                            'groups.json','labels.jsonl','isolation.log')
                         for p in [root/f'sep{day}-isolation'/name]},
           output_sha256={p.name:a.sha(p) for p in args.out.iterdir() if p.is_file()}))
    print(json.dumps(table,indent=2))


if __name__=='__main__':
    main()
