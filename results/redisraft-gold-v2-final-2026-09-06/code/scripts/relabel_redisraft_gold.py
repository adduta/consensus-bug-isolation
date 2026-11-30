"""Reapply causal labels and binary outcomes to saved structured scenario evidence.

No raw logs or isolation predicates are parsed. All stage-1 provenance is retained.
"""
import argparse
import collections
import csv
import gzip
import hashlib
import itertools
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

from src.protocols.redisraft_bugs import VERSION, classify_scenario
from src.protocols.redisraft_evidence import derive_outcome


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    original=json.loads((args.source/'summary.json').read_text())
    args.out.mkdir(parents=True,exist_ok=False)
    counts=collections.Counter(); changes=collections.Counter(); runs=collections.defaultdict(collections.Counter)
    with gzip.open(args.source/'evidence.jsonl.gz','rt',encoding='utf-8') as evidence, (args.source/'labels.jsonl').open(encoding='utf-8') as rows, (args.out/'labels.jsonl').open('w',encoding='utf-8') as dest, (args.out/'labels.csv').open('w',encoding='utf-8',newline='') as table:
        writer=csv.DictWriter(table,fieldnames=['scenario','bug_ids','reference_status','failure_kind','outcome','log_path'])
        writer.writeheader()
        for a,b in itertools.zip_longest(evidence,rows):
            if a is None or b is None:
                raise ValueError('Stage-1 input count differs from scenario inventory')
            ev,row=json.loads(a),json.loads(b)
            if ev['id']!=row['id']:
                raise ValueError('Stage-1 scenario identity mismatch')
            primary=[r for r in ev['reports'] if r['primary']]
            outcome=derive_outcome(ev['status'],primary,bool(ev['inputs']['log'].get('bytes')),ev['errors'])
            optional={}
            for name in ('client_history','implementation_observations'):
                info=ev['inputs'][name]
                if info['available']:
                    raw=Path(info['path']).read_bytes()
                    if hashlib.sha256(raw).hexdigest()!=info['sha256']:
                        raise ValueError('Optional evidence changed: '+info['path'])
                    optional[name]=json.loads(raw)
            gold=classify_scenario(ev,outcome['outcome'],optional.get('client_history'),optional.get('implementation_observations'))
            if gold['bug_ids'] and outcome['outcome']!='observed_target_crash':
                outcome['outcome']='observed_target_failure'
            if outcome['outcome']!=row['outcome']:
                changes[row['outcome']+' -> '+outcome['outcome']]+=1
            row.update(gold);row['outcome']=outcome['outcome']
            counts.update(row['bug_reference']['bug_ids']);runs[row['campaign']][row['outcome']]+=1
            dest.write(json.dumps(row,separators=(',',':'))+'\n')
            writer.writerow(dict(scenario=row['id'],bug_ids=json.dumps(row['bug_ids']),reference_status=row['bug_reference']['status'],failure_kind=row['failure_kind'],outcome=row['outcome'],log_path=ev['inputs']['log']['path']))
    shutil.copyfile(args.source/'evidence.jsonl.gz',args.out/'evidence.jsonl.gz')
    stage2_sources=[Path(__file__),Path('src/protocols/redisraft_bugs.py'),Path('src/protocols/redisraft_evidence.py')]
    metadata=dict(original,completed=datetime.now(timezone.utc).isoformat(),version=VERSION,
        stage1_export=str(args.source.resolve()),stage1_source_hashes=original['source_hashes'],
        source_hashes={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in stage2_sources},
        binary_outcome_corrections=dict(changes),binary_outcomes={k:dict(v) for k,v in runs.items()})
    (args.out/'summary.json').write_text(json.dumps(metadata,indent=2),encoding='utf-8')
    print(json.dumps(dict(labels=dict(counts),binary_outcome_corrections=dict(changes),binary_outcomes=metadata['binary_outcomes']),indent=2))


if __name__=='__main__':
    main()
