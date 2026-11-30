"""Verify stage-2 reproducibility from exported stage-1 evidence, without predicates."""
import argparse
import collections
import gzip
import hashlib
import itertools
import json
from pathlib import Path

from src.protocols.redisraft_bugs import classify_scenario


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--export',type=Path,required=True)
    args=parser.parse_args()
    destination=args.export/'validation.json'
    if destination.exists():
        raise FileExistsError(destination)
    counts=collections.Counter(); unknown=collections.Counter(); false_negative_flags=collections.Counter()
    n=0; histories=0; mismatches=[]
    with gzip.open(args.export/'evidence.jsonl.gz','rt',encoding='utf-8') as evidence, (args.export/'labels.jsonl').open(encoding='utf-8') as labels:
        for a,b in itertools.zip_longest(evidence,labels):
            if a is None or b is None:
                raise ValueError('Evidence and label record counts differ')
            ev,row=json.loads(a),json.loads(b)
            if ev['id']!=row['id']:
                raise ValueError('Scenario order differs')
            optional={}
            for key in ('client_history','implementation_observations'):
                info=ev['inputs'].get(key,{})
                if info.get('available'):
                    raw=Path(info['path']).read_bytes()
                    if hashlib.sha256(raw).hexdigest()!=info['sha256']:
                        raise ValueError('Optional evidence changed')
                    optional[key]=json.loads(raw)
            actual=classify_scenario(ev,row['outcome'],optional.get('client_history'),optional.get('implementation_observations'))
            for key in ('bug_ids','primary_bug_id','findings','unmatched_primary_reports','failure_kind','bug_reference'):
                if actual[key]!=row[key]:
                    mismatches.append(dict(id=row['id'],field=key))
            counts.update(row['bug_reference']['bug_ids'])
            histories+=bool(optional.get('client_history'))
            for report in ev['reports']:
                if report.get('primary') and any(r['node']==report['node'] and r['report']==report['report'] for r in row['unmatched_primary_reports']):
                    unknown[report['family']]+=1
            if ev['reports'] and not ev['status'].get('redis_bug'):
                false_negative_flags[row['campaign']]+=1
            n+=1
    result=dict(scenarios=n,exact_reclassifications=n-len({m['id'] for m in mismatches}),mismatches=mismatches,
                label_counts=dict(counts),unmatched_primary_families=dict(unknown),
                report_scenarios_with_false_status_flag=dict(false_negative_flags),client_histories=histories)
    destination.write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2))
    if mismatches:
        raise SystemExit(1)


if __name__=='__main__':
    main()
