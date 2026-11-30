#!/usr/bin/env python3
"""Finalize an explicitly reduced xrpl_new cohort from retained evaluated states."""
import argparse
import gzip
import json
import shutil
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import xrpl_new_isolation as runner


def validate_partition(cases, states, dispositions, exclusions):
    """No implicit exclusions, missing states, duplicates, or changed outcomes."""
    ids = [c['id'] for c in cases]
    state_ids = [s['id'] for s in states]
    excluded_ids = [e['id'] for e in exclusions]
    blocked_ids = [e['id'] for e in dispositions['blocked']]
    for values in (ids, state_ids, excluded_ids, blocked_ids, dispositions['analyzed']):
        if len(values) != len(set(values)):
            raise ValueError('Duplicate IDs in retained evidence or exclusions')
    if set(excluded_ids) != set(blocked_ids):
        raise ValueError('Explicit exclusions must match all and only blocked cases')
    if any(not e.get('reason') or not e.get('authorization') for e in exclusions):
        raise ValueError('Every provisional exclusion needs reason and authorization')
    if state_ids != dispositions['analyzed']:
        raise ValueError('Saved states do not match ordered evaluated dispositions')
    invalid = {c['id'] for c in cases if c['disposition'] == 'indexed_invalid'}
    candidates = [c for c in cases if c['id'] not in invalid]
    if any(c['disposition'] != 'candidate_pending_decode_and_policy' or
           c['outcome'] not in ('ok', 'violation') for c in candidates):
        raise ValueError('Unexpected candidate disposition or outcome')
    included = [c for c in candidates if c['id'] not in set(excluded_ids)]
    if [c['id'] for c in included] != state_ids or not set(excluded_ids) <= {c['id'] for c in candidates}:
        raise ValueError('Cohort is not partitioned exactly into evaluated, blocked and indexed invalid')
    if any(not set(s['true']) <= set(s['observed']) for s in states):
        raise ValueError('True states must be observed')
    return included


