"""Guard PBFT's historical grammar/evaluator and current context policy."""
import operator

from src.analysis.cache import build_predicates, CachedPredicate
from src.protocols.pbft import PBFTProtocol, Prepare, Commit, ViewChange, NewView
from src.models.predicates import Predicate, Assertion


def test_paper_grammar_and_taxonomy():
    p = PBFTProtocol()
    predicates, catalog = build_predicates(p)
    assert len(predicates) == 28792
    assert len(predicates) * 4 == 115168
    assert all(t.__name__ != 'Reply' for pair in catalog for t in pair)
    assert set(p.get_bug_types()) == {'Operation Corruption', 'Timeout after View Change', 'Agreement Violation in Later View', 'Unclassified Failure', 'Split Brain'}
    assert p.CACHE_VERSION == 'pbft-paper-ba5b6d82-delivery-v2-operands-v1-semantic-v1'


def test_proof_contents_are_part_of_message_identity():
    a = ViewChange(0, {'new-view-number': 1, 'last-seq-number': 0, 'prepared-proofs': []})
    b = ViewChange(1, {'new-view-number': 1, 'last-seq-number': 0, 'prepared-proofs': [1]})
    assert a != b


def test_paper_evaluator_uses_historical_sender_union():
    messages = [Prepare(0, {'view-number': 0, 'seq-number': 1}),
                Prepare(1, {'view-number': 0, 'seq-number': 1}),
                Commit(2, {'view-number': 1, 'seq-number': 1})]
    p = Predicate(Prepare, Commit, 2, [Assertion('view_no', 'view_no', operator.ne)])
    state = PBFTProtocol.evaluate_messages(messages, {(Prepare, Commit): [p]})[0]
    assert state.observed and state.observed_true


def test_pbft_report_excludes_unobserved(monkeypatch):
    from scripts import main
    p = PBFTProtocol()
    monkeypatch.setattr(p, 'is_successful', lambda _: True)
    monkeypatch.setattr(main, 'load_predicate_cache', lambda _: [CachedPredicate(False, False, 'p')])
    report = main.process_run_to_report(('unused', p))
    assert report.observations == {}


def test_pbft_observed_false_is_kept_in_context(monkeypatch):
    from scripts import main
    p = PBFTProtocol()
    monkeypatch.setattr(p, 'is_successful', lambda _: False)
    monkeypatch.setattr(main, 'load_predicate_cache', lambda args: [
        CachedPredicate(args[1] == 2, False, 'p')])
    report = main.process_run_to_report(('unused', p))
    assert not report.successful
    assert report.observations == {f'"p" > {t}': False for t in range(4)}


def test_pbft_tolerances_share_observed_context(monkeypatch):
    from scripts import main
    p = PBFTProtocol()
    monkeypatch.setattr(p, 'is_successful', lambda _: True)
    monkeypatch.setattr(main, 'load_predicate_cache', lambda args: [
        CachedPredicate(args[1] == 1, args[1] == 1, 'p')])
    report = main.process_run_to_report(('unused', p))
    assert report.observations == {f'"p" > {t}': t == 0 for t in range(4)}


def test_pbft_context_uses_distinct_aggregate_cache_namespace():
    from scripts.main import _cache_paths_for
    p = PBFTProtocol()
    current = _cache_paths_for(p)
    p.CONTEXT_VERSION = None
    old = _cache_paths_for(p)
    assert current != old
    assert all('observed-only-v1' in path for path in current)
    assert 'observed-only' not in p.get_cache_path('run.txt', 0)


def test_other_protocols_keep_observed_context(monkeypatch):
    from src.protocols.xrpl import XRPLProtocol
    from scripts import main
    p = XRPLProtocol()
    monkeypatch.setattr(p, 'is_successful', lambda _: True)
    monkeypatch.setattr(main, 'load_predicate_cache', lambda _: [CachedPredicate(False, False, 'p')])
    assert main.process_run_to_report(('unused', p)).observations == {}


def test_standard_cache_pipeline_uses_restored_pbft(tmp_path):
    from src.analysis.cache import generate_predicate_cache, set_protocol
    from scripts.main import process_run_to_report
    class SmallPBFT(PBFTProtocol):
        def get_fields(self):
            return [(Prepare, 'view_no', 'view_current')]
    p = SmallPBFT()
    path = tmp_path / 'out1.txt'
    path.write_text('Sent: 1 -> 0 {"type":"PREPARE","view-number":1} ##1\nTask completed\n')
    set_protocol(p)
    for observer in range(4):
        generate_predicate_cache((str(path), observer))
    report = process_run_to_report((str(path), p))
    assert report.successful
    # One message supplies no ordered pair, so no predicate was observed.
    assert report.observations == {}
