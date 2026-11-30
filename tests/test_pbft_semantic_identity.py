"""Semantic body equality must not manufacture distinct-sender support."""
import copy

import pytest

from src.models.predicates import Predicate
from src.protocols.pbft import (PBFTProtocol, PrePrepare, Prepare, Commit,
                                ViewChange, NewView, ReplicaCommit)


@pytest.mark.parametrize('cls', [PrePrepare, Prepare, Commit, ViewChange, NewView])
def test_outer_sender_ignored_but_fields_preserved(cls):
    a = {'view-number': 1, 'replica-id': 0, 'digest': 'a'}
    b = {'digest': 'a', 'replica-id': 1, 'view-number': 1}
    left, right = cls(0, a), cls(1, b)
    assert left == right and hash(left) == hash(right)
    assert left != cls(1, dict(b, digest='b'))
    assert left != cls(1, dict(b, timestamp=0))  # missing != explicit zero
    assert left != cls(1, dict(b, extra=None))
    a['digest'] = 'changed after construction'
    left.peers.update({2, 3})
    assert left == right  # immutable body, independent of sender accumulation


def test_proposal_and_commit_request_identity():
    msg = {'client': 'a', 'timestamp': 0, 'operation': {'first': 1, 'second': 2}}
    for changed in [dict(msg, client='b'), dict(msg, timestamp=1),
                    dict(msg, operation={'first': 2, 'second': 1})]:
        assert PrePrepare(0, msg) != PrePrepare(1, changed)
    assert ReplicaCommit(0, 1, 2, 3, 4, 5, 'a') == ReplicaCommit(1, 1, 2, 3, 4, 5, 'a')
    assert ReplicaCommit(0, 1, 2, 3, 4, 5, 'a') != ReplicaCommit(1, 1, 2, 3, 4, 6, 'a')
    assert ReplicaCommit(0, 1, 2, 3, 4, 5, 'a') != ReplicaCommit(1, 1, 2, 3, 4, 5, 'b')


def certificate(seq=1):
    return {'seq-number': seq, 'messages': [
        {'type': 'PRE-PREPARE', 'digest': 'a'},
        {'type': 'PREPARE', 'replica-id': 2, 'digest': 'a'}]}


def test_unique_sequence_map_order_is_irrelevant():
    a = {'type': 'VIEW-CHANGE', 'prepared-proofs': [certificate(1), certificate(2)]}
    b = copy.deepcopy(a)
    b['prepared-proofs'].reverse()
    assert ViewChange(0, a) == ViewChange(1, b)
    assert NewView(0, {'view-change-proofs': [a]}) == NewView(1, {'view-change-proofs': [b]})


def test_nested_signer_and_certificate_contents_matter():
    a = {'type': 'VIEW-CHANGE', 'prepared-proofs': [certificate()]}
    b = copy.deepcopy(a)
    b['prepared-proofs'][0]['messages'][1]['replica-id'] = 3
    assert ViewChange(0, a) != ViewChange(1, b)
    assert NewView(0, {'view-change-proofs': [a]}) != NewView(1, {'view-change-proofs': [b]})


def test_duplicates_and_operational_list_order_are_preserved():
    first, second = certificate(), certificate()
    second['messages'][0]['digest'] = 'b'
    a = {'type': 'VIEW-CHANGE', 'prepared-proofs': [first, second]}
    b = dict(a, **{'prepared-proofs': [second, first]})
    assert ViewChange(0, a) != ViewChange(1, b)
    a = {'type': 'VIEW-CHANGE', 'prepared-proofs': [first]}
    b = copy.deepcopy(a)
    b['prepared-proofs'][0]['messages'].reverse()
    assert ViewChange(0, a) != ViewChange(1, b)
    for field in ['view-change-proofs', 'prepared-proofs']:
        assert NewView(0, {field: [first, second]}) != NewView(1, {field: [second, first]})
        assert NewView(0, {field: [first]}) != NewView(1, {field: [first, first]})


def test_distinct_bodies_cannot_satisfy_two_sender_threshold():
    predicate = Predicate(Prepare, Commit, 2, [])
    for digest, expected in [('a', True), ('b', False)]:
        messages = [Prepare(0, {'digest': 'a'}), Prepare(1, {'digest': digest}), Commit(2, {})]
        state = PBFTProtocol.evaluate_messages(messages, {(Prepare, Commit): [predicate]})[0]
        assert state.observed == expected
        assert state.observed_true == expected
