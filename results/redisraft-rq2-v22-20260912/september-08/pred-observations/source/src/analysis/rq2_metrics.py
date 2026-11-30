"""Partition metrics on complete, single-family failures; no learning from labels."""
from collections import Counter


def maximum_matching(weights):
    """Exact maximum-weight one-to-one assignment, rectangular Hungarian algorithm.

    Returns (row, column) pairs with positive weight only. Dummy zero columns
    allow unmatched groups. Input order determines ties reproducibly.
    """
    n = len(weights)
    if not n:
        return []
    width = len(weights[0])
    if any(len(row) != width for row in weights):
        raise ValueError('Ragged matching matrix')
    if not width:
        return []
    if any(type(w) is not int or w < 0 for row in weights for w in row):
        raise ValueError('Matching weights must be nonnegative integer overlaps')
    m = max(n, width)
    costs = [[-w for w in row] + [0]*(m-width) for row in weights]
    u, v, p, way = [0]*(n+1), [0]*(m+1), [0]*(m+1), [0]*(m+1)
    for i in range(1, n+1):
        p[0], j0 = i, 0
        minimum, used = [float('inf')]*(m+1), [False]*(m+1)
        while True:
            used[j0] = True
            i0, delta, j1 = p[j0], float('inf'), 0
            for j in range(1, m+1):
                if used[j]:
                    continue
                current = costs[i0-1][j-1] - u[i0] - v[j]
                if current < minimum[j]:
                    minimum[j], way[j] = current, j0
                if minimum[j] < delta:
                    delta, j1 = minimum[j], j
            for j in range(m+1):
                if used[j]:
                    u[p[j]] += delta
                    v[j] -= delta
                else:
                    minimum[j] -= delta
            j0 = j1
            if not p[j0]:
                break
        while True:
            j1 = way[j0]
            p[j0], j0 = p[j1], j1
            if not j0:
                break
    return sorted((p[j]-1, j-1) for j in range(1, width+1)
                  if p[j] and weights[p[j]-1][j-1] > 0)


def ratio(numerator, denominator):
    return numerator / denominator if denominator else None


def fscore(precision, recall, beta=1):
    if precision is None or recall is None:
        return None
    return (1+beta*beta)*precision*recall/(beta*beta*precision+recall) if precision+recall else 0.0


def partition_metrics(groups, labels):
    """Labels maps scenario to ONE complete bug family.

    B-cubed includes unassigned failures as distinct singleton clusters (standard
    partition convention); assignment coverage and matching penalize abstention
    separately. Unknown/multiple labels must be filtered by the caller.
    """
    labels = dict(sorted(labels.items()))
    assigned = {}
    for i, group in enumerate(groups):
        for name in group:
            if name in assigned:
                raise ValueError(f'Overlapping output groups: {name}')
            assigned[name] = i
    families = sorted(set(labels.values()))
    clusters = {name: ('group', assigned[name]) if name in assigned else ('unassigned', name) for name in labels}
    sizes, supports, cells = Counter(clusters.values()), Counter(labels.values()), Counter()
    for name, family in labels.items():
        cells[clusters[name], family] += 1
    n = len(labels)
    precision = sum(cells[clusters[x], labels[x]] / sizes[clusters[x]] for x in labels)/n if n else None
    recall = sum(cells[clusters[x], labels[x]] / supports[labels[x]] for x in labels)/n if n else None
    weights = [[cells[('group', i), family] for family in families] for i in range(len(groups))]
    matching = maximum_matching(weights)
    choose2 = lambda x: x*(x-1)//2
    same_truth_pairs = sum(choose2(v) for v in supports.values())
    same_cluster_pairs = sum(choose2(v) for v in sizes.values())
    same_both_pairs = sum(choose2(v) for v in cells.values())
    cross_truth_pairs = choose2(n)-same_truth_pairs
    return dict(n=n, bcubed=dict(precision=precision, recall=recall, f1=fscore(precision, recall)),
                matching=[dict(group=i+1, family=families[j], overlap=weights[i][j]) for i,j in matching],
                matched_fraction=ratio(sum(weights[i][j] for i,j in matching), n),
                merge_rate=ratio(same_cluster_pairs-same_both_pairs, cross_truth_pairs),
                merged_pair_fraction=ratio(same_cluster_pairs-same_both_pairs, same_cluster_pairs),
                fragmentation_rate=ratio(same_truth_pairs-same_both_pairs, same_truth_pairs),
                fragmentation={family: dict(support=supports[family],
                    assigned_groups=sum(weights[i][j] > 0 for i in range(len(groups))),
                    unassigned=sum(x not in assigned for x in labels if labels[x] == family))
                    for j,family in enumerate(families)},
                unassigned=sum(x not in assigned for x in labels))
