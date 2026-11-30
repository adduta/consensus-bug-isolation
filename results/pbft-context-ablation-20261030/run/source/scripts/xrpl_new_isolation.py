#!/usr/bin/env python3
"""Independent, evidence-retaining xrpl_new entry point."""
import argparse
import gzip
import io
import importlib.metadata
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.protocols.xrpl_new_inventory import inventory, sha256, long_path, trust_evidence

_WORKER_CONTEXT = None


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + '\n', encoding='utf-8')


def provenance(config):
    def git(*args):
        return subprocess.check_output(['git', *args], text=True).strip()
    return dict(protocol='xrpl_new', command=[sys.executable, *sys.argv], config=config,
                started_at=datetime.now(timezone.utc).isoformat(),
                git_revision=git('rev-parse', 'HEAD'), git_status=git('status', '--porcelain'),
                python=sys.version, platform=platform.platform(),
                dependencies={name: importlib.metadata.version(name) for name in
                              ('numpy', 'PyYAML', 'protobuf', 'xrpl-py')})


def compressed_writer(path):
    return io.TextIOWrapper(gzip.GzipFile(filename=str(path), mode='wb', mtime=0), encoding='utf-8')


def peak_memory_bytes():
    if sys.platform == 'win32':
        import ctypes
        from ctypes import wintypes
        class Counters(ctypes.Structure):
            _fields_ = [('cb', wintypes.DWORD), ('faults', wintypes.DWORD)] + [
                (name, ctypes.c_size_t) for name in ('peak', 'working', 'quota_peak_paged',
                'quota_paged', 'quota_peak_nonpaged', 'quota_nonpaged', 'pagefile', 'peak_pagefile')]
        counters = Counters()
        counters.cb = ctypes.sizeof(counters)
        get_process = ctypes.windll.kernel32.GetCurrentProcess
        get_process.restype = wintypes.HANDLE
        get_memory = ctypes.windll.psapi.GetProcessMemoryInfo
        get_memory.argtypes = [wintypes.HANDLE, ctypes.POINTER(Counters), wintypes.DWORD]
        get_memory.restype = wintypes.BOOL
        if not get_memory(get_process(), ctypes.byref(counters), counters.cb):
            raise OSError('GetProcessMemoryInfo failed')
        return counters.peak
    import resource
    value = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return value if sys.platform == 'darwin' else value * 1024


def snapshot_sources(out):
    root = Path(__file__).resolve().parents[1]
    paths = list((root / 'src').rglob('*.py'))
    paths += [root / 'scripts/xrpl_new_isolation.py', root / 'scripts/run_analysis.py',
              root / 'requirements.txt', root / 'requirements-xrpl-new.txt',
              root / 'requirements-xrpl-new-lock.txt']
    paths += list((root / 'tests').glob('test_xrpl_new*.py'))
    manifest = []
    for path in sorted(paths):
        relative = path.relative_to(root)
        target = out / 'source' / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
        manifest.append(dict(path=relative.as_posix(), sha256=sha256(path)))
    write_json(out / 'source-manifest.json', manifest)


def choose_cases(cases, config):
    if not config.get('smoke'):
        if config['max_comparisons'] != 3:
            raise ValueError('The baseline requires three comparisons; identify a smaller smoke explicitly')
        return cases
    # Deterministic bounded format/resource pilot, never a representative sample.
    selected = []
    for part in sorted({c['source_part'] for c in cases}):
        for outcome in ('invalid', 'ok', 'violation'):
            candidates = [c for c in cases if c['source_part'] == part and c['outcome'] == outcome]
            if candidates:
                selected.append(min(candidates, key=lambda c: (sum(f['bytes'] for f in c['files']
                    if '/action-' in f['path']), c['path'])))
    return sorted(selected, key=lambda c: (c['source_part'], c['path']))


