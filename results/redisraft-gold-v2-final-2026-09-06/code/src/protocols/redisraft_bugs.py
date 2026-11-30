"""Evidence-based Bug IDs from the user's RedisRaft 1--13 taxonomy.

No symptom-to-ID lookup is used. Unknown identities remain unassessed; synthetic
or model states must never be passed as implementation observations.
"""
import re

VERSION = 'redisraft-bug-ids-v2'
BUG_IDS = [f'Bug {i}' for i in range(1, 14)]
DEFINITIONS = {
    1: 'Issue 52: lost visible writes, duplicate elements, or conflicting histories',
    2: 'Issue 53: AE prev conflicts with committed entry assertion crash',
    3: 'Crash restoring the persisted log through raft_restore_log',
    4: 'Peer connection information read crashes during peer polling',
    5: 'Crash setting the node addition committed flag',
    6: 'Crash checking active Redis client connections',
    7: 'Log deletion crashes while receiving AppendEntries',
    8: 'Log read crashes while sending AppendEntries',
    9: 'Follower transition crashes on a leader message',
    10: 'Follower transition crashes on a higher-term message',
    11: 'Higher-term AppendEntries does not update current term',
    12: 'Higher-term RequestVote does not update current term',
    13: 'Higher-term RequestVoteResponse does not update current term',
}


def _symbols(report):
    return [m[1] for frame in report.get('frames', [])
            if (m := re.search(r'\(([^+()]+)\+', frame))]


def _ordered(symbols, *names):
    position = -1
    for name in names:
        try:
            position = symbols.index(name, position + 1)
        except ValueError:
            return False
    return True


def classify_report(report):
    """Stage 2 direct causal paths from primary report evidence; labels are a set."""
    if report.get('primary') is False:
        return []
    symbols = _symbols(report)
    header = report.get('header', '')
    context = '\n'.join(x['text'] for x in report.get('context', []))
    assertions = '\n'.join(x['text'] for x in report.get('assertions', []))
    body = header + '\n' + assertions + '\n' + '\n'.join(report.get('frames', []))
    signal = re.search(r'crashed by signal: (\d+)', header)
    crash = bool(signal or 'ASSERTION FAILED' in header or re.search(r'Assertion .*failed', body))
    matches = []

    def add(number, rule, reason):
        matches.append(dict(bug_id=f'Bug {number}', rule=rule, confidence='sufficient', reason=reason,
                            node=report.get('node'), pid=report.get('pid'), lifetime=report.get('lifetime'),
                            report=report.get('report'), byte_offset=report.get('byte_offset'),
                            line=report.get('line'), interleaved=report.get('interleaving_suspected', False),
                            evidence=[header.strip(), *report.get('frames', [])] +
                                     [x['text'] for x in report.get('context', [])]))

    conflict = re.search(r'AE prev(?:_log_idx)?.*(?:conflicts with committed entry|less than commit idx)', context)
    shutdown = re.search(r'callRaftPeriodic|RAFT_ERR_SHUTDOWN|ret == 0', body)
    if conflict and crash and shutdown:
        add(2, 'B2_COMMITTED_AE_CONFLICT', 'Committed-entry conflict with shutdown/assertion path in process context')
    if not crash:
        return matches
    read_fault = bool(re.search(r'FileRead|FileGets|multibulkRead|pageGet|ety != NULL', body))
    restoration = 'raft_restore_log' in symbols
    if restoration and (read_fault or 'raft_handle_append_cfg_change' in symbols):
        add(3, 'B3_RESTORE_LOG', 'Read/configuration failure inside persisted-log restoration')
    if signal and signal[1]=='11' and 'ConnIsConnected' in symbols and 'HandleNodeStates' in symbols:
        add(4, 'B4_PEER_POLL', 'Primary segmentation fault in peer polling path')
    if 'raft_node_set_addition_committed' in symbols and any(s in symbols for s in ('raft_handle_apply_cfg_change', 'raft_apply_entry')):
        add(5, 'B5_NODE_ADDITION', 'Addition flag setter reached through configuration application')
    if 'clientsCronResizeQueryBuffer' in symbols:
        add(6, 'B6_CLIENTS_CRON', 'Redis client query-buffer maintenance crash')
    if 'raft_delete_entry_from_idx' in symbols and 'raft_recv_appendentries' in symbols:
        add(7, 'B7_AE_DELETE', 'Log deletion inside AppendEntries handling')
    sending = any(s in symbols for s in ('raft_send_appendentries', 'raft_get_entries', 'raftGetEntriesToSend', 'sendAppendEntries', 'testNetworkSendAppendEntries'))
    if read_fault and sending and not restoration and 'raft_recv_requestvote' not in symbols:
        add(8, 'B8_AE_SEND_CORRUPT_LOG', 'Corrupt-log read while constructing or sending AppendEntries')
    return matches


