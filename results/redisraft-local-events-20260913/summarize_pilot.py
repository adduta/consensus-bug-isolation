"""Regenerate the compact pilot result from verified, immutable analysis inputs."""
import argparse
import hashlib
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    base = args.pilot
    processed = base / 'processed'
    analysis = processed / 'analysis-verified'
    validation = json.loads((processed / 'validation.json').read_text())
    metrics = json.loads((analysis / 'comparison.json').read_text())
    verification = json.loads((analysis / 'verification.json').read_text())
    assert verification['status'] == 'passed'
    excluded = [row for row in validation['ledger'] if not row['retained']]
    categories = {'missing_artifacts': 0, 'logger_error': 0}
    for row in excluded:
        if any(reason.startswith('missing_') for reason in row['reasons']):
            categories['missing_artifacts'] += 1
        else:
            assert row['reasons'] == ['ValueError:Local/receipt logger error marker']
            categories['logger_error'] += 1
    assert sum(categories.values()) == validation['excluded']
    rows = {}
    for name in ['network', 'restoration', 'application', 'restoration-application']:
        result = metrics[name]
        rows[name] = dict(groups=result['summary']['groups'],
            candidates=result['summary']['predicate_count'],
            partition_failures=result['n'], **result['bcubed'],
            fragmentation=result['fragmentation_rate'],
            top_predicate=result['selected'][0])
    files = [processed / 'validation.json', processed / 'labels/scenarios.jsonl',
        *[analysis / name for name in ['comparison.json', 'selected-scores.csv',
          'verification.json', 'independent-partition-check.json',
          'restoration-predicate-witnesses.json', 'analysis-source.py']]]
    report = dict(status='analysis_complete_collection_stopped_by_user',
        attempts=validation['requested'], retained=validation['retained'],
        failures=metrics['network']['summary']['failed'], excluded=len(excluded),
        exclusions=categories,
        excluded_with_failure_marker=sum(bool(row['raw_evidence'].get('log_failure_marker'))
                                         for row in excluded),
        views=rows, verification=verification,
        limitations=['One exploratory campaign; no held-out validation.',
            'Partition metrics use 27 complete single-primary diagnoses, excluding 12 failures.',
            'Recording exclusions may bias the retained cohort.',
            'The empty-log restoration diagnosis has only three examples.',
            'LogApply exit does not establish successful application.',
            'No explicit random seed was available/recorded for this run.'],
        sha256={str(path.relative_to(base)): hashlib.sha256(path.read_bytes()).hexdigest()
                for path in files})
    with args.out.open('x', encoding='utf-8') as stream:
        json.dump(report, stream, indent=2)
        stream.write('\n')
    print(json.dumps({key: report[key] for key in ['status', 'attempts', 'retained',
        'failures', 'excluded', 'exclusions', 'excluded_with_failure_marker']}, indent=2))


if __name__ == '__main__':
    main()
