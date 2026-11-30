import itertools
import random

import pytest

from src.analysis.rq2_metrics import maximum_matching, partition_metrics


def test_matching_is_global_not_independent_best_or_greedy():
    weights = [[9, 8], [8, 0], [0, 0]]
    assert maximum_matching(weights) == [(0, 1), (1, 0)]
    assert maximum_matching([]) == []
    assert maximum_matching([[], []]) == []


def test_matching_matches_bruteforce_rectangular():
    rng = random.Random(7)
    for n,m in itertools.product(range(1,5), repeat=2):
        matrix = [[rng.randrange(5) for _ in range(m)] for _ in range(n)]
        best = max(sum(matrix[i][j] if j < m else 0 for i,j in enumerate(order))
                   for order in itertools.permutations(range(max(n,m)), n))
        assert sum(matrix[i][j] for i,j in maximum_matching(matrix)) == best


def test_bcubed_perfect_merge_split_and_unassigned():
    truth = dict(a='A', b='A', c='B', d='B')
    perfect = partition_metrics([{'a','b'}, {'c','d'}], truth)
    assert perfect['bcubed'] == dict(precision=1, recall=1, f1=1)
    assert perfect['matched_fraction'] == 1
    merged = partition_metrics([set(truth)], truth)
    assert merged['bcubed']['precision'] == .5
    assert merged['bcubed']['recall'] == 1
    assert merged['merge_rate'] == 1
    split = partition_metrics([{'a'}, {'b'}, {'c','d'}], truth)
    assert split['bcubed']['precision'] == 1
    assert split['bcubed']['recall'] == .75
    assert split['fragmentation_rate'] == .5
    none = partition_metrics([], truth)
    assert none['unassigned'] == 4
    assert none['matched_fraction'] == 0
    assert none['bcubed']['recall'] == .5
    with pytest.raises(ValueError, match='Overlapping'):
        partition_metrics([{'a'}, {'a'}], truth)


def test_empty_and_unknown_members_do_not_become_negative_labels():
    assert partition_metrics([{'unknown'}], {})['bcubed']['f1'] is None
    assert partition_metrics([{'known', 'unknown'}], {'known': 'A'})['bcubed']['precision'] == 1
