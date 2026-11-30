"""Audit a fresh site-observed PRED extraction against its legacy dense cache.

Requires the same ordered cohort and catalogue. Checks every saved true outcome
and reconstructs site observation from either outcome, independently of parsing.
Writes initial (before recursive elimination) predicate counts and scores.
"""
import argparse
import csv
import gzip
import hashlib
from itertools import zip_longest
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.redisraft_rq2_predicate_scores import CHOICE
from src.protocols.redisraft_evidence import PRED_OBSERVATION_SEMANTICS


def counts_score(counts):
    ft, ff, st, sf = counts
    failure = ft / (ft + st) if ft + st else 0
    context = (ft + ff) / sum(counts) if sum(counts) else 0
    return dict(failure_true=ft, failure_false=ff, success_true=st,
                success_false=sf, failure=failure, context=context,
                increase=failure-context)


def audit(old, new, out):
    old, new, out = map(Path, (old, new, out))
    if out.exists():
        raise FileExistsError(out)
    metas = [json.loads((root/'metadata.json').read_text()) for root in (old, new)]
    if any(m.get('status') != 'complete' or not m.get('baseline') for m in metas):
        raise ValueError('Requires two completed PRED extractions')
    if metas[1].get('pred_observation_semantics') != PRED_OBSERVATION_SEMANTICS:
        raise ValueError('New extraction does not declare site-observed semantics')
    for field in ('labels_sha256', 'data_dir', 'failure_boundary', 'temporal_boundary'):
        if not metas[0].get(field) or metas[0][field] != metas[1].get(field):
            raise ValueError(f'Extraction provenance differs: {field}')
    names = json.loads((old/'predicates.json').read_text())
    if names != json.loads((new/'predicates.json').read_text()) or len(names) != len(set(names)):
        raise ValueError('Predicate catalogues differ or contain duplicates')
    sites = {}
    for i, name in enumerate(names):
        site, value = name.rsplit(' ', 1)
        if not site.startswith('PRED ') or value not in ('0', '1'):
            raise ValueError('Requires binary PRED outcome predicates')
        sites.setdefault(site, set()).add(i)
    if any(len(ids) != 2 for ids in sites.values()):
        raise ValueError('Each site requires both outcomes')
    partners = {i: ids for ids in sites.values() for i in ids}
    totals = [[[0, 0, 0, 0] for _ in names] for _ in range(2)]
    n = failed = removed = 0
    seen = set()
    valid = set(range(len(names)))
    with gzip.open(old/'observations.jsonl.gz', 'rt') as left, \
            gzip.open(new/'observations.jsonl.gz', 'rt') as right:
        for a, b in zip_longest(left, right):
            if a is None or b is None:
                raise ValueError('Cohort sizes differ')
            rows = [json.loads(a), json.loads(b)]
            if rows[0]['name'] != rows[1]['name'] or rows[0]['successful'] != rows[1]['successful']:
                raise ValueError('Ordered scenario identity or outcome differs')
            if rows[0]['name'] in seen:
                raise ValueError('Duplicate scenario')
            seen.add(rows[0]['name'])
            truth = set(rows[0]['true'])
            if truth != set(rows[1]['true']) or not truth <= valid:
                raise ValueError('Logged true outcomes differ or are invalid')
            if set(rows[0]['observed']) != valid:
                raise ValueError('Legacy cache is not dense')
            expected = set().union(*(partners[i] for i in truth)) if truth else set()
            if set(rows[1]['observed']) != expected:
                raise ValueError('New observed sites do not match logged outcomes')
            removed += len(valid) - len(expected)
            n += 1
            failed += not rows[0]['successful']
            for counts, row in zip(totals, rows):
                for i in row['observed']:
                    counts[i][2 * row['successful'] + (i not in truth)] += 1
    predicates = [dict(predicate=name, old=counts_score(totals[0][i]),
                       new=counts_score(totals[1][i])) for i, name in enumerate(names)]
    selections = {}
    for key, root in (('old', old), ('new', new)):
        summary = json.loads((root/'summary.json').read_text())
        choices = [dict(importance=float(m[1]), predicate=m[2], support=int(m[3]))
                   for m in CHOICE.finditer((root/'isolation.log').read_text())]
        selections[key] = dict(groups=summary['groups'], unassigned=len(summary['unassigned']),
                               selected_predicates=choices)
    result = dict(scenarios=n, failures=failed, true_outcomes_unchanged=True,
                  site_observations_verified=True, removed_false_observations=removed,
                  positive_increase_old=sum(p['old']['increase'] > 0 for p in predicates),
                  positive_increase_new=sum(p['new']['increase'] > 0 for p in predicates),
                  selections=selections, predicates=predicates, sources={})
    for root in (old, new):
        result['sources'][str(root.resolve())] = {}
        for filename in ('metadata.json', 'observations.jsonl.gz', 'predicates.json',
                         'summary.json', 'isolation.log'):
            with (root/filename).open('rb') as stream:
                result['sources'][str(root.resolve())][filename] = hashlib.file_digest(stream, 'sha256').hexdigest()
    out.mkdir(parents=True, exist_ok=False)
    (out/'audit.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    flat = [dict(predicate=p['predicate'], **{f'{side}_{k}': v
            for side in ('old', 'new') for k, v in p[side].items()}) for p in predicates]
    with (out/'initial-predicate-scores.csv').open('w', newline='', encoding='utf-8') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(flat[0]))
        writer.writeheader()
        writer.writerows(flat)
    return {k: v for k, v in result.items() if k not in ('predicates', 'sources', 'selections')}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--old', type=Path, required=True)
    parser.add_argument('--new', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(audit(args.old, args.new, args.out), indent=2))
