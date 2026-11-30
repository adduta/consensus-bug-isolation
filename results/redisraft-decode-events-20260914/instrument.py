"""Extend the frozen v4 overlay; original artifact and previous experiment stay immutable."""
import difflib
import hashlib
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
PREVIOUS = BASE.parent / 'redisraft-local-events-20260913'
SOURCE = Path('C:/modelfuzz_artifact')
RR = 'redis-instrumented/redisraft/'


def replace(text, old, new):
    assert text.count(old) == 1, (old, text.count(old))
    return text.replace(old, new)


def wrapper(text):
    return text + r'''
/* Thread-local dynamic scope: 0 other, 1 restoration, 2 application.
 * No bug IDs, crash checks, extra log reads, or PRED sites are introduced. */
static __thread int rr_local_context;
int rr_observe_context(int next) {
    int previous = rr_local_context;
    rr_local_context = next;
    return previous;
}
int rr_observe_current_context(void) { return rr_local_context; }
void rr_observe_detail(void *context, int operation, int phase, long target,
                       long outcome, unsigned long call_id, unsigned long read_id) {
    RedisRaftCtx *rr = context;
    if (!rr_observe_local_enabled(context) || !rr->log.pages[0]) return;
    LogPage *p0 = rr->log.pages[0], *p1 = rr->log.pages[1];
    /* Scalar access only. In particular, never call the asserting first-entry accessor. */
    long index = (long) (p1 ? p1->index : p0->index);
    long first = (long) p0->prev_log_idx + 1;
    long count = (long) p0->num_entries + (p1 ? (long) p1->num_entries : 0);
    char body[640];
    int length = snprintf(body, sizeof(body),
        "{\"operation\":%d,\"phase\":%d,\"index\":%ld,\"term\":%ld,"
        "\"commit\":%ld,\"applied\":%ld,\"target\":%ld,\"context\":%d,"
        "\"outcome\":%ld,\"first\":%ld,\"count\":%ld,\"call_id\":%lu,\"read_id\":%lu}",
        operation, phase, index, (long) raft_get_current_term(rr->raft),
        (long) raft_get_commit_idx(rr->raft), (long) raft_get_last_applied_idx(rr->raft),
        target, rr_local_context, outcome, first, count, call_id, read_id);
    if (length < 0 || (size_t) length >= sizeof(body) ||
        redis_test_record_local(rr->test_network_wrapper->client, body, (size_t) length) != 0) {
        fprintf(stderr, "RR_RECEIPT_ERROR: detailed local event handoff failed\n");
        _exit(125);
    }
}
'''


def raft(text):
    text = replace(text, 'static void observe_local_boundary(',
        'extern int rr_observe_context(int) __attribute__((weak));\n'
        'extern void rr_observe_detail(void*, int, int, long, long, unsigned long, unsigned long) __attribute__((weak));\n'
        'static void observe_local_boundary(')
    for name, context in [('raft_restore_log', 1), ('raft_apply_entry', 2)]:
        text = replace(text, f'int {name}(raft_server_t *me) {{',
            f'int {name}(raft_server_t *me) {{\n'
            f'    int previous_context = rr_observe_context ? rr_observe_context({context}) : 0;')
        needle = f'    int result = {name}_observed_body(me);'
        if context == 1:
            text = replace(text, needle, needle + '\n'
                '    if (rr_observe_detail) rr_observe_detail(me->udata, 4, 1, -1, result, 0, 0);')
        op = 2 if context == 1 else 3
        text = replace(text, f'    observe_local_boundary(me, {op}, 1);',
            f'    observe_local_boundary(me, {op}, 1);\n'
            '    if (rr_observe_context) rr_observe_context(previous_context);')
    return text


