"""Raw-state view projection agrees with separate native predicate evaluation."""
import numpy as np
import pytest

from scripts.run_redisraft_raw_ablation import observation_vectors, project_states
from src.analysis.ablation_redisraft import build_context, evaluate_streams
from src.protocols.redisraft_local_v5 import LogRestore, LogRead


def test_full_catalog_projection_matches_direct_views_without_filtering_history():
    network = ['AppendEntries','AppendEntriesResp','RequestVote','RequestVoteResp']
    local = ['LogRestore','RestoreResult','LogRead','LogDecode']
    protocol, contexts = build_context(dict(protocol='redisraft',max_comparisons=1,local_events=local,
        views=[dict(name='N',events=network),dict(name='R',events=network+local[:1]),
               dict(name='ALL',events=network+local)]))
    def event(cls, seq, applied, target=-1):
        return cls(dict(node='1',boot=1,receive_seq=seq,local=dict(index=3,term=2,commit=1,
            applied=applied,phase=0,target=target,context=1,outcome=-1,call_id=seq,read_id=seq)))
    streams = {(0,1): [event(LogRestore,1,1), event(LogRead,2,2,1), event(LogRestore,3,3)]}
    names = contexts['ALL']['names']
    full_o, full_t = evaluate_streams(protocol, contexts['ALL'], streams)
    lookup = {n:i for i,n in enumerate(names)}
    masks = {view:np.asarray([lookup[n] for n in ctx['names']],dtype=int) for view,ctx in contexts.items()}
    projected = project_states(full_o, full_t, masks)
    for view, ctx in contexts.items():
        direct_o, direct_t = evaluate_streams(protocol, ctx, streams)
        assert np.array_equal(projected[view][0], direct_o)
        assert np.array_equal(projected[view][1], direct_t)
    assert len(streams[0,1]) == 3


def test_raw_mapping_distinguishes_false_from_absent():
    observed, true = observation_vectors({'a':True,'b':False}, ['a','b','c'])
    assert observed.tolist() == [True,True,False]
    assert true.tolist() == [True,False,False]
    with pytest.raises(ValueError):
        observation_vectors({'unknown':True}, ['a'])
    with pytest.raises(ValueError):
        observation_vectors({'a':1}, ['a'])
