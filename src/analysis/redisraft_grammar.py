"""Bounded RedisRaft grammar using XRPL/PBFT's shared predicate evaluator.

The comparison bound is retained from the RedisRaft runner. Sender thresholds,
prefix snapshots, peer-set assertions and process tolerances follow the shared
pipeline. Receiver mode additionally supports a small, explicit set of
within-message relations; it does not generate general unary literals.
"""
import copy
import operator

from .cache import build_predicates, evaluate_messages
from ..models.predicates import Assertion
from ..protocols.redisraft import RedisRaftProtocol, _parse_events


_OPERATORS = {'eq': operator.eq, 'ne': operator.ne,
              'lt': operator.lt, 'gt': operator.gt}


class IntraMessagePredicate:
    """One approved relation between two fields of the same received message."""

    __slots__ = ['message_type', 'threshold', 'assertion']

    def __init__(self, message_type, threshold, left_field, relation, right_field):
        self.message_type = message_type
        self.threshold = threshold
        self.assertion = Assertion(left_field, right_field, _OPERATORS[relation])

    def evaluate(self, message):
        return self.assertion.eval(message, message)

    def __str__(self):
        return (f'IntraPredicate(at least {self.threshold} {self.message_type.__name__} '
                f'where {self.assertion})')


class SchedulerGrammar:
    def __init__(self, max_comparisons=1, protocol=None):
        if max_comparisons not in (1, 2):
            raise ValueError('max_comparisons must be 1 or 2')
        self.max_comparisons = max_comparisons
        self.protocol = protocol or RedisRaftProtocol()
        predicates, self.predicates_by_type = build_predicates(
            self.protocol, max_assertions=max_comparisons)
        self.intra_predicates_by_type = {}
        for spec in getattr(self.protocol, 'get_intra_message_predicates', lambda: [])():
            predicate = IntraMessagePredicate(*spec)
            self.intra_predicates_by_type.setdefault(predicate.message_type, []).append(predicate)
        all_predicates = predicates + [predicate
                                       for values in self.intra_predicates_by_type.values()
                                       for predicate in values]
        self.names = sorted(name for pred in all_predicates
                            for name in self.protocol.wrap_observations(str(pred), set()))

    def _evaluate_stream(self, stream):
        states = [(str(state), state.observed, state.observed_true)
                  for state in evaluate_messages(stream, self.predicates_by_type)]
        if not self.intra_predicates_by_type:
            return states

        status = {str(predicate): [False, False]
                  for predicates in self.intra_predicates_by_type.values()
                  for predicate in predicates}
        seen = {}
        for message in stream:
            current = copy.copy(message)
            current.peers = seen.get(message, set()) | message.peers
            for predicate in self.intra_predicates_by_type.get(type(message), []):
                if predicate.threshold <= len(current.peers):
                    status[str(predicate)][0] = True
                    if predicate.evaluate(current):
                        status[str(predicate)][1] = True
            seen[message] = current.peers
        states.extend((name, observed, observed_true)
                      for name, (observed, observed_true) in status.items())
        return states

    def evaluate(self, events):
        messages = _parse_events(events)
        # Same aggregation as scripts.main.process_run_to_report: absence of a
        # threshold-qualified pair is unobserved, not an observed false value.
        aggregated = {}
        for node in range(self.protocol.get_num_nodes()):
            stream = self.protocol.filter_messages(messages, node)
            for name, observed, observed_true in self._evaluate_stream(stream):
                if not observed:
                    continue
                nodes = aggregated.setdefault(name, set())
                if observed_true:
                    nodes.add(node)
        observations = {}
        for pred, nodes in aggregated.items():
            observations.update(self.protocol.wrap_observations(pred, nodes))
        return {name for name, value in observations.items() if value}, set(observations)

    def evaluate_streams(self, streams):
        """Reset evaluator at every boot; tolerate physical nodes, not restarts."""
        aggregated = {}
        for (node, boot), stream in sorted(streams.items()):
            for name, observed, observed_true in self._evaluate_stream(stream):
                if observed:
                    nodes = aggregated.setdefault(name, set())
                    if observed_true:
                        nodes.add(node)
        observations = {}
        for pred, nodes in aggregated.items():
            observations.update(self.protocol.wrap_observations(pred, nodes))
        return {name for name, value in observations.items() if value}, set(observations)
