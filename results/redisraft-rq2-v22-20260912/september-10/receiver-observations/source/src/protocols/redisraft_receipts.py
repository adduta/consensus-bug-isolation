"""Schema-v3 ordered pre-enqueue handoffs, never scheduler delivery attempts.

Histories are separated by (node, boot). A handoff is not an acknowledgement
of completed enqueue or processing. Original envelopes remain in raw_event.
"""
import hashlib
import json
import operator as op
from pathlib import Path

from .redisraft import (RedisRaftProtocol, AppendEntries, AppendEntriesResp,
                       RequestVote, RequestVoteResp, _node_id)


def load_json(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError(f'Duplicate JSON key: {key}')
            result[key] = value
        return result
    def invalid(value):
        raise ValueError(f'Invalid JSON number: {value}')
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=invalid)


def receipt_message(row):
    envelope = row['message']
    payload = load_json(envelope['data'])
    if not isinstance(payload, dict) or payload.get('type') != envelope['type']:
        raise ValueError('Invalid payload/type')
    kind = envelope['type']
    def number(key):
        value = payload[key]
        if isinstance(value, bool) or not isinstance(value, (int, float)) or int(value) != value:
            raise ValueError(f'Invalid integer field: {key}')
        return int(value)
    params = {'from': envelope['from'], 'to': envelope['to'], 'term': number('term')}
    if kind == 'append_entries_request':
        if not isinstance(payload['entries'], list):
            raise ValueError('Invalid entries')
        cls = AppendEntries
        params.update(index=number('prev_log_idx'), log_term=number('prev_log_term'),
                      commit=number('leader_commit'), entries=payload['entries'])
    elif kind == 'append_entries_response':
        cls = AppendEntriesResp
        if number('success') not in (0, 1):
            raise ValueError('Invalid success')
        params.update(index=number('current_idx'), reject=not number('success'))
    elif kind == 'request_vote_request':
        cls = RequestVote
        params.update(index=number('last_log_idx'), log_term=number('last_log_term'))
    elif kind == 'request_vote_response':
        cls = RequestVoteResp
        if number('vote_granted') not in (0, 1):
            raise ValueError('Invalid vote_granted')
        params.update(request_term=number('request_term'),
                      reject=not number('vote_granted'))
    else:
        raise ValueError(f'Unsupported receipt type: {kind}')
    message = cls(params)
    # Equality excludes envelope routing/transport ID. Requests retain their
    # complete payload; responses additionally exclude correlation-only msg_id.
    identity_payload = dict(payload)
    if kind.endswith('_response'):
        # msg_id correlates a response with one request; it is not consensus
        # content and otherwise prevents equal responses from gathering senders.
        identity_payload.pop('msg_id', None)
    message._body_key = json.dumps(identity_payload, sort_keys=True,
                                   separators=(',', ':'), allow_nan=False)
    message.event_index = row['receive_seq']
    message.event_name = 'message_received'
    message.raw_event = row
    return message


