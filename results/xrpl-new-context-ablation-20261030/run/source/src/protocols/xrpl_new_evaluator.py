"""Exact truth-table memoization for the xrpl_new comparison grammar.

For a fixed type pair, every predicate depends only on atomic comparison truth,
operand availability, and left author count. Repeated signatures cannot change
monotone observed/true states or their earliest witness. We retain occurrence
order and complete author snapshots, but evaluate each signature only once.
"""
import numpy as np


class HistoryIndex:
    def __init__(self, fields):
        self.fields = fields
        self.positions = {}
        self.refs = []
        self.values = {name: np.full(128, -1, dtype=np.int64) for name in fields}
        self.peers = np.zeros(128, dtype=np.uint64)
        self.support = np.zeros(128, dtype=np.uint8)

    def put(self, message, values, peers, refs):
        position = self.positions.get(message)
        if position is None:
            position = len(self.refs)
            if position == len(self.peers):
                self.peers = np.pad(self.peers, (0, position))
                self.support = np.pad(self.support, (0, position))
                self.values = {name: np.pad(array, (0, position), constant_values=-1)
                               for name, array in self.values.items()}
            self.positions[message] = position
            self.refs.append(refs)
            for name, value in values.items():
                self.values[name][position] = value
        else:
            self.refs[position] = refs
        self.peers[position] = peers
        self.support[position] = len(refs)


def compile_catalog(predicates):
    fields, pairs = {}, {}
    for index, predicate in enumerate(predicates):
        for kind in (predicate.typeL, predicate.typeR):
            fields.setdefault(kind, set())
        pair = pairs.setdefault((predicate.typeL, predicate.typeR),
                                dict(ids=[], atoms=[], atom_ids={}, masks=[], thresholds=[], seen=set()))
        mask = 0
        for atom in predicate.assertions:
            if atom.fieldL != 'peers':
                fields[predicate.typeL].add(atom.fieldL)
            if atom.fieldR != 'peers':
                fields[predicate.typeR].add(atom.fieldR)
            key = str(atom)
            if key not in pair['atom_ids']:
                pair['atom_ids'][key] = len(pair['atoms'])
                pair['atoms'].append(atom)
            mask |= 1 << pair['atom_ids'][key]
        pair['ids'].append(index)
        pair['masks'].append(mask)
        pair['thresholds'].append(predicate.threshold)
    for pair in pairs.values():
        # Three additional bits encode capped author support 0..4.
        if 2 * len(pair['atoms']) + 3 > 64 or max(pair['thresholds']) > 4:
            raise ValueError('Signature width unsupported by xrpl_new fast evaluator')
        pair['ids'] = np.asarray(pair['ids'], dtype=np.intp)
        pair['masks'] = np.asarray(pair['masks'], dtype=np.uint64)
        pair['thresholds'] = np.asarray(pair['thresholds'], dtype=np.uint8)
    return {kind: HistoryIndex(sorted(names)) for kind, names in fields.items()}, pairs


def evaluate(history, predicates):
    tables, pairs = compile_catalog(predicates)
    observed = np.zeros(len(predicates), dtype=bool)
    true = observed.copy()
    witnesses, hashes, last_evaluated = {}, {}, {}
    version = 0

    def value(raw):
        if raw is None:
            return -1
        if isinstance(raw, bytes):
            return hashes.setdefault(raw, len(hashes))
        return raw

    for occurrence in history:
        message = occurrence.message
        right_table = tables.get(type(message))
        if right_table is None:
            continue
        position = right_table.positions.get(message)
        earlier = right_table.refs[position] if position is not None else {}
        right_refs = dict(earlier)
        for author in message.peers:
            if not 0 <= author < 64:
                raise ValueError('xrpl_new fast evaluator requires node IDs in 0..63')
            right_refs.setdefault(author, occurrence.reference)
        right_peers = np.uint64(sum(1 << author for author in right_refs))
        right_values = {name: value(getattr(message, name)) for name in right_table.fields}
        signature = version, int(right_peers)
        if last_evaluated.get(message) != signature:
            for (left_type, right_type), pair in pairs.items():
                if type(message) != right_type:
                    continue
                table = tables[left_type]
                count = len(table.refs)
                if not count:
                    continue
                active = np.flatnonzero(~true[pair['ids']])
                if not len(active):
                    continue
                available = np.zeros(count, dtype=np.uint64)
                matched = available.copy()
                for bit, atom in enumerate(pair['atoms']):
                    if atom.fieldL == 'peers':
                        left = table.peers[:count]
                        right = right_peers
                        known = np.ones(count, dtype=bool)
                    else:
                        left = table.values[atom.fieldL][:count]
                        right = right_values[atom.fieldR]
                        if right < 0:
                            continue
                        known = left >= 0
                    operator = atom.op.__name__
                    if operator == 'eq':
                        result = left == right
                    elif operator == 'ne':
                        result = left != right
                    elif operator == 'lt':
                        result = left < right
                    elif operator == 'gt':
                        result = left > right
                    elif operator == 'isdisjoint':
                        result = (left & right) == 0
                    elif operator == 'issubset':
                        result = (left & right) == left
                    elif operator == 'issuperset':
                        result = (left & right) == right
                    else:
                        raise ValueError('Unsupported xrpl_new comparison operator')
                    available |= known.astype(np.uint64) << bit
                    matched |= (known & result).astype(np.uint64) << bit
                width = len(pair['atoms'])
                support = np.minimum(table.support[:count], 4).astype(np.uint64)
                signatures = matched | (available << width) | (support << (2 * width))
                unique, first = np.unique(signatures, return_index=True)
                novel = [int(first[j]) for j in np.argsort(first) if int(unique[j]) not in pair['seen']]
                if not novel:
                    continue
                pair['seen'].update(int(signatures[j]) for j in novel)
                ids, required = pair['ids'][active], pair['masks'][active]
                eligible = ((available[novel, None] & required) == required)
                eligible &= support[novel, None] >= pair['thresholds'][active]
                hit = eligible & ((matched[novel, None] & required) == required)
                observed[ids] |= eligible.any(axis=0)
                for column in np.flatnonzero(hit.any(axis=0)):
                    index = int(ids[column])
                    first_match = novel[int(np.flatnonzero(hit[:, column])[0])]
                    true[index] = True
                    witnesses[index] = dict(left_author_rows=list(table.refs[first_match].values()),
                                            right=occurrence.reference,
                                            right_author_rows=list(right_refs.values()))
            last_evaluated[message] = signature
        changed = position is None or len(right_refs) != len(earlier)
        right_table.put(message, right_values, right_peers, right_refs)
        version += changed
    return observed, true, witnesses
