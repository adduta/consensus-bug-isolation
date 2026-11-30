import gzip
import hashlib
import json
import shutil
from pathlib import Path

import pytest

from scripts.redisraft_rq2_evaluate import evaluate
from scripts.redisraft_rq2_replay import replay
from scripts import redisraft_rq2_run


def source(tmp_path):
    root = tmp_path/'input'
    root.mkdir()
    (root/'metadata.json').write_text(json.dumps(dict(status='complete', receiver=False,
        max_comparisons=None, elapsed_seconds=1, failure_boundary='complete_certified_scenario')))
    (root/'predicates.json').write_text(json.dumps(['PRED BRANCH x.c:1:2 1']))
    rows, labels = [], []
    with gzip.open(root/'observations.jsonl.gz','wt') as stream:
        for i in range(80):
            name = f'run_0/iter_{i:05d}'
            stream.write(json.dumps(dict(name=name,successful=i>=40,observed=[0],true=[0] if i<40 else []))+'\n')
            row = dict(name=name, classification='paper_matched' if i<40 else 'no_recorded_failure',
                       bug_ids=[3] if i<40 else [], exclusions=[])
            rows.append(row)
            labels.append(dict(run=0,iteration=i,files={},classification=row['classification'],bug_ids=row['bug_ids']))
    (root/'cohort.jsonl').write_text('\n'.join(map(json.dumps,rows))+'\n')
    label_file=tmp_path/'labels.jsonl'
    label_file.write_text('\n'.join(map(json.dumps,labels))+'\n')
    return root,label_file


def test_cache_replay_original_and_evaluation_integration(tmp_path):
    root, labels = source(tmp_path)
    old,new = tmp_path/'old',tmp_path/'new'
    replay(root,old)
    replay(root,new)
    assert json.loads((new/'metadata.json').read_text())['stopping'] == 'original'
    assert not (new/'stopping.json').exists()
    result=evaluate([old,new],labels,tmp_path/'tables')
    assert all(v['primary']['bcubed']['f1']==1 for v in result['methods'].values())
    assert (tmp_path/'tables/primary.csv').is_file()
    assert (tmp_path/'tables/per-bug.csv').is_file()
    assert result['coverage']['complete_single']==1
    with pytest.raises(FileExistsError):
        replay(root,new)
    with pytest.raises(ValueError,match='Frozen cohort missing'):
        replay(root,tmp_path/'missing',cohort={'missing'})


def test_cohort_mismatch_and_changed_binary_outcome_fail(tmp_path):
    root,labels=source(tmp_path)
    replay(root,tmp_path/'all')
    replay(root,tmp_path/'subset',cohort={f'run_0/iter_{i:05d}' for i in range(60)})
    with pytest.raises(ValueError,match='same scenarios'):
        evaluate([tmp_path/'all',tmp_path/'subset'],labels,tmp_path/'tables')
    rows=[json.loads(line) for line in labels.read_text().splitlines()]
    rows[0].update(classification='no_recorded_failure',bug_ids=[])
    labels.write_text('\n'.join(map(json.dumps,rows))+'\n')
    with pytest.raises(ValueError,match='Binary outcome changed'):
        evaluate([tmp_path/'all'],labels,tmp_path/'tables')


def test_diagnostic_ablation_keeps_cohort_and_marks_unassigned(tmp_path):
    root,labels=source(tmp_path)
    result=replay(root,tmp_path/'filtered',exclude_sites=['PRED BRANCH x.c:1:2'])
    assert result['selected']==80 and result['groups']==0
    assert len(result['unassigned'])==40


def test_partial_and_multiple_labels_are_not_forced_into_primary_partition(tmp_path):
    root,labels=source(tmp_path)
    rows=[json.loads(line) for line in labels.read_text().splitlines()]
    rows[0].update(classification='partial_paper_match')
    rows[1].update(bug_ids=[3,4])
    labels.write_text('\n'.join(map(json.dumps,rows))+'\n')
    replay(root,tmp_path/'groups')
    result=evaluate([tmp_path/'groups'],labels,tmp_path/'tables')
    values=next(iter(result['methods'].values()))
    assert values['primary']['n']==38
    assert result['coverage']['multiple']==1
    assert values['per_bug']['3']['TP']==40
    assert values['per_bug']['4']['unknown']==1


def test_comparison_rejects_different_boundary(tmp_path):
    root,labels=source(tmp_path)
    replay(root,tmp_path/'one')
    replay(root,tmp_path/'two')
    meta=tmp_path/'two/metadata.json'
    data=json.loads(meta.read_text()); data['failure_boundary']='first_failure'
    meta.write_text(json.dumps(data))
    with pytest.raises(ValueError,match='same failure boundary'):
        evaluate([tmp_path/'one',tmp_path/'two'],labels,tmp_path/'tables')


