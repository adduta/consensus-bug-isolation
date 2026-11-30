"""Verify the controlled ablation and generate its report from saved outputs."""
import hashlib
import itertools
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OLD = ROOT.parent/'redisraft-isolation-2026-09-06-fresh'
def load(path):
    return json.loads(path.read_text(encoding='utf-8'))
def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()
def pct(value):
    return f'{100*value:.2f}%'

new_names = load(ROOT/'data/metadata.json')['grammar']
old_names = load(OLD/'data/metadata.json')['grammar']
old_index = {name: i for i, name in enumerate(old_names)}
mapping = {i: old_index[name] for i, name in enumerate(new_names) if name in old_index}
assert len(mapping) == len(old_names) == 548
checked = 0
with (ROOT/'data/features.jsonl').open() as fresh, (OLD/'data/features.jsonl').open() as old:
    for a, b in itertools.zip_longest(fresh, old):
        assert a is not None and b is not None
        a, b = json.loads(a), json.loads(b)
        projected = {**a, 'true': sorted(mapping[i] for i in a['true'] if i in mapping),
                     'observed': sorted(mapping[i] for i in a['observed'] if i in mapping)}
        assert projected == b, a['id']
        checked += 1
assert sha(ROOT/'data/manifest.jsonl') == sha(OLD/'data/manifest.jsonl')
new = load(ROOT/'groups/summary.json')
old = load(OLD/'groups/summary.json')
control = load(ROOT/'single-control/summary.json')
assert old['variants'] == control['variants']
for variant in new['variants']:
    assert load(ROOT/f'groups/{variant}/cohort.json') == load(OLD/f'groups/{variant}/cohort.json')
    assert load(ROOT/f'single-control/{variant}/isolation-groups.json') == load(OLD/f'groups/{variant}/isolation-groups.json')
    for method in ('event_count', 'message_count'):
        assert new['variants'][variant][method] == old['variants'][variant][method]
run = load(ROOT/'run-metadata.json')
assert run['status'] == 'completed'
result = dict(feature_projection_rows_checked=checked, manifest_identical=True,
    single_control_identical=True, cohorts_identical=True, size_baselines_identical=True,
    single_predicates=len(old_names), double_predicates=len(new_names), variants={},
    source_hashes={str(p): sha(p) for p in [Path('src/analysis/redisraft_grammar.py'),
        Path('src/analysis/group_quality.py'), Path('src/analysis/fault_localization.py'),
        Path('scripts/rq2_evaluate.py'), Path('scripts/rq2_verify.py'), Path(__file__)]})
lines = ['# RedisRaft: one versus two field comparisons', '',
    f"Completed {run['completed_at']}; base commit `{run['git_commit']}`, dirty working tree. See `run-metadata.json` for exact commands and environment.", '',
    '## Controlled change', '',
    'The grammar expands from 548 to 3,212 predicates: all previous existence/single-comparison predicates plus 2,664 conjunctions of two comparisons on distinct field pairs. Both comparisons must hold on the SAME ordered event pair in the SAME node scheduler stream. Field categories, operators, ordering, threshold-one existence, cohort, labels, ranking, and matching policy are held fixed. No family labels enter grammar construction.', '',
    'This tests up to two comparisons, not the full three-comparison/count grammar. The default CLI remains one comparison; use `--max-comparisons 2` for this experiment. Comparisons on the same field pair are not combined, matching the shared full-grammar builder. No post-hoc pruning or parameter tuning was performed.', '',
    '## Results', '',
    '| Variant | One-comparison F1 | Two-comparison F1 | Change (percentage points) | Groups (one / two) | Mixed groups (one / two) |',
    '|---|---:|---:|---:|---:|---:|']
for variant, methods in new['variants'].items():
    a, b = old['variants'][variant]['isolation'], methods['isolation']
    delta = 100*(b['frequent_macro']['f1']-a['frequent_macro']['f1'])
    result['variants'][variant] = dict(one=a, two=b, macro_f1_change_percentage_points=delta)
    lines.append(f"| {variant} | {pct(a['frequent_macro']['f1'])} | {pct(b['frequent_macro']['f1'])} | {delta:+.2f} | {a['groups']} / {b['groups']} | {a['merging_groups']} / {b['merging_groups']} |")
lines += ['', 'Macro F1 weights the three frequent symptom families equally; each family is matched to its best single assigned group. These are descriptive scores on the existing dataset, not held-out generalization estimates.', '',
    '| Natural cohort family | One precision / recall / F1 | Two precision / recall / F1 | Groups touched (one / two) |',
    '|---|---:|---:|---:|']
