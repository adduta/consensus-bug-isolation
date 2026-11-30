#!/usr/bin/env python3
"""RedisRaft context-only comparison, preserving boot-local native evaluation."""
import argparse
import gzip
import json
import shutil
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts import redisraft_isolation as native
from scripts.run_redisraft_ablation_study import jsonl, native_replay, sha, save
from scripts.run_redisraft_raw_ablation import raw_witness
from scripts.xrpl_new_isolation import peak_memory_bytes, provenance
from scripts.ablate_pbft_context import vectors
from scripts.ablate_xrpl_new_context import best_fit_rows
from src.analysis.redisraft_grammar import SchedulerGrammar
from src.analysis.ablation_redisraft import build_context
from src.analysis.ablation import ObservationAccumulator, select_groups, score_groups


class CountGrammar(SchedulerGrammar):
    """Same native stream evaluator; retain observable physical nodes as well."""
    def __init__(self,max_comparisons,protocol):
        super().__init__(max_comparisons,protocol)
        self.bases=sorted({name.rsplit(' > ',1)[0].strip('"') for name in self.names})
        self.lookup={name:i for i,name in enumerate(self.bases)}
        self.counts=None

    def evaluate_streams(self,streams):
        observed=np.zeros((3,len(self.bases)),dtype=bool)
        true=observed.copy()
        for (node,boot),stream in sorted(streams.items()):
            if node not in range(3): raise ValueError('Unexpected physical node ID')
            for name,o,t in self._evaluate_stream(stream):
                i=self.lookup[name]
                observed[node,i] |= o
                true[node,i] |= t
        if np.any(true & ~observed): raise ValueError('Unobserved truth')
        self.counts=(observed.sum(axis=0,dtype=np.uint8),true.sum(axis=0,dtype=np.uint8))
        o,t=vectors(*self.counts,'any_observer_v1',nodes=3)
        return {self.names[i] for i in np.flatnonzero(t)}, {self.names[i] for i in np.flatnonzero(o)}


def initialize(bound):
    native.init_worker(bound,None,True,'read-decode')
    native._GRAMMAR=CountGrammar(bound,native.observation_protocol(True,'read-decode'))


def evaluate(task):
    raw,row=task
    reasons,_=native.evaluate_scenario((raw,row))
    if reasons: raise ValueError(f"Unexpected exclusion for {row['iteration']}: {reasons}")
    o,t=native._GRAMMAR.counts
    return o,t,peak_memory_bytes()


def accumulator(cohort,names,observed,true,policy):
    acc=ObservationAccumulator(cohort,names)
    for row,o,t in zip(cohort,observed,true): acc.add(row['id'],*vectors(o,t,policy,nodes=3))
    return acc


def render(out,results):
    lines=['# RedisRaft observation-context comparison','',
        'Same retained cohort, labels, boot-local histories, one-comparison R-NRD catalog and truth.',
        'Labels overlap and uncertain absent labels remain unknown. Best-fit category maximizes exact F1.',
        'Precision scores assigned failures; successful matches are separate. These are in-cohort diagnostic results.','']
    for policy,result in results.items():
        fits=best_fit_rows(result['scores']); save(out/(policy+'-best-fit.json'),fits)
        lines += ['## '+policy,'',
            '| Round | Actual predicate | Assigned failures | Success matches | Best label(s) | Precision | Recall | F1 | F0.5 | Increase | Importance |',
            '|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|']
        for g,f in zip(result['selection']['groups'],fits):
            values=' | '.join(f'{f[k]:.6f}' for k in ('precision','recall','f1','f0_5'))
            lines.append(f"| {g['rank']} | `{g['predicate']}` | {len(g['assigned'])} | {g['successful_true']} | "
                f"{', '.join(f['tied_best_labels'])} | {values} | {g['increase']:.9f} | {g['importance']:.9f} |")
        lines += ['',f"Unassigned failures: {len(result['selection']['unassigned'])}.",'']
    lines += ['## Best category F1 comparison','', '| Full label | Any-observer F1 | Threshold-observer F1 |','|---|---:|---:|']
    for label,row in results['any_observer_v1']['scores']['best'].items():
        lines.append(f"| {label} | {row['f1']} | {results['threshold_observers_v1']['scores']['best'][label]['f1']} |")
    (out/'SUMMARY.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')


