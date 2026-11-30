"""Run scheduler or PRED observations through native ISOLATION with paper labels.

Input is the labeller's scenarios.jsonl plus extracted run_N/0/tlc_N.* files.
All group metrics are reported independently; no best-group label matching.
"""
import argparse
from collections import Counter
from contextlib import redirect_stdout
from datetime import datetime, timezone
import hashlib
import gzip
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
from src.analysis.redisraft_grammar import SchedulerGrammar, receiver_protocol
from src.analysis.isolation_stopping import StoppingConfig, isolate_supported
from src.protocols.redisraft import RedisRaftProtocol
from src.protocols.redisraft_evidence import feedback_errors, pred_features
from src.protocols.redisraft_labels import BUG_IDS, RedisRaftLabels
from src.protocols.redisraft_receipts import ReceiverProtocol, read_receipts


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
_MANIFEST = None
_RECEIVER = False


def init_worker(max_comparisons, manifest=None, receiver=False, grammar_version='v1.4'):
    global _GRAMMAR, _MANIFEST, _RECEIVER
    _RECEIVER = receiver
    _MANIFEST = manifest
    _GRAMMAR = SchedulerGrammar(max_comparisons, receiver_protocol(grammar_version) if receiver else None) if manifest is None else None


def pred_observations(log, manifest):
    """Existing RedisRaft PRED semantics: site/value occurrence, absence is false.

    Only true entries cross the worker boundary. The parent fills in false entries
    for the full manifest, preserving its site/value order for native tie-breaking.
    """
    features, unknown = pred_features(log, manifest)
    if unknown:
        raise ValueError(f'PRED keys missing from manifest: {sorted(unknown)}')
    if not features:
        return ['missing_pred_observations'], {}
    return [], {key: True for key in features}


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
    if _MANIFEST is not None:
        return pred_observations(loaded['log'], _MANIFEST)
    if _RECEIVER:
        if b'RR_RECEIPT_ERROR' in loaded['log']:
            raise ValueError(f"Receiver logger error in scenario {row['iteration']}")
        status_path = data_dir / row['files']['status.json']['member']
        inbox = status_path.with_name(f"tlc_{row['iteration']}.receipts")
        streams = read_receipts(inbox, row['iteration'], row['_receipt_hashes'])
        truth, observed = _GRAMMAR.evaluate_streams(streams)
    else:
        truth, observed = _GRAMMAR.evaluate(trace['event_trace']['Events'])
    return [], {p: p in truth for p in sorted(observed)}