def validate_observations(document):
    """Strict contract for *future actual receiver instrumentation*, not wire logs.

Each record captures before/after state for one completed handler, or identifies
the report of a failed follower transition. The collector must establish that
the message is admissible under that implementation's term-update rules.
"""
    if not isinstance(document, dict) or document.get('schema') != 'redisraft-implementation-observations-v1':
        raise ValueError('Unsupported implementation observation schema')
    if document.get('source') != 'implementation' or not isinstance(document.get('records'), list):
        raise ValueError('Implementation observations require source=implementation and records')
    seen = set()
    for r in document['records']:
        if not isinstance(r, dict):
            raise ValueError('Invalid observation record')
        for key in ('node', 'pid', 'sequence', 'term_before', 'message_term'):
            if type(r.get(key)) is not int or r[key] < (1 if key in ('node', 'pid') else 0):
                raise ValueError('Invalid observation ' + key)
        if r['node'] not in (1, 2, 3):
            raise ValueError('Observation node outside three-node cluster')
        identity = (r['node'], r['pid'], r['sequence'])
        if identity in seen:
            raise ValueError('Duplicate implementation observation identity')
        seen.add(identity)
        if r.get('message_type') not in ('append_entries_request', 'request_vote_request', 'request_vote_response'):
            raise ValueError('Unsupported observed message type')
        if type(r.get('prevote')) is not bool or type(r.get('admissible')) is not bool:
            raise ValueError('Explicit prevote and admissible booleans required')
        if r.get('event') == 'message_processed':
            if type(r.get('term_after')) is not int or r['term_after'] < 0:
                raise ValueError('Completed processing requires term_after')
        elif r.get('event') == 'follower_transition_crash':
            if type(r.get('report')) is not int or r['report'] < 0:
                raise ValueError('Transition crash requires report ordinal')
            if r.get('sender_role') not in ('leader', 'candidate', 'follower'):
                raise ValueError('Transition crash requires sender_role')
        else:
            raise ValueError('Unsupported implementation observation event')
    return document['records']


def classify_observations(document, reports):
    matches = []
    for r in validate_observations(document):
        if (r['prevote'] and r['message_type']=='request_vote_request') or not r['admissible']:
            continue
        higher = r['message_term'] > r['term_before']
        bug = None
        if r['event'] == 'message_processed' and higher and r['term_after'] < r['message_term']:
            bug = {'append_entries_request': 11, 'request_vote_request': 12,
                   'request_vote_response': 13}[r['message_type']]
        if r['event'] == 'follower_transition_crash':
            linked = [p for p in reports if (p.get('node'), p.get('pid'), p.get('report')) ==
                      (r['node'], r['pid'], r['report']) and not p.get('interleaving_suspected')]
            if len(linked) == 1 and 'raft_become_follower' in _symbols(linked[0]):
                if re.search(r'crashed by signal:|ASSERTION FAILED', linked[0].get('header', '')):
                    if higher:
                        bug = 10
                    elif r['message_term'] == r['term_before'] and r.get('leader_before') is not None and r.get('leader_before') == r.get('sender_id'):
                        bug = 9
        if bug:
            matches.append(dict(bug_id=f'Bug {bug}', reason='Correlated implementation observation',
                                observation=r))
    return matches


