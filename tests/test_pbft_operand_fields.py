"""PBFT operand compatibility preserves native ISOLATION evaluation semantics."""
import operator

from src.analysis.pbft_paper import build_predicates
from src.models.predicates import Assertion, Predicate
from src.protocols.pbft import PBFTProtocol, PrePrepare, ReplicaCommit


def test_both_addition_operands_have_the_same_semantic_domain():
    operands = [(cls, field, tag) for cls, field, tag in PBFTProtocol().get_fields()
                if field.startswith('operation_')]
    assert len(operands) == 4
    assert {tag for _, _, tag in operands} == {'op'}


def test_catalog_adds_cross_operand_comparisons_without_removing_candidates():
    current = PBFTProtocol()
    previous = PBFTProtocol()
    fields = previous.get_fields()
    previous.get_fields = lambda: [
        (cls, field, {'operation_first': 'op_first', 'operation_second': 'op_second'}.get(field, tag))
        for cls, field, tag in fields
    ]
    old, _ = build_predicates(previous)
    new, _ = build_predicates(current)
    old_names, new_names = set(map(str, old)), set(map(str, new))
    assert old_names < new_names
    assert len(new_names - old_names) == 8928
    assert all(1 <= p.threshold <= 4 and len(p.assertions) <= 3 for p in new)
    assert any(p.typeL is PrePrepare and p.typeR is ReplicaCommit and any(
        a.fieldL == 'operation_first' and a.fieldR == 'operation_second'
        and a.op is operator.ne for a in p.assertions) for p in new)


def test_cross_operand_predicate_is_an_observation_not_a_validity_oracle():
    predicate = Predicate(PrePrepare, ReplicaCommit, 1, [
        Assertion('view_no', 'view_no', operator.eq),
        Assertion('seq_no', 'seq_no', operator.eq),
        Assertion('operation_first', 'operation_second', operator.ne),
    ])
    # A legitimate unequal-operand request can satisfy the learned pattern.
    # Its usefulness depends on observed failure association in the workload.
    history = [PrePrepare(0, {'view-number': 0, 'seq-number': 0,
                             'operation': {'first': 1, 'second': 2}, 'timestamp': 0}),
               ReplicaCommit(1, 0, 0, 1, 2, 0)]
    state = PBFTProtocol.evaluate_messages(history, {(PrePrepare, ReplicaCommit): [predicate]})[0]
    assert state.observed and state.observed_true


def test_operand_catalog_invalidates_previous_node_caches():
    current = PBFTProtocol()
    old = PBFTProtocol()
    old.CACHE_VERSION = 'pbft-paper-ba5b6d82-delivery-v2'
    assert current.get_cache_path('run.txt', 0) != old.get_cache_path('run.txt', 0)
