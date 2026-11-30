"""Methodological controls and native-selection compatibility for event ablations."""
from contextlib import redirect_stdout
import io
import operator

import pytest

from src.analysis.ablation import (EventView, ObservationAccumulator, event_family,
                                  label_metrics, restrict_catalog, score_groups,
                                  select_groups)
from src.analysis.fault_localization import Report, aggregate, isolate
from src.models.predicates import Predicate


class Network:
    pass


class Local:
    pass


def test_event_view_restricts_candidates_without_touching_order_or_objects():
    predicates = [Predicate(Network, Local, 1, []), Predicate(Network, Network, 2, []),
                  Predicate(Local, Network, 1, [])]
    selected, catalog = restrict_catalog(predicates, EventView('N', frozenset({'Network'})))
    assert selected == [predicates[1]] and selected[0] is predicates[1]
    assert list(catalog) == [(Network, Network)]
    assert len(predicates) == 3


@pytest.mark.parametrize('events', [frozenset(), frozenset({'Unknown'})])
def test_invalid_view_fails_loudly(events):
    with pytest.raises(ValueError):
        restrict_catalog([Predicate(Network, Network, 1, [])], EventView('bad', events))


@pytest.mark.parametrize('left,right,expected', [('Network','Network','network-network'),
    ('Network','Local','network-local'), ('Local','Network','local-network'),
    ('Local','Local','local-local')])
def test_family_is_protocol_independent(left, right, expected):
    assert event_family(left, right, {'Local'}) == expected


def test_streamed_native_selection_matches_production_isolate(monkeypatch):
    from src.analysis import fault_localization as native
    rows = [dict(id=f'f{i}', successful=False, labels=[], known_labels=[]) for i in range(4)]
    rows += [dict(id=f's{i}', successful=True, labels=[], known_labels=[]) for i in range(4)]
    # Includes an unobserved site, a later residual group, and lexical score ties.
    reports = [Report(False, {'a': True, 'b': False, 'z': True}, 'f0'),
               Report(False, {'a': True, 'b': False, 'z': True}, 'f1'),
               Report(False, {'a': False, 'b': True, 'z': False}, 'f2'),
               Report(False, {'a': False, 'b': True, 'z': False}, 'f3')]
    reports += [Report(True, {'a': False, 'b': False}, f's{i}') for i in range(4)]
    acc = ObservationAccumulator(rows, ['a','b','z'])
    for report in reversed(reports):
        acc.add(report.name, [key in report.observations for key in acc.names],
                [report.observations.get(key, False) for key in acc.names])
    actual = select_groups(acc, lambda aggs: dict(sorted(aggs.items())))
    expected = []
    choose = native.most_important

    def capture(aggs, n):
        key, group = choose(aggs, n)
        expected.append((key, sorted(group.failure_true), group.increase(), group.importance(n)))
        return key, group

    monkeypatch.setattr(native, 'most_important', capture)
    aggs = dict(sorted(aggregate(reports).items()))
    with redirect_stdout(io.StringIO()):
        isolate([type('Run', (), {'name': r.name, 'successful': r.successful})() for r in reports], aggs)
    assert [(g['predicate'], sorted(g['assigned']), g['increase'], g['importance'])
            for g in actual['groups']] == expected
    assert actual['unassigned'] == []
    assert actual['groups'][0]['predicate'] == 'a'


def test_streaming_rejects_missing_repeated_and_impossible_states():
    acc = ObservationAccumulator([dict(id='f', successful=False)], ['p'])
    with pytest.raises(ValueError, match='Missing'):
        acc.aggregations()
    with pytest.raises(ValueError, match='true predictor'):
        acc.add('f', [False], [True])
    with pytest.raises(ValueError, match='shape'):
        acc.add('f', [], [])
    acc.add('f', [True], [False])
    with pytest.raises(ValueError, match='repeated'):
        acc.add('f', [True], [False])


def test_positive_increase_singleton_is_selected_even_at_zero_importance():
    acc = ObservationAccumulator([dict(id='f',successful=False),dict(id='s',successful=True)],['p'])
    acc.add('f',[True],[True])
    acc.add('s',[True],[False])
    result = select_groups(acc,lambda aggs:aggs)
    assert result['groups'][0]['assigned']==['f']
    assert result['groups'][0]['importance']==0
    assert result['groups'][0]['increase']==.5


def test_unobserved_success_is_not_negative_evidence_in_selection():
    acc = ObservationAccumulator([dict(id='f',successful=False),dict(id='s',successful=True)],['p'])
    acc.add('f',[True],[True])
    acc.add('s',[False],[False])
    result = select_groups(acc,lambda aggs:aggs)
    assert result==dict(groups=[],unassigned=['f'])


