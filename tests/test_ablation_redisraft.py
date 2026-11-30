"""RedisRaft rerun guards and native boot/observer semantics."""
import json

import numpy as np
import pytest

from scripts.run_redisraft_ablation_study import native_replay, state_vectors
from src.analysis.ablation import ObservationAccumulator, select_groups
from src.analysis.ablation_redisraft import build_context, evaluate_streams, selected_witness
from src.analysis.redisraft_grammar import SchedulerGrammar
from src.protocols.redisraft_local_v5 import LocalAugmentedProtocol, LogRestore, LogRead


@pytest.fixture(scope='module')
def context():
    network=['AppendEntries','AppendEntriesResp','RequestVote','RequestVoteResp']
    local=['LogRestore','RestoreResult','LogRead','LogDecode']
    return build_context(dict(protocol='redisraft',max_comparisons=1,local_events=local,
        views=[dict(name='N',events=network),dict(name='R',events=network+local[:1]),
               dict(name='ALL',events=network+local)]))


def events():
    def row(seq,op,target=-1):
        return dict(node='1',boot=1,receive_seq=seq,local=dict(index=3,term=2,commit=1,
            applied=1,phase=0,target=target,context=1,outcome=-1,call_id=seq,read_id=seq))
    return LogRestore(row(1,2)),LogRead(row(2,5,1))


def test_native_catalogue_counts_and_existing_saved_vocabulary(context):
    _,ctx=context
    assert [len(c['names']) for c in ctx.values()]==[1260,1899,6708]
    assert not any('LogApply' in n or 'LogPersist' in n for c in ctx.values() for n in c['names'])


def test_native_boot_local_evaluation_preserves_inputs(context):
    protocol,ctx=context
    left,right=events()
    streams={(0,1):[left,right],(0,2):[left,right]}
    before=[set(e.peers) for e in streams[0,1]]
    observed,true=evaluate_streams(protocol,ctx['ALL'],streams)
    expected_true,expected_observed=SchedulerGrammar(1,LocalAugmentedProtocol()).evaluate_streams(streams)
    assert {n for n,v in zip(ctx['ALL']['names'],true) if v}==expected_true
    assert {n for n,v in zip(ctx['ALL']['names'],observed) if v}==expected_observed
    assert before==[set(e.peers) for e in streams[0,1]]
    o,t=evaluate_streams(protocol,ctx['N'],streams)
    assert not o.any() and not t.any()


def test_witness_cannot_cross_boot_or_count_restarts_as_nodes(context):
    protocol,ctx=context
    left,right=events()
    p=ctx['ALL']['by_name']['Predicate(at least 1 LogRestore -> LogRead where applied eq target)']
    with pytest.raises(ValueError):
        selected_witness(protocol,p,{(0,1):[left],(0,2):[right]},0)
    streams={(0,1):[left,right],(0,2):[left,right]}
    witnesses=selected_witness(protocol,p,streams,0)
    assert len(witnesses)==1 and witnesses[0]['left_index']<witnesses[0]['right_index']
    with pytest.raises(ValueError):selected_witness(protocol,p,streams,1)


@pytest.mark.parametrize('row',[
    dict(true=[0,0],observed=[0]),dict(true=[3],observed=[0]),
    dict(true=[True],observed=[0]),dict(true=[0],observed=[]),
    dict(true=[],observed='missing'),
])
def test_invalid_saved_states_fail_loudly(row):
    with pytest.raises(ValueError):state_vectors(row,3)


def test_saved_false_and_unobserved_remain_distinct():
    observed,true=state_vectors(dict(true=[0],observed=[0,1]),3)
    assert observed.tolist()==[True,True,False]
    assert true.tolist()==[True,False,False]


def test_production_replay_includes_all_rounds_and_singletons(tmp_path):
    cohort=[dict(id=n,successful=n.startswith('s')) for n in ['f0','f1','f2','s0','s1']]
    acc=ObservationAccumulator(cohort,['a','b'])
    for row in cohort:
        acc.add(row['id'],[True,True],[row['id'] in ('f0','f1'),row['id']=='f2'])
    selection=select_groups(acc,lambda a:a)
    receipt=native_replay(acc,selection,tmp_path/'native.log')
    assert receipt['passed'] and len(receipt['rounds'])==2
    assert receipt['rounds'][-1]['importance']==0
    assert len(receipt['rounds'][-1]['assigned'])==1
