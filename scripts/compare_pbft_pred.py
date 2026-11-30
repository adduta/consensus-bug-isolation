"""Run native PBFT PRED observations on the frozen full ISOLATION cohort."""
from pathlib import Path
import sys
import argparse
import json
import gzip
import time
from datetime import datetime, timezone

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.protocols.pbft import PBFTProtocol
from src.analysis.fault_localization import Report
from src.analysis.rq2_metrics import partition_metrics, fscore
from scripts.compare_pbft_full import module, sha, save, score
from scripts.analyze_pbft_full import independent_partition


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cohort-run',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    out=args.out.resolve()
    out.mkdir(parents=True,exist_ok=False)
    start=time.monotonic()
    cohort=json.loads((args.cohort_run/'cohort.json').read_text())
    save(out/'cohort.json',cohort)
    p=PBFTProtocol()
    reports=[]
    sources=['src/protocols/pbft.py','src/analysis/fault_localization.py',
             'src/analysis/rq2_metrics.py','scripts/compare_pbft_pred.py']
    for rel in sources:
        dst=out/'source'/rel
        dst.parent.mkdir(parents=True,exist_ok=True)
        dst.write_bytes((ROOT/rel).read_bytes())
    meta=dict(started=datetime.now(timezone.utc).isoformat(),command=sys.argv,
        cohort_run=str(args.cohort_run),sources={rel:sha(ROOT/rel) for rel in sources},
        policy='Site observed. Both outcome features are absent unless their source location executed.',
        selection='Shared native Increase and Importance, greedy failure removal, deterministic lexical predicate ties.',
        oracle_exclusion='PropertyChecker PRED sites excluded, as in the current PBFT baseline.')
    with gzip.open(out/'observations.jsonl.gz','wt',encoding='utf-8') as handle:
        for i,row in enumerate(cohort):
            assert sha(ROOT/row['path'])==row['sha256']
            result=p.parse_baseline_observations(str(ROOT/row['path']))
            assert result is not None
            successful,observations,_=result
            assert successful==row['successful']
            reports.append(Report(successful,observations,row['path']))
            handle.write(json.dumps(dict(path=row['path'],successful=successful,observations=observations))+'\n')
            if (i+1)%500==0:print(f'Parsed {i+1}/{len(cohort)}',flush=True)
    quality_module=module('src.analysis._pbft_pred_quality',ROOT/'results/predicate-semantics-2026-09-06/after/src/analysis/group_quality.py')
    quality_source=ROOT/'results/predicate-semantics-2026-09-06/after/src/analysis/group_quality.py'
    (out/'source/group_quality.py').write_bytes(quality_source.read_bytes())
    meta['quality_source_sha256']=sha(quality_source)
    groups=quality_module.isolate_groups(reports)
    save(out/'groups.json',groups)
    refs={r['path']:set(r['thesis_labels']) for r in cohort if not r['successful']}
    scores=score(groups,refs,quality_module.quality)
    save(out/'per-label-quality.json',scores)
    labels={name:next(iter(values)) for name,values in refs.items() if len(values)==1}
    partitions=partition_metrics([g['assigned'] for g in groups['groups']],labels)
    partitions['bcubed']['f0.5']=fscore(partitions['bcubed']['precision'],partitions['bcubed']['recall'],.5)
    independent=independent_partition([g['assigned'] for g in groups['groups']],labels)
    assert all(abs(v-partitions['bcubed'][k])<1e-12 for k,v in independent.items())
    assigned=[x for g in groups['groups'] for x in g['assigned']]
    assert len(assigned)==len(set(assigned))
    assert set(assigned).isdisjoint(groups['unassigned'])
    assert set(assigned)|set(groups['unassigned'])==set(refs)
    save(out/'partition-metrics.json',partitions)
    isolation=json.loads((args.cohort_run/'analysis-verified-v2/partition-metrics.json').read_text())['fixed']['thesis_labels']
    summary=dict(runs=len(cohort),failures=len(refs),scored_failures=len(labels),excluded_multilabel=len(refs)-len(labels),
        predicates=len(set().union(*(set(r.observations) for r in reports))),groups=len(groups['groups']),
        unassigned=len(groups['unassigned']),pred=partitions,isolation=isolation,seconds=time.monotonic()-start)
    save(out/'summary.json',summary)
    save(out/'metadata.json',meta)
    save(out/'verification.json',dict(passed=True,raw_hashes_unchanged=True,all_binary_outcomes_equal=True,
        labels_frozen_from_isolation=True,independent_partition_metrics_agree=True,complete_disjoint_groups=True))
    report=['# PBFT PRED versus corrected ISOLATION','',
        f"Same {len(cohort)} runs, {len(refs)} failures and frozen diagnosis labels. "
        f"Partition metrics score {len(labels)} single-label failures. Four multi-label failures remain in selection.",'',
        '| Method | Groups | Precision | Recall | F1 | F0.5 | Same-label pair fragmentation |',
        '|---|---:|---:|---:|---:|---:|---:|']
    for method,count,m in [('ISOLATION',30,isolation),('PRED',len(groups['groups']),partitions)]:
        report.append(f'| {method} | {count} | '+' | '.join(f"{m['bcubed'][key]:.2%}" for key in ('precision','recall','f1','f0.5'))+f" | {m['fragmentation_rate']:.2%} |")
    report+=['','PRED uses the existing site-observed policy and excludes PropertyChecker oracle locations. '
        'Selection uses native Increase and Importance with deterministic lexical ties. '
        'No labels guide selection. Independent per-execution set-intersection metrics reproduce the contingency-table calculation.','',
        '## Selected PRED predicates','', '| Group | Predicate | Importance | Assigned failures | Diagnosis counts |',
        '|---|---|---:|---:|---|']
    for i,g in enumerate(groups['groups'],1):
        counts=scores['groups'][i-1]['label_counts']
        report.append(f"| {i} | `{g['predicate']}` | {g['importance']:.6f} | {len(g['assigned'])} | {counts} |")
    report+=['','This comparison measures agreement with heuristic diagnosis labels on the mining corpus. '
        'It does not establish held-out generalization or validated root-cause identification. '
        'PRED observes instrumented branch outcomes, whereas ISOLATION observes message and local-event histories. '
        'Their information sources differ.','']
    (out/'REPORT.md').write_text('\n'.join(report),encoding='utf-8')
    print(json.dumps(summary,indent=2),flush=True)


if __name__=='__main__':
    main()
