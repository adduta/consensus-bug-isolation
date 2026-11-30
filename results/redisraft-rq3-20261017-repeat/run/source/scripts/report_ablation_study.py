#!/usr/bin/env python3
"""Build per-label tables and optional SVG charts from completed ablation outputs.

No predicates, labels, or executions are generated. ReportLab is optional and
used only with --figures; the analysis environment needs no new dependency.
"""
import argparse
import csv
from fractions import Fraction
import hashlib
import json
from itertools import combinations
from pathlib import Path
import sys


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def write_csv(path, rows, fields):
    with path.open('w', newline='', encoding='utf-8') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction='ignore')
        writer.writeheader()
        writer.writerows(rows)


def fmt(value, signed=False):
    if value is None:
        return 'N/A'
    return format(100 * value, '+.2f' if signed else '.2f')


def label_codes(config):
    if config['protocol'] == 'pbft':
        return dict(zip(config['labels'], ['OC', 'SB', 'TV', 'AV', 'UF']))
    return {label: f'L{i:02d}' for i, label in enumerate(config['labels'], 1)}


def validate(result, cohort, labels):
    """Independently reconstruct label denominators and exact best-group scores."""
    failed = {row['id']: row for row in cohort if not row['successful']}
    assigned, lookup = set(), {}
    for group in result['selection']['groups']:
        members = set(group['assigned'])
        if len(members) != len(group['assigned']) or not members <= failed.keys() or members & assigned:
            raise ValueError('Invalid assigned group partition')
        if not members <= set(group['all_failure_hits']) <= failed.keys():
            raise ValueError('Invalid full-corpus failure matches')
        if group['failure_true'] != len(members):
            raise ValueError('Assigned count mismatch')
        assigned |= members
        for label in labels:
            positives = {name for name, row in failed.items() if label in row['labels']}
            known = {name for name, row in failed.items() if label in row['known_labels']}
            tp, support, denominator = len(members & positives), len(positives), len(members & known)
            fp, fn = denominator - tp, support - tp
            score = dict(tp=tp, fp=fp, fn=fn, support=support, assigned=len(members),
                         known=denominator, unknown=len(members)-denominator,
                         precision=tp/denominator if support and denominator else None,
                         recall=tp/support if support else None,
                         f1=2*tp/(2*tp+fp+fn) if support and denominator else None,
                         f0_5=5*tp/(5*tp+4*fp+fn) if support and denominator else None)
            lookup[group['rank'], label] = score
            # Older PBFT artifacts predate explicit TN export; keep them readable.
            if any('tn' in r for r in result['scores']['per_group']):
                score['tn'] = len(known - members - positives)
    unassigned = result['selection']['unassigned']
    if len(unassigned) != len(set(unassigned)) or assigned & set(unassigned) or assigned | set(unassigned) != failed.keys():
        raise ValueError('Missing or duplicated failure assignments')
    for row in result['scores']['per_group']:
        expected = lookup[row['rank'], row['label']]
        for key, value in expected.items():
            actual = row[key]
            if (actual is None) != (value is None) or (value is not None and abs(actual-value) > 1e-12):
                raise ValueError(f'Metric mismatch: {row["rank"]}/{row["label"]}/{key}')
    score_keys = {(row['rank'],row['label']) for row in result['scores']['per_group']}
    if len(result['scores']['per_group']) != len(lookup) or score_keys != lookup.keys():
        raise ValueError('Incomplete score table')
    for label in labels:
        choices = [(Fraction(2*s['tp'], 2*s['tp']+s['fp']+s['fn']), -rank)
                   for (rank, name), s in lookup.items() if name == label and s['f1'] is not None]
        if choices:
            rank = -max(choices)[1]
            if result['scores']['best'][label]['rank'] != rank:
                raise ValueError('Representative group does not attain exact best F1 with earliest tie')
            for key, value in lookup[rank,label].items():
                actual = result['scores']['best'][label][key]
                if (actual is None) != (value is None) or (value is not None and abs(actual-value) > 1e-12):
                    raise ValueError('Representative group metrics differ from its actual scores')


