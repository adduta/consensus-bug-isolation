import itertools
import operator
import random

import pytest

from src.analysis.cache import build_predicates, evaluate_messages
from src.analysis.redisraft_grammar import SchedulerGrammar
from src.models.messages import Proposal, _PEER_SETS
from src.models.predicates import Assertion, Predicate
from src.protocols.pbft import PBFTProtocol, Prepare
from src.protocols.redisraft import (
    RedisRaftProtocol, _parse_events, AppendEntries, AppendEntriesResp,
    RequestVote, RequestVoteResp,
)
from src.protocols.xrpl import XRPLProtocol


def message(term, index=0, to=2, source=1, kind='MsgApp', **extra):
    return {'Name': 'DeliverMessage', 'Params': dict(type=kind,
        term=term, index=index, to=to, **{'from': source}, log_term=1,
        commit=0, entries=[], **extra)}


def name(threshold=1, tolerance=0, comparisons=()):
    pred = Predicate(AppendEntries, AppendEntries, threshold,
                     [Assertion(left, right, op) for left, right, op in comparisons])
    return f'"{pred}" > {tolerance}'


def test_same_pair_conjunction_not_episode_level_intersection():
    grammar = SchedulerGrammar(2)
    term = ('term', 'term', operator.lt)
    index = ('index', 'index', operator.lt)
    conjunction = name(comparisons=[term, index])
    events = [message(1, 3), message(2, 2), message(0, 4)]
    truth, observed = grammar.evaluate(events)
    assert name(comparisons=[term]) in truth
    assert name(comparisons=[index]) in truth
    assert conjunction in observed and conjunction not in truth
    assert conjunction in grammar.evaluate(events + [message(3, 5)])[0]


def test_stream_order_observation_and_empty_input():
    grammar = SchedulerGrammar(1)
    assert grammar.evaluate([]) == (set(), set())
    assert grammar.evaluate([message(1), message(2, to=3)]) == (set(), set())
    key = name(comparisons=[('term', 'term', operator.lt)])
    truth, observed = grammar.evaluate([message(2), message(1)])
    assert key in observed and key not in truth


def test_distinct_senders_prefix_and_receiver_isolation():
    grammar = SchedulerGrammar(1)
    key = name(threshold=2, comparisons=[('term', 'term', operator.lt)])
    a, b, right = message(1), message(1, source=3), message(2)
    assert key in grammar.evaluate([a, b, right])[0]
    # Duplicated forwarding attempts are not distinct sender support.
    assert key not in grammar.evaluate([a, a, right])[1]
    # Same type alone does not justify counting different bodies together.
    assert key not in grammar.evaluate([a, message(0, source=3), right])[1]
    # A later sender must not retroactively satisfy the left threshold.
    assert key not in grammar.evaluate([a, right, b])[1]
    # Even equal bodies cannot accumulate support across destinations.
    assert key not in grammar.evaluate([a, message(1, source=3, to=1), right])[1]
    # The second identical body is the right message, not yet left support.
    assert name(threshold=2) not in grammar.evaluate([a, b])[1]
    assert name(threshold=2) in grammar.evaluate([a, b, a])[0]


def test_process_tolerance_counts_distinct_observers_not_pairs():
    grammar = SchedulerGrammar(1)
    events = [message(1), message(2)] * 3
    truth, observed = grammar.evaluate(events)
    assert all(name(tolerance=t) in observed for t in range(3))
    assert [name(tolerance=t) in truth for t in range(3)] == [True, False, False]
    events += [message(1, to=3), message(2, to=3)]
    assert [name(tolerance=t) in grammar.evaluate(events)[0] for t in range(3)] == [True, True, False]
    events += [message(1, to=1), message(2, to=1)]
    assert all(name(tolerance=t) in grammar.evaluate(events)[0] for t in range(3))


@pytest.mark.parametrize('cls', [AppendEntries, AppendEntriesResp, RequestVote, RequestVoteResp])
def test_network_identity_ignores_only_outer_endpoints(cls):
    params = dict(message(1)['Params'], entries=[{'from': 1, 'Data': 'x'}, {'Data': 'y'}])
    a = cls(params)
    b = cls(dict(params, **{'from': 3, 'to': 1}))
    assert a == b and hash(a) == hash(b)
    assert a.peers == {0} and b.peers == {2}
    assert a != cls(dict(params, entries=[{'from': 2, 'Data': 'x'}, {'Data': 'y'}]))
    assert a != cls(dict(params, entries=list(reversed(params['entries']))))
    assert a != cls(dict(params, reject=False))
    # Identity snapshots do not depend on subsequent raw-dict or peers mutation.
    original_hash = hash(a)
    params['entries'][0]['Data'] = 'changed'
    a.peers.add(1)
    assert hash(a) == original_hash and a == b
    assert a != cls(params)


