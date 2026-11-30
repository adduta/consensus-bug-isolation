import hashlib
import json

import pytest

from scripts.redisraft_rq2_relabel import audit_labels


def fixture(tmp_path):
    source = tmp_path/'source'
    source.mkdir()
    row = dict(run=0, iteration=1, files={}, classification='paper_matched', bug_ids=[3])
    raw = json.dumps(row)+'\n'
    (source/'labels.jsonl').write_text(raw)
    (source/'metadata.json').write_text(json.dumps(dict(
        labels_sha256=hashlib.sha256((source/'labels.jsonl').read_bytes()).hexdigest())))
    return source, row


def test_audit_allows_bug_label_update_without_changing_outcomes(tmp_path):
    source, row = fixture(tmp_path)
    row['bug_ids'] = [4]
    labels = tmp_path/'new.jsonl'
    labels.write_text(json.dumps(row)+'\n')
    result = audit_labels(source, labels)
    assert result['classifications_preserved']
    assert result['changed_fields'] == {'bug_ids': 1}


@pytest.mark.parametrize('field,value,error', [
    ('iteration', 2, 'Scenario inventory'),
    ('files', {'new': 'hash'}, 'Source inventory'),
    ('classification', 'partial_paper_match', 'Classification'),
])
def test_audit_rejects_stale_observations(tmp_path, field, value, error):
    source, row = fixture(tmp_path)
    row[field] = value
    labels = tmp_path/'new.jsonl'
    labels.write_text(json.dumps(row)+'\n')
    with pytest.raises(ValueError, match=error):
        audit_labels(source, labels)
