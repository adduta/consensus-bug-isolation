from dataclasses import replace

import pytest

from src.analysis.fault_localization import Report, aggregate
from src.analysis.isolation_stopping import StoppingConfig, isolate_supported


def fixture():
    return [Report(False, {'main': i < 40, 'alias': i < 40, 'tiny': i >= 40}, f'f{i}') for i in range(43)] + [
        Report(True, {'main': False, 'alias': False, 'tiny': False}, f's{i}') for i in range(100)]


def test_supported_is_deterministic_nonmutating_and_stops_small_residual():
    reports = fixture()
    aggregates = aggregate(reports)
    before = aggregate(reports)
    first = isolate_supported(reports, aggregates, StoppingConfig())
    assert first == isolate_supported(reports[::-1], dict(reversed(list(aggregates.items()))), StoppingConfig())
    groups, audit = first
    assert aggregates == before
    assert groups == [{f'f{i}' for i in range(40)}]
    assert audit['stop_reason'] == 'small_residual'
    assert audit['steps'][0]['aliases'] == ['main']
    assert audit['steps'][0]['stability'] == 1
    assert audit['steps'][0]['rejected']['support'] == 1


def test_precision_and_effect_gates_and_empty():
    reports = fixture() + [Report(True, {'main': True, 'alias': True}, f'extra{i}') for i in range(100)]
    groups, audit = isolate_supported(reports, aggregate(reports), StoppingConfig())
    assert not groups
    assert audit['steps'][0]['rejected']['precision'] == 2
    assert isolate_supported([], {}, StoppingConfig())[0] == []
    groups, _ = isolate_supported(fixture(), aggregate(fixture()), replace(StoppingConfig(), min_importance=1))
    assert not groups


@pytest.mark.parametrize('kwargs', [{'min_support': 1}, {'resamples': 0}, {'sample_fraction': 0},
                                  {'min_precision': float('nan')}, {'max_groups': True}])
def test_invalid_config(kwargs):
    with pytest.raises(ValueError):
        StoppingConfig(**kwargs)


def test_no_successes_does_not_invent_bug_separation():
    reports = fixture()[:43]
    assert isolate_supported(reports, aggregate(reports), StoppingConfig())[0] == []