def read_receipts(directory, iteration, expected_hashes):
    directory = Path(directory)
    if list(directory.rglob('*.error')):
        raise ValueError('Receiver logging error marker')
    actual = {p.name for p in directory.glob('*.jsonl')} | {'manifest.json'}
    if actual != set(expected_hashes):
        raise ValueError('Receipt inventory differs from validated collection')
    raw_files = {}
    for name in actual:
        path = directory / name
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != expected_hashes[name]:
            raise ValueError(f'Receipt hash mismatch: {path}')
        raw_files[name] = raw
    manifest = load_json(raw_files['manifest.json'])
    required = dict(schema_version=3, finalized=True, boundary='pre_enqueue_receipt_handoff',
                    writer='external-harness-collector', transport='unix-seqpacket',
                    flush_policy='collector-close-fsync',
                    invariant='inbox_visibility_implies_completed_receipt_handoff',
                    iteration=iteration, benchmark='tlc')
    if any(type(manifest.get(k)) is not type(v) or manifest[k] != v for k, v in required.items()):
        raise ValueError('Invalid schema-v3 receipt manifest')
    boots = manifest['node_boots']
    if set(boots) != {'1', '2', '3'} or any(type(n) is not int or n < 1 for n in boots.values()):
        raise ValueError('Invalid node lifetime inventory')
    expected = {f'node_{node}_boot_{boot}.jsonl' for node, count in boots.items()
                for boot in range(1, count + 1)}
    if not actual - {'manifest.json'} <= expected:
        raise ValueError('Extra lifetime stream')
    streams = {}
    for node, count in sorted(boots.items()):
        for boot in range(1, count + 1):
            name = f'node_{node}_boot_{boot}.jsonl'
            stream = streams[_node_id(node), boot] = []
            if name not in raw_files:
                # Missing in the original validated inventory: uninitialized,
                # not an initialized stream silently deleted after collection.
                continue
            raw = raw_files[name]
            if not raw or not raw.endswith(b'\n'):
                raise ValueError(f'Empty/truncated stream: {name}')
            rows = [load_json(line) for line in raw.splitlines()]
            pid = rows[0].get('pid')
            if type(pid) is not int or pid < 1:
                raise ValueError('Invalid PID')
            for seq, row in enumerate(rows):
                values = dict(schema_version=3, node=node, boot=boot, pid=pid, receive_seq=seq,
                              event='message_received' if seq else 'process_start')
                if any(type(row.get(k)) is not type(v) or row[k] != v for k, v in values.items()):
                    raise ValueError(f'Sequence/lifetime mismatch: {name}:{seq+1}')
                if not seq:
                    continue
                envelope = row['message']
                if (not isinstance(envelope, dict) or
                    any(not isinstance(envelope.get(k), str) for k in ('from', 'to', 'id', 'type', 'data')) or
                    envelope['to'] != node or envelope['from'] not in boots):
                    raise ValueError('Invalid receipt envelope')
                stream.append(receipt_message(row))
    return streams


class ReceiverProtocol(RedisRaftProtocol):
    CACHE_VERSION = 'receiver-handoff-v3-response-identity-intra-relations-v2'
    predicate_thresholds = (1, 2)

    def get_predicate_thresholds(self, left_type):
        if left_type in (AppendEntries, RequestVote):
            return (1,)
        if left_type in (AppendEntriesResp, RequestVoteResp):
            return (1, 2)
        raise ValueError(f'Unsupported receiver message type: {left_type.__name__}')

    def get_intra_message_predicates(self):
        return [
            (AppendEntries, 1, 'commit', 'lt', 'index'),
            *((RequestVoteResp, threshold, 'request_term', relation, 'term')
              for threshold in (1, 2)
              for relation in ('eq', 'ne', 'lt', 'gt')),
        ]

    def get_fields(self):
        fields = [field for field in super().get_fields()
                  if field[0] in (AppendEntries, AppendEntriesResp, RequestVote, RequestVoteResp)]
        fields.append((RequestVoteResp, 'request_term', 'term'))
        return fields


class CleanReceiverProtocol(ReceiverProtocol):
    """v1.5: explicit semantic compatibility, without request correlation guesses.

    Log positions share the same replicated-log coordinate system. Epoch terms
    and log-entry terms are separate domains. Rejection only compares within a
    response verb: rejecting a vote and rejecting replication mean different things.
    """
    CACHE_VERSION = 'receiver-v1.5-typed-relations'
    RELATIONS = {
        ('peers', 'peers'): (op.eq, op.ne, set.isdisjoint, set.issubset, set.issuperset),
        ('term', 'term'): (op.eq, op.ne, op.lt, op.gt),
        ('index', 'index'): (op.eq, op.ne, op.lt, op.gt),
        ('index', 'commit'): (op.eq, op.ne, op.lt, op.gt),
        ('commit', 'index'): (op.eq, op.ne, op.lt, op.gt),
        ('commit', 'commit'): (op.eq, op.ne, op.lt, op.gt),
        ('log_term', 'log_term'): (op.eq, op.ne, op.lt, op.gt),
        ('entries_count', 'entries_count'): (op.eq, op.ne, op.lt, op.gt),
        ('reject', 'reject'): (op.eq, op.ne),
    }

    def get_field_comparisons(self, left, right):
        if left[1] == right[1] == 'reject' and left[0] is not right[0]:
            return ()
        return self.RELATIONS.get((left[1], right[1]), ())
