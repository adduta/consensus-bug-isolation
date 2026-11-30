"""Versioned, conservative RedisRaft evidence; labels are symptoms, not defects."""
import hashlib
import json
import re
from datetime import datetime

VERSION = 'rr-evidence-v2'
FAMILIES = ['first_log_index_assertion', 'log_entry_read', 'node_addition_flag',
            'peer_connection', 'configuration_change_assertion', 'before_sleep_assertion',
            'log_file_write', 'entry_cache', 'appendentries_response_assertion',
            'test_network_instrumentation', 'unclassified']


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True).encode()).hexdigest()


def symptom(frames, header, node_assertions):
    """Same priority as the prior audit; node assertions are contextual only."""
    top = ' '.join(frames[:3])
    first = next(iter(frames), '')
    for needle, label in [
        ('raft_node_set_addition_committed', 'node_addition_flag'),
        ('ConnIsConnected', 'peer_connection'), ('HandleNodeStates', 'peer_connection')]:
        if needle in top:
            return label
    if any(s in first for s in ('redis_test_', 'get_message_id', 'base64Encode')):
        return 'test_network_instrumentation'
    for needle, label in [
        ('raft_handle_append_cfg_change', 'configuration_change_assertion'),
        ('raft_recv_appendentries_response', 'appendentries_response_assertion'),
        ('FileWrite', 'log_file_write')]:
        if needle in top:
            return label
    if any(s in top for s in ('FileRead', 'FileGets', 'raft_get_entry_from_idx')) or 'ety != NULL' in header:
        return 'log_entry_read'
    if 'handleBeforeSleep' in top:
        return 'before_sleep_assertion'
    if 'EntryCache' in top:
        return 'entry_cache'
    if 'raft_get_first_entry_idx' in node_assertions and 'callRaftPeriodic' in top:
        return 'first_log_index_assertion'
    return 'unclassified'


def parse_reports(data):
    """Keep every report, node section and byte location, including truncated reports.

    Combined logs group output by node, not time. Section/report ordinals do NOT
    identify restarts or establish global first failure. Assertions outside a
    report are retained as node context, never assigned to a particular restart.
    """
    reports = []
    headers = list(re.finditer(rb'^logs for node: (\d+)\s*$', data, re.M))
    sections = [(None, 0, 0, len(data))] if not headers else [
        (int(h[1]), n, h.end(), headers[n+1].start() if n+1 < len(headers) else len(data))
        for n, h in enumerate(headers)]
    for node, section, start, end in sections:
        body = data[start:end]
        assertions = re.findall(rb'^.*(?:Assertion .* failed\.|ASSERTION FAILED).*$', body, re.M)
        context = b'\n'.join(assertions).decode('utf-8', 'replace')
        starts = list(re.finditer(rb'=== REDIS BUG REPORT START[^\n]*\n', body))
        blocks = [(m.end(), starts[k+1].start() if k+1 < len(starts) else len(body), m.start())
                  for k, m in enumerate(starts)]
        if not blocks and (assertions or b'redis bug report' in body.lower()):
            blocks = [(0, len(body), 0)]
        for ordinal, (lo, hi, marker) in enumerate(blocks):
            block = body[lo:hi]
            complete = b'=== REDIS BUG REPORT END' in block
            block = block.split(b'=== REDIS BUG REPORT END')[0]
            text = block.decode('utf-8', 'replace')
            header = text.split('------ STACK TRACE ------')[0]
            stack = text.split('------ STACK TRACE ------', 1)[-1].split('------ INFO OUTPUT ------')[0]
            frames = re.findall(r'^(/Fuzzing/[^\n]+)', stack, re.M)
            family = symptom(frames, header, context)
            interleaved = text.count('------ STACK TRACE ------') > 1
            # Explicit local context for Bug-ID rules; never promote the full
            # node-wide assertion bag to a particular crash/restart.
            prefix = body[:marker].decode('utf-8', 'replace')
            snapshot = list(re.finditer(r'^(\d+):[^\n]*Loading: Redis loading complete, snapshot (NOT LOADED|LOADED)', prefix, re.M))
            local = body[max(0, marker-2000):hi].decode('utf-8', 'replace') if blocks else text
            conflict = re.search(r'AE prev conflicts with committed entry[^\n]*\n[^\n]*Assertion [`\x27]ret == 0[\x27`].*failed\.', local)
            reports.append(dict(node=node, section=section, report=ordinal,
                restart_id=None, byte_offset=start+marker, complete=complete,
                family=family, confidence='unresolved' if family == 'unclassified' else 'symptom_match',
                interleaving_suspected=interleaved,
                assertion_scope='node_section', node_assertions=context,
                header=header[:3000], frames=frames, paper_mapping=None,
                snapshot_loaded=(snapshot[-1][2] == 'LOADED') if snapshot else None,
                snapshot_pid=int(snapshot[-1][1]) if snapshot else None,
                committed_conflict_assertion=conflict[0] if conflict else None,
                first_failure_order=None))
    return annotate_report_times(reports)


