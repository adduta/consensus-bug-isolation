"""Verify paired cohorts and render every group's metrics for chat."""
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
PATHS = [ROOT/'redisraft-receiver-isolation-rerun-20260909',
         ROOT/'redisraft-receiver-pred-full-20260909']


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def triple(score):
    return '/'.join('—' if score[k] is None else f'{score[k]*100:.2f}'
                    for k in ('precision', 'recall', 'f1'))


cohorts = [dict((row['name'], row) for row in map(json.loads,
               (path/'cohort.jsonl').read_text().splitlines())) for path in PATHS]
assert cohorts[0] == cohorts[1], 'Cohorts differ'
print('IDENTICAL COHORTS:', len(cohorts[0]))
comparison = {}
for title, path in zip(('ISOLATION', 'PRED'), PATHS):
    summary, scores, groups = (read(path/name) for name in ('summary.json', 'metrics.json', 'groups.json'))
    chosen = []
    for line in (path/'isolation.log').read_text().splitlines():
        match = re.fullmatch(r'([\d.eE+-]+) (.+) \(f_true: (\d+), f_false: (\d+), s_true: (\d+), s_false: (\d+)\)', line)
        if match:
            chosen.append(dict(importance=float(match[1]), predicate=match[2],
                **{key: int(match[i]) for i, key in enumerate(('f_true','f_false','s_true','s_false'), 3)}))
    assert len(chosen) == len(scores) == len(groups) == summary['groups']
    all_members = [m for group in groups for m in group['members']]
    assert len(all_members) == len(set(all_members))
    assert len(all_members) + len(summary['unassigned']) == summary['failed']
    assert not set(all_members) & set(summary['unassigned'])
    for choice, score, group in zip(chosen, scores, groups):
        assert score['size'] == len(group['members']) == choice['f_true']
    print('\n'+title, json.dumps(summary))
    print('PREDICATES')
    for i, (choice, score) in enumerate(zip(chosen, scores), 1):
        print(i, score['size'], choice['predicate'])
    print('SCORES: G | B3 P/R/F1 | B4 | B5 | B7 | B8')
    for score in scores:
        print(str(score['group'])+' | '+' | '.join(triple(score['per_bug'][b]) for b in ('3','4','5','7','8')))
    absent = ('1','2','6','9','10','11','12','13')
    assert all(score['per_bug'][b]['support'] == 0 for score in scores for b in absent)
    for b in absent:
        print('ZERO-SUPPORT BUG', b, {value:[s['group'] for s in scores if triple(s['per_bug'][b])==value]
              for value in sorted({triple(s['per_bug'][b]) for s in scores})})
    comparison[title] = dict(summary=summary, chosen_predicates=chosen, metrics=scores)
with (Path(__file__).parent/'comparison.json').open('x', encoding='utf-8') as stream:
    json.dump(comparison, stream, indent=2)
