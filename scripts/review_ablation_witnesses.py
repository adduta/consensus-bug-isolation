#!/usr/bin/env python3
"""Extract a fixed-seed, label-stratified witness sample from a completed PBFT study.

Recorded labels remain unchanged. This produces review evidence, not causal
adjudication or a representative estimate of developer debugging effectiveness.
"""
import argparse
import hashlib
import json
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.analysis.ablation_pbft import build_context, selected_witness


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def review(run, seed):
    metadata = read(run/'metadata.json')
    if metadata['status'] != 'complete':
        raise ValueError('Only completed studies can be reviewed')
    for name,digest in metadata['source_sha256'].items():
        if hashlib.sha256((ROOT/name).read_bytes()).hexdigest() != digest:
            raise ValueError('Analysis source differs from the completed study')
    config, cohort = read(run/'config.json'), read(run/'cohort.json')
    protocol, contexts = build_context(config)
    by_id = {row['id']:row for row in cohort}
    saved = {(row['view'],row['rank'],row['example_scope']):row
             for row in read(run/'witnesses.json')}
    examples = []
    for view, ctx in contexts.items():
        result = read(run/f'{view}.json')
        groups = {group['rank']:group for group in result['selection']['groups']}
        for label in config['labels']:
            best = result['scores']['best'][label]
            if not best['tp']:
                continue
            group = groups[best['rank']]
            if len(group['assigned']) <= 5:
                samples = [('small-group',name) for name in sorted(group['assigned'])]
            else:
                positive = sorted(name for name in group['assigned'] if label in by_id[name]['labels'])
                negative = sorted(name for name in group['assigned']
                                  if label in by_id[name]['known_labels'] and label not in by_id[name]['labels'])
                rng = random.Random(f'{seed}:{view}:{label}')
                samples = [('label-positive',name) for name in sorted(rng.sample(positive,min(3,len(positive))))]
                samples += [('known-label-negative',name) for name in sorted(rng.sample(negative,min(3,len(negative))))]
            successful = saved.get((view,group['rank'],'successful'))
            if successful:
                samples.append(('successful-match',successful['run']))
            for stratum, name in samples:
                row = by_id[name]
                path = ROOT/row['path']
                if hashlib.sha256(path.read_bytes()).hexdigest() != row['sha256']:
                    raise ValueError('Raw input changed since the experiment')
                pairs = selected_witness(protocol,ctx['by_name'][group['base']],str(path),group['tolerance'])
                examples.append(dict(view=view,label=label,stratum=stratum,run=name,
                    rank=group['rank'],predicate=group['predicate'],successful=row['successful'],
                    recorded_labels=row['labels'],pairs=pairs,
                    timing='Not established relative to failure evidence by this extraction.'))
    output = run/'witness-review'
    output.mkdir(exist_ok=False)
    result = dict(seed=seed,source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  sampling='All assigned members if group <=5; otherwise up to 3 label positives and '
                           '3 known label negatives, plus first saved successful match.',
                  examples=examples,
                  limitation='Samples can overlap between labels. No causal or global-timing claim.')
    (output/'examples.json').write_text(json.dumps(result,indent=2,allow_nan=False),encoding='utf-8')
    print(f'Extracted {len(examples)} labelled review examples in {output}',flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run',type=Path,required=True)
    parser.add_argument('--seed',type=int,default=20261014)
    args = parser.parse_args()
    review(args.run.resolve(),args.seed)
