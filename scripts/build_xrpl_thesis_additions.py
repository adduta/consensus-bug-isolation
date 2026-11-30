"""Generate XRPL thesis insertion text/tables from retained, verified results.

Run from the repository root. This does not rerun ISOLATION or edit raw inputs.
Only generated files in docs/thesis/xrpl-20261109 are replaced.
"""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/thesis/xrpl-20261109'
RUN = ROOT / 'results/xrpl-new-context-ablation-20261030/run'
FIELDS = ['precision', 'recall', 'f1', 'f0_5']
NAMES = {
    'byzzfuzz_4424': 'byzzfuzz_4424',
    'close_time_zero': 'close_time_zero',
    'flip_flags': 'flip_flags',
    'insufficient_unl_overlap': 'insufficient_unl_overlap',
    'random_ledger_hash': 'random_ledger_hash',
    'rare_or_unknown': 'rare_or_unknown',
}
sources = {}


def read(name):
    path = RUN / name
    raw = path.read_bytes()
    sources[str(path.relative_to(ROOT))] = sha256(raw).hexdigest()
    return json.loads(raw)


def esc(value):
    return ''.join({'\\': r'\textbackslash{}', '_': r'\_\allowbreak{}',
                    '%': r'\%', '&': r'\&', '#': r'\#',
                    '{': r'\{', '}': r'\}'}.get(c, c) for c in str(value))


def pct(value):
    return f'{100 * value:.2f}'


def predicate_tex(value):
    match = re.fullmatch(r'"Predicate\(at least (\d+) (\w+) -> (\w+) where (.*)\)" > (\d+)', value)
    assert match, value
    authors, left, right, comparisons, threshold = match.groups()
    ops = {'eq': '=', 'ne': r'\ne', 'gt': '>', 'lt': '<',
           'issubset': r'\subseteq', 'issuperset': r'\supseteq', 'isdisjoint': r'\perp'}
    lines = [r'\textbf{at least ' + authors + ' ' + left + r'$\rightarrow$' + right + '}']
    for part in comparisons.split(', '):
        a, op, b = part.split()
        lines.append('$' + r'\mathrm{' + esc(a) + r'}_L ' + ops[op] + r' \mathrm{' + esc(b) + '}_R$')
    lines.append(r'observers $>' + threshold + '$')
    return r'\par '.join(lines)


def md_table(headers, rows):
    return '\n'.join(['| ' + ' | '.join(headers) + ' |',
                      '| ' + ' | '.join(['---'] * len(headers)) + ' |'] +
                     ['| ' + ' | '.join(map(str, row)) + ' |' for row in rows]) + '\n'


def table(name, caption, headers, rows, spec, raw_cols=()):
    md = '### ' + caption + '\n\n' + md_table(headers, rows)
    tex = [r'\begin{table*}[t]', r'\centering\small', r'\setlength{\tabcolsep}{4pt}',
           r'\caption{' + esc(caption) + '}', r'\label{tab:xrpl-' + name + '}',
           r'\begin{tabular}{' + spec + '}', r'\toprule',
           ' & '.join(esc(x) for x in headers) + r' \\', r'\midrule']
    for row in rows:
        tex.append(' & '.join(predicate_tex(x) if i in raw_cols and x else esc(x)
                              for i, x in enumerate(row)) + r' \\')
    tex += [r'\bottomrule', r'\end{tabular}', r'\end{table*}', '']
    (OUT / (name + '.tex')).write_text('\n'.join(tex), encoding='utf-8')
    (OUT / (name + '.md')).write_text(md, encoding='utf-8')
    return md


