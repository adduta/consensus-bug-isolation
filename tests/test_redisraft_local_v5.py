import hashlib
import json
import operator

import pytest

from src.protocols.redisraft_local_v5 import (
    LocalNetworkProtocol, LocalAugmentedProtocol, read_local_events,
    LogRestore, LogRead, LogApply, LogPersist, project_local_events,
)
from src.analysis.redisraft_grammar import SchedulerGrammar
from src.models.predicates import Assertion, Predicate


def row(seq, op=None, phase=0, call=0, parent=0, target=2, context=1):
    result = dict(schema_version=5,node='2',boot=1,pid=123,receive_seq=seq,
                  event='process_start' if op is None else 'local_state')
    if op is not None:
        local = dict(operation=op,phase=phase,index=3,term=2,commit=1,applied=1)
        if op in (4,5,6):
            local.update(target=target,context=context,outcome=-1 if phase==0 else 1,
                         first=1,count=3,call_id=call,read_id=parent)
            if op==4:local.update(outcome=0,target=-1)
        result['local']=local
    return result


def write_case(path, rows):
    manifest=dict(schema_version=5,iteration=0,benchmark='tlc',finalized=True,
        boundary='serialized_network_local_handoff',writer='external-harness-collector',
        transport='unix-seqpacket',flush_policy='collector-close-fsync',
        invariant='inbox_visibility_implies_completed_receipt_handoff',
        local_events='append_restore_apply_read_decode_v1',sequence_lock='shared_receipt_mutex',
        node_boots={'1':1,'2':1,'3':1})
    (path/'manifest.json').write_text(json.dumps(manifest))
    (path/'node_2_boot_1.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in rows))
    return {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in path.iterdir()}


def sample():
    return [row(0),row(1,2),row(2,5,call=1,parent=1),row(3,6,call=2,parent=1),
        row(4,6,phase=1,call=2,parent=1),row(5,5,phase=1,call=1,parent=1),
        row(6,4,phase=1),row(7,2,phase=1)]


def test_shared_restoration_observations_and_feature_controls(tmp_path):
    hashes=write_case(tmp_path,sample())
    streams=read_local_events(tmp_path,0,hashes)
    small=SchedulerGrammar(2,LocalNetworkProtocol())
    large=SchedulerGrammar(2,LocalAugmentedProtocol())
    control={k:[e for e in events if type(e).__name__=='LogRestore'] for k,events in streams.items()}
    before=small.evaluate_streams(control)
    after=large.evaluate_streams(streams)
    assert len(small.names)==15975
    assert len(large.names)==128400
    assert all(b==a&set(small.names) for b,a in zip(before,after))
    assert not any('call_id' in name or 'read_id' in name or 'LogApply' in name or 'LogPersist' in name for name in large.names)
    assert any('LogDecode' in name for name in after[1])


def test_crash_with_open_read_decode_is_valid(tmp_path):
    hashes=write_case(tmp_path,sample()[:4])
    assert len(read_local_events(tmp_path,0,hashes)[1,1])==3


@pytest.mark.parametrize('fault',['return_without_start','bad_parent','changed_target','reused_call',
                                 'wrong_outcome','unexpected_field','sequence','hash'])
def test_invalid_evidence_rejected(tmp_path,fault):
    rows=sample()
    if fault=='return_without_start':rows[3]['local']['phase']=1;rows[3]['local']['outcome']=1
    if fault=='bad_parent':rows[3]['local']['read_id']=999
    if fault=='changed_target':rows[4]['local']['target']=99
    if fault=='reused_call':rows[3]['local']['call_id']=1
    if fault=='wrong_outcome':rows[3]['local']['outcome']=0
    if fault=='unexpected_field':rows[3]['local']['diagnosis']='bug'
    if fault=='sequence':rows[3]['receive_seq']=10
    hashes=write_case(tmp_path,rows)
    if fault=='hash':hashes['node_2_boot_1.jsonl']='0'*64
    with pytest.raises(ValueError):read_local_events(tmp_path,0,hashes)


def test_local_pairs_require_same_node_and_boot_and_count_distinct_nodes():
    grammar = SchedulerGrammar(2, LocalAugmentedProtocol())
    left_row = row(1, 2)
    right_row = row(2, 5, call=1, parent=1, target=1)
    left, right = LogRestore(left_row), LogRead(right_row)
    predicate = str(Predicate(LogRestore, LogRead, 1, [Assertion('applied','target',operator.eq)]))
    key = f'"{predicate}" > 0'
    two_nodes = f'"{predicate}" > 1'
    for streams in ({(0,1):[left],(1,1):[right]}, {(0,1):[left],(0,2):[right]}):
        truth, observed = grammar.evaluate_streams(streams)
        assert key not in truth and key not in observed
    truth, observed = grammar.evaluate_streams({(0,1):[left,right],(0,2):[left,right]})
    assert key in truth and two_nodes in observed and two_nodes not in truth
    assert two_nodes in grammar.evaluate_streams({(0,1):[left,right],(1,1):[left,right]})[0]


def test_projection_excludes_application_persistence_and_preserves_stream_keys():
    events = [LogRestore(row(1,2)), LogApply(row(2,3)), LogPersist(row(3,1)), LogRead(row(4,5,call=1,parent=1))]
    streams = {(1,2):events}
    assert project_local_events(streams,'restoration') == {(1,2):[events[0]]}
    assert project_local_events(streams,'read-decode') == {(1,2):[events[0],events[3]]}
    with pytest.raises(ValueError):
        project_local_events(streams,'unknown')
