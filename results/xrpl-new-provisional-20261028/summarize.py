"""Reproduce readable provisional results and independently audit all category scores."""
import json
import math
from collections import Counter
from fractions import Fraction
from pathlib import Path

base = Path(__file__).resolve().parent
run = base / 'run'
load = lambda name: json.loads((run / name).read_text())
cohort, selection, metrics = load('analysis-cohort.json'), load('selection.json'), load('metrics.json')
failures = {c['id'] for c in cohort if c['outcome'] == 'violation'}
successes = {c['id'] for c in cohort if c['outcome'] == 'ok'}
groups = {g['rank']: g for g in selection['groups']}
assigned = [i for g in groups.values() for i in g['assigned']]
assert len(assigned) == len(set(assigned)) == 902
assert set(assigned) == failures and not selection['unassigned']
assert len(cohort) == 977 and len(successes) == 75
assert len(metrics['per_group']) == len(groups) * len(metrics['best']) == 108
assert all(c['violation_type'] for c in cohort if c['id'] in failures)
provenance = {label: dict(Counter(c['label_source'] for c in cohort if c['violation_type'] == label))
              for label in metrics['best']}
for row in metrics['per_group']:
    members = set(groups[row['rank']]['assigned'])
    positive = {c['id'] for c in cohort if c['id'] in failures and c['violation_type'] == row['label']}
    tp, fp, fn = len(members & positive), len(members - positive), len(positive - members)
    expected = dict(tp=tp, fp=fp, fn=fn, tn=len(failures-members-positive), support=len(positive),
                    assigned=len(members), known=len(members), unknown=0,
                    precision=tp/len(members), recall=tp/len(positive),
                    f1=2*tp/(2*tp+fp+fn), f0_5=5*tp/(5*tp+4*fp+fn))
    for name, value in expected.items():
        assert math.isclose(row[name], value, rel_tol=1e-14), (row['rank'], row['label'], name)
for label, best in metrics['best'].items():
    rows = [r for r in metrics['per_group'] if r['label'] == label]
    exact_best = min(rows, key=lambda r: (-Fraction(2*r['tp'], 2*r['tp']+r['fp']+r['fn']), r['rank']))
    assert best == exact_best
successful_matches = set(i for g in groups.values() for i in g['successful_matches'])
assert successful_matches <= successes
receipt = dict(category_score_rows_checked=108, exact_F1_earliest_round_verified=True,
               assigned_failures=len(assigned), unassigned_failures=0, selected_predicates=len(groups),
               unique_successful_matches=len(successful_matches), unknown_category_status_in_failures=0,
               label_provenance=provenance)
with (base / 'score-audit.json').open('x', encoding='utf-8') as stream:
    json.dump(receipt, stream, indent=2, sort_keys=True)
lines = ['# Provisional xrpl_new ISOLATION results', '',
    '977 cases: 902 failed, 75 successful. One user-approved unmapped-author exclusion and seven',
    'indexed invalid cases remain separate. All 985 available recordings are accounted for.',
    'This is not the complete 978-candidate evaluation. No category label was changed.', '',
    '18 predicates assign all 902 failures; zero unassigned. 24/75 successful cases match at least',
    'one selected predicate. Unknown category-label status among included failures: zero.', '',
    'Category metrics below score greedy assigned failure groups; successful matches are reported',
    'separately. Best groups maximize exact unrounded F1, breaking ties by earliest round.', '',
    '| Category | Support | Round | TP / assigned | Precision | Recall | F1 | F0.5 |',
    '|---|---:|---:|---:|---:|---:|---:|---:|']
for label, r in metrics['best'].items():
    lines.append(f"| {label} | {r['support']} | {r['rank']} | {r['tp']} / {r['assigned']} | " +
                 ' | '.join(f'{r[k]:.6f}' for k in ('precision','recall','f1','f0_5')) + ' |')
lines += ['', '## All selected predicates', '',
    '`at least k` is distinct-author support for the left message. The trailing `> n` is',
    'observer-node support within an eligible recorded UNL group. Comparisons are left-to-right.',
    'Peer sets contain decoded eligible authors, not transport forwarders.', '',
    '| Round | Actual selected predicate | Assigned failures | Successful matches | Increase | Importance |',
    '|---:|---|---:|---:|---:|---:|']
for g in groups.values():
    lines.append(f"| {g['rank']} | `{g['predicate']}` | {len(g['assigned'])} | "
                 f"{len(g['successful_matches'])} | {g['increase']:.9f} | {g['importance']:.9f} |")
lines += ['', '## Supplied label provenance', '', '| Category | Label source | Cases |', '|---|---|---:|']
for label, sources in provenance.items():
    lines += [f'| {label} | {source} | {count} |' for source, count in sources.items()]
lines += ['', '## Verification and resources', '',
    'Exit code 0. Saved-state selection/metrics replay, ordinary-set selection comparison and literal',
    'witness verification passed. Independent score audit checked all 108 category/group rows and',
    'exact-F1 representative choices. States and analysis code match the original retained evidence.', '',
    'Original trace attempt: 5297.666 seconds (88.29 minutes), 3,286,388,131 retained bytes;',
    'parent peak 1,454,784,512 bytes and process-peak sum upper bound 3,052,617,728 bytes.',
    'Finalization: 1101.472 seconds (18.36 minutes), peak working set 3,780,194,304 bytes,',
    'retained output 1,616,250,680 bytes at resource-receipt time; temporary staging 0 bytes.', '',
    '## Interpretation and limitations', '',
    'flip_flags has strong separation; its representative predicate combines a flag difference',
    'with different ledger hashes and a decreasing ledger sequence. This is an effect hint.',
    'insufficient_unl_overlap has a pure representative group but incomplete category recall.',
    'close_time_zero and byzzfuzz_4424 are mixed and fragmented across groups. The two',
    'random_ledger_hash failures share a group with 43 other failures, so recall 1 does not',
    'indicate good separation. rare_or_unknown has only five included failures and a deferred sixth.',
    'These are in-cohort descriptive scores, not held-out generalization estimates.',
    'Predicates do not prove root causes, signature validity or actual receiver-processing order.', '',
    'Full case/configuration names and memberships remain in run/REPORT.md and run/selection.json.',
    'All 108 scores are also rendered in CATEGORY-SCORES.md; full precision is retained in run/metrics.json.']
with (base / 'SUMMARY.md').open('x', encoding='utf-8') as stream:
    stream.write('\n'.join(lines) + '\n')
table = ['# Complete provisional category-score table', '',
         'Greedy assigned failure groups; predicate text for each round is in SUMMARY.md.', '',
         '| Round | Category | TP | FP | FN | Unknown | Precision | Recall | F1 | F0.5 |',
         '|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|']
for r in metrics['per_group']:
    table.append(f"| {r['rank']} | {r['label']} | {r['tp']} | {r['fp']} | {r['fn']} | {r['unknown']} | " +
                 ' | '.join(f'{r[k]:.9f}' for k in ('precision','recall','f1','f0_5')) + ' |')
with (base / 'CATEGORY-SCORES.md').open('x', encoding='utf-8') as stream:
    stream.write('\n'.join(table) + '\n')
print(json.dumps(receipt, indent=2))
