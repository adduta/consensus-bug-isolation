"""Apply the unchanged RedisRaft labeller to an extracted, possibly filtered run."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import platform
import re
import sys
import zlib

import label_redisraft as labeller


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', required=True, type=Path, help='Directory containing 0/ and tlc_traces/')
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--expected-count', required=True, type=int)
    parser.add_argument('--run-id', required=True, type=int, help='Namespace within this output, not an older campaign ID')
    parser.add_argument('--iterations-file', type=Path, help='JSON list of retained iteration IDs from a collection audit')
    args = parser.parse_args()
    source = args.input.resolve()
    statuses = sorted((source / '0').glob('tlc_*.status.json'))
    retained = None
    if args.iterations_file:
        retained = json.loads(args.iterations_file.read_bytes())
        if not isinstance(retained, list) or any(type(i) is not int or i < 0 for i in retained) or len(set(retained)) != len(retained):
            raise ValueError('Expected unique nonnegative integer iteration IDs')
        retained = set(retained)
        statuses = [p for p in statuses if int(re.fullmatch(r'tlc_(\d+)\.status\.json', p.name)[1]) in retained]
    if len(statuses) != args.expected_count:
        raise ValueError(f'Expected {args.expected_count} statuses, found {len(statuses)}')
    ids = {int(re.fullmatch(r'tlc_(\d+)\.status\.json', p.name)[1]) for p in statuses}
    if len(ids) != len(statuses):
        raise ValueError('Duplicate scenario IDs')
    if retained is not None and ids != retained:
        raise ValueError('Selected iterations missing status files')
    for pattern, directory, regex in (
        ('tlc_*.log', source / '0', r'tlc_(\d+)\.log'),
        ('tlc_*.messages.json', source / '0', r'tlc_(\d+)\.messages\.json'),
        ('tlc_*.json', source / 'tlc_traces', r'tlc_(\d+)\.json'),
    ):
        actual = {int(re.fullmatch(regex, p.name)[1]) for p in directory.glob(pattern)}
        if retained is not None:
            actual &= retained
        if actual != ids:
            raise ValueError(f'Artifact inventory differs for {pattern}: missing={sorted(ids-actual)}, extra={sorted(actual-ids)}')
    args.out.mkdir(parents=True, exist_ok=False)
    metadata = dict(started_at=datetime.now(timezone.utc).isoformat(), command=sys.argv,
                    python=platform.python_version(), input=str(source), run_id=args.run_id,
                    run_id_scope='Local to this campaign output; not historical run_0',
                    expected_count=args.expected_count,
                    wrapper_sha256=labeller.sha(Path(__file__).read_bytes()),
                    labeller_sha256=labeller.sha(Path(labeller.__file__).read_bytes()),
                    status='running', classification_rules_changed=False)
    if args.iterations_file:
        metadata.update(iterations_file=str(args.iterations_file.resolve()),
                        iterations_sha256=labeller.sha(args.iterations_file.read_bytes()))
    meta_path = args.out / 'metadata.json'
    meta_path.write_text(json.dumps(metadata, indent=2), encoding='utf-8')
    rows = {}
    try:
        for index, iteration in enumerate(sorted(ids), 1):
            row = dict(run=args.run_id, iteration=iteration, files={}, reports=[])
            for kind, path in (
                ('log', source / '0' / f'tlc_{iteration}.log'),
                ('status.json', source / '0' / f'tlc_{iteration}.status.json'),
                ('messages.json', source / '0' / f'tlc_{iteration}.messages.json'),
                ('model_trace', source / 'tlc_traces' / f'tlc_{iteration}.json'),
            ):
                data = path.read_bytes()
                row['files'][kind] = dict(member=path.relative_to(source).as_posix(),
                                          sha256=labeller.sha(data), bytes=len(data))
                if kind == 'log':
                    text = data.decode('utf-8', errors='replace')
                    row['decode_errors'] = '\ufffd' in text
                    row['bug_report_marker'] = 'REDIS BUG REPORT' in text
                    row['failure_marker'] = bool(labeller.FAIL.search(text))
                    if row['failure_marker']:
                        row['reports'] = [labeller.analyze_report(r) for r in labeller.parse_log(text)]
                    row['sigint_notices'] = len(re.findall(r'Received SIGINT scheduling shutdown', text))
                elif kind == 'status.json':
                    status = json.loads(data)
                    if status['iter'] != iteration or status['benchmark'] != 'tlc':
                        raise ValueError(f'Identity mismatch: {path}')
                    row['status'] = {k: v for k, v in status.items() if k != 'choices'}
                    row['scheduled_crashes'] = [c for c in status.get('choices', []) if c['Type'] == 'Crash']
                elif kind == 'messages.json' and row['reports']:
                    row['compressed_messages'] = zlib.compress(data, 1)
            rows[args.run_id, iteration] = row
            if index % 1000 == 0:
                print(f'Scanned {index}/{len(ids)}', flush=True)
        incomplete = labeller.write_results(rows, [dict(run=args.run_id, directory=str(source),
            scenario_count=len(ids), scenario_ids=sorted(ids))], args.out)
        metadata.update(status='completed', attribution_incomplete=incomplete,
                        completed_at=datetime.now(timezone.utc).isoformat())
    except Exception as exc:
        metadata.update(status='failed', error=repr(exc))
        raise
    finally:
        meta_path.write_text(json.dumps(metadata, indent=2), encoding='utf-8')


if __name__ == '__main__':
    main()
