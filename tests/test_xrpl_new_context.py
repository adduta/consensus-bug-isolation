import numpy as np
import pytest

from scripts.ablate_xrpl_new_context import convert_state, best_fit_rows, summarize
from scripts.xrpl_new_isolation import select_and_score, verify_selection_with_sets
from src.protocols.xrpl_new import aggregate_observers
from src.protocols.pbft import PBFTProtocol
from src.protocols.redisraft import RedisRaftProtocol


def test_any_observer_default_and_original_variant():
    nodes = {0: ([True, False], [True, False])}
    groups = [(0,1,2,3)]
    observed, true = aggregate_observers(nodes, groups, 2, 7)
    assert observed.tolist() == [True]*4+[False]*10
    assert true.tolist() == [True]+[False]*13
    old, old_true = aggregate_observers(nodes, groups, 2, 7, 'threshold_observers_v1')
    assert old.tolist() == [True]+[False]*13
    assert np.array_equal(true, old_true)
    with pytest.raises(ValueError):
        aggregate_observers(nodes, groups, 2, 7, 'typo')


def test_shared_protocol_context_and_truth():
    # Shared report builder supplies all variants once any node observes the base.
    for protocol in (PBFTProtocol(), RedisRaftProtocol()):
        wrapped = protocol.wrap_observations('p', {0})
        width = len(wrapped)
        observed, true = aggregate_observers({0:([True],[True])}, [tuple(range(width))], 1, width)
        assert observed.all()
        assert true.tolist() == list(wrapped.values())
        observed, true = aggregate_observers({0:([False],[False])}, [tuple(range(width))], 1, width)
        assert not observed.any() and not true.any()


@pytest.mark.parametrize('groups', [[tuple(range(7))], [(0,1,2,3,4),(2,3,4,5,6)]])
def test_retained_state_conversion_matches_direct_node_aggregation(groups):
    rng = np.random.default_rng(42)
    for _ in range(50):
        obs = rng.integers(0,2,(7,12)).astype(bool)
        true = rng.integers(0,2,(7,12)).astype(bool) & obs
        nodes = {n:(obs[n],true[n]) for n in range(7)}
        old_o, old_t = aggregate_observers(nodes, groups, 12, 7, 'threshold_observers_v1')
        new_o, new_t = aggregate_observers(nodes, groups, 12, 7)
        state = dict(id='a', observed=old_o.nonzero()[0].tolist(), true=old_t.nonzero()[0].tolist())
        converted = convert_state(state, groups, range(7), 7, 12)
        assert converted['observed'] == new_o.nonzero()[0].tolist()
        assert converted['true'] == new_t.nonzero()[0].tolist()
        assert convert_state(state, groups, range(7), 7, 12) == converted


def test_conversion_rejects_incomplete_groups_and_bad_states():
    with pytest.raises(ValueError, match='cover'):
        convert_state(dict(observed=[],true=[]), [(0,)], range(2), 2, 1)
    with pytest.raises(ValueError, match='downward'):
        convert_state(dict(observed=[1],true=[]), [(0,1)], range(2), 2, 1)


def test_ranking_context_change_and_repeat(tmp_path):
    cohort = [dict(id='f1',outcome='violation',violation_type='A',label_source='fixture'),
              dict(id='f2',outcome='violation',violation_type='B',label_source='fixture'),
              dict(id='s',outcome='ok',violation_type='',label_source='fixture')]
    states = [dict(id='f1',observed=[0,1],true=[0,1]),
              dict(id='f2',observed=[0,1],true=[]),dict(id='s',observed=[0],true=[])]
    names = ['p > 0','p > 1']
    old, old_metrics = select_and_score(cohort,names,states)
    converted = [convert_state(s,[(0,1)],range(2),2,1) for s in states]
    new, metrics = select_and_score(cohort,names,converted)
    assert new == select_and_score(cohort,names,converted)[0]
    verify_selection_with_sets(cohort,names,converted,new)
    summarize(tmp_path,new,metrics,old_metrics,cohort)
    assert best_fit_rows(metrics)[0]['label'] == 'A'