def plot_scores(out, config, summary, results):
    from reportlab import Version
    from reportlab.graphics.charts.barcharts import HorizontalBarChart
    from reportlab.graphics.shapes import Drawing, Rect, String
    from reportlab.graphics import renderSVG
    from reportlab.lib.colors import HexColor, white

    labels = [label for label in config['labels'] if summary['label_support'][label]]
    views = list(results)
    codes = {label: code for label, code in zip(config['labels'], ['OC','SB','TV','AV','UF'])}
    if any(results[view]['scores']['best'][label][metric] is None
           for view in views for label in labels for metric in ('f1','f0_5')):
        raise ValueError('Undefined supported-label scores require explicit plotting treatment')
    drawing = Drawing(760, 330)
    drawing.add(Rect(0,0,760,330,fillColor=white,strokeColor=None))
    drawing.add(String(380, 313, 'PBFT: effect of ReplicaCommit eligibility',
                       fontName='Helvetica-Bold', fontSize=14, textAnchor='middle'))
    colors = [HexColor('#356897'), HexColor('#b44959')]
    for panel, (metric, title) in enumerate([('f1','F1'), ('f0_5','F0.5')]):
        chart = HorizontalBarChart()
        chart.x, chart.y, chart.width, chart.height = 62+panel*375, 118, 285, 155
        chart.data = [[100*results[view]['scores']['best'][label][metric] for label in labels]
                      for view in views]
        chart.categoryAxis.categoryNames = [f'{codes[label]} (n={summary["label_support"][label]})'
                                            for label in labels]
        chart.categoryAxis.labels.fontSize = 9
        chart.valueAxis.valueMin, chart.valueAxis.valueMax, chart.valueAxis.valueStep = 0,100,20
        chart.valueAxis.labels.fontSize = 9
        chart.barSpacing, chart.groupSpacing = 3,12
        for i in range(len(views)):
            chart.bars[i].fillColor = colors[i]
            chart.bars[i].strokeColor = None
        drawing.add(chart)
        drawing.add(String(205+panel*375, 285, title+' (%)', fontSize=11, textAnchor='middle'))
    drawing.add(String(60, 91, 'P-N: network only', fillColor=colors[0], fontSize=10))
    drawing.add(String(290, 91, 'P-NC: network + ReplicaCommit', fillColor=colors[1], fontSize=10))
    drawing.add(String(60, 69, 'Same group chosen by highest F1 in both panels; exact ties use earliest selection.', fontSize=9))
    drawing.add(String(60, 51, 'OC: Operation Corruption   SB: Split Brain   TV: Timeout after View Change', fontSize=9))
    drawing.add(String(60, 35, 'AV: Agreement Violation in Later View. UF has zero support and is unscored.', fontSize=9))
    renderSVG.drawToFile(drawing, str(out/'scores.svg'))
    return dict(engine='reportlab.graphics.charts.HorizontalBarChart', version=Version)


