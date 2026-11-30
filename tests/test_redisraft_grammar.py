import random

import pytest

from scripts.redisraft_pilot import catalog, evaluate
from src.analysis.cache import build_predicates
from src.analysis.redisraft_grammar import SchedulerGrammar
from src.protocols.redisraft import RedisRaftProtocol, _parse_events


def message(term, index, to=2, source=1):
    return {'Name': 'DeliverMessage', 'Params': dict(type='MsgApp',
        term=term, index=index, to=to, **{'from': source}, log_term=1,
        commit=0, entries=[])}


def test_same_pair_conjunction_not_episode_level_intersection():
    grammar = SchedulerGrammar(2)
    name = 'AppendEntries->AppendEntries:term lt term AND index lt index'
    events = [message(1, 3), message(2, 2), message(0, 4)]
    truth, observed = grammar.evaluate(events)
    assert 'AppendEntries->AppendEntries:term lt term' in truth
    assert 'AppendEntries->AppendEntries:index lt index' in truth
    assert name in observed and name not in truth
    assert name in grammar.evaluate(events + [message(3, 5)])[0]


def test_stream_order_observation_and_empty_input():
    grammar = SchedulerGrammar(2)
    assert grammar.evaluate([]) == (set(), set())
    assert grammar.evaluate([message(1, 1), message(2, 2, to=3)]) == (set(), set())
    name = 'AppendEntries->AppendEntries:term lt term AND index lt index'
    assert name not in grammar.evaluate([message(2, 2), message(1, 1)])[0]


def test_catalog_and_evaluation_match_legacy_singles():
    grammar = SchedulerGrammar(1)
    assert grammar.names == sorted(x[-1] for x in catalog())
    assert len(grammar.names) == 548
    rng = random.Random(20260906)
    for _ in range(12):
        events = [message(rng.randrange(4), rng.randrange(5),
                          to=rng.randint(1, 3), source=rng.randint(1, 3)) for _ in range(8)]
        assert grammar.evaluate(events) == evaluate(events, catalog())
        rich = SchedulerGrammar(2).evaluate(events)
        assert tuple(s & set(grammar.names) for s in rich) == grammar.evaluate(events)


def test_two_comparisons_match_shared_predicate_semantics():
    protocol = RedisRaftProtocol()
    full, _ = build_predicates(protocol)
    predicates = [p for p in full if len(p.assertions) <= 2]
    def name(p):
        return f'{p.typeL.__name__}->{p.typeR.__name__}:' + (
            ' AND '.join(str(a) for a in p.assertions)
            if p.assertions else 'exists')
    # Full builder uses the same distinct field-pair conjunction policy.
    grammar = SchedulerGrammar(2)
    names = [name(p) for p in predicates]
    assert set(names) == set(grammar.names)
    events = [message(1, 3), message(2, 2), message(0, 4), message(3, 5, to=3)]
    messages = _parse_events(events)
    truth, observed = set(), set()
    for node in range(3):
        stream = protocol.filter_messages(messages, node)
        for pos, right in enumerate(stream):
            for left in stream[:pos]:
                for p, label in zip(predicates, names):
                    if isinstance(left, p.typeL) and isinstance(right, p.typeR):
                        observed.add(label)
                        if p.eval(left, right):
                            truth.add(label)
    assert grammar.evaluate(events) == (truth, observed)


def test_invalid_bound():
    with pytest.raises(ValueError):
        SchedulerGrammar(3)
