"""Label-blind ISOLATION grouping and post-hoc, multi-label group evaluation."""
from collections import Counter

from .fault_localization import aggregate, filter_increase, most_important


def isolate_groups(reports):
    """Repository importance/increase rules, iterative removal, stable lexical ties.

    Only Report(name, successful, observations) crosses this boundary. No reference
    labels are accepted. All original predicate hits are retained to audit overlap.
    As in the existing implementation, zero-importance singleton groups may remain.
    """
    failed = set()
    def observations():
        for report in reports:
            if not report.successful:
                failed.add(report.name)
            yield report
    aggregations = aggregate(observations())
    remaining = set(failed)
    original = {k: set(v.failure_true) for k, v in aggregations.items()}
    groups = []
    while remaining:
        candidates = filter_increase(aggregations)
        if not candidates:
            break
        name, value = most_important(dict(sorted(candidates.items())), len(remaining))
        assigned = set(value.failure_true)
        if not assigned:
            raise ValueError('Selected predicate makes no progress')
        groups.append(dict(predicate=name, importance=value.importance(len(remaining)),
            increase=value.increase(), failure=value.failure(), context=value.context(),
            failure_true=len(value.failure_true), failure_false=len(value.failure_false),
            successful_true=value.successful_true_count, successful_false=value.successful_false_count,
            assigned=sorted(assigned), all_failure_hits=sorted(original[name]),
            previously_assigned_hits=sorted(original[name]-assigned)))
        remaining -= assigned
        del aggregations[name]
        for value in aggregations.values():
            value.failure_true.difference_update(assigned)
            value.failure_false.difference_update(assigned)
    return dict(groups=groups, unassigned=sorted(remaining), failures=len(failed))


def quality(result, references, labels):
    """Best-F1 group per label (many labels may match one group), after grouping.

    Reference sets may overlap. Membership precision is not exclusive-class purity.
    Unknown members remain in group denominators. Unmatched labels score zero.
    """
    groups = [set(g['assigned']) for g in result['groups']]
    universe = set(references)
    groups = [g & universe for g in groups]
    scores = {}
    covered = set().union(*groups) if groups else set()
    for label in labels:
        positives = {i for i, values in references.items() if label in values}
        candidates = []
        hits = []
        for number, group in enumerate(groups):
            tp = len(positives & group)
            p = tp/len(group) if group else 0
            r = tp/len(positives) if positives else 0
            candidates.append((2*p*r/(p+r) if p+r else 0, -number, p, r, tp))
            hits.append(tp)
        best = max(candidates) if candidates else (0, 0, 0, 0, 0)
        scores[label] = dict(support=len(positives), matched_group=-best[1] if best[0] else None,
            precision=best[2], recall=best[3], f1=best[0], tp=best[4],
            fragmentation=sum(n > 0 for n in hits),
            largest_fragment_recall=max(hits, default=0)/len(positives) if positives else None,
            execution_coverage=len(positives & covered)/len(positives) if positives else None,
            unidentified=sorted(positives-covered))
    details = []
    for group in groups:
        counts = Counter(label for i in group for label in references[i])
        exclusive = Counter(next(iter(references[i])) for i in group if len(references[i]) == 1)
        details.append(dict(n=len(group), label_counts=dict(counts),
            membership_purity=max(counts.values(), default=0)/len(group) if group else None,
            exclusive_labels_present=len(exclusive), merges_distinct_exclusive_labels=len(exclusive)>1,
            exclusive_counts=dict(exclusive), multilabel=sum(len(references[i])>1 for i in group),
            unknown=sum(not references[i] for i in group)))
    supported = [v for v in scores.values() if v['support']]
    return dict(per_label=scores, macro={key: sum(v[key] for v in supported)/len(supported) if supported else None
        for key in ('precision', 'recall', 'f1', 'execution_coverage')}, groups=details,
        matching='Independent maximum F1 per reference label; ties use earliest group; many-to-one allowed.',
        merging_groups=sum(g['merges_distinct_exclusive_labels'] for g in details))