def report(run, output_name='report', figures=False):
    metadata, config, summary, cohort = (read(run/name) for name in
        ('metadata.json','config.json','summary.json','cohort.json'))
    if metadata['status'] != 'complete':
        raise ValueError('Refusing to present an incomplete run as completed results')
    if Path(output_name).name != output_name or output_name in ('.','..'):
        raise ValueError('--output-name must be one directory name')
    out = run/output_name
    out.mkdir(exist_ok=False)
    results = {view['name']: read(run/f'{view["name"]}.json') for view in config['views']}
    for result in results.values():
        validate(result, cohort, config['labels'])
    best_rows, all_rows, catalog, configuration = [], [], [], []
    for view, result in results.items():
        best_rows += [dict(view=view, **row) for row in result['scores']['best'].values()]
        all_rows += [dict(view=view, **row) for row in result['scores']['per_group']]
        for group in result['selection']['groups']:
            catalog.append(dict(view=view, **{key:value for key,value in group.items()
                if key not in ('assigned','all_failure_hits')},
                assigned=len(group['assigned']), all_failure_hits=len(group['all_failure_hits'])))
        configuration.append(dict(view=view, events=', '.join(result['eligible_events']),
                                  max_comparisons=config['max_comparisons'],
                                  **summary['configurations'][view]))
    metric_fields = ['view','label','support','rank','predicate','assigned','tp','fp','fn','tn','known','unknown',
                     'precision','recall','f1','f0_5']
    write_csv(out/'best-groups.csv', best_rows, metric_fields)
    write_csv(out/'all-group-label-scores.csv', all_rows, metric_fields)
    write_csv(out/'configurations.csv', configuration,
              ['view','events','max_comparisons','base_predicates','candidate_variants','groups','assigned','unassigned'])
    write_csv(out/'predicate-catalogue.csv', catalog,
              ['view','rank','predicate','left','right','family','tolerance','assigned','all_failure_hits',
               'successful_true','failure_false','successful_false','increase','importance'])
    views = list(results)
    deltas = []
    for left, right in combinations(views, 2):
        for label in config['labels']:
            first, last = (results[view]['scores']['best'][label] for view in (left, right))
            deltas.append(dict(label=label, support=first['support'], comparison=f'{right} minus {left}',
                **{metric+'_pp': 100*(last[metric]-first[metric])
                   if last[metric] is not None and first[metric] is not None else None
                   for metric in ('precision','recall','f1','f0_5')}))
    write_csv(out/'deltas.csv', deltas,
              ['label','support','comparison','precision_pp','recall_pp','f1_pp','f0_5_pp'])
    title = 'PBFT' if config['protocol'] == 'pbft' else 'RedisRaft'
    lines = [f'# {title} RQ3: event eligibility ablation', '',
             '**Smoke cohort only. Do not use as the full thesis evaluation.**' if metadata['smoke']
             else f'Completed full existing {title} cohort; no new simulations or labels.', '',
             f"Runs: {summary['runs']}; failures: {summary['failures']}; successes: {summary['successes']}.", '',
             metadata.get('representation', 'Only candidate endpoint eligibility changes. Both views receive the complete native histories.'), '',
             '## Configurations', '',
             '| View | Base predicates | Variants | Groups | Assigned | Unassigned |',
             '|---|---:|---:|---:|---:|---:|']
    for row in configuration:
        lines.append('| '+' | '.join(str(row[key]) for key in
                      ('view','base_predicates','candidate_variants','groups','assigned','unassigned'))+' |')
    lines += ['', '## Best assigned group per label', '',
              'All four scores use the same highest-F1 group; exact ties use earliest rank. '
              'Scores are percentages. Unknown cases are excluded from precision only. '
              'N/A denotes an undefined score or zero-support label.', '',
              '| Category | Support | View | Rank | TP / known | Unknown | Precision | Recall | F1 | F0.5 |',
              '|---|---:|---|---:|---:|---:|---:|---:|---:|---:|']
    latex = [r'\begin{tabular}{llrrrrrr}', r'\hline',
             r'Category & View & Support & TP/known & Precision & Recall & $F_1$ & $F_{0.5}$ \\', r'\hline']
    codes = label_codes(config)
    for label in config['labels']:
        for view in views:
            row = results[view]['scores']['best'][label]
            lines.append(f'| {label} | {row["support"]} | {view} | {row["rank"] or "N/A"} | '
                         f'{row["tp"]}/{row["known"]} | {row["unknown"]} | '+
                         ' | '.join(fmt(row[key]) for key in ('precision','recall','f1','f0_5'))+' |')
            latex.append(f'{codes[label]} & {view} & {row["support"]} & {row["tp"]}/{row["known"]} & '+
                         ' & '.join(fmt(row[key]) for key in ('precision','recall','f1','f0_5'))+r' \\')
    latex += [r'\hline', r'\end{tabular}',
              '% Values are percentages. Best group selected by F1; earliest exact tie.']
    (out/'best-groups.tex').write_text('\n'.join(latex)+'\n',encoding='utf-8')
    lines += ['', '## Category codes', '',
              *[f'- {codes[label]}: {label}' for label in config['labels']],
              '', '## Changes in percentage points', '',
              '| Comparison | Category | Precision | Recall | F1 | F0.5 |', '|---|---|---:|---:|---:|---:|']
    for row in deltas:
        lines.append('| '+row['comparison']+' | '+row['label']+' | '+' | '.join(
            'N/A' if row[key+'_pp'] is None else f'{row[key+"_pp"]:+.2f}'
            for key in ('precision','recall','f1','f0_5'))+' |')
    lines += ['', '## Selected predicate families', '',
              '| View | Family | Selected predicates | Assigned failures |', '|---|---|---:|---:|']
    for view in views:
        groups = results[view]['selection']['groups']
        for family in ('network-network','network-local','local-network','local-local'):
            chosen = [g for g in groups if g['family'] == family]
            lines.append(f'| {view} | {family} | {len(chosen)} | {sum(len(g["assigned"]) for g in chosen)} |')
    lines += ['', '## Selected predicate in every round', '',
              '| View | Round | Predicate | Assigned | Full failure matches | Successful matches | Increase | Importance |',
              '|---|---:|---|---:|---:|---:|---:|---:|']
    for row in catalog:
        lines.append(f'| {row["view"]} | {row["rank"]} | `{row["predicate"]}` | '
                     f'{row["assigned"]} | {row["all_failure_hits"]} | {row["successful_true"]} | '
                     f'{row["increase"]:.12g} | {row["importance"]:.12g} |')
    lines += ['', '## Interpretation limits', '',
              '- Assigned-group precision excludes successful matches and earlier assignments.',
              '- Labels describe overlapping recorded effects, not independent root causes.',
              '- Small-support results are descriptive; no significance or new-campaign claim is made.',
              '- Witnesses are deterministic examples, not an independently adjudicated sample.',
              '- Send-position reconstruction is inferred receipt and does not prove processing order.',
              '- Greedy selection can change category coverage through earlier assignments.',
              *metadata.get('limitations', []), '',
              'Complete group memberships, all group-label scores and native scores are in the parent view JSON files.']
    receipt = dict(independent_counts_and_best_groups_verified=True,
                   reporter_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                   command=sys.argv, python=sys.version,
                   input_sha256={name:hashlib.sha256((run/name).read_bytes()).hexdigest()
                     for name in ['metadata.json','config.json','summary.json','cohort.json']+
                     [f'{view}.json' for view in views]})
    if figures:
        if config['protocol'] != 'pbft':
            raise ValueError('The optional PBFT figure is not defined for RedisRaft; use the complete tables')
        receipt['plotting'] = plot_scores(out, config, summary, results)
        lines += ['', '![Per-label F1 and F0.5](scores.svg)']
    (out/'REPORT.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    (out/'verification.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
    print(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run',type=Path,required=True)
    parser.add_argument('--output-name',default='report')
    parser.add_argument('--figures',action='store_true')
    args = parser.parse_args()
    report(args.run.resolve(), args.output_name, args.figures)


if __name__ == '__main__':
    main()
