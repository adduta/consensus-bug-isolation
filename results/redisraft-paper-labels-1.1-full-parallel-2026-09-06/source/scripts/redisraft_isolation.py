"""Run existing scheduler predicates and native ISOLATION with external paper labels.

Input is the labeller's scenarios.jsonl plus extracted run_N/0/tlc_N.* files.
All group metrics are reported independently; no best-group label matching.
"""
import argparse
from collections import Counter
from contextlib import redirect_stdout
from datetime import datetime, timezone
import hashlib
import json
from multiprocessing import Pool
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.main import LightweightReport, aggregate_predicate_observations
from src.analysis.fault_localization import Report, isolate
from src.analysis.redisraft_grammar import SchedulerGrammar
from src.protocols.redisraft_evidence import feedback_errors
from src.protocols.redisraft_labels import BUG_IDS, RedisRaftLabels


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + '\n', encoding='utf-8')


def score_groups(groups, rows):
    """Original per-group confusion metrics with explicit unknown-label exclusion."""
    scores = []
    for number, members in enumerate(groups, 1):
        scores_by_bug = {}
        for bug in BUG_IDS:
            counts = Counter()
            for name, row in rows.items():
                if bug not in RedisRaftLabels.known(row):
                    counts['unknown'] += 1
                    counts['unknown_in_group'] += name in members
                    continue
                positive = bug in RedisRaftLabels.positives(row)
                predicted = name in members
                counts[('T' if positive == predicted else 'F') + ('P' if predicted else 'N')] += 1
            tp, fp, fn = counts['TP'], counts['FP'], counts['FN']
            scores_by_bug[bug] = {
                **{key: counts[key] for key in ('TP', 'FP', 'TN', 'FN', 'unknown', 'unknown_in_group')},
                'support': tp + fn,
                'precision': tp / (tp + fp) if tp + fp else None,
                'recall': tp / (tp + fn) if tp + fn else None,
                'f1': 2 * tp / (2 * tp + fp + fn) if tp + fn else None,
                'f0_5': 1.25 * tp / (1.25 * tp + fp + .25 * fn) if tp + fn else None,
            }
        scores.append({'group': number, 'size': len(members), 'per_bug': scores_by_bug})
    return scores


_GRAMMAR = None


def init_worker(max_comparisons):
    global _GRAMMAR
    _GRAMMAR = SchedulerGrammar(max_comparisons)


def evaluate_scenario(task):
    data_dir, row = task
    reasons, loaded = [], {}
    for kind in ('log', 'status.json', 'model_trace'):
        member = row['files'].get(kind)
        if member is None:
            reasons.append(f'missing_{kind}_in_inventory')
            continue
        path = (data_dir/member['member']).resolve()
        if not path.is_relative_to(data_dir):
            raise ValueError(f'Unsafe inventory member: {path}')
        if not path.is_file():
            raise FileNotFoundError(path)
        data = path.read_bytes()
        RedisRaftLabels.verify(row, kind, data)
        loaded[kind] = data
    if row['classification'] in ('execution_error', 'diagnostic_only'):
        reasons.append(row['classification'])
    if not reasons:
        status = json.loads(loaded['status.json'])
        trace = json.loads(loaded['model_trace'])
        reasons.extend(feedback_errors(status, trace, row['iteration']))
    if reasons:
        return reasons, {}
    truth, observed = _GRAMMAR.evaluate(trace['event_trace']['Events'])
    return [], {p: p in truth for p in sorted(observed)}