def annotate_report_times(reports):
    """Order unambiguous report headers by logged wall time, never byte order.

    Equal timestamps remain tied. This cannot align the scheduler clock or prove
    that an earlier *unreported* failure did not occur.
    """
    times = []
    for r in reports:
        matches = re.findall(r'(\d+):[A-Z] (\d{2} \w{3} \d{4} \d{2}:\d{2}:\d{2}\.\d+) #', r['header'])
        r['pid'] = int(matches[0][0]) if matches and len({p for p,t in matches}) == 1 else None
        r['log_timestamp'] = matches[0][1] if r['pid'] is not None else None
        r['interleaving_suspected'] = r.get('interleaving_suspected', False) or r['header'].count('ASSERTION FAILED') > 1 or len({p for p,t in matches}) > 1
        if r['interleaving_suspected'] and r['confidence'] != 'unresolved':
            r['confidence'] = 'ambiguous_report_symptom'
        try:
            times.append(datetime.strptime(r['log_timestamp'], '%d %b %Y %H:%M:%S.%f'))
        except (TypeError, ValueError):
            times.append(None)
    ordered = sorted(set(times)) if times and all(t is not None for t in times) else []
    for r,t in zip(reports,times):
        r['first_failure_order'] = ordered.index(t) if ordered else None
        r['ordering_basis'] = 'report_header_wall_time_ties_preserved' if ordered else 'unavailable'
    return reports


def feedback_errors(status, trace, iteration=None):
    errors = []
    if not isinstance(status, dict) or status.get('benchmark') != 'tlc':
        errors.append('invalid_status_or_benchmark')
        status = status if isinstance(status, dict) else {}
    if iteration is not None and status.get('iter') != iteration:
        errors.append('iteration_identity_mismatch')
    if not isinstance(trace, dict):
        return errors + ['missing_or_invalid_model_trace']
    states = trace.get('state_trace')
    if not isinstance(states, list) or not states or any(
        not isinstance(s, dict) or 'Key' not in s or not isinstance(s.get('Repr'), str)
        or not s['Repr'].strip() for s in states):
        errors.append('invalid_model_states')
    if not isinstance(trace.get('event_trace'), dict) or not isinstance(trace['event_trace'].get('Events'), list):
        errors.append('invalid_event_trace')
    event_trace = trace.get('event_trace')
    if isinstance(event_trace, dict) and isinstance(event_trace.get('Events'), list):
        if any(not isinstance(e, dict) or not isinstance(e.get('Params') or {}, dict)
               for e in event_trace['Events']):
            errors.append('invalid_event_record')
    choices_record = trace.get('trace')
    choices = choices_record.get('Choices') if isinstance(choices_record, dict) else None
    if not isinstance(status.get('choices'), list) or choices != status.get('choices'):
        errors.append('model_choices_mismatch')
    return errors


def derive_outcome(status, reports, log_present, errors):
    labels = sorted({r['family'] for r in reports})
    instrumentation = 'test_network_instrumentation' in labels
    # The structured parser explicitly identifies primary Redis reports. A real
    # crash remains a binary failure even when its mechanism has no known label.
    target = (any(r.get('primary') is True and r['family'] != 'test_network_instrumentation'
                  for r in reports) or bool(set(labels) - {'test_network_instrumentation', 'unclassified'}))
    if target:
        outcome = 'observed_target_crash'
    elif instrumentation and 'unclassified' not in labels:
        outcome = 'instrumentation_failure'
    elif reports or not log_present or errors or status.get('redis_bug'):
        outcome = 'incomplete_unknown'
    elif not status.get('success'):
        outcome = 'startup_infrastructure_failure' if any(x in str(status.get('error')) for x in ('failed to initialize', 'failed to join cluster')) else 'incomplete_unknown'
    else:
        outcome = 'no_observed_target_failure'
    # Startup failure has priority over missing guidance, but never over crashes.
    if not reports and any(x in str(status.get('error')) for x in ('failed to initialize', 'failed to join cluster')):
        outcome = 'startup_infrastructure_failure'
    return dict(version=VERSION, outcome=outcome, families=labels,
                instrumentation=instrumentation, reports=reports,
                exclusions=list(errors), logical_oracle='unavailable')


def pred_features(log, manifest):
    import re
    known={f"{p['kind']} {p['file']}:{p['line']}:{p['column']}" for p in manifest}
    features=set(); unknown=set()
    for kind,location,value in re.findall(rb'^PRED (\S+) (\S+) ([01])\s*$',log,re.M):
        key=kind.decode()+' '+location.decode()
        if key not in known:
            unknown.add(key)
        else:
            features.add('PRED '+key+' '+value.decode())
    return features,unknown
