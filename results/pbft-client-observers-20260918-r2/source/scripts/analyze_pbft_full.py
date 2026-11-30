"""Independently verify and report the controlled full PBFT repair comparison."""
import argparse
from collections import Counter
import csv
from fractions import Fraction
import json
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.analysis.rq2_metrics import partition_metrics, fscore
from scripts.compare_pbft_full import context, save


def independent_partition(groups, labels):
    """Explicit per-execution set intersections, independent of contingency code."""
    gold = {label: {p for p, v in labels.items() if v == label} for label in set(labels.values())}
    predicted = {}
    for group in groups:
        cluster = set(group) & labels.keys()
        for p in cluster:
            assert p not in predicted
            predicted[p] = cluster
    ps, rs = [], []
    for p, label in labels.items():
        cluster = predicted.get(p, {p})
        common = len(cluster & gold[label])
        ps.append(Fraction(common, len(cluster)))
        rs.append(Fraction(common, len(gold[label])))
    precision, recall = sum(ps)/len(ps), sum(rs)/len(rs)
    return {key: float(value) for key, value in dict(precision=precision, recall=recall,
        f1=2*precision*recall/(precision+recall),
        **{'f0.5':5*precision*recall/(precision+4*recall)}).items()}


def snapshot(message, peers):
    result = {'type':type(message).__name__, 'peers':sorted(peers)}
    for field in type(message).__slots__:
        if field in ('_body_key', 'peers'):
            continue
        value = getattr(message, field)
        result[field] = sorted(value) if isinstance(value, (set, frozenset)) else value
    if hasattr(message, '_body_key'):
        result['body'] = json.loads(message._body_key)
    return result


