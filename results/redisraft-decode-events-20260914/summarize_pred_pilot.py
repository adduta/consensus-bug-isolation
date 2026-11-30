"""Write a compact, immutable summary from the verified matched PRED comparison."""
import argparse
import csv
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', type=Path, required=True)
    args = parser.parse_args()
    base = args.base.resolve()
    read = lambda p: json.loads(p.read_text(encoding='utf-8'))
    comparison = read(base/'analysis/comparison.json')
    verification = read(base/'analysis/verification.json')
    collection = read(base.parent/'final-results.json')
    assert verification['status'] == 'passed'
    with (base/'analysis/selected-scores.csv').open(newline='', encoding='utf-8') as stream:
        scores = list(csv.DictReader(stream))
    selected_examples = [r for r in scores if r['variant'] == 'pred-site-observed' and r['axis'] == 'diagnosis'
        and r['scope'] in ('assigned_group','standalone_all_runs')
        and ((r['rank'] == '1' and r['label'] == 'redisraft_requestvote_last_log_entry_decode_failure')
             or (r['rank'] == '2' and r['label'] == 'redisraft_post_restore_empty_log_index_failure'))]
    for row in selected_examples:
        for key in ('TP','FP','FN','TN','support','unknown','unknown_selected','rank'):
            row[key] = int(row[key])
        for key in ('importance','precision','recall','f1','f0_5','precision_lower_bound'):
            row[key] = float(row[key]) if row[key] else None
    summary = dict(status='complete',created_at=datetime.now(timezone.utc).isoformat(),
        cohort=dict(retained=1252,successful=1125,failures=127,additional_pred_exclusions=0,
                    original_collection_exclusions=collection['excluded'],
                    original_excluded_failure_markers=collection['excluded_with_failure_markers'],
                    partition_failures=83,excluded_from_partition=collection['excluded_from_partition']),
        methods={name:dict(groups=m['summary']['groups'],unassigned=len(m['summary']['unassigned']),
                          **m['bcubed'],fragmentation=m['fragmentation_rate'],selected=m['selected'])
                 for name,m in comparison.items()},
        diagnostic_examples=selected_examples,
        conclusions=[
            'No overall dominance: site-observed PRED has higher precision and F0.5 than extended ISOLATION; extended ISOLATION has higher recall and F1, with less fragmentation.',
            'PRED-current groups 126 failures through an INFO callback and has poor diagnosis discrimination.',
            'Site-observed PRED identifies a concrete payload-read/CRLF failure condition; it does not establish why decoding fails, and its occurrence timestamps are unavailable.',
            'Original restoration ISOLATION isolates all 20 recorded empty-log diagnoses without other retained matches. The PRED rank-2 assigned group contains 18 of these plus 11 other failures and describes a test-network polling loop exit.',
            'The extended ISOLATION top predicate is already known to match after a local decoder failure in 103 of 105 assigned cases; improved partition scores do not establish upstream causality.'],
        limitations=[
            'One 20-minute cohort, no independent repeated campaign or held-out evaluation of newly selected predicates.',
            'Partition metrics cover only 83 complete single-primary diagnoses; all 127 failures remain in selection.',
            'Diagnoses describe manifestations and caller paths, not independently validated upstream defect identities.',
            'PRED-current and PRED-site-observed use different explicit observation policies. Both reuse the same source-site occurrences and unchanged ranking; labels never select predicates.',
            'PRED is untimestamped and emitted once per site/outcome per process; concatenated log position cannot prove temporal precedence.',
            'Zero fragmentation can result from merging distinct diagnoses; it is not evidence of correct clustering.'],
        artifacts={name:str(base/'analysis'/name) for name in ('comparison.json','selected-scores.csv','verification.json','selected-raw-witnesses.json')},
        summary_script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    with (base/'final-results.json').open('x', encoding='utf-8') as stream:
        json.dump(summary, stream, indent=2)
        stream.write('\n')
    print(json.dumps({k:{f:v[f] for f in ('precision','recall','f1','f0_5','fragmentation','groups')} for k,v in summary['methods'].items()},indent=2))


if __name__ == '__main__':
    main()
