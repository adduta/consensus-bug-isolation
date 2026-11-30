"""Label-blind categorical k-modes and exclusive-label partition diagnostics."""
from collections import Counter

import numpy as np


def assign(values, centers):
    """Hamming distance preserves true/false/unobserved as distinct categories."""
    distances = np.count_nonzero(values[:, None, :] != centers[None, :, :], axis=2)
    return distances.argmin(axis=1), distances.min(axis=1)


def fit_modes(values, k, seed, max_iterations=50):
    if values.ndim != 2 or not values.shape[0] or not values.shape[1]:
        raise ValueError('Expected nonempty feature matrix')
    if not np.isin(values, [0, 1, 2]).all() or not 1 <= k <= len(values):
        raise ValueError('Invalid categories or cluster count')
    rng = np.random.default_rng(seed)
    # Farthest-first initialization, independent of labels and outcome families.
    centers = [values[int(rng.integers(len(values)))].copy()]
    nearest = np.count_nonzero(values != centers[0], axis=1)
    while len(centers) < k and nearest.max() > 0:
        candidates = np.flatnonzero(nearest == nearest.max())
        center = values[int(rng.choice(candidates))].copy()
        centers.append(center)
        nearest = np.minimum(nearest, np.count_nonzero(values != center, axis=1))
    centers = np.array(centers)
    history = []
    converged = False
    for _ in range(max_iterations):
        placement, distance = assign(values, centers)
        history.append(int(distance.sum()))
        updated = centers.copy()
        for cluster in range(len(centers)):
            members = values[placement == cluster]
            if not len(members):
                continue
            counts = np.array([(members == category).sum(axis=0) for category in range(3)])
            modes = counts.argmax(axis=0)
            # Preserve old center on tied counts, avoiding arbitrary oscillation.
            tied = counts[centers[cluster], np.arange(values.shape[1])] == counts.max(axis=0)
            updated[cluster] = np.where(tied, centers[cluster], modes)
        if np.array_equal(updated, centers):
            converged = True
            break
        centers = updated
    placement, distance = assign(values, centers)
    history.append(int(distance.sum()))
    if any(b > a for a, b in zip(history, history[1:])):
        raise ValueError('Clustering objective increased')
    return centers, placement, dict(objective_history=history,
        requested_groups=k, realized_groups=len(set(map(int, placement))),
        iterations=len(history)-1, converged=converged)


def first_match(ids, values, names):
    """Apply frozen greedy predicate order to another failure cohort."""
    remaining = np.ones(len(ids), dtype=bool)
    groups = []
    for column, name in enumerate(names):
        selected = remaining & (values[:, column] == 2)
        if selected.any():
            groups.append(dict(predicate=name, assigned=[ids[i] for i in np.flatnonzero(selected)]))
        remaining[selected] = False
    return dict(groups=groups, unassigned=[ids[i] for i in np.flatnonzero(remaining)], failures=len(ids))


def partition(ids, placement):
    groups = {}
    for name, cluster in zip(ids, placement, strict=True):
        groups.setdefault(int(cluster), []).append(name)
    return dict(groups=[dict(predicate=f'prototype_{key}', assigned=sorted(members))
                        for key, members in sorted(groups.items())], unassigned=[], failures=len(ids))


def partition_metrics(result, references):
    """B-cubed, pair scores and ARI on exclusively labelled failures only.

    Mixed/unknown references are counted and excluded, never forced into classes.
    Unassigned points are singleton partitions for ARI/pairs, and contribute zero
    to B-cubed precision and recall. Coverage is reported independently.
    """
    labels = {i: next(iter(v)) for i, v in references.items() if len(v) == 1}
    placement = {}
    for n, group in enumerate(result['groups']):
        for i in group['assigned']:
            if i not in references or i in placement:
                raise ValueError('Unknown or repeated assignment')
            placement[i] = ('group', n)
    unassigned = set(result.get('unassigned', []))
    if set(placement) & unassigned or set(placement) | unassigned != set(references):
        raise ValueError('Incomplete partition')
    for i in unassigned:
        placement[i] = ('unassigned', i)
    cells = Counter((placement[i], label) for i, label in labels.items())
    clusters = Counter(placement[i] for i in labels)
    families = Counter(labels.values())
    n = len(labels)
    if not n:
        return dict(assessed=0, excluded=len(references), bcubed=None, pairwise=None, ari=None)
    precision = sum(v*v/clusters[c] for (c,l),v in cells.items() if c[0] != 'unassigned')/n
    recall = sum(v*v/families[l] for (c,l),v in cells.items() if c[0] != 'unassigned')/n
    def f1(p, r):
        return 2*p*r/(p+r) if p+r else 0
    choose = lambda x: x*(x-1)//2
    tp = sum(choose(v) for v in cells.values())
    predicted = sum(choose(v) for v in clusters.values())
    positive = sum(choose(v) for v in families.values())
    pair_p, pair_r = (tp/predicted if predicted else 0), (tp/positive if positive else 0)
    total = choose(n)
    expected = predicted*positive/total if total else 0
    denominator = (predicted+positive)/2-expected
    ari = (tp-expected)/denominator if denominator else 1.0
    return dict(assessed=n, excluded=len(references)-n,
        excluded_multilabel=sum(len(v)>1 for v in references.values()),
        excluded_unknown=sum(not v for v in references.values()),
        assigned_coverage=sum(i not in unassigned for i in labels)/n,
        bcubed=dict(precision=precision, recall=recall, f1=f1(precision,recall)),
        pairwise=dict(precision=pair_p, recall=pair_r, f1=f1(pair_p,pair_r),
                      same_family_same_group=tp, different_family_same_group=predicted-tp,
                      same_family_different_group=positive-tp), ari=ari)
