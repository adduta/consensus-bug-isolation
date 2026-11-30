"""Network-only XRPL adapter using recipient-directed interceptor row order.

The policy is explicit and separate from recording labels. A forwarding row is
one occurrence; copy count is retained, never expanded into invented observations.
"""
import copy
import csv
import hashlib
import re
from collections import Counter, defaultdict
from contextlib import contextmanager
from dataclasses import dataclass, field
from functools import lru_cache

import numpy as np

from .xrpl_new_codec import PacketError, decode_packet, public_key
from .xrpl_new_inventory import long_path
from .xrpl_new_inventory import ACTION_COLUMNS
from ..analysis.cache import build_predicates

POLICY = 'recorded_unl_groups_v1'
MISSING_IDENTITY_POLICY = 'matching_values_and_presence_v1'


@dataclass(unsafe_hash=True)
class Proposal:
    close_time: int | None = None
    previous_ledger: bytes | None = None
    propose_seq: int | None = None
    transaction_hash: bytes | None = None
    peers: set = field(default_factory=set, compare=False)


@dataclass(unsafe_hash=True)
class Validation:
    consensus_hash: bytes | None = None
    flags: int | None = None
    ledger_hash: bytes | None = None
    ledger_sequence: int | None = None
    signing_time: int | None = None
    peers: set = field(default_factory=set, compare=False)


@dataclass
class Occurrence:
    message: Proposal | Validation
    reference: dict


class XRPLNewProtocol:
    name = 'xrpl_new'
    predicate_thresholds = range(1, 5)

    def get_fields(self):
        return [(Proposal, 'peers', set[int]), (Proposal, 'close_time', 'time'),
                (Proposal, 'previous_ledger', 'hash_l'), (Proposal, 'propose_seq', 'seq_prp'),
                (Proposal, 'transaction_hash', 'hash_tx'), (Validation, 'peers', set[int]),
                (Validation, 'consensus_hash', 'hash_tx'), (Validation, 'flags', 'flags'),
                (Validation, 'ledger_hash', 'hash_l'), (Validation, 'ledger_sequence', 'ledger_seq'),
                (Validation, 'signing_time', 'time')]

    def catalog(self, max_comparisons=3):
        if type(max_comparisons) is not int or not 0 <= max_comparisons <= 3:
            raise ValueError('xrpl_new supports up to three comparisons')
        predicates, _ = build_predicates(self, max_assertions=max_comparisons)
        # Explicit stable tie order; generic builder uses a type set internally.
        return sorted((p for p in predicates if all('consensus_hash' not in
                      (a.fieldL, a.fieldR) for a in p.assertions)), key=str)


def identity_map(path, number_of_nodes):
    result, nodes = {}, set()
    with long_path(path).open(newline='', encoding='utf-8-sig') as stream:
        for row in csv.DictReader(stream):
            try:
                node = int(row['node_id'])
                key = public_key(row['public_key'])
            except (ValueError, TypeError, KeyError) as error:
                raise ValueError('invalid_node_info_public_identity') from error
            if node in nodes or key in result or node not in range(number_of_nodes):
                raise ValueError('duplicate_or_out_of_range_public_identity')
            nodes.add(node)
            result[key] = node
    if nodes != set(range(number_of_nodes)):
        raise ValueError('incomplete_public_identity_map')
    return result


def topology(case, identities, iteration, policy):
    if policy != POLICY:
        raise ValueError('Explicit approved topology policy required')
    network = case['network']
    count = network['number_of_nodes']
    unl = network['unl_partition']
    groups = [set(group) for group in unl] if unl else [set(range(count)) for _ in range(count)]
    if len(groups) != count or any(not group <= set(range(count)) for group in groups):
        raise ValueError('invalid_unl_configuration')
    evidence = case['trust_evidence'][iteration]
    verified = set()
    for name, entry in evidence.items():
        match = re.search(r'_validator_(\d+)_log.txt$', name)
        if not match:
            continue
        node = int(match[1])
        if node not in range(count) or node in verified:
            raise ValueError('duplicate_or_unknown_validator_log')
        key = public_key(entry.get('own_key', {}).get('values', [''])[0])
        trusted = entry.get('trusted_set', {}).get('values', [])
        configured = entry.get('configured_entries', {}).get('values', [])
        if (identities.get(key) != node or len(trusted) != 2 or not configured or
                int(trusted[1]) != len(groups[node]) or int(configured[0]) != len(groups[node] - {node})):
            raise ValueError('unverified_recorded_trust')
        verified.add(node)
    if verified != set(range(count)):
        raise ValueError('incomplete_trust_evidence')
    observer_groups = sorted({tuple(sorted(group)) for group in groups})
    return groups, observer_groups


