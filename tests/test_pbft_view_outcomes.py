from src.protocols.pbft import PBFTProtocol, _view_change_effect_labels


CONFIG = '{"byzantineReplicaId":0}'
VC = 'Sent: 1 -> 2 {"type":"VIEW-CHANGE","new-view-number":1} ##2'
TIMEOUT = 'Timer for Request Timeout - Test duration + sync execution timeout.'
AGREEMENT = 'Violation of AGREEMENT at Replica: 1 at: LOG-Replica-Commit:1 viewNo: 1 seqNo: 0'


def labels(*lines):
    return _view_change_effect_labels('\n'.join((CONFIG,) + lines))


def test_timeout_uses_nonfaulty_original_activity_before_terminal():
    assert labels(VC, TIMEOUT) == {'Timeout after View Change'}
    assert labels(TIMEOUT, VC) == set()
    assert labels(VC.replace('1 ->', '0 ->'), TIMEOUT) == set()
    assert labels(VC.replace('1 ->', '8 ->'), TIMEOUT) == set()
    assert labels(VC.replace('"new-view-number":1', '"new-view-number":0'), TIMEOUT) == set()
    assert labels(TIMEOUT) == set()


def test_mutation_is_neither_required_nor_sufficient():
    mutation = ' - Mutated: 0 -> 2{"type":"VIEW-CHANGE","new-view-number":1} #2'
    assert labels(mutation, TIMEOUT) == set()
    assert labels(mutation, VC, TIMEOUT) == labels(VC, TIMEOUT)


def test_duration_completion_and_missing_config():
    assert labels(VC, 'Reached test duration') == {'Timeout after View Change'}
    assert labels(VC, 'Reached test duration', 'Task completed') == set()
    assert _view_change_effect_labels(VC + '\n' + TIMEOUT) == set()


def test_agreement_is_anchored_nonfaulty_and_in_later_view():
    assert labels(AGREEMENT) == {'Agreement Violation in Later View'}
    assert labels('copied ' + AGREEMENT) == set()
    assert labels(AGREEMENT.replace('Replica: 1', 'Replica: 0')) == set()
    assert labels(AGREEMENT.replace('viewNo: 1', 'viewNo: 0')) == set()
    assert labels(VC, AGREEMENT, TIMEOUT) == {
        'Agreement Violation in Later View', 'Timeout after View Change'}


def test_fallback_is_explicit_and_success_gate_unchanged(tmp_path):
    path = tmp_path / 'case.txt'
    path.write_text(CONFIG + '\n' + TIMEOUT)
    assert PBFTProtocol().classify_run(str(path)) == {'Unclassified Failure'}
    path.write_text(CONFIG + '\n' + VC + '\nTask completed')
    assert PBFTProtocol().classify_run(str(path)) == set()