def validate(selection, metrics, cohort):
    groups = selection['groups']
    assigned = [case for group in groups for case in group['assigned']]
    assert len(assigned) == len(set(assigned)) == 902
    assert not selection['unassigned']
    assert all(cohort[c]['outcome'] == 'violation' for c in assigned)
    labels = {c: cohort[c]['violation_type'] for c in assigned}
    support = Counter(labels.values())
    assert sum(support.values()) == 902
    for row in metrics['per_group']:
        group = groups[row['rank'] - 1]
        tp = sum(labels[c] == row['label'] for c in group['assigned'])
        n, total = len(group['assigned']), support[row['label']]
        assert (row['tp'], row['assigned'], row['support'], row['unknown']) == (tp, n, total, 0)
        computed = [Fraction(tp, n), Fraction(tp, total),
                    Fraction(2 * tp, n + total), Fraction(5 * tp, 4 * n + total)]
        assert all(abs(row[k] - float(v)) < 1e-12 for k, v in zip(FIELDS, computed))
    for label, best in metrics['best'].items():
        rows = [r for r in metrics['per_group'] if r['label'] == label]
        expected = max(rows, key=lambda r: (Fraction(2 * r['tp'], r['assigned'] + r['support']), -r['rank']))
        assert best == expected
    return labels