def log(text):
    declarations = r'''
extern int rr_observe_local_enabled(void*);
extern void rr_observe_detail(void*, int, int, long, long, unsigned long, unsigned long);
static unsigned long rr_detail_counter;
static __thread unsigned long rr_active_read;
static __thread long rr_read_target = -1;
static unsigned long rr_next_detail_id(void) {
    return __atomic_add_fetch(&rr_detail_counter, 1, __ATOMIC_RELAXED);
}
'''
    text = replace(text, 'static const int ENTRY_CACHE_INIT_SIZE', declarations + '\nstatic const int ENTRY_CACHE_INIT_SIZE')
    text = replace(text, 'raft_entry_t *LogGet(Log *log, raft_index_t idx)\n{', r'''
static raft_entry_t *LogGetObservedBody(Log *log, raft_index_t idx);
raft_entry_t *LogGet(Log *log, raft_index_t idx) {
    int enabled = log == &redis_raft.log && rr_observe_local_enabled(&redis_raft);
    unsigned long saved_read = rr_active_read;
    long saved_target = rr_read_target;
    if (enabled) {
        rr_active_read = rr_next_detail_id(); rr_read_target = idx;
        rr_observe_detail(&redis_raft, 5, 0, idx, -1, rr_active_read, rr_active_read);
    }
    raft_entry_t *entry = LogGetObservedBody(log, idx);
    if (enabled) {
        rr_observe_detail(&redis_raft, 5, 1, idx, entry != NULL, rr_active_read, rr_active_read);
        rr_active_read = saved_read; rr_read_target = saved_target;
    }
    return entry;
}
static raft_entry_t *LogGetObservedBody(Log *log, raft_index_t idx)
{''')
    text = replace(text, 'static raft_entry_t *pageReadEntry(LogPage *p, long *read_crc)\n{', r'''
static raft_entry_t *pageReadEntryObservedBody(LogPage *p, long *read_crc);
static raft_entry_t *pageReadEntry(LogPage *p, long *read_crc) {
    int enabled = rr_observe_local_enabled(&redis_raft) &&
        (p == redis_raft.log.pages[0] || p == redis_raft.log.pages[1]);
    unsigned long id = enabled ? rr_next_detail_id() : 0;
    if (enabled) rr_observe_detail(&redis_raft, 6, 0, rr_read_target, -1, id, rr_active_read);
    raft_entry_t *entry = pageReadEntryObservedBody(p, read_crc);
    if (enabled) rr_observe_detail(&redis_raft, 6, 1, rr_read_target, entry != NULL, id, rr_active_read);
    return entry;
}
static raft_entry_t *pageReadEntryObservedBody(LogPage *p, long *read_crc)
{''')
    return text


def main():
    changes = {}
    patch = ''
    for path in sorted((PREVIOUS/'overlay-final').rglob('*')):
        if not path.is_file():
            continue
        relative = path.relative_to(PREVIOUS/'overlay-final').as_posix()
        before = path.read_text(encoding='utf-8')
        updated = before
        if relative.endswith('/receipts.c'):
            updated = replace(updated, '#define RECEIPT_SCHEMA_VERSION 4', '#define RECEIPT_SCHEMA_VERSION 5')
        elif relative.endswith('/receipts.go'):
            updated = replace(updated, 'receiptSchemaVersion = 4', 'receiptSchemaVersion = 5')
            updated = replace(updated, 'append_restore_apply_boundaries', 'append_restore_apply_read_decode_v1')
        elif relative.endswith('/test_network_wrapper.c'):
            updated = wrapper(updated)
        elif relative.endswith('/raft_server.c'):
            updated = raft(updated)
        elif relative.endswith('/log.c'):
            updated = log(updated)
        dest = BASE/'overlay-final'/relative
        dest.parent.mkdir(parents=True, exist_ok=True)
        with dest.open('x', encoding='utf-8', newline='\n') as stream:
            stream.write(updated)
        changes[relative] = dict(original_sha256=hashlib.sha256((SOURCE/relative).read_bytes()).hexdigest(),
            previous_overlay_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
            overlay_sha256=hashlib.sha256(dest.read_bytes()).hexdigest())
        patch += ''.join(difflib.unified_diff(before.splitlines(True), updated.splitlines(True),
            fromfile='v4/'+relative, tofile='v5/'+relative))
    (BASE/'instrumentation.patch').write_text(patch, encoding='utf-8')
    (BASE/'overlay-provenance.json').write_text(json.dumps(changes, indent=2)+'\n')
    print('Created', len(changes), 'overlays')


if __name__ == '__main__':
    main()