def classify_history(document):
    """Bounded Issue-52 witness checker for complete append-only client histories.

Requires unique append tokens and actual completed client reads. This is not a
general Redis linearizability checker and does not infer data loss from leaders.
"""
    if (not isinstance(document, dict) or document.get('schema') != 'redisraft-client-history-v1'
            or document.get('model') != 'append_only_unique_tokens'
            or document.get('source') != 'client' or document.get('complete') is not True
            or document.get('initially_empty') is not True
            or not isinstance(document.get('operations'), list)):
        raise ValueError('Complete, initially empty append-only client history required')
    ids, tokens, reads, writes = set(), set(), [], []
    for op in document['operations']:
        if not isinstance(op, dict) or not isinstance(op.get('id'), str) or op['id'] in ids:
            raise ValueError('Unique client operation IDs required')
        ids.add(op['id'])
        if not isinstance(op.get('key'), str) or any(type(op.get(k)) is not int for k in ('start', 'end')):
            raise ValueError('Client key and integer invocation/completion times required')
        if op['start'] < 0 or op['end'] < op['start'] or op.get('status') not in ('ok', 'fail', 'info'):
            raise ValueError('Invalid client operation interval/status')
        if op.get('type') == 'append':
            token = op.get('value')
            if not isinstance(token, str) or (op['key'], token) in tokens:
                raise ValueError('Append tokens must be unique strings per key, including retries')
            tokens.add((op['key'], token))
            writes.append(op)
        elif op.get('type') == 'read':
            if op['status'] == 'ok':
                if not isinstance(op.get('value'), list) or not all(isinstance(v, str) for v in op['value']):
                    raise ValueError('Successful reads require complete lists of tokens')
                reads.append(op)
        else:
            raise ValueError('History contains an operation outside the append-only model')
    for read in reads:
        if any((read['key'], v) not in tokens for v in read['value']):
            raise ValueError('Read token missing from complete client history')
    # Pairwise witnesses, rather than an unsupported general linearizability claim.
    for later in reads:
        if len(set(later['value'])) != len(later['value']):
            return [dict(bug_id='Bug 1', reason='Duplicate unique append token', operations=[later])]
        for earlier in reads:
            if (earlier['key'] == later['key'] and earlier['end'] < later['start']
                    and later['value'][:len(earlier['value'])] != earlier['value']):
                return [dict(bug_id='Bug 1', reason='Later completed read loses or reorders a visible prefix',
                             operations=[earlier, later])]
        for write in writes:
            if (write['key'] == later['key'] and write['status'] == 'ok'
                    and write['end'] < later['start'] and write['value'] not in later['value']):
                return [dict(bug_id='Bug 1', reason='Acknowledged append missing from subsequent read',
                             operations=[write, later])]
    return []


def reference(reports, outcome, observations=None, client_history=None, scenario_evidence=None):
    matches, unresolved = [], []
    for report in reports:
        if report.get('primary') is False:
            continue
        found = classify_report(report)
        matches.extend(found)
        if not found and report.get('family') != 'test_network_instrumentation':
            unresolved.append(dict(node=report.get('node'), pid=report.get('pid'), lifetime=report.get('lifetime'), line=report.get('line'), signature=report.get('header'), frames=report.get('frames', []), report=report.get('report'),
                                   reason='No specific Bug-ID signature established'))
    errors = []
    if scenario_evidence is not None:
        errors.extend(scenario_evidence.get('errors', []))
        state_findings = classify_correlations(scenario_evidence)
        matches.extend(state_findings)
        linked = {(m['node'], m['report']) for m in state_findings if m.get('report') is not None}
        unresolved = [r for r in unresolved if (r['node'], r['report']) not in linked]
    if client_history is not None:
        try:
            matches.extend(classify_history(client_history))
        except ValueError as exc:
            errors.append(str(exc))
    if observations is not None:
        try:
            extra = classify_observations(observations, reports)
            matches.extend(extra)
            resolved = {(m['observation']['node'], m['observation'].get('report')) for m in extra
                        if m['observation']['event'] == 'follower_transition_crash'}
            unresolved = [r for r in unresolved if (r['node'], r['report']) not in resolved]
        except ValueError as exc:
            errors.append(str(exc))
    labels = sorted({m['bug_id'] for m in matches}, key=lambda v: int(v.split()[1]))
    status = ('invalid_observations' if errors else
              'partial' if labels and unresolved else
              'matched' if labels else
              'no_observed_failure' if outcome == 'no_observed_target_failure' else 'unresolved')
    return dict(version=VERSION, bug_ids=labels, status=status, evidence=matches,
                unresolved_reports=unresolved, errors=errors,
                assessable=status in ('matched', 'no_observed_failure'),
                client_history_available=client_history is not None,
                implementation_observations_available=observations is not None)


