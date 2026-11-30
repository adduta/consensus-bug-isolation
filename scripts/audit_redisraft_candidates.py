"""Post-hoc candidate audit; never changes production selection or uses new features.

Uses the frozen September 13 extraction and its label/score conventions. Ties in
diagnosis scores use catalog order; all tied maxima are counted. This is an
in-sample representational audit, not a trained method or held-out evaluation.
"""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import importlib.util
import json
import math
from pathlib import Path
import platform
import subprocess
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'results/redisraft-rq2-fresh-20260913'
spec = importlib.util.spec_from_file_location('frozen_analysis', BASE / 'analyze.py')
prior = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)


def scores(matrix, positive, known):
    tp = matrix[positive].sum(axis=0, dtype=np.int64)
    fp = matrix[known & ~positive].sum(axis=0, dtype=np.int64)
    fn = int(positive.sum()) - tp
    tn = int((known & ~positive).sum()) - fp
    unknown_selected = matrix[~known].sum(axis=0, dtype=np.int64)
    def ratio(a, b):
        return np.divide(a, b, out=np.zeros_like(a, dtype=float), where=b != 0)
    return dict(TP=tp, FP=fp, FN=fn, TN=tn, unknown_selected=unknown_selected,
                precision=ratio(tp, tp+fp), recall=ratio(tp, tp+fn),
                f1=ratio(2*tp, 2*tp+fp+fn), f0_5=ratio(1.25*tp, 1.25*tp+fp+.25*fn),
                precision_lower_bound=ratio(tp, tp+fp+unknown_selected))


def row_at(values, j):
    return {k: v[j].item() for k, v in values.items()}


def ranking_audit(run, observed, out):
    """Reconstruct every native removal; report diagnostic candidates' ranks later."""
    truth, success = run['truth'], run['success']
    chosen = prior.selections(run)
    indices = {p: j for j, p in enumerate(run['catalog'])}
    name_index = {n: i for i, n in enumerate(run['names'])}
    st = truth[success].sum(axis=0, dtype=np.int64)
    sf = observed[success].sum(axis=0, dtype=np.int64) - st
    remaining = ~success.copy()
    available = np.ones(len(indices), dtype=bool)
    snapshots, rows, assigned = [], [], np.zeros((len(success), len(chosen)), dtype=bool)
    for step in range(len(chosen)+1):
        ft = truth[remaining].sum(axis=0, dtype=np.int64)
        ff = observed[remaining].sum(axis=0, dtype=np.int64)-ft
        increase = np.divide(ft, ft+st, out=np.zeros(len(ft)), where=(ft+st)>0)
        increase -= np.divide(ft+ff, ft+ff+st+sf, out=np.zeros(len(ft)), where=(ft+ff+st+sf)>0)
        eligible = available & (increase > 0)
        importance = np.zeros(len(ft))
        total = int(remaining.sum())
        for j in np.flatnonzero(eligible):
            if ft[j] > 1 and total > 1:
                importance[j] = 2/(1/increase[j] + 1/(math.log(int(ft[j]))/math.log(total)))
        order = sorted(np.flatnonzero(eligible), key=lambda j: (-importance[j], j))
        ranks = np.zeros(len(ft), dtype=int)
        # Competition rank avoids imposing a tie-break not used by native extraction.
        for j in order:
            ranks[j] = 1 + int(np.count_nonzero(eligible & (importance > importance[j])))
        snapshots.append(dict(ft=ft, ff=ff, increase=increase, importance=importance,
                              eligible=eligible, rank=ranks, remaining=remaining.copy()))
        for j in range(len(ft)):
            rows.append(dict(step=step+1, candidate_index=j, remaining_failures=total,
                             failure_true=int(ft[j]), failure_false=int(ff[j]),
                             success_true=int(st[j]), success_false=int(sf[j]),
                             eligible=bool(eligible[j]), importance=float(importance[j]),
                             increase=float(increase[j]), competition_rank=int(ranks[j])))
        if step == len(chosen):
            assert not eligible.any(), 'Native selection stopped while candidates remained eligible'
            break
        j = indices[chosen[step]['predicate']]
        assert eligible[j] and ranks[j] == 1
        assert math.isclose(importance[j], chosen[step]['importance'], abs_tol=1e-12)
        expected = remaining & truth[:, j]
        actual = np.zeros(len(success), dtype=bool)
        actual[[name_index[n] for n in run['groups'][step]['members']]] = True
        assert np.array_equal(expected, actual)
        assigned[:, step] = actual
        remaining[actual] = False
        available[j] = False
    assert set(np.array(run['names'])[remaining]) == set(run['summary']['unassigned'])
    prior.csv_save(out/'ranking-trajectory.csv', rows)
    return chosen, snapshots, assigned


