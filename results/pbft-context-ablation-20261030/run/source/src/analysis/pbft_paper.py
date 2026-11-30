"""PBFT paper-era grammar and evaluator from commit ba5b6d82.

Restored for reproducibility at the user's request. Historical peer mutation
and observation behavior are intentional here. RedisRaft uses cache.py's
current evaluator. Original files and the pre-reset working tree are archived
under results/pbft-paper-reset-20260918.
"""
import itertools
import operator as op
from ..models.predicates import Assertion, Predicate

class PredicateState:
    """
    Lightweight wrapper that tracks per-run state for a predicate without copying.

    Instead of deep copying predicates for each run, we share the immutable
    predicate logic and only track mutable state (observed, observed_true) here.
    This significantly reduces memory usage and initialization overhead.
    """
    __slots__ = ['predicate', 'observed', 'observed_true']

    def __init__(self, predicate: Predicate) -> None:
        self.predicate = predicate
        self.observed = False
        self.observed_true = False

    def eval(self, l, r) -> bool:
        """Evaluate predicate with this instance's state tracking."""
        if self.observed_true or not (isinstance(l, self.predicate.typeL) and
                                       isinstance(r, self.predicate.typeR) and
                                       self.predicate.threshold <= len(l.peers)):
            return False
        self.observed = True
        for assertion in self.predicate.assertions:
            if not assertion.eval(l, r):
                return False
        self.observed_true = True
        return True

    def __str__(self) -> str:
        return str(self.predicate)

OPERATORS_BY_TYPE = {
    'seq_prp': [op.eq, op.ne, op.lt, op.gt],         # Proposal sequence numbers
    'flags': [op.eq, op.ne],                          # Validation flags
    'ledger_seq': [op.eq, op.ne, op.lt, op.gt],      # Ledger sequence numbers
    set[int]: [op.eq, op.ne, set.isdisjoint, set.issubset, set.issuperset],  # Peer sets
    'hash_l': [op.eq, op.ne],                         # Ledger hashes
    'hash_tx': [op.eq, op.ne],                        # Transaction hashes
    'time': [op.eq, op.ne],                           # Timestamps
    'seq':        [op.eq, op.ne, op.lt, op.gt],        # Generic sequence/integer fields (PBFT legacy)
    'view':       [op.eq, op.ne, op.lt, op.gt],
    'view_current': [op.eq, op.ne, op.lt, op.gt],
    'view_next':    [op.eq, op.ne, op.lt, op.gt],
    'seqno':      [op.eq, op.ne, op.lt, op.gt],
    'rid':        [op.eq, op.ne],
    'op':         [op.eq, op.ne],
    'op_first':   [op.eq, op.ne],
    'op_second':  [op.eq, op.ne],
    'proof_count':[op.eq, op.ne, op.lt, op.gt],
    'vc_proof_count':   [op.eq, op.ne, op.lt, op.gt],
    'prep_proof_count': [op.eq, op.ne, op.lt, op.gt],
}

def build_predicates(protocol) -> tuple[list[Predicate], dict]:
    """
    Build the full predicate list for the given protocol.

    Returns:
        (predicates, predicates_by_type)
        predicates:        flat list of all Predicate objects
        predicates_by_type: dict keyed by (typeL, typeR) for fast lookup
    """
    fields = protocol.get_fields()
    # Preserve the declared schema order; set iteration varies by process.
    message_types = list(dict.fromkeys(f[0] for f in fields))
    excluded = getattr(protocol, 'get_excluded_type_pairs', lambda: set())()

    predicates: list[Predicate] = []

    for threshold in range(1, 5):
        for left_type, right_type in itertools.product(message_types, repeat=2):
            if (left_type, right_type) in excluded:
                continue
            left_fields  = [f for f in fields if f[0] == left_type]
            right_fields = [f for f in fields if f[0] == right_type]

            compatible   = [
                (lf, rf)
                for lf, rf in itertools.product(left_fields, right_fields)
                if lf[2] == rf[2]
            ]

            for n_assertions in range(0, 4):
                for field_combo in itertools.combinations(compatible, n_assertions):
                    ops_per_field = [
                        [(lf, operator, rf) for operator in OPERATORS_BY_TYPE[lf[2]]]
                        for lf, rf in field_combo
                    ]
                    for op_combo in itertools.product(*ops_per_field):
                        assertions = [Assertion(lf[1], rf[1], o) for lf, o, rf in op_combo]
                        predicates.append(Predicate(left_type, right_type, threshold, assertions))

    predicates_by_type: dict[tuple[type, type], list[Predicate]] = {}
    for pred in predicates:
        predicates_by_type.setdefault((pred.typeL, pred.typeR), []).append(pred)

    return predicates, predicates_by_type

def evaluate_messages(messages, predicates_by_type):
    active_predicates_by_type: dict = {}
    all_predicate_states = []

    for key, pred_list in predicates_by_type.items():
        states = [PredicateState(pred) for pred in pred_list]
        active_predicates_by_type[key] = states
        all_predicate_states.extend(states)

    message_deduplication_map = {}
    for message in messages:

        if message in message_deduplication_map:
            message.peers.update(message_deduplication_map[message])

        for other_message, peers in message_deduplication_map.items():
            other_message.peers = peers
            type_key = (type(other_message), type(message))

            if type_key not in active_predicates_by_type:
                continue

            active_predicates = active_predicates_by_type[type_key]

            to_remove = [i for i, p in enumerate(active_predicates) if p.eval(other_message, message)]

            for i in reversed(to_remove):
                active_predicates.pop(i)

        message_deduplication_map.setdefault(message, set())
        message_deduplication_map[message] = message.peers

    return all_predicate_states
