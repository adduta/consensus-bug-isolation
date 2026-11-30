"""Regenerate RQ2 JSON and CSV tables on an identical, verified cohort."""
import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.redisraft_isolation import save
from src.analysis.rq2_metrics import partition_metrics
from src.analysis.rq2_reference import reference_view, score_reference_groups
from src.protocols.redisraft_labels import RedisRaftLabels


def load_cohort(path):
    rows = [json.loads(line) for line in Path(path).read_text().splitlines()]
    if len({r['name'] for r in rows}) != len(rows):
        raise ValueError('Duplicate cohort identities')
    return {r['name']: r for r in rows if not r['exclusions']}


def evaluate(methods, labels_path, out, min_bug_support=100, reference='paper'):
    if min_bug_support < 1:
        raise ValueError('min_bug_support must be positive')
    index = RedisRaftLabels(labels_path)
    label_rows = {f'run_{r}/iter_{i:05d}': row for (r,i),row in index.rows.items()}
    cohorts = [load_cohort(Path(m)/'cohort.jsonl') for m in methods]
    if not cohorts or any(set(c) != set(cohorts[0]) for c in cohorts):
        raise ValueError('Methods must include exactly the same scenarios')
    names = set(cohorts[0])
    if names - label_rows.keys():
        raise ValueError('Missing scenario labels')
    # Any change in binary outcome requires rerunning isolation, not rescoring it.
    for cohort in cohorts:
        for name, row in cohort.items():
            if RedisRaftLabels.successful(row) != RedisRaftLabels.successful(label_rows[name]):
                raise ValueError(f'Binary outcome changed; rerun required: {name}')
    failures = {n for n in names if not index.successful(label_rows[n])}
    catalog_path = Path(labels_path).with_name('root_cause_catalog.json')
    catalog = json.loads(catalog_path.read_text()) if reference == 'root-causes' else None
    view = reference_view({n: label_rows[n] for n in names}, reference, catalog)
    complete = view['complete']
    labelled = {n for n in failures if view['positives'][n]}
    multiple = {n for n in failures if len(view['positives'][n]) > 1}
    supports = Counter(complete.values())
    output = dict(label_sha256=index.sha256, included=len(names), failures=len(failures),
        reference=reference,
        primary_policy=('Fully reviewed single primary root cause, confidence confirmed/supported; secondary roles excluded'
                        if reference == 'root-causes' else 'Complete single numbered bug family only; no inferred root-cause merges'),
        coverage=dict(any_positive= len(labelled)/len(failures) if failures else None,
                      complete_single=len(complete)/len(failures) if failures else None,
                      multiple=len(multiple), unknown=len(failures-labelled)),
        quantitative_min_support=min_bug_support,
        support=dict(supports), small_classes=sorted(b for b,n in supports.items() if n < min_bug_support),
        excluded_primary=view['excluded_primary'], review_statuses=view['review_statuses'],
        secondary_finding_support=view['secondary_finding_support'], methods={})
    if catalog is not None:
        output['root_cause_catalog_sha256'] = hashlib.sha256(catalog_path.read_bytes()).hexdigest()
    source_root = Path(__file__).resolve().parents[1]
    output['analysis_source_sha256'] = {str(p.relative_to(source_root)): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in (Path(__file__), source_root/'src/analysis/rq2_metrics.py',
                  source_root/'src/analysis/rq2_reference.py', source_root/'src/protocols/redisraft_labels.py')}
    boundary = None
    for method, cohort in zip(methods, cohorts):
        path = Path(method)
        meta = json.loads((path/'metadata.json').read_text())
        if meta['status'] != 'complete':
            raise ValueError('Incomplete method output')
        if meta.get('failure_boundary') is None:
            raise ValueError('Missing method boundary declaration')
        if boundary is not None and meta['failure_boundary'] != boundary:
            raise ValueError('Methods must use the same failure boundary')
        boundary = meta['failure_boundary']
        group_rows = json.loads((path/'groups.json').read_text())
        if [r['group'] for r in group_rows] != list(range(1,len(group_rows)+1)):
            raise ValueError('Group IDs must be consecutive and one-based')
        groups = [set(r['members']) for r in group_rows]
        if any(len(r['members']) != len(g) for r,g in zip(group_rows,groups)):
            raise ValueError('Duplicate group member')
        assigned = set().union(*groups) if groups else set()
        if assigned - failures:
            raise ValueError('Groups contain non-failures or excluded scenarios')
        primary = partition_metrics(groups, complete)
        frequent = {n:b for n,b in complete.items() if supports[b] >= min_bug_support}
        # Secondary confusion metrics retain partial positives and exclude unknowns.
        secondary = score_reference_groups(groups, view)
        unmatched = score_reference_groups([set()], view)[0]['per_family']
        mapping = {m['family']: m['group'] for m in primary['matching']}
        per_bug = {}
        for bug in view['families']:
            group = mapping.get(bug)
            scores = secondary[group-1]['per_family'][bug] if group else unmatched[bug]
            per_bug[bug] = dict(scores, matched_group=group,
                                quantitative_eligible=supports[bug] >= min_bug_support)
        output['methods'][str(path.resolve())] = dict(primary=primary,
            frequent_class_sensitivity=partition_metrics(groups, frequent),
            complete_signature_sensitivity=partition_metrics(groups, view['signatures']),
            **{('per_family' if reference == 'root-causes' else 'per_bug'): per_bug},
            per_group=secondary, group_count=len(groups), unassigned_all=sorted(failures-assigned),
            runtime_seconds=meta['elapsed_seconds'],
            extraction_runtime_seconds=meta.get('extraction_elapsed_seconds'),
            predicate_count=len(json.loads((path/'predicates.json').read_text())),
            input_sha256={name: hashlib.sha256((path/name).read_bytes()).hexdigest()
                          for name in ('metadata.json','groups.json','cohort.jsonl','predicates.json')})
    output['failure_boundary'] = boundary
    out = Path(out)
    out.mkdir(parents=True, exist_ok=False)
    save(out/'evaluation.json', output)
    save(out/'included.json', sorted(names))
    with (out/'primary.csv').open('w', newline='', encoding='utf-8') as stream:
        writer = csv.writer(stream)
        writer.writerow(['method','groups','primary_n','matched_fraction','bcubed_precision','bcubed_recall',
                         'bcubed_f1','merge_rate','fragmentation_rate','unassigned_all','label_coverage','runtime_seconds','predicate_count'])
        for method, values in output['methods'].items():
            p = values['primary']
            writer.writerow([method,values['group_count'],p['n'],p['matched_fraction'],
                *[p['bcubed'][k] for k in ('precision','recall','f1')],p['merge_rate'],p['fragmentation_rate'],
                len(values['unassigned_all']),output['coverage']['complete_single'],
                values['runtime_seconds'],values['predicate_count']])
    family_key = 'per_family' if reference == 'root-causes' else 'per_bug'
    with (out/('per-family.csv' if reference == 'root-causes' else 'per-bug.csv')).open('w', newline='', encoding='utf-8') as stream:
        writer = csv.writer(stream)
        fields = ['matched_group','support','TP','FP','FN','unknown','precision','recall','f1','f0_5','quantitative_eligible']
        writer.writerow(['method','family' if reference == 'root-causes' else 'bug']+fields)
        for method,values in output['methods'].items():
            for bug,scores in values[family_key].items():
                writer.writerow([method,bug]+[scores[f] for f in fields])
    with (out/'group-composition.csv').open('w', newline='', encoding='utf-8') as stream:
        writer = csv.writer(stream)
        writer.writerow(['method','group','size','family','TP','FP','FN','unknown_in_group','precision','recall','f1'])
        for method, values in output['methods'].items():
            for group in values['per_group']:
                for family, scores in group['per_family'].items():
                    writer.writerow([method,group['group'],group['size'],family]+[
                        scores[field] for field in ('TP','FP','FN','unknown_in_group','precision','recall','f1')])
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--methods', nargs='+', required=True, type=Path)
    parser.add_argument('--labels', required=True, type=Path)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--min-bug-support', default=100, type=int)
    parser.add_argument('--reference', choices=('paper', 'root-causes'), default='paper')
    args = parser.parse_args()
    result = evaluate(args.methods, args.labels, args.out, args.min_bug_support, args.reference)
    print(json.dumps({k:v for k,v in result.items() if k != 'methods'}, indent=2))


if __name__ == '__main__':
    main()
