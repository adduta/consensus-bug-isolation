import collections as c
import hashlib
import json
from pathlib import Path
import platform
import subprocess
import time

root = Path('redisraft/runs_2_5')
out = Path(__file__).parent
summary = {'python': platform.python_version(), 'commit': subprocess.check_output(['git','rev-parse','HEAD'], text=True).strip(), 'campaigns': {}}
summary['scope'] = '250 episodes per campaign: 0,100,...,24900; full message filename inventory'
summary['sources'] = {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in (Path(__file__),Path('src/protocols/redisraft.py'),Path('src/analysis/redisraft_grammar.py'),Path('C:/modelfuzz_artifact/redisraft-fuzzing/network.go'))}
start = time.time()
for run in ('run_2', 'run_5'):
    counts = c.Counter()
    examples = {}
    schema = c.defaultdict(set)
    flags = c.Counter()
    def note(key, path, detail):
        counts[key] += 1
        examples.setdefault(key, {'file': str(path), 'detail': detail})
    inventory = sorted((root/run/'0').glob('*.messages.json'))
    counts['inventory_message_files'] = len(inventory)
    missing_ids = sorted(set(range(25000))-{int(p.name.split('.')[0][4:]) for p in inventory})
    # Fixed systematic sample spanning the entire episode-number range.
    files = [root/run/'0'/f'tlc_{i}.messages.json' for i in range(0,25000,100)]
    for number, path in enumerate(files):
        records = json.loads(path.read_bytes())
        counts['message_files'] += 1
        if records is None:
            note('null_message_files',path,None)
            records=[]
        elif not isinstance(records,list):
            raise ValueError(str(path))
        if not records: counts['empty_message_files'] += 1
        sent = {}; delivered = c.Counter(); exact_delivered = c.Counter(); nodes=set(); times=[]; deliveries=[]
        for i,r in enumerate(records):
            counts['records'] += 1
            missing=set(('direction','time_ms','from','to','type','id','data'))-r.keys()
            if missing: note('records_missing_fields',path,sorted(missing))
            d=r['direction']; counts[d] += 1
            counts[d+':'+r['type']] += 1
            schema[r['type']].update((r.get('data') or {}).keys())
            nodes.update((r['from'],r['to'])); times.append(r['time_ms'])
            if d=='send':
                if r['id'] in sent: note('repeated_send_ids',path,{'index':i,'id':r['id']})
                if r['id'] in sent and r['data'] != sent[r['id']]['data']: note('send_id_reused_different_payload',path,{'index':i,'id':r['id']})
                sent[r['id']]=r
            if d=='deliver':
                fingerprint=json.dumps({k:r[k] for k in ('id','from','to','type','data')},sort_keys=True)
                exact_delivered[fingerprint]+=1
                if exact_delivered[fingerprint]>1: counts['repeated_identical_deliveries_ignoring_time']+=1
                deliveries.append(r)
                delivered[r['id']]+=1
                if delivered[r['id']]>1: note('repeated_delivery_records',path,{'index':i,'id':r['id']})
                if r['id'] not in sent: note('deliver_without_preceding_send',path,{'index':i,'id':r['id']})
                elif any(r[k]!=sent[r['id']][k] for k in ('from','to','type','data')):
                    note('send_deliver_payload_mismatch',path,{'index':i,'id':r['id']})
        if any(a>b for a,b in zip(times,times[1:])): note('nonmonotone_time_files',path,None)
        if nodes != {1,2,3}: note('files_missing_participant_nodes',path,sorted(nodes))
        missing_dest={1,2,3}-{r['to'] for r in deliveries}
        if missing_dest: note('files_with_empty_delivery_inbox',path,sorted(missing_dest))
        counts['send_ids_without_deliver'] += len(sent.keys()-delivered.keys())
        if any(v>1 for v in delivered.values()): counts['files_with_repeated_deliveries'] += 1
        status_path=path.with_name(path.name.replace('.messages.json','.status.json'))
        if status_path.exists():
            status=json.loads(status_path.read_bytes()); counts['status_files']+=1
            flags[str((status.get('success'),status.get('redis_bug'),status.get('error')))]+=1
            if not isinstance(status.get('choices'),list): note('status_without_choices_list',status_path,None)
        else: note('missing_status',path,None)
        trace_path=root/run/'tlc_traces'/path.name.replace('.messages.json','.json')
        if trace_path.exists():
            trace=json.loads(trace_path.read_bytes()); counts['trace_files']+=1
            events=(trace.get('event_trace') or {}).get('Events') or []
            evs=[e for e in events if e['Name']=='DeliverMessage']
            counts['trace_deliver_events']+=len(evs)
            if len(evs)!=len(deliveries): note('delivery_count_mismatch_files',path,{'raw':len(deliveries),'trace':len(evs)})
            mapping={'append_entries_request':'MsgApp','append_entries_response':'MsgAppResp','request_vote_request':'MsgVote','request_vote_response':'MsgVoteResp'}
            raw=[(r['from'],r['to'],mapping.get(r['type'],r['type'])) for r in deliveries]
            normalized=[(int(e['Params']['from']),int(e['Params']['to']),e['Params']['type']) for e in evs]
            if raw!=normalized: note('delivery_endpoint_type_order_mismatch_files',path,{'raw_first':raw[:3],'trace_first':normalized[:3]})
        else: note('missing_trace',path,None)
        if not path.with_name(path.name.replace('.messages.json','.log')).exists(): note('missing_log',path,None)
        if (number+1)%50==0: print(run,number+1,round(time.time()-start,1),flush=True)
    summary['campaigns'][run]={'missing_message_episode_ids':missing_ids,'counts':dict(counts),'examples':examples,'payload_schema':{k:sorted(v) for k,v in schema.items()},'status_flags':dict(flags)}
    (out/'summary.json').write_text(json.dumps(summary,indent=2))
summary['elapsed_seconds']=time.time()-start
(out/'summary.json').write_text(json.dumps(summary,indent=2))
print(json.dumps(summary,indent=2))
