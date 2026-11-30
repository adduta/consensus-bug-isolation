#!/usr/bin/env python3
"""Read-only ordering sensitivity audit of retained xrpl_new row evidence.

This measures alternative ordering keys; it does not reconstruct delivery or
change histories, predicate states, selection, or the existing baseline.
"""
import argparse
import gzip
import json
import shutil
import sys
import time
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.xrpl_new_isolation import peak_memory_bytes, provenance, write_json
from src.protocols.xrpl_new_inventory import sha256


def summarize_history(records):
    """records are (CSV row, interceptor timestamp, ordinary forwarding delay)."""
    if any(b[0] <= a[0] for a, b in zip(records, records[1:])):
        raise ValueError('Input records must be in strictly increasing CSV row order')
    result = dict(rows=len(records), adjacent_pairs=max(0, len(records)-1))
    for name, values in [('timestamp', [r[1] for r in records]),
                         ('timestamp_plus_delay', [r[1]+r[2] for r in records])]:
        drops = [i for i in range(1, len(values)) if values[i] < values[i-1]]
        positions = sorted(range(len(records)), key=lambda i: (values[i], records[i][0]))
        result[name] = dict(adjacent_decreases=len(drops),
            adjacent_ties=sum(a == b for a, b in zip(values, values[1:])),
            max_backward_ms=max((values[i-1]-values[i] for i in drops), default=0),
            displaced_rows=sum(original != new for new, original in enumerate(positions)),
            changed_order=bool(drops),
            examples=[dict(earlier_csv_row=records[i-1][0], later_csv_row=records[i][0],
                earlier_key_ms=values[i-1], later_key_ms=values[i],
                earlier_timestamp_ms=records[i-1][1], later_timestamp_ms=records[i][1],
                earlier_delay_ms=records[i-1][2], later_delay_ms=records[i][2]) for i in drops[:2]])
    return result


def audit_case(task):
    source, status = task
    started = time.perf_counter()
    key = f"{status['case_number']-1:04d}"
    inputs_path, audit_path = source / f'inputs-{key}.json', source / f'audit-{key}.jsonl.gz'
    info = json.loads(inputs_path.read_text())
    streams = dict(all_forwarded=defaultdict(list), trusted_candidates=defaultdict(list))
    counters = Counter()
    with gzip.open(audit_path, 'rt', encoding='utf-8') as handle:
        for line in handle:
            row = json.loads(line)
            counters['audit_rows'] += 1
            if row.get('blocks_analysis'):
                counters['blocking_rows'] += 1
            if 'copy_count' not in row:
                counters['rows_without_valid_metadata'] += 1
                continue
            if row['copy_count'] == 0:
                counters['dropped_rows'] += 1
                continue
            if row['action'] == 4294967295:
                counters['forwarded_drop_sentinel_rows'] += 1
                continue
            node = row['destination']
            stream_key = (row['iteration'], node)
            record = row['csv_row'], row['timestamp'], row['action']
            streams['all_forwarded'][stream_key].append(record)
            if row['status'] == 'decoded' and row['author'] in info['author_groups'][node]:
                streams['trusted_candidates'][stream_key].append(record)
    result = dict(id=status['id'], source_part=info['source']['source_part'],
        case_status=status['status'], provisional_included=status['status']=='evaluated',
        source=info['source'], evidence_key=key, counters=dict(counters), scopes={},
        input_hashes={inputs_path.name: sha256(inputs_path), audit_path.name: sha256(audit_path)})
    for scope, histories in streams.items():
        result['scopes'][scope] = [dict(iteration=iteration, destination=node, **summarize_history(records))
            for (iteration, node), records in sorted(histories.items())]
    result['elapsed_seconds'] = time.perf_counter()-started
    result['peak_working_set_bytes'] = peak_memory_bytes()
    return result


