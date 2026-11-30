"""Effect labels depend on nonfaulty commits, independently of delivery parsing."""
import json
from pathlib import Path

import pytest

from src.protocols.pbft import PBFTProtocol


def proposal(first=1, client='client-0', timestamp=0):
    body = {'type': 'PRE-PREPARE', 'view-number': 0, 'seq-number': 0,
            'operation': {'first': first, 'second': 1},
            'timestamp': timestamp, 'client': client}
    return f'Sent: 0 -> 1 {json.dumps(body)} ##1'


def commit(node=1, seq=0, view=0, first=1, timestamp=0, client='client-0'):
    return (f'LOG-Replica-Commit:{node} viewNo: {view} seqNo: {seq} '
            f"request: DRRequest{{operation=AddOp{{first={first}, second=1}}, "
            f"timestamp={timestamp}, clientId='{client}'}}")


def classify(tmp_path, *lines, failure=True, config=True):
    path = tmp_path / 'run.txt'
    prefix = ['{"byzantineReplicaId":0}'] if config else []
    suffix = ['Timer for Request Timeout'] if failure else ['Task completed']
    path.write_text('\n'.join(prefix + list(lines) + suffix), encoding='utf-8')
    return PBFTProtocol().classify_run(str(path))


def test_altered_operation_requires_nonfaulty_commit(tmp_path):
    assert classify(tmp_path, proposal(), commit(first=9)) == {'Operation Corruption'}
    assert classify(tmp_path, proposal(), commit(node=0, first=9)) == {'Unclassified Failure'}
    assert classify(tmp_path, proposal(), commit(seq=5, view=3)) == {'Unclassified Failure'}


def test_mutation_and_violation_text_are_not_commit_witnesses(tmp_path):
    mutation = proposal(9).replace('Sent: ', ' - Mutated: ').replace('1 {', '1{').replace('##1', '#1')
    violation = 'Violation of VALIDITY at Replica: 1 at: ' + commit(first=9)
    assert classify(tmp_path, proposal(), mutation, violation) == {'Unclassified Failure'}


@pytest.mark.parametrize('view', [0, 1, 2])
def test_split_brain_has_no_view_cutoff(tmp_path, view):
    assert classify(tmp_path, commit(), commit(node=2, view=view, timestamp=1)) == {'Split Brain'}


def test_split_brain_requires_distinct_nonfaulty_nodes_and_same_slot(tmp_path):
    for other in [commit(node=0, first=9), commit(node=1, first=9),
                  commit(node=2, seq=1, first=9), commit(node=2, view=2)]:
        assert classify(tmp_path, commit(), other) == {'Unclassified Failure'}


def test_request_identity_includes_client(tmp_path):
    assert classify(tmp_path, commit(), commit(node=2, client='other')) == {'Split Brain'}
    assert classify(tmp_path, proposal(), commit(first=9, client='other')) == {'Unclassified Failure'}


def test_labels_can_overlap(tmp_path):
    assert classify(tmp_path, proposal(), commit(), commit(node=2, first=9)) == {
        'Operation Corruption', 'Split Brain'}


def test_missing_reference_or_config_cannot_prove_corruption(tmp_path):
    assert classify(tmp_path, commit(first=9)) == {'Unclassified Failure'}
    assert classify(tmp_path, proposal(), commit(first=9), config=False) == {'Unclassified Failure'}


def test_success_gate_is_unchanged(tmp_path):
    assert classify(tmp_path, proposal(), commit(first=9), failure=False) == set()


@pytest.mark.parametrize('case, expected', [
    ('tests-D2-C1-ss/out175.txt', {'Timeout after View Change'}),
    ('tests-D2-C2-as/out112.txt', {'Split Brain', 'Agreement Violation in Later View'}),
    ('tests-D1-C1-ss/out85.txt', {'Timeout after View Change'}),
    ('tests-D2-C2-ss/out15.txt', {'Split Brain', 'Agreement Violation in Later View'}),
])
def test_reviewed_cases(case, expected):
    path = Path('out copy') / case
    if not path.exists():
        pytest.skip('Original PBFT corpus not installed')
    assert PBFTProtocol().classify_run(str(path)) == expected
