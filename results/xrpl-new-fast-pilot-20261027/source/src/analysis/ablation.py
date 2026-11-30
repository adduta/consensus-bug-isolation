"""Protocol-independent event eligibility, native selection, and label scoring.

Adapters retain ownership of parsing, predicate generation, observation scope,
and tie policy. This module never filters histories or derives failure labels.
"""
from dataclasses import dataclass
from fractions import Fraction

import numpy as np

from .fault_localization import Aggregation, most_important


@dataclass(frozen=True)
class EventView:
    name: str
    events: frozenset[str]


def restrict_catalog(predicates, view):
    """Restrict native candidates, preserving their order and object identities."""
    available = {t.__name__ for p in predicates for t in (p.typeL, p.typeR)}
    unknown = view.events - available
    if unknown:
        raise ValueError(f'Unknown event types in {view.name}: {sorted(unknown)}')
    selected = [p for p in predicates if p.typeL.__name__ in view.events
                and p.typeR.__name__ in view.events]
    if not selected:
        raise ValueError(f'Empty candidate catalog for {view.name}')
    catalog = {}
    for predicate in selected:
        catalog.setdefault((predicate.typeL, predicate.typeR), []).append(predicate)
    return selected, catalog


def event_family(left, right, local_events):
    return '-'.join('local' if name in local_events else 'network'
                    for name in (left, right))


class FailureBits:
    """Exact failure membership; len() exposes native Aggregation counts."""
    def __init__(self, value=0):
        self.value = value

    def __len__(self):
        return self.value.bit_count()


class ObservationAccumulator:
    """Aggregate streamed predictor states without retaining a run-state cache.

    Predictor names can describe arbitrary protocol-specific observer rules.
    The caller provides observed/true vectors; there is no node-count assumption.
    """
    def __init__(self, cohort, names):
        self.names = list(names)
        if len(set(self.names)) != len(self.names):
            raise ValueError('Duplicate predictor names')
        self.cohort = {r['id']: r for r in cohort}
        if len(self.cohort) != len(cohort):
            raise ValueError('Duplicate run identifiers')
        self.failures = [r['id'] for r in cohort if not r['successful']]
        self.failure_index = {name: i for i, name in enumerate(self.failures)}
        self.ft = [0] * len(names)
        self.fo = [0] * len(names)
        self.st = np.zeros(len(names), dtype=np.int64)
        self.so = np.zeros(len(names), dtype=np.int64)
        self.seen = set()

    def add(self, run_id, observed, true):
        if run_id not in self.cohort or run_id in self.seen:
            raise ValueError(f'Unknown or repeated observation: {run_id}')
        observed = np.asarray(observed, dtype=bool)
        true = np.asarray(true, dtype=bool)
        if observed.shape != (len(self.names),) or true.shape != observed.shape:
            raise ValueError('Wrong predictor-state vector shape')
        if np.any(true & ~observed):
            raise ValueError('A true predictor must be observed')
        if self.cohort[run_id]['successful']:
            self.st += true
            self.so += observed
        else:
            bit = 1 << self.failure_index[run_id]
            for key in np.flatnonzero(true):
                self.ft[int(key)] |= bit
            for key in np.flatnonzero(observed):
                self.fo[int(key)] |= bit
        self.seen.add(run_id)

    def aggregations(self):
        if self.seen != self.cohort.keys():
            raise ValueError('Missing run observations')
        result = {}
        for i, name in enumerate(self.names):
            if not self.ft[i]:
                continue
            agg = Aggregation()
            agg.failure_true = FailureBits(self.ft[i])
            agg.failure_false = FailureBits(self.fo[i] & ~self.ft[i])
            agg.successful_true_count = int(self.st[i])
            agg.successful_false_count = int(self.so[i] - self.st[i])
            result[name] = agg
        return result


