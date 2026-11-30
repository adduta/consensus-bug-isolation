#!/usr/bin/env python3
"""Compare PBFT observer-context policies with unchanged native histories/evaluator."""
import argparse
import copy
import json
import math
import shutil
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.analysis.ablation import ObservationAccumulator, select_groups, score_groups
from src.analysis.ablation_pbft import build_context, selected_witness
from scripts.xrpl_new_isolation import write_json, sha256, provenance, peak_memory_bytes
from scripts.ablate_xrpl_new_context import best_fit_rows

CONTEXT = None


def initialize(config):
    global CONTEXT
    protocol, contexts = build_context(config)
    CONTEXT = protocol, next(iter(contexts.values()))


def evaluate(task):
    index, path = task
    protocol, ctx = CONTEXT
    observed = np.zeros(len(ctx['names']), dtype=np.uint8)
    true = observed.copy()
    parsed = protocol.parse_log(path)
    for node in range(protocol.get_num_nodes()):
        history = copy.deepcopy(protocol.filter_messages(parsed, node))
        for state in protocol.evaluate_messages(history, ctx['catalog']):
            i = ctx['indices'][id(state.predicate)]
            observed[i] += bool(state.observed)
            true[i] += bool(state.observed_true)
    if np.any(true > observed):
        raise ValueError('True node count exceeds observed count')
    return index, observed, true, peak_memory_bytes()


def vectors(observed, true, policy, nodes=4):
    if policy == 'any_observer_v1':
        obs = np.repeat(observed > 0, nodes)
    elif policy == 'threshold_observers_v1':
        obs = (observed[:, None] > np.arange(nodes)).reshape(-1)
    else:
        raise ValueError('Unknown policy')
    return obs, (true[:, None] > np.arange(nodes)).reshape(-1)


def select(cohort, names, observed, true, policy, order):
    acc = ObservationAccumulator(cohort, names)
    for row, o, t in zip(cohort, observed, true):
        acc.add(row['id'], *vectors(o,t,policy))
    return select_groups(acc, order)


def verify_counts(cohort, names, observed, true, policy, selection):
    """Independent count-matrix ranking, with ordinary sets for selected membership.

    Recomputes every candidate's buckets each round rather than removing bits
    from mutable Aggregations. Exact native scalar arithmetic resolves close ties.
    """
    successful = np.array([r['successful'] for r in cohort])
    remaining = ~successful
    threshold = np.arange(4)
    def counts(mask):
        t = (true[mask,:,None] > threshold).sum(axis=0).reshape(-1)
        if policy == 'any_observer_v1':
            o = np.repeat((observed[mask] > 0).sum(axis=0),4)
        else:
            o = (observed[mask,:,None] > threshold).sum(axis=0).reshape(-1)
        return t,o
    st,so = counts(successful)
    log = np.array([0.0]+[math.log(i) for i in range(1,len(cohort)+1)])
    rounds = []
    while remaining.any():
        ft,fo = counts(remaining)
        failure = np.divide(ft,ft+st,out=np.zeros(len(names)),where=ft+st!=0)
        context = np.divide(fo,fo+so,out=np.zeros(len(names)),where=fo+so!=0)
        inc = failure-context
        importance = np.full(len(names), -np.inf)
        eligible = inc > 0
        importance[eligible] = 0
        active = eligible & (ft > 1) & (remaining.sum() > 1)
        importance[active] = 2/(1/inc[active] + log[int(remaining.sum())]/log[ft[active]])
        if not eligible.any():
            break
        near = np.flatnonzero(eligible & np.isclose(importance,importance.max(),rtol=0,atol=1e-12))
        def scalar(i):
            increase = int(ft[i])/int(ft[i]+st[i]) - int(fo[i])/int(fo[i]+so[i])
            if ft[i]==1 or remaining.sum()==1:
                return 0.0
            return 2/(1/increase + 1/(math.log(int(ft[i]))/math.log(int(remaining.sum()))))
        winner = max(sorted(near,key=lambda i:names[i]),key=scalar)
        base,tolerance = divmod(int(winner),4)
        members = {cohort[i]['id'] for i in np.flatnonzero(remaining & (true[:,base]>tolerance))}
        group = selection['groups'][len(rounds)]
        assert names[winner]==group['predicate'] and members==set(group['assigned'])
        assert math.isclose(scalar(winner),group['importance'],abs_tol=1e-15)
        assert (int(ft[winner]),int(fo[winner]-ft[winner]),int(st[winner]),int(so[winner]-st[winner])) == (
            group['failure_true'],group['failure_false'],group['successful_true'],group['successful_false'])
        rounds.append(group['predicate'])
        remaining &= ~(true[:,base]>tolerance)
    assert len(rounds)==len(selection['groups'])
    assert {cohort[i]['id'] for i in np.flatnonzero(remaining)}==set(selection['unassigned'])


def without_tn(value):
    if isinstance(value,dict):
        return {k:without_tn(v) for k,v in value.items() if k!='tn'}
    if isinstance(value,list):
        return [without_tn(v) for v in value]
    return value


