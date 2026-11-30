"""Bounded RedisRaft scheduler grammar with same-event-pair conjunctions.

Existence and single comparisons retain the pilot names and semantics. Two
comparisons use distinct (left field, right field) pairs, matching the shared
full-grammar builder. Both must hold on ONE ordered pair in ONE node stream.
"""
import itertools

from .cache import OPERATORS_BY_TYPE
from ..protocols.redisraft import RedisRaftProtocol, _parse_events


class SchedulerGrammar:
    def __init__(self, max_comparisons=1, *, fields=None):
        if max_comparisons not in (1, 2):
            raise ValueError('max_comparisons must be 1 or 2')
        self.max_comparisons = max_comparisons
        self.tables = {}
        fields = fields if fields is not None else RedisRaftProtocol().get_scheduler_fields()
        fields = [f for f in fields if f[1] != 'peers']
        types = sorted({f[0] for f in fields}, key=lambda t: t.__name__)
        for left, right in itertools.product(types, repeat=2):
            atoms = [(lf[1], rf[1], op)
                     for lf, rf in itertools.product(
                         [f for f in fields if f[0] == left],
                         [f for f in fields if f[0] == right])
                     if lf[2] == rf[2] for op in OPERATORS_BY_TYPE[lf[2]]]
            combinations = [()] + [(i,) for i in range(len(atoms))]
            if max_comparisons == 2:
                combinations += [(i, j) for i, j in itertools.combinations(range(len(atoms)), 2)
                                 if atoms[i][:2] != atoms[j][:2]]
            prefix = f'{left.__name__}->{right.__name__}:'
            names = [prefix + (' AND '.join(
                f'{atoms[i][0]} {atoms[i][2].__name__} {atoms[i][1]}' for i in combo)
                if combo else 'exists') for combo in combinations]
            # A false atomic comparison eliminates every conjunction requiring it.
            dependent = [sum(1 << k for k, combo in enumerate(combinations) if i in combo)
                         for i in range(len(atoms))]
            self.tables[left, right] = (atoms, names, dependent, (1 << len(names))-1)
        self.names = sorted(name for _, names, _, _ in self.tables.values() for name in names)

    def evaluate(self, events):
        return self.evaluate_messages(_parse_events(events))

    def evaluate_messages(self, messages):
        protocol = RedisRaftProtocol()
        truth = {}
        for node in range(3):
            stream = protocol.filter_messages(messages, node)
            for position, right in enumerate(stream):
                for left in stream[:position]:
                    key = type(left), type(right)
                    atoms, names, dependent, full = self.tables[key]
                    # Preserve observation even when every nonempty predicate fails.
                    previous = truth.setdefault(key, 0)
                    if previous == full:
                        continue
                    hits = full
                    for (lf, rf, op), mask in zip(atoms, dependent):
                        if not op(getattr(left, lf), getattr(right, rf)):
                            hits &= ~mask
                    truth[key] = previous | hits
        true, observed = set(), set()
        for key, mask in truth.items():
            names = self.tables[key][1]
            observed.update(names)
            while mask:
                bit = mask & -mask
                true.add(names[bit.bit_length()-1])
                mask ^= bit
        return true, observed


class DispatchGrammar(SchedulerGrammar):
    """Message-only grammar over raw dispatch records in recorder order."""
    def __init__(self, max_comparisons=1):
        super().__init__(max_comparisons, fields=RedisRaftProtocol().get_fields())

    def evaluate(self, records):
        from ..protocols.redisraft_messages import parse_dispatches
        return self.evaluate_messages(parse_dispatches(records))
