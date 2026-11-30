"""Regenerate REPORT.md from completed comparison artifacts."""
import json
from pathlib import Path

root = Path(__file__).resolve().parent
def read(path):
    return json.loads(path.read_text(encoding='utf-8'))
def pct(value):
    return 'n/a' if value is None else f'{100*value:.2f}%'

s = read(root/'summary.json')
m = read(root/'metadata.json')
assert m['status'] == 'complete'
lines = ['# RedisRaft runs 2 and 5: scheduler isolation versus PRED baseline', '',
    f"Completed {m['finished_at']}; commit `{m['commit']}`, dirty working tree. Elapsed {m['seconds']:.2f} seconds, one descriptive execution per method/cohort.", '',
    '## Scope and method', '',
    f"Only `run_2` and `run_5` were selected: {s['selected']:,} audit-eligible episodes, {s['matched']:,} matched episodes, {s['missing_pred']:,} eligible episodes without recognized PRED observations. `selection.json`, `manifest.jsonl`, and `missing-pred.json` preserve selection and missingness. Runs 0 and 1 were not evaluated or read from raw archives.", '',
    f"Scheduler isolation uses the existing {s['scheduler_predicates']:,}-predicate grammar with up to two comparisons on the same ordered event pair. Saved observations are filtered to the selected cohort; grouping is recomputed from scratch. PRED uses {s['pred_conditions']:,} matching manifest conditions and {s['pred_features']:,} site/value occurrence features, freshly parsed from original logs. Both observed values (0 and 1) are separate features; absent site/value occurrences are false across the manifest, matching the existing RedisRaft baseline adapter. This is an occurrence baseline, without PBFT-specific replica-count thresholds.", '',
    'Both methods use the same native importance/increase ranking, iterative failure removal, lexical ties, outcomes, and cohorts. Scheduler unobserved predicates retain their existing unobserved semantics. Reference symptom labels enter only post-hoc evaluation. Each family matches its best single group by F1 (many-to-one allowed); these are descriptive grouping scores, not held-out classification scores.', '',
    'Pooled grouping and each campaign-specific grouping are independently fitted. Macro metrics below use the same pooled support-at-least-200 family set: '+', '.join(f'`{x}`' for x in s['frequent_targets'])+'. All-family metrics and every group membership remain in the JSON files.', '',
    '## Comparison', '',
    '| Cohort | Method | Episodes | Failures | Groups | Unassigned | Macro precision | Macro recall | Macro F1 | Mixed groups |',
    '|---|---|---:|---:|---:|---:|---:|---:|---:|---:|']
for variant, methods in s['variants'].items():
    for method, result in methods.items():
        score = result['frequent_macro']
        lines.append(f"| {variant} | {method} | {result['n']:,} | {result['failures']:,} | {result['groups']} | {result['unassigned']} | {pct(score['precision'])} | {pct(score['recall'])} | {pct(score['f1'])} | {result['merging_groups']} |")
lines += ['', '## Pooled family results', '',
    '| Family | Support | Scheduler precision / recall / F1 | PRED precision / recall / F1 | Groups touched (scheduler / PRED) |',
    '|---|---:|---:|---:|---:|']
a,b = s['variants']['pooled']['scheduler'], s['variants']['pooled']['pred']
for label, x in a['per_label'].items():
    y = b['per_label'][label]
    scores = lambda v: ' / '.join(pct(v[k]) for k in ('precision','recall','f1'))
    lines.append(f"| {label} | {x['support']} | {scores(x)} | {scores(y)} | {x['fragmentation']} / {y['fragmentation']} |")
delta = 100*(b['frequent_macro']['f1']-a['frequent_macro']['f1'])
lines += ['', f"Pooled frequent-family macro F1: scheduler {pct(a['frequent_macro']['f1'])}, PRED {pct(b['frequent_macro']['f1'])}; PRED minus scheduler = {delta:+.2f} percentage points.", '',
    f"Across all supported symptom families, macro F1 is scheduler {pct(a['macro']['f1'])} versus PRED {pct(b['macro']['f1'])}. Rare-family estimates have small support; all supports are shown above.", '',
    '## Pooled PRED selections', '', '| Group | Assigned failures | Selected occurrence |', '|---:|---:|---|']
groups = read(root/'pooled/pred/isolation-groups.json')
for i,g in enumerate(groups['groups']):
    lines.append(f"| {i} | {len(g['assigned'])} | `{g['predicate']}` |")
largest = max(groups['groups'], key=lambda g: len(g['assigned']))
matches = {label: b['per_label'][label]['matched_group'] for label in s['frequent_targets']}
lines += ['', f"The largest PRED group contains {len(largest['assigned']):,}/{groups['failures']:,} failures ({pct(len(largest['assigned'])/groups['failures'])}). Frequent-family best-group matches are `{matches}`. Thus the higher frequent-family F1 does not establish better symptom separation: the many-to-one matching rule can reward a single broad group for recovering almost every member of both families. Inspect precision and merging alongside F1. Scheduler groups are more fragmented; low fragmentation in a baseline that merges different families is not sufficient evidence of good isolation.", '']
lines += ['', '## Verification and reproduction', '',
    '43 targeted tests passed (protocol, scheduler grammar, grouping, campaign selection and artifact coverage). A 20-episode smoke run passed before the full run. Six selected raw traces independently reproduced every saved scheduler truth/observation bit. All selected raw log hashes and both archive hashes matched the frozen manifest; PRED manifests matched exactly; no unknown PRED sites were accepted. Every failure is assigned exactly once or explicitly unassigned. Cohort IDs and size-comparator groups match between methods in all three variants.', '',
    'The first smoke attempt stopped before evaluation because the evidence-module hash differed from the feature-extraction metadata. This failed attempt is preserved in `../redisraft-runs-2-5-pred-smoke-2026-09-06/`. The runner now requires unchanged scheduler-generating sources, records the evidence-module difference, retains the frozen hashed audit labels, and independently checks raw scheduler observations. Labels were not regenerated. Successful smoke artifacts are in `../redisraft-runs-2-5-pred-smoke-v2-2026-09-06/`.', '',
    'Run from the repository root, choosing a fresh output directory:', '', '```powershell',
    '.venv/Scripts/python -m pytest tests/test_redisraft_protocol.py tests/test_redisraft_grammar.py tests/test_group_quality.py tests/test_compare_redisraft_pred.py -q',
    '.venv/Scripts/python -m scripts.compare_redisraft_pred --out results/redisraft-runs-2-5-pred-rerun',
    '```', '',
    'Inputs default to the frozen two-comparison feature directory, audited manifest directory, and existing RedisRaft archives. `metadata.json` records exact invocation, platform, source/input hashes, timing and status; `dependencies.txt` records installed versions. `report.py` regenerates this report from completed JSON artifacts.', '',
    '## Limits', '',
    'Labels describe observed crash symptoms, not verified distinct root causes. No-observed-failure episodes are contrasts, not proof of correctness. PRED includes INFO, diagnostics, shutdown and test-network code, and may capture failure consequences. There is no verified common clock for removing all post-failure observations. These existing adaptive fuzzing episodes are not independent campaigns; no confidence intervals, causal claims, or generalization claims follow from this comparison. The scheduler grammar is the established reduced two-comparison grammar, not exhaustive predicate mining. No new live RedisRaft or fuzzing run was launched.', '']
(root/'REPORT.md').write_text('\n'.join(lines), encoding='utf-8')
print(root/'REPORT.md')
