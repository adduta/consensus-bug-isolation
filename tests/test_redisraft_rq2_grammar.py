import operator

from src.analysis.cache import build_predicates
from src.analysis.redisraft_grammar import SchedulerGrammar, receiver_protocol, clear_predicate_name
from src.protocols.redisraft import AppendEntries, AppendEntriesResp, RequestVoteResp


def test_catalogue_exact_typed_relations_and_thresholds():
    protocol = receiver_protocol('v1.5')
    predicates, _ = build_predicates(protocol, max_assertions=1)
    actual = {(p.typeL, a.fieldL, p.typeR, a.fieldR, a.op) for p in predicates for a in p.assertions}
    expected = {(lt, lf, rt, rf, op) for lt, lf, _ in protocol.get_fields()
                for rt, rf, _ in protocol.get_fields()
                for op in protocol.RELATIONS.get((lf, rf), ())
                if not (lf == rf == 'reject' and lt != rt)}
    assert actual == expected
    assert not any('request_term' in (lf, rf) for _, lf, _, rf, _ in actual)
    assert all(p.threshold in protocol.get_predicate_thresholds(p.typeL) for p in predicates)
    assert (AppendEntries, 'term', AppendEntriesResp, 'term', operator.eq) in actual
    assert (AppendEntries, 'peers', RequestVoteResp, 'peers', operator.eq) in actual
    old = SchedulerGrammar(1, receiver_protocol('v1.4'))
    new = SchedulerGrammar(1, protocol)
    assert len(old.names) == 1287
    assert len(new.names) == len(set(new.names)) < len(old.names)
    assert set(new.names) < {clear_predicate_name(n) for n in old.names}


def test_display_names_and_intra_evaluator():
    grammar = SchedulerGrammar(1, receiver_protocol('v1.5'))
    assert any('left.peers == right.peers' in n for n in grammar.names)
    assert any('message.leader_commit < message.prev_log_idx' in n for n in grammar.names)
    assert any('message.request_term > message.term' in n for n in grammar.names)
    message = RequestVoteResp({'from': 1, 'to': 2, 'term': 2, 'request_term': 3, 'reject': True})
    truth, observed = grammar.evaluate_streams({(1, 1): [message]})
    key = next(n for n in grammar.names if 'at least 1 RequestVoteResp where message.request_term > message.term' in n and n.endswith('> 0'))
    assert key in truth and key in observed


def test_v15_evaluation_is_semantic_subset_of_v14():
    streams = {(1, 1): [AppendEntries({'from': 1, 'to': 2, 'term': 1, 'index': 3, 'commit': 1}),
                        AppendEntriesResp({'from': 3, 'to': 2, 'term': 2, 'index': 4, 'reject': False})]}
    old = SchedulerGrammar(2, receiver_protocol('v1.4'))
    new = SchedulerGrammar(2, receiver_protocol('v1.5'))
    old_true, old_obs = old.evaluate_streams(streams)
    new_true, new_obs = new.evaluate_streams(streams)
    assert new_true == {clear_predicate_name(n) for n in old_true} & set(new.names)
    assert new_obs == {clear_predicate_name(n) for n in old_obs} & set(new.names)
