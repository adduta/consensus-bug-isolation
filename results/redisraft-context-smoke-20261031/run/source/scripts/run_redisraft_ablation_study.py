"""Rerun native ISOLATION on fixed saved RedisRaft observations, never fuzz."""
import argparse
from contextlib import redirect_stdout
from datetime import datetime, timezone
import gzip
import hashlib
import json
from pathlib import Path
import platform
import subprocess
import sys
import time
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.analysis.ablation import ObservationAccumulator, score_groups, select_groups
from src.analysis.ablation_redisraft import build_context
from src.analysis import fault_localization as native


def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1024*1024), b''):
            h.update(block)
    return h.hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True)+'\n', encoding='utf-8')


def jsonl(path):
    opener = gzip.open if path.suffix == '.gz' else open
    with opener(path, 'rt', encoding='utf-8') as stream:
        for line in stream:
            yield json.loads(line)


def state_vectors(row, width):
    def indices(values):
        if not isinstance(values, list) or any(type(v) is not int or not 0 <= v < width for v in values):
            raise ValueError('Invalid saved observation index')
        if len(values) != len(set(values)):
            raise ValueError('Duplicate saved observation index')
        return values
    true = np.zeros(width, dtype=bool)
    observed = np.zeros(width, dtype=bool)
    true[indices(row['true'])] = True
    if row['observed'] == 'all':
        observed[:] = True
    else:
        observed[indices(row['observed'])] = True
    if np.any(true & ~observed):
        raise ValueError('Saved true state is unobserved')
    return observed, true


def native_replay(acc, selection, path):
    """Replay production recursive isolate with ordinary sets, independently of bitsets."""
    aggs = acc.aggregations()
    for agg in aggs.values():
        for field in ('failure_true', 'failure_false'):
            bits = getattr(agg, field).value
            setattr(agg, field, {name for i, name in enumerate(acc.failures) if bits & (1 << i)})
    rounds = []
    choose = native.most_important

    def capture(eligible, remaining):
        name, agg = choose(eligible, remaining)
        rounds.append(dict(rank=len(rounds)+1, predicate=name, assigned=sorted(agg.failure_true),
            failure_true=len(agg.failure_true), failure_false=len(agg.failure_false),
            successful_true=agg.successful_true_count, successful_false=agg.successful_false_count,
            increase=agg.increase(), importance=agg.importance(remaining),
            eligible_candidates=len(eligible), remaining_failures=remaining))
        return name, agg

    reports = [SimpleNamespace(name=row['id'], successful=row['successful']) for row in acc.cohort.values()]
    with path.open('w', encoding='utf-8') as log, redirect_stdout(log), patch.object(native, 'most_important', capture):
        native.isolate(reports, aggs)
    if len(rounds) != len(selection['groups']):
        raise ValueError('Production replay round count differs')
    for actual, expected in zip(rounds, selection['groups']):
        for key in ('rank','predicate','failure_true','failure_false','successful_true','successful_false','increase','importance'):
            if actual[key] != expected[key]:
                raise ValueError(f'Production replay differs at {actual["rank"]}/{key}')
        if actual['assigned'] != sorted(expected['assigned']):
            raise ValueError('Production replay membership differs')
    return dict(passed=True, rounds=rounds, production_log=path.name)


