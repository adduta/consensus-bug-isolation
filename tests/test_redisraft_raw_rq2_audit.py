"""Adversarial checks for the raw-data audit's mismatch detectors."""
import csv
import json

import pytest

from scripts.audit_redisraft_raw_rq2 import (
    compare_jsonl, reference_maxima, verify_category_scores,
)


def test_jsonl_accepts_formatting_but_rejects_missing_execution(tmp_path):
    old, fresh = tmp_path / 'old.jsonl', tmp_path / 'fresh.jsonl'
    old.write_text('{"name":"one","true":[0]}\n{"name":"two","true":[]}\n')
    fresh.write_text('{"true": [0], "name": "one"}\n{"true": [], "name": "two"}\n')
    assert compare_jsonl(old, fresh)['rows'] == 2
    fresh.write_text('{"name":"one","true":[0]}\n')
    with pytest.raises(ValueError, match='row 2'):
        compare_jsonl(old, fresh)


def test_reference_rejects_a_nonmaximal_selected_predicate(tmp_path):
    # A covers both failures with positive Increase; B covers just one and has
    # zero singleton Importance. Membership alone would not catch choosing B.
    data = {
        'predicates.json': ['A', 'B'],
        'summary.json': {'selected': 3, 'unassigned': ['failure-two']},
        'metadata.json': {'observations_file': 'observations.jsonl'},
        'groups.json': [{'group': 1, 'members': ['failure-one']}],
    }
    for name, value in data.items():
        (tmp_path / name).write_text(json.dumps(value))
    rows = [dict(name='success', successful=True, true=[], observed='all'),
            dict(name='failure-one', successful=False, true=[0, 1], observed='all'),
            dict(name='failure-two', successful=False, true=[0], observed='all')]
    (tmp_path / 'observations.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in rows))
    (tmp_path / 'isolation.log').write_text('0.0 B (f_true: 1, f_false: 1, s_true: 0, s_false: 1)\n')
    with pytest.raises(ValueError, match='not maximum'):
        reference_maxima(tmp_path)


@pytest.mark.parametrize('corrupt', [False, True])
def test_category_check_preserves_unknown_negatives(tmp_path, corrupt):
    rows = [dict(run=0, iteration=0, root_cause_labels=['A'], review_status='confirmed'),
            dict(run=0, iteration=1, root_cause_labels=['B'], review_status='partial'),
            dict(run=0, iteration=2, root_cause_labels=[], review_status='not_applicable')]
    labels = tmp_path / 'labels.jsonl'
    labels.write_text(''.join(json.dumps(r)+'\n' for r in rows))
    groups = tmp_path / 'groups.json'
    groups.write_text(json.dumps([dict(group=1, members=['run_0/iter_00000', 'run_0/iter_00001'])]))
    # The partial B case is unknown for A, so it does not lower A's precision.
    # The complete A case is a known negative for B, so B's precision is 1/2.
    scores = [dict(rank=1, axis='diagnosis', label='A', scope='assigned_group',
                   TP=1, FP=0, FN=0, TN=1, support=1, unknown=1, unknown_selected=1,
                   precision=0.5 if corrupt else 1, recall=1, f1=1, f0_5=1),
              dict(rank=1, axis='diagnosis', label='B', scope='assigned_group',
                   TP=1, FP=1, FN=0, TN=1, support=1, unknown=0, unknown_selected=0,
                   precision=0.5, recall=1, f1=2/3, f0_5=5/9)]
    source = tmp_path / 'scores.csv'
    with source.open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(scores[0]))
        writer.writeheader()
        writer.writerows(scores)
    if corrupt:
        with pytest.raises(ValueError, match='metric differs'):
            verify_category_scores(labels, groups, source)
    else:
        checked = verify_category_scores(labels, groups, source)
        assert checked[0]['unknown_selected'] == 1
        assert checked[1]['precision'] == 0.5
