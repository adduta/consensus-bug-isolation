"""Regression tests for PRED's observed-site denominator (Liblit et al., 3.1)."""
import gzip
import hashlib
import json

import pytest

from scripts.main import aggregate_predicate_observations
from scripts.redisraft_isolation import pred_observations, run
from scripts.redisraft_rq2_replay import replay
from src.analysis.fault_localization import Report, aggregate, filter_increase
from src.protocols.redisraft import RedisRaftProtocol
from src.protocols.redisraft_evidence import (
    PRED_OBSERVATION_SEMANTICS, pred_site_observations,
)


SITE = 'PRED BRANCH raft.c:1:2'
MANIFEST = [dict(kind='BRANCH', file='raft.c', line=1, column=2),
            dict(kind='BRANCH', file='other.c', line=2, column=3)]


@pytest.mark.parametrize('values,expected', [
    ([], {}),
    ([0], {f'{SITE} 0': True, f'{SITE} 1': False}),
    ([1], {f'{SITE} 0': False, f'{SITE} 1': True}),
    ([0, 1, 0], {f'{SITE} 0': True, f'{SITE} 1': True}),
])
def test_site_truth_table(values, expected):
    log = ''.join(f'{SITE} {value}\n' for value in values).encode()
    assert pred_site_observations(log, MANIFEST) == (expected, set())


def test_unknown_locations_are_not_silently_used():
    log = b'PRED WHILE unknown.c:1:2 1\n'
    assert pred_site_observations(log, MANIFEST) == ({}, {'WHILE unknown.c:1:2'})
    with pytest.raises(ValueError, match='missing from manifest'):
        pred_observations(log, MANIFEST)


def test_unobserved_runs_do_not_change_context_or_increase():
    reports = [Report(False, {SITE: True}, 'f1'),
               Report(False, {SITE: False}, 'f2'),
               Report(True, {SITE: False}, 's1')]
    original = aggregate(reports)[SITE]
    extra = [Report(i % 2 == 0, {}, f'absent-{i}') for i in range(20)]
    for result in (aggregate(reports + extra),
                   aggregate_predicate_observations(reports + extra, {})):
        assert result[SITE] == original
        assert result[SITE].failure() == 1
        assert result[SITE].context() == pytest.approx(2 / 3)
        assert result[SITE].increase() == pytest.approx(1 / 3)


def test_crash_only_info_is_pruned_but_informative_branch_survives():
    info = 'PRED BRANCH redisraft.c:1782:5 1'
    reports = [Report(False, {info: True, SITE: True}, f'f{i}') for i in range(3)]
    reports += [Report(True, {SITE: False}, f's{i}') for i in range(3)]
    scores = aggregate(reports)
    assert scores[info].failure() == scores[info].context() == 1
    assert scores[info].increase() == 0
    assert set(filter_increase(scores)) == {SITE}
    assert scores[SITE].increase() == .5


@pytest.mark.parametrize('values', [[0], [1], [0, 1]])
def test_runner_and_protocol_parser_agree(tmp_path, values):
    path = tmp_path/'iter_00000'
    path.mkdir()
    log = ''.join(f'{SITE} {value}\n' for value in values).encode()
    (path/'log').write_bytes(log)
    (path/'messages.json').write_text('[]')
    (path/'status.json').write_text(json.dumps(dict(
        benchmark='tlc', iter=0, success=True, redis_bug=False, choices=[])))
    (path/'trace.json').write_text(json.dumps(dict(
        trace={'Choices': []}, event_trace={'Events': []}, state_trace=[{'Key': 0, 'Repr': 'state'}])))
    (tmp_path/'predicates.json').write_text(json.dumps(MANIFEST))
    reasons, expected = pred_observations(log, MANIFEST)
    assert reasons == []
    successful, actual, _ = RedisRaftProtocol().parse_baseline_observations(str(path))
    assert successful
    assert actual == expected
    assert aggregate([Report(successful, actual, 'x')]) == aggregate(
        [Report(successful, expected, 'x')])


def test_runner_cache_and_replay_preserve_sparse_sites_and_ties(tmp_path):
    # z precedes a in the manifest but not alphabetically. Both have equal scores.
    manifest = [dict(kind='BRANCH', file=file, line=1, column=2)
                for file in ('z.c', 'a.c', 'redisraft.c', 'unreached.c')]
    data = tmp_path/'raw'
    inventory = []
    for i in range(6):
        failed = i < 3
        log = ''.join(f'PRED BRANCH {file}:1:2 {int(failed)}\n'
                      for file in ('z.c', 'a.c'))
        if failed:
            log += 'PRED BRANCH redisraft.c:1:2 1\n'
        objects = {
            'log': log.encode(),
            'status.json': json.dumps(dict(benchmark='tlc', iter=i, choices=[])).encode(),
            'model_trace': json.dumps(dict(trace={'Choices': []},
                state_trace=[{'Key': 0, 'Repr': 'state'}], event_trace={'Events': []})).encode(),
        }
        row = dict(run=0, iteration=i, classification='paper_matched' if failed
                   else 'no_recorded_failure', bug_ids=[3] if failed else [], files={})
        for kind, content in objects.items():
            member = f'run_0/{i}.{kind}'
            path = data/member
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
            row['files'][kind] = dict(member=member, sha256=hashlib.sha256(content).hexdigest())
        inventory.append(row)
    labels = tmp_path/'labels.jsonl'
    labels.write_text(''.join(json.dumps(row)+'\n' for row in inventory))
    (data/'run_0/predicates.json').write_text(json.dumps(manifest))
    out = tmp_path/'extraction'
    result = run(data, labels, out, baseline=True, workers=1, save_observations=True)
    assert result['selected'] == 6 and result['groups'] == 1
    assert result['unassigned'] == []
    metadata = json.loads((out/'metadata.json').read_text())
    assert metadata['pred_observation_semantics'] == PRED_OBSERVATION_SEMANTICS
    assert metadata['stopping'] == 'original'
    names = json.loads((out/'predicates.json').read_text())
    with gzip.open(out/'observations.jsonl.gz', 'rt') as stream:
        cached = [json.loads(line) for line in stream]
    for row in cached:
        observed = {names[i] for i in row['observed']}
        assert not any('unreached.c' in name for name in observed)
        assert any('redisraft.c' in name for name in observed) == (not row['successful'])
        assert set(row['true']) <= set(row['observed'])
    log = (out/'isolation.log').read_text()
    assert 'PRED BRANCH z.c:1:2 1' in log
    assert 'PRED BRANCH redisraft.c' not in log
    for name in ('replay-1', 'replay-2'):
        destination = tmp_path/name
        replay(out, destination)
        assert (destination/'groups.json').read_bytes() == (out/'groups.json').read_bytes()
        assert 'PRED BRANCH z.c:1:2 1' in (destination/'isolation.log').read_text()
