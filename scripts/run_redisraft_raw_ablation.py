"""RQ3 ablation with fresh predicate evaluation from schema-5 raw recordings.

Evaluate each raw history once with the full catalog; predicate independence
permits projecting these freshly computed states into the three candidate views.
No previously saved observation file or selected group is an input to selection.
"""
import argparse
from collections import Counter
from datetime import datetime, timezone
import gzip
import json
from multiprocessing import Pool
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.redisraft_isolation import evaluate_scenario, init_worker
from scripts.run_redisraft_ablation_study import jsonl, native_replay, save, sha
from src.analysis.ablation import ObservationAccumulator, score_groups, select_groups
from src.analysis.ablation_redisraft import build_context, selected_witness
from src.protocols.redisraft_local_v5 import project_local_events, read_local_events


def observation_vectors(mapping, names):
    if set(mapping) - set(names) or any(type(value) is not bool for value in mapping.values()):
        raise ValueError('Unexpected raw predicate observation')
    return (np.asarray([name in mapping for name in names], dtype=bool),
            np.asarray([mapping.get(name, False) for name in names], dtype=bool))


def project_states(observed, true, masks):
    if np.any(true & ~observed):
        raise ValueError('Raw true predicate is unobserved')
    return {view: (observed[mask], true[mask]) for view, mask in masks.items()}


def raw_witness(raw, row, context, protocol, predicate):
    directory = raw / '0' / f"tlc_{row['iteration']}.receipts"
    streams = project_local_events(read_local_events(directory, row['iteration'],
        row['_receipt_hashes']), 'read-decode')
    base, tolerance = predicate.rsplit(' > ', 1)
    pairs = selected_witness(protocol, context['by_name'][base.strip('"')], streams, int(tolerance))
    for pair in pairs:
        for side in ('left', 'right'):
            event = pair[side]['raw_event']
            pair[side]['source_file'] = str(directory / f"node_{event['node']}_boot_{event['boot']}.jsonl")
            pair[side]['source_line'] = event['receive_seq'] + 1
    return pairs


def compare_previous(output, reference, views):
    """Reference results enter only here, after every new result is finalized."""
    result = dict(passed=True, reference_run=str(reference), configurations={})
    for view in views:
        old = json.loads((reference / f'{view}.json').read_bytes())
        fresh = json.loads((output / f'{view}.json').read_bytes())
        if old != fresh:
            result['passed'] = False
        result['configurations'][view] = dict(all_result_fields_identical=old == fresh,
            selected_rounds=len(fresh['selection']['groups']),
            all_group_label_score_rows=len(fresh['scores']['per_group']),
            fresh_sha256=sha(output/f'{view}.json'), reference_sha256=sha(reference/f'{view}.json'))
    old_cohort = json.loads((reference/'cohort.json').read_bytes())
    result['cohort_identical'] = old_cohort == json.loads((output/'cohort.json').read_bytes())
    result['passed'] &= result['cohort_identical']
    save(output/'historical-comparison.json', result)
    return result