def collisions(names, labels, truth, observed, out):
    result = {}
    for mode, matrix in [('truth', truth), ('ternary', np.concatenate([truth, observed], axis=1))]:
        packed = np.packbits(matrix, axis=1)
        buckets = defaultdict(list)
        for i, vector in enumerate(packed):
            buckets[vector.tobytes()].append(i)
        mixed, all_rows, errors, cross_pairs, touched = [], [], 0, 0, 0
        for number, members in enumerate(buckets.values()):
            counts = Counter(labels[i] for i in members)
            entry = dict(vector_id=number, size=len(members), counts=dict(counts),
                         members=[names[i] for i in members])
            all_rows.append(entry)
            if len(counts) > 1:
                mixed.append(entry)
                touched += len(members)
                errors += len(members)-max(counts.values())
                cross_pairs += (len(members)**2-sum(c*c for c in counts.values()))//2
        family = Counter(labels)
        total_cross = (len(labels)**2 - sum(c*c for c in family.values()))//2
        result[mode] = dict(cases=len(labels), distinct_vectors=len(buckets),
                            repeated_vector_buckets=sum(len(v)>1 for v in buckets.values()),
                            mixed_diagnosis_buckets=len(mixed), cases_in_mixed_buckets=touched,
                            minimum_deterministic_classification_errors=errors,
                            minimum_error_fraction=errors/len(labels) if labels else None,
                            colliding_cross_diagnosis_pairs=cross_pairs,
                            all_cross_diagnosis_pairs=total_cross,
                            family_support=dict(family))
        with (out/f'{mode}-vectors.jsonl').open('w', encoding='utf-8') as stream:
            for row in all_rows:
                stream.write(json.dumps(row)+'\n')
        prior.save(out/f'{mode}-mixed-vectors.json', mixed)
    return result