def run(data_dir, labels, out, limit=None, max_comparisons=1, workers=1):
    data_dir, out = Path(data_dir).resolve(), Path(out).resolve()
    if limit is not None and limit < 1:
        raise ValueError('limit must be positive')
    if workers < 1:
        raise ValueError('workers must be positive')
    index = RedisRaftLabels(labels)
    # A fresh directory is mandatory: previous research outputs are immutable.
    out.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    source_root = Path(__file__).resolve().parents[1]
    source_files = [Path(__file__), source_root/'scripts/main.py',
                    source_root/'scripts/label_redisraft.py',
                    *sorted((source_root/'src').rglob('*.py'))]
    metadata = {
        'started_at': datetime.now(timezone.utc).isoformat(),
        'git_commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=source_root, text=True).strip(),
        'git_branch': subprocess.check_output(['git', 'branch', '--show-current'], cwd=source_root, text=True).strip(),
        'git_dirty': bool(subprocess.check_output(['git', 'status', '--porcelain', '-uno'], cwd=source_root, text=True)),
        'command': sys.argv, 'python': sys.version, 'platform': platform.platform(),
        'machine': platform.node(), 'data_dir': str(data_dir),
        'labels': str(index.path), 'labels_sha256': index.sha256,
        'max_comparisons': max_comparisons, 'limit': limit, 'workers': workers,
        'seed': None, 'repetitions': 1, 'status': 'running',
        'algorithm': 'src.analysis.fault_localization.isolate (unchanged)',
        'representation': 'Existing SchedulerGrammar, full trace, any of three destination streams',
        'evaluation': 'Per-group confusion matrices; incomplete absent IDs excluded as unknown; no group matching',
    }
    metadata['source_sha256'] = {}
    for path in source_files:
        relative = path.relative_to(source_root)
        target = out/'source'/relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
        metadata['source_sha256'][relative.as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    shutil.copyfile(index.path, out/'labels.jsonl')
    summary_path = index.path.with_name('summary.json')
    if summary_path.exists():
        shutil.copyfile(summary_path, out/'label_summary.json')
    save(out/'metadata.json', metadata)
    try:
        grammar = SchedulerGrammar(max_comparisons)
        save(out/'predicates.json', grammar.names)
        items = sorted(index.rows.items())
        if limit is not None:
            items = items[:limit]
        reports, aggregation, selected = [], {}, {}
        exclusions, outcomes, bug_counts = Counter(), Counter(), Counter()
        with Pool(workers, initializer=init_worker, initargs=(max_comparisons,)) as pool, \
                (out/'cohort.jsonl').open('w', encoding='utf-8') as ledger:
            evaluated = pool.imap(evaluate_scenario, ((data_dir, row) for _, row in items), chunksize=16)
            for position, (((run_id, iteration), row), (reasons, observations)) in enumerate(zip(items, evaluated), 1):
                name = f'run_{run_id}/iter_{iteration:05d}'
                if reasons:
                    exclusions.update(reasons)
                else:
                    report = Report(index.successful(row), observations, name)
                    aggregate_predicate_observations([report], aggregation)
                    reports.append(LightweightReport(report.successful, name))
                    selected[name] = row
                    outcomes[row['classification']] += 1
                    bug_counts.update(index.positives(row))
                ledger.write(json.dumps({'name': name, 'classification': row['classification'],
                                         'bug_ids': row['bug_ids'], 'exclusions': reasons}) + '\n')
                if position % 1000 == 0 or position == len(items):
                    print(f'{position}/{len(items)} scenarios; {len(selected)} eligible; '
                          f'{time.monotonic()-started:.1f}s', flush=True)
        groups = []
        with (out/'isolation.log').open('w', encoding='utf-8') as log:
            with redirect_stdout(log):
                isolate(reports, aggregations=aggregation,
                        stats_fn=lambda members: groups.append(set(members)))
        scores = score_groups(groups, selected)
        failed = {r.name for r in reports if not r.successful}
        assigned = set().union(*groups) if groups else set()
        result = {'selected': len(selected), 'requested': len(items),
                  'failed': len(failed), 'successful': len(selected)-len(failed),
                  'outcomes': dict(outcomes), 'exclusion_reasons': dict(exclusions),
                  'per_bug_support': dict(bug_counts), 'groups': len(groups),
                  'unassigned': sorted(failed-assigned),
                  'labelled_failures': sum(bool(r['bug_ids']) for r in selected.values()),
                  'predicate_count': len(grammar.names)}
        save(out/'groups.json', [dict(group=i, members=sorted(g)) for i,g in enumerate(groups,1)])
        save(out/'metrics.json', scores)
        save(out/'summary.json', result)
        metadata.update(status='complete', elapsed_seconds=time.monotonic()-started)
        save(out/'metadata.json', metadata)
        print(json.dumps(result, indent=2), flush=True)
        return result
    except BaseException as error:
        metadata.update(status='failed', error=repr(error), elapsed_seconds=time.monotonic()-started)
        save(out/'metadata.json', metadata)
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data-dir', required=True)
    parser.add_argument('--labels', required=True)
    parser.add_argument('--out', required=True)
    parser.add_argument('--limit', type=int)
    parser.add_argument('--max-comparisons', type=int, choices=(1, 2), default=1)
    parser.add_argument('--workers', type=int, default=1)
    args = parser.parse_args()
    run(args.data_dir, args.labels, args.out, args.limit, args.max_comparisons, args.workers)


if __name__ == '__main__':
    main()
