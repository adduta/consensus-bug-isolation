#!/usr/bin/env python3
"""Run a reproducible event-eligibility ablation; only PBFT is enabled."""
import argparse
from collections import Counter
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import time
import traceback

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.analysis.ablation import ObservationAccumulator, score_groups, select_groups
from src.analysis.ablation_pbft import (build_context, evaluate_run, initialize_worker,
                                      predictor_vectors, selected_witness)


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False), encoding='utf-8')


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT, text=True).strip()


def run(config_path, output, workers, limit=None):
    started = time.monotonic()
    config = json.loads(config_path.read_text(encoding='utf-8'))
    if config['protocol'] != 'pbft':
        raise ValueError('RedisRaft and XRPL studies are not implemented or started')
    data_dir = Path(config['data_dir'])
    config['data_dir'] = str((ROOT / data_dir).resolve() if not data_dir.is_absolute() else data_dir)
    protocol, contexts = build_context(config)
    paths = protocol.get_run_paths()
    if len(paths) != config['expected_runs']:
        raise ValueError(f'Expected {config["expected_runs"]} existing recordings, found {len(paths)}')
    if limit is not None:
        if not 1 <= limit <= len(paths):
            raise ValueError('--limit must be between 1 and the fixed cohort size')
        paths = [paths[int(i)] for i in np.linspace(0, len(paths) - 1, limit)]
    cohort = []
    for path in paths:
        run_id = Path(path).resolve().relative_to(ROOT).as_posix()
        cohort.append(dict(id=run_id, path=run_id, sha256=sha(path),
                           successful=protocol.is_successful(path),
                           labels=sorted(protocol.classify_run(path)),
                           known_labels=config['labels']))
    failures = sum(not row['successful'] for row in cohort)
    support = {label: sum(label in row['labels'] for row in cohort) for label in config['labels']}
    if limit is None and (failures != config['expected_failures'] or support != config['expected_label_support']):
        raise ValueError(f'Existing outcomes/labels differ from thesis: failures={failures}, support={support}')
    output.mkdir(parents=True, exist_ok=False)
    source_paths = ['src/analysis/ablation.py', 'src/analysis/ablation_pbft.py',
                    'scripts/run_ablation_study.py', 'src/analysis/pbft_paper.py',
                    'src/analysis/fault_localization.py', 'src/analysis/cache.py',
                    'src/models/predicates.py', 'src/protocols/pbft.py',
                    'src/protocols/pbft_identity.py', 'src/protocols/base.py']
    sources = {path: sha(ROOT / path) for path in source_paths}
    metadata = dict(status='running', started_at=datetime.now(timezone.utc).isoformat(),
                    command=sys.argv, git_commit=git('rev-parse', 'HEAD'),
                    branch=git('branch', '--show-current'),
                    git_status=git('status', '--short', '--untracked-files=no'),
                    python=sys.version, numpy=np.__version__, platform=platform.platform(),
                    machine=platform.node(), cpu_count=os.cpu_count(), workers=workers,
                    smoke=limit is not None, config_sha256=sha(config_path),
                    source_sha256=sources, seed=None, repetitions=1,
                    note='Deterministic retrospective analysis; no new collection or labels.')
    save(output / 'metadata.json', metadata)
    save(output / 'config.json', config)
    save(output / 'cohort.json', cohort)
    source_output = output / 'source'
    for path in source_paths:
        target = source_output / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((ROOT / path).read_bytes())
    accumulators = {name: ObservationAccumulator(cohort, [c['name'] for c in ctx['candidates']])
                    for name, ctx in contexts.items()}
    try:
        tasks = iter((row['id'], str(ROOT / row['path'])) for row in cohort)
        with ProcessPoolExecutor(max_workers=workers, initializer=initialize_worker,
                                 initargs=(config,)) as pool:
            pending = {pool.submit(evaluate_run, task) for task in
                       [next(tasks, None) for _ in range(min(workers * 2, len(cohort)))] if task is not None}
            completed = 0
            while pending:
                ready, pending = wait(pending, return_when=FIRST_COMPLETED)
                for future in ready:
                    run_id, observations = future.result()
                    for name, (observed, true_count) in observations.items():
                        accumulators[name].add(run_id, *predictor_vectors(protocol, observed, true_count))
                    completed += 1
                    if completed % 25 == 0 or completed == len(cohort):
                        print(f'Observed {completed}/{len(cohort)} runs in {time.monotonic()-started:.1f}s', flush=True)
                    task = next(tasks, None)
                    if task is not None:
                        pending.add(pool.submit(evaluate_run, task))
        results = {}
        for name, ctx in contexts.items():
            selection = select_groups(accumulators[name], protocol.filter_aggregation)
            candidates = {c['name']: c for c in ctx['candidates']}
            for group in selection['groups']:
                group.update({key: value for key, value in candidates[group['predicate']].items()
                              if key != 'name'})
            scores = score_groups(selection, cohort, config['labels'])
            results[name] = dict(selection=selection, scores=scores,
                                 base_predicates=len(ctx['names']),
                                 candidate_variants=len(ctx['candidates']),
                                 eligible_events=sorted(ctx['view'].events))
            save(output / f'{name}.json', results[name])
            print(f'{name}: {len(selection["groups"])} groups, {len(selection["unassigned"])} unassigned; '
                  f'best F1: '+str({label: row['f1'] for label, row in scores['best'].items()}), flush=True)
        # Compact witnesses: first assigned match and first successful match per selected predictor.
        # These are deterministic examples, not a representative qualitative sample.
        by_id = {row['id']: row for row in cohort}
        witnesses = []
        for name, result in results.items():
            ctx, acc = contexts[name], accumulators[name]
            candidate_index = {key: i for i, key in enumerate(acc.names)}
            for group in result['selection']['groups']:
                examples = [('assigned', group['assigned'][0])]
                if group['successful_true']:
                    for row in cohort:
                        if not row['successful']:
                            continue
                        # Replay selected predicates only until the first passing match.
                        try:
                            pairs = selected_witness(protocol, ctx['by_name'][group['base']],
                                                     str(ROOT / row['path']), group['tolerance'])
                        except RuntimeError:
                            continue
                        examples.append(('successful', row['id']))
                        break
                    else:
                        raise RuntimeError('Recorded successful count has no reproducible witness')
                for scope, run_id in examples:
                    pairs = selected_witness(protocol, ctx['by_name'][group['base']],
                                             str(ROOT / by_id[run_id]['path']), group['tolerance'])
                    witnesses.append(dict(view=name, rank=group['rank'], predicate=group['predicate'],
                        example_scope=scope, run=run_id, labels=by_id[run_id]['labels'], pairs=pairs,
                        interpretation='Local recorded order only; no causal or shared-operation claim.'))
        save(output / 'witnesses.json', witnesses)
        if any(sha(ROOT / row['path']) != row['sha256'] for row in cohort):
            raise RuntimeError('A raw input changed during analysis')
        if any(sha(ROOT / path) != digest for path, digest in sources.items()):
            raise RuntimeError('Analysis source changed during execution')
        summary = dict(protocol='pbft', runs=len(cohort), failures=failures,
                       successes=len(cohort)-failures, label_support=support,
                       configurations={name: dict(base_predicates=value['base_predicates'],
                           candidate_variants=value['candidate_variants'],
                           groups=len(value['selection']['groups']),
                           assigned=sum(len(g['assigned']) for g in value['selection']['groups']),
                           unassigned=len(value['selection']['unassigned']))
                           for name, value in results.items()},
                       seconds=time.monotonic()-started, raw_and_source_hashes_verified=True,
                       temporary_observation_caches_created=False)
        save(output / 'summary.json', summary)
        metadata.update(status='complete', finished_at=datetime.now(timezone.utc).isoformat())
        save(output / 'metadata.json', metadata)
        print(json.dumps(summary, indent=2), flush=True)
    except BaseException:
        metadata.update(status='failed', error=traceback.format_exc())
        save(output / 'metadata.json', metadata)
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True, help='New output directory; never overwrite')
    parser.add_argument('--workers', type=int, default=4)
    parser.add_argument('--limit', type=int, help='Evenly spaced smoke cohort only')
    args = parser.parse_args()
    if args.workers < 1:
        parser.error('--workers must be positive')
    run(args.config.resolve(), args.out.resolve(), args.workers, args.limit)


if __name__ == '__main__':
    main()
