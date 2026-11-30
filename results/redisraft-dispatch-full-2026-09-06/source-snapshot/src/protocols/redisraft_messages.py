"""Raw RedisRaft dispatch occurrences, never receiver acknowledgements.

IDs and timestamps are provenance, not predicate values. Full entry arrays are
retained and compared for equality without dropping empty-data/membership entries.
"""
from copy import deepcopy


class DispatchMessage:
    # Object identity deliberately preserves repeated records and reused IDs.
    pass


class DispatchAppendEntries(DispatchMessage):
    pass


class DispatchAppendEntriesResp(DispatchMessage):
    pass


class DispatchRequestVote(DispatchMessage):
    pass


class DispatchRequestVoteResp(DispatchMessage):
    pass


SCHEMA = {
    'append_entries_request': (DispatchAppendEntries, {
        'term': 'term', 'leader_id': 'rid', 'msg_id': 'message_number',
        'prev_log_idx': 'log_index', 'prev_log_term': 'log_term',
        'leader_commit': 'log_index', 'entries': 'raft_entries'}),
    'append_entries_response': (DispatchAppendEntriesResp, {
        'term': 'term', 'msg_id': 'message_number', 'current_idx': 'log_index',
        'success': 'reject'}),
    'request_vote_request': (DispatchRequestVote, {
        'term': 'term', 'candidate_id': 'rid', 'last_log_idx': 'log_index',
        'last_log_term': 'log_term', 'prevote': 'reject'}),
    'request_vote_response': (DispatchRequestVoteResp, {
        'term': 'term', 'request_term': 'term', 'prevote': 'reject',
        'vote_granted': 'reject'}),
}


def message_fields():
    fields = []
    for cls, schema in SCHEMA.values():
        fields.extend((cls, name, category) for name, category in
                      {'from_': 'rid', 'to': 'rid', **schema}.items())
        if cls is DispatchAppendEntries:
            fields.append((cls, 'entries_count', 'count'))
    return fields


def parse_dispatches(records):
    from .redisraft import _node_id
    if not isinstance(records, list):
        raise ValueError('messages.json must contain an array; null is not an empty history')
    result = []
    for index, record in enumerate(records):
        if not isinstance(record, dict) or record.get('direction') not in ('send', 'deliver'):
            raise ValueError(f'invalid message direction at record {index}')
        if record['direction'] == 'send':
            continue
        if not {'from', 'to', 'type', 'id', 'time_ms', 'data'} <= record.keys():
            raise ValueError(f'missing dispatch envelope fields at record {index}')
        if record['type'] not in SCHEMA:
            raise ValueError(f'unsupported dispatch type at record {index}: {record["type"]}')
        cls, schema = SCHEMA[record['type']]
        data = record['data']
        if not isinstance(data, dict) or not schema.keys() <= data.keys():
            raise ValueError(f'missing dispatch payload fields at record {index}')
        if data.get('type') != record['type']:
            raise ValueError(f'dispatch payload/envelope type mismatch at record {index}')
        if not isinstance(record['id'], str) or type(record['time_ms']) is not int or record['time_ms'] < 0:
            raise ValueError(f'invalid dispatch identity/time at record {index}')
        message = cls()
        message.from_, message.to = _node_id(record['from']), _node_id(record['to'])
        for name, category in schema.items():
            value = data[name]
            if category == 'raft_entries':
                if not isinstance(value, list) or any(not isinstance(e, dict) for e in value):
                    raise ValueError(f'invalid entries at record {index}')
                value = deepcopy(value)
            elif category == 'rid':
                value = _node_id(value)
            elif category == 'reject':
                if value not in (0, 1) or not isinstance(value, (int, bool)):
                    raise ValueError(f'invalid boolean {name} at record {index}')
                value = bool(value)
            elif type(value) is not int:
                raise ValueError(f'invalid integer {name} at record {index}')
            setattr(message, name, value)
        if hasattr(message, 'entries'):
            message.entries_count = len(message.entries)
        message.peers = {message.from_}
        message.record_index = index
        message.id, message.time_ms = record['id'], record['time_ms']
        message.raw_record = deepcopy(record)
        result.append(message)
    return result
