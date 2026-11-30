"""Stage 1: concrete scenario evidence, independent of Bug IDs and isolation.

Line numbers count LF bytes. Wire clocks are never equated with Redis wall time.
Only a receiver log marker can connect a delivered message to a process lifetime.
"""
import hashlib
import json
import re
from pathlib import Path

from .redisraft_evidence import symptom

VERSION = 'redisraft-scenario-evidence-v2'
NODE = re.compile(r'^logs for node:\s*(\d+)\s*$')
PID = re.compile(r'(?:^|[^\d])(\d+):(?:[A-Z] |signal-handler)')
START = re.compile(r'Redis version=.*pid=(\d+), just started')
FAULT = re.compile(r'crashed by signal:|=== ASSERTION FAILED ===')
ASSERT = re.compile(r'Assertion .*failed\.|ASSERTION FAILED|==>.*is not true')
FRAME = re.compile(r'^(?:/[^\n]*|redis-server[^\n]*)\([^\n]*\)\s*(?:\[.*\])?$')
DIAGNOSTIC = ('INFO OUTPUT', 'CLIENT LIST OUTPUT', 'FAST MEMORY TEST')
CONFLICT = re.compile(r'AE prev(?:_log_idx)?.*(?:conflicts with committed entry|less than commit idx)')
STATE = re.compile(r'(?:State change:.*?|become (?:leader|follower|candidate|pre-candidate),\s*)term[ :]+(\d+)')
RECV_TYPES = {'appendentries_req': 'append_entries_request', 'requestvote_req': 'request_vote_request',
              'requestvote_resp': 'request_vote_response'}