def test_catalog_bound_and_peer_fields():
    protocol = RedisRaftProtocol()
    fields = protocol.get_fields()
    for cls in (AppendEntries, AppendEntriesResp, RequestVote, RequestVoteResp):
        assert (cls, 'peers', set[int]) in fields
        assert not any(t is cls and f in ('from_', 'to') for t, f, _ in fields)
    single, double = SchedulerGrammar(1), SchedulerGrammar(2)
    assert len(single.names) == len(set(single.names))
    assert single.names == sorted(single.names)
    assert set(single.names) < set(double.names)
    full, _ = build_predicates(protocol)
    bounded = {key for p in full if len(p.assertions) <= 2
               for key in protocol.wrap_observations(str(p), set())}
    assert set(double.names) == bounded


def test_bounded_runner_matches_shared_cached_pipeline(monkeypatch):
    from scripts import main
    protocol = RedisRaftProtocol()
    grammar = SchedulerGrammar(2)
    monkeypatch.setattr(protocol, 'is_successful', lambda path: True)
    rng = random.Random(20260906)
    for _ in range(8):
        events = [message(rng.randrange(2), to=rng.randint(1, 3),
                          source=rng.randint(1, 3)) for _ in range(8)]
        parsed = _parse_events(events)
        cached = {node: evaluate_messages(protocol.filter_messages(parsed, node),
                                          grammar.predicates_by_type)
                  for node in range(3)}
        monkeypatch.setattr(main, 'load_predicate_cache', lambda args: cached[args[1]])
        report = main.process_run_to_report(('synthetic', protocol))
        truth, observed = grammar.evaluate(events)
        assert report.observations == {key: key in truth for key in observed}


def test_xrpl_first_pbft_and_redisraft_have_identical_prefix_states():
    # Equivalent tiny streams, with repeated bodies/senders and changing bodies.
    # Exhaust all streams up to length four, including threshold-boundary cases.
    keys = list(_PEER_SETS)
    constructors = [
        (Proposal, lambda sender, body: Proposal(dict(peer_id=keys[sender],
            close_time=body, previous_ledger='00', propose_seq=0, transaction_hash='00'))),
        (Prepare, lambda sender, body: Prepare(sender, {'view-number': body})),
        (AppendEntries, lambda sender, body: AppendEntries(
            message(body, source=sender + 1)['Params'])),
    ]
    alphabet = [(0, 1), (1, 1), (2, 1), (0, 2)]
    for length in range(5):
        for sequence in itertools.product(alphabet, repeat=length):
            results = []
            for cls, make in constructors:
                messages = [make(sender, body) for sender, body in sequence]
                peers_before = [set(m.peers) for m in messages]
                predicates = [Predicate(cls, cls, threshold, assertions)
                              for threshold in (1, 2, 3)
                              for assertions in ([], [Assertion('peers', 'peers', operator.eq)],
                                                 [Assertion('peers', 'peers', set.issubset)],
                                                 [Assertion('peers', 'peers', set.isdisjoint)])]
                states = evaluate_messages(messages, {(cls, cls): predicates})
                results.append([(s.observed, s.observed_true) for s in states])
                assert [m.peers for m in messages] == peers_before
            assert results[0] == results[1] == results[2]


@pytest.mark.parametrize('nodes', [set(), {0}, {0, 1}, {0, 1, 2}])
def test_tolerances_match_xrpl_within_one_unl_and_pbft(nodes):
    # XRPL has UNL-specific counting. RedisRaft has one three-node cluster.
    results = [p.wrap_observations('predicate', nodes)
               for p in (XRPLProtocol(), PBFTProtocol(), RedisRaftProtocol())]
    for tolerance in range(3):
        key = f'"predicate" > {tolerance}'
        assert all(result[key] == (len(nodes) > tolerance) for result in results)
    with pytest.raises(ValueError):
        RedisRaftProtocol().wrap_observations('predicate', {3})


def test_invalid_bound():
    with pytest.raises(ValueError):
        SchedulerGrammar(3)
