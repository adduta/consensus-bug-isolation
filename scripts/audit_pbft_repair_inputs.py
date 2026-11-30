"""Count concrete old-identity collisions and mixed client streams in frozen logs."""
from collections import Counter
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts.compare_pbft_full import context, save

run=Path(sys.argv[1]).resolve()
cohort=json.loads((run/'cohort.json').read_text())
old=context(run/'source/before','collision_old',True)[0]
fixed=context(run/'source/fixed','collision_fixed',False)[0]
output=run/'input-audit.json'
if output.exists():
    raise FileExistsError(output)
counts=Counter()
rows=[]
for row in cohort:
    path=ROOT/row['path']
    old.parse_log(str(path))
    fixed.parse_log(str(path))
    types=set()
    witnesses=[]
    for node in range(4):
        before=old._cached_inboxes.get(node,[])
        # Old replica 0 also contained client replies. All actual node events
        # stay in matching relative order across these two committed versions.
        before=[m for m in before if type(m).__name__!='Reply']
        after=fixed._cached_inboxes.get(node,[])
        assert len(before)==len(after)
        buckets={}
        for a,b in zip(before,after):
            assert type(a).__name__==type(b).__name__
            bucket=buckets.setdefault(a,[])
            for previous in bucket:
                if b!=previous and b.replica_id!=previous.replica_id:
                    types.add(type(b).__name__)
                    if len(witnesses)<2:
                        witnesses.append(dict(node=node,message_type=type(b).__name__,
                            senders=[previous.replica_id,b.replica_id]))
                    break
            bucket.append(b)
    client_replies=sum(len(v) for k,v in fixed._cached_inboxes.items() if isinstance(k,str))
    if types:
        counts['runs_with_old_identity_collision']+=1
        counts['passing_collision_runs' if row['successful'] else 'failing_collision_runs']+=1
        counts.update('collision_type:'+t for t in types)
    if client_replies:
        counts['runs_with_client_replies_previously_in_replica0']+=1
        counts['client_reply_events']+=client_replies
    rows.append(dict(path=row['path'],successful=row['successful'],collision_types=sorted(types),
                     client_replies=client_replies,witnesses=witnesses))
save(output,dict(runs=len(cohort),counts=dict(counts),rows=rows,
    limitation='Collisions show distinct bodies were merged, not that each collision changed a selected predicate.'))
print(json.dumps(dict(counts),indent=2))
