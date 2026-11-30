"""Controlled full PBFT replay of repair commit 8deae2d7 against its parent.

Snapshots, frozen labels, observation masks, progress and results stay in a fresh
output directory. Production files and existing caches are never modified.
"""
import argparse
import ast
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime, timezone
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import time
import traceback

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.analysis.fault_localization import Aggregation, most_important

AUDIT = ROOT / 'results/predicate-semantics-2026-09-06'
CONTEXTS = {}


def save(path, value):
    temporary = path.with_suffix(path.suffix + '.tmp')
    temporary.write_text(json.dumps(value, indent=2, sort_keys=True), encoding='utf-8')
    temporary.replace(path)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    sys.modules[name] = result
    spec.loader.exec_module(result)
    return result


def context(folder, prefix, old):
    pbft = module('src.protocols._full_' + prefix, folder / 'src/protocols/pbft.py')
    cache = module('src.analysis._full_' + prefix, folder / 'src/analysis/cache.py')
    if old:
        source = (folder / 'src/analysis/cache.py').read_text(encoding='utf-8')
        start = source.index('    active_predicates_by_type: dict', source.index('def generate_predicate_cache'))
        end = source.index('    output_lines = [', start)
        exec('def evaluate_before(messages, predicates_by_type):\n' + source[start:end]
             + '    return all_predicate_states\n', cache.__dict__)
        evaluator = cache.evaluate_before
    else:
        evaluator = cache.evaluate_messages
    protocol = pbft.PBFTProtocol()
    predicates, catalog = cache.build_predicates(protocol)
    names = sorted(str(p) for p in predicates)
    ids = {name: i for i, name in enumerate(names)}
    assert len(ids) == len(predicates)
    return protocol, catalog, evaluator, {id(p): ids[str(p)] for p in predicates}, names


def masks(ctx, path):
    protocol, catalog, evaluator, ids, names = ctx
    data = np.zeros((2, len(names)), dtype=np.uint8)
    parsed = protocol.parse_log(str(path))
    for node in range(protocol.get_num_nodes()):
        for state in evaluator(protocol.filter_messages(parsed, node), catalog):
            index = ids[id(state.predicate)]
            if state.observed:
                data[0, index] |= 1 << node
            if state.observed_true:
                data[1, index] |= 1 << node
    assert not np.any(data[1] & ~data[0])
    return data


def initialize(out):
    global CONTEXTS
    CONTEXTS = {v: context(Path(out) / 'source' / v, v, v == 'before')
                for v in ('before', 'fixed')}
    assert CONTEXTS['before'][4] == CONTEXTS['fixed'][4]


def evaluate(task):
    out, variant, index, row = task
    started = time.monotonic()
    data = masks(CONTEXTS[variant], ROOT / row['path'])
    assert sha(ROOT / row['path']) == row['sha256']
    destination = Path(out) / 'observations' / f'{variant}-{index:04d}.npz'
    if destination.exists():
        raise FileExistsError(destination)
    np.savez_compressed(destination, observed=data[0], true=data[1])
    return dict(variant=variant, index=index, seconds=time.monotonic()-started)


class Bits:
    __slots__ = ('value',)

    def __init__(self, value):
        self.value = value

    def __len__(self):
        return self.value.bit_count()


