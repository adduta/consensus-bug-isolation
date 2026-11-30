"""Regenerate RQ2 numerical tables from the saved group-quality results."""
import argparse
import csv
import json
from pathlib import Path


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--results', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    result = json.loads((args.results/'summary.json').read_text())
    lines = ['# Generated symptom-family results', '',
             'These are not root-cause scores.', '',
             '| Variant | Method | Groups | Unassigned | Macro precision | Macro recall | Macro F1 |',
             '|---|---|---:|---:|---:|---:|---:|']
    with (args.out/'per-family.csv').open('w', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['variant','method','family','support','precision','recall','f1','fragmentation','execution_coverage'])
        for variant, methods in result['variants'].items():
            for method, scores in methods.items():
                macro = scores['frequent_macro']
                lines.append(f"| {variant} | {method} | {scores['groups']} | {scores['unassigned']} | "
                             + ' | '.join(f'{100*macro[k]:.2f}%' for k in ('precision','recall','f1'))+' |')
                for family, values in scores['per_label'].items():
                    writer.writerow([variant, method, family]+[values[k] for k in
                        ('support','precision','recall','f1','fragmentation','execution_coverage')])
    (args.out/'tables.md').write_text('\n'.join(lines)+'\n')


if __name__ == '__main__':
    main()