def run(config_path, output, limit=None):
    started = time.monotonic()
    config = json.loads(config_path.read_text(encoding='utf-8'))
    source = (ROOT/config['source_run']).resolve()
    old_meta = json.loads((source/'metadata.json').read_text(encoding='utf-8'))
    if old_meta['status'] != 'complete' or old_meta['max_comparisons'] != config['max_comparisons']:
        raise ValueError('A completed, matched-bound observation source is required')
    if old_meta['local_events'] != 'read-decode' or not old_meta['receiver']:
        raise ValueError('Expected schema-5 read/decode receiver observations')
    input_names = ['metadata.json','predicates.json','labels.jsonl','cohort.jsonl',old_meta['observations_file']]
    before = {name:sha(source/name) for name in input_names}
    if before['labels.jsonl'] != old_meta['labels_sha256']:
        raise ValueError('Frozen labels have changed')
    if any(before[k] != v for k,v in config['expected_input_sha256'].items()):
        raise ValueError('Pinned observation source has changed')
    snapshots = {rel:sha(source/'source'/rel) for rel in old_meta['source_sha256']}
    if snapshots != old_meta['source_sha256']:
        raise ValueError('Original analysis source snapshots have changed')
    protocol, contexts = build_context(config)
    catalog = json.loads((source/'predicates.json').read_text(encoding='utf-8'))
    if contexts[config['full_view']]['names'] != catalog:
        raise ValueError('Current native grammar differs from the saved full catalogue')
    labels = config['labels']
    label_rows = {f"run_{r['run']}/iter_{r['iteration']:05d}":r for r in jsonl(source/'labels.jsonl')}
    source_cohort = list(jsonl(source/'cohort.jsonl'))
    ids = [r['name'] for r in source_cohort]
    if len(ids) != len(set(ids)) or set(ids) != label_rows.keys() or any(r['exclusions'] for r in source_cohort):
        raise ValueError('Frozen source cohort is incomplete or inconsistent')
    cohort = []
    for name in ids:
        r = label_rows[name]
        successful = r['classification'] == 'no_recorded_failure'
        positive = set(r['root_cause_labels'])
        if successful == bool(r['failure_detected']) or not positive <= set(labels):
            raise ValueError('Frozen outcome/label mismatch')
        known = set(labels) if r['review_status'] in ('confirmed','supported','not_applicable') else positive
        cohort.append(dict(id=name, successful=successful, labels=sorted(positive),
                           known_labels=sorted(known), review_status=r['review_status']))
    support = {label:sum(label in r['labels'] for r in cohort) for label in labels}
    if len(cohort) != config['expected_runs'] or sum(not r['successful'] for r in cohort) != config['expected_failures'] or support != config['expected_label_support']:
        raise ValueError('Frozen cohort/support does not match the preregistered configuration')
    if limit is not None:
        if not 1 <= limit <= len(cohort):
            raise ValueError('Invalid smoke size')
        chosen = {ids[int(i)] for i in np.linspace(0,len(ids)-1,limit)}
        cohort = [r for r in cohort if r['id'] in chosen]
    selected_ids = {r['id'] for r in cohort}
    output.mkdir(parents=True, exist_ok=False)
    source_files = ['scripts/run_redisraft_ablation_study.py','scripts/report_ablation_study.py',
        'src/analysis/ablation.py','src/analysis/ablation_redisraft.py','src/analysis/fault_localization.py',
        'src/analysis/cache.py','src/models/predicates.py','src/protocols/base.py',
        'src/protocols/redisraft.py','src/protocols/redisraft_receipts.py','src/protocols/redisraft_local_v5.py']
    current_hashes = {rel:sha(ROOT/rel) for rel in source_files}
    metadata = dict(status='running', started_at=datetime.now(timezone.utc).isoformat(), command=sys.argv,
        branch=subprocess.check_output(['git','branch','--show-current'],text=True).strip(),
        git_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        git_status=subprocess.check_output(['git','status','--short','-uno'],text=True),
        python=sys.version,numpy=np.__version__,platform=platform.platform(),machine=platform.node(),
        smoke=limit is not None,seed=None,repetitions=1,input_mode='saved_predicate_observations',
        source_run=str(source),input_sha256=before,source_sha256=current_hashes,
        original_source_snapshots_verified=len(snapshots),config_sha256=sha(config_path),
        representation='Only candidate eligibility changes. True/false/unobserved states come from the same frozen schema-5 recordings; native ISOLATION selection is recomputed.',
        limitations=['- Raw recordings for this full cohort are unavailable locally; event observations are reused with explicit authorization.',
                     '- This rerun does not independently re-evaluate raw event pairs or validate event-level witnesses.',
                     '- Cached per-execution membership examples are not raw-event witnesses or evidence of causality.',
                     '- No new executions, labelling, observation extraction, or new observation caches were generated.'])
    save(output/'metadata.json', metadata)
    save(output/'config.json', config)
    save(output/'cohort.json', cohort)
    for rel in source_files:
        target=output/'source'/rel
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes((ROOT/rel).read_bytes())
    accs = {name:ObservationAccumulator(cohort,ctx['names']) for name,ctx in contexts.items()}
    global_index={name:i for i,name in enumerate(catalog)}
    masks={view:np.array([global_index[n] for n in ctx['names']]) for view,ctx in contexts.items()}
    success_examples={view:{} for view in contexts}
    seen=set()
    try:
        for i,row in enumerate(jsonl(source/old_meta['observations_file'])):
            if i >= len(ids) or row['name'] != ids[i] or type(row['successful']) is not bool:
                raise ValueError('Saved observation identity/order mismatch')
            observed,true=state_vectors(row,len(catalog))
            if row['successful'] != (label_rows[row['name']]['classification']=='no_recorded_failure'):
                raise ValueError('Saved observation outcome mismatch')
            seen.add(row['name'])
            if row['name'] in selected_ids:
                for view,acc in accs.items():
                    o,t=observed[masks[view]],true[masks[view]]
                    acc.add(row['name'],o,t)
                    if row['successful']:
                        for j in np.flatnonzero(t):
                            success_examples[view].setdefault(acc.names[int(j)],row['name'])
            if (i+1)%2000==0 or i+1==len(ids):
                print(f'Validated {i+1}/{len(ids)} saved observation records; {time.monotonic()-started:.1f}s',flush=True)
        if seen != set(ids):
            raise ValueError('Missing saved observations')
        verification,examples={},[]
        summaries={}
        for view,acc in accs.items():
            ctx=contexts[view]
            selection=select_groups(acc,protocol.filter_aggregation)
            verification[view]=native_replay(acc,selection,output/f'{view}-native-isolation.log')
            descriptions={c['name']:c for c in ctx['candidates']}
            for group in selection['groups']:
                group.update({k:v for k,v in descriptions[group['predicate']].items() if k!='name'})
                examples.append(dict(view=view,rank=group['rank'],predicate=group['predicate'],
                    assigned_example=group['assigned'][0],successful_example=success_examples[view].get(group['predicate']),
                    evidence_type='saved predicate membership, not a raw-event witness'))
            result=dict(selection=selection,scores=score_groups(selection,cohort,labels),
                base_predicates=len(ctx['by_name']),candidate_variants=len(ctx['names']),
                eligible_events=sorted(ctx['view'].events))
            save(output/f'{view}.json',result)
            summaries[view]=dict(base_predicates=len(ctx['by_name']),candidate_variants=len(ctx['names']),
                groups=len(selection['groups']),assigned=sum(len(g['assigned']) for g in selection['groups']),
                unassigned=len(selection['unassigned']))
            print(view,summaries[view],flush=True)
        if {name:sha(source/name) for name in input_names} != before or any(sha(ROOT/rel)!=h for rel,h in current_hashes.items()):
            raise ValueError('Input or analysis source changed during the rerun')
        save(output/'native-verification.json',verification)
        save(output/'membership-examples.json',examples)
        failures=sum(not r['successful'] for r in cohort)
        save(output/'summary.json',dict(protocol='redisraft',runs=len(cohort),failures=failures,
            successes=len(cohort)-failures,label_support={l:sum(l in r['labels'] for r in cohort) for l in labels},
            configurations=summaries,seconds=time.monotonic()-started,input_and_source_hashes_verified=True,
            observation_records_validated=len(seen),temporary_observation_caches_created=False))
        metadata.update(status='complete',finished_at=datetime.now(timezone.utc).isoformat())
        save(output/'metadata.json',metadata)
    except BaseException as error:
        metadata.update(status='failed',error=repr(error))
        save(output/'metadata.json',metadata)
        raise


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--limit',type=int)
    args=parser.parse_args()
    run(args.config.resolve(),args.out.resolve(),args.limit)
