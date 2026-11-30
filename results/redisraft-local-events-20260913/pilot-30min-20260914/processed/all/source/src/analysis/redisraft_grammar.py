"""Bounded RedisRaft grammar using XRPL/PBFT's shared predicate evaluator.

The comparison bound is retained from the RedisRaft runner. Sender thresholds,
prefix snapshots, peer-set assertions and process tolerances follow the shared
pipeline. Every predicate requires two ordered message/event occurrences.
"""
from .cache import build_predicates, evaluate_messages
from ..protocols.redisraft import RedisRaftProtocol, _parse_events


class SchedulerGrammar:
    def __init__(self, max_comparisons=1, protocol=None):
        if max_comparisons not in (1, 2):
            raise ValueError('max_comparisons must be 1 or 2')
        self.max_comparisons = max_comparisons
        self.protocol = protocol or RedisRaftProtocol()
        predicates, self.predicates_by_type = build_predicates(
            self.protocol, max_assertions=max_comparisons)
        self.names = sorted(name for pred in predicates
                            for name in self.protocol.wrap_observations(str(pred), set()))

    def _evaluate_stream(self, stream):
        return [(str(state), state.observed, state.observed_true)
                for state in evaluate_messages(stream, self.predicates_by_type)]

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
