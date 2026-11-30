"""Retain complete score tables, assignment flows and cached-state evidence."""
import argparse
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
from itertools import combinations
import json
from pathlib import Path
import random
import sys


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
    return h.hexdigest()


def save(path,value):
    path.write_text(json.dumps(value,indent=2,sort_keys=True)+'\n',encoding='utf-8')


def csv_file(path,rows,fields):
    with path.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)


def figure(out,config,summary,results):
    from reportlab.graphics.shapes import Drawing,Rect,String,Line,Circle
    from reportlab.graphics import renderSVG,renderPDF
    from reportlab.lib.colors import HexColor,white
    labels,views=config['labels'],list(results)
    colors=[HexColor(c) for c in ['#356897','#bf7330','#3b8c65']]
    height=150+24*len(labels)
    d=Drawing(1000,height)
    d.add(Rect(0,0,1000,height,fillColor=white,strokeColor=None))
    d.add(String(500,height-25,'RedisRaft: event eligibility ablation',fontName='Helvetica-Bold',fontSize=15,textAnchor='middle'))
    for panel,metric in enumerate(['f1','f0_5']):
        origin=120+panel*440;width=360;top=height-85;bottom=top-24*(len(labels)-1)-12
        d.add(String(origin+width/2,height-55,'F1 (%)' if metric=='f1' else 'F0.5 (%)',fontSize=12,textAnchor='middle'))
        for tick in range(0,101,20):
            x=origin+width*tick/100
            d.add(Line(x,bottom,x,top+12,strokeColor=HexColor('#dddddd'),strokeWidth=.5))
            d.add(String(x,bottom-15,str(tick),fontSize=9,textAnchor='middle'))
        for i,label in enumerate(labels):
            y=top-24*i
            d.add(String(origin-8,y-3,f'L{i+1:02d} (n={summary["label_support"][label]})',fontSize=8,textAnchor='end'))
            for j,view in enumerate(views):
                value=results[view]['scores']['best'][label][metric]
                if value is None:raise ValueError('Undefined scores need an explicit figure representation')
                d.add(Circle(origin+width*value,y+(j-1)*5,2.6,fillColor=colors[j],strokeColor=None))
    for j,view in enumerate(views):
        d.add(Circle(110+j*285,42,3,fillColor=colors[j],strokeColor=None))
        d.add(String(120+j*285,39,view,fontSize=10))
    d.add(String(500,18,'Same highest-F1 group supplies both scores. Codes are defined in REPORT.md. No aggregate score.',fontSize=9,textAnchor='middle'))
    renderSVG.drawToFile(d,str(out/'scores.svg'))
    renderPDF.drawToFile(d,str(out/'scores.pdf'))


