import copy
import numpy as np
import pytest

from scripts.ablate_redisraft_context import CountGrammar, accumulator
from scripts.ablate_pbft_context import vectors
from scripts.run_redisraft_ablation_study import native_replay
from src.analysis.redisraft_grammar import SchedulerGrammar
from src.analysis.ablation import select_groups
from src.protocols.redisraft_local_v5 import LocalAugmentedProtocol, LogRestore, LogRead


def event(cls,seq,applied,target=-1):
    return cls(dict(node='1',boot=1,receive_seq=seq,local=dict(index=3,term=2,commit=1,
        applied=applied,phase=0,target=target,context=1,outcome=-1,call_id=seq,read_id=seq)))


def test_physical_nodes_not_boots_and_native_equivalence():
    grammar=CountGrammar(1,LocalAugmentedProtocol())
    native=SchedulerGrammar(1,LocalAugmentedProtocol())
    pair=[event(LogRestore,1,1),event(LogRead,2,2,1)]
    streams={(0,1):copy.deepcopy(pair),(0,2):copy.deepcopy(pair)}
    assert grammar.evaluate_streams(streams)==native.evaluate_streams(streams)
    o,t=grammar.counts
    assert o.max()==t.max()==1
    any_o,any_t=vectors(o,t,'any_observer_v1',nodes=3)
    strict_o,strict_t=vectors(o,t,'threshold_observers_v1',nodes=3)
    assert np.array_equal(any_t,strict_t)
    assert any_o.sum()==3*strict_o.sum()
    streams[(1,1)]=copy.deepcopy(pair)
    assert grammar.evaluate_streams(streams)==native.evaluate_streams(streams)
    assert grammar.counts[0].max()==grammar.counts[1].max()==2


def test_no_pairs_across_boots_and_invalid_node():
    grammar=CountGrammar(1,LocalAugmentedProtocol())
    streams={(0,1):[event(LogRestore,1,1)],(0,2):[event(LogRead,2,2,1)]}
    assert grammar.evaluate_streams(streams)==(set(),set())
    assert not grammar.counts[0].any()
    with pytest.raises(ValueError):grammar.evaluate_streams({(3,1):[]})


@pytest.mark.parametrize('policy',['any_observer_v1','threshold_observers_v1'])
def test_selection_replay_with_unknown_labels(tmp_path,policy):
    rows=[dict(id=str(i),successful=i>=5,labels=['A'] if i==0 else [],known_labels=['A'] if i!=1 else []) for i in range(9)]
    rng=np.random.default_rng(31)
    o=rng.integers(0,4,(9,5),dtype=np.uint8)
    t=np.minimum(o,rng.integers(0,4,(9,5),dtype=np.uint8))
    names=[f'p{i} > {j}' for i in range(5) for j in range(3)]
    acc=accumulator(rows,names,o,t,policy)
    selection=select_groups(acc,LocalAugmentedProtocol().filter_aggregation)
    assert native_replay(acc,selection,tmp_path/'native.log')['passed']
    assert selection==select_groups(accumulator(rows,names,o,t,policy),LocalAugmentedProtocol().filter_aggregation)
