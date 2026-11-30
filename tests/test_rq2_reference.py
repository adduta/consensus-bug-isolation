import json

import pytest

from src.analysis.rq2_reference import reference_view, score_reference_groups


def row(findings=(), review='confirmed'):
    return dict(classification='unmatched_failure' if findings else 'no_recorded_failure',
                failure_detected=bool(findings), bug_ids=[], review_status=review if findings else 'not_applicable',
                root_cause_labels=[f[0] for f in findings], root_cause_findings=[
                    dict(label=label, role=role, confidence=confidence) for label,role,confidence in findings])


def test_root_reference_uses_primary_roles_and_preserves_multiple_positives():
    rows = dict(a=row([('A','primary','confirmed'),('D','secondary','confirmed')]),
                b=row([('A','primary','confirmed'),('B','primary','supported')]),
                c=row([('A','primary','confirmed'),('U','primary','unresolved')], 'partial'),
                d=row([('U','primary','unresolved')], 'unresolved'), s=row())
    view = reference_view(rows,'root-causes',dict(A={},B={},D={},U={}))
    assert view['complete'] == {'a':'A'}
    assert view['positives']['b'] == {'A','B'}
    assert view['known']['c'] == {'A'} and view['known']['d'] == set()
    assert view['secondary_finding_support'] == {'D':1}
    assert json.loads(view['signatures']['b']) == ['A','B']
    scores=score_reference_groups([{'a','b','c','d'}],view)[0]['per_family']
    assert scores['A']['TP']==3 and scores['A']['unknown_in_group']==1
    assert scores['B']['TP']==1 and scores['B']['FP']==1 and scores['B']['unknown']==2
    assert scores['D']['TP']==0


@pytest.mark.parametrize('change', ['unknown_label','unknown_role','unresolved_complete','mismatch'])
def test_root_reference_rejects_ambiguous_schema(change):
    data=row([('A','primary','confirmed')])
    if change=='unknown_label': data['root_cause_labels']=['X']; data['root_cause_findings'][0]['label']='X'
    if change=='unknown_role': data['root_cause_findings'][0]['role']='maybe'
    if change=='unresolved_complete': data['root_cause_findings'][0]['confidence']='unresolved'
    if change=='mismatch': data['root_cause_labels']=[]
    with pytest.raises(ValueError): reference_view({'x':data},'root-causes',dict(A={}))


def test_paper_view_retains_existing_unknown_rules():
    rows = {'a':dict(classification='paper_matched',bug_ids=[3]),
            'b':dict(classification='partial_paper_match',bug_ids=[3,4]),
            'u':dict(classification='unmatched_failure',bug_ids=[])}
    view=reference_view(rows,'paper')
    assert view['complete']=={'a':'3'}
    assert view['known']['b']=={'3','4'} and not view['known']['u']