def audit_day(day, out):
    out.mkdir()
    run = prior.load_run(BASE/f'sep{day}-isolation')
    observed = np.zeros_like(run['truth'])
    with (run['path']/'observations.jsonl').open(encoding='utf-8') as stream:
        for i, line in enumerate(stream):
            row = json.loads(line)
            assert row['name'] == run['names'][i]
            observed[i, row['observed']] = True
    assert np.all(~run['truth'] | observed)
    chosen, snapshots, assigned = ranking_audit(run, observed, out)
    selected_indices = np.array([run['catalog'].index(c['predicate']) for c in chosen])
    selected_ranks = {j: i+1 for i, j in enumerate(selected_indices)}
    single, exclusions = prior.partition_labels(run)
    single_mask = np.array([n in single for n in run['names']])
    arrays = {k: v for k, v in prior.label_arrays(run).items()
              if k[0] in ('diagnosis', 'primary_diagnosis')}
    for label in sorted(set(single.values())):
        pos = np.array([single.get(n) == label for n in run['names']])
        arrays['single_primary_diagnosis', label] = pos, single_mask
    all_rows, comparisons, checks, traces = [], [], 0, []
    for (kind, label), (positive, known) in arrays.items():
        assert np.all(~positive | known)
        for mode in ('all_runs', 'failing_runs'):
            universe = np.ones(len(known), dtype=bool) if mode == 'all_runs' else ~run['success']
            # Single-primary failures plus all successes in all-runs evaluation.
            mode_known = known.copy()
            if kind == 'single_primary_diagnosis' and mode == 'all_runs':
                mode_known |= run['success']
            known_here = mode_known & universe
            # Unknowns outside the evaluation universe are not counted as unknown.
            values = scores(run['truth'][universe], positive[universe], known_here[universe])
            group_values = scores(assigned[universe], positive[universe], known_here[universe])
            support = int(positive[universe].sum())
            known_count = int(known_here.sum())
            for j, predicate in enumerate(run['catalog']):
                all_rows.append(dict(label_kind=kind, label=label, mode=mode, support=support,
                                     known_cases=known_count, unknown_cases=int(universe.sum())-known_count,
                                     candidate_index=j, predicate=predicate,
                                     native_selected_rank=selected_ranks.get(j), **row_at(values, j)))
            for objective in ('f1', 'f0_5'):
                j = int(np.argmax(values[objective]))
                selected_j = int(selected_indices[np.argmax(values[objective][selected_indices])])
                group_j = int(np.argmax(group_values[objective]))
                baseline = prior.score(np.ones(int(universe.sum()), dtype=bool), positive[universe], known_here[universe])
                first = snapshots[0]
                last_step = selected_ranks.get(j, len(snapshots)) - 1
                last = snapshots[last_step]
                row = dict(label_kind=kind, label=label, mode=mode, objective=objective,
                           support=support, known_cases=known_count,
                           always_positive_score=baseline[objective],
                           best_candidate_index=j, best_predicate=run['catalog'][j],
                           best_metrics=row_at(values, j),
                           tied_best_candidates=int(np.count_nonzero(values[objective] == values[objective][j])),
                           native_selected_rank=selected_ranks.get(j),
                           initially_eligible=bool(first['eligible'][j]),
                           initial_importance=float(first['importance'][j]),
                           initial_increase=float(first['increase'][j]),
                           initial_importance_rank=int(first['rank'][j]),
                           best_selected_index=selected_j,
                           best_selected_predicate=run['catalog'][selected_j],
                           best_selected_metrics=row_at(values, selected_j),
                           best_assigned_group_rank=group_j+1,
                           best_assigned_group_metrics=row_at(group_values, group_j),
                           best_selected_standalone_gap=float(values[objective][j]-values[objective][selected_j]),
                           best_assigned_group_gap=float(values[objective][j]-group_values[objective][group_j]),
                           good_precision_recall_80_candidates=int(np.count_nonzero((values['precision'] >= .8) & (values['recall'] >= .8))))
                comparisons.append(row)
                # Independent scalar reference for every winner and selected optimum.
                for check_j in {j, selected_j}:
                    reference = prior.score(run['truth'][universe, check_j], positive[universe], known_here[universe])
                    for key in values:
                        expected = reference[key]
                        if expected is not None:
                            assert math.isclose(values[key][check_j], expected, abs_tol=1e-12)
                    checks += 1
                for step, snapshot in enumerate(snapshots):
                    remaining_true = snapshot['remaining'] & run['truth'][:, j]
                    stats = prior.score(remaining_true[universe], positive[universe], known_here[universe])
                    traces.append(dict(label_kind=kind, label=label, mode=mode, objective=objective,
                                       candidate_index=j, step=step+1,
                                       available_at_step=j not in selected_indices[:step],
                                       eligible=bool(snapshot['eligible'][j]),
                                       importance=float(snapshot['importance'][j]),
                                       competition_rank=int(snapshot['rank'][j]), **stats))
    prior.csv_save(out/'all-candidate-scores.csv', all_rows)
    prior.save(out/'best-candidate-comparisons.json', comparisons)
    prior.csv_save(out/'best-candidate-removal-trajectories.csv', traces)
    selected_rows = [r for r in all_rows if r['native_selected_rank'] is not None]
    # Full differential check against the previous independently saved scoring table.
    import csv
    with (BASE/'analysis/all-scores.csv').open(encoding='utf-8') as stream:
        old = {(r['label_kind'], r['label'], r['mode'], int(r['rank'])): r
               for r in csv.DictReader(stream) if r['dataset'] == day and r['method'] == 'ISOLATION'}
    differential = 0
    for row in selected_rows:
        if row['label_kind'] == 'single_primary_diagnosis':
            continue
        native_mode = 'predicate_all_runs' if row['mode'] == 'all_runs' else 'predicate_failing_runs'
        reference = old[row['label_kind'], row['label'], native_mode, row['native_selected_rank']]
        for key in ('TP','FP','FN','precision','recall','f1','f0_5','unknown_selected'):
            if reference[key]:
                assert math.isclose(row[key], float(reference[key]), abs_tol=1e-12), (key, row, reference)
        differential += 1
    names = np.array(run['names'])[single_mask].tolist()
    labels = [single[n] for n in names]
    collision = collisions(names, labels, run['truth'][single_mask], observed[single_mask], out)
    prior.save(out/'collision-summary.json', collision)
    summary = dict(cases=len(run['names']), failures=int((~run['success']).sum()), candidates=len(run['catalog']),
                   diagnosis_labels=sum(k[0]=='diagnosis' for k in arrays),
                   primary_diagnosis_labels=sum(k[0]=='primary_diagnosis' for k in arrays),
                   candidate_score_rows=len(all_rows), scalar_score_checks=checks,
                   previous_score_rows_verified=differential, native_groups_reproduced=len(chosen),
                   single_primary_failures=int(single_mask.sum()), collision_exclusions=exclusions,
                   collision=collision)
    prior.save(out/'summary.json', summary)
    print(day, json.dumps(summary), flush=True)
    return run['catalog'], names, labels, run['truth'][single_mask], observed[single_mask], summary


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    metadata = dict(status='running', started_at=datetime.now(timezone.utc).isoformat(),
                    command=[sys.executable, *sys.argv], python=sys.version, numpy=np.__version__,
                    platform=platform.platform(), machine=platform.node(),
                    source_sha256={str(p.relative_to(ROOT)): prior.sha(p)
                                   for p in (Path(__file__), BASE/'analyze.py', ROOT/'src/analysis/fault_localization.py')},
                    input_sha256={str(p.relative_to(ROOT)): prior.sha(p)
                                  for day in ('08','10') for p in
                                  [BASE/f'sep{day}-isolation'/f for f in
                                   ('observations.jsonl','predicates.json','labels.jsonl','groups.json','isolation.log','metadata.json')]},
                    git_commit=subprocess.check_output(['git','-c',f'safe.directory={ROOT.as_posix()}',
                                                        'rev-parse','HEAD'], cwd=ROOT, text=True).strip(),
                    git_status=subprocess.check_output(['git','-c',f'safe.directory={ROOT.as_posix()}',
                                                        'status','--porcelain','--untracked-files=no'], cwd=ROOT, text=True),
                    seed=None, repetitions=1, new_campaigns=0, new_predicates=0,
                    semantics='Post-hoc diagnosis scoring; frozen native observation and ranking semantics; no tuning',
                    empty_prediction_precision='0 for vectorized descriptive ranking; undefined in native scalar output',
                    collision_scope='Complete supported/confirmed single-primary failures; not raw trace equivalence',
                    scope='Experiment 1 only')
    prior.save(args.out/'metadata.json', metadata)
    try:
        runs = [audit_day(day, args.out/f'sep{day}') for day in ('08','10')]
        assert runs[0][0] == runs[1][0]
        pooled = args.out/'pooled'
        pooled.mkdir()
        names = [f'sep{day}/{name}' for day, run in zip(('08','10'),runs) for name in run[1]]
        result = collisions(names, runs[0][2]+runs[1][2], np.concatenate([r[3] for r in runs]),
                            np.concatenate([r[4] for r in runs]), pooled)
        prior.save(pooled/'collision-summary.json', result)
        metadata['status'] = 'complete'
        metadata['completed_at'] = datetime.now(timezone.utc).isoformat()
        metadata['output_sha256'] = {str(p.relative_to(args.out)): prior.sha(p)
                                     for p in args.out.rglob('*') if p.is_file() and p.name != 'metadata.json'}
    except Exception as exc:
        metadata['status'] = 'failed'
        metadata['error'] = repr(exc)
        raise
    finally:
        prior.save(args.out/'metadata.json', metadata)


if __name__ == '__main__':
    main()