def analyze_case(case, roots, predicates, max_observers, policy, out, key, reference_check=False,
                 observation_policy='any_observer_v1'):
    from src.protocols.xrpl_new import (aggregate_observers, evaluate_history, identity_map,
                                       read_history, topology)
    if len(case['iterations']) != 1:
        raise ValueError('Multi-iteration case requires an explicitly approved case aggregation policy')
    iteration = case['iterations'][0]
    number = iteration.removeprefix('iteration-')
    base = long_path(roots[case['source_part']]) / case['path']
    action = base / iteration / f'action-{number}.csv'
    nodes = base / iteration / f'node_info-{number}.csv'
    manifest = []
    for relative, digest in case['metadata_hashes'].items():
        actual = sha256(base / relative)
        if actual != digest:
            raise ValueError('Input metadata changed since inventory')
        manifest.append(dict(path=relative, sha256=actual, bytes=(base / relative).stat().st_size))
    for name, evidence in case['trust_evidence'][iteration].items():
        if trust_evidence(base / iteration / 'validator_logs' / name) != evidence:
            raise ValueError('Trust evidence changed since inventory')
    manifest.append(dict(path=action.relative_to(base).as_posix(), sha256=sha256(action), bytes=action.stat().st_size))
    identities = identity_map(nodes, case['network']['number_of_nodes'])
    author_groups, groups = topology(case, identities, iteration, policy)
    source = dict(source_part=case['source_part'], case_id=case['id'], case_path=case['path'],
                  iteration=iteration, csv_path=action.relative_to(base).as_posix())
    with compressed_writer(out / f'audit-{key}.jsonl.gz') as stream:
        histories, _, counts = read_history(action, identities, source, len(author_groups),
            audit_sink=lambda row: stream.write(json.dumps(row, sort_keys=True) + '\n'))
    write_json(out / f'inputs-{key}.json', dict(source=source, files=manifest, counts=counts,
                                              identities={k.hex(): v for k, v in identities.items()},
                                              author_groups=[sorted(g) for g in author_groups],
                                              observer_groups=groups))
    if counts.get('blocking_errors'):
        raise ValueError('Forwarded trace contains decoding/identity errors; see row audit')
    node_states, witness = {}, {}
    for node in range(len(author_groups)):
        history = histories.get(node, [])
        filtered = [o for o in history if not o.message.peers.isdisjoint(author_groups[node])]
        counts['trust_filtered_rows'] = counts.get('trust_filtered_rows', 0) + len(history) - len(filtered)
        obs, true, raw = evaluate_history(filtered, predicates)
        if reference_check:
            reference = evaluate_history(filtered, predicates, optimized=False)
            if obs.tolist() != reference[0].tolist() or true.tolist() != reference[1].tolist() or raw != reference[2]:
                raise AssertionError('Vector evaluation differs from ordinary-loop reference')
        node_states[node] = obs, true
        witness[node] = raw
    observed, true = aggregate_observers(node_states, groups, len(predicates), max_observers,
                                        observation_policy)
    with compressed_writer(out / f'witness-candidates-{key}.json.gz') as stream:
        json.dump(dict(groups=groups, nodes=witness), stream, sort_keys=True)
    return dict(id=case['id'], observed=observed.nonzero()[0].tolist(),
                true=true.nonzero()[0].tolist(), evidence_key=key, counts=counts)


def initialize_worker(config, max_observers, out):
    from src.protocols.xrpl_new import XRPLNewProtocol
    global _WORKER_CONTEXT
    _WORKER_CONTEXT = (config, {r['part']: r['path'] for r in config['roots']},
                       XRPLNewProtocol().catalog(config['max_comparisons']), max_observers, out)


def analyze_worker(item):
    index, case = item
    config, roots, predicates, max_observers, out = _WORKER_CONTEXT
    started = time.perf_counter()
    try:
        state = analyze_case(case, roots, predicates, max_observers, config['policy'], out,
                             f'{index:04d}', reference_check=config.get('reference_check', False),
                             observation_policy=config.get('observation_policy', 'any_observer_v1'))
        result = dict(state=state, status='evaluated')
    except (ValueError, OSError) as error:
        result = dict(error=str(error), status='blocked')
    return dict(result, id=case['id'], case_number=index + 1,
                elapsed_seconds=time.perf_counter() - started,
                worker_pid=os.getpid(), peak_working_set_bytes=peak_memory_bytes())