def test_unknowns_preserve_positives_and_do_not_inflate_precision_denominator():
    result = label_metrics({'positive','negative','unknown'}, {'positive','elsewhere'},
                           {'positive','negative','elsewhere'})
    assert (result['tp'], result['known'], result['unknown']) == (1,2,1)
    assert result['precision'] == result['recall'] == result['f1'] == .5


def test_unsupported_label_and_entirely_unknown_group_are_unscored():
    assert label_metrics({'a'}, set(), {'a'})['f1'] is None
    result = label_metrics({'u'}, {'p'}, {'p'})
    assert result['precision'] is None and result['f1'] is None and result['recall'] == 0


def test_exact_best_f1_tie_uses_earliest_group_with_its_own_precision():
    cohort = [dict(id=x, successful=False, labels=['L'] if x in {'a','b','c'} else [],
                   known_labels=['L','UF']) for x in ['a','b','c','d','e','f','g','h']]
    # 1/(3+1) and 2/(3+5) give exactly the same F1, but different P/R.
    selection = dict(groups=[dict(rank=1,predicate='first',assigned=['a']),
                             dict(rank=2,predicate='second',assigned=['b','c','d','e','f'])],
                     unassigned=['g','h'])
    score = score_groups(selection, cohort, ['L','UF'])
    assert score['best']['L']['rank'] == 1
    assert score['best']['L']['precision'] == 1
    assert score['best']['L']['recall'] == 1/3
    assert score['best']['UF']['f1'] is None


def test_score_does_not_drop_overlapping_labels():
    cohort = [dict(id='a',successful=False,labels=['L','M'],known_labels=['L','M'])]
    scores = score_groups(dict(groups=[dict(rank=1,predicate='p',assigned=['a'])],unassigned=[]),
                          cohort, ['L','M'])
    assert scores['best']['L']['f1'] == scores['best']['M']['f1'] == 1


def test_invalid_group_partition_is_rejected():
    cohort = [dict(id='a', successful=False, labels=[], known_labels=[])]
    with pytest.raises(ValueError, match='cover'):
        score_groups(dict(groups=[], unassigned=[]), cohort, [])


def test_pbft_backend_retains_all_history_events_for_each_view(tmp_path, monkeypatch):
    from src.analysis import ablation_pbft as backend
    from src.protocols.pbft import PBFTProtocol, PrePrepare, ReplicaCommit
    path = tmp_path / 'out1.txt'
    path.write_text('Sent: 0 -> 1 {"type":"PRE-PREPARE","view-number":0,"seq-number":1,'
                    '"operation":{"first":1,"second":1}} ##1\n'
                    'LOG-Replica-Commit:1 viewNo: 0 seqNo: 1 request: operation=AddOp{first=2, second=2}, timestamp=1\n'
                    'Task completed\n')
    config = dict(protocol='pbft',data_dir=str(tmp_path),max_comparisons=3,
                  local_events=['ReplicaCommit'],views=[dict(name='N',events=['PrePrepare']),
                  dict(name='NC',events=['PrePrepare','ReplicaCommit'])])
    backend.initialize_worker(config)
    observed_types = []
    native = PBFTProtocol.evaluate_messages

    def record(messages, catalog):
        observed_types.append([type(message) for message in messages])
        return native(messages, catalog)

    monkeypatch.setattr(PBFTProtocol, 'evaluate_messages', staticmethod(record))
    run_id, outputs = backend.evaluate_run(('id', str(path)))
    assert run_id == 'id' and set(outputs) == {'N','NC'}
    assert observed_types[1] == observed_types[5] == [PrePrepare, ReplicaCommit]
    assert not any(outputs['N'][0])  # A single proposal has no N->N pair.
    assert any(outputs['NC'][0])


def test_pbft_witness_replays_selected_local_comparison(tmp_path):
    from src.analysis.ablation_pbft import selected_witness
    from src.models.predicates import Assertion
    from src.protocols.pbft import PBFTProtocol, PrePrepare, ReplicaCommit
    path = tmp_path / 'out.txt'
    path.write_text('Sent: 0 -> 1 {"type":"PRE-PREPARE","operation":{"first":1}} ##1\n'
                    'LOG-Replica-Commit:1 viewNo: 0 seqNo: 0 request: operation=AddOp{first=2, second=2}, timestamp=0\n')
    predicate = Predicate(PrePrepare, ReplicaCommit, 1,
                          [Assertion('operation_first','operation_first',operator.ne)])
    pairs = selected_witness(PBFTProtocol(), predicate, str(path), 0)
    assert len(pairs) == 1 and pairs[0]['node'] == 1
    assert (pairs[0]['left_index'], pairs[0]['right_index']) == (0,1)
    assert pairs[0]['left']['fields']['operation_first'] == 1
