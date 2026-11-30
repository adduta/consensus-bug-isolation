from src.analysis.cache import build_predicates
from src.analysis.fault_localization import Aggregation, most_important
from src.protocols.pbft import PBFTProtocol


def test_exact_score_tie_independent_of_encounter_order():
    first, second = Aggregation(), Aggregation()
    first.failure_true = {'a', 'b'}
    second.failure_true = {'c', 'd'}
    first.successful_false_count = second.successful_false_count = 10
    protocol = PBFTProtocol()
    for pairs in [[('z', first), ('a', second)], [('a', second), ('z', first)]]:
        selected, group = most_important(protocol.filter_aggregation(dict(pairs)), 4)
        assert selected == 'a' and group is second
    second.successful_true_count = 1
    assert most_important(protocol.filter_aggregation({'a': second, 'z': first}), 4)[0] == 'z'


def test_generator_order_is_schema_order():
    protocol = PBFTProtocol()
    predicates, catalog = build_predicates(protocol)
    declared = list(dict.fromkeys(cls for cls, _, _ in protocol.get_fields()))
    assert list(dict.fromkeys(left for left, _ in catalog)) == declared
    assert len(predicates) == 28792


def test_filter_and_sort_are_both_applied():
    assert list(PBFTProtocol(filter_vc=True).filter_aggregation(
        {'z': 1, 'ViewChange': 2, 'a': 3, 'NewView': 4})) == ['a', 'z']
