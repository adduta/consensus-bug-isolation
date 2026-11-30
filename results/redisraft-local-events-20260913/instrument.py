"""Create an auditable source overlay; never edit the original artifact checkout."""
import difflib
import hashlib
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
SOURCE = Path('C:/modelfuzz_artifact')
RR = 'redis-instrumented/redisraft/'
changes = {}

def edit(relative, transform):
    original = (SOURCE/relative).read_text(encoding='utf-8')
    updated = transform(original)
    assert updated != original, relative
    path = BASE/'overlay-final'/relative
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('x',encoding='utf-8',newline='\n') as stream:
        stream.write(updated)
    changes[relative] = dict(original_sha256=hashlib.sha256((SOURCE/relative).read_bytes()).hexdigest(),
                             overlay_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    return ''.join(difflib.unified_diff(original.splitlines(True),updated.splitlines(True),
                                      fromfile='a/'+relative,tofile='b/'+relative))

def replace(text, old, new):
    assert text.count(old)==1, (old,text.count(old))
    return text.replace(old,new)

def network_header(text):
    text=replace(text,'    int receipt_error;','    int receipt_error;\n    pthread_mutex_t receipt_mutex;')
    return replace(text,'void redis_test_receipts_close(redis_test_client*);',
        'void redis_test_receipts_close(redis_test_client*);\nint redis_test_record_local(redis_test_client*, const char*, size_t);')

def transport(text):
    text=replace(text,'#define RECEIPT_SCHEMA_VERSION 3','#define RECEIPT_SCHEMA_VERSION 4')
    text=replace(text,'    uint64_t receive_seq = c->receipt_seq + 1;',
        '    pthread_mutex_lock(&c->receipt_mutex);\n    uint64_t receive_seq = c->receipt_seq + 1;')
    text=replace(text,'receive_seq, body, body_len) != 0) return -1;',
        'receive_seq, body, body_len) != 0) {\n        pthread_mutex_unlock(&c->receipt_mutex);\n        return -1;\n    }')
    text=replace(text,'    c->receipt_seq = receive_seq;\n    return 0;',
        '    c->receipt_seq = receive_seq;\n    pthread_mutex_unlock(&c->receipt_mutex);\n    return 0;')
    text=replace(text,'    c->receipt_fd = -1;\n    c->receipt_seq = 0;',
        '    c->receipt_fd = -1;\n    int lock_error = pthread_mutex_init(&c->receipt_mutex, NULL);\n    if (lock_error) { errno = lock_error; return -1; }\n    c->receipt_seq = 0;')
    text += '''
/* Shared sequence and lock with network receipts. No receiver-queue lock is
 * acquired here: lock order is queue -> receipt, never receipt -> queue. */
int redis_test_record_local(redis_test_client* c, const char* body, size_t length) {
    if (c->receipt_fd < 0) return 0;
    pthread_mutex_lock(&c->receipt_mutex);
    uint64_t seq = c->receipt_seq + 1;
    int result = receipt_handoff(c, 2, seq, body, length);
    if (result == 0) c->receipt_seq = seq;
    pthread_mutex_unlock(&c->receipt_mutex);
    return result;
}
'''
    return text

def collector(text):
    text=replace(text,'receiptSchemaVersion = 3','receiptSchemaVersion = 4')
    text=replace(text,'\tMessage       json.RawMessage `json:"message,omitempty"`',
        '\tMessage       json.RawMessage `json:"message,omitempty"`\n\tLocal         json.RawMessage `json:"local,omitempty"`')
    text=replace(text,'} else if event != 1 || bodyLen == 0', '} else if (event != 1 && event != 2) || bodyLen == 0')
    text=replace(text,'\t\t} else {\n\t\t\trow.Event = "message_received"\n',
        '\t\t} else if event == 2 {\n\t\t\trow.Event = "local_state"\n\t\t\trow.Local = append(json.RawMessage(nil), packet[receiptHeaderSize:n]...)\n\t\t} else {\n\t\t\trow.Event = "message_received"\n')
    text=replace(text,'"boundary": "pre_enqueue_receipt_handoff",',
        '"boundary": "serialized_network_local_handoff",')
    text=replace(text,'"invariant": "inbox_visibility_implies_completed_receipt_handoff",',
        '"invariant": "inbox_visibility_implies_completed_receipt_handoff",\n\t\t"local_events": "append_restore_apply_boundaries",\n\t\t"sequence_lock": "shared_receipt_mutex",')
    return text

def wrapper(text):
    return text + '''
/* Generic operation-boundary observation. Read scalar state only: never read
 * a log entry, call a diagnostic function, or encode a failure/bug label. */
int rr_observe_local_enabled(void *context) {
    RedisRaftCtx *rr = context;
    return rr && rr->test_network_wrapper && rr->test_network_wrapper->client &&
           rr->test_network_wrapper->client->receipt_fd >= 0 && rr->raft;
}
void rr_observe_local(void *context, int operation, int phase,
                      long index, long term, long commit, long applied) {
    RedisRaftCtx *rr = context;
    if (!rr_observe_local_enabled(context)) return;
    redis_test_client *client = rr->test_network_wrapper->client;
    if (!client || client->receipt_fd < 0) return;
    char body[320];
    int length = snprintf(body, sizeof(body),
        "{\\\"operation\\\":%d,\\\"phase\\\":%d,\\\"index\\\":%ld,\\\"term\\\":%ld,\\\"commit\\\":%ld,\\\"applied\\\":%ld}",
        operation, phase, index, term, commit, applied);
    if (length < 0 || (size_t) length >= sizeof(body) ||
            redis_test_record_local(client, body, (size_t) length) != 0) {
        /* Fail closed; the collector/runner reject this measurement. */
        fprintf(stderr, "RR_RECEIPT_ERROR: local event handoff failed\\n");
        _exit(125);
    }
}
'''

def raft_library(text):
    declaration='''
/* Optional observer supplied by RedisRaft; standalone raft builds need none. */
extern void rr_observe_local(void*, int, int, long, long, long, long) __attribute__((weak));
extern int rr_observe_local_enabled(void*) __attribute__((weak));
static void observe_local_boundary(raft_server_t *me, int operation, int phase) {
    if (rr_observe_local && rr_observe_local_enabled && rr_observe_local_enabled(me->udata))
        rr_observe_local(me->udata, operation, phase,
        (long) raft_get_current_idx(me), (long) me->current_term,
        (long) me->commit_idx, (long) me->last_applied_idx);
}
'''
    text=replace(text,'#include "raft_private.h"','#include "raft_private.h"\n'+declaration)
    for name,op in [('raft_apply_entry',3),('raft_restore_log',2)]:
        import re
        pattern=r'int '+name+r'\(raft_server_t\s*\*\s*me\)\n\{'
        matches=list(re.finditer(pattern,text));assert len(matches)==1
        match=matches[0]
        head=f'''static int {name}_observed_body(raft_server_t *me);
int {name}(raft_server_t *me) {{
    observe_local_boundary(me, {op}, 0);
    int result = {name}_observed_body(me);
    observe_local_boundary(me, {op}, 1);
    return result;
}}
static int {name}_observed_body(raft_server_t *me)
{{'''
        text=text[:match.start()]+head+text[match.end():]
    return text

def log_impl(text):
    header='''extern void rr_observe_local(void*, int, int, long, long, long, long);
extern int rr_observe_local_enabled(void*);
static int logImplAppendObservedBody(void *arg, raft_entry_t *ety);
static int logImplAppend(void *arg, raft_entry_t *ety) {
    RedisRaftCtx *rr = arg;
    if (rr_observe_local_enabled(rr)) rr_observe_local(rr, 1, 0, (long) LogCurrentIdx(&rr->log),
        (long) raft_get_current_term(rr->raft), (long) raft_get_commit_idx(rr->raft),
        (long) raft_get_last_applied_idx(rr->raft));
    int result = logImplAppendObservedBody(arg, ety);
    if (rr_observe_local_enabled(rr)) rr_observe_local(rr, 1, 1, (long) LogCurrentIdx(&rr->log),
        (long) raft_get_current_term(rr->raft), (long) raft_get_commit_idx(rr->raft),
        (long) raft_get_last_applied_idx(rr->raft));
    return result;
}
static int logImplAppendObservedBody(void *arg, raft_entry_t *ety)
{'''
    return replace(text,'static int logImplAppend(void *arg, raft_entry_t *ety)\n{',header)

patch=''
for relative,fn in [(RR+'deps/test_network/network.h',network_header),
                    (RR+'deps/test_network/receipts.c',transport),
                    ('redisraft-fuzzing/receipts.go',collector),
                    (RR+'src/test_network_wrapper.c',wrapper),
                    (RR+'deps/raft/src/raft_server.c',raft_library),
                    (RR+'src/log.c',log_impl)]:
    patch += edit(relative,fn)
(BASE/'instrumentation.patch').write_text(patch,encoding='utf-8')
(BASE/'overlay-provenance.json').write_text(json.dumps(changes,indent=2)+'\n')
print('Created',len(changes),'source overlays')