def report(out, results, cohort):
    lines=['# PBFT observer-context comparison','',
        'Both variants use identical native message histories, three comparisons, and ReplicaCommit events.',
        'Best fit uses exact F1; overlapping effect labels are preserved. Assigned-group precision excludes successful matches.',
        'These are in-cohort descriptive results, not verified root-cause labels.','']
    for policy,result in results.items():
        fits=best_fit_rows(result['scores'])
        write_json(out/(policy+'-best-fit.json'),fits)
        lines += ['## '+policy,'',
            '| Round | Predicate | Assigned | Success matches | Best label(s) | Precision | Recall | F1 | F0.5 | Increase | Importance |',
            '|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|']
        for g,f in zip(result['selection']['groups'],fits):
            metric=' | '.join(f'{f[k]:.6f}' for k in ('precision','recall','f1','f0_5'))
            lines.append(f"| {g['rank']} | `{g['predicate']}` | {len(g['assigned'])} | {g['successful_true']} | "
                f"{', '.join(f['tied_best_labels'])} | {metric} | {g['increase']:.9f} | {g['importance']:.9f} |")
        lines += ['',f"Unassigned failures: {len(result['selection']['unassigned'])}.",'']
    lines += ['## Best group per category','', '| Label | Any-observer F1 | Threshold-observer F1 |', '|---|---:|---:|']
    for label,row in results['any_observer_v1']['scores']['best'].items():
        other=results['threshold_observers_v1']['scores']['best'][label]
        lines.append(f"| {label} | {row['f1']} | {other['f1']} |")
    (out/'SUMMARY.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')