def parse_scenario(log, messages=None, status=None, trace=None):
    messages = messages if isinstance(messages, list) else []
    status = status if isinstance(status, dict) else {}
    trace = trace if isinstance(trace, dict) else {}
    abstract_events = trace.get('event_trace')
    abstract_events = abstract_events.get('Events', []) if isinstance(abstract_events, dict) else []
    ev = dict(version=VERSION, log_sha256=hashlib.sha256(log).hexdigest(), lifetimes=[], reports=[],
              assertions=[], state_observations=[], receiver_events=[], message_correlations=[],
              messages=messages, scheduler_choices=status.get('choices', []), status=status,
              abstract_event_count=len(abstract_events) if isinstance(abstract_events, list) else 0,
              abstract_state_is_concrete_evidence=False, errors=[])
    node = None; active = None; offset = 0
    lives = {}; ordinal = {}; state = {}; receiving = {}

    def life_for(pid, line, startup=False):
        if pid is None:
            return None
        key = (node, pid)
        old = lives.get(key)
        if old is None or (startup and old['startup_observed']):
            old = dict(id=f'{node}:{pid}:{len(ev["lifetimes"])}', node=node, pid=pid,
                       start_line=line, end_line=line, startup_observed=startup, diagnostics=[])
            lives[key] = old; ev['lifetimes'].append(old)
        if startup:
            old['startup_observed'] = True; old['start_line'] = line
        old['end_line'] = line
        return old

    def new_report(line, pid, parent=None):
        lifetime = life_for(pid, line)
        number = ordinal.get(node, 0); ordinal[node] = number + 1
        report = dict(node=node, pid=pid, lifetime=lifetime['id'] if lifetime else None,
                      report=number, line=line, end_line=line, byte_offset=offset,
                      header='', frames=[], assertions=[], context=[], complete=False,
                      interleaving_suspected=False, phase='primary', primary=parent is None,
                      diagnostic_parent=parent, stack_sections=0, info_term=None,
                      family='unclassified', restart_id=lifetime['id'] if lifetime else None)
        if lifetime:
            report['context'] = list(lifetime['diagnostics'])
        ev['reports'].append(report)
        return report

    for line_no, raw in enumerate(log.split(b'\n'), 1):
        if raw.startswith(b'PRED '):
            offset += len(raw) + 1
            continue
        line = raw.decode('utf-8', 'replace').rstrip('\r')
        head = NODE.match(line)
        if head:
            node = int(head[1]); active = None
            offset += len(raw) + 1
            continue
        start = START.search(line)
        pm = PID.search(line)
        pid = int(start[1]) if start else int(pm[1]) if pm else None
        lifetime = life_for(pid, line_no, bool(start))
        if start:
            active = None
        if 'REDIS BUG REPORT START' in line:
            parent = active['report'] if active and active['phase']=='diagnostic' else None
            old_pid = active['pid'] if parent is not None else None
            active = new_report(line_no, None)
            active['_possible_parent'] = (parent, old_pid)
        if FAULT.search(line):
            if active is None:
                active = new_report(line_no, pid)
            elif active['phase'] == 'diagnostic':
                parent = active['report'] if pid is not None and pid == active['pid'] else None
                active = new_report(line_no, pid, parent)
            elif active['header'] and FAULT.search(active['header']):
                active['interleaving_suspected'] = True
            if active['pid'] is not None and pid is not None and active['pid'] != pid:
                active['interleaving_suspected'] = True
                active['pid'] = None; active['lifetime'] = None
            elif active['pid'] is None and pid is not None:
                active['pid'] = pid; active['lifetime'] = lifetime['id']
                active['restart_id'] = lifetime['id']; active['context'] = list(lifetime['diagnostics'])
                parent, old_pid = active.pop('_possible_parent', (None, None))
                if parent is not None and old_pid == pid:
                    active['primary'] = False; active['diagnostic_parent'] = parent
        if active is not None:
            active['end_line'] = line_no
            if 'REDIS BUG REPORT END' in line:
                active['complete'] = True; active = None
            else:
                if any(marker in line for marker in DIAGNOSTIC):
                    active['phase'] = 'diagnostic'
                if 'STACK TRACE' in line:
                    active['stack_sections'] += 1
                    if active['stack_sections'] > 1:
                        active['interleaving_suspected'] = True
                if active['phase'] == 'primary':
                    if active['stack_sections'] == 0 or FAULT.search(line) or '==>' in line:
                        active['header'] += line + '\n'
                    if FRAME.match(line):
                        active['frames'].append(line)
                    if ASSERT.search(line):
                        active['assertions'].append(dict(line=line_no, text=line))
                elif (term := re.match(r'^raft_current_term:\s*(\d+)', line)):
                    active['info_term'] = dict(term=int(term[1]), line=line_no, text=line)
        if ASSERT.search(line):
            ev['assertions'].append(dict(node=node, pid=pid, lifetime=lifetime['id'] if lifetime else None,
                                         line=line_no, text=line))
            # Plain libc assertions may be the only report. Do not attach stderr
            # assertions to the last PID when stdout/stderr were concatenated.
            if active is None and not any(r['node']==node for r in ev['reports']):
                active = new_report(line_no, pid)
                active['header'] = line + '\n'
                active['assertions'].append(dict(line=line_no, text=line))
        if lifetime and (CONFLICT.search(line) or 'RAFT_ERR_SHUTDOWN' in line):
            lifetime['diagnostics'].append(dict(line=line_no, text=line, pid=pid))
        sm = STATE.search(line)
        if lifetime and sm and (active is None or active['phase'] != 'diagnostic'):
            observation = dict(node=node, pid=pid, lifetime=lifetime['id'], line=line_no,
                               term=int(sm[1]), text=line)
            ev['state_observations'].append(observation); state[lifetime['id']] = observation
        if 'MF_TERM ' in line or 'MF_RECV ' in line:
            attrs = dict(re.findall(r'(\w+)=([^\s]+)', line))
            try:
                npid, nnode = int(attrs['pid']), int(attrs['node'])
                if node is not None and nnode != node:
                    raise ValueError('node differs from log section')
                l = life_for(npid, line_no)
                record = dict(node=nnode, pid=npid, lifetime=l['id'], line=line_no,
                              kind='term' if 'MF_TERM ' in line else 'receive', attributes=attrs, text=line)
                record['pre_state'] = state.pop(l['id'], None)
                ev['receiver_events'].append(record)
                if record['kind']=='receive': receiving[l['id']] = record
                if record['kind']=='term' and 'after' in attrs and 'rc' in attrs:
                    state[l['id']] = dict(term=int(attrs['after']), line=line_no, text=line)
            except (KeyError, ValueError) as exc:
                ev['errors'].append(f'Invalid MF marker at line {line_no}: {exc}')
        elif lifetime and 'recv ' in line:
            rpc = re.search(r'(\d+) <-- (\d+), recv (appendentries_req|requestvote_req|requestvote_resp) (.*)', line)
            if rpc:
                attrs = dict(re.findall(r'(\w+):(-?\d+)', rpc[4]))
                attrs.update(type=RECV_TYPES[rpc[3]], node=rpc[1], sender=rpc[2])
                record = dict(node=node, pid=pid, lifetime=lifetime['id'], line=line_no,
                              kind='native_receive', attributes=attrs, pre_state=state.pop(lifetime['id'], None), text=line)
                ev['receiver_events'].append(record); receiving[lifetime['id']] = record
        if lifetime and 'sent ' in line:
            rpc = re.search(r'sent (appendentries_resp|requestvote_resp) (.*)', line)
            if rpc and lifetime['id'] in receiving:
                attrs = dict(re.findall(r'(\w+):(-?\d+)', rpc[2]))
                receive = receiving[lifetime['id']]
                kind = receive['attributes'].get('type')
                correct = (rpc[1]=='appendentries_resp' and kind=='append_entries_request' and attrs.get('id')==receive['attributes'].get('id')) or (rpc[1]=='requestvote_resp' and kind=='request_vote_request' and attrs.get('rt')==receive['attributes'].get('t') and attrs.get('pv')==receive['attributes'].get('pv'))
                if correct and 't' in attrs:
                    receive['post_state'] = dict(term=int(attrs['t']), line=line_no, text=line,
                                                 source='same_handler_response')
                    state[lifetime['id']] = receive['post_state']
                receiving.pop(lifetime['id'], None)
        offset += len(raw) + 1

    for r in ev['reports']:
        r.pop('_possible_parent', None)
        r['node_assertions'] = '\n'.join(a['text'] for a in r['assertions'])
        r['assertion_scope'] = 'report'
        r['family'] = symptom(r['frames'], r['header'], r['node_assertions'])
        r['confidence'] = 'ambiguous_report_symptom' if r['interleaving_suspected'] else 'symptom_match'
        r['evidence_version'] = VERSION
    correlate(ev)
    return ev