def run(config_path,out,limit=None,counts_from=None):
    started=time.perf_counter(); study=json.loads(config_path.read_text())
    source=(ROOT/study['baseline_run']).resolve()
    read=lambda name:json.loads((source/name).read_bytes())
    config=read('config.json'); raw=(ROOT/config['raw_data_dir']).resolve()
    if out==source or source in out.parents or out==raw or raw in out.parents:
        raise ValueError('Output must be outside original results and raw recordings')
    if study['policies']!=['any_observer_v1','threshold_observers_v1'] or study['baseline_view']!='R-NRD':
        raise ValueError('Unexpected policies or baseline')
    inputs={name:(ROOT/config[key]).resolve() for name,key in [('labels','labels_file'),('receipt_validation','receipt_validation_file')]}
    for name,path in inputs.items():
        if sha(path)!=config['expected_input_sha256'][name]: raise ValueError('Pinned input changed: '+name)
    # Per-file raw hashes are verified by evaluate_scenario/read_local_events.
    # The immutable archive is provenance only; no re-extraction or archive-wide reread.
    rows={f"run_{r['run']}/iter_{r['iteration']:05d}":r for r in jsonl(inputs['labels'])}
    cohort=read('cohort.json')
    if len(rows)!=len(cohort) or len(cohort)!=24968 or sum(not r['successful'] for r in cohort)!=2618:
        raise ValueError('Unexpected cohort accounting')
    for c in cohort:
        r=rows[c['id']]; positives=set(r['root_cause_labels'])
        known=set(config['labels']) if r['review_status'] in ('confirmed','supported','not_applicable') else positives
        if c['successful']!=(r['classification']=='no_recorded_failure') or c['labels']!=sorted(positives) or c['known_labels']!=sorted(known):
            raise ValueError('Cohort labels/outcomes/unknown policy changed')
    if limit is not None:
        if not 1<=limit<=len(cohort): raise ValueError('Invalid smoke size')
        cohort=[cohort[int(i)] for i in np.linspace(0,len(cohort)-1,limit)]
    rows={r['id']:rows[r['id']] for r in cohort}
    validation=json.loads(inputs['receipt_validation'].read_bytes())['receipt_sha256']
    for row in rows.values(): row['_receipt_hashes']=validation[str(row['iteration'])]
    protocol,contexts=build_context(config); ctx=contexts['R-NRD']; names=ctx['names']
    base_names=sorted(ctx['by_name'])
    grammar=CountGrammar(config['max_comparisons'],protocol)
    if grammar.names!=names or grammar.bases!=base_names: raise ValueError('Catalog ordering mismatch')
    prior_hashes=read('metadata.json')['source_sha256']
    paths=['scripts/redisraft_isolation.py','scripts/run_redisraft_ablation_study.py',
        'scripts/run_redisraft_raw_ablation.py','scripts/main.py','src/analysis/ablation.py',
        'src/analysis/ablation_redisraft.py','src/analysis/fault_localization.py','src/analysis/redisraft_grammar.py',
        'src/analysis/cache.py','src/models/predicates.py','src/protocols/base.py',
        'src/protocols/redisraft.py','src/protocols/redisraft_labels.py','src/protocols/redisraft_receipts.py',
        'src/protocols/redisraft_local_v5.py']
    for path in paths:
        if sha(ROOT/path)!=prior_hashes[path]: raise ValueError('Native code changed: '+path)
    paths += ['scripts/ablate_redisraft_context.py','scripts/ablate_pbft_context.py',
        'scripts/ablate_xrpl_new_context.py','scripts/xrpl_new_isolation.py','tests/test_redisraft_context.py']
    hashes={p:sha(ROOT/p) for p in paths}
    out.mkdir(parents=True,exist_ok=False)
    save(out/'config.json',dict(study=study,native=config,smoke_limit=limit))
    save(out/'provenance.json',dict(provenance(config),protocol='redisraft',source_run=str(source),
        baseline_result_sha256=sha(source/'R-NRD.json'),config_sha256=sha(config_path),workers=study['workers']))
    save(out/'source-manifest.json',hashes); save(out/'cohort.json',cohort)
    save(out/'catalog.json',dict(base=base_names,predictors=names))
    for p in paths:
        target=out/'source'/p; target.parent.mkdir(parents=True,exist_ok=True); shutil.copyfile(ROOT/p,target)
    save(out/'input-manifest.json',dict(labels_sha256=sha(inputs['labels']),receipt_validation_sha256=sha(inputs['receipt_validation']),
        raw_records=list(rows.values()),archive_provenance_sha256=config['expected_input_sha256']['archive'],archive_rehashed=False))
    def progress(phase,**values):
        save(out/'progress.json',dict(phase=phase,**values)); print(phase,values,flush=True)
    try:
        observed=np.zeros((len(cohort),len(base_names)),dtype=np.uint8); true=observed.copy()
        progress('evaluating',total=len(cohort),workers=study['workers']); worker_peak=0
        if counts_from is None:
            with Pool(study['workers'],initializer=initialize,initargs=(config['max_comparisons'],)) as pool:
                for i,(o,t,peak) in enumerate(pool.imap(evaluate,((raw,rows[c['id']]) for c in cohort),chunksize=8)):
                    observed[i],true[i]=o,t; worker_peak=max(worker_peak,peak)
                    if (i+1)%500==0 or i+1==len(cohort): progress('evaluating',completed=i+1,total=len(cohort))
        else:
            for filename in ('catalog.json','cohort.json','config.json','input-manifest.json'):
                if sha(counts_from/filename)!=sha(out/filename):
                    raise ValueError('Checkpoint input mismatch: '+filename)
            import inspect, ast
            snapshot=(counts_from/'source/scripts/ablate_redisraft_context.py').read_text()
            for item in (CountGrammar,initialize,evaluate):
                old=next(n for n in ast.parse(snapshot).body if getattr(n,'name',None)==item.__name__)
                if ast.dump(old)!=ast.dump(ast.parse(inspect.getsource(item)).body[0]):
                    raise ValueError('Checkpoint evaluator changed')
            previous=json.loads((counts_from/'source-manifest.json').read_bytes())
            if any(previous.get(n)!=h for n,h in hashes.items() if n!='scripts/ablate_redisraft_context.py'):
                raise ValueError('Checkpoint dependency changed')
            with np.load(counts_from/'node-counts.npz') as saved:
                for key,array in [('observed',observed),('true',true)]:
                    value=saved[key]
                    if value.dtype!=array.dtype or value.shape!=array.shape or np.any(value>3):
                        raise ValueError('Invalid checkpoint counts')
                    array[:]=value
            if np.any(true>observed): raise ValueError('Invalid checkpoint truth')
            save(out/'checkpoint.json',dict(source=str(counts_from.resolve()),sha256=sha(counts_from/'node-counts.npz')))
        np.savez_compressed(out/'node-counts.npz',observed=observed,true=true)
        save(out/'worker-resources.json',dict(max_individual_worker_peak_bytes=worker_peak))
        progress('checking_original_states')
        indices={c['id']:i for i,c in enumerate(cohort)}; matched=set()
        with gzip.open(source/'observations-from-raw.jsonl.gz','rt') as stream:
            for line in stream:
                prior=json.loads(line); name=prior['name']
                if name not in indices: continue
                if name in matched: raise ValueError('Duplicate baseline states')
                i=indices[name]; o,t=vectors(observed[i],true[i],'any_observer_v1',nodes=3)
                if np.flatnonzero(o).tolist()!=prior['observed'] or np.flatnonzero(t).tolist()!=prior['true']:
                    raise ValueError('Native states differ from original: '+name)
                matched.add(name)
        if matched!=set(indices): raise ValueError('Missing baseline states')
        results={}; checks={}
        for policy in study['policies']:
            progress('selecting',policy=policy)
            acc=accumulator(cohort,names,observed,true,policy)
            selection=select_groups(acc,protocol.filter_aggregation)
            scores=score_groups(selection,cohort,config['labels'])
            if policy=='any_observer_v1' and not limit:
                prior=read('R-NRD.json')
                descriptions={c['name']:c for c in ctx['candidates']}
                described=dict(selection,groups=[dict(g,**{k:v for k,v in descriptions[g['predicate']].items() if k!='name'}) for g in selection['groups']])
                if described!=prior['selection'] or scores!=prior['scores']:
                    raise ValueError('Native baseline selection/metrics did not reproduce')
            progress('ordinary_set_verification',policy=policy)
            checks[policy]=native_replay(acc,selection,out/(policy+'-native.log'))
            del acc
            results[policy]=dict(selection=selection,scores=scores)
            save(out/(policy+'.json'),results[policy])
        render(out,results)
        progress('saved_state_replay')
        with np.load(out/'node-counts.npz') as saved:
            assert np.array_equal(saved['observed'],observed) and np.array_equal(saved['true'],true)
            for policy,result in results.items():
                acc=accumulator(cohort,names,saved['observed'],saved['true'],policy)
                assert select_groups(acc,protocol.filter_aggregation)==result['selection']
                del acc
        progress('raw_witnesses'); witnesses=[]; lookup={n:i for i,n in enumerate(names)}
        for policy,result in results.items():
            for group in result['selection']['groups']:
                index=lookup[group['predicate']]; base,tol=divmod(index,3)
                successes=[c['id'] for i,c in enumerate(cohort) if c['successful'] and true[i,base]>tol]
                assert len(successes)==group['successful_true']; group['successful_matches']=successes
                examples=[('assigned',group['assigned'][0])]+([('successful',successes[0])] if successes else [])
                for role,name in examples:
                    witnesses.append(dict(policy=policy,rank=group['rank'],predicate=group['predicate'],role=role,id=name,
                        pairs=raw_witness(raw,rows[name],ctx,protocol,group['predicate'])))
            save(out/(policy+'.json'),result)
        save(out/'raw-witnesses.json',witnesses)
        if any(sha(ROOT/p)!=h for p,h in hashes.items()): raise ValueError('Source changed during run')
        if any(sha(p)!=config['expected_input_sha256'][n] for n,p in inputs.items()): raise ValueError('Input manifest changed')
        save(out/'native-verification.json',checks)
        save(out/'verification.json',dict(original_states_reproduced=len(matched),baseline_selection_metrics_reproduced=not bool(limit),
            ordinary_set_selection_equal=True,saved_state_replay_equal=True,raw_witnesses_verified=True,
            truth_shared_between_policies=True,raw_files_hash_checked_on_read=True,source_and_manifest_hashes_unchanged=True,
            changed_cases=int(((observed>0)&(observed<3)).any(axis=1).sum()),
            removed_observed_variants=int(np.where(observed>0,3-observed,0).sum())))
        save(out/'summary.json',dict(runs=len(cohort),failures=sum(not c['successful'] for c in cohort),smoke=bool(limit),
            label_support={label:sum(label in c['labels'] for c in cohort) for label in config['labels']},
            policies={p:dict(groups=len(r['selection']['groups']),unassigned=len(r['selection']['unassigned']),
                unique_successful_matches=len(set().union(*(set(g['successful_matches']) for g in r['selection']['groups'])))) for p,r in results.items()}))
        progress('complete',runs=len(cohort))
    except Exception as error:
        progress('failed',error=repr(error)); raise
    finally:
        save(out/'resources.json',dict(elapsed_seconds=time.perf_counter()-started,parent_peak_working_set_bytes=peak_memory_bytes(),
            temporary_staging_bytes=0,retained_bytes=sum(p.stat().st_size for p in out.rglob('*') if p.is_file())))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config',type=Path,required=True); parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--limit',type=int)
    parser.add_argument('--counts-from',type=Path)
    args=parser.parse_args(); run(args.config,args.out.resolve(),args.limit,args.counts_from)
