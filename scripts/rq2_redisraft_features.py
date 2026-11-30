"""Build a pooled, label-free feature table from immutable RedisRaft archives."""
import argparse
import collections
import hashlib
import json
import platform
import tarfile
import time
from pathlib import Path

from src.analysis.redisraft_grammar import SchedulerGrammar


def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--audit', type=Path, default=Path('redisraft/results/audit-v2'))
    parser.add_argument('--archives', type=Path, default=Path('redisraft'))
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--max-comparisons', type=int, choices=(1, 2), default=1,
                        help='Maximum same-pair field comparisons (default: historical one-comparison grammar)')
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    grammar = SchedulerGrammar(args.max_comparisons)
    names = grammar.names
    index = {name: i for i, name in enumerate(names)}
    metadata = dict(version=f'rq2-scheduler-conjunctions-{args.max_comparisons}-v1',
                    max_comparisons=args.max_comparisons, python=platform.python_version(),
                    grammar=names, sources={}, campaigns={}, started=time.time())
    for path in (Path(__file__), Path('scripts/redisraft_pilot.py'),
                 Path('src/analysis/redisraft_grammar.py'), Path('src/analysis/cache.py'),
                 Path('src/protocols/redisraft.py'), Path('src/protocols/redisraft_evidence.py')):
        metadata['sources'][str(path)] = sha(path)
    (args.out/'metadata.json').write_text(json.dumps(metadata, indent=2))
    with (args.out/'manifest.jsonl').open('w') as manifest, (args.out/'features.jsonl').open('w') as features:
        for run in (0, 1, 2, 5):
            campaign = f'run_{run}'
            source = args.audit/f'{campaign}_episodes.jsonl'
            rows = [json.loads(line) for line in source.open(encoding='utf-8')]
            archive = args.archives/f'{campaign}.tar.gz'
            actual = sha(archive)
            if len(rows) != 25000 or any(r['archive_sha256'] != actual for r in rows):
                raise ValueError('Archive identity or row count mismatch')
            eligible = {}
            for row in rows:
                row['id'] = f"{campaign}/{row['iteration']:05d}"
                row['rq2_version'] = 'rq2-reference-unresolved-v1'
                row['root_causes'] = []
                row['reference_status'] = 'unresolved' if row['reports'] else 'no_observed_target_failure'
                row['reference_status'] = row['reference_status'] if row['primary_eligible'] else 'excluded'
                if row['primary_eligible']:
                    eligible[row['available']['trace.json']['member']] = row
            schema = collections.Counter()
            feature_errors = []
            done = set()
            start = time.time()
            with tarfile.open(archive, 'r|gz') as tar:
                for member in tar:
                    if member.name not in eligible:
                        continue
                    if member.name in done:
                        raise ValueError('Duplicate trace member')
                    row = eligible[member.name]
                    data = tar.extractfile(member).read()
                    if hashlib.sha256(data).hexdigest() != row['available']['trace.json']['sha256']:
                        raise ValueError('Derived trace digest mismatch')
                    events = json.loads(data)['event_trace']['Events']
                    for event in events:
                        params = event.get('Params') or {}
                        schema[event['Name']+'/'+str(params.get('type', ''))] += 1
                    try:
                        truth, observed = grammar.evaluate(events)
                    except (ValueError, TypeError, KeyError) as error:
                        row['primary_eligible'] = False
                        row['reference_status'] = 'excluded'
                        row['exclusions'].append('invalid_scheduler_observation')
                        row['feature_error'] = str(error)
                        feature_errors.append(dict(id=row['id'], error=str(error)))
                        done.add(member.name)
                        continue
                    features.write(json.dumps(dict(id=row['id'], successful=row['outcome']=='no_observed_target_failure',
                        true=sorted(index[x] for x in truth), observed=sorted(index[x] for x in observed),
                        event_count=row['event_count'], message_count=row['message_count']))+'\n')
                    done.add(member.name)
                    if len(done) % 5000 == 0:
                        print(campaign, len(done), 'features', round(time.time()-start, 1), 'seconds', flush=True)
            if done != set(eligible):
                raise ValueError('Missing eligible traces')
            for row in rows:
                manifest.write(json.dumps(row)+'\n')
            metadata['campaigns'][campaign] = dict(archive_sha256=actual, audit_sha256=sha(source),
                eligible=sum(r['primary_eligible'] for r in rows), event_schema=dict(schema), feature_errors=feature_errors)
            (args.out/'metadata.json').write_text(json.dumps(metadata, indent=2))
            print(campaign, 'complete', len(done), flush=True)
    metadata['completed'] = time.time()
    (args.out/'metadata.json').write_text(json.dumps(metadata, indent=2))


if __name__ == '__main__':
    main()
