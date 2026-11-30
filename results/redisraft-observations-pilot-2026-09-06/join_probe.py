"""Bounded raw/scheduler correspondence check; does not add scoring features."""
import collections
import hashlib
import json
from pathlib import Path

out=Path(__file__).resolve().parent
root=out.parent.parent
data=root/'results/redisraft-runs-2-5-pred-2026-09-06'
selection=json.loads((out/'selection.json').read_text())
ids={i for c in ('run_2','run_5') for i in [i for i in selection if i.startswith(c+'/')][:10]}
names={'append_entries_request':'MsgApp','append_entries_response':'MsgAppResp',
       'request_vote_request':'MsgVote','request_vote_response':'MsgVoteResp'}
counts=collections.Counter()
fields=collections.Counter()
checked=[]
for row in map(json.loads,(data/'manifest.jsonl').open()):
    if row['id'] not in ids:
        continue
    docs={}
    for kind in ('trace.json','messages.json'):
        info=row['available'][kind]
        raw=(root/'redisraft/runs_2_5'/info['member']).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==info['sha256']
        docs[kind]=json.loads(raw)
    events=docs['trace.json']['event_trace']['Events']
    for direction,event_name in [('send','SendMessage'),('deliver','DeliverMessage')]:
        raw_messages=[m for m in docs['messages.json'] if m['direction']==direction]
        normalized=[e['Params'] for e in events if e['Name']==event_name]
        assert len(raw_messages)==len(normalized),(row['id'],direction,'count mismatch')
        for raw,n in zip(raw_messages,normalized,strict=True):
            body=raw['data']
            assert (raw['from'],raw['to'],names[raw['type']],body['term'])==(n['from'],n['to'],n['type'],n['term'])
            mapping={'append_entries_request':dict(prev_log_idx='index',prev_log_term='log_term',leader_commit='commit'),
                     'append_entries_response':dict(current_idx='index'),
                     'request_vote_request':dict(last_log_idx='index',last_log_term='log_term'),
                     'request_vote_response':{}}[raw['type']]
            for source,target in mapping.items():
                assert body[source]==n[target],(row['id'],source,'field mismatch')
            if raw['type']=='append_entries_request':
                kept=[e for e in body['entries'] if e.get('data') and 'term' in e]
                assert [e['term'] for e in kept]==[e['Term'] for e in n['entries']]
            if raw['type'].endswith('response'):
                field='success' if raw['type']=='append_entries_response' else 'vote_granted'
                assert (int(body[field])==0)==n['reject']
            counts[direction+'/'+raw['type']]+=1
            if 'prevote' in body:
                fields[raw['type']+'/prevote='+str(body['prevote'])]+=1
    checked.append(row['id'])
assert set(checked)==ids
result=dict(status='passed',episodes=checked,matched_records=dict(counts),prevote_values=dict(fields),
    scope='First 10 sampled episodes per campaign; order/envelope/common fields and filtered entry terms checked. No score computation or feature change. Not a full-corpus identity guarantee.',
    script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
(out/'join-probe.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))
