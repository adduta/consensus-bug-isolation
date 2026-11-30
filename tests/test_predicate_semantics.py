import itertools
import operator

import pytest

from src.analysis.cache import evaluate_messages, CachedPredicate
from src.models.predicates import Assertion, Predicate
from src.protocols.pbft import (
    PBFTProtocol, ViewChange, NewView, PrePrepare, Prepare, Commit, Reply,
    _parse_inboxes_from_log,
)


@pytest.mark.parametrize('cls', [ViewChange, NewView, PrePrepare, Prepare, Commit, Reply])
def test_exact_body_identity_and_sender_separation(cls):
    body = {'view-number': 1, 'replica-id': 0, 'prepared-proofs': [
        {'messages': [{'replica-id': 2}], 'seq-number': 1}]}
    a = cls(0, body)
    b = cls(1, dict(body, **{'replica-id': 1}))
    assert a == b and hash(a) == hash(b)
    different = dict(body, **{'prepared-proofs': [
        {'messages': [{'replica-id': 3}], 'seq-number': 1}]})
    assert a != cls(1, different)
    body['prepared-proofs'].clear()
    assert a == b  # Key is an immutable snapshot.


def test_proof_order_and_missing_fields_are_not_silently_normalized():
    assert ViewChange(0, {'prepared-proofs': [1, 2]}) != ViewChange(1, {'prepared-proofs': [2, 1]})
    assert Prepare(0, {}) != Prepare(1, {'digest': ''})


def reference(messages, predicate):
    # Literal occurrence-based reference: no hash table, copies or PredicateState.
    seen = []
    observed = true = False
    for right in messages:
        rs = set(right.peers)
        for prior in seen:
            if prior == right:
                rs |= prior.peers
        for left in seen:
            ls = set().union(*(x.peers for x in seen if x == left))
            if not (isinstance(left, predicate.typeL) and isinstance(right, predicate.typeR)
                    and len(ls) >= predicate.threshold):
                continue
            observed = True
            def field(msg, peers, name):
                return peers if name == 'peers' else getattr(msg, name)
            true |= all(a.op(field(left, ls, a.fieldL), field(right, rs, a.fieldR))
                        for a in predicate.assertions)
        seen.append(right)
    return observed, true


def test_evaluator_matches_literal_reference_and_preserves_input():
    alphabet = [Prepare(sender, {'view-number': view})
                for sender, view in itertools.product(range(2), range(2))]
    predicates = [Predicate(Prepare, Prepare, threshold, [assertion])
                  for threshold in (1, 2, 3)
                  for assertion in (Assertion('view_no', 'view_no', operator.eq),
                                    Assertion('view_no', 'view_no', operator.ne),
                                    Assertion('peers', 'peers', set.issubset),
                                    Assertion('peers', 'peers', set.isdisjoint))]
    for length in range(5):
        for messages in itertools.product(alphabet, repeat=length):
            before = [set(m.peers) for m in messages]
            for _ in range(2):  # Repeat on the same parsed objects.
                states = evaluate_messages(messages, {(Prepare, Prepare): predicates})
                assert [(s.observed, s.observed_true) for s in states] == [
                    reference(messages, p) for p in predicates]
            assert [m.peers for m in messages] == before


def test_different_proofs_cannot_form_equal_body_threshold():
    messages = [ViewChange(0, {'new-view-number': 1, 'prepared-proofs': []}),
                ViewChange(1, {'new-view-number': 1, 'prepared-proofs': [{'seq-number': 2}]}),
                NewView(2, {'new-view-number': 2})]
    p = Predicate(ViewChange, NewView, 2, [])
    state = evaluate_messages(messages, {(ViewChange, NewView): [p]})[0]
    assert not state.observed and not state.observed_true


def test_clients_are_separate_and_do_not_count_as_replicas():
    text = 'Sent: 1 -> 0 {"type":"PREPARE"} ##1\n'
    text += 'Sent reply: 2 -> Client {"type":"REPLY","client-id":"a"} ##2\n'
    text += 'Sent reply: 3 -> Client {"type":"REPLY","client-id":"b"} ##3\n'
    inboxes = _parse_inboxes_from_log(text)
    assert set(inboxes) == {0, 'client:a', 'client:b'}
    assert len(inboxes[0]) == 1
    protocol = PBFTProtocol()
    assert list(protocol.wrap_observations('p', {0, 1}).values()) == [True, True, False, False]
    with pytest.raises(ValueError):
        protocol.wrap_observations('p', {'client:a'})


def test_report_excludes_unobserved_and_preserves_observed_false(monkeypatch):
    from scripts import main
    protocol = PBFTProtocol()
    monkeypatch.setattr(protocol, 'is_successful', lambda _: True)
    monkeypatch.setattr(main, 'load_predicate_cache', lambda _: [
        CachedPredicate(False, False, 'absent'), CachedPredicate(True, False, 'false'),
        CachedPredicate(True, True, 'true')])
    report = main.process_run_to_report(('example', protocol))
    assert not any('absent' in name for name in report.observations)
    assert report.observations['"false" > 0'] is False
    assert report.observations['"true" > 3'] is True


def test_comparison_uses_repository_grouping_rules():
    from src.analysis.fault_localization import Report, aggregate
    from src.analysis.group_quality import isolate_groups
    from scripts.compare_predicate_semantics import group
    reports = [Report(False, {0: True, 4: False}, 'a'),
               Report(False, {0: True, 4: True}, 'b'),
               Report(False, {0: False, 4: True}, 'c'),
               Report(True, {0: False, 4: False}, 'd')]
    expected = isolate_groups(reports)
    actual = group(aggregate(reports), {'a', 'b', 'c'}, ['p', 'q'])
    assert [g['assigned'] for g in actual['groups']] == [g['assigned'] for g in expected['groups']]
    assert [g['importance'] for g in actual['groups']] == [g['importance'] for g in expected['groups']]
    assert actual['unassigned'] == expected['unassigned']


def test_cache_to_report_end_to_end(tmp_path):
    from src.analysis.cache import generate_predicate_cache, set_protocol
    from scripts.main import process_run_to_report
    class SmallPBFT(PBFTProtocol):
        def get_fields(self):
            return [(Prepare, 'view_no', 'view_current')]
    path = tmp_path / 'out1.txt'
    path.write_text('Sent: 1 -> 0 {"type":"PREPARE","view-number":1} ##1\n'
                    'Sent: 2 -> 0 {"type":"PREPARE","view-number":2} ##2\n'
                    'Task completed\n')
    protocol = SmallPBFT()
    set_protocol(protocol)
    for node in range(4):
        generate_predicate_cache((str(path), node))
    report = process_run_to_report((str(path), protocol))
    assert report.successful
    assert report.observations
    assert not any('at least 2 ' in name for name in report.observations)
    ne = [v for k, v in report.observations.items() if 'view_no ne view_no' in k and k.endswith('> 0')]
    assert ne == [True]
