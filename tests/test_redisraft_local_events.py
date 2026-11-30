import hashlib
import json
import operator

import pytest

from src.analysis.redisraft_grammar import SchedulerGrammar
from src.models.predicates import Assertion,Predicate
from src.protocols.redisraft_local_events import (
    LocalAugmentedProtocol,LocalNetworkProtocol,LogPersist,read_local_events,
)


def write_case(path,rows,second=None):
    manifest=dict(schema_version=4,iteration=0,benchmark='tlc',finalized=True,
                  boundary='serialized_network_local_handoff',writer='external-harness-collector',
                  transport='unix-seqpacket',flush_policy='collector-close-fsync',
                  invariant='inbox_visibility_implies_completed_receipt_handoff',
                  local_events='append_restore_apply_boundaries',sequence_lock='shared_receipt_mutex',
                  node_boots={'1':1,'2':2 if second else 1,'3':1})
    (path/'manifest.json').write_text(json.dumps(manifest))
    (path/'node_2_boot_1.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in rows))
    if second:
        (path/'node_2_boot_2.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in second))
    return {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in path.iterdir()}


def event(seq,kind='process_start',boot=1,index=1,phase=0):
    row=dict(schema_version=4,node='2',boot=boot,pid=100+boot,receive_seq=seq,event=kind)
    if kind=='local_state':
        row['local']=dict(operation=1,phase=phase,index=index,term=1,commit=0,applied=0)
    elif kind=='message_received':
        row['message']=dict(type='request_vote_request',id=str(seq),to='2',**{'from':'1'},
                            data=json.dumps(dict(type='request_vote_request',term=index,last_log_idx=index,last_log_term=1)))
    return row


def local_predicate():
    return '"'+str(Predicate(LogPersist,LogPersist,1,[Assertion('index','index',operator.lt),
                                                      Assertion('phase','phase',operator.ne)]))+'" > 0'


def test_shared_network_values_and_same_pair_local_conjunction(tmp_path):
    rows=[event(0),event(1,'message_received'),event(2,'local_state'),
          event(3,'message_received',index=2),event(4,'local_state',index=2,phase=1)]
    hashes=write_case(tmp_path,rows)
    small=SchedulerGrammar(2,LocalNetworkProtocol());large=SchedulerGrammar(2,LocalAugmentedProtocol())
    network=small.evaluate_streams(read_local_events(tmp_path,0,hashes,False))
    augmented=large.evaluate_streams(read_local_events(tmp_path,0,hashes,True))
    assert len(small.names)==9336 and len(large.names)==44427
    assert set(small.names)<set(large.names)
    assert all(old==new&set(small.names) for old,new in zip(network,augmented))
    assert network[1] and local_predicate() in augmented[0]


def test_no_local_pairs_across_boots(tmp_path):
    hashes=write_case(tmp_path,[event(0),event(1,'local_state')],
                      [event(0,boot=2),event(1,'local_state',boot=2,index=2,phase=1)])
    grammar=SchedulerGrammar(2,LocalAugmentedProtocol())
    truth,observed=grammar.evaluate_streams(read_local_events(tmp_path,0,hashes))
    assert local_predicate() not in observed and local_predicate() not in truth


@pytest.mark.parametrize('fault',['sequence','phase_bool','operation','diagnosis_field','hash','event_kind'])
def test_malformed_local_stream_rejected_for_both_arms(tmp_path,fault):
    rows=[event(0),event(1,'local_state')]
    if fault=='sequence':rows[1]['receive_seq']=2
    elif fault=='phase_bool':rows[1]['local']['phase']=True
    elif fault=='operation':rows[1]['local']['operation']=99
    elif fault=='diagnosis_field':rows[1]['local']['diagnosis']='some_bug'
    elif fault=='event_kind':rows[1]['event']='invented'
    hashes=write_case(tmp_path,rows)
    if fault=='hash':hashes['node_2_boot_1.jsonl']='0'*64
    for include in (True,False):
        with pytest.raises(ValueError):read_local_events(tmp_path,0,hashes,include)