def ordered_case_results(included, config, max_observers, out):
    workers = config.get('workers', 1)
    if type(workers) is not int or not 1 <= workers <= 4:
        raise ValueError('workers must be an integer in 1..4')
    if workers == 1:
        initialize_worker(config, max_observers, out)
        for item in enumerate(included):
            yield analyze_worker(item)
    else:
        from concurrent.futures import ProcessPoolExecutor
        # map returns in input order even when later cases finish first. This
        # preserves cohort order, failure-bit numbering and selection tie order.
        with ProcessPoolExecutor(max_workers=workers, initializer=initialize_worker,
                                 initargs=(config, max_observers, out)) as executor:
            yield from executor.map(analyze_worker, enumerate(included), chunksize=1)


def select_and_score(cohort, names, states):
    from src.analysis.ablation import ObservationAccumulator, score_groups, select_groups
    import numpy as np
    labels = sorted({c['violation_type'] for c in cohort if c['violation_type']})
    rows = [dict(id=c['id'], successful=c['outcome'] == 'ok',
                 labels=[c['violation_type']] if c['violation_type'] else [],
                 known_labels=labels if c['violation_type'] else []) for c in cohort]
    acc = ObservationAccumulator(rows, names)
    for state in states:
        observed, true = np.zeros(len(names), bool), np.zeros(len(names), bool)
        observed[state['observed']] = True
        true[state['true']] = True
        acc.add(state['id'], observed, true)
    selection = select_groups(acc, lambda aggs: dict(sorted(aggs.items())))
    metrics = score_groups(selection, rows, labels)
    successful = {r['id'] for r in rows if r['successful']}
    lookup = {name: index for index, name in enumerate(names)}
    for group in selection['groups']:
        index = lookup[group['predicate']]
        group['successful_matches'] = [s['id'] for s in states if s['id'] in successful and index in s['true']]
    return selection, metrics


def verify_selection_with_sets(cohort, names, states, expected):
    """Independent ordinary-set memberships with native Increase/Importance."""
    from src.analysis.fault_localization import Aggregation, most_important
    successes = {c['id'] for c in cohort if c['outcome'] == 'ok'}
    remaining = {c['id'] for c in cohort if c['outcome'] == 'violation'}
    aggs = {name: Aggregation() for name in sorted(names)}
    for state in states:
        hits = set(state['true'])
        for index in state['observed']:
            agg = aggs[names[index]]
            if state['id'] in successes:
                if index in hits:
                    agg.successful_true_count += 1
                else:
                    agg.successful_false_count += 1
            else:
                (agg.failure_true if index in hits else agg.failure_false).add(state['id'])
    rounds = []
    while remaining:
        eligible = {name: agg for name, agg in aggs.items() if agg.increase() > 0}
        if not eligible:
            break
        name, agg = most_important(eligible, len(remaining))
        removed = set(agg.failure_true)
        rounds.append((name, sorted(removed), agg.increase(), agg.importance(len(remaining))))
        remaining -= removed
        del aggs[name]
        for other in aggs.values():
            other.failure_true -= removed
            other.failure_false -= removed
    actual = [(g['predicate'], sorted(g['assigned']), g['increase'], g['importance']) for g in expected['groups']]
    if rounds != actual or sorted(remaining) != sorted(expected['unassigned']):
        raise AssertionError('Optimized selection differs from ordinary-set reference')


def retain_selected_witnesses(out, names, states, selection, max_observers, roots):
    from src.protocols.xrpl_new import action_stream
    lookup = {name: index for index, name in enumerate(names)}
    with compressed_writer(out / 'selected-witnesses.jsonl.gz') as stream:
        for state in states:
            relevant = [g for g in selection['groups'] if lookup[g['predicate']] in state['true']]
            if not relevant:
                continue
            with gzip.open(out / f"witness-candidates-{state['evidence_key']}.json.gz", 'rt') as source:
                witnesses = json.load(source)
            records = []
            for group in relevant:
                index = lookup[group['predicate']]
                pred, threshold = divmod(index, max_observers)
                nodes = witnesses['nodes']
                supporting = next([n for n in members if str(pred) in nodes[str(n)]]
                                  for members in witnesses['groups']
                                  if sum(str(pred) in nodes[str(n)] for n in members) > threshold)
                record = dict(id=state['id'], rank=group['rank'], predicate=group['predicate'],
                              assigned=state['id'] in group['assigned'],
                              successful_match=state['id'] in group['successful_matches'],
                              observers={str(n): nodes[str(n)][str(pred)] for n in supporting[:threshold + 1]})
                records.append(record)
            # Resolve every witness against immutable source CSV, retaining literal
            # packet fields (network data only), not node_info or validator secrets.
            references = [ref for record in records for node in record['observers'].values()
                          for ref in [node['right'], *node['left_author_rows'], *node['right_author_rows']]]
            example = references[0]
            path = long_path(roots[example['source_part']]) / example['case_path'] / example['csv_path']
            required = {ref['csv_row'] for ref in references}
            import csv
            raw = {}
            with action_stream(path) as source:
                for number, row in enumerate(csv.DictReader(source), 2):
                    if number in required:
                        raw[number] = {k: row[k] for k in ('timestamp','action','send_amount','from_node_id',
                            'to_node_id','message_type','packet_data','possibly_mutated_packet_data')}
                    if len(raw) == len(required):
                        break
            if len(raw) != len(required):
                raise ValueError('Missing raw witness rows')
            for record in records:
                rows = {ref['csv_row'] for node in record['observers'].values()
                        for ref in [node['right'], *node['left_author_rows'], *node['right_author_rows']]}
                record['raw_rows'] = {str(number): raw[number] for number in sorted(rows)}
                stream.write(json.dumps(record, sort_keys=True) + '\n')


