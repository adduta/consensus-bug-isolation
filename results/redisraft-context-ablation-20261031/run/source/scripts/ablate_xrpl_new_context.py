#!/usr/bin/env python3
"""Controlled observed-context replay; immutable source is the verified provisional run."""
import argparse
import gzip
import json
import shutil
import sys
import time
from collections import Counter
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import xrpl_new_isolation as runner


def convert_state(state, groups, node_ids, width, base_count):
    """Old >0 observation exactly recovers any-node observation if groups cover nodes."""
    if not groups or set().union(*map(set, groups)) != set(node_ids):
        raise ValueError('Cannot recover any-node context: groups do not cover all observers')
    observed, true = set(state['observed']), set(state['true'])
    if len(observed) != len(state['observed']) or len(true) != len(state['true']):
        raise ValueError('Duplicate state indices')
    if not true <= observed or any(i < 0 or i >= width * base_count for i in observed):
        raise ValueError('Invalid saved state')
    supported = max(map(len, groups))
    if supported > width:
        raise ValueError('Topology exceeds catalog width')
    for indices in (observed, true):
        for i in indices:
            base, threshold = divmod(i, width)
            if threshold >= supported or not set(range(base * width, i + 1)) <= indices:
                raise ValueError('Original threshold states must be supported and downward closed')
    expanded = sorted(base * width + threshold for base in range(base_count)
                      if base * width in observed for threshold in range(supported))
    if not observed <= set(expanded):
        raise ValueError('Any-observer context must include the original context')
    return dict(state, observed=expanded)


def best_fit_rows(metrics):
    """Best category per assigned group by exact F1; alphabetical label ties retained."""
    result = []
    for rank in sorted({r['rank'] for r in metrics['per_group']}):
        rows = [r for r in metrics['per_group'] if r['rank'] == rank and r['f1'] is not None]
        exact = lambda r: Fraction(2*r['tp'], 2*r['tp'] + r['fp'] + r['fn'])
        maximum = max(map(exact, rows))
        tied = sorted((r for r in rows if exact(r) == maximum), key=lambda r: r['label'])
        result.append(dict(tied[0], tied_best_labels=[r['label'] for r in tied]))
    return result


def summarize(out, selection, metrics, baseline_metrics, cohort):
    fits = best_fit_rows(metrics)
    runner.write_json(out / 'best-fit-labels.json', fits)
    lines = ['# XRPL observed-context ablation', '',
        'Provisional cohort: 902 failures and 75 successes; one adapter exclusion and seven indexed invalid cases.',
        'Only observation context changes. Truth, trust, catalog, ordering, outcomes and labels stay fixed.',
        'Best fit means highest exact category F1 within each assigned group; label ties are retained.',
        'Category precision uses assigned failures, not successful matches. These are in-cohort scores.', '',
        '| Round | Actual selected predicate | Assigned | Successful matches | Best label(s) | Precision | Recall | F1 | F0.5 | Increase | Importance |',
        '|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|']
    for group, fit in zip(selection['groups'], fits):
        values = ' | '.join(f'{fit[k]:.6f}' for k in ('precision','recall','f1','f0_5'))
        lines.append(f"| {group['rank']} | `{group['predicate']}` | {len(group['assigned'])} | "
            f"{len(group['successful_matches'])} | {', '.join(fit['tied_best_labels'])} | {values} | "
            f"{group['increase']:.9f} | {group['importance']:.9f} |")
    lines += ['', '## Best group per category', '',
        '| Category | Old round | Old F1 | New round | Precision | Recall | F1 | F0.5 |',
        '|---|---:|---:|---:|---:|---:|---:|---:|']
    for label, row in metrics['best'].items():
        old = baseline_metrics['best'][label]
        values = ' | '.join(f'{row[k]:.6f}' for k in ('precision','recall','f1','f0_5'))
        lines.append(f"| {label} | {old['rank']} | {old['f1']:.6f} | {row['rank']} | {values} |")
    unique = set().union(*(set(g['successful_matches']) for g in selection['groups']))
    lines += ['', f"Unassigned failures: {len(selection['unassigned'])}. Unique successful matches: {len(unique)}/75.",
              '', '## Label provenance', '']
    for (label, source), count in sorted(Counter((c['violation_type'], c['label_source'])
                                               for c in cohort if c['outcome']=='violation').items()):
        lines.append(f'- {label}: {source} ({count}).')
    (out / 'SUMMARY.md').write_text('\n'.join(lines)+'\n', encoding='utf-8')