def test_paired_pipeline_runs_only_original_stopping(tmp_path, monkeypatch):
    root,labels=source(tmp_path)
    manifest=tmp_path/'manifest.json'
    manifest.write_text('[]')
    config=tmp_path/'config.json'
    config.write_text(json.dumps(dict(grammar='v1.5', max_comparisons=1,
        boundary='complete_certified_scenario', stopping='original', min_bug_support=100,
        diagnostic_ablation_sites=['PRED BRANCH x.c:1:2'],
        diagnostic_ablation_manifest_sha256=hashlib.sha256(manifest.read_bytes()).hexdigest())))
    def extract(data_dir, labels, out, **kwargs):
        shutil.copytree(root,out)
    monkeypatch.setattr(redisraft_rq2_run,'run',extract)
    out=tmp_path/'paired'
    redisraft_rq2_run.paired_run(tmp_path,labels,tmp_path/'validation.json',manifest,out,config)
    evaluation=json.loads((out/'evaluation/evaluation.json').read_text())
    assert {Path(name).name for name in evaluation['methods']} == {
        'receiver-original','pred-original','pred-diagnostic-ablation'}
    for name in evaluation['methods']:
        metadata=json.loads((Path(name)/'metadata.json').read_text())
        assert metadata['stopping']=='original'
        assert metadata['algorithm']=='src.analysis.fault_localization.isolate (unchanged)'


def test_paired_pipeline_rejects_retired_stopping_config(tmp_path):
    config=tmp_path/'config.json'
    config.write_text(json.dumps(dict(grammar='v1.5',boundary='complete_certified_scenario',
                                     stopping='supported')))
    with pytest.raises(ValueError,match='Unsupported final evaluation configuration'):
        redisraft_rq2_run.paired_run(tmp_path,tmp_path/'labels',tmp_path/'validation',
                                   tmp_path/'manifest',tmp_path/'out',config)


def test_root_cause_evaluation_writes_primary_and_multilabel_tables(tmp_path):
    root,labels=source(tmp_path)
    rows=[json.loads(line) for line in labels.read_text().splitlines()]
    for i,r in enumerate(rows):
        findings=[dict(label='A',role='primary',confidence='confirmed')] if i<40 else []
        if i==0: findings.append(dict(label='D',role='secondary',confidence='confirmed'))
        if i==1: findings.append(dict(label='B',role='primary',confidence='supported'))
        if i==2: findings.append(dict(label='U',role='primary',confidence='unresolved'))
        r.update(failure_detected=i<40, root_cause_findings=findings,
                 root_cause_labels=[f['label'] for f in findings],
                 review_status='not_applicable' if i>=40 else 'partial' if i==2 else 'supported' if i==1 else 'confirmed')
    labels.write_text('\n'.join(map(json.dumps,rows))+'\n')
    labels.with_name('root_cause_catalog.json').write_text(json.dumps(dict(A={},B={},D={},U={})))
    replay(root,tmp_path/'groups')
    result=evaluate([tmp_path/'groups'],labels,tmp_path/'tables',reference='root-causes')
    values=next(iter(result['methods'].values()))
    assert values['primary']['n']==38
    assert values['complete_signature_sensitivity']['n']==39
    assert values['per_family']['A']['TP']==40
    assert result['secondary_finding_support']=={'D':1}
    assert (tmp_path/'tables/per-family.csv').is_file()
    assert (tmp_path/'tables/group-composition.csv').is_file()
    assert json.loads((tmp_path/'tables/evaluation.json').read_text())['reference']=='root-causes'


@pytest.mark.parametrize('change,error', [
    ({'max_comparisons': 2}, 'comparison depth'),
    ({'stopping': 'supported'}, 'completed original-stopping'),
    ({'status': 'running'}, 'completed original-stopping'),
    ({'data_dir': 'different'}, 'different data sources'),
    ({'labels_sha256': 'different'}, 'audited label inventory'),
])
def test_saved_comparison_validates_extraction_configuration(tmp_path, change, error):
    root, labels = source(tmp_path)
    pred = tmp_path/'pred'
    shutil.copytree(root, pred)
    shared = dict(status='complete', stopping='original', data_dir='same',
                  failure_boundary='complete_certified_scenario',
                  labels_sha256=hashlib.sha256(labels.read_bytes()).hexdigest())
    receiver_meta = dict(shared, receiver=True, receiver_grammar='v1.5', max_comparisons=1)
    receiver_meta.update(change)
    (root/'metadata.json').write_text(json.dumps(receiver_meta))
    (pred/'metadata.json').write_text(json.dumps(dict(shared, baseline=True,
                                                    manifest_sha256={'manifest': 'hash'})))
    config = tmp_path/'config.json'
    config.write_text(json.dumps(dict(grammar='v1.5', max_comparisons=1, stopping='original',
        boundary='complete_certified_scenario', diagnostic_ablation_manifest_sha256='hash')))
    with pytest.raises(ValueError, match=error):
        redisraft_rq2_run.compare_saved(root, pred, labels, tmp_path/'out', config)
    assert not (tmp_path/'out').exists()