def render_report(out, cohort, selection, metrics, smoke):
    lines = ['# xrpl_new network-trace ' + ('smoke / bounded pilot' if smoke else 'analysis'), '',
             f'Analyzed {len(cohort)} cases. Unassigned failures: {len(selection["unassigned"])}.', '',
             'Order is recipient-directed interceptor CSV order. These predicates do not prove root causes, signature validity, or receiver processing order.', '']
    if smoke:
        lines += ['This bounded format/resource pilot is not a final evaluation.', '']
    for label, score in metrics['best'].items():
        sources = sorted({c['label_source'] for c in cohort if c['violation_type'] == label})
        lines += [f'## {label}', '', f'Label provenance: {", ".join(sources)}.', '',
                  f'Precision={score["precision"]}; recall={score["recall"]}; F1={score["f1"]}; F0.5={score["f0_5"]}.',
                  f'Selection round: {score["rank"]}. Predicate: `{score["predicate"]}`.', '']
    lines += ['## Every selection round', '']
    for group in selection['groups']:
        lines += [f'{group["rank"]}. `{group["predicate"]}` — {len(group["assigned"])} assigned failures; '
                  f'{len(group["successful_matches"])} successful matches.']
    lines += ['', '## Full configuration and label provenance', '',
              '| Source part | Full case/configuration identifier | Outcome | Category | Label source |',
              '|---|---|---|---|---|']
    for case in cohort:
        lines.append(f'| {case["source_part"]} | {case["id"]} | {case["outcome"]} | '
                     f'{case["violation_type"]} | {case["label_source"]} |')
    (out / 'REPORT.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')


