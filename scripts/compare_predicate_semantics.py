"""Recompute the complete PBFT vocabulary on a deterministic stratified cohort.

Before sources must be preserved before editing. No existing experiment caches
are read. Labels are frozen once and never passed to predicate selection.
"""
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import platform
import sys
import time
from collections import defaultdict, Counter
from datetime import datetime, timezone

from src.analysis.cache import build_predicates, evaluate_messages
from src.analysis.fault_localization import Aggregation, filter_increase, most_important
from src.analysis.group_quality import quality
from src.protocols.pbft import PBFTProtocol


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True))


def old_modules(before):
    modules = []
    for name, rel in [('src.protocols._before_pbft', 'src/protocols/pbft.py'),
                      ('src.analysis._before_cache', 'src/analysis/cache.py')]:
        spec = importlib.util.spec_from_file_location(name, before / rel)
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        spec.loader.exec_module(module)
        modules.append(module)
    old_pbft, old_cache = modules
    # Execute the preserved evaluator loop verbatim, with an in-memory return.
    source = (before / 'src/analysis/cache.py').read_text()
    start = source.index('    active_predicates_by_type: dict', source.index('def generate_predicate_cache'))
    end = source.index('    output_lines = [', start)
    exec('def evaluate_before(messages, predicates_by_type):\n' + source[start:end]
         + '    return all_predicate_states\n', old_cache.__dict__)
    return old_pbft.PBFTProtocol, old_cache.evaluate_before


def masks(protocol, path, catalog, evaluator, names):
    observed = bytearray(len(names))
    true = bytearray(len(names))
    parsed = protocol.parse_log(str(path))
    for node in range(protocol.get_num_nodes()):
        states = evaluator(protocol.filter_messages(parsed, node), catalog)
        for state in states:
            index = names[str(state)]
            if state.observed:
                observed[index] |= 1 << node
            if state.observed_true:
                true[index] |= 1 << node
    return dict(observed=list(observed), true=list(true))


