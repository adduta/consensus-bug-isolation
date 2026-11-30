"""Post-run equivalence and added-send schema checks, without changing scores."""
import hashlib
import json
from pathlib import Path
from scripts.rq2_compatibility import errors
from src.protocols.redisraft import _node_id

out=Path(__file__).resolve().parent
root=out.parent.parent
def read(path):
    return json.loads(path.read_text())
ids=set(read(out/'selection.json'))
checked=0
send_count=0
for row in map(json.loads,(root/'results/redisraft-runs-2-5-pred-2026-09-06/manifest.jsonl').open()):
    if row['id'] not in ids:
        continue
    info=row['available']['trace.json']
    raw=(root/'redisraft/runs_2_5'/info['member']).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==info['sha256']
    events=json.loads(raw)['event_trace']['Events']
    sends=[dict(e,Name='DeliverMessage') for e in events if e['Name']=='SendMessage']
    assert not errors(sends),row['id']
    for e in sends:
        _node_id(e['Params']['from'])
        _node_id(e['Params']['to'])
    send_count+=len(sends)
    checked+=1
assert checked==len(ids)
for cohort in ('pooled','run_2','run_5'):
    base=read(out/cohort/'baseline/isolation-groups.json')
    assert all(read(out/cohort/v/'isolation-groups.json')==base for v in ('lifecycle','payload'))
    assert read(out/cohort/'sends/isolation-groups.json')==read(out/cohort/'combined/isolation-groups.json')
census=read(out/'census.json')
mapping={'append_entries_request':'MsgApp','append_entries_response':'MsgAppResp',
         'request_vote_request':'MsgVote','request_vote_response':'MsgVoteResp'}
discrepancies=[]
for c,a in census.items():
    for direction,event in [('send','SendMessage'),('deliver','DeliverMessage')]:
        for wire,normalized in mapping.items():
            raw_count=a['wire_types'][direction+'/'+wire]
            normalized_count=a['events'][event+'/'+normalized]
            if raw_count!=normalized_count:
                discrepancies.append(dict(campaign=c,direction=direction,type=wire,raw=raw_count,normalized=normalized_count))
result=dict(status='input_discrepancy_detected' if discrepancies else 'passed',schema_checked_sample_episodes=checked,schema_checked_send_events=send_count,
    group_equivalence='Lifecycle and payload equal baseline; combined equals sends, in all three cohorts.',
    full_census_direction_type_counts_match=not discrepancies,discrepancies=discrepancies,
    script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
(out/'verification.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result,indent=2))
