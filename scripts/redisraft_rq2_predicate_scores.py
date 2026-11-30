"""Export every selected predicate's existing scores without matching restrictions.

This only joins saved result files. It neither selects predicates nor changes
the evaluation policy. Later groups describe remaining failures after earlier
groups were removed, not a standalone predicate applied to the entire dataset.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re


CHOICE = re.compile(r'^(\S+) (.+) \(f_true: (\d+), f_false: (\d+), s_true: (\d+), s_false: (\d+)\)$', re.M)


def export(comparisons, out, methods=('receiver-original', 'pred-original')):
    rows, sources = [], []
    for comparison in map(Path, comparisons):
        dataset = comparison.parent.name
        choices = {}
        for method in methods:
            log = comparison/method/'isolation.log'
            sources.append(dict(path=str(log.resolve()), sha256=hashlib.sha256(log.read_bytes()).hexdigest()))
            choices[method] = list(CHOICE.finditer(log.read_text()))
        for reference, directory in (('root-causes', 'evaluation'), ('paper-bugs', 'evaluation-paper')):
            path = comparison/directory/'evaluation.json'
            data = json.loads(path.read_text())
            sources.append(dict(path=str(path.resolve()), sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
            for method_path, scores in data['methods'].items():
                method = Path(method_path).name
                if method not in choices:
                    continue
                if len(choices[method]) != len(scores['per_group']):
                    raise ValueError('Selected predicate/group count mismatch')
                mapping = {r['family']: r['group'] for r in scores['primary']['matching']}
                for group in scores['per_group']:
                    match = choices[method][group['group']-1]
                    importance, predicate = float(match[1]), match[2]
                    ft, ff, st, sf = map(int, match.groups()[2:])
                    if ft != group['size']:
                        raise ValueError('Predicate support/group size mismatch')
                    for family, counts in group['per_family'].items():
                        rows.append(dict(dataset=dataset, method=method, reference=reference,
                            group=group['group'], predicate=predicate, family=family,
                            group_size=group['size'], importance=importance,
                            remaining_failure_true=ft, remaining_failure_false=ff,
                            success_true=st, success_false=sf,
                            failure_detection_precision=ft/(ft+st) if ft+st else None,
                            **counts, globally_matched=mapping.get(family)==group['group']))
    out = Path(out)
    out.mkdir(parents=True, exist_ok=False)
    payload = dict(policy='Every selected original-stopping group against every reference family; no best-group or matching filter.',
        score_unit='Greedy residual group; earlier selected failures are absent from later groups.',
        precision_denominator='TP + FP; unknown_in_group is excluded, never counted as a negative.',
        sources=sources, rows=rows)
    (out/'all-scores.json').write_text(json.dumps(payload,indent=2)+'\n',encoding='utf-8')
    with (out/'all-scores.csv').open('w',newline='',encoding='utf-8') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    # Supplemental familiar best-group view; a group may recur across families.
    best = {}
    for row in rows:
        if not row['support']:
            continue
        key = row['dataset'], row['reference'], row['method'], row['family']
        if key not in best or (row['f1'] or 0) > (best[key]['f1'] or 0):
            best[key] = row
    with (out/'best-observed-group.csv').open('w',newline='',encoding='utf-8') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(best[k] for k in sorted(best))
    root_best = [best[k] for k in sorted(best) if best[k]['reference']=='root-causes']
    with (out/'best-root-cause-predicates.csv').open('w',newline='',encoding='utf-8') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(root_best)
    (out/'best-root-cause-predicates.json').write_text(json.dumps(dict(
        criterion='Highest F1 among selected residual groups per supported primary family; ties keep earlier group; groups may recur across families.',
        sources=sources, rows=root_best),indent=2)+'\n',encoding='utf-8')
    page = HTML.replace('__DATA__',json.dumps(rows).replace('<','\\u003c'))
    if set(methods) == {'receiver-original'}:
        page = page.replace('ISOLATION v1.5 and PRED, both with original stopping.',
                            'ISOLATION v1.5 with original stopping.')
    (out/'scores.html').write_text(page,encoding='utf-8')
    (out/'best-predicates.html').write_text(page.replace('families();draw();</script>',
        "$('view').value='best';families();draw();</script>"),encoding='utf-8')
    return dict(rows=len(rows), best_family_rows=len(best), out=str(out.resolve()))


HTML = '''<!doctype html><html lang="en"><meta charset="utf-8">
<title>RedisRaft: complete selected-predicate scores</title>
<style>body{font:15px system-ui;margin:28px;color:#182938;background:#f8fafc}h1{font-size:25px}p{max-width:1100px;line-height:1.5}select,input{padding:8px;margin:4px;border:1px solid #bbc9d3;border-radius:4px}table{border-collapse:collapse;background:white;width:100%;font-size:13px}th,td{padding:9px;border-bottom:1px solid #dce4ea;text-align:left;vertical-align:top}th{position:sticky;top:0;background:#dfeaf2}td.pred{min-width:320px;max-width:450px;overflow-wrap:anywhere}td.family{max-width:290px;overflow-wrap:anywhere}.wrap{overflow:auto;max-height:70vh}.hint{color:#425967}</style>
<h1>Scores for every selected predicate</h1>
<p>ISOLATION v1.5 and PRED, both with original stopping. These are the ordinary
precision, recall, F1 and F0.5 scores for each selected group against each bug family.
No B-cubed score is used in this table. Scores are percentages.</p>
<p><b>Precision</b> = TP / (TP + FP). <b>Recall</b> = TP / (TP + FN).
<b>F1</b> balances them; <b>F0.5</b> gives precision more weight.
<b>Unknown</b> means the family's presence or absence is unresolved; those cases
are excluded from precision. Support is the total known positives for that family.
Later groups contain remaining failures after earlier groups have been removed.</p>
<div><select id="dataset" aria-label="Dataset"></select><select id="method" aria-label="Method"></select>
<select id="reference" aria-label="Reference"></select><select id="family" aria-label="Family"></select>
<select id="view" aria-label="View"><option value="all">Every selected group</option><option value="best">Best observed F1 per family (descriptive)</option></select>
<input id="query" aria-label="Search predicates" placeholder="Search predicate or group">
<label><input id="zeros" type="checkbox">Include families with zero support</label></div>
<p class="hint">Best observed F1 is a descriptive lookup, not one-to-one matching: the same mixed group can appear for several families. Counts below 100 are exploratory. Importance is the algorithm's selection score, not bug precision.</p>
<p id="count"></p><div class="wrap"><table><thead><tr><th>Dataset / method</th><th>Group</th><th>Selected predicate</th><th>Bug family</th><th>Group size</th><th>Support</th><th>TP</th><th>FP</th><th>FN</th><th>Unknown in group</th><th>Precision</th><th>Recall</th><th>F1</th><th>F0.5</th><th>Importance</th></tr></thead><tbody id="body"></tbody></table></div>
<script>const rows=__DATA__;const $=id=>document.getElementById(id);
function options(id,values,all){$(id).replaceChildren();for(const v of [all,...values]){const o=document.createElement('option');o.value=v===all?'':v;o.textContent=v;$(id).append(o)}}
options('dataset',[...new Set(rows.map(r=>r.dataset))],'All datasets');options('method',[...new Set(rows.map(r=>r.method))],'All methods');options('reference',['root-causes','paper-bugs'],'Both references');$('reference').value='root-causes';
function families(){options('family',[...new Set(rows.filter(r=>!$('reference').value||r.reference===$('reference').value).filter(r=>$('zeros').checked||r.support>0).map(r=>r.family))].sort(),'All families')}
function draw(){let shown=rows.filter(r=>['dataset','method','reference','family'].every(k=>!$(k).value||r[k]===$(k).value)&&($('zeros').checked||r.support>0)&&(`${r.predicate} ${r.group}`).toLowerCase().includes($('query').value.toLowerCase()));if($('view').value==='best'){const best=new Map();for(const r of shown){const k=[r.dataset,r.method,r.reference,r.family].join('|');if(!best.has(k)||(r.f1||0)>(best.get(k).f1||0))best.set(k,r)}shown=[...best.values()]};$('count').textContent=`${shown.length} score rows. Complete JSON and CSV exports accompany this page.`;$('body').replaceChildren();const pct=x=>x===null?'—':(100*x).toFixed(2)+'%';for(const r of shown){const tr=document.createElement('tr');[r.dataset+' / '+r.method,r.group,r.predicate,r.family,r.group_size,r.support,r.TP,r.FP,r.FN,r.unknown_in_group,pct(r.precision),pct(r.recall),pct(r.f1),pct(r.f0_5),r.importance.toPrecision(5)].forEach((v,i)=>{const td=document.createElement('td');td.textContent=v;if(i===2)td.className='pred';if(i===3)td.className='family';tr.append(td)});$('body').append(tr)}}
for(const k of ['dataset','method','family','view','query'])$(k).addEventListener('input',draw);for(const k of ['reference','zeros'])$(k).addEventListener('change',()=>{families();draw()});families();draw();</script></html>'''


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--comparisons',nargs='+',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--methods',nargs='+',choices=('receiver-original','pred-original'),
                        default=['receiver-original','pred-original'])
    args=parser.parse_args()
    print(json.dumps(export(args.comparisons,args.out,args.methods),indent=2))
