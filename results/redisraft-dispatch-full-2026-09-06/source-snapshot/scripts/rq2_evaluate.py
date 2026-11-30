"""Post-hoc RQ2 evaluation; reference labels never enter ISOLATION reports."""
import argparse
import collections
import hashlib
import json
import math
import random
from pathlib import Path

from src.analysis.fault_localization import Report
from src.analysis.group_quality import isolate_groups, quality


def load(path):
    return [json.loads(line) for line in path.open(encoding='utf-8')]


def feature_rows(features):
    if isinstance(features, Path):
        with features.open(encoding='utf-8') as stream:
            for line in stream:
                yield json.loads(line)
    else:
        yield from features


def deduplicate(rows):
    """Connected components under any exact schedule/event/normalized-message hash."""
    parent = {r['id']: r['id'] for r in rows}
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    seen = {}
    for r in rows:
        for field in ('choices_hash', 'event_hash', 'message_hash'):
            value = r.get(field)
            if value is None:
                raise ValueError('Missing duplicate fingerprint')
            key = field, value
            if key in seen:
                a, b = find(r['id']), find(seen[key])
                parent[max(a,b)] = min(a,b)
            else:
                seen[key] = r['id']
    return {i: find(i) for i in parent}


def evaluate(rows, features, names, out, targets):
    out.mkdir(parents=True, exist_ok=False)
    ids = {r['id'] for r in rows}
    (out/'cohort.json').write_text(json.dumps(sorted(ids)))
    # This is the only information ISOLATION receives: ID, binary outcome, features.
    sizes = []
    def reports():
        seen = set()
        for f in feature_rows(features):
            if f['id'] not in ids:
                continue
            if f['id'] in seen:
                raise ValueError('Duplicate feature IDs')
            seen.add(f['id'])
            truth = set(f['true'])
            if not f['successful']:
                sizes.append({key: f[key] for key in ('id', 'event_count', 'message_count')})
            yield Report(f['successful'], {names[i]: i in truth for i in f['observed']}, f['id'])
        if seen != ids:
            raise ValueError('Incomplete feature join')
    result = isolate_groups(reports())
    methods = {'isolation': result}
    for field in ('event_count', 'message_count'):
        bins = collections.defaultdict(list)
        for f in sizes:
            n = f[field]
            bins['zero' if n == 0 else str(int(math.log2(n)))].append(f['id'])
        methods[field] = dict(groups=[dict(predicate=f'{field}:floor(log2)={k}', assigned=sorted(v),
            all_failure_hits=sorted(v), previously_assigned_hits=[]) for k,v in sorted(bins.items())],
            unassigned=[], failures=sum(len(v) for v in bins.values()))
    references = {r['id']: set(r['families'])-{'unclassified'} for r in rows if r['outcome']=='observed_target_crash'}
    all_labels = sorted(set().union(*references.values())) if references else []
    summaries = {}
    for method, result in methods.items():
        (out/f'{method}-groups.json').write_text(json.dumps(result, indent=2))
        scores = quality(result, references, all_labels)
        scores['frequent_macro'] = quality(result, references, targets)['macro']
        reliable = {r['id']: references[r['id']] for r in rows if r['id'] in references and
                    r['reports'] and all(q['complete'] and not q['interleaving_suspected'] and
                    q['family'] != 'unclassified' for q in r['reports'])}
        scores['complete_unambiguous_reports_only'] = quality(result, reliable, all_labels)
        scores['complete_unambiguous_reports_only']['assessed_failures'] = len(reliable)
        scores['complete_unambiguous_reports_only']['excluded_failures'] = len(references)-len(reliable)
        scores['campaigns'] = {campaign: quality(result,
            {r['id']: references[r['id']] for r in rows if r['campaign']==campaign and r['id'] in references}, targets)
            for campaign in sorted({r['campaign'] for r in rows})}
        (out/f'{method}-quality.json').write_text(json.dumps(scores, indent=2))
        summaries[method] = dict(n=len(rows), failures=len(references), groups=len(result['groups']),
            unassigned=len(result['unassigned']), macro=scores['macro'], frequent_macro=scores['frequent_macro'],
            merging_groups=scores['merging_groups'], per_label=scores['per_label'])
    return summaries


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--stream-features', action='store_true',
                        help='Read features once per variant without retaining the full table in memory')
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    meta = json.loads((args.data/'metadata.json').read_text())
    if 'completed' not in meta:
        raise ValueError('Feature extraction incomplete')
    manifest = load(args.data/'manifest.jsonl')
    rows = [r for r in manifest if r['primary_eligible']]
    features = args.data/'features.jsonl' if args.stream_features else load(args.data/'features.jsonl')
    if not args.stream_features and len({f['id'] for f in features}) != len(features):
        raise ValueError('Duplicate feature IDs')
    components = deduplicate(rows)
    (args.out/'duplicates.json').write_text(json.dumps(components))
    dedup = [r for r in rows if components[r['id']] == r['id']]
    counts = collections.Counter(label for r in rows for label in r['families'] if label != 'unclassified')
    # Frozen support rule, independent of algorithm output; symptom labels only.
    targets = sorted(label for label, count in counts.items() if count >= 200)
    summary = dict(label_kind='symptom_family_not_root_cause', targets=targets, variants={})
    for name, cohort in [('natural', rows), ('deduplicated', dedup)]:
        print(name, len(cohort), flush=True)
        summary['variants'][name] = evaluate(cohort, features, meta['grammar'], args.out/name, targets)
    # Frequency balancing is declared benchmark sampling, before blind grouping.
    # Mixed/other failures stay in natural results; do not assign them exclusively.
    pools = {label: [r for r in dedup if set(r['families'])=={label}] for label in targets}
    count = min(len(v) for v in pools.values())
    contrasts = [r for r in dedup if r['outcome']=='no_observed_target_failure']
    for seed in (20260905, 20260906, 20260907):
        rng = random.Random(seed)
        cohort = [r for label in targets for r in rng.sample(pools[label], count)]
        cohort += rng.sample(contrasts, min(len(contrasts), len(cohort)))
        name = f'balanced-{seed}'
        print(name, len(cohort), flush=True)
        summary['variants'][name] = evaluate(cohort, features, meta['grammar'], args.out/name, targets)
    summary['balanced_per_family'] = count
    summary['provenance'] = {}
    for path in (args.data/'manifest.jsonl', args.data/'features.jsonl', Path(__file__), Path('src/analysis/group_quality.py')):
        with path.open('rb') as stream:
            summary['provenance'][str(path)] = hashlib.file_digest(stream, 'sha256').hexdigest()
    (args.out/'summary.json').write_text(json.dumps(summary, indent=2))
    print('Complete', flush=True)


if __name__ == '__main__':
    main()
