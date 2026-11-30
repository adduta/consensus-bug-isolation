import copy

import pytest

from scripts.finalize_xrpl_new import validate_partition


def evidence():
    cases = [dict(id='failed', disposition='candidate_pending_decode_and_policy', outcome='violation'),
             dict(id='success', disposition='candidate_pending_decode_and_policy', outcome='ok'),
             dict(id='blocked', disposition='candidate_pending_decode_and_policy', outcome='violation'),
             dict(id='invalid', disposition='indexed_invalid', outcome='invalid')]
    states = [dict(id='failed', true=[0], observed=[0, 1]), dict(id='success', true=[], observed=[0])]
    dispositions = dict(analyzed=['failed', 'success'], blocked=[dict(id='blocked')])
    exclusions = [dict(id='blocked', reason='Unmapped author', authorization='Explicit researcher decision')]
    return cases, states, dispositions, exclusions


def test_explicit_reduced_cohort_preserves_outcomes():
    values = evidence()
    original = copy.deepcopy(values)
    assert [c['id'] for c in validate_partition(*values)] == ['failed', 'success']
    assert values == original


@pytest.mark.parametrize('problem', ['omission', 'extra_exclusion', 'duplicate', 'unapproved', 'unobserved_true', 'order'])
def test_rejects_silent_cohort_changes(problem):
    cases, states, dispositions, exclusions = evidence()
    if problem == 'omission':
        states.pop()
        dispositions['analyzed'].pop()
    elif problem == 'extra_exclusion':
        exclusions.append(dict(id='failed', reason='bad', authorization='bad'))
    elif problem == 'duplicate':
        states.append(states[0])
    elif problem == 'unapproved':
        exclusions[0].pop('authorization')
    elif problem == 'unobserved_true':
        states[0]['true'].append(9)
    else:
        states.reverse()
    with pytest.raises(ValueError):
        validate_partition(cases, states, dispositions, exclusions)
