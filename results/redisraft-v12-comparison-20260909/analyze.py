"""Audit label changes and report numbered-bug and observed-evidence scores."""
from collections import Counter
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
OLD = ROOT/'redisraft-receiver-labels-20260908'
NEW = ROOT/'redisraft-receiver-labels-v1.2-20260909'
RUN = ROOT/'redisraft-receiver-isolation-v1.2-20260909'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def rows(path):
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()]


old = {(r['run'], r['iteration']): r for r in rows(OLD/'scenarios.jsonl')}
new = {(r['run'], r['iteration']): r for r in rows(NEW/'scenarios.jsonl')}
assert old.keys() == new.keys()
changes = []
for key, row in new.items():
    before = old[key]
    assert row['files'] == before['files'], f'Raw input changed: {key}'
    if row['classification'] != before['classification'] or row['bug_ids'] != before['bug_ids']:
        changes.append(dict(run=key[0], iteration=key[1], before_class=before['classification'],
            after_class=row['classification'], before_bugs=before['bug_ids'], after_bugs=row['bug_ids']))
print('LABEL SUMMARY', json.dumps(read(NEW/'summary.json')['counts']))
print('BUG SUPPORT', json.dumps(read(NEW/'summary.json')['per_bug_scenarios']))
print('EVIDENCE LABEL SUPPORT', json.dumps(read(NEW/'summary.json')['per_failure_label_scenarios']))
print('CHANGED ROWS', len(changes))
print('CLASS TRANSITIONS', Counter((c['before_class'], c['after_class']) for c in changes))
print('CHANGED BINARY OUTCOME', sum((r['classification']=='no_recorded_failure') !=
    (old[key]['classification']=='no_recorded_failure') for key,r in new.items()))
if not (RUN/'summary.json').exists():
    raise SystemExit(0)

summary = read(RUN/'summary.json')
metrics = read(RUN/'metrics.json')
groups = read(RUN/'groups.json')
print('ISOLATION', json.dumps(summary))
selected_names = {r['name'] for r in rows(RUN/'cohort.jsonl') if not r['exclusions']}
selected = {f"run_{r['run']}/iter_{r['iteration']:05d}":r for r in new.values()
            if f"run_{r['run']}/iter_{r['iteration']:05d}" in selected_names}
assert len(selected) == summary['selected']
choices = []
for line in (RUN/'isolation.log').read_text().splitlines():
    match = re.fullmatch(r'([\d.eE+-]+) (.+) \(f_true: (\d+), f_false: (\d+), s_true: (\d+), s_false: (\d+)\)', line)
    if match:
        choices.append(dict(importance=float(match[1]), predicate=match[2],
                           **{k:int(match[i]) for i,k in enumerate(('f_true','f_false','s_true','s_false'),3)}))
assert len(choices) == len(groups) == len(metrics)
members = [m for g in groups for m in g['members']]
assert len(members) == len(set(members)) == summary['failed'] - len(summary['unassigned'])
for choice, group, score in zip(choices, groups, metrics):
    assert choice['f_true'] == len(group['members']) == score['size']
    print('PREDICATE', group['group'], score['size'], choice['predicate'])


def triple(s):
    return '/'.join('—' if s[k] is None else f'{s[k]*100:.2f}' for k in ('precision','recall','f1'))


for score in metrics:
    print('SCORE', score['group'], ' | '.join(triple(score['per_bug'][b]) for b in ('3','4','5','7','8')))
evidence_labels = sorted({label for r in selected.values() for label in r['failure_labels']})
positives = {label:{name for name,r in selected.items() if label in r['failure_labels']} for label in evidence_labels}
evidence_metrics = []
for group in groups:
    group_members = set(group['members'])
    by_label = {}
    for label, positive in positives.items():
        tp = len(group_members & positive)
        fp = len(group_members-positive)
        fn = len(positive-group_members)
        by_label[label] = dict(TP=tp,FP=fp,FN=fn,TN=len(selected)-tp-fp-fn,
            precision=tp/(tp+fp) if tp+fp else None,recall=tp/(tp+fn) if tp+fn else None,
            f1=2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else None)
    evidence_metrics.append(dict(group=group['group'], per_observed_label=by_label))
    print('COMPOSITION', group['group'], {label:s['TP'] for label,s in by_label.items() if s['TP']})
old_groups = read(ROOT/'redisraft-receiver-isolation-rerun-20260909'/'groups.json')
print('IDENTICAL GROUPS', old_groups == groups)
output = dict(label_changes=changes, summary=summary, chosen_predicates=choices,
    numbered_bug_metrics=metrics, observed_evidence_metrics=evidence_metrics,
    observed_evidence_policy='Absence means label not recorded, NOT proven absence of causal bug. These occurrence-label scores are separate from conditional numbered-bug metrics.',
    groups_identical_to_previous=old_groups==groups)
with (Path(__file__).parent/'comparison.json').open('x',encoding='utf-8') as stream:
    json.dump(output,stream,indent=2)