def select_groups(accumulator, order_aggregations):
    """Native Increase/Importance/max selection with exact bitset removal.

    order_aggregations is the adapter's existing filter/tie-order function.
    Category labels are neither read nor supplied to the ranking procedure.
    """
    aggs = order_aggregations(accumulator.aggregations())
    original = {name: agg.failure_true.value for name, agg in aggs.items()}
    remaining = (1 << len(accumulator.failures)) - 1

    def members(bits):
        return [name for i, name in enumerate(accumulator.failures)
                if bits & (1 << i)]

    groups = []
    while remaining:
        eligible = {name: agg for name, agg in aggs.items() if agg.increase() > 0}
        if not eligible:
            break
        name, agg = most_important(eligible, remaining.bit_count())
        assigned = agg.failure_true.value
        if not assigned or assigned & ~remaining:
            raise RuntimeError('Invalid native selection membership')
        groups.append(dict(rank=len(groups) + 1, predicate=name,
                           assigned=members(assigned),
                           all_failure_hits=members(original[name]),
                           failure_true=len(agg.failure_true),
                           failure_false=len(agg.failure_false),
                           successful_true=agg.successful_true_count,
                           successful_false=agg.successful_false_count,
                           increase=agg.increase(),
                           importance=agg.importance(remaining.bit_count())))
        remaining &= ~assigned
        del aggs[name]
        for other in aggs.values():
            other.failure_true.value &= ~assigned
            other.failure_false.value &= ~assigned
    return dict(groups=groups, unassigned=members(remaining))


def label_metrics(members, positives, known):
    members, positives, known = set(members), set(positives), set(known)
    if not positives <= known:
        raise ValueError('Recorded positives must have known label status')
    tp, denominator, support = len(members & positives), len(members & known), len(positives)
    fp, fn = denominator - tp, support - tp
    if support:
        precision = tp / denominator if denominator else None
        recall = tp / support
        # With an entirely unknown group, precision and F-scores are undefined.
        f1 = 2 * tp / (2 * tp + fp + fn) if denominator else None
        f05 = 5 * tp / (5 * tp + 4 * fp + fn) if denominator else None
    else:
        precision = recall = f1 = f05 = None
    return dict(assigned=len(members), tp=tp, fp=fp, fn=fn,
                tn=len(known - members - positives), support=support,
                known=denominator, unknown=len(members) - denominator,
                precision=precision, recall=recall, f1=f1, f0_5=f05)


def score_groups(selection, cohort, labels):
    """Overlapping per-label scores; exact best-F1 ties use earliest rank."""
    failures = {row['id'] for row in cohort if not row['successful']}
    positives = {label: {r['id'] for r in cohort
                         if r['id'] in failures and label in r['labels']} for label in labels}
    known = {label: {r['id'] for r in cohort if r['id'] in failures
                    and label in r['known_labels']} for label in labels}
    seen, records, best = set(), [], {}
    for group in selection['groups']:
        members = set(group['assigned'])
        if len(members) != len(group['assigned']) or not members <= failures or seen & members:
            raise ValueError('Assigned groups must be disjoint subsets of failures')
        seen |= members
        for label in labels:
            metric = label_metrics(members, positives[label], known[label])
            row = dict(label=label, rank=group['rank'], predicate=group['predicate'], **metric)
            records.append(row)
            if metric['f1'] is not None:
                value = Fraction(2 * metric['tp'], 2 * metric['tp'] + metric['fp'] + metric['fn'])
                old = best.get(label)
                if old is None or value > old[0]:
                    best[label] = value, row
    unassigned = selection['unassigned']
    if len(unassigned) != len(set(unassigned)) or seen & set(unassigned) or seen | set(unassigned) != failures:
        raise ValueError('Assigned and unassigned failures must cover the fixed cohort')
    chosen = {}
    for label in labels:
        chosen[label] = best[label][1] if label in best else dict(
            label=label, rank=None, predicate=None,
            **label_metrics(set(), positives[label], known[label]))
    return dict(per_group=records, best=chosen)