@contextmanager
def action_stream(path):
    # Large noncandidate ledger-data payloads must not hit csv's 128 KiB default.
    # Restore the process-global parser setting when leaving this dedicated read.
    old_limit = csv.field_size_limit(128 * 1024 * 1024)
    try:
        with long_path(path).open(newline='', encoding='utf-8-sig') as stream:
            yield stream
    except csv.Error as error:
        raise ValueError('malformed_action_csv_or_field_over_128MiB') from error
    finally:
        csv.field_size_limit(old_limit)


def read_history(path, identities, source, node_count, audit_sink=None):
    """Read full CSV; audit every row, including drops and other message types.

    Returns all forwarded candidate observations, before trust filtering, and a
    per-row audit. Errors on forwarded candidates block analysis of this case.
    """
    histories = defaultdict(list)
    audit, counts = [], Counter()
    emit = audit_sink if audit_sink is not None else audit.append
    decode = lru_cache(maxsize=4096)(decode_packet)
    with action_stream(path) as stream:
        reader = csv.DictReader(stream)
        if not ACTION_COLUMNS <= set(reader.fieldnames or []):
            raise ValueError('incomplete_action_csv_header')
        for row_no, row in enumerate(reader, 2):
            ref = dict(source, csv_row=row_no, csv_line_end=reader.line_num)
            counts['rows'] += 1
            try:
                if None in row or any(row.get(key) is None for key in ACTION_COLUMNS):
                    raise ValueError('malformed_csv_record')
                values = {name: int(row[name]) for name in
                          ('timestamp', 'action', 'send_amount', 'from_node_id', 'to_node_id')}
                if (any(v < 0 for v in values.values()) or
                        values['from_node_id'] not in range(node_count) or
                        values['to_node_id'] not in range(node_count)):
                    raise ValueError('range')
            except (ValueError, TypeError, KeyError):
                emit(dict(ref, status='invalid_row_metadata', blocks_analysis=True))
                counts['blocking_errors'] += 1
                continue
            copies, delay = values['send_amount'], values['action']
            ref.update(timestamp=values['timestamp'], transport_forwarder=values['from_node_id'],
                       destination=values['to_node_id'], copy_count=copies, action=delay,
                       delay_ms=delay if copies else None, message_type=row['message_type'])
            counts['forwarded_rows' if copies else 'dropped_rows'] += 1
            counts['forwarded_copies'] += copies
            candidate = row['message_type'].lower() in ('tmproposeset', 'tmvalidation')
            if not candidate:
                emit(dict(ref, status='outside_vocabulary', blocks_analysis=False))
                counts['outside_vocabulary'] += 1
                continue
            counts['candidate_rows'] += 1
            mutated = row.get('possibly_mutated_packet_data')
            packet = mutated if mutated not in (None, '') else row.get('packet_data')
            ref['payload_source'] = 'post_mutation' if mutated not in (None, '') else 'original'
            ref['changed'] = mutated not in (None, '') and mutated != row.get('packet_data')
            ref['packet_hex_sha256'] = hashlib.sha256((packet or '').encode()).hexdigest()
            try:
                if copies and delay == 4294967295:
                    raise PacketError('drop_sentinel_on_forwarded_row')
                decoded = decode(packet, row['message_type'])
                author = identities.get(decoded.author_key)
                if author is None:
                    raise PacketError('unmapped_or_missing_author')
                ref['author'] = author
                ref['missing_fields'] = list(decoded.missing)
                cls = Proposal if decoded.kind == 'TMProposeSet' else Validation
                # Approved policy: dataclass identity includes the missing-field
                # pattern (None) as well as every available identity value.
                # This never makes a comparison with a missing operand observed.
                message = cls(**decoded.fields, peers={author})
                if copies:
                    histories[values['to_node_id']].append(Occurrence(message, ref))
                emit(dict(ref, status='decoded' if copies else 'decoded_drop', blocks_analysis=False))
                counts['decoded_rows'] += 1
                if decoded.missing:
                    counts['missing_field_rows'] += 1
            except PacketError as error:
                emit(dict(ref, status=str(error), blocks_analysis=bool(copies)))
                counts['decode_errors'] += 1
                if copies:
                    counts['blocking_errors'] += 1
    return dict(histories), audit, dict(counts)


def evaluate_history(history, predicates, optimized=True):
    if optimized:
        from .xrpl_new_evaluator import evaluate
        return evaluate(history, predicates)
    return evaluate_history_arrays_v1(history, predicates, optimized=False)


