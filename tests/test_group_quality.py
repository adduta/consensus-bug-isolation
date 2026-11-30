from src.analysis.fault_localization import Report
from src.analysis.group_quality import isolate_groups, quality
from scripts.rq2_evaluate import deduplicate


def test_blind_grouping_preserves_overlap_and_unassigned():
    reports = [Report(False, {'a': True, 'b': True}, 'f1'),
               Report(False, {'a': True, 'b': False}, 'f2'),
               Report(False, {'a': False, 'b': True}, 'f3'),
               Report(False, {}, 'unknown'),
               Report(True, {'a': False, 'b': False}, 'pass')]
    result = isolate_groups(reports)
    assert result['groups'][0]['predicate'] == 'a'
    assert result['groups'][0]['assigned'] == ['f1', 'f2']
    assert result['groups'][1]['assigned'] == ['f3']
    assert result['groups'][1]['previously_assigned_hits'] == ['f1']
    assert result['unassigned'] == ['unknown']
    # Post-hoc references can change scores, never the grouping.
    quality(result, {'f1': {'A'}, 'f2': {'B'}, 'f3': {'A'}, 'unknown': set()}, ['A', 'B'])
    assert isolate_groups(reports) == result


def test_multilabel_denominators_and_fragmentation():
    result = dict(groups=[dict(assigned=['a', 'ab', 'unknown']), dict(assigned=['b'])])
    score = quality(result, {'a': {'A'}, 'ab': {'A', 'B'}, 'unknown': set(), 'b': {'B'}, 'lost': {'A'}}, ['A','B'])
    assert score['per_label']['A']['precision'] == 2/3
    assert score['per_label']['A']['recall'] == 2/3
    assert score['per_label']['A']['unidentified'] == ['lost']
    assert score['per_label']['B']['fragmentation'] == 2
    assert score['groups'][0]['membership_purity'] == 2/3
    assert score['groups'][0]['unknown'] == 1


def test_merging_requires_different_exclusive_labels():
    result = dict(groups=[dict(assigned=['a','b','ab'])])
    score = quality(result, {'a': {'A'}, 'b': {'B'}, 'ab': {'A','B'}}, ['A','B'])
    assert score['merging_groups'] == 1
    assert score['groups'][0]['multilabel'] == 1


def test_no_groups_and_no_supported_labels():
    assert quality({'groups': []}, {'a': {'A'}}, ['A'])['per_label']['A']['recall'] == 0
    assert quality({'groups': []}, {}, ['A'])['macro']['recall'] is None
    assert isolate_groups([Report(True, {'a': True}, 'p')])['groups'] == []


def test_grouping_accepts_one_pass_iterator():
    reports = [Report(False, {'a': True}, 'f'), Report(True, {'a': False}, 'p')]
    assert isolate_groups(iter(reports)) == isolate_groups(reports)


def test_streamed_features_match_in_memory_and_validate_joins(tmp_path):
    import json
    import pytest
    from scripts.rq2_evaluate import evaluate
    rows = [dict(id='f', families=['A'], outcome='observed_target_crash', reports=[], campaign='run_0'),
            dict(id='p', families=[], outcome='no_observed_target_failure', reports=[], campaign='run_0')]
    features = [dict(id='f', successful=False, true=[0], observed=[0], event_count=3, message_count=2),
                dict(id='p', successful=True, true=[], observed=[0], event_count=3, message_count=1)]
    path = tmp_path/'features.jsonl'
    path.write_text(''.join(json.dumps(f)+'\n' for f in features))
    assert evaluate(rows, features, ['a'], tmp_path/'memory', ['A']) == evaluate(
        rows, path, ['a'], tmp_path/'stream', ['A'])
    path.write_text(json.dumps(features[0])+'\n')
    with pytest.raises(ValueError, match='Incomplete'):
        evaluate(rows, path, ['a'], tmp_path/'missing', ['A'])
    path.write_text((json.dumps(features[0])+'\n')*2)
    with pytest.raises(ValueError, match='Duplicate'):
        evaluate(rows, path, ['a'], tmp_path/'duplicate', ['A'])


def test_duplicates_transitive_across_fingerprints():
    rows = [dict(id='a', choices_hash='1', event_hash='a', message_hash='x'),
            dict(id='b', choices_hash='1', event_hash='b', message_hash='y'),
            dict(id='c', choices_hash='3', event_hash='b', message_hash='z')]
    assert deduplicate(rows) == {'a':'a','b':'a','c':'a'}


def test_iterative_grouping_matches_repository_removal(capsys):
    import random
    from src.analysis.fault_localization import isolate
    rng = random.Random(904)
    for _ in range(10):
        reports = [Report(i >= 12, {name: rng.choice([True, False]) for name in ('a','b','c','d')
                                  if rng.random() > 0.1}, str(i)) for i in range(25)]
        expected = []
        isolate(reports, stats_fn=lambda ids: expected.append(sorted(ids)))
        actual = isolate_groups(reports)
        assert [g['assigned'] for g in actual['groups']] == expected
    capsys.readouterr()


def test_compatibility_rejects_defaults_for_missing_or_wrong_fields():
    from scripts.rq2_compatibility import errors
    assert errors([{'Name':'BecomeLeader','Params':{'node':1,'term':2}}]) == []
    assert errors([{'Name':'BecomeLeader','Params':{'node':1}}]) == [(0,'BecomeLeader','term','missing')]
    assert errors([{'Name':'BecomeLeader','Params':{'node':1,'term':'2'}}]) == [(0,'BecomeLeader','term','wrong_type')]