def group(aggregations, failed, names):
    remaining = set(failed)
    original = {k: set(v.failure_true) for k, v in aggregations.items()}
    groups = []
    while remaining:
        candidates = filter_increase(aggregations)
        if not candidates:
            break
        key, value = most_important(dict(sorted(candidates.items())), len(remaining))
        assigned = set(value.failure_true)
        if not assigned:
            raise RuntimeError('No grouping progress')
        groups.append(dict(predicate=f'"{names[key // 4]}" > {key % 4}',
                           importance=value.importance(len(remaining)),
                           increase=value.increase(), failure=value.failure(), context=value.context(),
                           assigned=sorted(assigned), all_failure_hits=sorted(original[key]),
                           previously_assigned_hits=sorted(original[key] - assigned)))
        remaining -= assigned
        del aggregations[key]
        for agg in aggregations.values():
            agg.failure_true.difference_update(assigned)
            agg.failure_false.difference_update(assigned)
    return dict(groups=groups, unassigned=sorted(remaining), failures=len(failed))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--before', type=Path, required=True)
    parser.add_argument('--after', type=Path, help='Fixed source snapshot; defaults to sibling after directory')
    parser.add_argument('--data', type=Path, default=Path('out copy'))
    parser.add_argument('--per-stratum', type=int, default=2,
                        help='Runs per campaign/outcome; 0 selects all runs')
    args = parser.parse_args()
    if args.per_stratum < 0:
        parser.error('--per-stratum must be nonnegative')
    args.out.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    after = args.after or args.before.parent / 'after'
    fixed_modules = []
    for name, rel in [('src.protocols._fixed_pbft', 'src/protocols/pbft.py'),
                      ('src.analysis._fixed_cache', 'src/analysis/cache.py')]:
        spec = importlib.util.spec_from_file_location(name, after / rel)
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        spec.loader.exec_module(module)
        fixed_modules.append(module)
    fixed_protocol = fixed_modules[0].PBFTProtocol
    fixed_evaluator = fixed_modules[1].evaluate_messages
    protocol = fixed_protocol()
    strata = defaultdict(list)
    for path in sorted(args.data.rglob('out*.txt')):
        if path.stem[3:].isdigit():
            successful = protocol.is_successful(str(path))
            strata[path.parent.name, successful].append(path)
    cohort = []
    for key, paths in sorted(strata.items()):
        paths.sort(key=lambda p: hashlib.sha256(p.as_posix().encode()).hexdigest())
        for path in paths[:args.per_stratum or None]:
            cohort.append(dict(path=path.as_posix(), successful=key[1], sha256=digest(path),
                               labels=sorted(protocol.classify_run(str(path)))))
    save(args.out / 'cohort.json', cohort)
    source_files = ['src/protocols/pbft.py', 'src/analysis/cache.py', 'scripts/main.py',
                    'src/analysis/fault_localization.py', 'src/analysis/group_quality.py',
                    'scripts/compare_predicate_semantics.py']
    metadata = dict(started=datetime.now(timezone.utc).isoformat(), command=sys.argv,
                    python=sys.version, platform=platform.platform(),
                    sources={p: digest(p) for p in source_files},
                    before={str(p.relative_to(args.before)): digest(p)
                            for p in args.before.rglob('*.py')},
                    fixed_sources={str(p.relative_to(after)): digest(p) for p in after.rglob('*.py')},
                    cohort_size=len(cohort), per_stratum=args.per_stratum,
                    selection='SHA256(path) order within campaign and binary outcome; no predicate-based selection',
                    ordering='Archived send-record order; receipt order unverified without matching harness',
                    grammar='Full current 0-3 assertion grammar, thresholds 1-4, tolerances 0-3')
    save(args.out / 'metadata.json', metadata)
    old_protocol, old_evaluator = old_modules(args.before)
    predicates, _ = build_predicates(protocol)
    names = sorted(str(p) for p in predicates)
    name_ids = {name: i for i, name in enumerate(names)}
    assert len(name_ids) == len(names)
    save(args.out / 'predicates.json', names)
    for variant, cls, evaluator in [('before', old_protocol, old_evaluator),
                                     ('fixed', fixed_protocol, fixed_evaluator)]:
        adapter = cls()
        ps, catalog = build_predicates(adapter)
        assert sorted(str(p) for p in ps) == names
        for index, row in enumerate(cohort):
            result = masks(adapter, Path(row['path']), catalog, evaluator, name_ids)
            with gzip.open(args.out / f'{variant}-{index:04d}.json.gz', 'wt') as f:
                json.dump(result, f)
            print(f'{variant}: {index + 1}/{len(cohort)}', flush=True)
    changes = Counter()
    changed_runs = []
    for index, row in enumerate(cohort):
        with gzip.open(args.out / f'before-{index:04d}.json.gz', 'rt') as f:
            before = json.load(f)
        with gzip.open(args.out / f'fixed-{index:04d}.json.gz', 'rt') as f:
            fixed = json.load(f)
        obs = sum(a != b for a, b in zip(before['observed'], fixed['observed']))
        true = sum(a != b for a, b in zip(before['true'], fixed['true']))
        changes.update(observed_masks=obs, true_masks=true)
        if obs or true:
            changed_runs.append(dict(path=row['path'], observed_masks=obs, true_masks=true))
    save(args.out / 'changed-runs.json', changed_runs)
    failed = {r['path'] for r in cohort if not r['successful']}
    references = {r['path']: set(r['labels']) for r in cohort if not r['successful']}
    summaries = {}
    for variant in ('before', 'fixed_old_context', 'fixed'):
        aggregations = {}
        for index, row in enumerate(cohort):
            prefix = 'before' if variant == 'before' else 'fixed'
            with gzip.open(args.out / f'{prefix}-{index:04d}.json.gz', 'rt') as f:
                data = json.load(f)
            for pred_id, (obs, truth) in enumerate(zip(data['observed'], data['true'])):
                if variant == 'fixed' and not obs:
                    continue
                count = truth.bit_count()
                for tolerance in range(4):
                    key = pred_id * 4 + tolerance
                    if key not in aggregations:
                        aggregations[key] = Aggregation()
                    agg = aggregations[key]
                    if row['successful']:
                        if count > tolerance:
                            agg.successful_true_count += 1
                        else:
                            agg.successful_false_count += 1
                    elif count > tolerance:
                        agg.failure_true.add(row['path'])
                    else:
                        agg.failure_false.add(row['path'])
        result = group(aggregations, failed, names)
        scores = quality(result, references, protocol.get_bug_types())
        save(args.out / f'{variant}-groups.json', result)
        save(args.out / f'{variant}-quality.json', scores)
        summaries[variant] = dict(groups=len(result['groups']), unassigned=len(result['unassigned']),
                                  first_predicate=result['groups'][0]['predicate'] if result['groups'] else None,
                                  macro=scores['macro'])
    for row in cohort:
        assert digest(row['path']) == row['sha256']
        assert sorted(protocol.classify_run(row['path'])) == row['labels']
    save(args.out / 'summary.json', dict(variants=summaries, changes=dict(changes),
         changed_runs=len(changed_runs), runs=len(cohort), failures=len(failed),
         predicates=len(names), seconds=time.monotonic()-started,
         interpretation='Exploratory stratified cohort; not a full-corpus performance estimate'))
    print(json.dumps(summaries, indent=2), flush=True)


if __name__ == '__main__':
    main()