def evaluate_history_arrays_v1(history, predicates, optimized=True):
    """Algorithm 2 snapshots with field-specific observation and raw witnesses.

    The optimized path evaluates assertion arrays in NumPy. The reference path
    uses ordinary loops, retaining exactly the same occurrence boundary.
    """
    observed = np.zeros(len(predicates), dtype=bool)
    true = observed.copy()
    witnesses = {}
    seen = {}
    by_type = defaultdict(list)
    for index, pred in enumerate(predicates):
        by_type[(pred.typeL, pred.typeR)].append(index)
    compiled = {}
    for types, ids in by_type.items():
        atoms, atom_ids, programs = [], {}, []
        for index in ids:
            program = []
            for assertion in predicates[index].assertions:
                key = str(assertion)
                if key not in atom_ids:
                    atom_ids[key] = len(atoms)
                    atoms.append(assertion)
                program.append(atom_ids[key])
            programs.append(program)
        width = max(map(len, programs), default=0)
        indices = np.full((len(ids), width), len(atoms), dtype=np.intp)
        for i, program in enumerate(programs):
            indices[i, :len(program)] = program
        compiled[types] = ids, atoms, programs, indices
    for occurrence in history:
        message = occurrence.message
        right = copy.copy(message)
        earlier = seen.get(message, {})
        right_refs = dict(earlier)
        for author in message.peers:
            right_refs.setdefault(author, occurrence.reference)
        right.peers = set(right_refs)
        for types, (ids, atoms, programs, indices) in compiled.items():
            if type(right) != types[1]:
                continue
            lefts = [(m, refs) for m, refs in seen.items() if type(m) == types[0]]
            if not lefts:
                continue
            snapshots = []
            for m, refs in lefts:
                left = copy.copy(m)
                left.peers = set(refs)
                snapshots.append(left)
            if optimized:
                available = np.zeros((len(lefts), len(atoms) + 1), dtype=bool)
                available[:, -1] = True
                matches = available.copy()
                for j, atom in enumerate(atoms):
                    rv = getattr(right, atom.fieldR)
                    if rv is None:
                        continue
                    for i, left in enumerate(snapshots):
                        lv = getattr(left, atom.fieldL)
                        if lv is not None:
                            available[i, j] = True
                            matches[i, j] = atom.op(lv, rv)
                support = np.array([len(left.peers) for left in snapshots])
                active = np.flatnonzero(~true[ids])
                active_ids = np.array(ids)[active]
                eligible = support[:, None] >= np.array([predicates[i].threshold for i in active_ids])
                hit = eligible.copy()
                for slot in range(indices.shape[1]):
                    columns = indices[active, slot]
                    eligible &= available[:, columns]
                    hit &= matches[:, columns]
                observed[active_ids] |= eligible.any(axis=0)
                hit &= eligible
                found = np.flatnonzero(hit.any(axis=0))
                for column in found:
                    index = int(active_ids[column])
                    first = int(np.flatnonzero(hit[:, column])[0])
                    true[index] = True
                    witnesses[index] = dict(left_author_rows=list(lefts[first][1].values()),
                                            right=occurrence.reference,
                                            right_author_rows=list(right_refs.values()))
                continue
            for index, program in zip(ids, programs):
                if true[index]:
                    continue
                pred = predicates[index]
                first = None
                for i, left in enumerate(snapshots):
                    if len(left.peers) < pred.threshold or any(
                            getattr(left, a.fieldL) is None or getattr(right, a.fieldR) is None
                            for a in pred.assertions):
                        continue
                    observed[index] = True
                    if all(a.eval(left, right) for a in pred.assertions):
                        first = i
                        break
                if first is not None:
                    true[index] = True
                    witnesses[index] = dict(left_author_rows=list(lefts[first][1].values()),
                                            right=occurrence.reference,
                                            right_author_rows=list(right_refs.values()))
        seen[message] = right_refs
    return observed, true, witnesses


def aggregate_observers(node_states, groups, predicate_count, max_observers,
                        observation_policy='any_observer_v1'):
    """Shared any-node context by default; retain the former rule for ablations.

    Topologically impossible thresholds remain unobserved under both policies.
    Trust filtering happens before this function; truth is unchanged.
    """
    if observation_policy not in ('any_observer_v1', 'threshold_observers_v1'):
        raise ValueError('Unknown observer context policy: ' + observation_policy)
    observed, true = [], []
    for pred in range(predicate_count):
        observed_nodes = {node for node, states in node_states.items() if states[0][pred]}
        true_nodes = {node for node, states in node_states.items() if states[1][pred]}
        for threshold in range(max_observers):
            if observation_policy == 'any_observer_v1':
                observed.append(bool(observed_nodes) and any(len(group) > threshold for group in groups))
            else:
                observed.append(any(len(observed_nodes.intersection(group)) > threshold for group in groups))
            true.append(any(len(true_nodes.intersection(group)) > threshold for group in groups))
    return np.array(observed), np.array(true)


def predictor_names(predicates, max_observers):
    return [f'"{pred}" > {threshold}' for pred in predicates for threshold in range(max_observers)]
