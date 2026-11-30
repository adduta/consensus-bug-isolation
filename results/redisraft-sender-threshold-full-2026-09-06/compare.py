"""Audit existing group outputs without rematching groups or changing metrics.

Run from repository root: python <this file> --out <fresh comparison.json>
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    current = Path(__file__).resolve().parent
    root = current.parent
    paths = {
        'previous_isolation': root/'redisraft-paper-labels-1.1-full-parallel-2026-09-06',
        'sender_threshold_isolation': current,
        'pred': root/'redisraft-pred-paper-labels-1.1-full-2026-09-06',
    }
    reference = next(iter(paths.values()))
    cohort_bytes = (reference/'cohort.jsonl').read_bytes()
    label_bytes = (reference/'labels.jsonl').read_bytes()
    rows = {r['name']: r for r in map(json.loads, cohort_bytes.splitlines()) if not r['exclusions']}
    failures = {k for k, r in rows.items() if r['classification'] != 'no_recorded_failure'}
    supported = sorted({str(bug) for r in rows.values() for bug in r['bug_ids']}, key=int)
    output = {
        'cohort_sha256': hashlib.sha256(cohort_bytes).hexdigest(),
        'labels_sha256': hashlib.sha256(label_bytes).hexdigest(),
        'all_cohorts_and_labels_byte_identical': True,
        'note': 'Native group metrics, no rematching or overall F1. Unknown bug absences remain unknown.',
        'methods': {},
    }
    for method, path in paths.items():
        assert (path/'cohort.jsonl').read_bytes() == cohort_bytes, f'Cohort differs: {method}'
        assert (path/'labels.jsonl').read_bytes() == label_bytes, f'Labels differ: {method}'
        metadata, summary = read(path/'metadata.json'), read(path/'summary.json')
        assert metadata['status'] == 'complete', method
        assert summary['selected'] == len(rows) and summary['failed'] == len(failures)
        assert metadata['labels_sha256'] == output['labels_sha256']
        metrics = {r['group']: r for r in read(path/'metrics.json')}
        groups = read(path/'groups.json')
        assert len(groups) == summary['groups'] == len(metrics)
        assigned, compositions = set(), []
        for group in groups:
            number, members = group['group'], set(group['members'])
            assert len(members) == len(group['members']) == metrics[number]['size']
            assert not members & assigned and members <= failures
            assigned.update(members)
            counts = Counter(str(bug) for name in members for bug in rows[name]['bug_ids'])
            for bug in supported:
                assert metrics[number]['per_bug'][bug]['TP'] == counts[bug]
            compositions.append({
                'group': number, 'size': len(members), 'bug_counts': dict(counts),
                'unmatched_failures': sum(not rows[name]['bug_ids'] for name in members),
                'per_bug': {bug: metrics[number]['per_bug'][bug] for bug in supported},
            })
        assert failures - assigned == set(summary['unassigned'])
        largest = max(compositions, key=lambda g: g['size'])
        selected = [line for line in (path/'isolation.log').read_text().splitlines() if '(f_true:' in line]
        assert len(selected) == len(groups)
        output['methods'][method] = {
            'directory': str(path), 'summary': summary,
            'elapsed_seconds': metadata['elapsed_seconds'],
            'groups_per_bug': {bug: sum(g['bug_counts'].get(bug, 0) > 0 for g in compositions) for bug in supported},
            'groups_with_multiple_known_bug_ids': sum(len(g['bug_counts']) > 1 for g in compositions),
            'largest_group': largest,
            'all_groups': compositions,
            'selected_predicates': selected,
        }
    with args.out.open('x', encoding='utf-8') as handle:
        json.dump(output, handle, indent=2, sort_keys=True)
        handle.write('\n')
    for method, result in output['methods'].items():
        print(method, json.dumps({k: result[k] for k in ('groups_per_bug', 'largest_group')}, sort_keys=True))


if __name__ == '__main__':
    main()