def run_analysis(config, cases, summary, out):
    from src.protocols.xrpl_new import POLICY, MISSING_IDENTITY_POLICY, XRPLNewProtocol, predictor_names
    if config.get('policy') != POLICY:
        raise ValueError('Approved recorded_unl_groups_v1 policy required')
    if config.get('observation_policy', 'any_observer_v1') not in ('any_observer_v1', 'threshold_observers_v1'):
        raise ValueError('Unknown observer context policy')
    if config.get('missing_identity_policy') != MISSING_IDENTITY_POLICY:
        raise ValueError('Explicit matching_values_and_presence_v1 missing-identity policy required')
    if summary['conflicts'] or summary['duplicate_ids']:
        raise ValueError('Inventory conflicts block cohort approval')
    chosen = choose_cases(cases, config)
    included = [c for c in chosen if c['disposition'] != 'indexed_invalid']
    if any(c['disposition'] != 'candidate_pending_decode_and_policy' for c in included):
        raise ValueError('Incomplete/conflicting selected cases block analysis')
    write_json(out / 'selection-scope.json', dict(selected_ids=[c['id'] for c in chosen],
               indexed_invalid=[c['id'] for c in chosen if c['disposition'] == 'indexed_invalid'],
               outside_smoke_scope=[c['id'] for c in cases if c not in chosen]))
    write_json(out / 'exclusions.json', [dict(id=c['id'], source_part=c['source_part'],
               disposition=c['disposition'], reason=c.get('invalidity_reason')) for c in cases
               if c['disposition'] == 'indexed_invalid'])
    predicates = XRPLNewProtocol().catalog(config['max_comparisons'])
    max_observers = max(c['network']['number_of_nodes'] for c in cases)
    names = predictor_names(predicates, max_observers)
    write_json(out / 'catalog.json', dict(base_predicates=list(map(str, predicates)), predictors=names,
                                        max_observers=max_observers, max_comparisons=config['max_comparisons']))
    roots = {r['part']: r['path'] for r in config['roots']}
    states, failures, worker_peaks = [], [], {}
    write_json(out / 'progress.json', dict(phase='evaluating', total=len(included), completed=0,
               evaluated=0, blocked=0, workers=config.get('workers', 1)))
    with compressed_writer(out / 'states.jsonl.gz') as stream, (out / 'case-status.jsonl').open('w', encoding='utf-8') as status_stream:
        for result in ordered_case_results(included, config, max_observers, out):
            i = result['case_number'] - 1
            if result['status'] == 'evaluated':
                state = result.pop('state')
                states.append(state)
                stream.write(json.dumps(state, sort_keys=True) + '\n')
                stream.flush()
                print(f'case {i + 1}/{len(included)} decoded/evaluated in {result["elapsed_seconds"]:.2f}s', flush=True)
            else:
                failures.append(dict(id=result['id'], error=result['error']))
                print(f'case {i + 1}/{len(included)} blocked: {result["error"]}', flush=True)
            status_stream.write(json.dumps(result, sort_keys=True) + '\n')
            status_stream.flush()
            worker_peaks[result['worker_pid']] = result['peak_working_set_bytes']
            write_json(out / 'worker-resources.json', dict(peak_working_set_bytes_by_pid=worker_peaks))
            write_json(out / 'progress.json', dict(phase='evaluating', last_completed_case=result['id'],
                       total=len(included), completed=i + 1, evaluated=len(states), blocked=len(failures),
                       workers=config.get('workers', 1)))
    write_json(out / 'progress.json', dict(phase='blocked' if failures else 'selecting',
               total=len(included), completed=len(included), evaluated=len(states), blocked=len(failures)))
    write_json(out / 'adapter-dispositions.json', dict(analyzed=[s['id'] for s in states], blocked=failures))
    if failures:
        raise ValueError('Adapter errors block cohort approval; no ranking performed')
    selection, metrics = select_and_score(included, names, states)
    verify_selection_with_sets(included, names, states, selection)
    write_json(out / 'selection.json', selection)
    write_json(out / 'metrics.json', metrics)
    write_json(out / 'analysis-cohort.json', included)
    retain_selected_witnesses(out, names, states, selection, max_observers, roots)
    render_report(out, included, selection, metrics, config.get('smoke', False))
    write_json(out / 'verification.json', dict(ordinary_set_selection_equal=True, cases=len(included),
               ordinary_loop_evaluation_equal=config.get('reference_check', False)))
    write_json(out / 'progress.json', dict(phase='complete', total=len(included),
               completed=len(included), evaluated=len(states), blocked=0))


def verify_results(out):
    catalog = json.loads((out / 'catalog.json').read_text())
    cohort = json.loads((out / 'analysis-cohort.json').read_text())
    with gzip.open(out / 'states.jsonl.gz', 'rt') as stream:
        states = [json.loads(line) for line in stream]
    selection, metrics = select_and_score(cohort, catalog['predictors'], states)
    assert selection == json.loads((out / 'selection.json').read_text())
    assert metrics == json.loads((out / 'metrics.json').read_text())
    verify_selection_with_sets(cohort, catalog['predictors'], states, selection)
    verify_literal_witnesses(out, catalog, states)
    return dict(saved_states_reproduce_selection_and_metrics=True, literal_witnesses_verified=True)


def compare_results(first, second):
    hashes = {}
    for name in ('catalog.json', 'states.jsonl.gz', 'selection.json', 'metrics.json',
                 'analysis-cohort.json', 'selected-witnesses.jsonl.gz'):
        payloads = [(folder / name).read_bytes() for folder in (first,second)]
        if name.endswith('.gz'):
            payloads = [gzip.decompress(payload) for payload in payloads]
        if payloads[0] != payloads[1]:
            raise AssertionError('Repeated run differs: ' + name)
        hashes[name] = hashlib.sha256(payloads[0]).hexdigest()
    return dict(identical=True, first=str(first), second=str(second), uncompressed_sha256=hashes)


