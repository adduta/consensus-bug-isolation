"""Build readable tables and source-site references from fresh analysis CSVs."""
import csv
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent


def rows(name):
    with (BASE/'analysis'/name).open(encoding='utf-8',newline='') as stream:
        return list(csv.DictReader(stream))


def pct(value):
    return f'{100*float(value):.2f}%' if value not in ('', None) else 'NA'


def short(label):
    return label.removeprefix('redisraft_').removeprefix('model_fuzz_')


def main():
    selected = rows('selected-predicates.csv')
    scores = rows('all-scores.csv')
    lookup = {(r['dataset'],r['method'],r['rank'],r['mode'],r['label_kind'],r['label']):r for r in scores}
    manifest = json.loads((BASE/'input-audit/predicates.json').read_text())['predicates']
    sites = {f"PRED {p['kind']} {p['file']}:{p['line']}:{p['column']}":p for p in manifest}
    lines = ['# Complete selected-predicate tables', '',
             'These tables show the actual selection order. The diagnosis column is the most frequent recorded diagnosis in that group, chosen only for compact display; the full multi-label scores are in `analysis/all-scores.csv`.', '',
             'Precision is conditional on known labels. P lower bound additionally counts every unknown group member in the denominator. Recall uses the full retained campaign support, not only the remaining failures. F0.5 weights precision more strongly. Group metrics are in-sample, after removal of earlier groups.', '']
    references = {}
    for day in ('08','10'):
        for method in ('ISOLATION','PRED-current','PRED-site-observed'):
            lines += [f'## September {int(day)}: {method}', '',
                      '| Rank | Selected predicate | Importance | Group size | Most frequent diagnosis | TP / support | P | P lower bound | R | F1 | F0.5 |',
                      '|---:|---|---:|---:|---|---:|---:|---:|---:|---:|---:|']
            for r in selected:
                if r['dataset'] != day or r['method'] != method:
                    continue
                counts = json.loads(r['diagnosis_counts'])
                label = max(counts,key=counts.get)
                s=lookup[day,method,r['rank'],'assigned_group','diagnosis',label]
                predicate=r['predicate'].replace('|','\\|')
                lines.append(f"| {r['rank']} | `{predicate}` | {float(r['importance']):.6f} | {r['assigned_failures']} | {short(label)} | {s['TP']} / {s['support']} | "+' | '.join(pct(s[k]) for k in ['precision','precision_lower_bound','recall','f1','f0_5'])+' |')
                if r['predicate'].startswith('PRED '):
                    site,value=r['predicate'].rsplit(' ',1)
                    if site not in references:
                        p=sites[site]
                        path=BASE/'input-audit/build-source'/p['file']
                        text=path.read_text(encoding='utf-8').splitlines()
                        references[site]={**p,'source':str(path.resolve()),'excerpt_start':max(1,p['line']-8),
                                         'excerpt':'\n'.join(text[max(0,p['line']-9):p['line']+14])}
            lines.append('')
    lines += ['## Source conditions for all selected PRED sites', '',
              'Values 1 and 0 mean that the displayed expression evaluated true or false at least once. They do not mean the site was merely visited or unvisited. Sources were hash-checked against the supplied build manifest.', '']
    for site,p in references.items():
        lines += [f'### {site}', '', f"Condition: `{p['condition']}`", '',
                  f"Source: [saved {p['file']}]({Path(p['source']).relative_to(BASE).as_posix()}:{p['line']}).", '',
                  f"Excerpt begins at line {p['excerpt_start']}:", '', '```c',p['excerpt'],'```','']
    (BASE/'TABLES.md').write_text('\n'.join(lines),encoding='utf-8')
    (BASE/'analysis/selected-pred-source.json').write_text(json.dumps(references,indent=2)+'\n',encoding='utf-8')
    print('Wrote TABLES.md and selected-pred-source.json')


if __name__=='__main__':
    main()
