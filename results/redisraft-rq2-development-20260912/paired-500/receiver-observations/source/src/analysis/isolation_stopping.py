"""Label-free, deterministic gates for the original residual-vs-success ranking.

Resamples are 80% subsamples of remaining failures with successful observations
held fixed. Stability is selection frequency up to scenario-set equivalence,
not a confidence interval or a claim of independent replication.
"""
from collections import Counter
from dataclasses import asdict, dataclass
import math
import random

from .fault_localization import Aggregation


@dataclass(frozen=True)
class StoppingConfig:
    min_support: int = 20
    min_increase: float = 0.02
    min_importance: float = 0.05
    min_precision: float = 0.1
    resamples: int = 20
    sample_fraction: float = 0.8
    min_stability: float = 0.6
    equivalence_jaccard: float = 0.95
    min_residual: int = 20
    max_groups: int = 50
    seed: int = 20260912

    def __post_init__(self):
        for name in ('min_support', 'resamples', 'min_residual', 'max_groups'):
            if type(getattr(self, name)) is not int or getattr(self, name) < 1:
                raise ValueError(f'{name} must be a positive integer')
        if self.min_support < 2:
            raise ValueError('min_support must be at least two')
        if type(self.seed) is not int:
            raise ValueError('seed must be an integer')
        for name in ('min_increase', 'min_importance', 'min_precision',
                     'sample_fraction', 'min_stability', 'equivalence_jaccard'):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 < value <= 1:
                raise ValueError(f'{name} must be in (0, 1]')


def jaccard(left, right):
    return len(left & right) / len(left | right) if left or right else 1.0


def restrict(agg, failures):
    result = Aggregation()
    result.failure_true = agg.failure_true & failures
    result.failure_false = agg.failure_false & failures
    result.successful_true_count = agg.successful_true_count
    result.successful_false_count = agg.successful_false_count
    return result


def rejection(agg, total, config, support=None):
    if len(agg.failure_true) < (config.min_support if support is None else support):
        return 'support'
    if agg.increase() < config.min_increase:
        return 'increase'
    if agg.failure() < config.min_precision:
        return 'precision'
    if agg.importance(total) < config.min_importance:
        return 'importance'
    return None


def isolate_supported(reports, aggregations, config):
    """Return disjoint groups and a full stopping audit without mutating inputs.

    Near-equivalent predicates are explanatory aliases of the representative;
    their extra scenarios are NEVER unioned into its assigned group. A candidate
    that fails stability is skipped so a stable lower-ranked one can still win.
    """
    remaining = {r.name for r in reports if not r.successful}
    rng = random.Random(config.seed)
    groups, steps, used = [], [], set()
    initial = len(remaining)
    reason = 'no_eligible_predicate'
    while len(groups) < config.max_groups:
        if len(remaining) < config.min_residual:
            reason = 'small_residual'
            break
        candidates, rejected = {}, Counter()
        for name in sorted(aggregations):
            if name in used:
                continue
            agg = restrict(aggregations[name], remaining)
            why = rejection(agg, len(remaining), config)
            if why:
                rejected[why] += 1
            else:
                candidates[name] = agg
        ranked = sorted(candidates, key=lambda p: (-candidates[p].importance(len(remaining)), p))
        if not ranked:
            steps.append(dict(remaining=len(remaining), rejected=dict(rejected)))
            break
        # One coherent failure subsample for all predicates preserves correlation.
        winners = []
        size = max(2, math.floor(config.sample_fraction * len(remaining)))
        size = min(size, len(remaining))
        for _ in range(config.resamples):
            sample = set(rng.sample(sorted(remaining), size))
            sampled = {p: restrict(a, sample) for p, a in candidates.items()}
            eligible = [p for p, a in sampled.items() if rejection(
                a, size, config, max(2, math.ceil(config.min_support * config.sample_fraction))) is None]
            winner = min(eligible, key=lambda p: (-sampled[p].importance(size), p)) if eligible else None
            winners.append(winner)
        chosen, stability = None, 0.0
        for name in ranked:
            stability = sum(w is not None and jaccard(candidates[w].failure_true,
                            candidates[name].failure_true) >= config.equivalence_jaccard
                            for w in winners) / config.resamples
            if stability >= config.min_stability:
                chosen = name
                break
            rejected['stability'] += 1
        if chosen is None:
            reason = 'unstable_candidates'
            steps.append(dict(remaining=len(remaining), rejected=dict(rejected)))
            break
        agg = candidates[chosen]
        aliases = [p for p in ranked if p != chosen and jaccard(
            candidates[p].failure_true, agg.failure_true) >= config.equivalence_jaccard]
        steps.append(dict(group=len(groups)+1, predicate=chosen, aliases=aliases,
                          support=len(agg.failure_true), remaining=len(remaining),
                          precision=agg.failure(), increase=agg.increase(),
                          importance=agg.importance(len(remaining)), stability=stability,
                          resample_winners=winners, rejected=dict(rejected)))
        groups.append(set(agg.failure_true))
        remaining -= agg.failure_true
        used.add(chosen)
    else:
        reason = 'max_groups'
    return groups, dict(config=asdict(config), initial_failures=initial,
                        stop_reason=reason, unassigned=sorted(remaining), steps=steps)