def run(run_path,seed,figures=False):
    meta,config,summary,cohort=[read(run_path/p) for p in ['metadata.json','config.json','summary.json','cohort.json']]
    if meta['status']!='complete' or meta['smoke']:
        raise ValueError('Supplement requires a completed full rerun')
    out=run_path/'evidence';out.mkdir(exist_ok=False)
    results={v['name']:read(run_path/(v['name']+'.json')) for v in config['views']}
    inputs={p:sha(run_path/p) for p in ['metadata.json','config.json','summary.json','cohort.json']+[v+'.json' for v in results]}
    by_id={r['id']:r for r in cohort};assignments={};flows=[];examples=[];rng=random.Random(seed)
    tables=['# Complete assigned-group label scores','','All scores are percentages; N/A denotes undefined. Unknown label statuses are not negatives.','']
    for view,result in results.items():
        assignments[view]={n:g for g in result['selection']['groups'] for n in g['assigned']}
        for g in result['selection']['groups']:
            tables += [f'## {view}, round {g["rank"]}', '',f'`{g["predicate"]}`','',
                '| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |',
                '|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
            for row in result['scores']['per_group']:
                if row['rank']!=g['rank']:continue
                scores=['N/A' if row[k] is None else f'{100*row[k]:.2f}' for k in ['precision','recall','f1','f0_5']]
                tables.append('| '+' | '.join([row['label']]+[str(row[k]) for k in ['tp','fp','fn','tn','known','unknown']]+scores)+' |')
            tables.append('')
        for label,best in result['scores']['best'].items():
            if best['rank'] is None:continue
            g=result['selection']['groups'][best['rank']-1]
            strata=defaultdict(list)
            for name in g['assigned']:
                row=by_id[name]
                strata['positive' if label in row['labels'] else 'known_negative' if label in row['known_labels'] else 'unknown'].append(name)
            for stratum,names in sorted(strata.items()):
                sampled=sorted(names) if len(g['assigned'])<=5 else sorted(rng.sample(sorted(names),min(3,len(names))))
                for name in sampled:
                    examples.append(dict(view=view,label=label,rank=g['rank'],predicate=g['predicate'],
                        run=name,stratum=stratum,labels=by_id[name]['labels'],review_status=by_id[name]['review_status']))
    for left,right in combinations(results,2):
        for label,best in results[left]['scores']['best'].items():
            if best['rank'] is None:continue
            g=results[left]['selection']['groups'][best['rank']-1]
            positives=[n for n in g['assigned'] if label in by_id[n]['labels']]
            counts=Counter(assignments[right][n]['rank'] if n in assignments[right] else 'unassigned' for n in positives)
            for rank,count in counts.items():
                flows.append(dict(from_view=left,to_view=right,label=label,from_rank=g['rank'],
                                  to_rank=rank,positive_executions=count))
    csv_file(out/'positive-membership-transitions.csv',flows,
        ['from_view','to_view','label','from_rank','to_rank','positive_executions'])
    rows=[]
    for row in cohort:
        if row['successful']:continue
        for view in results:
            g=assignments[view].get(row['id'])
            rows.append(dict(run=row['id'],view=view,rank=g['rank'] if g else None,
                predicate=g['predicate'] if g else None,labels=json.dumps(row['labels']),
                known_labels=json.dumps(row['known_labels']),review_status=row['review_status']))
    csv_file(out/'all-failure-assignments.csv',rows,['run','view','rank','predicate','labels','known_labels','review_status'])
    source=Path(meta['source_run']);catalog=read(source/'predicates.json');indices={n:i for i,n in enumerate(catalog)}
    requested=defaultdict(list)
    for e in examples:requested[e['run']].append(e)
    observation_path=source/'observations.jsonl.gz'
    if sha(observation_path)!=meta['input_sha256']['observations.jsonl.gz']:
        raise ValueError('Saved observation input changed')
    verified=set()
    with gzip.open(observation_path,'rt',encoding='utf-8') as f:
        for line in f:
            row=json.loads(line)
            if row['name'] not in requested:continue
            truth=set(row['true']);observed=row['observed']
            for e in requested[row['name']]:
                index=indices[e['predicate']]
                if row['successful'] or index not in truth or (observed!='all' and index not in observed):
                    raise ValueError('Sampled assigned membership not supported by frozen observation')
                e.update(source_predicate_index=index,saved_observed=True,saved_true=True,
                         evidence_type='cached predicate membership; not raw event-pair verification')
            verified.add(row['name'])
    if verified!=requested.keys():raise ValueError('Missing sampled observation')
    save(out/'stratified-membership-examples.json',dict(seed=seed,examples=examples,
        unique_executions=len(verified),sample_count=len(examples),raw_event_witnesses_verified=False))
    (out/'GROUP-SCORES.md').write_text('\n'.join(tables)+'\n',encoding='utf-8')
    if figures:figure(out,config,summary,results)
    if any(sha(run_path/p)!=h for p,h in inputs.items()) or sha(observation_path)!=meta['input_sha256']['observations.jsonl.gz']:
        raise ValueError('Evidence inputs changed')
    save(out/'verification.json',dict(command=sys.argv,script_sha256=sha(Path(__file__)),seed=seed,
        input_sha256=inputs,observation_sha256=meta['input_sha256']['observations.jsonl.gz'],
        sampled_memberships_verified=True,raw_event_witnesses_verified=False,
        sample_count=len(examples),unique_executions=len(verified)))
    (out/'summarize_redisraft_ablation.py').write_bytes(Path(__file__).read_bytes())
    print(json.dumps(dict(output=str(out),sample_count=len(examples),unique_executions=len(verified)),indent=2))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--run',type=Path,required=True);p.add_argument('--seed',type=int,default=20261017)
    p.add_argument('--figures',action='store_true')
    args=p.parse_args();run(args.run.resolve(),args.seed,args.figures)
