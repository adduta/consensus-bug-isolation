"""Independent reporting guards; no experiments are run by these tests."""
import json

import pytest

from scripts.report_ablation_study import report, validate
from src.analysis.ablation import score_groups


def example():
    cohort = [dict(id='a',successful=False,labels=['L'],known_labels=['L','UF']),
              dict(id='b',successful=False,labels=['L'],known_labels=['L','UF']),
              dict(id='c',successful=False,labels=[],known_labels=['L','UF'])]
    selection = dict(groups=[dict(rank=1,predicate='p',assigned=['a','c'],
                                  all_failure_hits=['a','b','c'],failure_true=2)],
                     unassigned=['b'])
    result = dict(selection=selection, scores=score_groups(selection,cohort,['L','UF']))
    return result, cohort


def test_report_reconstructs_all_denominators():
    result, cohort = example()
    validate(result,cohort,['L','UF'])
    row = result['scores']['best']['L']
    assert row['precision'] == row['recall'] == row['f1'] == .5


@pytest.mark.parametrize('field,value', [('tp',2),('known',3),('f0_5',1)])
def test_report_refuses_incorrect_metric(field,value):
    result,cohort = example()
    result['scores']['per_group'][0][field] = value
    with pytest.raises(ValueError,match='Metric mismatch'):
        validate(result,cohort,['L','UF'])


def test_report_refuses_incomplete_category_table():
    result,cohort = example()
    result['scores']['per_group'].pop()
    with pytest.raises(ValueError,match='Incomplete'):
        validate(result,cohort,['L','UF'])


def test_report_refuses_invented_standalone_failure_matches():
    result,cohort = example()
    result['selection']['groups'][0]['all_failure_hits'].append('not-a-run')
    with pytest.raises(ValueError,match='full-corpus'):
        validate(result,cohort,['L','UF'])


def test_report_rejects_corrupted_summary_even_when_group_rows_are_correct():
    result,cohort = example()
    result = json.loads(json.dumps(result))
    result['scores']['best']['L']['precision'] = 1
    with pytest.raises(ValueError,match='Representative group metrics'):
        validate(result,cohort,['L','UF'])


def test_three_view_report_retains_every_label_round_and_pairwise_comparison(tmp_path):
    import csv

    labels = [f'label_{i}' for i in range(6)]
    cohort = [dict(id='positive', successful=False, labels=labels, known_labels=labels),
              dict(id='unknown', successful=False, labels=[], known_labels=[])]
    group = dict(rank=1, predicate='local predicate', assigned=['positive','unknown'],
                 all_failure_hits=['positive','unknown'], failure_true=2,
                 left='LogRestore', right='LogRead', family='local-local', tolerance=0,
                 successful_true=0, failure_false=0, successful_false=1,
                 increase=.5, importance=.5)
    selection = dict(groups=[group], unassigned=[])
    result = dict(selection=selection, scores=score_groups(selection, cohort, labels),
                  eligible_events=['LogRestore','LogRead'])
    views = ['R-N','R-NR','R-NRD']
    documents = {
        'metadata.json': dict(status='complete', smoke=False, representation='Saved states'),
        'config.json': dict(protocol='redisraft',labels=labels,max_comparisons=1,
                            views=[dict(name=v) for v in views]),
        'summary.json': dict(runs=2,failures=2,successes=0,label_support=dict.fromkeys(labels,1),
                             configurations={v:dict(base_predicates=1,candidate_variants=3,
                                                     groups=1,assigned=2,unassigned=0) for v in views}),
        'cohort.json': cohort,
        **{v+'.json':result for v in views},
    }
    for name, value in documents.items():
        (tmp_path/name).write_text(json.dumps(value),encoding='utf-8')
    report(tmp_path)
    output = tmp_path/'report'
    with (output/'all-group-label-scores.csv').open(newline='',encoding='utf-8') as stream:
        rows=list(csv.DictReader(stream))
    assert len(rows)==18
    assert all(r['fp']=='0' and r['fn']=='0' and r['unknown']=='1' for r in rows)
    with (output/'deltas.csv').open(newline='',encoding='utf-8') as stream:
        deltas=list(csv.DictReader(stream))
    assert len(deltas)==18
    assert {r['comparison'] for r in deltas}=={'R-NR minus R-N','R-NRD minus R-N','R-NRD minus R-NR'}
    assert 'L06' in (output/'best-groups.tex').read_text(encoding='utf-8')
    text=(output/'REPORT.md').read_text(encoding='utf-8')
    assert '# RedisRaft' in text and 'Saved states' in text
    assert text.count('`local predicate`')==3
