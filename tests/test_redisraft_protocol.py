import json
import operator
from pathlib import Path

import pytest

from src.protocols.redisraft import RedisRaftProtocol, _parse_events, _node_id, _term_oracle, AppendEntries
from src.protocols.redisraft_evidence import parse_reports, feedback_errors
from src.analysis import cache
from src.models.predicates import Assertion, Predicate


def report(frame, node=1, complete=True):
    return (f'logs for node: {node}\n=== REDIS BUG REPORT START ===\n'
            '------ STACK TRACE ------\n'
            f'/Fuzzing/redisraft.so({frame}+0x1)\n' +
            ('=== REDIS BUG REPORT END\n' if complete else '')).encode()


def episode(tmp_path, log=b'normal log', trace=True):
    (tmp_path/'messages.json').write_text('[]')
    (tmp_path/'status.json').write_text(json.dumps({'benchmark':'tlc','iter':int(tmp_path.name[5:]) if tmp_path.name.startswith('iter_') else 0,'success':True,'redis_bug':False,'choices':[{'Type':'Crash'}]}))
    if trace:
        (tmp_path/'trace.json').write_text(json.dumps({'trace':{'Choices':[{'Type':'Crash'}]},'event_trace':{'Events':[]},'state_trace':[{'Key':1,'Repr':'x'}]}))
    if log is not None:
        (tmp_path/'log').write_bytes(log)
    return str(tmp_path)


def test_unflagged_crash_and_multiple_families(tmp_path):
    path=episode(tmp_path,report('raft_get_entry_from_idx')+report('raft_node_set_addition_committed',2))
    p=RedisRaftProtocol()
    assert p.classify_run(path)=={'log_entry_read','node_addition_flag'}
    assert not p.is_successful(path)
    assert len(p.outcome(path)['reports'])==2


@pytest.mark.parametrize('log,trace',[(None,True),(b'',True),(b'normal',False)])
def test_missing_never_passes(tmp_path,log,trace):
    p=RedisRaftProtocol()
    assert not p.is_successful(episode(tmp_path,log,trace))
    assert p.outcome(str(tmp_path))['exclusions']


def test_truncated_report_preserves_evidence():
    rows=parse_reports(report('raft_get_entry_from_idx',complete=False))
    assert rows[0]['family']=='log_entry_read'
    assert not rows[0]['complete']
    assert rows[0]['restart_id'] is None
    assert rows[0]['first_failure_order'] is None


def test_instrumentation_excluded(tmp_path):
    p=RedisRaftProtocol()
    path=episode(tmp_path,report('redis_test_map_exists_index'))
    assert p.outcome(path)['outcome']=='instrumentation_failure'
    assert p.select_cohort([path])==[]


def test_unknown_report_not_target_or_pass(tmp_path):
    p=RedisRaftProtocol()
    path=episode(tmp_path,report('anonymous'))
    assert p.outcome(path)['outcome']=='incomplete_unknown'


def test_feedback_validation():
    assert feedback_errors({'benchmark':'tlc','choices':[]},{'state_trace':[]})
    assert feedback_errors({'benchmark':'random'},None)
    assert feedback_errors({'benchmark':'tlc','choices':[]},{'trace':[1],'event_trace':{'Events':[1]},'state_trace':[]})


def test_interleaved_report_is_uncertain():
    data=report('raft_get_entry_from_idx').replace(b'------ STACK TRACE ------',b'------ STACK TRACE ------\n------ STACK TRACE ------')
    row=parse_reports(data)[0]
    assert row['interleaving_suspected']
    assert row['confidence']=='ambiguous_report_symptom'


def test_report_time_order_not_combined_node_order():
    a=report('raft_get_entry_from_idx',1).replace(b'------ STACK',b'11:M 05 Sep 2026 12:00:02.000 # crash\n------ STACK')
    b=report('raft_node_set_addition_committed',2).replace(b'------ STACK',b'22:M 05 Sep 2026 12:00:01.000 # crash\n------ STACK')
    rows=parse_reports(a+b)
    assert [r['first_failure_order'] for r in rows]==[1,0]


@pytest.mark.parametrize('value',[0,4,-1,None,True,'x'])
def test_invalid_node(value):
    with pytest.raises(ValueError):
        _node_id(value)


def test_string_node_and_forwarding_order():
    ev={'Name':'DeliverMessage','Params':{'from':'1','to':'2','type':'MsgApp'}}
    events=[dict(ev,Name='SendMessage'),ev,ev]
    messages=_parse_events(events)
    assert len(messages)==2 and messages[0] == messages[1]
    assert messages[0] is not messages[1]
    assert messages[0].event_index==1
    assert messages[0].peers=={0}
    p=RedisRaftProtocol()
    assert p.filter_messages(messages,0)==[]
    assert p.filter_messages(messages,1)==messages
    assert _parse_events([{'Name':'Timeout','Params':{'node':1}}]*2)[0] != _parse_events([{'Name':'Timeout','Params':{'node':1}}]*2)[1]