def run(config, out):
    source = Path(config['source_run']).resolve()
    read = lambda name: json.loads((source / name).read_text(encoding='utf-8'))
    prior_config, catalog, cohort = read('config.json'), read('catalog.json'), read('analysis-cohort.json')
    if source == out or source in out.parents:
        raise ValueError('Output must be separate from source')
    for root in prior_config['roots']:
        raw = Path(root['path']).resolve()
        if out == raw or raw in out.parents:
            raise ValueError('Output cannot be inside recordings')
    if config['observation_policy'] != 'any_observer_v1':
        raise ValueError('This ablation changes threshold context to any-observer context only')
    if prior_config.get('observation_policy', 'threshold_observers_v1') != 'threshold_observers_v1':
        raise ValueError('Source must use the original threshold context')
    verification = read('verification.json')
    if not all(verification.get(k) for k in ('ordinary_set_selection_equal',
              'saved_states_reproduce_selection_and_metrics', 'literal_witnesses_verified')):
        raise ValueError('Source must be a verified completed run')
    counts = dict(Counter(c['outcome'] for c in cohort))
    accounting = read('cohort-accounting.json')
    if counts != {'violation': 902, 'ok': 75} or accounting['available'] != 985 or accounting['indexed_invalid'] != 7 or accounting['provisional_exclusions'] != 1:
        raise ValueError('Unexpected cohort: no exclusions may change')
    from src.protocols.xrpl_new import XRPLNewProtocol, predictor_names
    predicates = XRPLNewProtocol().catalog(prior_config['max_comparisons'])
    width = catalog['max_observers']
    if catalog['base_predicates'] != list(map(str, predicates)) or catalog['predictors'] != predictor_names(predicates, width):
        raise ValueError('Catalog changed')
    current_config = dict(prior_config, observation_policy='any_observer_v1')
    provenance = runner.provenance(current_config)
    if provenance['dependencies'] != read('provenance.json')['dependencies']:
        raise ValueError('Dependency versions changed')
    out.mkdir(parents=True, exist_ok=False)
    started = time.perf_counter()
    manifest = []
    def copy(name, target=None):
        origin = source / name
        digest = runner.sha256(origin)
        destination = out / (target or name)
        shutil.copyfile(origin, destination)
        if runner.sha256(destination) != digest:
            raise ValueError('Copy hash mismatch: ' + name)
        manifest.append(dict(path=name, target=destination.name, sha256=digest, bytes=origin.stat().st_size))
    def progress(phase, **values):
        runner.write_json(out/'progress.json', dict(phase=phase, **values))
        print(phase, values, flush=True)
    try:
        runner.write_json(out/'provenance.json', provenance)
        runner.write_json(out/'ablation-config.json', config)
        runner.write_json(out/'config.json', current_config)
        runner.snapshot_sources(out)
        snapshot = json.loads((out/'source-manifest.json').read_text())
        for relative in ('scripts/ablate_xrpl_new_context.py', 'tests/test_xrpl_new_context.py'):
            target = out/'source'/relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT/relative, target)
            snapshot.append(dict(path=relative, sha256=runner.sha256(target)))
        runner.write_json(out/'source-manifest.json', snapshot)
        for name in ('catalog.json','analysis-cohort.json','cohort-accounting.json','provisional-exclusions.json','exclusions.json','cohort.jsonl'):
            copy(name)
        for name in ('config.json','provenance.json','source-manifest.json','verification.json','selection.json','metrics.json','states.jsonl.gz'):
            copy(name, 'baseline-'+name)
        with gzip.open(out/'baseline-states.jsonl.gz', 'rt') as stream:
            states = [json.loads(line) for line in stream]
        if [s['id'] for s in states] != [c['id'] for c in cohort] or len({s['id'] for s in states}) != 977:
            raise ValueError('State/cohort partition mismatch')
        progress('baseline_replay')
        old_selection, old_metrics = runner.select_and_score(cohort, catalog['predictors'], states)
        if old_selection != read('selection.json') or old_metrics != read('metrics.json'):
            raise ValueError('Original selection/metrics did not reproduce')
        runner.verify_selection_with_sets(cohort, catalog['predictors'], states, old_selection)
        progress('expanding_context')
        changed, added, expanded = 0, 0, []
        with runner.compressed_writer(out/'states.jsonl.gz') as stream:
            for state in states:
                key = state['evidence_key']
                copy(f'inputs-{key}.json')
                copy(f'witness-candidates-{key}.json.gz')
                info = read(f'inputs-{key}.json')
                new = convert_state(state, info['observer_groups'], range(len(info['author_groups'])), width, len(predicates))
                changed += new['observed'] != state['observed']
                added += len(new['observed']) - len(state['observed'])
                expanded.append(new)
                stream.write(json.dumps(new, sort_keys=True)+'\n')
        runner.write_json(out/'reused-evidence-manifest.json', dict(source_run=str(source), files=manifest))
        runner.write_json(out/'context-change.json', dict(changed_cases=changed, added_observed_states=added,
            true_states_unchanged=True, fully_unobserved_bases_unchanged=True, cases=977))
        progress('selecting', changed_cases=changed, added_observed_states=added)
        selection, metrics = runner.select_and_score(cohort, catalog['predictors'], expanded)
        runner.verify_selection_with_sets(cohort, catalog['predictors'], expanded, selection)
        runner.write_json(out/'selection.json', selection)
        runner.write_json(out/'metrics.json', metrics)
        summarize(out, selection, metrics, old_metrics, cohort)
        progress('retaining_literal_witnesses', selected=len(selection['groups']))
        runner.retain_selected_witnesses(out, catalog['predictors'], expanded, selection, width,
                                        {r['part']:r['path'] for r in prior_config['roots']})
        runner.render_report(out, cohort, selection, metrics, False)
        progress('verifying')
        verified = runner.verify_results(out)
        runner.write_json(out/'verification.json', dict(verified, ordinary_set_selection_equal=True,
            original_selection_and_metrics_reproduced=True, true_states_unchanged=True, cases=977))
        progress('complete', evaluated=977, selected=len(selection['groups']), unassigned=len(selection['unassigned']))
    except Exception as error:
        progress('failed', error=repr(error))
        raise
    finally:
        runner.write_json(out/'resources.json', dict(elapsed_seconds=time.perf_counter()-started,
            peak_working_set_bytes=runner.peak_memory_bytes(), temporary_storage_bytes=0,
            retained_output_bytes=sum(p.stat().st_size for p in out.rglob('*') if p.is_file())))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    run(json.loads(args.config.read_text()), args.out.resolve())
