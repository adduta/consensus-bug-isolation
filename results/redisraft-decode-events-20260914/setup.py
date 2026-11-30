"""Freeze prior runners and generate the versioned v5 adapter without modifying v4."""
from pathlib import Path
import hashlib
import json

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]
OLD = BASE.parent/'redisraft-local-events-20260913'
provenance = {}


def write(name, source, transform=lambda text: text):
    original = source.read_text(encoding='utf-8')
    content = transform(original)
    with (BASE/name).open('x', encoding='utf-8', newline='\n') as stream:
        stream.write(content)
    provenance[name] = dict(source=str(source), source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
        generated_sha256=hashlib.sha256((BASE/name).read_bytes()).hexdigest())


def protocol(text):
    text = text.replace('from .redisraft import', 'from src.protocols.redisraft import')
    text = text.replace('from .redisraft_receipts import', 'from src.protocols.redisraft_receipts import')
    text = text.replace('schema_version=4', 'schema_version=5').replace('schema-v4', 'schema-v5')
    text = text.replace('append_restore_apply_boundaries', 'append_restore_apply_read_decode_v1')
    text = text.replace("        self.peers=", "        for name in ('target','context','outcome','first','count','call_id','read_id'):\n            if name in local:setattr(self,name,local[name])\n        self.peers=")
    text = text.replace('LOCAL_TYPES={1:LogPersist,2:LogRestore,3:LogApply}', '''class RestoreResult(LocalState):
    pass
class LogRead(LocalState):
    pass
class LogDecode(LocalState):
    pass
LOCAL_TYPES={1:LogPersist,2:LogRestore,3:LogApply,4:RestoreResult,5:LogRead,6:LogDecode}
BASE_FIELDS={'operation','phase','index','term','commit','applied'}
DETAIL_FIELDS=BASE_FIELDS|{'target','context','outcome','first','count','call_id','read_id'}
''')
    start = text.index('class LocalNetworkProtocol(')
    end = text.index('\ndef read_local_events(', start)
    text = text[:start]+'''class LocalNetworkProtocol(ReceiverProtocol):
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

''' + text[end:]
    text = text.replace("set(event)!={'operation','phase','index','term','commit','applied'}",
        "set(event)!=(DETAIL_FIELDS if event.get('operation',0) in (4,5,6) else BASE_FIELDS)")
    text = text.replace('                    if include_local:stream.append(LOCAL_TYPES[event[\'operation\']](row))', '''                    op=event['operation']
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
                    stream.append(LOCAL_TYPES[op](row))''')
    # The finalized reader source is snapshotted for analysis. Call linkage
    # validation below is stored independently for deterministic regeneration.
    text = text.replace('    return streams\n',
        '    validate_calls(streams)\n'
        '    return streams if include_local else {key:[e for e in events if not isinstance(e,LocalState)]\n'
        '                                         for key,events in streams.items()}\n')
    text += (BASE/'call_validation.txt').read_text()
    return text


def runner(text):
    text = text.replace('from src.protocols.redisraft_local_events import (', 'from local_v5 import (')
    begin = text.index('class RestorationApplicationProtocol(')
    end = text.index('\nrunner.read_receipts = reader', begin)
    text = text[:begin]+'''runner.ReceiverProtocol = LocalNetworkProtocol if MODE == 'network' else LocalAugmentedProtocol

def reader(directory, iteration, hashes):
    streams = read_local_events(directory, iteration, hashes)
    allowed = {'LogRestore'} if MODE == 'network' else {'LogRestore','RestoreResult','LogRead','LogDecode'}
    return {key:[event for event in events if not hasattr(event,'phase') or type(event).__name__ in allowed]
            for key,events in streams.items()}
''' + text[end:]
    return text.replace('Schema-v4', 'Schema-v5').replace("'network-only' if MODE == 'network' else 'network+restoration+application'",
        "'network+restoration' if MODE == 'network' else 'network+restoration+restore-result+read+decode'")


write('local_v5.py', ROOT/'src/protocols/redisraft_local_events.py', protocol)
write('run_local_capture.py', OLD/'run_local_capture.py', runner)
write('prepare_pilot.py', OLD/'prepare_pilot.py', lambda t:t.replace('from src.protocols.redisraft_local_events import',
    'from local_v5 import').replace('schema=4', 'schema=5').replace('schema-v4','schema-v5'))
write('collect_timed.py', OLD/'collect_timed.py', lambda t:t.replace('schema=4','schema=5'))
write('build.py', OLD/'build.py')
write('transport_test.c', OLD/'transport_test.c')
write('transport_test.py', OLD/'transport_test.py', lambda t:t.replace(r'\x04',r'\x05'))
write('local_collector_test.go', OLD/'local_collector_test.go', lambda t:t.replace('SchemaVersion!=4','SchemaVersion!=5')
    .replace('"operation":2,"phase":0,"index":3,"term":2,"commit":2,"applied":1',
        '"operation":5,"phase":0,"index":3,"term":2,"commit":2,"applied":1,"target":2,"context":1,"outcome":-1,"first":1,"count":3,"call_id":1,"read_id":1')
    .replace('"operation":2,"phase":1,"index":3,"term":2,"commit":2,"applied":1',
        '"operation":5,"phase":1,"index":3,"term":2,"commit":2,"applied":1,"target":2,"context":1,"outcome":1,"first":1,"count":3,"call_id":1,"read_id":1'))
(BASE/'runner-provenance.json').write_text(json.dumps(provenance,indent=2)+'\n')
print('Generated',len(provenance),'versioned files')
