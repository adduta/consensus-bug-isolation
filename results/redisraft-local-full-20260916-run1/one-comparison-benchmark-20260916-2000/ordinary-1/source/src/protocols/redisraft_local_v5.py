"""Schema-v5 network handoffs and restoration/read/decode observations.

No changes to schema-v3 inputs or the statistical backend. The index field is
the current log index; commit/applied are Raft scalar indices. Phase 0/1 is entry/exit
of an operation, not a success/failure label. Before/after pairs may be absent if
the process dies; no event pairs cross boots. Handoff order is not handler order.
"""
import hashlib
from pathlib import Path

from .redisraft import _node_id
from .redisraft_receipts import ReceiverProtocol, load_json, receipt_message


class LocalState:
    def __init__(self,row):
        local=row['local']
        self.index=local['index'];self.term=local['term'];self.commit=local['commit']
        self.applied=local['applied'];self.phase=local['phase']
        for name in ('target','context','outcome','first','count','call_id','read_id'):
            if name in local:setattr(self,name,local[name])
        self.peers={_node_id(row['node'])}
        self.identity=(type(self),row['node'],row['boot'],row['receive_seq'])
        self.raw_event=row
    def __hash__(self):
        return hash(self.identity)
    def __eq__(self,other):
        return type(self) is type(other) and self.identity==other.identity
    def __str__(self):
        return f'{type(self).__name__}(phase={self.phase},index={self.index},term={self.term},commit={self.commit},applied={self.applied})'


class LogPersist(LocalState):
    pass


class LogRestore(LocalState):
    pass


class LogApply(LocalState):
    pass


class RestoreResult(LocalState):
    pass
class LogRead(LocalState):
    pass
class LogDecode(LocalState):
    pass
LOCAL_TYPES={1:LogPersist,2:LogRestore,3:LogApply,4:RestoreResult,5:LogRead,6:LogDecode}
BASE_FIELDS={'operation','phase','index','term','commit','applied'}
DETAIL_FIELDS=BASE_FIELDS|{'target','context','outcome','first','count','call_id','read_id'}



class LocalNetworkProtocol(ReceiverProtocol):
    """Control: network plus the original LogRestore observations."""
    CACHE_VERSION='v5-network-restoration-control-v1'
    def get_predicate_thresholds(self,left_type):
        if left_type in LOCAL_TYPES.values():return (1,)
        return super().get_predicate_thresholds(left_type)
    def get_fields(self):
        return super().get_fields()+[(LogRestore,n,k) for n,k in
            [('index','log_index'),('term','term'),('commit','log_index'),
             ('applied','log_index'),('phase','flags')]]

class LocalAugmentedProtocol(LocalNetworkProtocol):
    CACHE_VERSION='v5-network-restoration-read-decode-v1'
    def get_fields(self):
        fields=super().get_fields()
        for cls in (RestoreResult,LogRead,LogDecode):
            fields.extend((cls,n,k) for n,k in [('index','log_index'),('term','term'),
                ('commit','log_index'),('applied','log_index')])
            if cls is RestoreResult:
                fields.extend((cls,n,k) for n,k in
                    [('first','log_index'),('count','count'),('outcome','action')])
            else:
                fields.extend((cls,n,k) for n,k in [('target','log_index'),('phase','flags'),
                    ('context','op'),('outcome','op_second')])
        return fields


def project_local_events(streams, view):
    """Validate complete recordings before selecting the requested vocabulary.

    Linkage IDs remain validation-only. No pairs cross node or boot boundaries;
    SchedulerGrammar.evaluate_streams applies the shared evaluator separately.
    """
    if view not in ('restoration', 'read-decode'):
        raise ValueError('Unknown local-event view')
    allowed = (LogRestore,) if view == 'restoration' else (LogRestore, RestoreResult, LogRead, LogDecode)
    return {key: [event for event in stream
                  if not isinstance(event, LocalState) or isinstance(event, allowed)]
            for key, stream in streams.items()}