def load_scenario(paths):
    """Read every available input, with immutable file provenance and explicit gaps."""
    data, provenance, errors = {}, {}, []
    optional = {'client_history', 'implementation_observations'}
    for name, filename in paths.items():
        path = Path(filename)
        try:
            raw = path.read_bytes()
        except OSError as exc:
            provenance[name] = dict(path=str(path.resolve()), available=False)
            if name not in optional:
                errors.append(f'{name}: {exc.__class__.__name__}')
            continue
        provenance[name] = dict(path=str(path.resolve()), available=True,
                                sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw))
        try:
            value = raw if name == 'log' else json.loads(raw)
            expected = list if name == 'messages' else dict
            if name != 'log' and not isinstance(value, expected):
                raise ValueError(f'expected {expected.__name__}')
            data[name] = value
        except (ValueError, UnicodeError) as exc:
            errors.append(f'{name}: invalid input ({exc})')
    evidence = parse_scenario(data.get('log', b''), data.get('messages'), data.get('status'), data.get('trace'))
    evidence['inputs'] = provenance
    evidence['errors'].extend(errors)
    return evidence, data


def correlate(ev):
    """Join receiver identities/payloads, not unrelated wall and scheduler clocks."""
    deliveries = []
    for i, message in enumerate(ev['messages']):
        if not isinstance(message, dict):
            ev['errors'].append(f'Invalid message record {i}')
            continue
        if message.get('direction') != 'deliver':
            continue
        data = message.get('data')
        if (not isinstance(data, dict) or type(data.get('term')) is not int
                or type(message.get('to')) is not int or type(message.get('from')) is not int
                or not isinstance(message.get('id'), str)):
            ev['errors'].append(f'Invalid delivered message record {i}')
            continue
        deliveries.append((i, message))
    for event in ev['receiver_events']:
        a = event['attributes']; kind = a.get('type')
        term = a.get('incoming', a.get('t'))
        if kind not in RECV_TYPES.values() or term is None:
            continue
        candidates = []
        for index, message in deliveries:
            data = message.get('data', {})
            if message.get('to') != event['node'] or message.get('type') != kind or str(data.get('term')) != str(term):
                continue
            if event['kind'] != 'native_receive':
                match = message.get('id') == a.get('id')
            else:
                match = str(message.get('from')) == a.get('sender')
                fields = {'id':'msg_id'} if kind=='append_entries_request' else {'pv':'prevote','ci':'candidate_id','lli':'last_log_idx','llt':'last_log_term'} if kind=='request_vote_request' else {'pv':'prevote','rt':'request_term','vg':'vote_granted'}
                match = match and all(str(data.get(target))==a[source] for source,target in fields.items() if source in a)
            if match: candidates.append((index, message))
        payloads = {json.dumps(m['data'], sort_keys=True) for _,m in candidates}
        if not candidates or len(payloads) != 1:
            event['correlation_status'] = 'missing_or_ambiguous_delivery'
            continue
        before = a.get('before')
        if before is None and event.get('pre_state'):
            before = event['pre_state']['term']
        after = a.get('after')
        post = event.get('post_state')
        if after is None and post:
            after = post['term']
        report = None
        if after is None:
            eligible = [r for r in ev['reports'] if r['primary'] and r['lifetime']==event['lifetime'] and r['line']>event['line'] and not r['interleaving_suspected']]
            handler = {'append_entries_request':'raft_recv_appendentries', 'request_vote_request':'raft_recv_requestvote', 'request_vote_response':'raft_recv_requestvote_response'}[kind]
            if eligible:
                r = min(eligible, key=lambda r:r['line'])
                intervening = any(e['lifetime']==event['lifetime'] and event['line']<e['line']<r['line'] for e in ev['receiver_events'])
                if not intervening and any(re.search(r'\('+handler+r'\+', f) for f in r['frames']):
                    report = r['report']
                    if r.get('info_term'): after = r['info_term']['term']; post = r['info_term']
        try:
            correlation = dict(node=event['node'], pid=event['pid'], lifetime=event['lifetime'],
                               line=event['line'], message=candidates[0][1],
                               delivery_indices=[i for i,_ in candidates],
                               term_before=int(before) if before is not None else None,
                               term_after=int(after) if after is not None else None,
                               report=report, source='handler_instrumentation' if event['kind']=='term' else 'receiver_log',
                               processed=(event['kind']=='term' and 'rc' in a) or post is not None,
                               recognized_leader=int(a['leader_before']) if 'leader_before' in a else None,
                               evidence=([event['pre_state']['text']] if event.get('pre_state') else []) +
                                        [event['text']] + ([post['text']] if post else []))
            ev['message_correlations'].append(correlation)
            event['correlation_status'] = 'matched_payload'
        except ValueError as exc:
            ev['errors'].append(f'Invalid numeric receiver evidence at line {event["line"]}: {exc}')
