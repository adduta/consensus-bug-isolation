"""Schema-v4 network handoffs and generic local operation boundaries.

No changes to schema-v3 inputs or the statistical backend. Snapshot index is the
current log index; commit/applied are Raft scalar indices. Phase 0/1 is entry/exit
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


LOCAL_TYPES={1:LogPersist,2:LogRestore,3:LogApply}


class LocalNetworkProtocol(ReceiverProtocol):
    CACHE_VERSION='v4-network-projection-v1'


class LocalAugmentedProtocol(LocalNetworkProtocol):
    CACHE_VERSION='v4-network-local-boundaries-v1'
    def get_predicate_thresholds(self,left_type):
        if left_type in LOCAL_TYPES.values():return (1,)
        return super().get_predicate_thresholds(left_type)
    def get_fields(self):
        fields=super().get_fields()
        for cls in LOCAL_TYPES.values():
            fields.extend((cls,name,kind) for name,kind in
                          [('index','log_index'),('term','term'),('commit','log_index'),
                           ('applied','log_index'),('phase','flags')])
        return fields


def read_local_events(directory,iteration,expected_hashes,include_local=True):
    directory=Path(directory)
    if list(directory.rglob('*.error')):raise ValueError('Local/receipt logger error marker')
    actual={p.name for p in directory.glob('*.jsonl')}|{'manifest.json'}
    if actual!=set(expected_hashes):raise ValueError('Unified-event inventory mismatch')
    raw={name:(directory/name).read_bytes() for name in actual}
    for name,data in raw.items():
        if hashlib.sha256(data).hexdigest()!=expected_hashes[name]:raise ValueError(f'Hash mismatch: {name}')
    manifest=load_json(raw['manifest.json'])
    expected=dict(schema_version=4,iteration=iteration,benchmark='tlc',finalized=True,
                  boundary='serialized_network_local_handoff',writer='external-harness-collector',
                  transport='unix-seqpacket',flush_policy='collector-close-fsync',
                  invariant='inbox_visibility_implies_completed_receipt_handoff',
                  local_events='append_restore_apply_boundaries',sequence_lock='shared_receipt_mutex')
    if any(type(manifest.get(k)) is not type(v) or manifest[k]!=v for k,v in expected.items()):
        raise ValueError('Invalid schema-v4 manifest')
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
                fixed=dict(schema_version=4,node=node,boot=boot,pid=pid,receive_seq=seq)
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
                    if not isinstance(event,dict) or set(event)!={'operation','phase','index','term','commit','applied'}:
                        raise ValueError('Invalid local field schema')
                    if any(type(v) is not int for v in event.values()):raise ValueError('Non-integer local state')
                    if event['operation'] not in LOCAL_TYPES or event['phase'] not in (0,1):
                        raise ValueError('Invalid local operation/phase')
                    if include_local:stream.append(LOCAL_TYPES[event['operation']](row))
                else:raise ValueError('Unknown event kind')
    return streams