for family in new['targets']:
    a = old['variants']['natural']['isolation']['per_label'][family]
    b = new['variants']['natural']['isolation']['per_label'][family]
    lines.append(f"| {family} | {' / '.join(pct(a[k]) for k in ('precision','recall','f1'))} | {' / '.join(pct(b[k]) for k in ('precision','recall','f1'))} | {a['fragmentation']} / {b['fragmentation']} |")
lines += ['', '## Interpretation', '',
    'The natural-cohort macro F1 decreased from 31.93% to 30.83% (1.10 percentage points). Macro precision fell from 49.36% to 42.08%, while recall rose slightly from 37.26% to 37.61%. First-index F1 fell from 45.27% to 39.45%; log-read and node-addition F1 improved modestly. Thus the larger grammar did not improve overall natural-cohort separation.', '',
    'All 39 selected predicates are conjunctions. The algorithm forms more groups (24 to 39), and every frequent family is spread across more groups: first-index 16 to 24, log-read 24 to 39, node-addition 11 to 17. This is consistent with richer predicates changing greedy selections and increasing fragmentation; it is not proof that greedy removal alone causes the score difference. Mixed-exclusive-label groups increase from 22 to 32, although their fraction decreases.', '',
    'Balanced samples give mixed results: one F1 decrease and two small increases. All remain below both size comparators. There is no consistent improvement from adding a second comparison on this benchmark. Retain this as an ablation result; investigate ranking/grouping or observable features before assuming a third comparison will help.', '',
    '## Selected predicates', '',
    '| Group (zero-based) | Assigned failures | Predicate |', '|---|---:|---|']
groups = load(ROOT/'groups/natural/isolation-groups.json')
result['selected_two_comparison_groups'] = sum(' AND ' in g['predicate'] for g in groups['groups'])
for i, group in enumerate(groups['groups']):
    lines.append(f"| {i} | {len(group['assigned'])} | `{group['predicate']}` |")
lines += ['', f"Unassigned failures: {groups['unassigned']}. Selected conjunction groups: {result['selected_two_comparison_groups']}.", '',
    '## Verification', '',
    f'All {checked:,} feature rows project exactly onto the previous one-comparison feature table, including observations, truth, outcomes, IDs and counts. Manifests and all five variant cohorts are identical. Both size baselines are unchanged. The new streaming grouping backend reproduces every prior single-comparison variant metric. These checks isolate the grammar expansion from backend and cohort changes.', '',
    '48 targeted tests passed, including differential checks against the shared predicate evaluator, independent legacy single-comparison evaluation, same-pair conjunction counterexamples, stream separation, and one-pass versus in-memory grouping. All retained raw traces passed compatibility; all group artifacts passed assignment verification.', '',
    'The initial new differential test used incorrect Assertion attribute names and failed before comparison. The test was corrected to use the existing string representation; the final tests passed. No experimental outcomes were changed by this test correction.', '',
    '| Step | Seconds | Exit code |', '|---|---:|---:|']
for step in run['steps']:
    lines.append(f"| {step['name']} | {step['elapsed_seconds']:.2f} | {step['exit_code']} |")
lines += ['', 'Times are measurements of this run, not controlled performance benchmarks. A 40-trace preflight is recorded in `smoke.json`. Feature extraction uses compact bit masks to evaluate conjunctions; evaluation streams per-execution reports to bound memory while retaining the existing ranking rules.', '',
    '## Limits', '',
    'Reference labels remain crash symptoms, not validated defects. Scheduler forwarding is not receiver processing order. Full traces may include crash consequences. Balanced seeds reuse the same campaigns and are not independent replications. Richer grammar increases the number of candidate associations; positive Increase is not a significance test. Any improvement here would need independent confirmation.', '',
    'Exact reproduction commands: `run-metadata.json`; complete scores and assignments: `groups/`; numerical tables: `tables/`; same-cohort and projection checks: `comparison.json`. To rerun, copy `run.py` into a fresh directory directly under `results/` and execute with the project Python. The single-comparison control uses the preceding frozen run.', '']
(ROOT/'comparison.json').write_text(json.dumps(result, indent=2))
(ROOT/'REPORT.md').write_text('\n'.join(lines), encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k not in ('variants', 'source_hashes')}, indent=2))
for name, values in result['variants'].items():
    print(name, values['one']['frequent_macro'], values['two']['frequent_macro'])
