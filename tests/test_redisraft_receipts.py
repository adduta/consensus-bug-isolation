import hashlib
import json
import operator

import pytest

from src.analysis.redisraft_grammar import SchedulerGrammar
from src.models.predicates import Assertion, Predicate
from src.protocols.redisraft import AppendEntriesResp, RequestVoteResp
from src.protocols.redisraft_receipts import ReceiverProtocol, read_receipts, receipt_message
from tests.test_redisraft_grammar import name


def row(seq=1, term=1, sender='2', **payload):
    return dict(schema_version=3, event='message_received', node='1', boot=1, pid=10,
                receive_seq=seq, message={'from': sender, 'to': '1', 'id': 'duplicate',
                'type': 'append_entries_request', 'data': json.dumps(dict(
                    type='append_entries_request', term=term, prev_log_idx=0,
                    prev_log_term=0, leader_commit=0, entries=[], **payload))})


def response_row(seq=1, term=1, sender='2', msg_id=1, current_idx=3):
    value = row(seq=seq, term=term, sender=sender)
    kind = 'append_entries_response'
    value['message'].update(type=kind, data=json.dumps(dict(
        type=kind, term=term, success=1, current_idx=current_idx, msg_id=msg_id)))
    return value


def response_name(threshold=1, tolerance=0):
    pred = Predicate(AppendEntriesResp, AppendEntriesResp, threshold, [])
    return f'"{pred}" > {tolerance}'


def fixture(tmp_path, rows=None):
    manifest = dict(schema_version=3, finalized=True, boundary='pre_enqueue_receipt_handoff',
                    writer='external-harness-collector', transport='unix-seqpacket',
                    flush_policy='collector-close-fsync',
                    invariant='inbox_visibility_implies_completed_receipt_handoff',
                    iteration=0, benchmark='tlc', node_boots={'1': 2, '2': 1, '3': 1})
    (tmp_path/'manifest.json').write_text(json.dumps(manifest))
    start = dict(schema_version=3, event='process_start', node='1', boot=1, pid=10, receive_seq=0)
    (tmp_path/'node_1_boot_1.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in [start]+(rows if rows is not None else [row(), row(2)])))
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in tmp_path.iterdir()}


def test_receipts_preserve_duplicates_empty_lifetimes_and_payload(tmp_path):
    hashes = fixture(tmp_path)
    streams = read_receipts(tmp_path, 0, hashes)
    assert len(streams) == 4 and len(streams[0, 1]) == 2
    assert streams[0, 2] == []
    assert streams[0, 1][0].raw_event['message']['id'] == 'duplicate'
    assert streams[0, 1][0] == streams[0, 1][1]
    assert receipt_message(row(msg_id=1)) != receipt_message(row(msg_id=2))
    assert receipt_message(response_row(msg_id=1)) == receipt_message(response_row(msg_id=2))
    assert receipt_message(row(sender='2')) == receipt_message(row(sender='3'))


