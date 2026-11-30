"""PBFT-only observation backend; the native evaluator and histories are intact."""
import copy

import numpy as np

from .ablation import EventView, event_family, restrict_catalog
from .cache import build_predicates
from ..protocols.pbft import PBFTProtocol

_CONTEXT = None


def build_context(config):
    if config['protocol'] != 'pbft' or config['max_comparisons'] != 3:
        raise ValueError('Only native PBFT with three comparisons is implemented')
    protocol = PBFTProtocol(data_dir=config['data_dir'])
    predicates, _ = build_predicates(protocol)
    contexts = {}
    for definition in config['views']:
        view = EventView(definition['name'], frozenset(definition['events']))
        if view.name in contexts:
            raise ValueError(f'Duplicate event view: {view.name}')
        selected, catalog = restrict_catalog(predicates, view)
        by_name = {str(p): p for p in selected}
        if len(by_name) != len(selected):
            raise ValueError('Native catalog contains duplicate predicate descriptions')
        names = sorted(by_name)
        indices = {id(by_name[name]): i for i, name in enumerate(names)}
        tolerance = range(protocol.get_num_nodes())
        candidates = [dict(name=f'"{name}" > {t}', base=name,
                           left=by_name[name].typeL.__name__,
                           right=by_name[name].typeR.__name__, tolerance=t,
                           family=event_family(by_name[name].typeL.__name__,
                                               by_name[name].typeR.__name__,
                                               set(config['local_events'])))
                      for name in names for t in tolerance]
        contexts[view.name] = dict(view=view, catalog=catalog, names=names,
                                   indices=indices, candidates=candidates,
                                   by_name=by_name)
    return protocol, contexts


def initialize_worker(config):
    global _CONTEXT
    _CONTEXT = build_context(config)


def evaluate_run(task):
    """Fresh per-view objects prevent historical peer mutation from leaking.

    All original events are supplied to the evaluator, including events that
    are ineligible as predicate endpoints. No traces, outcomes or labels change.
    """
    run_id, path = task
    protocol, contexts = _CONTEXT
    parsed = protocol.parse_log(path)
    observations = {}
    for view, ctx in contexts.items():
        observed = np.zeros(len(ctx['names']), dtype=bool)
        true_count = np.zeros(len(ctx['names']), dtype=np.uint8)
        for node in range(protocol.get_num_nodes()):
            history = copy.deepcopy(protocol.filter_messages(parsed, node))
            states = protocol.evaluate_messages(history, ctx['catalog'])
            for state in states:
                index = ctx['indices'][id(state.predicate)]
                observed[index] |= state.observed
                true_count[index] += bool(state.observed_true)
        observations[view] = (observed, true_count)
    return run_id, observations


def predictor_vectors(protocol, observed, true_count):
    """PBFT's existing >t observer conditions share an observed-anywhere context."""
    nodes = protocol.get_num_nodes()
    return (np.repeat(observed, nodes),
            (true_count[:, None] > np.arange(nodes)).reshape(-1))


def selected_witness(protocol, predicate, path, tolerance):
    """Replay the unchanged historical evaluator on a selected predicate only.

    Record its first satisfying pair per node. Views use the same ordered
    histories; no global causality or shared-operation membership is inferred.
    """
    from .pbft_paper import PredicateState

    class WitnessState(PredicateState):
        def __init__(self, candidate):
            super().__init__(candidate)
            self.witness = None
            self.positions = {}

        def eval(self, left, right):
            # super() is the actual evaluator's condition/assertion implementation.
            if super().eval(left, right):
                self.witness = dict(left_index=self.positions[id(left)],
                                    right_index=self.positions[id(right)],
                                    left=snapshot(left), right=snapshot(right))
                return True
            return False

    def snapshot(message):
        fields = {name for cls, name, _ in protocol.get_fields() if isinstance(message, cls)}
        return dict(type=type(message).__name__, fields={
            name: sorted(value) if isinstance(value := getattr(message, name), set) else value
            for name in sorted(fields)})

    parsed = protocol.parse_log(path)
    result = []
    for node in range(protocol.get_num_nodes()):
        history = copy.deepcopy(protocol.filter_messages(parsed, node))
        state = WitnessState(predicate)
        state.positions = {id(message): index for index, message in enumerate(history)}
        # Same body map and update order as pbft_paper.evaluate_messages.
        seen = {}
        for message in history:
            if message in seen:
                message.peers.update(seen[message])
            for other, peers in seen.items():
                other.peers = peers
                state.eval(other, message)
            seen.setdefault(message, set())
            seen[message] = message.peers
            if state.observed_true:
                result.append(dict(node=node, **state.witness))
                break
    if len(result) <= tolerance:
        raise RuntimeError('Saved selected predicate witness does not meet tolerance')
    return result