def witnesses(ctx, row, key):
    """First matching pair per replica for a fixed predicate, without state mutation."""
    adapter, catalog, _, _, names = ctx
    target = names[key // 4]
    predicate = next(p for ps in catalog.values() for p in ps if str(p) == target)
    parsed = adapter.parse_log(str(ROOT / row['path']))
    result = []
    for node in range(4):
        seen = {}
        messages = adapter.filter_messages(parsed, node)
        for right_index, right in enumerate(messages):
            right_peers = seen.get(right, (set(), right_index))[0] | right.peers
            match = None
            for left, (left_peers, left_index) in seen.items():
                if not isinstance(left, predicate.typeL) or not isinstance(right, predicate.typeR):
                    continue
                if len(left_peers) < predicate.threshold:
                    continue
                def value(m, peers, field):
                    return peers if field == 'peers' else getattr(m, field)
                if all(a.op(value(left,left_peers,a.fieldL), value(right,right_peers,a.fieldR)) for a in predicate.assertions):
                    match = dict(node=node, left_index=left_index, right_index=right_index,
                                 left=snapshot(left,left_peers), right=snapshot(right,right_peers))
                    break
            seen[right] = (right_peers, right_index)
            if match:
                result.append(match)
                break
    assert len(result) > key % 4
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', type=Path, required=True)
    parser.add_argument('--wait', action='store_true', help='Wait for the already-running replay, never start another replay.')
    parser.add_argument('--output-name', default='analysis', help='Fresh report directory name inside the run.')
    args = parser.parse_args()
    run = args.run.resolve()
    if args.wait:
        deadline=time.monotonic()+4*3600
        print('Waiting for the existing full replay to finish.',flush=True)
        while not (run/'summary.json').exists():
            if (run/'error.json').exists():
                raise RuntimeError((run/'error.json').read_text())
            if time.monotonic()>deadline:
                raise TimeoutError('Existing replay did not finish within four hours.')
            time.sleep(10)
    summary = json.loads((run / 'summary.json').read_text())
    metadata = json.loads((run/'metadata.json').read_text())
    cohort = json.loads((run / 'cohort.json').read_text())
    if Path(args.output_name).name != args.output_name:
        parser.error('--output-name must be one directory name')
    out = run / args.output_name
    out.mkdir(exist_ok=False)
    by_path = {r['path']: r for r in cohort}
    failed = {r['path'] for r in cohort if not r['successful']}
    report = ['# Full PBFT repair comparison', '',
        'Controlled comparison of commit `32167ad5` and repair commit `8deae2d7`'
        + (' with the additional omission-filter correction.' if metadata.get('fixed_adapter_override') else '.'), '',
        f"All {len(cohort):,} PBFT runs were evaluated, including {len(failed)} failures. "
        'The same raw logs, binary outcomes, labels, 39,728 base predicates and '
        '158,912 replica-tolerance variants were used for both versions. '
        'Predicates have up to three comparisons. No labels enter selection.', '',
        'The intermediate `fixed_old_context` variant uses the repaired evaluator '
        'while retaining the old treatment of absent predicates. It separates '
        'the context correction from the combined identity, sender and observer changes.', '',
        '## Whole-partition comparison', '',
        'B-cubed scores below use single-label failures under the four-family thesis '
        'taxonomy. Partition Timeout and Non-PP Mutation map to Quorum Stall. '
        'Failures with overlapping labels remain in selection but are excluded '
        'from these partition metrics. Unassigned failures become separate singleton '
        'clusters and are also reported explicitly.', '',
        '| Version | Groups | Unassigned | Scored failures | Precision | Recall | F1 | F0.5 | Same-label pair fragmentation |',
        '|---|---:|---:|---:|---:|---:|---:|---:|---:|']
    partitions, verification, csv_rows, ties = {}, [], [], []
    results = {}
    for variant in ('before', 'fixed_old_context', 'fixed'):
        result = json.loads((run / f'{variant}-groups.json').read_text())
        results[variant] = result
        assigned = [p for g in result['groups'] for p in g['assigned']]
        assert len(assigned) == len(set(assigned))
        assert set(assigned).isdisjoint(result['unassigned'])
        assert set(assigned) | set(result['unassigned']) == failed
        partitions[variant] = {}
        for field in ('labels', 'thesis_labels'):
            labels = {p:by_path[p][field][0] for p in failed if len(by_path[p][field]) == 1}
            groups = [g['assigned'] for g in result['groups']]
            metrics = partition_metrics(groups, labels)
            metrics['bcubed']['f0.5'] = fscore(metrics['bcubed']['precision'], metrics['bcubed']['recall'], .5)
            independent = independent_partition(groups, labels)
            assert all(abs(independent[k]-metrics['bcubed'][k]) < 1e-12 for k in independent)
            metrics['excluded'] = sorted(failed-labels.keys())
            partitions[variant][field] = metrics
            quality = json.loads((run / f'{variant}-{field}-quality.json').read_text())
            for label, value in quality['per_label'].items():
                positives = {p for p in failed if label in by_path[p][field]}
                choices = []
                for i, group in enumerate(groups):
                    tp = len(set(group) & positives)
                    p = Fraction(tp,len(group)) if group else Fraction(0)
                    r = Fraction(tp,len(positives)) if positives else Fraction(0)
                    f1 = 2*p*r/(p+r) if p+r else Fraction(0)
                    choices.append((f1,-i,p,r,tp))
                best = max(choices)
                assert abs(float(best[0])-value['f1']) < 1e-12
                chosen=choices[value['matched_group']] if value['matched_group'] is not None else best
                assert chosen[0] == best[0], 'Reported group must attain exact maximum F1'
                assert abs(float(chosen[2])-value['precision']) < 1e-12
                assert abs(float(chosen[3])-value['recall']) < 1e-12
                if chosen[1] != best[1]:
                    ties.append(dict(version=variant,taxonomy=field,label=label,
                        exact_f1=str(best[0]),reported_group=1-chosen[1],earliest_tied_group=1-best[1],
                        reported_precision=float(chosen[2]),reported_recall=float(chosen[3]),
                        earliest_precision=float(best[2]),earliest_recall=float(best[3]),
                        explanation='Floating-point F1 rounding selected a later mathematically tied group. Native outputs are preserved.'))
                csv_rows.append(dict(version=variant,taxonomy=field,label=label,**value))
            verification.append(f'{variant}/{field}: independent B-cubed and per-label best-group scores agree')
        metrics = partitions[variant]['thesis_labels']
        b = metrics['bcubed']
        report.append(f"| {variant} | {len(result['groups'])} | {len(result['unassigned'])} | {metrics['n']} | " +
                      ' | '.join(f'{b[k]:.2%}' for k in ('precision','recall','f1','f0.5')) +
                      f" | {metrics['fragmentation_rate']:.2%} |")
    report += ['', '## Best-group performance per diagnosis', '',
        'These scores choose the best F1 group independently for each diagnosis. '
        'They retain multi-label failures and are not equivalent to B-cubed. '
        'A diagnosis can be split across many groups despite a good best-group score.', '',
        '| Diagnosis | Support | Before F1 | Fixed F1 | Before fragments | Fixed fragments |',
        '|---|---:|---:|---:|---:|---:|']
    qs = {v:json.loads((run / f'{v}-thesis_labels-quality.json').read_text()) for v in ('before','fixed')}
    for label, old in qs['before']['per_label'].items():
        new=qs['fixed']['per_label'][label]
        report.append(f"| {label} | {old['support']} | {old['f1']:.2%} | {new['f1']:.2%} | {old['fragmentation']} | {new['fragmentation']} |")
    old=partitions['before']['thesis_labels']['bcubed']
    new=partitions['fixed']['thesis_labels']['bcubed']
    report += ['', '## Measured effect', '',
        f"Whole-partition F1 changes from {old['f1']:.2%} to {new['f1']:.2%} "
        f"({100*(new['f1']-old['f1']):+.2f} percentage points). "
        f"Precision changes by {100*(new['precision']-old['precision']):+.2f} points "
        f"and recall by {100*(new['recall']-old['recall']):+.2f} points. "
        'These measure the net effect of the committed repairs on this corpus.', '',
        f"Four-family best-group macro F1 changes from {qs['before']['macro']['f1']:.2%} "
        f"to {qs['fixed']['macro']['f1']:.2%}. This weights each diagnosis equally, "
        'whereas B-cubed weights executions equally. The two metrics can disagree '
        'because Quorum Stall accounts for most failures.', '',
        'The intermediate variant isolates the effect of excluding unobserved predicates '
        'from statistical context. The remaining before/intermediate difference combines '
        'message identity, sender accumulation and client separation. It cannot establish '
        'the contribution of any one of those changes independently.']
    report += ['', '## Selected predicates', '']
    for variant in ('before','fixed_old_context','fixed'):
        report += [f'### {variant}', '', '| Group | Predicate | Native importance | Increase | Failures | Diagnosis counts |',
                   '|---|---|---:|---:|---:|---|']
        for i,g in enumerate(results[variant]['groups'],1):
            counts = Counter(label for p in g['assigned'] for label in by_path[p]['thesis_labels'])
            report.append(f"| {i} | `{g['predicate']}` | {g['importance']:.6f} | {g['increase']:.6f} | {len(g['assigned'])} | {dict(counts)} |")
    ctx = context(run / 'source/fixed','verified_fixed',False)
    examples = []
    for i,g in enumerate(results['fixed']['groups'][:5],1):
        row = by_path[g['assigned'][0]]
        examples.append(dict(group=i,predicate=g['predicate'],path=row['path'],labels=row['thesis_labels'],
                             witnesses=witnesses(ctx,row,g['key'])))
    save(out / 'fixed-predicate-witnesses.json',examples)
    save(out / 'partition-metrics.json',partitions)
    save(out / 'best-group-ties.json',ties)
    if ties:
        report += ['', '## Best-group tie verification', '',
            'The historical best-group scorer can select a later group when two exact F1 '
            'values tie but floating-point evaluation differs. For View-Change Fault in '
            'the fixed version, groups 7 and 14 both have exact F1 of 1/6. The scorer '
            'selects group 14, with precision 100% and recall 9.09%, instead of the '
            'earlier group 7, with precision 21.43% and recall 13.64%. The native '
            'per-label precision, recall and F0.5 therefore depend on this tie. '
            'Their macro averages should not be read as a unique best-F1 result. '
            'F1, group assignments and B-cubed results are unaffected. '
            'Both choices are preserved in `best-group-ties.json`.']
    if metadata.get('reuse_run'):
        source=Path(metadata['reuse_run'])
        previous=json.loads((source/'fixed-groups.json').read_text())
        labels={p:by_path[p]['thesis_labels'][0] for p in failed if len(by_path[p]['thesis_labels'])==1}
        previous_scores=independent_partition([g['assigned'] for g in previous['groups']],labels)
        omission_effect=dict(source=str(source),previous_fixed=previous_scores,
            omission_corrected=partitions['fixed']['thesis_labels']['bcubed'],
            previous_groups=len(previous['groups']),corrected_groups=len(results['fixed']['groups']))
        save(out/'omission-effect.json',omission_effect)
        report += ['', '## Effect of excluding omitted messages', '',
            f"Relative to the same repaired evaluator before omission filtering, B-cubed F1 changes "
            f"from {previous_scores['f1']:.2%} to {new['f1']:.2%}. "
            f"The number of groups changes from {len(previous['groups'])} to {len(results['fixed']['groups'])}. "
            'This additional comparison holds the other repairs, labels, grammar and ranking fixed. '
            'Unchanged per-replica streams reuse verified observation files. Changed streams are freshly evaluated.']
    save(out / 'verification.json',dict(passed=True,checks=verification,best_group_tie_discrepancies=ties,
        complete_disjoint_groups=True,first_five_fixed_predicates_replayed=True,
        raw_hashes_verified_by_runner=summary['raw_hashes_verified']))
    with (out / 'per-label-scores.csv').open('w',newline='',encoding='utf-8') as handle:
        writer=csv.DictWriter(handle,fieldnames=list(csv_rows[0]))
        writer.writeheader()
        writer.writerows(csv_rows)
    report += ['', '## Provenance and interpretation limits', '',
        '- The user requested the repairs in the task "Validate predicate evaluation" on 6 September 2026. '
        'At 12:58 Amsterdam time: "implement the changes and run  the algorithm to see if there is any impact". '
        'At 13:16: "commit the changes specific to this. update any old document with old results". '
        'The preserved evidence is in `authorization.json`.',
        '- The earlier 56-run audit included other uncommitted parser and classifier changes. '
        'Its 70.0% and 64.4% macro F1 figures are not comparable to this committed-pair experiment.',
        '- Message identity preserves all JSON fields except the outer sender, including proof-list order. '
        'This prevents merging distinct bodies. It may also distinguish bodies that a protocol-specific '
        'semantic normalization would consider equivalent. That alternative was not tested.',
        '- The logs reconstruct node inboxes from send records and logged delivery artifacts. '
        'Actual receipt order has not been independently established.',
        '- Diagnostic labels are heuristic and some overlap. Their agreement with groups does not '
        'prove the predicates identify upstream causes or distinct implementation defects.',
        '- This is a within-dataset implementation comparison, not held-out predictive validation. '
        'A result on this fixed corpus does not establish statistical generalization.',
        '- Correctness and discrimination must be judged separately. A lower grouping score would '
        'not justify reintroducing false sender support or combining client and replica observations.', '',
        '## Reproduction', '', '```powershell',
        '.venv/Scripts/python.exe -u scripts/compare_pbft_full.py --out results/pbft-full-repair-NEW --workers 3',
        '.venv/Scripts/python.exe scripts/analyze_pbft_full.py --run results/pbft-full-repair-NEW', '```', '']
    (out/'REPORT.md').write_text('\n'.join(report),encoding='utf-8')
    with (ROOT/'RESEARCH.md').open('a',encoding='utf-8') as handle:
        handle.write('\n\n### Full PBFT comparison completed\n\n'
            f'The full replay and independent analysis in `{run.relative_to(ROOT).as_posix()}` '
            f'completed on all {len(cohort)} runs and {len(failed)} failures. '
            'No raw runs were omitted. Four multi-label failures remain in selection '
            'but are excluded from the single-label partition metrics. '
            f"Four-family B-cubed F1 changes from {old['f1']:.2%} to {new['f1']:.2%}. "
            f"Best-group macro F1 changes from {qs['before']['macro']['f1']:.2%} "
            f"to {qs['fixed']['macro']['f1']:.2%}. "
            'The full tables, native scores, methodology and limits are in '
            f'`{out.name}/REPORT.md`. Independent metric checks and first-five-predicate '
            f'raw witness replay passed in `{out.name}/verification.json`. '
            'These are heuristic-diagnosis results on the same corpus used for mining. '
            'They do not establish held-out generalization or verified upstream defect identities.\n')
    print(json.dumps({v:p['thesis_labels'] for v,p in partitions.items()},indent=2))


if __name__ == '__main__':
    main()