def finalize(config, out):
    source = Path(config['source_run']).resolve()
    if out == source or source in out.parents:
        raise ValueError('Fresh output must be separate from the retained source run')
    read = lambda name: json.loads((source / name).read_text())
    prior_config = read('config.json')
    for root in prior_config['roots']:
        raw = Path(root['path']).resolve()
        if out == raw or raw in out.parents:
            raise ValueError('Output cannot be inside recordings')
    cases = [json.loads(line) for line in (source / 'cohort.jsonl').read_text().splitlines()]
    with gzip.open(source / 'states.jsonl.gz', 'rt') as stream:
        states = [json.loads(line) for line in stream]
    included = validate_partition(cases, states, read('adapter-dispositions.json'), config['exclusions'])
    catalog = read('catalog.json')
    from src.protocols.xrpl_new import XRPLNewProtocol, predictor_names
    predicates = XRPLNewProtocol().catalog(prior_config['max_comparisons'])
    if (catalog['base_predicates'] != list(map(str, predicates)) or
            catalog['predictors'] != predictor_names(predicates, catalog['max_observers'])):
        raise ValueError('Current catalog differs from the retained catalog')
    manifest = read('source-manifest.json')
    for item in manifest:
        if item['path'].startswith(('src/', 'scripts/')):
            if runner.sha256(ROOT / item['path']) != item['sha256']:
                raise ValueError('Analysis source changed since state generation: ' + item['path'])
    prior_provenance = read('provenance.json')
    current = runner.provenance(prior_config)
    if current['dependencies'] != prior_provenance['dependencies']:
        raise ValueError('Dependency versions changed since state generation')
    out.mkdir(parents=True, exist_ok=False)
    started = time.perf_counter()
    try:
        runner.write_json(out / 'provenance.json', current)
        runner.write_json(out / 'finalization-config.json', config)
        runner.snapshot_sources(out)
        snapshot_manifest = json.loads((out / 'source-manifest.json').read_text())
        for relative in ('scripts/finalize_xrpl_new.py', 'tests/test_finalize_xrpl_new.py'):
            shutil.copyfile(ROOT / relative, out / 'source' / relative)
            snapshot_manifest.append(dict(path=relative, sha256=runner.sha256(ROOT / relative)))
        runner.write_json(out / 'source-manifest.json', snapshot_manifest)
        files = ['config.json', 'catalog.json', 'states.jsonl.gz', 'cohort.jsonl', 'summary.json',
                 'exclusions.json', 'selection-scope.json', 'adapter-dispositions.json',
                 'provenance.json', 'source-manifest.json', 'resources.json', 'inventory-source.json']
        files += [f'{prefix}-{state["evidence_key"]}.{suffix}' for state in states
                  for prefix, suffix in [('inputs', 'json'), ('witness-candidates', 'json.gz')]]
        source_manifest = []
        for name in files:
            original = source / name
            source_manifest.append(dict(path=name, sha256=runner.sha256(original), bytes=original.stat().st_size))
            # Source-only metadata stays under a distinct name, never overwriting finalization provenance.
            target = out / (('source-' + name) if name in
                ('provenance.json', 'source-manifest.json', 'resources.json', 'selection-scope.json',
                 'adapter-dispositions.json') else name)
            shutil.copyfile(original, target)
            if runner.sha256(target) != source_manifest[-1]['sha256']:
                raise ValueError('Evidence copy mismatch: ' + name)
        runner.write_json(out / 'reused-evidence-manifest.json', dict(source_run=str(source), files=source_manifest))
        runner.write_json(out / 'provisional-exclusions.json', [dict(e,
            source_part=next(c['source_part'] for c in cases if c['id'] == e['id']),
            original_outcome=next(c['outcome'] for c in cases if c['id'] == e['id'])) for e in config['exclusions']])
        runner.write_json(out / 'cohort-accounting.json', dict(available=len(cases), evaluated=len(states),
            outcomes=dict(Counter(c['outcome'] for c in included)),
            indexed_invalid=sum(c['disposition'] == 'indexed_invalid' for c in cases),
            provisional_exclusions=len(config['exclusions']), all_available_accounted_once=True,
            evaluation_status='provisional_reduced_cohort'))
        print('Checkpoint and cohort validated; selecting predicates.', flush=True)
        selection, metrics = runner.select_and_score(included, catalog['predictors'], states)
        runner.verify_selection_with_sets(included, catalog['predictors'], states, selection)
        runner.write_json(out / 'selection.json', selection)
        runner.write_json(out / 'metrics.json', metrics)
        runner.write_json(out / 'analysis-cohort.json', included)
        print('Selection verified against ordinary sets; retaining literal witnesses.', flush=True)
        runner.retain_selected_witnesses(out, catalog['predictors'], states, selection,
            catalog['max_observers'], {r['part']: r['path'] for r in prior_config['roots']})
        runner.render_report(out, included, selection, metrics, False)
        report = out / 'REPORT.md'
        report.write_text('# PROVISIONAL: one user-approved adapter exclusion\n\n'
            'This evaluates 977 cases (902 failed, 75 successful). Seven indexed invalid cases and\n'
            'one additional unmapped-author case are separately excluded. It is not a completed\n'
            '978-candidate evaluation. See provisional-exclusions.json and cohort-accounting.json.\n\n'
            + report.read_text(encoding='utf-8'), encoding='utf-8')
        verification = runner.verify_results(out)
        runner.write_json(out / 'verification.json', dict(verification, ordinary_set_selection_equal=True,
            cases=len(included), reused_states_match_original=True))
        runner.write_json(out / 'progress.json', dict(phase='complete', evaluation_status='provisional_reduced_cohort',
            evaluated=len(included), excluded_blocked_cases=len(config['exclusions'])))
        print(json.dumps(verification), flush=True)
    finally:
        runner.write_json(out / 'resources.json', dict(finalization_elapsed_seconds=time.perf_counter()-started,
            peak_working_set_bytes=runner.peak_memory_bytes(), temporary_storage_bytes=0,
            retained_output_bytes=sum(p.stat().st_size for p in out.rglob('*') if p.is_file())))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', required=True, type=Path)
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    finalize(json.loads(args.config.read_text()), args.out.resolve())


if __name__ == '__main__':
    main()
