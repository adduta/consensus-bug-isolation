"""Add separate client observations to the frozen full PBFT experiment.

Reuse replica masks only after verifying identical grammar and replica streams.
Write all new artifacts to a fresh directory, never into the dataset.
"""
import argparse
from collections import Counter
from datetime import datetime, timezone
import json
from pathlib import Path
import platform
import subprocess
import sys
import time
import traceback

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.analysis.cache import build_predicates, evaluate_messages
from src.analysis.fault_localization import Aggregation, most_important
from src.analysis.rq2_metrics import partition_metrics, fscore
from src.protocols.pbft import PBFTProtocol, Reply, _parse_inboxes_from_log
from scripts.compare_pbft_full import Bits, module, save, sha, group
from scripts.analyze_pbft_full import independent_partition


def stream_signature(messages):
    return [(type(m).__name__, [(field, getattr(m, field)) for field in m.__slots__])
            for m in messages]


def select(keys, ft, fo, st, so, fail_paths):
    original = ft.copy()
    aggregations = {}
    for i in range(len(keys)):
        if not ft[i]:
            continue
        a = Aggregation()
        a.failure_true = Bits(ft[i])
        a.failure_false = Bits(fo[i] & ~ft[i])
        a.successful_true_count = int(st[i])
        a.successful_false_count = int(so[i] - st[i])
        aggregations[i] = a

    def paths(bits):
        return sorted(p for i, p in enumerate(fail_paths) if bits & (1 << i))

    remaining = (1 << len(fail_paths)) - 1
    groups = []
    while remaining:
        eligible = {k: a for k, a in aggregations.items() if a.increase() > 0}
        if not eligible:
            break
        k, a = most_important(eligible, remaining.bit_count())
        assigned = a.failure_true.value
        assert assigned and not assigned & ~remaining
        groups.append(dict(predicate=keys[k], importance=a.importance(remaining.bit_count()),
                           increase=a.increase(), assigned=paths(assigned),
                           all_failure_hits=paths(original[k]), failure=a.failure(),
                           context=a.context(), successful_true=a.successful_true_count,
                           failure_true=len(a.failure_true), failure_false=len(a.failure_false),
                           successful_false=a.successful_false_count))
        remaining &= ~assigned
        del aggregations[k]
        for a in aggregations.values():
            a.failure_true.value &= ~assigned
            a.failure_false.value &= ~assigned
    return dict(groups=groups, unassigned=paths(remaining), failures=len(fail_paths))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cohort-run', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    (out / 'observations').mkdir()
    start = time.monotonic()
    try:
        sources = ['src/protocols/pbft.py', 'src/protocols/base.py', 'scripts/main.py',
                   'src/analysis/cache.py', 'src/models/predicates.py',
                   'src/analysis/fault_localization.py', 'src/analysis/rq2_metrics.py',
                   'scripts/compare_pbft_clients.py', 'scripts/compare_pbft_full.py',
                   'scripts/analyze_pbft_full.py']
        for rel in sources:
            dst = out / 'source' / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes((ROOT / rel).read_bytes())
        save(out / 'metadata.json', dict(command=sys.argv, started=datetime.now(timezone.utc).isoformat(),
             git_head=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
             git_dirty=True, python=sys.version, platform=platform.platform(),
             sources={rel: sha(ROOT / rel) for rel in sources}, cohort_run=str(args.cohort_run),
             semantics='Per-client received histories. Client OR truth, separate observed context. Replica tolerance unchanged.',
             ranking='Native Increase and Importance, greedy failure removal, lexical predicate ties.',
             comparisons=3))
        cohort = json.loads((args.cohort_run / 'cohort.json').read_text())
        names = json.loads((args.cohort_run / 'predicates.json').read_text())
        save(out / 'cohort.json', cohort)
        old = module('src.protocols._clients_reference', args.cohort_run / 'source/fixed/src/protocols/pbft.py')
        protocol = PBFTProtocol()
        predicates, catalog = build_predicates(protocol)
        assert sorted(str(p) for p in predicates) == names
        client_catalog = {(Reply, Reply): catalog[(Reply, Reply)]}
        client_names = sorted(str(p) for p in client_catalog[(Reply, Reply)])
        client_ids = {name: i for i, name in enumerate(client_names)}
        # Existing lexical ordering is preserved. All client keys sort after it.
        keys = [f'"{name}" > {t}' for name in names for t in range(4)]
        keys += [f'client "{name}" > 0' for name in client_names]
        assert keys == sorted(keys)
        save(out / 'candidate-keys.json', keys)
        save(out / 'client-predicates.json', client_names)
        width = len(keys)
        ft, fo = [0] * width, [0] * width
        st, so = np.zeros(width, dtype=np.int64), np.zeros(width, dtype=np.int64)
        popcount = np.array([i.bit_count() for i in range(16)], dtype=np.uint8)
        fail_paths = [r['path'] for r in cohort if not r['successful']]
        failure_index = 0
        counts = Counter()
        for index, row in enumerate(cohort):
            path = ROOT / row['path']
            assert sha(path) == row['sha256']
            text = path.read_text()
            prior = old._parse_inboxes_from_log(text)
            current = _parse_inboxes_from_log(text)
            for node in range(4):
                assert stream_signature(prior.get(node, [])) == stream_signature(current.get(node, []))
            assert protocol.is_successful(str(path)) == row['successful']
            assert sorted(protocol.classify_run(str(path))) == sorted(row['labels'])
            clients = sorted(k for k in current if isinstance(k, str))
            assert 'client:unknown' not in clients, row['path']
            co = np.zeros(len(client_names), dtype=bool)
            ct = np.zeros(len(client_names), dtype=bool)
            counts['client_streams'] += len(clients)
            counts['old_reply_records'] += sum(len(v) for k, v in prior.items() if isinstance(k, str))
            counts['retained_reply_records'] += sum(len(current[c]) for c in clients)
            for client in clients:
                for state in evaluate_messages(current[client], client_catalog):
                    key = client_ids[str(state)]
                    co[key] |= state.observed
                    ct[key] |= state.observed_true
            assert not np.any(ct & ~co)
            np.savez_compressed(out / 'observations' / f'client-{index:04d}.npz', observed=co, true=ct)
            with np.load(args.cohort_run / 'observations' / f'fixed-{index:04d}.npz') as masks:
                observed = np.concatenate((np.repeat(masks['observed'] != 0, 4), co))
                truth = np.concatenate(((popcount[masks['true']][:, None] > np.arange(4)).reshape(-1), ct))
            if row['successful']:
                st += truth
                so += observed
            else:
                bit = 1 << failure_index
                failure_index += 1
                for k in np.flatnonzero(truth):
                    ft[int(k)] |= bit
                for k in np.flatnonzero(observed):
                    fo[int(k)] |= bit
            if (index + 1) % 100 == 0:
                save(out / 'progress.json', dict(status='evaluating', completed=index + 1, total=len(cohort)))
                print(f'{index + 1}/{len(cohort)}', flush=True)
        results = select(keys, ft, fo, st, so, fail_paths)
        save(out / 'groups.json', results)
        # Removing only the new columns must exactly reproduce the prior run.
        replica_width = len(names) * 4
        replay = select(keys[:replica_width], ft[:replica_width], fo[:replica_width],
                        st[:replica_width], so[:replica_width], fail_paths)
        prior_groups = json.loads((args.cohort_run / 'fixed-groups.json').read_text())
        assert replay['unassigned'] == prior_groups['unassigned']
        assert len(replay['groups']) == len(prior_groups['groups'])
        for actual, expected in zip(replay['groups'], prior_groups['groups']):
            for key in ('predicate', 'importance', 'assigned'):
                assert actual[key] == expected[key], key
        labels = {r['path']: r['thesis_labels'][0] for r in cohort
                  if not r['successful'] and len(r['thesis_labels']) == 1}
        metrics = partition_metrics([g['assigned'] for g in results['groups']], labels)
        metrics['bcubed']['f0.5'] = fscore(metrics['bcubed']['precision'], metrics['bcubed']['recall'], .5)
        independent = independent_partition([g['assigned'] for g in results['groups']], labels)
        assert all(abs(value - metrics['bcubed'][key]) < 1e-12 for key, value in independent.items())
        assigned = [p for g in results['groups'] for p in g['assigned']]
        assert len(assigned) == len(set(assigned))
        assert not set(assigned) & set(results['unassigned'])
        assert set(assigned) | set(results['unassigned']) == set(fail_paths)
        for g in results['groups']:
            g['diagnoses'] = dict(Counter(label for row in cohort if row['path'] in g['assigned']
                                           for label in row['thesis_labels']))
        save(out / 'groups.json', results)
        save(out / 'partition-metrics.json', metrics)
        summary = dict(runs=len(cohort), failures=len(fail_paths), scored_failures=len(labels),
                       groups=len(results['groups']), client_groups=sum(g['predicate'].startswith('client ') for g in results['groups']),
                       unassigned=len(results['unassigned']), candidates=width, client_candidates=len(client_names),
                       counts=dict(counts), metrics=metrics, seconds=time.monotonic() - start)
        save(out / 'summary.json', summary)
        save(out / 'verification.json', dict(passed=True, identical_replica_streams=len(cohort),
             raw_hashes_outcomes_labels_unchanged=True, exact_replica_only_replay=True,
             independent_metrics_agree=True, complete_disjoint_partition=True))
        save(out / 'progress.json', dict(status='complete', completed=len(cohort), total=len(cohort)))
        print(json.dumps(summary, indent=2), flush=True)
    except Exception:
        save(out / 'error.json', dict(traceback=traceback.format_exc()))
        raise


if __name__ == '__main__':
    main()
