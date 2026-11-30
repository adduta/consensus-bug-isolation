"""Witness sampling preserves cohort labels and checks immutable raw inputs."""
import hashlib
import json

import pytest

from scripts import review_ablation_witnesses as review_module


@pytest.fixture
def study(tmp_path,monkeypatch):
    monkeypatch.setattr(review_module,'ROOT',tmp_path)
    monkeypatch.setattr(review_module,'build_context',lambda config:
                        (object(),{'N':{'by_name':{'p':object()}}}))
    monkeypatch.setattr(review_module,'selected_witness',lambda *args:
                        [dict(node=0,left_index=0,right_index=1)])
    cohort = []
    for i in range(11):
        path = tmp_path/f'{i}.txt'
        path.write_text('immutable raw log')
        cohort.append(dict(id=str(i),path=path.name,successful=i==10,
                           labels=['L'] if i<5 else [],known_labels=['L'],
                           sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    data = {'metadata.json':dict(status='complete',source_sha256={}),
            'config.json':dict(labels=['L']), 'cohort.json':cohort,
            'witnesses.json':[dict(view='N',rank=1,example_scope='successful',run='10')],
            'N.json':dict(selection=dict(groups=[dict(rank=1,base='p',tolerance=0,
                                                    predicate='p > 0',assigned=[str(i) for i in range(10)])]),
                          scores=dict(best={'L':dict(tp=5,rank=1)}))}
    run = tmp_path/'run'
    run.mkdir()
    for name,value in data.items():
        (run/name).write_text(json.dumps(value))
    return run,cohort


def test_label_stratified_sample_is_seeded_and_retains_original_labels(study):
    run,cohort = study
    review_module.review(run,20261014)
    result = json.loads((run/'witness-review/examples.json').read_text())
    examples = result['examples']
    assert len(examples)==7
    assert [e['stratum'] for e in examples].count('label-positive')==3
    assert [e['stratum'] for e in examples].count('known-label-negative')==3
    assert [e['stratum'] for e in examples].count('successful-match')==1
    assert all(e['recorded_labels']==cohort[int(e['run'])]['labels'] for e in examples)
    assert result['seed']==20261014


def test_changed_raw_log_is_rejected(study):
    run,cohort = study
    for row in cohort:
        (run.parent/row['path']).write_text('changed')
    with pytest.raises(ValueError,match='Raw input changed'):
        review_module.review(run,20261014)
