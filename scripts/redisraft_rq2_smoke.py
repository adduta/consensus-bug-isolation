"""Reproduce grammar ablations with original stopping on DEVELOPMENT observations."""
import argparse
import csv
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.redisraft_rq2_replay import replay
from scripts.redisraft_isolation import save


def jaccard(left, right):
    return len(left & right) / len(left | right) if left or right else 1.0


def groups(path):
    return [set(g['members']) for g in json.loads((path/'groups.json').read_text())]


def explanations(path):
    pattern = re.compile(r'^(\S+) (.+) \(f_true: (\d+), f_false: (\d+), s_true: (\d+), s_false: (\d+)\)$', re.M)
    return [dict(group=i, predicate=m[2], importance=float(m[1]), support=int(m[3]))
            for i,m in enumerate(pattern.finditer((path/'isolation.log').read_text()),1)]


def write_table(result, path):
    """A small comparison table derived solely from comparison.json content."""
    with Path(path).open('x', newline='', encoding='utf-8') as stream:
        writer = csv.writer(stream)
        writer.writerow(['variant','scenarios','failures','predicates','groups','low_support_groups',
                         'unassigned','exact_old_groups_retained'])
        for name,row in result['variants'].items():
            writer.writerow([name,row['selected'],row['failed'],row['predicate_count'],row['groups'],
                             row['low_support_groups'],len(row['unassigned']),row['exact_old_groups_retained']])


def run(source, out):
    source, out = Path(source), Path(out)
    out.mkdir(parents=True, exist_ok=False)
    old = groups(source)
    result = dict(development_only=True, source=str(source.resolve()), variants={})
    variants = ('original', 'display-only', 'no-request-term', 'same-response-reject', 'v1.5')
    for variant in variants:
        name = variant+'-original'
        path = out/name
        summary = replay(source, path, variant)
        current = groups(path)
        result['variants'][name] = dict(summary, predicates=explanations(path),
            exact_old_groups_retained=sum(g in current for g in old),
            low_support_groups_removed=sum(len(g)<20 for g in old)-sum(len(g)<20 for g in current),
            old_group_best_jaccard=[max((jaccard(g,h) for h in current), default=0) for g in old])
        if name == 'original-original' and current != old:
            raise AssertionError('Original replay differs from raw run')
        print(name, summary['groups'], 'groups;', len(summary['unassigned']), 'unassigned', flush=True)
    save(out/'comparison.json', result)
    write_table(result, out/'comparison.csv')
    return result


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    args = p.parse_args()
    run(args.source, args.out)