def accumulate(summary, result):
    # Keep the provisionally excluded case separate; its decodable subset is not
    # a complete trusted history and is not part of provisional ISOLATION results.
    population = 'provisional_included' if result['provisional_included'] else 'blocked_case'
    population_summary = summary.setdefault(population, dict(cases=0, scopes={}))
    population_summary['cases'] += 1
    for scope, histories in result['scopes'].items():
        target = population_summary['scopes'].setdefault(scope, dict(streams=0, rows=0, adjacent_pairs=0))
        target['streams'] += len(histories)
        target['rows'] += sum(h['rows'] for h in histories)
        target['adjacent_pairs'] += sum(h['adjacent_pairs'] for h in histories)
        for key in ('timestamp', 'timestamp_plus_delay'):
            totals = target.setdefault(key, dict(cases_changed=0, streams_changed=0,
                adjacent_decreases=0, adjacent_ties=0, displaced_rows=0, max_backward_ms=0))
            totals['cases_changed'] += int(any(h[key]['changed_order'] for h in histories))
            for history in histories:
                measure = history[key]
                totals['streams_changed'] += int(measure['changed_order'])
                for count in ('adjacent_decreases', 'adjacent_ties', 'displaced_rows'):
                    totals[count] += measure[count]
                totals['max_backward_ms'] = max(totals['max_backward_ms'], measure['max_backward_ms'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', required=True, type=Path)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--workers', type=int, default=1, choices=range(1,5))
    parser.add_argument('--limit', type=int, help='Explicit bounded pilot; evenly spaced audit sizes')
    args = parser.parse_args()
    source, out = args.source.resolve(), args.out.resolve()
    config = json.loads((source / 'config.json').read_text())
    if out == source or source in out.parents:
        raise ValueError('Output must be separate from retained source run')
    for root in config['roots']:
        raw = Path(root['path']).resolve()
        if out == raw or raw in out.parents:
            raise ValueError('Output cannot be inside recordings')
    statuses = [json.loads(line) for line in (source / 'case-status.jsonl').read_text().splitlines()]
    if len({s['id'] for s in statuses}) != len(statuses):
        raise ValueError('Duplicate case status')
    selected = statuses
    if args.limit is not None:
        if not 1 <= args.limit <= len(statuses):
            raise ValueError('Invalid pilot limit')
        ordered = sorted(statuses, key=lambda s: ((source/f"audit-{s['case_number']-1:04d}.jsonl.gz").stat().st_size, s['id']))
        indices = [0] if args.limit == 1 else [i*(len(ordered)-1)//(args.limit-1) for i in range(args.limit)]
        selected = [ordered[i] for i in indices]
    out.mkdir(parents=True, exist_ok=False)
    started = time.perf_counter()
    settings = dict(source=str(source), workers=args.workers, limit=args.limit,
        selected_ids=[s['id'] for s in selected], available_candidate_cases=len(statuses),
        indexed_invalid_cases=len(json.loads((source/'exclusions.json').read_text())),
        note='Timestamp-plus-delay is an estimated schedule, not a receiver timestamp. CSV-row tie breaking is deterministic, not independent delivery evidence.')
    write_json(out/'provenance.json', provenance(settings))
    shutil.copyfile(__file__, out/'audit_xrpl_new_ordering.py')
    shutil.copyfile(Path(__file__).resolve().parents[1]/'tests/test_xrpl_new_ordering.py',out/'test_xrpl_new_ordering.py')
    write_json(out/'source-receipt.json', dict(case_status_sha256=sha256(source/'case-status.jsonl'),
        config_sha256=sha256(source/'config.json'), audit_script_sha256=sha256(Path(__file__))))
    summary = dict(scope='bounded_pilot' if args.limit is not None else 'all_retained_candidates', populations={})
    peak = 0
    try:
        with ProcessPoolExecutor(max_workers=args.workers) as pool, (out/'cases.jsonl').open('w',encoding='utf-8') as stream:
            for i, result in enumerate(pool.map(audit_case, [(source,s) for s in selected]),1):
                stream.write(json.dumps(result,sort_keys=True)+'\n')
                stream.flush()
                accumulate(summary['populations'], result)
                peak = max(peak,result['peak_working_set_bytes'])
                write_json(out/'progress.json',dict(completed=i,total=len(selected),phase='auditing'))
        write_json(out/'summary.json',summary)
        write_json(out/'progress.json',dict(completed=len(selected),total=len(selected),phase='complete'))
        print(json.dumps(summary,indent=2),flush=True)
    finally:
        write_json(out/'resources.json',dict(elapsed_seconds=time.perf_counter()-started,
            parent_peak_working_set_bytes=peak_memory_bytes(), max_individual_worker_peak_bytes=peak,
            temporary_staging_bytes=0,retained_output_bytes=sum(p.stat().st_size for p in out.rglob('*') if p.is_file())))


if __name__ == '__main__':
    main()
