"""Generate causal, multi-label Bug 1--13 gold records from every raw scenario.

python -m scripts.label_redisraft_bugs --out results/redisraft-gold-v2
"""
import argparse
import collections
import csv
import gzip
import hashlib
import json
import platform
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

from src.protocols.redisraft_bugs import BUG_IDS, DEFINITIONS, VERSION, classify_scenario
from src.protocols.redisraft_evidence import derive_outcome
from src.protocols.redisraft_scenario import load_scenario


def read_iteration(dataset, run, iteration):
    log_path = dataset/run/'0'/f'tlc_{iteration}.log'
    paths = {name:log_path.with_suffix('.'+suffix) for name,suffix in (
        ('log','log'), ('messages','messages.json'), ('status','status.json'),
        ('client_history','client_history.json'), ('implementation_observations','implementation_observations.json'))}
    paths['trace'] = dataset/run/'tlc_traces'/f'tlc_{iteration}.json'
    ev, data = load_scenario(paths)
    return iteration, log_path, ev, data


def read_iterations(dataset, run, iterations, workers):
    # Bounded batches keep memory independent of corpus size; map preserves order.
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for start in range(0, len(iterations), workers*4):
            yield from pool.map(lambda i:read_iteration(dataset, run, i), iterations[start:start+workers*4])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--audit', type=Path, default=Path('redisraft/results/audit-v2'))
    parser.add_argument('--dataset', type=Path, default=Path('redisraft/runs_2_5'))
    parser.add_argument('--runs', nargs='+', default=['run_2', 'run_5'])
    parser.add_argument('--limit', type=int, help='Smoke test: first N scenarios per run')
    parser.add_argument('--workers', type=int, default=8, help='Bounded input readers')
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    if args.workers < 1:
        parser.error('--workers must be positive')
    args.out.mkdir(parents=True, exist_ok=False)
    sources = [Path(__file__), *[Path('src/protocols')/name for name in ('redisraft_bugs.py','redisraft_scenario.py','redisraft_evidence.py')]]
    source_hashes = {str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    summary = {}
    with (args.out/'labels.jsonl').open('w', encoding='utf-8') as records, gzip.open(args.out/'evidence.jsonl.gz', 'wt', encoding='utf-8', compresslevel=1) as evidence_file, (args.out/'labels.csv').open('w', newline='', encoding='utf-8') as table:
        writer = csv.DictWriter(table, fieldnames=['scenario', 'bug_ids', 'reference_status', 'failure_kind', 'outcome', 'log_path'])
        writer.writeheader()
        for run in args.runs:
            audit_path = args.audit/(run+'_episodes.jsonl')
            audits = {}
            if audit_path.exists():
                with audit_path.open(encoding='utf-8') as source:
                    audits = {int(r['iteration']):r for line in source if (r := json.loads(line))}
            logs = {int(p.stem.split('_')[1]):p for p in (args.dataset/run/'0').glob('tlc_*.log')}
            iterations = sorted(set(logs) | set(audits))
            if args.limit is not None:
                iterations = iterations[:args.limit]
            counts, statuses, kinds = collections.Counter(), collections.Counter(), collections.Counter()
            missing = collections.Counter()
            checks = report_scenarios = reports = flag_true = history_available = correlations = 0
            for n, (iteration, log_path, ev, data) in enumerate(read_iterations(args.dataset, run, iterations, args.workers), 1):
                old = audits.get(iteration, {})
                expected = old.get('available', {}).get('log', {}).get('sha256')
                if expected and data.get('log') is not None:
                    if expected != ev['log_sha256']:
                        raise ValueError('Raw log changed: '+str(log_path))
                    checks += 1
                primary = [r for r in ev['reports'] if r['primary']]
                outcome = derive_outcome(ev['status'], primary, bool(data.get('log')), ev['errors'])
                gold = classify_scenario(ev, outcome['outcome'], data.get('client_history'), data.get('implementation_observations'))
                if gold['bug_ids'] and outcome['outcome'] != 'observed_target_crash':
                    outcome['outcome'] = 'observed_target_failure'
                identity = f'{run}/{iteration}'
                # Full structured evidence is separate and streamed; labels retain all decision witnesses.
                evidence_file.write(json.dumps(dict(id=identity, **ev), separators=(',', ':'))+'\n')
                result = dict(id=identity, campaign=run, run=int(run.split('_')[1]), iteration=iteration,
                              outcome=outcome['outcome'], original_outcome=old.get('outcome'),
                              reports=ev['reports'], diagnostic_families=outcome['families'],
                              primary_eligible=old.get('primary_eligible'), available=ev['inputs'],
                              evidence_record=identity, **gold)
                records.write(json.dumps(result, separators=(',', ':'))+'\n')
                writer.writerow(dict(scenario=identity, bug_ids=json.dumps(gold['bug_ids']),
                    reference_status=gold['bug_reference']['status'], failure_kind=gold['failure_kind'],
                    outcome=outcome['outcome'], log_path=str(log_path)))
                counts.update(gold['bug_reference']['bug_ids']); statuses[gold['bug_reference']['status']] += 1
                kinds[gold['failure_kind']] += 1
                report_scenarios += bool(ev['reports']); reports += len(ev['reports'])
                flag_true += bool(ev['status'].get('redis_bug')); history_available += 'client_history' in data
                correlations += len(ev['message_correlations'])
                missing.update(k for k,v in ev['inputs'].items() if not v['available'])
                if n % 1000 == 0:
                    print(f'{run}: {n}/{len(iterations)} scanned; labels={dict(counts)}', flush=True)
            summary[run] = dict(scenarios=len(iterations), labels={b:counts[b] for b in BUG_IDS},
                statuses=dict(statuses), failure_kinds=dict(kinds), raw_log_hash_checks=checks,
                report_scenarios=report_scenarios, reports=reports, redis_bug_true=flag_true,
                client_history_available=history_available, correlated_receiver_events=correlations,
                missing_inputs=dict(missing))
            print(run, json.dumps(summary[run]), flush=True)
    metadata = dict(version=VERSION, definitions=DEFINITIONS, python=platform.python_version(),
        completed=datetime.now(timezone.utc).isoformat(), summary=summary,
        configuration=dict(dataset=str(args.dataset.resolve()), runs=args.runs, limit=args.limit, workers=args.workers),
        source_hashes=source_hashes,
        policy='All logs scanned. Multi-label causal evidence. Known partial positives retained; unknown failures excluded from per-ID negatives. No isolation predicates used.')
    (args.out/'summary.json').write_text(json.dumps(metadata, indent=2), encoding='utf-8')


if __name__ == '__main__':
    main()