def run(config_path, output, workers=6, limit=None):
    started = time.monotonic()
    config = json.loads(config_path.read_bytes())
    inputs = dict(labels=(ROOT/config['labels_file']).resolve(),
                  receipt_validation=(ROOT/config['receipt_validation_file']).resolve(),
                  archive=(ROOT/config['archive_file']).resolve())
    before = {name: sha(path) for name, path in inputs.items()}
    if before != config['expected_input_sha256']:
        raise ValueError('Pinned raw dataset/labels/validation input differs')
    raw = (ROOT/config['raw_data_dir']).resolve()
    protocol, contexts = build_context(config)
    names = contexts[config['full_view']]['names']
    full_index = {name: i for i, name in enumerate(names)}
    masks = {view: np.asarray([full_index[n] for n in ctx['names']], dtype=int)
             for view, ctx in contexts.items()}
    rows = {}
    for row in jsonl(inputs['labels']):
        name = f"run_{row['run']}/iter_{row['iteration']:05d}"
        if name in rows:
            raise ValueError('Duplicate raw scenario identity')
        rows[name] = row
    rows = dict(sorted(rows.items()))
    cohort = []
    for name, row in rows.items():
        successful = row['classification'] == 'no_recorded_failure'
        positive = set(row['root_cause_labels'])
        if successful == bool(row['failure_detected']) or not positive <= set(config['labels']):
            raise ValueError('Frozen outcome/diagnosis mismatch')
        known = set(config['labels']) if row['review_status'] in ('confirmed','supported','not_applicable') else positive
        cohort.append(dict(id=name, successful=successful, labels=sorted(positive),
                           known_labels=sorted(known), review_status=row['review_status']))
    support = {label: sum(label in r['labels'] for r in cohort) for label in config['labels']}
    if len(cohort) != config['expected_runs'] or sum(not r['successful'] for r in cohort) != config['expected_failures'] or support != config['expected_label_support']:
        raise ValueError('Historical cohort or label support differs')
    if limit is not None:
        if not 1 <= limit <= len(cohort):
            raise ValueError('Invalid smoke size')
        indices = sorted(set(int(i) for i in np.linspace(0, len(cohort)-1, limit)))
        cohort = [cohort[i] for i in indices]
        rows = {r['id']: rows[r['id']] for r in cohort}
    if workers < 1:
        raise ValueError('Workers must be positive')
    validation = json.loads(inputs['receipt_validation'].read_bytes())['receipt_sha256']
    for row in rows.values():
        row['_receipt_hashes'] = validation[str(row['iteration'])]
    output.mkdir(parents=True, exist_ok=False)
    source_files = ['scripts/run_redisraft_raw_ablation.py', 'scripts/redisraft_isolation.py',
        'scripts/run_redisraft_ablation_study.py', 'scripts/report_ablation_study.py',
        'src/analysis/ablation.py', 'src/analysis/ablation_redisraft.py',
        'src/analysis/fault_localization.py', 'src/analysis/redisraft_grammar.py',
        'src/analysis/cache.py', 'src/models/predicates.py', 'src/protocols/base.py',
        'src/protocols/redisraft.py', 'src/protocols/redisraft_labels.py',
        'src/protocols/redisraft_receipts.py', 'src/protocols/redisraft_local_v5.py']
    source_files = sorted(set(source_files + ['scripts/main.py'] +
        [p.relative_to(ROOT).as_posix() for p in (ROOT/'src').rglob('*.py')]))
    code_hashes = {path: sha(ROOT/path) for path in source_files}
    metadata = dict(status='running', input_mode='raw_schema5_recordings',
        started_at=datetime.now(timezone.utc).isoformat(), command=sys.argv,
        git_commit=subprocess.check_output(['git','rev-parse','HEAD'], text=True).strip(),
        branch=subprocess.check_output(['git','branch','--show-current'], text=True).strip(),
        git_status=subprocess.check_output(['git','status','--short','-uno'], text=True),
        python=sys.version, numpy=np.__version__, platform=platform.platform(), machine=platform.node(),
        workers=workers, smoke=limit is not None, seed=None, repetitions=1,
        raw_data_dir=str(raw), input_sha256=before, source_sha256=code_hashes,
        config_sha256=sha(config_path), observations_file='observations-from-raw.jsonl.gz',
        representation='Raw schema-5 boot-local handoff streams. Evaluate full catalog once; restrict candidate eligibility for each view without filtering its history.',
        limitations=['Handoff order does not prove completed enqueue or handler execution.',
            'Labels describe overlapping recorded effects; selected predicates are diagnostic hints, not proof of a root cause.'])
    save(output/'metadata.json', metadata)
    save(output/'config.json', config)
    save(output/'cohort.json', cohort)
    for relative in source_files:
        target = output/'source'/relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT/relative, target)
    accs = {view: ObservationAccumulator(cohort, ctx['names']) for view, ctx in contexts.items()}
    success_examples = {view: {} for view in contexts}
    try:
        with Pool(workers, initializer=init_worker, initargs=(config['max_comparisons'],None,True,'read-decode')) as pool, \
                gzip.open(output/metadata['observations_file'], 'wt', encoding='utf-8', compresslevel=1) as states:
            evaluated = pool.imap(evaluate_scenario, ((raw, row) for row in rows.values()), chunksize=16)
            for i, ((name, row), (reasons, mapping)) in enumerate(zip(rows.items(), evaluated), 1):
                if reasons:
                    raise ValueError(f'Unexpected raw replay exclusion: {name}: {reasons}')
                observed, true = observation_vectors(mapping, names)
                successful = row['classification'] == 'no_recorded_failure'
                states.write(json.dumps(dict(name=name,successful=successful,
                    true=np.flatnonzero(true).tolist(), observed=np.flatnonzero(observed).tolist()),
                    separators=(',',':'))+'\n')
                for view, (o, t) in project_states(observed, true, masks).items():
                    accs[view].add(name, o, t)
                    if successful:
                        for j in np.flatnonzero(t):
                            success_examples[view].setdefault(accs[view].names[int(j)], name)
                if i % 1000 == 0 or i == len(rows):
                    print(f'{i}/{len(rows)} raw executions evaluated for all three views; {time.monotonic()-started:.1f}s', flush=True)
        native_checks, witnesses, summaries, examples = {}, [], {}, []
        for view, acc in accs.items():
            context = contexts[view]
            selection = select_groups(acc, protocol.filter_aggregation)
            native_checks[view] = native_replay(acc, selection, output/f'{view}-native-isolation.log')
            descriptions = {c['name']: c for c in context['candidates']}
            for group in selection['groups']:
                group.update({k:v for k,v in descriptions[group['predicate']].items() if k != 'name'})
                assigned = group['assigned'][0]
                successful = success_examples[view].get(group['predicate'])
                examples.append(dict(view=view,rank=group['rank'],predicate=group['predicate'],
                    assigned_example=assigned,successful_example=successful,evidence_type='raw-event pair witness'))
                for role, name in [('assigned_failure', assigned), ('successful_match', successful)]:
                    if name is not None:
                        pairs = raw_witness(raw, rows[name], context, protocol, group['predicate'])
                        witnesses.append(dict(view=view, rank=group['rank'], predicate=group['predicate'],
                            role=role, execution=name, pairs=pairs))
            result = dict(selection=selection, scores=score_groups(selection, cohort, config['labels']),
                base_predicates=len(context['by_name']), candidate_variants=len(context['names']),
                eligible_events=sorted(context['view'].events))
            save(output/f'{view}.json', result)
            summaries[view] = dict(base_predicates=len(context['by_name']), candidate_variants=len(context['names']),
                groups=len(selection['groups']), assigned=sum(len(g['assigned']) for g in selection['groups']),
                unassigned=len(selection['unassigned']))
            print(view, summaries[view], flush=True)
        save(output/'native-verification.json', native_checks)
        save(output/'raw-event-witnesses.json', witnesses)
        save(output/'membership-examples.json', examples)
        if {name:sha(path) for name,path in inputs.items()} != before or any(sha(ROOT/p) != digest for p,digest in code_hashes.items()):
            raise ValueError('Raw inputs or analysis source changed during replay')
        failures = sum(not row['successful'] for row in cohort)
        save(output/'summary.json', dict(protocol='redisraft',runs=len(cohort),failures=failures,
            successes=len(cohort)-failures,label_support={label:sum(label in r['labels'] for r in cohort) for label in config['labels']},
            configurations=summaries,seconds=time.monotonic()-started,input_and_source_hashes_verified=True,
            input_mode='raw_schema5_recordings', raw_records_evaluated=len(rows),
            fresh_observation_output=metadata['observations_file']))
        if limit is None:
            comparison = compare_previous(output, (ROOT/config['reference_run']).resolve(), contexts)
            if not comparison['passed']:
                raise ValueError('Fresh results differ from historical ablation; inspect historical-comparison.json')
        metadata.update(status='complete', finished_at=datetime.now(timezone.utc).isoformat())
        save(output/'metadata.json', metadata)
    except BaseException as error:
        metadata.update(status='failed', error=repr(error))
        save(output/'metadata.json', metadata)
        raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--workers', type=int, default=6)
    parser.add_argument('--limit', type=int)
    args = parser.parse_args()
    run(args.config.resolve(), args.out.resolve(), args.workers, args.limit)