def run(data_dir, labels, out, limit=None, max_comparisons=1, workers=1, baseline=False,
        receiver=False, receipt_validation=None, pred_manifest=None, grammar_version='v1.4',
        stopping='original', stopping_config=None, cohort_file=None, save_observations=False):
    data_dir, out = Path(data_dir).resolve(), Path(out).resolve()
    if limit is not None and limit < 1:
        raise ValueError('limit must be positive')
    if workers < 1:
        raise ValueError('workers must be positive')
    if pred_manifest is not None and not baseline:
        raise ValueError('--pred-manifest requires --baseline')
    if grammar_version != 'v1.4' and not receiver:
        raise ValueError('Clean grammar requires receiver mode')
    if stopping not in ('original', 'supported'):
        raise ValueError('Unknown stopping method')
    config = StoppingConfig(**(stopping_config or {}))
    index = RedisRaftLabels(labels)
    if receiver and (baseline or receipt_validation is None):
        raise ValueError('Receiver mode requires --receipt-validation and cannot be combined with --baseline')
    validation_raw = None
    if receiver:
        validation_raw = Path(receipt_validation).read_bytes()
        validation = json.loads(validation_raw)
        for row in index.rows.values():
            row['_receipt_hashes'] = validation['receipt_sha256'][str(row['iteration'])]
    # A fresh directory is mandatory: previous research outputs are immutable.
    out.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    source_root = Path(__file__).resolve().parents[1]
    source_files = [Path(__file__), source_root/'scripts/main.py',
                    source_root/'scripts/label_redisraft.py', source_root/'scripts/run_analysis.py',
                    *sorted((source_root/'src').rglob('*.py'))]
    metadata = {
        'started_at': datetime.now(timezone.utc).isoformat(),
        'git_commit': subprocess.check_output(['git', '-c', f'safe.directory={source_root.as_posix()}', 'rev-parse', 'HEAD'], cwd=source_root, text=True).strip(),
        'git_branch': subprocess.check_output(['git', '-c', f'safe.directory={source_root.as_posix()}', 'branch', '--show-current'], cwd=source_root, text=True).strip(),
        'git_dirty': bool(subprocess.check_output(['git', '-c', f'safe.directory={source_root.as_posix()}', 'status', '--porcelain', '-uno'], cwd=source_root, text=True)),
        'command': sys.argv, 'python': sys.version, 'platform': platform.platform(),
        'machine': platform.node(), 'data_dir': str(data_dir),
        'labels': str(index.path), 'labels_sha256': index.sha256,
        'max_comparisons': None if baseline else max_comparisons,
        'baseline': baseline, 'limit': limit, 'workers': workers,
        'receiver': receiver,
        'seed': None, 'repetitions': 1, 'status': 'running',
        'algorithm': 'src.analysis.fault_localization.isolate (unchanged)',
        'representation': ('Existing RedisRaft PRED site/value occurrences, full log, absent values false'
                           if baseline else 'Scheduler destination streams; shared XRPL/PBFT sender-prefix evaluator and process tolerances; full trace'),
        'evaluation': 'Per-group confusion matrices; incomplete absent IDs excluded as unknown; no group matching',
    }
    metadata.update(stopping=stopping, receiver_grammar=grammar_version if receiver else None,
                    stopping_config=vars(config) if stopping == 'supported' else None,
                    failure_boundary='complete_certified_scenario',
                    temporal_boundary='all records through collector finalization; no first-failure truncation')
    if stopping == 'supported':
        metadata.update(algorithm='src.analysis.isolation_stopping.isolate_supported', seed=config.seed)
    if receiver:
        metadata.update(
            representation='Schema-v3 pre-enqueue receiver handoff histories; network messages only; boot-local evaluation',
            receipt_validation_sha256=hashlib.sha256(validation_raw).hexdigest(),
            receipt_validation=str(Path(receipt_validation).resolve()),
            restart_semantics='Fresh evaluator per boot; existential truth across boots per physical node; tolerances count at most three nodes',
            receipt_boundary_caveat='Handoff is not proof of completed enqueue or handler execution')
        (out/'receipt-validation.json').write_bytes(validation_raw)
    if not baseline:
        grammar_protocol = receiver_protocol(grammar_version) if receiver else RedisRaftProtocol()
        metadata.update(
            grammar_version=grammar_protocol.CACHE_VERSION,
            sender_thresholds=list(grammar_protocol.predicate_thresholds),
            process_tolerances=list(range(RedisRaftProtocol.NUM_NODES)),
            message_identity='Exact network Params excluding outer from/to; local events remain distinct',
            observation_semantics=('Threshold-qualified ordered pair, plus explicitly configured '
                                   'within-message relations; process count strictly greater than tolerance'))
        if receiver:
            metadata.update(
                sender_thresholds_by_left_type={
                    message_type.__name__: list(grammar_protocol.get_predicate_thresholds(message_type))
                    for message_type in {field[0] for field in grammar_protocol.get_fields()}
                },
                message_identity=('Complete decoded request payload; response payload excludes msg_id; '
                                  'envelope routing/transport ID excluded; repeated occurrences preserved'),
                intra_message_relations=[
                    dict(message_type=message_type.__name__, threshold=threshold,
                         left=left, relation=relation, right=right)
                    for message_type, threshold, left, relation, right
                    in grammar_protocol.get_intra_message_predicates()
                ])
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
        items = sorted(index.rows.items())
        if limit is not None:
            items = items[:limit]
        if cohort_file:
            cohort_raw = Path(cohort_file).read_bytes()
            cohort = json.loads(cohort_raw)
            if len(cohort) != len(set(cohort)):
                raise ValueError('Duplicate cohort identity')
            available = {f'run_{r}/iter_{i:05d}': (key, row) for key, row in items for r, i in [key]}
            if set(cohort) - available.keys():
                raise ValueError('Cohort identities missing from labels/limit')
            items = [available[name] for name in sorted(cohort)]
            metadata['cohort_sha256'] = hashlib.sha256(cohort_raw).hexdigest()
            (out/'included.json').write_bytes(cohort_raw)
        manifest = None
        if baseline:
            metadata['manifest_sha256'] = {}
            for run_id in sorted({key[0] for key, _ in items}):
                path = Path(pred_manifest).resolve() if pred_manifest else data_dir/f'run_{run_id}'/'predicates.json'
                raw = path.read_bytes()
                obj = json.loads(raw)
                current = obj if isinstance(obj, list) else obj['predicates']
                if not current:
                    raise ValueError(f'Empty PRED manifest: {path}')
                if manifest is not None and current != manifest:
                    raise ValueError('PRED manifests differ across runs; cannot assume a shared catalog')
                manifest = current
                metadata['manifest_sha256'][str(path)] = hashlib.sha256(raw).hexdigest()
                shutil.copyfile(path, out/f'run_{run_id}-predicates.json')
            if manifest is None:
                raise ValueError('No scenarios selected')
            names = [f"PRED {p['kind']} {p['file']}:{p['line']}:{p['column']} {value}"
                     for p in manifest for value in (0, 1)]
            if len(set(names)) != len(names):
                raise ValueError('Duplicate PRED manifest sites')
            save(out/'metadata.json', metadata)
        else:
            names = SchedulerGrammar(max_comparisons, receiver_protocol(grammar_version) if receiver else None).names
        save(out/'predicates.json', names)
        save(out/'metadata.json', metadata)
        name_ids = {name: i for i, name in enumerate(names)}
        reports, aggregation, selected = [], {}, {}
        exclusions, outcomes, bug_counts = Counter(), Counter(), Counter()
        from contextlib import nullcontext
        cache_context = gzip.open(out/'observations.jsonl.gz', 'wt', encoding='utf-8') if save_observations else nullcontext()
        with Pool(workers, initializer=init_worker, initargs=(max_comparisons, manifest, receiver, grammar_version)) as pool, \
                (out/'cohort.jsonl').open('w', encoding='utf-8') as ledger, cache_context as cache:
            evaluated = pool.imap(evaluate_scenario, ((data_dir, row) for _, row in items), chunksize=16)
            for position, (((run_id, iteration), row), (reasons, observations)) in enumerate(zip(items, evaluated), 1):
                name = f'run_{run_id}/iter_{iteration:05d}'
                if reasons:
                    if cohort_file:
                        raise ValueError(f'Frozen cohort scenario excluded: {name}: {reasons}')
                    exclusions.update(reasons)
                else:
                    if baseline:
                        observations = {name: observations.get(name, False) for name in names}
                    report = Report(index.successful(row), observations, name)
                    if cache is not None:
                        cache.write(json.dumps(dict(name=name, successful=report.successful,
                            observed=sorted(name_ids[p] for p in observations),
                            true=sorted(name_ids[p] for p, value in observations.items() if value)))+'\n')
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
                if stopping == 'original':
                    isolate(reports, aggregations=aggregation,
                            stats_fn=lambda members: groups.append(set(members)))
                else:
                    groups, audit = isolate_supported(reports, aggregation, config)
                    save(out/'stopping.json', audit)
        scores = score_groups(groups, selected)
        failed = {r.name for r in reports if not r.successful}
        assigned = set().union(*groups) if groups else set()
        result = {'selected': len(selected), 'requested': len(items),
                  'failed': len(failed), 'successful': len(selected)-len(failed),
                  'outcomes': dict(outcomes), 'exclusion_reasons': dict(exclusions),
                  'per_bug_support': dict(bug_counts), 'groups': len(groups),
                  'unassigned': sorted(failed-assigned),
                  'labelled_failures': sum(bool(r['bug_ids']) for r in selected.values()),
                  'predicate_count': len(names)}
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
    parser.add_argument('--baseline', action='store_true')
    parser.add_argument('--receiver', action='store_true', help='Use validated schema-v3 receiver handoff streams')
    parser.add_argument('--receipt-validation', help='Collection validation.json containing receipt_sha256')
    parser.add_argument('--pred-manifest', help='Explicit PRED manifest for an extracted campaign')
    parser.add_argument('--grammar-version', choices=('v1.4', 'v1.5'), default='v1.4')
    parser.add_argument('--stopping', choices=('original', 'supported'), default='original')
    parser.add_argument('--stopping-config', type=Path, help='JSON object of explicit stopping settings')
    parser.add_argument('--cohort-file', type=Path, help='JSON list of required scenario names; any exclusion fails')
    parser.add_argument('--save-observations', action='store_true', help='Save indexed observations for reproducible replay')
    args = parser.parse_args()
    run(args.data_dir, args.labels, args.out, args.limit, args.max_comparisons, args.workers, args.baseline,
        args.receiver, args.receipt_validation, args.pred_manifest, args.grammar_version, args.stopping,
        json.loads(args.stopping_config.read_text()) if args.stopping_config else None,
        args.cohort_file, args.save_observations)


if __name__ == '__main__':
    main()