def read_local_events(directory,iteration,expected_hashes,include_local=True):
    directory=Path(directory)
    if list(directory.rglob('*.error')):raise ValueError('Local/receipt logger error marker')
    actual={p.name for p in directory.glob('*.jsonl')}|{'manifest.json'}
    if actual!=set(expected_hashes):raise ValueError('Unified-event inventory mismatch')
    raw={name:(directory/name).read_bytes() for name in actual}
    for name,data in raw.items():
        if hashlib.sha256(data).hexdigest()!=expected_hashes[name]:raise ValueError(f'Hash mismatch: {name}')
    manifest=load_json(raw['manifest.json'])
    expected=dict(schema_version=5,iteration=iteration,benchmark='tlc',finalized=True,
                  boundary='serialized_network_local_handoff',writer='external-harness-collector',
                  transport='unix-seqpacket',flush_policy='collector-close-fsync',
                  invariant='inbox_visibility_implies_completed_receipt_handoff',
                  local_events='append_restore_apply_read_decode_v1',sequence_lock='shared_receipt_mutex')
    if any(type(manifest.get(k)) is not type(v) or manifest[k]!=v for k,v in expected.items()):
        raise ValueError('Invalid schema-v5 manifest')
    boots=manifest['node_boots']
    if set(boots)!={'1','2','3'} or any(type(v) is not int or v<1 for v in boots.values()):
        raise ValueError('Invalid boot inventory')
    allowed={f'node_{node}_boot_{boot}.jsonl' for node,n in boots.items() for boot in range(1,n+1)}
    if not actual-{'manifest.json'}<=allowed:raise ValueError('Extra lifetime stream')
    streams={}
    for node,n in sorted(boots.items()):
        for boot in range(1,n+1):
            name=f'node_{node}_boot_{boot}.jsonl'
            stream=streams[_node_id(node),boot]=[]
            if name not in raw:continue
            if not raw[name] or not raw[name].endswith(b'\n'):raise ValueError('Truncated stream')
            rows=[load_json(line) for line in raw[name].splitlines()]
            pid=rows[0].get('pid')
            if type(pid) is not int or pid<1:raise ValueError('Invalid PID')
            for seq,row in enumerate(rows):
                fixed=dict(schema_version=5,node=node,boot=boot,pid=pid,receive_seq=seq)
                if any(type(row.get(k)) is not type(v) or row[k]!=v for k,v in fixed.items()):
                    raise ValueError('Noncontiguous sequence or changed lifetime')
                if seq==0:
                    if row.get('event')!='process_start' or 'message' in row or 'local' in row:
                        raise ValueError('Missing clean process-start marker')
                elif row.get('event')=='message_received':
                    if 'local' in row:raise ValueError('Mixed payloads')
                    envelope=row['message']
                    if (not isinstance(envelope,dict) or
                        any(not isinstance(envelope.get(k),str) for k in ('from','to','id','type','data')) or
                        envelope['to']!=node or envelope['from'] not in boots):raise ValueError('Invalid envelope')
                    stream.append(receipt_message(row))
                elif row.get('event')=='local_state':
                    if 'message' in row:raise ValueError('Mixed payloads')
                    event=row['local']
                    if not isinstance(event,dict) or set(event)!=(DETAIL_FIELDS if event.get('operation',0) in (4,5,6) else BASE_FIELDS):
                        raise ValueError('Invalid local field schema')
                    if any(type(v) is not int for v in event.values()):raise ValueError('Non-integer local state')
                    if event['operation'] not in LOCAL_TYPES or event['phase'] not in (0,1):
                        raise ValueError('Invalid local operation/phase')
                    op=event['operation']
                    if op in (4,5,6):
                        if event['context'] not in (0,1,2):raise ValueError('Invalid operation context')
                        if event['call_id']<0 or event['read_id']<0:raise ValueError('Invalid call identity')
                        if op==4 and (event['phase']!=1 or event['context']!=1 or event['call_id']!=0 or event['read_id']!=0):
                            raise ValueError('Invalid restoration result')
                        if op in (5,6):
                            if event['call_id']==0:raise ValueError('Missing call identity')
                            if event['outcome'] not in ((-1,) if event['phase']==0 else (0,1)):
                                raise ValueError('Invalid read/decode outcome')
                            if op==5 and event['read_id']!=event['call_id']:raise ValueError('Invalid read identity')
                    stream.append(LOCAL_TYPES[op](row))
                else:raise ValueError('Unknown event kind')
    validate_calls(streams)
    return streams if include_local else {key:[e for e in events if not isinstance(e,LocalState)]
                                         for key,events in streams.items()}


def validate_calls(streams):
    """Check call linkage; an unfinished call is allowed when a node is killed."""
    for stream in streams.values():
        started = {}
        finished = set()
        for event in stream:
            if not isinstance(event, (LogRead, LogDecode)):
                continue
            key = event.call_id
            signature = (type(event), event.target, event.context, event.read_id)
            if event.phase == 0:
                if key in started:
                    raise ValueError('Reused local call identity')
                if isinstance(event, LogDecode) and event.read_id:
                    parent = started.get(event.read_id)
                    if parent != (LogRead, event.target, event.context, event.read_id) or event.read_id in finished:
                        raise ValueError('Decode has no active matching read')
                started[key] = signature
            else:
                if started.get(key) != signature or key in finished:
                    raise ValueError('Return has no matching unique attempt')
                finished.add(key)
