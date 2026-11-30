"""Render all selected predicates and per-bug confusion counts after isolation."""
import json
from pathlib import Path
import re

root = Path(__file__).resolve().parent
out = root/'isolation'
summary = json.loads((out/'summary.json').read_text())
metrics = json.loads((out/'metrics.json').read_text())
selections = [line for line in (out/'isolation.log').read_text().splitlines()
              if re.match(r'^[-+0-9.e]+ "Predicate', line)]
assert len(selections) == len(metrics)
lines = ['# New RedisRaft campaign: receiver ISOLATION', '',
         'Source: redisraft/full-25000-20260910. One in-sample run; unchanged algorithm.',
         'Collection exclusions: 111 receiver errors and 355 startup cases; raw files retained.',
         '', '```json', json.dumps(summary, indent=2), '```', '',
         'Scores are conditional on known bug status. Unknown does not mean negative.',
         'These are group-level scores, not an overall algorithm F1.', '']
for m, predicate in zip(metrics, selections):
    lines.extend([f"## Group {m['group']} ({m['size']} members)", '',
                  f'`{predicate}`', '',
                  '| Bug | TP | FP | FN | TN | Unknown in group | Precision | Recall | F1 |',
                  '|---|---:|---:|---:|---:|---:|---:|---:|---:|'])
    for bug in sorted(m['per_bug'], key=int):
        s = m['per_bug'][bug]
        if not s['support']:
            continue
        scores = ['N/A' if s[k] is None else f'{100*s[k]:.4f}%'
                  for k in ('precision', 'recall', 'f1')]
        lines.append('| ' + ' | '.join(map(str, [bug, s['TP'], s['FP'], s['FN'],
            s['TN'], s['unknown_in_group'], *scores])) + ' |')
    lines.append('')
with (root/'REPORT.md').open('x', encoding='utf-8') as stream:
    stream.write('\n'.join(lines))
print(json.dumps(summary, indent=2))
for bug in sorted(summary['per_bug_support'], key=int):
    best = max(metrics, key=lambda m: m['per_bug'][bug]['f1'] or 0)
    print('Descriptive highest-F1 group', bug, best['group'],
          json.dumps(best['per_bug'][bug]))