def verify_literal_witnesses(out, catalog, states):
    from src.protocols.xrpl_new import Proposal, Validation, XRPLNewProtocol
    from src.protocols.xrpl_new_codec import decode_packet
    predicates = XRPLNewProtocol().catalog(catalog['max_comparisons'])
    if list(map(str, predicates)) != catalog['base_predicates']:
        raise ValueError('Saved catalog differs from current adapter')
    lookup = {name: i for i, name in enumerate(catalog['predictors'])}
    evidence = {s['id']: json.loads((out / f"inputs-{s['evidence_key']}.json").read_text()) for s in states}
    with gzip.open(out / 'selected-witnesses.jsonl.gz', 'rt') as stream:
        for line in stream:
            record = json.loads(line)
            info = evidence[record['id']]
            index, threshold = divmod(lookup[record['predicate']], catalog['max_observers'])
            pred = predicates[index]
            for node, witness in record['observers'].items():
                def decode_ref(ref):
                    row = record['raw_rows'][str(ref['csv_row'])]
                    packet = row['possibly_mutated_packet_data'] or row['packet_data']
                    assert hashlib.sha256(packet.encode()).hexdigest() == ref['packet_hex_sha256']
                    assert int(row['to_node_id']) == int(node) == ref['destination']
                    assert int(row['from_node_id']) == ref['transport_forwarder']
                    assert int(row['send_amount']) > 0
                    assert ref['case_id'] == record['id'] and ref['source_part'] == info['source']['source_part']
                    decoded = decode_packet(packet, row['message_type'])
                    author = info['identities'][decoded.author_key.hex()]
                    assert author == ref['author'] and author in info['author_groups'][int(node)]
                    cls = Proposal if decoded.kind == 'TMProposeSet' else Validation
                    return cls(**decoded.fields, peers={author})
                def snapshot(refs, before):
                    messages = [decode_ref(ref) for ref in refs]
                    assert messages and all(m == messages[0] for m in messages)
                    assert all(ref['csv_row'] < before for ref in refs)
                    first = messages[0]
                    first.peers = set().union(*(m.peers for m in messages))
                    return first
                right_row = witness['right']['csv_row']
                left = snapshot(witness['left_author_rows'], right_row)
                right = snapshot(witness['right_author_rows'], right_row + 1)
                assert right == decode_ref(witness['right'])
                assert type(left) == pred.typeL and type(right) == pred.typeR
                assert len(left.peers) >= pred.threshold
                assert all(getattr(left,a.fieldL) is not None and getattr(right,a.fieldR) is not None and
                           a.eval(left,right) for a in pred.assertions)
            observers = set(map(int,record['observers']))
            assert any(len(observers.intersection(group)) > threshold for group in info['observer_groups'])