def group(cohort, names, reader, observed_only):
    """Use native Aggregation scoring with exact integer bitsets for failed sets."""
    width = len(names) * 4
    fail_rows = [row['path'] for row in cohort if not row['successful']]
    ft = [0] * width
    fo = [0] * len(names)
    st = np.zeros(width, dtype=np.int64)
    so = np.zeros(len(names), dtype=np.int64)
    popcount = np.array([i.bit_count() for i in range(16)], dtype=np.uint8)
    tolerances = np.arange(4)
    failure_index = 0
    for index, row in enumerate(cohort):
        data = reader(index)
        observed = data[0] != 0 if observed_only else np.ones(len(names), dtype=bool)
        truth = (popcount[data[1]][:, None] > tolerances).reshape(-1)
        assert not np.any(truth & ~np.repeat(observed, 4))
        if row['successful']:
            st += truth
            so += observed
        else:
            bit = 1 << failure_index
            failure_index += 1
            for key in np.flatnonzero(truth):
                ft[int(key)] |= bit
            for key in np.flatnonzero(observed):
                fo[int(key)] |= bit
    original = ft.copy()
    aggregations = {}
    for key in range(width):
        if not ft[key]:
            continue
        agg = Aggregation()
        agg.failure_true = Bits(ft[key])
        agg.failure_false = Bits(fo[key // 4] & ~ft[key])
        agg.successful_true_count = int(st[key])
        agg.successful_false_count = int(so[key // 4] - st[key])
        aggregations[key] = agg
    def paths(bits):
        return sorted(path for i, path in enumerate(fail_rows) if bits & (1 << i))
    remaining = (1 << len(fail_rows)) - 1
    groups = []
    while remaining:
        candidates = {k: a for k, a in aggregations.items() if a.increase() > 0}
        if not candidates:
            break
        key, agg = most_important(candidates, remaining.bit_count())
        assigned = agg.failure_true.value
        assert assigned and not (assigned & ~remaining)
        groups.append(dict(predicate=f'"{names[key // 4]}" > {key % 4}', key=key,
            importance=agg.importance(remaining.bit_count()), increase=agg.increase(),
            failure=agg.failure(), context=agg.context(),
            failure_true=len(agg.failure_true), failure_false=len(agg.failure_false),
            successful_true=agg.successful_true_count, successful_false=agg.successful_false_count,
            assigned=paths(assigned), all_failure_hits=paths(original[key]),
            previously_assigned_hits=paths(original[key] & ~assigned)))
        remaining &= ~assigned
        del aggregations[key]
        for agg in aggregations.values():
            agg.failure_true.value &= ~assigned
            agg.failure_false.value &= ~assigned
    return dict(groups=groups, unassigned=paths(remaining), failures=len(fail_rows))


def verification(out):
    comparison = AUDIT / 'comparison'
    cohort = json.loads((comparison / 'cohort.json').read_text())
    names = json.loads((comparison / 'predicates.json').read_text())
    checks = []
    for variant in ('before', 'fixed', 'fixed_old_context'):
        prefix = 'before' if variant == 'before' else 'fixed'
        def reader(index):
            with gzip.open(comparison / f'{prefix}-{index:04d}.json.gz', 'rt') as handle:
                value = json.load(handle)
            return np.array([value['observed'], value['true']], dtype=np.uint8)
        actual = group(cohort, names, reader, variant == 'fixed')
        expected = json.loads((comparison / f'{variant}-groups.json').read_text())
        assert len(actual['groups']) == len(expected['groups'])
        assert actual['unassigned'] == expected['unassigned']
        for a, b in zip(actual['groups'], expected['groups']):
            for key, value in b.items():
                assert a[key] == value, (variant, key, a[key], value)
        checks.append(f'Exact saved {variant} grouping and native scores replay')
    for variant, folder in [('before', AUDIT / 'before'), ('fixed', AUDIT / 'after')]:
        ctx = context(folder, 'audit_' + variant, variant == 'before')
        assert ctx[4] == names
        for index in (0, 16, 40):
            actual = masks(ctx, ROOT / cohort[index]['path'])
            with gzip.open(comparison / f'{variant}-{index:04d}.json.gz', 'rt') as handle:
                expected = json.load(handle)
            assert np.array_equal(actual, np.array([expected['observed'], expected['true']]))
        checks.append(f'Exact {variant} raw-log observation replay on three archived cases')
    save(out / 'verification-smoke.json', dict(passed=True, checks=checks))


def score(result, references, quality_fn):
    labels = sorted(set().union(*references.values()))
    quality = quality_fn(result, references, labels)
    supported = [v for v in quality['per_label'].values() if v['support']]
    for row in supported:
        p, r = row['precision'], row['recall']
        row['f0.5'] = 1.25*p*r/(.25*p+r) if p+r else 0
    for key in ('f0.5', 'fragmentation'):
        quality['macro'][key] = sum(row[key] for row in supported)/len(supported)
    return quality


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--workers', type=int, default=3)
    parser.add_argument('--reuse-run', type=Path, help='Reuse a completed controlled replay after checking identical inputs and replica streams.')
    parser.add_argument('--fixed-adapter', type=Path, help='Snapshot this PBFT adapter for the fixed variant.')
    parser.add_argument('--wait', action='store_true', help='Wait for the specified reuse run to finish.')
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    try:
        for variant, commit in [('before', '32167ad5'), ('fixed', '8deae2d7')]:
            for rel in ('src/protocols/pbft.py', 'src/analysis/cache.py',
                        'src/analysis/fault_localization.py', 'src/models/predicates.py', 'scripts/main.py'):
                path = out / 'source' / variant / rel
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(subprocess.check_output(['git', 'show', f'{commit}:{rel}'], cwd=ROOT))
        if args.fixed_adapter:
            (out / 'source/fixed/src/protocols/pbft.py').write_bytes(args.fixed_adapter.read_bytes())
        (out / 'runner.py').write_bytes(Path(__file__).read_bytes())
        if args.wait:
            if not args.reuse_run:
                parser.error('--wait requires --reuse-run')
            deadline=time.monotonic()+4*3600
            save(out/'progress.json',dict(status='waiting_for_existing_replay',source=str(args.reuse_run)))
            print('Waiting for existing replay. Source snapshots saved.',flush=True)
            while not (args.reuse_run/'summary.json').exists():
                if (args.reuse_run/'error.json').exists():
                    raise RuntimeError((args.reuse_run/'error.json').read_text())
                if time.monotonic()>deadline:
                    raise TimeoutError('Dependency did not finish within four hours')
                time.sleep(10)
        quality_module = module('src.analysis._full_quality', AUDIT / 'after/src/analysis/group_quality.py')
        initialize(out)
        names = CONTEXTS['fixed'][4]
        save(out / 'predicates.json', names)
        assert (out / 'source/before/src/models/predicates.py').read_bytes() == (out / 'source/fixed/src/models/predicates.py').read_bytes()
        assert (out / 'source/before/src/analysis/fault_localization.py').read_bytes() == (out / 'source/fixed/src/analysis/fault_localization.py').read_bytes()
        assert (ROOT / 'src/models/predicates.py').read_text() == (out / 'source/fixed/src/models/predicates.py').read_text()
        # Later changes only guard empty inputs in isolate(). Verify the exact
        # scoring functions used here, ignoring comments and Windows newlines.
        def ranker_ast(path):
            return [ast.dump(node) for node in ast.parse(path.read_text()).body
                    if getattr(node, 'name', '') in ('Aggregation', 'most_important')]
        assert ranker_ast(ROOT / 'src/analysis/fault_localization.py') == ranker_ast(out / 'source/fixed/src/analysis/fault_localization.py')
        protocol = CONTEXTS['fixed'][0]
        cohort = []
        for path in sorted((ROOT / 'out copy').rglob('out*.txt')):
            if not path.stem[3:].isdigit():
                continue
            success = protocol.is_successful(str(path))
            assert success == CONTEXTS['before'][0].is_successful(str(path))
            labels = sorted(protocol.classify_run(str(path)))
            assert labels == sorted(CONTEXTS['before'][0].classify_run(str(path)))
            cohort.append(dict(path=path.relative_to(ROOT).as_posix(), sha256=sha(path),
                successful=success, labels=labels,
                thesis_labels=sorted({'Quorum Stall' if x in ('Partition Timeout', 'Non-PP Mutation') else x for x in labels})))
        save(out / 'cohort.json', cohort)
        metadata = dict(started=datetime.now(timezone.utc).isoformat(), command=sys.argv,
            python=sys.version, platform=platform.platform(), workers=args.workers,
            git_head=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
            before_commit='32167ad5', fixed_commit='8deae2d7', runs=len(cohort),
            failures=sum(not r['successful'] for r in cohort), predicates=len(names), wrapped_predicates=4*len(names),
            labels=dict(Counter(label for r in cohort if not r['successful'] for label in r['labels'])),
            scope='All numeric out*.txt logs. No sampling. Fixed binary outcomes and diagnosis labels.',
            tie_break='Sorted base predicate text, then numeric tolerance, matching archived controlled audit.',
            limitations=['Send-record order reconstruction, not independently verified receipt order.',
                'Diagnosis labels are heuristics and can overlap.',
                'Archived 56-run audit included additional uncommitted parser/classifier changes, not reproduced here.'],
            sources={str(p.relative_to(out)): sha(p) for p in (out / 'source').rglob('*.py')})
        metadata['fixed_adapter_override'] = str(args.fixed_adapter) if args.fixed_adapter else None
        metadata['reuse_run'] = str(args.reuse_run) if args.reuse_run else None
        save(out / 'metadata.json', metadata)
        print(json.dumps(metadata), flush=True)
        verification(out)
        print('Smoke verification passed. Starting complete replay.', flush=True)
        (out / 'observations').mkdir()
        tasks = [(str(out), variant, i, row) for i, row in enumerate(cohort) for variant in ('before', 'fixed')]
        completed = Counter()
        if args.reuse_run:
            source=args.reuse_run.resolve()
            assert json.loads((source/'cohort.json').read_text()) == cohort
            assert json.loads((source/'predicates.json').read_text()) == names
            for rel in ('src/protocols/pbft.py','src/analysis/cache.py','src/models/predicates.py'):
                assert (source/'source/before'/rel).read_text() == (out/'source/before'/rel).read_text()
            assert (source/'source/fixed/src/analysis/cache.py').read_text() == (out/'source/fixed/src/analysis/cache.py').read_text()
            prior=context(source/'source/fixed','reuse_prior_fixed',False)[0]
            current=CONTEXTS['fixed'][0]
            def streams(adapter,path):
                parsed=adapter.parse_log(str(path))
                return [[(type(m).__name__, [(slot,getattr(m,slot)) for slot in type(m).__slots__])
                         for m in adapter.filter_messages(parsed,node)] for node in range(4)]
            changed=set()
            for i,row in enumerate(cohort):
                if streams(prior,ROOT/row['path']) != streams(current,ROOT/row['path']):
                    changed.add(i)
            pending=[]
            reused=[]
            for task in tasks:
                _,variant,i,row=task
                if variant=='fixed' and i in changed:
                    pending.append(task)
                    continue
                name=f'{variant}-{i:04d}.npz'
                shutil.copyfile(source/'observations'/name,out/'observations'/name)
                assert sha(source/'observations'/name)==sha(out/'observations'/name)
                completed[variant]+=1
                reused.append(name)
            tasks=pending
            save(out/'reuse-plan.json',dict(source=str(source),reused=len(reused),
                recomputed=len(tasks),changed_fixed_runs=[cohort[i]['path'] for i in sorted(changed)],
                criterion='Same raw SHA256, cohort labels, vocabulary, evaluator and complete per-replica message objects.'))
            print(f'Reused {len(reused)} verified observation files. Recomputing {len(tasks)} changed fixed runs.',flush=True)
        with ProcessPoolExecutor(max_workers=args.workers, initializer=initialize, initargs=(str(out),)) as pool:
            futures = [pool.submit(evaluate, task) for task in tasks]
            for future in as_completed(futures):
                result = future.result()
                completed[result['variant']] += 1
                if sum(completed.values()) % 25 == 0 or sum(completed.values()) == 2*len(cohort):
                    progress = dict(status='evaluating', completed=dict(completed), total=2*len(cohort),
                                    seconds=time.monotonic()-started, updated=datetime.now(timezone.utc).isoformat())
                    save(out / 'progress.json', progress)
                    print(json.dumps(progress), flush=True)
        summaries = {}
        for variant in ('before', 'fixed_old_context', 'fixed'):
            prefix = 'before' if variant == 'before' else 'fixed'
            def reader(index):
                with np.load(out / 'observations' / f'{prefix}-{index:04d}.npz') as data:
                    return np.array([data['observed'], data['true']])
            result = group(cohort, names, reader, variant == 'fixed')
            save(out / f'{variant}-groups.json', result)
            summaries[variant] = dict(groups=len(result['groups']), unassigned=len(result['unassigned']))
            for field in ('labels', 'thesis_labels'):
                references = {r['path']: set(r[field]) for r in cohort if not r['successful']}
                scores = score(result, references, quality_module.quality)
                save(out / f'{variant}-{field}-quality.json', scores)
                summaries[variant][field] = scores['macro']
            print(json.dumps({variant: summaries[variant]}), flush=True)
        assert all(sha(ROOT / r['path']) == r['sha256'] for r in cohort)
        save(out / 'summary.json', dict(runs=len(cohort), failures=metadata['failures'], variants=summaries,
                                      seconds=time.monotonic()-started, raw_hashes_verified=True))
        save(out / 'progress.json', dict(status='complete', completed=dict(completed), total=2*len(cohort),
                                        seconds=time.monotonic()-started))
    except BaseException:
        save(out / 'error.json', dict(error=traceback.format_exc(), seconds=time.monotonic()-started))
        raise


if __name__ == '__main__':
    main()
