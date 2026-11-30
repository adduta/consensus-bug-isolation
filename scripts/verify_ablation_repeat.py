"""Check exact deterministic outputs from two independently executed ablations."""
import argparse
import hashlib
import json
from pathlib import Path
import sys


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def verify(first,second,output):
    left,right=read(first/'metadata.json'),read(second/'metadata.json')
    if first.resolve()==second.resolve():
        raise ValueError('Separate execution directories are required')
    if any(m['status']!='complete' or m['smoke'] for m in (left,right)):
        raise ValueError('Both runs must be completed full evaluations')
    for key in ('input_sha256','source_sha256','config_sha256'):
        if left[key]!=right[key]:raise ValueError(f'Changed experiment input: {key}')
    config=read(first/'config.json')
    files=['config.json','cohort.json','native-verification.json']
    files += [view['name']+'.json' for view in config['views']]
    comparisons=[]
    for name in files:
        a,b=sha(first/name),sha(second/name)
        if a!=b:raise ValueError(f'Non-identical deterministic artifact: {name}')
        comparisons.append(dict(file=name,sha256=a,byte_identical=True))
    a,b=read(first/'summary.json'),read(second/'summary.json')
    elapsed=[a.pop('seconds'),b.pop('seconds')]
    if a!=b:raise ValueError('Non-identical experiment summary apart from elapsed time')
    rounds=sum(a['configurations'][v['name']]['groups'] for v in config['views'])
    receipt=dict(status='passed',command=sys.argv,first_run=str(first.resolve()),second_run=str(second.resolve()),
        script_sha256=sha(Path(__file__)),same_inputs_and_sources=True,
        predicates_memberships_counts_scores_byte_identical=True,rounds_per_run=rounds,
        files=comparisons,summary_identical_except_elapsed_seconds=True,elapsed_seconds=elapsed,
        expected_execution_differences=['timestamps','command/output path','elapsed time',
            'unordered member display in native text logs; structured memberships are sorted'],
        observation_extraction_repeated=False,new_redisraft_executions=False)
    with output.open('x',encoding='utf-8') as stream:
        json.dump(receipt,stream,indent=2);stream.write('\n')
    print(json.dumps(receipt,indent=2))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--first',type=Path,required=True);p.add_argument('--second',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args();verify(args.first,args.second,args.out)