def check_examples(config, out):
    """Two independently inspected mutations, resolved in the full extracted part."""
    import csv
    from src.protocols.xrpl_new_codec import decode_packet
    reference = Path('data/external/xrpl-isolation-20261021/decoded-mutation-examples.json')
    examples = json.loads(reference.read_text())['examples']
    root = long_path(next(r['path'] for r in config['roots'] if r['part'] == 'part-00'))
    receipt = []
    for example in examples:
        relative = example['path'].removeprefix('bug_isolation/')
        path = root / relative
        with path.open(newline='') as stream:
            row = next(row for number,row in enumerate(csv.DictReader(stream),2)
                       if number == example['csv_record_number_including_header'])
        before = decode_packet(row['packet_data'])
        after = decode_packet(row['possibly_mutated_packet_data'])
        if example['category'] == 'close_time_zero':
            assert (before.fields['close_time'], after.fields['close_time']) == (845417766,0)
            for field in ('previous_ledger','transaction_hash','propose_seq'):
                assert before.fields[field] == after.fields[field]
        elif example['category'] == 'flip_flags':
            assert (before.fields['flags'],after.fields['flags']) == (0x80000001,0x88000001)
        assert before.author_key == after.author_key
        receipt.append(dict(source_part='part-00',path=relative,csv_row=example['csv_record_number_including_header'],
                            sha256=sha256(path),before=before.fields,after=after.fields,verified=True))
    (out/'real-mutation-checks.json').write_text(json.dumps(dict(reference_sha256=sha256(reference),examples=receipt),
        indent=2,sort_keys=True,default=lambda value:value.hex())+'\n')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['inventory', 'run', 'verify', 'compare', 'check-examples'])
    parser.add_argument('--config', type=Path)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--other', type=Path, help='Second retained run for deterministic comparison')
    parser.add_argument('--inventory', type=Path, help='Reuse retained inventory, checking selected inputs before evaluation')
    args = parser.parse_args(argv)
    if args.command == 'verify':
        print(json.dumps(verify_results(args.out)))
        return
    if args.command == 'compare':
        if args.other is None:
            parser.error('--other required for compare')
        print(json.dumps(compare_results(args.out, args.other), indent=2))
        return
    if args.config is None:
        parser.error('--config required')
    config = json.loads(args.config.read_text())
    config.setdefault('observation_policy', 'any_observer_v1')
    if config.get('protocol') != 'xrpl_new':
        parser.error('Configuration must select xrpl_new')
    destination = args.out.resolve()
    for root in config['roots']:
        if destination == Path(root['path']).resolve() or Path(root['path']).resolve() in destination.parents:
            parser.error('Output must be outside immutable recording roots')
    args.out.mkdir(parents=True, exist_ok=False)
    started = time.perf_counter()
    metadata = provenance(config)
    metadata['config_sha256'] = sha256(args.config)
    write_json(args.out / 'provenance.json', metadata)
    write_json(args.out / 'config.json', config)
    snapshot_sources(args.out)
    evidence = []
    for path in config.get('extraction_evidence', []):
        evidence.append(dict(path=path, sha256=sha256(path), bytes=Path(path).stat().st_size))
    write_json(args.out / 'extraction-evidence-manifest.json', evidence)
    if args.inventory:
        prior = json.loads((args.inventory / 'provenance.json').read_text())
        if prior['config']['roots'] != config['roots'] or prior['config']['index'] != config['index']:
            raise ValueError('Inventory roots/index differ from configuration')
        cases = [json.loads(line) for line in (args.inventory / 'cohort.jsonl').read_text().splitlines()]
        summary = json.loads((args.inventory / 'summary.json').read_text())
        if summary['index_sha256'] != sha256(config['index']):
            raise ValueError('Index changed since inventory')
        write_json(args.out / 'inventory-source.json', dict(path=str(args.inventory),
                   cohort_sha256=sha256(args.inventory / 'cohort.jsonl'),
                   summary_sha256=sha256(args.inventory / 'summary.json')))
    else:
        cases, summary = inventory(config['roots'], config['index'])
    with (args.out / 'cohort.jsonl').open('w', encoding='utf-8') as stream:
        for case in cases:
            stream.write(json.dumps(case, sort_keys=True) + '\n')
    write_json(args.out / 'summary.json', summary)
    try:
        if args.command == 'run':
            run_analysis(config, cases, summary, args.out)
        elif args.command == 'check-examples':
            check_examples(config, args.out)
    finally:
        resources = dict(elapsed_seconds=time.perf_counter() - started,
                         peak_working_set_bytes=peak_memory_bytes(), temporary_storage_bytes=0,
                         retained_output_bytes=sum(p.stat().st_size for p in args.out.rglob('*') if p.is_file()))
        if config.get('workers', 1) > 1 and (args.out / 'worker-resources.json').is_file():
            resources['worker_peak_working_set_bytes_by_pid'] = json.loads(
                (args.out / 'worker-resources.json').read_text())['peak_working_set_bytes_by_pid']
            resources['sum_of_process_peaks_upper_bound_bytes'] = resources['peak_working_set_bytes'] + sum(
                resources['worker_peak_working_set_bytes_by_pid'].values())
            resources['memory_note'] = 'Parent peak and individual worker peaks; their sum is an upper bound, not a simultaneous peak.'
        write_json(args.out / 'resources.json', resources)
    print(json.dumps({k: summary[k] for k in ('total', 'outcomes', 'dispositions', 'iteration_counts')}, indent=2))


if __name__ == '__main__':
    main()
