"""Fresh schema-5 RedisRaft observations; restrict candidates, never histories."""
import copy

import numpy as np

from .ablation import EventView, event_family, restrict_catalog
from .cache import PredicateState, build_predicates, evaluate_messages
from ..protocols.redisraft_local_v5 import LocalAugmentedProtocol


def build_context(config):
    if config['protocol'] != 'redisraft' or config['max_comparisons'] not in (1, 2):
        raise ValueError('RedisRaft supports a fixed common bound of one or two comparisons')
    protocol = LocalAugmentedProtocol()
    predicates, _ = build_predicates(protocol, max_assertions=config['max_comparisons'])
    contexts = {}
    for definition in config['views']:
        view = EventView(definition['name'], frozenset(definition['events']))
        if view.name in contexts:
            raise ValueError('Duplicate event view')
        selected, catalog = restrict_catalog(predicates, view)
        by_name = {str(p): p for p in selected}
        if len(by_name) != len(selected):
            raise ValueError('Duplicate native predicate description')
        candidates = []
        for name in sorted(by_name):
            p = by_name[name]
            for wrapped in protocol.wrap_observations(name, set()):
                candidates.append(dict(name=wrapped, base=name,
                    left=p.typeL.__name__, right=p.typeR.__name__,
                    tolerance=int(wrapped.rsplit(' > ', 1)[1]),
                    family=event_family(p.typeL.__name__, p.typeR.__name__, set(config['local_events']))))
        candidates.sort(key=lambda c: c['name'])
        contexts[view.name] = dict(view=view, catalog=catalog, by_name=by_name,
                                  candidates=candidates, names=[c['name'] for c in candidates])
    return protocol, contexts


def evaluate_streams(protocol, context, streams):
    """Native boot-local evaluation and existential truth per physical node."""
    aggregated = {}
    for (node, _boot), stream in sorted(streams.items()):
        for state in evaluate_messages(stream, context['catalog']):
            if state.observed:
                nodes = aggregated.setdefault(str(state), set())
                if state.observed_true:
                    nodes.add(node)
    observations = {}
    for name, nodes in aggregated.items():
        observations.update(protocol.wrap_observations(name, nodes))
    return (np.asarray([n in observations for n in context['names']], dtype=bool),
            np.asarray([observations.get(n, False) for n in context['names']], dtype=bool))


def selected_witness(protocol, predicate, streams, tolerance):
    """First native satisfying pair per physical node; never cross boots.

    Mirrors cache.evaluate_messages's sender snapshots and exact-body map.
    Event order is local handoff order, not a global causal or failure timeline.
    """
    def snapshot(event):
        fields = {name for cls, name, _ in protocol.get_fields() if isinstance(event, cls)}
        return dict(type=type(event).__name__, raw_event=event.raw_event,
                    fields={name: sorted(value) if isinstance(value := getattr(event, name), set)
                            else value for name in sorted(fields)})

    result, found = [], set()
    for (node, boot), stream in sorted(streams.items()):
        if node in found:
            continue
        state, seen = PredicateState(predicate), {}
        for position, event in enumerate(stream):
            right = copy.copy(event)
            right.peers = seen.get(event, (None, set()))[1] | event.peers
            for previous, (left_position, senders) in seen.items():
                left = copy.copy(previous)
                left.peers = senders
                if state.eval(left, right):
                    result.append(dict(node=node, boot=boot, left_index=left_position,
                                       right_index=position, left=snapshot(left), right=snapshot(right)))
                    found.add(node)
                    break
            if node in found:
                break
            # Keep the first occurrence, as the native dictionary does for equal bodies.
            seen[event] = (seen.get(event, (position, set()))[0], right.peers)
    if len(found) <= tolerance:
        raise ValueError('Witness does not reproduce the selected observer condition')
    return result
