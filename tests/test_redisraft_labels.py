import hashlib
import json

import pytest

from scripts.redisraft_isolation import pred_observations, run, score_groups
from src.protocols.redisraft_labels import RedisRaftLabels


def row(classification, bugs):
    return dict(run=2, iteration=0, classification=classification, bug_ids=bugs, files={})


def test_unknowns_are_failures_but_not_negative_bug_labels():
    partial = row('partial_paper_match', [3])
    unknown = row('unmatched_failure', [])
    assert not RedisRaftLabels.successful(unknown)
    assert RedisRaftLabels.known(unknown) == set()
    assert RedisRaftLabels.known(partial) == {'3'}
    scores = score_groups([{'a', 'b', 'c'}], {
        'a': partial, 'b': unknown, 'c': row('paper_matched', [4]),
        'd': row('paper_matched', [3]), 'e': row('no_recorded_failure', []),
    })[0]['per_bug']['3']
    assert (scores['TP'], scores['FP'], scores['FN'], scores['TN']) == (1, 1, 1, 1)
    assert scores['unknown_in_group'] == 1
    assert scores['precision'] == scores['recall'] == scores['f1'] == .5


@pytest.mark.parametrize('classification', ['unparsed_log_failure', 'status_redis_bug'])
def test_new_unattributed_failure_classes_are_accepted_as_unknown_failures(tmp_path, classification):
    value = row(classification, [])
    path = tmp_path/'scenarios.jsonl'
    path.write_text(json.dumps(value) + '\n')
    labels = RedisRaftLabels(path)
    loaded = labels.rows[2, 0]
    assert not RedisRaftLabels.successful(loaded)
    assert RedisRaftLabels.known(loaded) == set()


def test_label_identity_and_hash_guards(tmp_path):
    path = tmp_path/'scenarios.jsonl'
    value = row('paper_matched', [3])
    value['files']['log'] = {'sha256': hashlib.sha256(b'original').hexdigest()}
    path.write_text(json.dumps(value) + '\n')
    labels = RedisRaftLabels(path)
    assert labels.for_path(tmp_path/'run_2'/'iter_00000')['bug_ids'] == [3]
    with pytest.raises(ValueError, match='hash mismatch'):
        labels.verify(value, 'log', b'changed')
    path.write_text((json.dumps(value)+'\n')*2)
    with pytest.raises(ValueError, match='Duplicate'):
        RedisRaftLabels(path)


def test_v2_root_cause_schema_rejects_failure_mismatches(tmp_path):
    value = row('unmatched_failure', [])
    value.update(failure_detected=True, root_cause_labels=[], review_status='unresolved')
    path = tmp_path/'scenarios.jsonl'
    path.write_text(json.dumps(value) + '\n')
    with pytest.raises(ValueError, match='Failure/root-cause mismatch'):
        RedisRaftLabels(path)

    value.update(root_cause_labels=['redisraft_requestvote_last_log_entry_decode_failure'],
                 review_status='supported')
    path.write_text(json.dumps(value) + '\n')
    assert RedisRaftLabels(path).rows[2, 0]['root_cause_labels'] == value['root_cause_labels']


@pytest.mark.parametrize('baseline,explicit_manifest', [(False, False), (True, False), (True, True)])
def test_native_isolation_with_new_labels_end_to_end(tmp_path, baseline, explicit_manifest):
    data = tmp_path/'raw'
    inventory = []
    event = lambda term: {'Name': 'DeliverMessage', 'Params': {
        'type': 'MsgApp', 'from': 1, 'to': 2, 'term': term}}
    for iteration, category in enumerate(['paper_matched']*2 + ['no_recorded_failure']*2):
        value = row(category, [3] if category == 'paper_matched' else [])
        value['iteration'] = iteration
        objects = {
            'log': f'PRED BRANCH raft.c:1:2 {int(iteration < 2)}\n'.encode(),
            'status.json': json.dumps({'benchmark':'tlc', 'iter':iteration, 'choices':[]}).encode(),
            'model_trace': json.dumps({'trace':{'Choices':[]},
                'state_trace':[{'Key':0, 'Repr':'state'}],
                'event_trace':{'Events':[event(1), event(2 if iteration < 2 else 1)]}}).encode(),
        }
        for kind, content in objects.items():
            member = f'run_2/{iteration}.{kind}'
            path = data/member
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
            value['files'][kind] = {'member':member, 'sha256':hashlib.sha256(content).hexdigest()}
        inventory.append(value)
    labels = tmp_path/'scenarios.jsonl'
    labels.write_text('\n'.join(map(json.dumps, inventory))+'\n')
    (data/'run_2'/'predicates.json').write_text(json.dumps({
        'predicates': [dict(kind='BRANCH', file='raft.c', line=1, column=2)]}))
    out = tmp_path/'output'
    manifest_path = data/'run_2'/'predicates.json'
    if explicit_manifest:
        explicit_path = tmp_path/'campaign-predicates.json'
        manifest_path.rename(explicit_path)
        manifest_path = explicit_path
    result = run(data, labels, out, baseline=baseline,
                 pred_manifest=manifest_path if explicit_manifest else None,
                 save_observations=True)
    assert result['failed'] == 2
    assert result['groups'] == 1
    assert result['unassigned'] == []
    scores = json.loads((out/'metrics.json').read_text())
    assert scores[0]['per_bug']['3']['f1'] == 1
    metadata = json.loads((out/'metadata.json').read_text())
    assert (out/'observations.jsonl.gz').is_file()
    assert metadata['stopping'] == 'original'
    if not baseline:
        assert metadata['sender_thresholds'] == [1, 2, 3]
        assert metadata['process_tolerances'] == [0, 1, 2]
        assert 'scheduler-sender-thresholds-v3' in metadata['grammar_version']
    else:
        assert 'sender_thresholds' not in metadata
    with pytest.raises(FileExistsError):
        run(data, labels, out)


def test_pred_missing_observations_and_unknown_sites():
    manifest = [dict(kind='BRANCH', file='raft.c', line=1, column=2)]
    assert pred_observations(b'no annotations', manifest) == (['missing_pred_observations'], {})
    with pytest.raises(ValueError, match='missing from manifest'):
        pred_observations(b'PRED BRANCH wrong.c:1:2 1\n', manifest)
    assert pred_observations(b'PRED BRANCH raft.c:1:2 0\nPRED BRANCH raft.c:1:2 1\n', manifest) == (
        [], {'PRED BRANCH raft.c:1:2 0': True, 'PRED BRANCH raft.c:1:2 1': True})