def row_reference(row):
    """Accept versioned two-stage exports, otherwise classify available evidence."""
    if row.get('bug_reference', {}).get('version') == VERSION:
        return row['bug_reference']
    return reference(row.get('reports', []), row['outcome'], row.get('implementation_observations'),
                     row.get('client_history'), row.get('scenario_evidence'))


def classify_correlations(evidence):
    """Concrete delivered-message/receiver joins prepared by stage 1."""
    findings = []
    for c in evidence.get('message_correlations', []):
        message = c['message']; data = message['data']; before = c['term_before']; after = c['term_after']
        if before is None or (message['type']=='request_vote_request' and data.get('prevote')):
            continue
        incoming = data['term']
        report = next((r for r in evidence['reports'] if r['node']==c['node'] and r['report']==c['report'] and r['primary'] and r['lifetime']==c['lifetime']), None)
        ids = []
        if incoming > before and after is not None and after < incoming and c['processed']:
            ids.append({'append_entries_request':11, 'request_vote_request':12, 'request_vote_response':13}[message['type']])
        if report:
            symbols = _symbols(report)
            if incoming > before and 'raft_become_follower' in symbols:
                ids.append(10)
            if incoming == before and c.get('recognized_leader')==message['from'] and any(s in symbols for s in ('raft_accept_leader', 'raft_become_follower')):
                ids.append(9)
        for number in ids:
            findings.append(dict(bug_id=f'Bug {number}', rule=f'B{number}_CORRELATED_RECEIVER_STATE',
                                 confidence='sufficient', node=c['node'], pid=c['pid'], lifetime=c['lifetime'],
                                 report=c['report'], line=c['line'], message_id=message['id'],
                                 term_before=before, incoming=incoming, term_after=after,
                                 evidence=c['evidence'], delivery_indices=c['delivery_indices']))
    return findings


def classify_scenario(evidence, outcome, client_history=None, observations=None):
    ref = reference(evidence['reports'], outcome, observations, client_history, evidence)
    numeric = [int(label.split()[1]) for label in ref['bug_ids']]
    target = any(r.get('primary', True) and r.get('family')!='test_network_instrumentation' for r in evidence['reports'])
    if numeric or target:
        kind = 'redisraft'
    elif evidence['reports']:
        kind = 'instrumentation'
    elif not evidence['status'].get('success', True) or evidence['errors']:
        kind = 'infrastructure'
    elif any(c.get('Type')=='Crash' for c in evidence['scheduler_choices']):
        kind = 'injected_kill_only'
    else:
        kind = 'no_observed_failure'
    findings = [dict(m, bug_id=int(m['bug_id'].split()[1])) for m in ref['evidence']]
    return dict(bug_reference=ref, bug_ids=numeric,
                primary_bug_id=numeric[0] if len(numeric)==1 and not ref['unresolved_reports'] else None,
                findings=findings, unmatched_primary_reports=ref['unresolved_reports'], failure_kind=kind)


def reference_for_bug(ref, label):
    """Known positives survive partial reports; unknown failures cannot be negatives."""
    if label in ref['bug_ids']:
        return True
    if ref['status'] in ('matched', 'no_observed_failure'):
        return False
    return None