def arm_tables(prefix, selection, metrics):
    groups = selection['groups']
    best = []
    for group in groups:
        rows = [r for r in metrics['per_group'] if r['rank'] == group['rank']]
        maximum = max(Fraction(2 * r['tp'], r['assigned'] + r['support']) for r in rows)
        ties = [r for r in rows if Fraction(2 * r['tp'], r['assigned'] + r['support']) == maximum]
        best.append(ties)
    score_rows = [[f'{prefix}{g["rank"]}', len(g['assigned']), len(g['all_failure_hits']),
                   len(g['successful_matches']), g['failure_false'], g['successful_false'],
                   f'{g["increase"]:.9f}', f'{g["importance"]:.9f}'] for g in groups]
    chunks = []
    chunks.append(table(prefix + '-selection', prefix + ' selection-time counts and ranking scores',
                        ['ID', 'Assigned', 'All F', 'S', 'FF', 'SF', 'Increase', 'Importance'], score_rows,
                        'lrrrrrrr'))
    best_rows = [[f'{prefix}{g["rank"]}', g['predicate'], len(g['assigned']),
                  ', '.join(NAMES[r['label']] for r in ties)] + [pct(ties[0][k]) for k in FIELDS]
                 for g, ties in zip(groups, best)]
    if prefix == 'X-I':
        table('main-first-five', 'XRPL ISOLATION: best labels for the first five selected predicates (percent)',
              ['ID', 'Predicate', 'Assigned', 'Best label', 'Prec.', 'Recall', 'F1', 'F0.5'],
              best_rows[:5], r'lp{.36\textwidth}rp{.20\textwidth}rrrr', (1,))
    for start in range(0, len(groups), 4):
        part = groups[start:start+4]
        rows = best_rows[start:start+4]
        chunks.append(table(f'{prefix}-best-{start+1}', f'{prefix} best labels ({start+1}-{start+len(part)}), percent',
                            ['ID', 'Predicate', 'Assigned', 'Best label', 'Prec.', 'Recall', 'F1', 'F0.5'],
                            rows, r'lp{.36\textwidth}rp{.20\textwidth}rrrr', (1,)))
        detail = []
        for g in part:
            for i, row in enumerate(r for r in metrics['per_group'] if r['rank'] == g['rank']):
                detail.append([f'{prefix}{g["rank"]}' if i == 0 else '',
                               g['predicate'] if i == 0 else '',
                               len(g['assigned']) if i == 0 else '', NAMES[row['label']], row['tp']] +
                              [pct(row[k]) for k in FIELDS])
        chunks.append(table(f'{prefix}-full-{start+1}', f'{prefix} complete category scores ({start+1}-{start+len(part)}), percent',
                            ['ID', 'Predicate', 'Assigned', 'Category', 'TP', 'Prec.', 'Recall', 'F1', 'F0.5'],
                            detail, r'lp{.34\textwidth}rp{.20\textwidth}rrrrr', (1,)))
    return '\n'.join(chunks)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    selection, metrics = read('selection.json'), read('metrics.json')
    baseline, baseline_metrics = read('baseline-selection.json'), read('baseline-metrics.json')
    verification = read('verification.json')
    assert verification['cases'] == 977 and all(v is True for k, v in verification.items() if k != 'cases')
    accounting = read('cohort-accounting.json')
    assert accounting['available'] == 985 and accounting['evaluated'] == 977
    catalog = read('catalog.json')
    assert len(catalog['base_predicates']) == 3136
    assert len(catalog['predictors']) == 21952
    cohort = {r['id']: r for r in read('analysis-cohort.json')}
    labels = validate(selection, metrics, cohort)
    assert labels == validate(baseline, baseline_metrics, cohort)
    assert len(selection['groups']) == 13 and len(baseline['groups']) == 18
    assert len({c for g in selection['groups'] for c in g['successful_matches']}) == 27
    assert len({c for g in baseline['groups'] for c in g['successful_matches']}) == 24
    for arm in (selection, baseline):
        assert all(cohort[c]['outcome'] == 'ok' for g in arm['groups'] for c in g['successful_matches'])
    prose_path = OUT / 'prose.json'
    prose = json.loads(prose_path.read_text(encoding='utf-8'))
    sources[str(prose_path.relative_to(ROOT))] = sha256(prose_path.read_bytes()).hexdigest()
    draft = ['# XRPL additions to the thesis\n',
             'Draft based on the supplied 33-page PDF, reviewed 2026-11-09. '
             'Main results use any_observer_v1. X-I identifies main selections; X-S identifies stricter ablation selections. '
             'Placement and integration edits are in README.md.\n']
    for name, section in prose.items():
        text = '\n\n'.join(section['paragraphs'])
        (OUT / (name + '.tex')).write_text(r'\subsection{' + esc(section['heading']) + '}\n\n' +
                                         '\n\n'.join(esc(p) for p in section['paragraphs']) + '\n', encoding='utf-8')
        draft += ['## ' + section['heading'], text, '']
        if name == 'dataset':
            rows = [[NAMES[label], row['support']] for label, row in metrics['best'].items()]
            draft.append(table('categories', 'XRPL supplied categories in the included cohort', ['Category', 'Support'], rows, 'lr'))
        if name == 'results':
            rows = [[NAMES[label], r['support'], f'X-I{r["rank"]}', f'{r["tp"]}/{r["assigned"]}'] +
                    [pct(r[k]) for k in FIELDS] for label, r in metrics['best'].items()]
            draft.append(table('category-best', 'XRPL ISOLATION: best groups by exact F1 (scores in percent)',
                               ['Category', 'Support', 'Group', 'TP/Assigned', 'Prec.', 'Recall', 'F1', 'F0.5'],
                               rows, r'p{.30\textwidth}rlrrrrr'))
        if name == 'rq4':
            rows = []
            for label, r in metrics['best'].items():
                for policy, prefix, row in [('Any observer', 'X-I', r), ('Threshold observers', 'X-S', baseline_metrics['best'][label])]:
                    rows.append([NAMES[label], policy, prefix + str(row['rank'])] + [pct(row[k]) for k in FIELDS])
            draft.append(table('context-comparison', 'XRPL observation-context ablation: category-best groups (percent)',
                               ['Category', 'Policy', 'Group', 'Prec.', 'Recall', 'F1', 'F0.5'], rows,
                               r'p{.30\textwidth}l l rrrr'))
    main_appendix = arm_tables('X-I', selection, metrics)
    strict_appendix = arm_tables('X-S', baseline, baseline_metrics)
    provenance = Counter((labels[c], cohort[c]['label_source']) for c in labels)
    provenance_md = table('label-provenance', 'XRPL included failure-label provenance',
                          ['Category', 'Supplied label_source', 'Count'],
                          [[label, source, n] for (label, source), n in sorted(provenance.items())],
                          r'p{.30\textwidth}p{.50\textwidth}r')
    appendix_intro = ('These tables report every selected predicate and every category score, including zero scores. '
                      'L and R denote earlier and later interceptor observations for the same destination and iteration. '
                      'The peers field contains distinct eligible decoded authors, not transport forwarders. '
                      'The inner threshold counts authors supporting the earlier body; observers > t requires at least t+1 '
                      'nodes within one eligible group. Assigned counts newly grouped failures; All F counts all failure matches; '
                      'S counts successful matches; FF and SF are observed-false counts at selection. '
                      'Successful matches can overlap across rows. Increase and Importance are selection-time scores, '
                      'after earlier failure assignments have been removed. All category statuses are known. '
                      'Precision, recall, F1 and F0.5 are percentages. Category precision is not standalone failure-detector precision.')
    for name, prefix, content in [('appendix-main', 'X-I', main_appendix), ('appendix-strict', 'X-S', strict_appendix)]:
        (OUT / (name + '.md')).write_text('# Complete ' + prefix + ' results\n\n' + appendix_intro + '\n\n' + content, encoding='utf-8')
        files = [prefix + '-selection']
        for start in range(0, 13 if prefix == 'X-I' else 18, 4):
            files += [f'{prefix}-best-{start+1}', f'{prefix}-full-{start+1}']
        tex = r'\section{Complete XRPL ' + ('Main' if prefix == 'X-I' else 'Observation-Context Ablation') + ' Results}\n\n'
        tex += esc(appendix_intro) + '\n\n'
        tex += '\n'.join(r'\input{xrpl/' + x + '}' for x in files)
        if prefix == 'X-I':
            tex += '\n' + r'\input{xrpl/label-provenance}'
        (OUT / (name + '.tex')).write_text(tex + '\n', encoding='utf-8')
    draft += ['## First five selected predicates', (OUT / 'main-first-five.md').read_text(),
              '## Supplied category provenance', provenance_md,
              'Complete tables are in appendix-main.md (13 groups, 78 score rows) and appendix-strict.md (18 groups, 108 score rows).']
    (OUT / 'DRAFT.md').write_text('\n\n'.join(draft), encoding='utf-8')
    # A single Markdown deliverable with placement notes outside thesis prose.
    document = ['# XRPL additions to the thesis',
                '> Insertion draft, 9 November 2026. Placement notes identify where each passage belongs. '
                'Main results use any_observer_v1 on the provisional 977-case cohort. '
                'The threshold-observer results belong to RQ4 only. '
                'All scores in tables are percentages unless identified as Increase or Importance.',
                '## Integration edits to the surrounding text',
                '### Introduction',
                'We additionally evaluate supplied XRP Ledger recordings using network-message predicates over Proposal and Validation messages. '
                'This case study contributes to protocol adaptation, category grouping, and the observation-context ablation. '
                'The PRED comparison and the local-event evaluation remain restricted to PBFT and RedisRaft.',
                '### RQ2 wording',
                '> Suggested replacement to accommodate XRPL without implying an unavailable PRED comparison.',
                '**RQ2. How effectively does ISOLATION group recorded failure categories across protocols?** '
                'How precisely and completely do selected groups capture the evaluated categories, and how does ISOLATION compare with PRED for PBFT and RedisRaft?',
                '### Dataset-section opening',
                'The evaluation uses execution traces from PBFT, RedisRaft, and XRPL. Each retained dataset contains executions with and without recorded failures, '
                'allowing ISOLATION to compare patterns across these outcomes. For PBFT and RedisRaft, ISOLATION and PRED use the same retained executions. '
                'XRPL is evaluated using ISOLATION alone. The datasets differ in how executions were generated, which events were recorded, and how evaluation labels were obtained.',
                '### Evaluation and result-section scope',
                'PBFT and RedisRaft retain overlapping effect and diagnostic labels. XRPL retains the supplied categories, which partition its included failures. '
                'All category labels are used only after predicate selection. The same group-evaluation measures apply to all three datasets. '
                'The comparison with PRED is restricted to PBFT and RedisRaft.',
                '### Local-event evaluation scope',
                'XRPL is excluded from the local-event comparison because the evaluated adapter uses only network messages and does not include local ledger events. '
                'Its network-only results do not establish whether adding such observations would improve isolation.']
    placement = {'dataset': 'After Section 4.2, RedisRaft Executions.',
                 'methodology': 'Within the protocol-instantiation methodology, Section 5.1.',
                 'rq1': 'After the RedisRaft subsection in Section 6.1.',
                 'results': 'After the RedisRaft results in Section 6.2. This is the ISOLATION-only XRPL evaluation.',
                 'rq4': 'The first paragraph defines the RQ4 method; the remaining paragraphs and comparison table report its XRPL results.',
                 'limitations': 'Within Section 7, Discussion and threats to validity.'}
    tables = {'dataset': ['categories'], 'results': ['main-first-five', 'category-best'], 'rq4': ['context-comparison']}
    for name, section in prose.items():
        document += ['## ' + section['heading'], '> Placement: ' + placement[name], '\n\n'.join(section['paragraphs'])]
        for stem in tables.get(name, []):
            document.append((OUT / (stem + '.md')).read_text(encoding='utf-8'))
    document += ['## Appendix: complete XRPL main results', appendix_intro,
                 main_appendix, provenance_md,
                 '## Appendix: complete XRPL observation-context ablation results',
                 'X-S identifies the independently selected threshold-observer arm. '
                 'X-I identifies the any-observer main arm reported above. '
                 'The same numerical rank across arms does not imply the same predicate or membership.',
                 appendix_intro, strict_appendix,
                 '## Source reference for the methodology',
                 '[X1] Upstream consensus-bug-isolation implementation, commit '
                 '`00544b714cc6f52eef6444604978c65002a30bdc`, '
                 '[scripts/main.py, lines 232–241](https://github.com/levinwinter/consensus-bug-isolation/blob/00544b714cc6f52eef6444604978c65002a30bdc/scripts/main.py#L232-L241). '
                 'The code filters consensus_hash predicates before selection and comments that they tend to produce less useful fault-localization results. '
                 'This qualitative comment is not a quantitative ablation result. Replace [X1] with the corresponding bibliography citation when integrating the text.',
                 '## Editorial verification note — not thesis prose',
                 'Tables were regenerated from `results/xrpl-new-context-ablation-20261030/run/` and independently checked against saved memberships. '
                 'This includes all 78 main-arm and 108 stricter-arm category/group rows, category supports, successful-match unions, '
                 'and representative selection using unrounded F1. No new experiment was run. '
                 'The stricter result is not substituted for the main result. Final section numbers, table references and typesetting remain to be integrated into the thesis source.']
    output_dir = ROOT / 'output/thesis'
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / 'xrpl-thesis-additions.md').write_text('\n\n'.join(document) + '\n', encoding='utf-8')
    receipt = {'main_groups': 13, 'main_metric_rows_independently_verified': 78,
               'strict_groups': 18, 'strict_metric_rows_independently_verified': 108,
               'case_memberships_and_category_supports_checked': True,
               'exact_fraction_category_representatives_checked': True,
               'main_unique_success_matches': 27, 'strict_unique_success_matches': 24,
               'source_sha256': sources, 'latex_compiled': False}
    receipt['generator_sha256'] = sha256(Path(__file__).read_bytes()).hexdigest()
    (OUT / 'verification.json').write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: v for k, v in receipt.items() if k != 'source_sha256'}, indent=2))


if __name__ == '__main__':
    main()