@pytest.mark.parametrize('change', ['seq', 'pid', 'node', 'boot', 'event', 'destination', 'truncated', 'error', 'deleted', 'hash', 'schema'])
def test_invalid_receipts_fail_closed(tmp_path, change):
    value = row()
    key = {'seq': 'receive_seq', 'pid': 'pid', 'node': 'node', 'boot': 'boot', 'event': 'event'}.get(change)
    if key:
        value[key] = 'invalid'
    if change == 'destination':
        value['message']['to'] = '2'
    hashes = fixture(tmp_path, [value])
    stream = tmp_path/'node_1_boot_1.jsonl'
    if change == 'truncated':
        stream.write_bytes(stream.read_bytes().rstrip())
        hashes[stream.name] = hashlib.sha256(stream.read_bytes()).hexdigest()
    elif change == 'error':
        (tmp_path/'collector.error').write_text('error')
    elif change == 'deleted':
        stream.unlink()
    elif change == 'hash':
        hashes[stream.name] = 'wrong'
    elif change == 'schema':
        path = tmp_path/'manifest.json'
        value = json.loads(path.read_text())
        value['schema_version'] = 2
        path.write_text(json.dumps(value))
        hashes[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
    with pytest.raises(ValueError):
        read_receipts(tmp_path, 0, hashes)


def test_boots_do_not_form_pairs_or_inflate_process_tolerance():
    grammar = SchedulerGrammar(1, ReceiverProtocol())
    a, b = receipt_message(row()), receipt_message(row(term=2))
    key = name(comparisons=[('term', 'term', operator.lt)])
    assert key not in grammar.evaluate_streams({(0, 1): [a], (0, 2): [b]})[1]
    truth, observed = grammar.evaluate_streams({(0, 1): [a, b], (0, 2): [a, b]})
    assert key in truth
    assert name(tolerance=1) in observed and name(tolerance=1) not in truth
    assert name(tolerance=1) in grammar.evaluate_streams({(0, 1): [a, b], (1, 1): [a, b]})[0]
    # Request messages use threshold 1; response messages may gather two senders,
    # but never across boots.
    assert name(threshold=2) not in grammar.names
    r1 = receipt_message(response_row(sender='2', msg_id=1))
    r2 = receipt_message(response_row(sender='3', msg_id=2))
    later = receipt_message(response_row(sender='2', msg_id=3, current_idx=4))
    assert response_name(threshold=2) not in grammar.evaluate_streams(
        {(0, 1): [r1], (0, 2): [r2, later]})[1]
    assert response_name(threshold=2) in grammar.evaluate_streams(
        {(0, 1): [r1, r2, later]})[0]


def test_receiver_requires_ordered_pairs_and_preserves_cross_message_fields():
    grammar = SchedulerGrammar(1, ReceiverProtocol())
    assert not any('at least 3 ' in key for key in grammar.names)
    assert not any('at least 2 AppendEntries ->' in key for key in grammar.names)
    assert any('at least 2 AppendEntriesResp ->' in key for key in grammar.names)
    assert not any('IntraPredicate' in key for key in grammar.names)

    ae_row = row()
    payload = json.loads(ae_row['message']['data'])
    payload.update(leader_commit=3, prev_log_idx=5)
    ae_row['message']['data'] = json.dumps(payload)
    ae = receipt_message(ae_row)
    assert grammar.evaluate_streams({(0, 1): [ae]}) == (set(), set())

    rv_row = row(sender='2')
    kind = 'request_vote_response'
    rv_row['message'].update(type=kind, data=json.dumps(dict(
        type=kind, term=2, prevote=1, request_term=3, vote_granted=1)))
    rv = receipt_message(rv_row)
    assert grammar.evaluate_streams({(0, 1): [rv]}) == (set(), set())
    # The same field relation remains valid across two distinct occurrences.
    pred = Predicate(RequestVoteResp, RequestVoteResp, 1,
                     [Assertion('request_term', 'term', operator.gt)])
    key = f'"{pred}" > 0'
    later_row = json.loads(json.dumps(rv_row))
    later_row['receive_seq'] = 2
    later = receipt_message(later_row)
    assert key in grammar.names
    assert key in grammar.evaluate_streams({(0, 1): [rv, later]})[0]


@pytest.mark.parametrize('kind,fields,attribute,expected', [
    ('append_entries_response', {'success': 0, 'current_idx': 5}, 'reject', True),
    ('request_vote_request', {'last_log_idx': 5, 'last_log_term': 2, 'prevote': 1}, 'index', 5),
    ('request_vote_response', {'vote_granted': 1, 'request_term': 2, 'prevote': 1}, 'request_term', 2),
    ('request_vote_response', {'vote_granted': 1, 'request_term': 2, 'prevote': 1}, 'reject', False),
])
def test_message_mapping(kind, fields, attribute, expected):
    value = row()
    value['message'].update(type=kind, data=json.dumps(dict(type=kind, term=2, **fields)))
    assert getattr(receipt_message(value), attribute) == expected