def run(config_path,out,limit=None):
    started=time.perf_counter()
    study=json.loads(config_path.read_text())
    source=Path(study['baseline_run']).resolve()
    read=lambda name:json.loads((source/name).read_text())
    config=read('config.json')
    config['data_dir']=str((ROOT/'out copy').resolve())
    config['views']=[v for v in config['views'] if v['name']==study['baseline_view']]
    if len(config['views'])!=1 or study['policies']!=['any_observer_v1','threshold_observers_v1']:
        raise ValueError('Unexpected study configuration')
    raw=Path(config['data_dir'])
    if out==source or source in out.parents or out==raw or raw in out.parents:
        raise ValueError('Output must be separate from recordings and original result')
    protocol,contexts=build_context(config); ctx=next(iter(contexts.values()))
    cohort=read('cohort.json')
    if len(cohort)!=config['expected_runs'] or sum(not r['successful'] for r in cohort)!=config['expected_failures']:
        raise ValueError('Unexpected baseline cohort size/outcomes')
    support={label:sum(label in r['labels'] for r in cohort) for label in config['labels']}
    if support!=config['expected_label_support']:
        raise ValueError('Unexpected baseline labels')
    if limit is not None and not 1<=limit<=len(cohort):
        raise ValueError('Smoke limit outside cohort')
    if limit:
        cohort=[cohort[int(i)] for i in np.linspace(0,len(cohort)-1,limit)]
    if len({r['id'] for r in cohort})!=len(cohort):
        raise ValueError('Duplicate cohort IDs')
    for row in cohort:
        path=ROOT/row['path']
        if sha256(path)!=row['sha256'] or protocol.is_successful(str(path))!=row['successful'] or sorted(protocol.classify_run(str(path)))!=row['labels']:
            raise ValueError('Baseline recording/outcome/labels changed: '+row['id'])
    old=read(study['baseline_view']+'.json')
    if len(ctx['names'])!=old['base_predicates']:
        raise ValueError('Catalog size changed')
    sources=read('metadata.json')['source_sha256']
    for name,digest in sources.items():
        if name!='src/analysis/ablation.py' and sha256(ROOT/name)!=digest:
            raise ValueError('Native source changed: '+name)
    # Only allowed shared-module difference is the added true-negative reporting field.
    original=(source/'source/src/analysis/ablation.py').read_text()
    current=(ROOT/'src/analysis/ablation.py').read_text()
    normalized=current.replace('fp=fp, fn=fn,\n                tn=len(known - members - positives), support=support,','fp=fp, fn=fn, support=support,')
    if normalized!=original:
        raise ValueError('Unexpected shared selector/scorer change')
    out.mkdir(parents=True,exist_ok=False)
    names=[c['name'] for c in ctx['candidates']]
    write_json(out/'config.json',dict(study=study,native=config,smoke_limit=limit))
    write_json(out/'cohort.json',cohort)
    write_json(out/'catalog.json',dict(base=ctx['names'],predictors=names))
    write_json(out/'provenance.json',dict(provenance(config),protocol='pbft',source_run=str(source),
        study_config_sha256=sha256(config_path),label_provenance='Unchanged PBFT classify_run effect labels; native source snapshot retained.'))
    sources.update({n:sha256(ROOT/n) for n in ['scripts/ablate_pbft_context.py','tests/test_pbft_context.py',
        'scripts/xrpl_new_isolation.py','scripts/ablate_xrpl_new_context.py']})
    sources={name:sha256(ROOT/name) for name in sources}
    write_json(out/'source-manifest.json',sources)
    for name in sources:
        target=out/'source'/name; target.parent.mkdir(parents=True,exist_ok=True); shutil.copyfile(ROOT/name,target)
    def progress(phase,**extra):
        write_json(out/'progress.json',dict(phase=phase,**extra)); print(phase,extra,flush=True)
    try:
        observed=np.zeros((len(cohort),len(ctx['names'])),dtype=np.uint8); true=observed.copy()
        progress('evaluating',total=len(cohort))
        peaks=[]
        with ProcessPoolExecutor(max_workers=study['workers'],initializer=initialize,initargs=(config,)) as pool:
            tasks=((i,str(ROOT/r['path'])) for i,r in enumerate(cohort))
            for i,o,t,peak in pool.map(evaluate,tasks,chunksize=1):
                observed[i],true[i]=o,t; peaks.append(peak)
                if (i+1)%50==0 or i+1==len(cohort): progress('evaluating',completed=i+1,total=len(cohort))
        np.savez_compressed(out/'node-counts.npz',observed=observed,true=true)
        write_json(out/'worker-resources.json',dict(max_individual_worker_peak_bytes=max(peaks)))
        results={}
        for policy in study['policies']:
            progress('selecting',policy=policy)
            selection=select(cohort,names,observed,true,policy,protocol.filter_aggregation)
            scores=score_groups(selection,cohort,config['labels'])
            result=dict(selection=selection,scores=scores)
            if policy=='any_observer_v1' and not limit:
                original_selection=copy.deepcopy(old['selection'])
                for g in original_selection['groups']:
                    for key in list(g):
                        if key not in selection['groups'][0]: del g[key]
                if selection!=original_selection or without_tn(scores)!=without_tn(old['scores']):
                    raise ValueError('Any-observer baseline did not reproduce exactly')
            write_json(out/(policy+'.json'),result)
            progress('independent_count_verification',policy=policy)
            verify_counts(cohort,names,observed,true,policy,selection)
            results[policy]=result
        report(out,results,cohort)
        progress('saved_state_replay')
        with np.load(out/'node-counts.npz') as saved:
            assert np.array_equal(saved['observed'],observed) and np.array_equal(saved['true'],true)
            for policy,result in results.items():
                assert select(cohort,names,saved['observed'],saved['true'],policy,protocol.filter_aggregation)==result['selection']
        progress('witnesses')
        witnesses=[]
        indices={n:i for i,n in enumerate(names)}
        row_by_id={r['id']:r for r in cohort}
        for policy,result in results.items():
            for g in result['selection']['groups']:
                index=indices[g['predicate']]; base,tol=divmod(index,4)
                examples=[('assigned',g['assigned'][0])]
                matches=[r['id'] for i,r in enumerate(cohort) if r['successful'] and true[i,base]>tol]
                g['successful_matches']=matches
                if matches: examples.append(('successful',matches[0]))
                for kind,run_id in examples:
                    row=row_by_id[run_id]
                    pairs=selected_witness(protocol,ctx['by_name'][ctx['names'][base]],str(ROOT/row['path']),tol)
                    witnesses.append(dict(policy=policy,rank=g['rank'],predicate=g['predicate'],scope=kind,
                        run=run_id,raw_sha256=row['sha256'],pairs=pairs))
            write_json(out/(policy+'.json'),result)
        write_json(out/'witnesses.json',witnesses)
        if any(sha256(ROOT/r['path'])!=r['sha256'] for r in cohort) or any(sha256(ROOT/n)!=h for n,h in sources.items()):
            raise ValueError('Raw recordings or source changed during run')
        delta=sum(int(((observed>t)&~(observed>0)).sum()) for t in range(4))
        assert delta==0
        changed=(observed>0)&(observed<4)
        write_json(out/'verification.json',dict(native_baseline_reproduced=not bool(limit),
            independent_count_selection_equal=True,saved_state_replay_equal=True,selected_witnesses_verified=True,
            raw_and_source_hashes_unchanged=True,truth_shared_between_policies=True,
            changed_cases=int(changed.any(axis=1).sum()),removed_observed_variants=int(np.where(observed>0,4-observed,0).sum())))
        write_json(out/'summary.json',dict(runs=len(cohort),failures=sum(not r['successful'] for r in cohort),
            label_support=dict(Counter(label for r in cohort for label in r['labels'])),smoke=bool(limit),
            policies={p:dict(groups=len(r['selection']['groups']),unassigned=len(r['selection']['unassigned']),
                unique_successful_matches=len(set().union(*(set(g['successful_matches']) for g in r['selection']['groups']))))
                for p,r in results.items()}))
        progress('complete',runs=len(cohort))
    except Exception as error:
        progress('failed',error=repr(error)); raise
    finally:
        write_json(out/'resources.json',dict(elapsed_seconds=time.perf_counter()-started,
            parent_peak_working_set_bytes=peak_memory_bytes(),temporary_staging_bytes=0,
            retained_bytes=sum(p.stat().st_size for p in out.rglob('*') if p.is_file())))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config',type=Path,required=True); parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--limit',type=int)
    args=parser.parse_args()
    run(args.config,args.out.resolve(),args.limit)