def test_unsupported_oracle():
    with pytest.raises(NotImplementedError):
        _term_oracle([],[],[])


def test_cache_repeated_pair_and_threshold(tmp_path,monkeypatch):
    p=RedisRaftProtocol()
    episode(tmp_path)
    events=[{'Name':'DeliverMessage','Params':{'from':1,'to':2,'type':'MsgApp','term':2}}]*2
    obj=json.loads((tmp_path/'trace.json').read_text())
    obj['event_trace']['Events']=events
    (tmp_path/'trace.json').write_text(json.dumps(obj))
    pred=Predicate(AppendEntries,AppendEntries,1,[Assertion('term','term',operator.eq)])
    cache.set_protocol(p)
    monkeypatch.setattr(cache,'get_predicates_by_type',lambda p:{(AppendEntries,AppendEntries):[pred]})
    cache.generate_predicate_cache((str(tmp_path),1))
    assert cache.load_predicate_cache((str(tmp_path),1))[0].observed_true
    assert p.predicate_thresholds==(1,2,3)
    old=p.get_cache_path(str(tmp_path),1)
    (tmp_path/'log').write_bytes(report('raft_get_entry_from_idx'))
    assert p.get_cache_path(str(tmp_path),1)!=old


def test_cohort_and_aggregate_cache_identity(tmp_path):
    from scripts.main import _cache_paths_for
    p=RedisRaftProtocol(data_dir=str(tmp_path))
    a=tmp_path/'run_2'/'iter_00000';a.mkdir(parents=True)
    b=tmp_path/'run_2'/'iter_00001';b.mkdir()
    episode(a);episode(b)
    p.select_cohort([str(a)])
    first=_cache_paths_for(p)
    p.select_cohort([str(a),str(b)])
    assert first!=_cache_paths_for(p)
    assert list(p.iter_run_configs())[0][1]==[str(a),str(b)]
    p.select_cohort([str(a)])
    assert p.get_baseline_run_paths()==[str(a)]


def test_run1_tail_quarantine(tmp_path):
    p=RedisRaftProtocol()
    path=tmp_path/'run_1'/'iter_22117';path.mkdir(parents=True)
    episode(path)
    assert 'unverified_feedback_tail' in p.outcome(str(path))['exclusions']


def test_cli_registry():
    from scripts.run_analysis import get_protocol
    assert isinstance(get_protocol('redisraft'),RedisRaftProtocol)


def test_pilot_family_purity_is_not_binary_precision():
    from scripts.redisraft_pilot import metrics
    rows=[{'id':'a','families':['first'],'outcome':'observed_target_crash'},
          {'id':'b','families':['read'],'outcome':'observed_target_crash'},
          {'id':'c','families':[],'outcome':'no_observed_target_failure'}]
    m=metrics(rows,'first',{'a','b','c'})
    assert m['family_precision']==1/3
    assert m['binary_failure_precision']==2/3
    assert m['failure_cluster_purity']==1/2


def test_pred_manifest_validation():
    from scripts.redisraft_pilot import pred_features
    manifest=[dict(kind='BRANCH',file='a.c',line=1,column=2)]
    features,unknown=pred_features(b'PRED BRANCH a.c:1:2 0\nPRED BRANCH a.c:1:2 1\nPRED WHILE b.c:1:1 1\n',manifest)
    assert len(features)==2
    assert unknown=={'WHILE b.c:1:1'}


def test_extraction_preserves_incomplete_and_mismatched_files(tmp_path):
    import tarfile
    import io
    from scripts.extract_redisraft import extract
    archive=tmp_path/'run_7.tar.gz'
    with tarfile.open(archive,'w:gz') as t:
        for name,data in [('run_7/0/tlc_0.status.json',b'{}'),('run_7/0/tlc_0.messages.json',b'[]')]:
            member=tarfile.TarInfo(name);member.size=len(data)
            t.addfile(member,io.BytesIO(data))
    out=tmp_path/'data'
    assert extract(str(archive),str(out))==(1,2)
    manifest=json.loads((out/'run_7'/'extraction-manifest.json').read_text())
    assert manifest[0]['missing']==['log','trace.json']
    (out/'run_7'/'iter_00000'/'status.json').write_text('changed')
    with pytest.raises(ValueError,match='differs'):
        extract(str(archive),str(out))


def test_limited_stats_uses_only_cohort(tmp_path):
    from scripts.analyze import stats
    root=tmp_path/'run_2';root.mkdir()
    for i in (0,1):
        p=root/f'iter_{i:05d}';p.mkdir()
        episode(p,report('raft_get_entry_from_idx'))
    protocol=RedisRaftProtocol(data_dir=str(tmp_path))
    path=str(root/'iter_00000')
    result=stats([path.replace('\\','/')],protocol,True,cohort_paths=[path])
    assert len(result['log_entry_read']['TP'])==1
    assert len(result['log_entry_read']['FN'])==0
