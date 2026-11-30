"""Evaluation-only views of audited labels; never modifies labeling rules."""
from collections import Counter
import json

from ..protocols.redisraft_labels import BUG_IDS, RedisRaftLabels


def reference_view(rows, kind, catalog=None):
    """Preserve multiple positives; use complete single-family cases for partitions.

    Root-cause primary evaluation follows the labeler's role/confidence fields.
    Secondary crash-report consequences are recorded separately, not promoted
    to triggering failures. Unresolved findings are not positive bug identities.
    """
    if kind not in ('paper', 'root-causes'):
        raise ValueError('Unknown evaluation reference')
    if kind == 'root-causes' and not catalog:
        raise ValueError('Root-cause evaluation requires the audited catalog')
    families = set(BUG_IDS) if kind == 'paper' else set(catalog)
    positives, known, complete, signatures = {}, {}, {}, {}
    reasons, reviews, secondary_counts = Counter(), Counter(), Counter()
    for name, row in sorted(rows.items()):
        successful = RedisRaftLabels.successful(row)
        if kind == 'paper':
            positive = RedisRaftLabels.positives(row)
            complete_row = row['classification'] in ('paper_matched', 'no_recorded_failure')
            known[name] = RedisRaftLabels.known(row)
        else:
            findings = row.get('root_cause_findings')
            if not isinstance(findings, list) or 'root_cause_labels' not in row:
                raise ValueError(f'Missing v2.2 root-cause findings: {name}')
            labels = [finding['label'] for finding in findings]
            if len(labels) != len(set(labels)) or set(labels) != set(row['root_cause_labels']):
                raise ValueError(f'Root-cause finding/label mismatch: {name}')
            if set(labels) - families:
                raise ValueError(f'Root cause missing from catalog: {name}')
            if successful != (not row['failure_detected']) or successful != (not findings):
                raise ValueError(f'Binary outcome/root-cause mismatch: {name}')
            if any(f['role'] not in ('primary', 'secondary') or
                   f['confidence'] not in ('confirmed', 'supported', 'unresolved') for f in findings):
                raise ValueError(f'Unknown root-cause role/confidence: {name}')
            positive = {f['label'] for f in findings if f['role'] == 'primary'
                        and f['confidence'] in ('confirmed', 'supported')}
            complete_row = row['review_status'] in ('confirmed', 'supported', 'not_applicable')
            has_unresolved = any(f['confidence'] == 'unresolved' for f in findings)
            if complete_row and has_unresolved:
                raise ValueError(f'Complete review contains unresolved findings: {name}')
            known[name] = families if complete_row else positive
            if not successful:
                reviews[row['review_status']] += 1
                secondary_counts.update(f['label'] for f in findings if f['role'] == 'secondary')
        positives[name] = positive
        if successful:
            continue
        if complete_row and len(positive) == 1:
            complete[name] = next(iter(positive))
        else:
            reasons['incomplete_review' if not complete_row else
                    'multiple_primary_families' if len(positive)>1 else 'no_resolved_primary'] += 1
        if complete_row and positive:
            # Exact co-occurrence sets are a sensitivity partition, not bug families.
            signatures[name] = json.dumps(sorted(positive), separators=(',', ':'))
    return dict(families=sorted(families), positives=positives, known=known,
                complete=complete, signatures=signatures, excluded_primary=dict(reasons),
                review_statuses=dict(reviews), secondary_finding_support=dict(secondary_counts))


def score_reference_groups(groups, view):
    """Per-family confusion counts, with partial positives and unknown negatives."""
    scored = []
    for number, members in enumerate(groups, 1):
        families = {}
        for family in view['families']:
            counts = Counter()
            for name, positives in view['positives'].items():
                if family not in view['known'][name]:
                    counts['unknown'] += 1
                    counts['unknown_in_group'] += name in members
                    continue
                actual, predicted = family in positives, name in members
                counts[('T' if actual == predicted else 'F') + ('P' if predicted else 'N')] += 1
            tp, fp, fn = counts['TP'], counts['FP'], counts['FN']
            families[family] = {
                **{key: counts[key] for key in ('TP','FP','TN','FN','unknown','unknown_in_group')},
                'support': tp+fn,
                'precision': tp/(tp+fp) if tp+fp else None,
                'recall': tp/(tp+fn) if tp+fn else None,
                'f1': 2*tp/(2*tp+fp+fn) if tp+fn else None,
                'f0_5': 1.25*tp/(1.25*tp+fp+.25*fn) if tp+fn else None,
            }
        scored.append(dict(group=number, size=len(members), per_family=families))
    return scored
