import gzip
import json

import pytest

from scripts.redisraft_pred_observation_audit import audit
from src.protocols.redisraft_evidence import PRED_OBSERVATION_SEMANTICS


def inputs(tmp_path):
    roots = [tmp_path/'old', tmp_path/'new']
    for i, root in enumerate(roots):
        root.mkdir()
        meta = dict(status='complete', baseline=True, labels_sha256='labels',
                    data_dir='data', failure_boundary='complete', temporal_boundary='full')
        if i:
            meta['pred_observation_semantics'] = PRED_OBSERVATION_SEMANTICS
        (root/'metadata.json').write_text(json.dumps(meta))
        (root/'predicates.json').write_text(json.dumps([
            'PRED BRANCH info.c:1:2 0', 'PRED BRANCH info.c:1:2 1']))
        (root/'summary.json').write_text(json.dumps(dict(groups=0, unassigned=['f'])))
        (root/'isolation.log').write_text('')
        with gzip.open(root/'observations.jsonl.gz', 'wt') as stream:
            stream.write(json.dumps(dict(name='f', successful=False, true=[1], observed=[0, 1]))+'\n')
            stream.write(json.dumps(dict(name='s', successful=True, true=[], observed=[] if i else [0, 1]))+'\n')
    return roots


def test_audit_checks_truth_and_reconstructs_observed_sites(tmp_path):
    old, new = inputs(tmp_path)
    result = audit(old, new, tmp_path/'audit')
    assert result['scenarios'] == 2
    assert result['failures'] == 1
    assert result['removed_false_observations'] == 2
    assert result['positive_increase_old'] == 1
    assert result['positive_increase_new'] == 0
    values = json.loads((tmp_path/'audit/audit.json').read_text())['predicates'][1]
    assert values['old']['increase'] == .5
    assert values['new']['increase'] == 0
    with pytest.raises(FileExistsError):
        audit(old, new, tmp_path/'audit')


@pytest.mark.parametrize('change,message', [
    ({'true': [0]}, 'true outcomes'),
    ({'observed': [1]}, 'observed sites'),
    ({'successful': True}, 'identity or outcome'),
])
def test_audit_rejects_changed_evidence(tmp_path, change, message):
    old, new = inputs(tmp_path)
    path = new/'observations.jsonl.gz'
    with gzip.open(path, 'rt') as stream:
        rows = [json.loads(line) for line in stream]
    rows[0].update(change)
    with gzip.open(path, 'wt') as stream:
        stream.write(''.join(json.dumps(row)+'\n' for row in rows))
    with pytest.raises(ValueError, match=message):
        audit(old, new, tmp_path/'audit')
    assert not (tmp_path/'audit').exists()
