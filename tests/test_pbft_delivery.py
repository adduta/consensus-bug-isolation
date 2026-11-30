"""Delivery reconstruction only: keep the historical mining vocabulary/order."""
import json

import pytest

from src.protocols.pbft import _parse_inboxes_from_log, Commit, ReplicaCommit


def send(view=0, round_no=3):
    body = {'type': 'COMMIT', 'view-number': view, 'seq-number': 1, 'replica-id': 2}
    return f'Sent: 2 -> 1 {json.dumps(body)} ##{round_no}'


def callback(kind, sender=2, receiver=1, round_no=3):
    body = {'type': 'COMMIT', 'view-number': 7, 'seq-number': 1, 'replica-id': 2}
    return f' - {kind}: {sender} -> {receiver}{json.dumps(body)} #{round_no}'


@pytest.mark.parametrize('kind', ['Dropped', 'Omitted'])
@pytest.mark.parametrize('intervening', ['', 'PRED BRANCH X:1 R1 1\n'])
def test_loss_excludes_delivery(kind, intervening):
    assert _parse_inboxes_from_log(send() + '\n' + intervening + callback(kind)) == {}


def test_delayed_mutation_preserves_send_position_and_local_commit():
    local = "LOG-Replica-Commit:1 viewNo: 0 seqNo: 1 request: DRRequest{operation=AddOp{first=1, second=1}, timestamp=0, clientId='client-0'}"
    parsed = _parse_inboxes_from_log('\n'.join([send(), 'PRED BRANCH X:1 R1 1', local, callback('Mutated')]))
    assert len(parsed[1]) == 2
    assert isinstance(parsed[1][0], Commit) and parsed[1][0].view_no == 7
    assert isinstance(parsed[1][1], ReplicaCommit)
    assert parsed[1][1].replica_id == 1


@pytest.mark.parametrize('kind', ['Dropped', 'Omitted', 'Mutated'])
@pytest.mark.parametrize('kwargs', [{'sender': 3}, {'receiver': 3}, {'round_no': 4}])
def test_unrelated_callback_does_not_change_delivery(kind, kwargs):
    parsed = _parse_inboxes_from_log(send() + '\n' + callback(kind, **kwargs))
    assert len(parsed[1]) == 1 and parsed[1][0].view_no == 0


def test_callback_does_not_cross_send_boundary():
    parsed = _parse_inboxes_from_log('\n'.join([send(), send(2, 4), callback('Dropped')]))
    assert [m.view_no for m in parsed[1]] == [0, 2]


def test_reply_is_boundary_without_adding_reply_observations():
    parsed = _parse_inboxes_from_log('\n'.join([send(), 'Sent reply: 2 -> client {} ##3', callback('Dropped')]))
    assert len(parsed[1]) == 1


def test_drop_without_round_and_loss_after_mutation():
    assert _parse_inboxes_from_log(send() + '\n - Dropped: 2 -> 1') == {}
    assert _parse_inboxes_from_log('\n'.join([send(), callback('Mutated'), callback('Omitted')])) == {}


def test_orphan_callback_does_not_create_message():
    assert _parse_inboxes_from_log(callback('Mutated')) == {}


@pytest.mark.parametrize('path', [
    'tests-D1-C0/out1.txt', 'tests-D0-C1-as/out11.txt', 'tests-D0-C1-as/out102.txt',
])
def test_documented_corpus_regressions(path):
    from pathlib import Path
    file = Path('out copy') / path
    if not file.exists():
        pytest.skip('PBFT corpus not installed')
    lines = file.read_text().splitlines()
    start, stop = {'tests-D1-C0/out1.txt': (305, 312),
                   'tests-D0-C1-as/out11.txt': (99, 101),
                   'tests-D0-C1-as/out102.txt': (493, 502)}[path]
    parsed = _parse_inboxes_from_log('\n'.join(lines[start-1:stop-1]))
    network = [m for ms in parsed.values() for m in ms if not isinstance(m, ReplicaCommit)]
    if path.endswith('out102.txt'):
        assert len(network) == 1 and network[0].view_no == -445609560
    else:
        assert not network
