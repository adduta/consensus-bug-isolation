"""Audit finalized raw receipt streams without changing them or consulting diagnoses."""
import argparse
from collections import Counter
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import sys

BASE=Path(__file__).resolve().parent
sys.path.insert(0,str(BASE.parents[1]))
from local_v5 import LocalState,LogRead,LogDecode,RestoreResult,read_local_events

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--raw',type=Path,required=True)
parser.add_argument('--out',type=Path,required=True)
args=parser.parse_args()
counts=Counter();outcomes=Counter();errors=Counter();unclosed=Counter();ledger=[]
manifests=sorted((args.raw/'run/0').glob('tlc_*.receipts/manifest.json'))
for manifest in manifests:
    directory=manifest.parent
    iteration=int(directory.name.split('_')[1].split('.')[0])
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in directory.iterdir()
            if p.suffix=='.jsonl' or p.name=='manifest.json'}
    entry=dict(iteration=iteration)
    try:
        streams=read_local_events(directory,iteration,hashes)
        for stream in streams.values():
            pending={}
            for event in stream:
                name=type(event).__name__
                if isinstance(event,LocalState):counts[name+':'+str(event.phase)]+=1
                else:counts[name]+=1
                if isinstance(event,(LogRead,LogDecode)):
                    if event.phase==0:pending[event.call_id]=name
                    else:pending.pop(event.call_id)
                    outcomes[f'{name}/phase={event.phase}/context={event.context}/outcome={event.outcome}']+=1
                    if event.target<0:outcomes[name+'/unknown_target']+=1
                if isinstance(event,RestoreResult):outcomes['RestoreResult/return='+str(event.outcome)]+=1
            unclosed.update(pending.values())
        entry.update(status='valid',sha256=hashes)
    except (ValueError,KeyError,TypeError,OSError) as error:
        message=str(error);errors[message]+=1
        entry.update(status='rejected',reason=message)
    ledger.append(entry)
report=dict(created_at=datetime.now(timezone.utc).isoformat(),raw=str(args.raw.resolve()),
    finalized=len(manifests),valid=sum(row['status']=='valid' for row in ledger),
    errors=dict(errors),event_counts=dict(counts),outcomes=dict(outcomes),unfinished_calls=dict(unclosed),
    note='Unfinished calls are allowed: scheduled kills can interrupt legal operations. Valid empty startup streams are not necessarily eligible test artifacts.',
    ledger=ledger,script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
with args.out.open('x',encoding='utf-8') as stream:json.dump(report,stream,indent=2)
print(json.dumps({k:report[k] for k in ('finalized','valid','errors','unfinished_calls')},indent=2))
