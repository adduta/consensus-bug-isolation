"""Recompute historical RedisRaft RQ2 from verified restored raw recordings.

Uses a fresh audit directory, the original retained cohort and existing native
runners. Compares every label, predicate state, selected group and per-label
score. Does not collect data, alter original results or include supplemental runs.
"""
import argparse
from contextlib import redirect_stdout
import csv
from datetime import datetime, timezone
import gzip
import hashlib
import importlib.util
from itertools import zip_longest
import json
import math
from pathlib import Path, PureWindowsPath
import re
import shutil
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import numpy as np


def read(path):
    return json.loads(Path(path).read_bytes())


def save(path, value):
    Path(path).write_text(json.dumps(value, indent=2) + '\n', encoding='utf-8')


def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def compare_jsonl(left, right):
    def stream(path):
        opener = gzip.open if str(path).endswith('.gz') else open
        return opener(path, 'rt', encoding='utf-8')
    count = 0
    with stream(left) as a, stream(right) as b:
        for count, (x, y) in enumerate(zip_longest(a, b), 1):
            if x is None or y is None or json.loads(x) != json.loads(y):
                raise ValueError(f'JSONL mismatch at row {count}: {left} vs {right}')
    return dict(rows=count, structured_equal=True, reference_sha256=sha(left), fresh_sha256=sha(right))


def selections(path):
    pattern = re.compile(r'^([0-9.eE+-]+) (.+) \(f_true: (\d+), f_false: (\d+), s_true: (\d+), s_false: (\d+)\)$', re.M)
    return [dict(importance=float(m[0]), predicate=m[1],
                 ft=int(m[2]), ff=int(m[3]), st=int(m[4]), sf=int(m[5]))
            for m in pattern.findall(Path(path).read_text(encoding='utf-8'))]


def compare_run(reference, fresh, observations=True):
    result = {}
    for file in ('predicates.json', 'groups.json', 'summary.json'):
        if read(reference / file) != read(fresh / file):
            raise ValueError(f'Fresh/reference mismatch: {file} in {fresh}')
        result[file] = 'identical'
    if selections(reference / 'isolation.log') != selections(fresh / 'isolation.log'):
        raise ValueError(f'Selected predicates/counts/scores changed: {fresh}')
    result['selection_rounds'] = len(selections(fresh / 'isolation.log'))
    result['selection_predicates_counts_scores_identical'] = True
    if observations:
        old_meta, new_meta = read(reference / 'metadata.json'), read(fresh / 'metadata.json')
        result['all_predicate_states'] = compare_jsonl(reference / old_meta['observations_file'],
                                                      fresh / new_meta['observations_file'])
        result['cohort'] = compare_jsonl(reference / 'cohort.jsonl', fresh / 'cohort.jsonl')
    return result


def reference_maxima(path, site_observed=False):
    """Independent array counts/formula checks for every candidate at every round."""
    catalog = read(path / 'predicates.json')
    summary = read(path / 'summary.json')
    shape = (summary['selected'], len(catalog))
    truth, observed = np.zeros(shape, dtype=bool), np.zeros(shape, dtype=bool)
    successful = np.zeros(shape[0], dtype=bool)
    names = []
    meta = read(path / 'metadata.json')
    opener = gzip.open if meta['observations_file'].endswith('.gz') else open
    with opener(path / meta['observations_file'], 'rt', encoding='utf-8') as stream:
        for i, line in enumerate(stream):
            row = json.loads(line)
            names.append(row['name'])
            successful[i] = row['successful']
            truth[i, row['true']] = True
            if row['observed'] == 'all':
                observed[i] = True
            else:
                observed[i, row['observed']] = True
    if len(names) != shape[0] or len(set(names)) != len(names) or np.any(truth & ~observed):
        raise ValueError('Invalid replay observation inventory')
    if site_observed:
        observed = np.repeat(truth.reshape(len(names), -1, 2).any(axis=2), 2, axis=1)
    remaining = ~successful
    st = truth[successful].sum(axis=0)
    sf = observed[successful].sum(axis=0) - st
    chosen_path = path.parent / 'pred-site-observed' if site_observed else path
    groups = read(chosen_path / 'groups.json')
    rounds = selections(chosen_path / 'isolation.log')
    if len(groups) != len(rounds):
        raise ValueError('Group/selection length differs')
    for rank, (chosen, group) in enumerate(zip(rounds, groups), 1):
        ft = truth[remaining].sum(axis=0)
        ff = observed[remaining].sum(axis=0) - ft
        total = int(remaining.sum())
        scores = []
        for j in np.flatnonzero(ft):
            a, b, c, d = map(int, (ft[j], ff[j], st[j], sf[j]))
            inc = a / (a + c) - (a + b) / (a + b + c + d)
            if inc > 0:
                imp = 0 if a == 1 or total == 1 else 2 / (1 / inc + math.log(total) / math.log(a))
                scores.append((imp, j))
        best = max(s for s, _ in scores)
        j = catalog.index(chosen['predicate'])
        if tuple(map(int, (ft[j], ff[j], st[j], sf[j]))) != tuple(chosen[k] for k in ('ft', 'ff', 'st', 'sf')):
            raise ValueError(f'Independent round counts differ at {rank}')
        if not math.isclose(best, chosen['importance'], rel_tol=0, abs_tol=1e-12):
            raise ValueError(f'Selection is not maximum Importance at {rank}')
        mask = remaining & truth[:, j]
        if set(np.asarray(names)[mask]) != set(group['members']):
            raise ValueError(f'Independent greedy membership differs at {rank}')
        remaining &= ~mask
    if set(np.asarray(names)[remaining]) != set(read(chosen_path / 'summary.json')['unassigned']):
        raise ValueError('Independent unassigned membership differs')
    return dict(rounds=len(rounds), candidates=len(catalog), all_maxima_and_counts_verified=True,
                membership_and_unassigned_verified=True)


def verify_category_scores(labels, groups, saved_csv, variant=None):
    rows = [json.loads(line) for line in labels.open(encoding='utf-8')]
    by_id = {f"run_{r['run']}/iter_{r['iteration']:05d}": r for r in rows}
    categories = sorted({label for row in rows for label in row['root_cause_labels']})
    complete = {name for name, row in by_id.items()
                if row['review_status'] in ('confirmed', 'supported', 'not_applicable')}
    positives = {label: {name for name, row in by_id.items() if label in row['root_cause_labels']}
                 for label in categories}
    with saved_csv.open(encoding='utf-8', newline='') as stream:
        saved = {(int(row['rank']), row['label']): row for row in csv.DictReader(stream)
                 if row['axis'] == 'diagnosis' and row['scope'] == 'assigned_group'
                 and (variant is None or row.get('variant') == variant)}
    output = []
    for rank, group in enumerate(read(groups), 1):
        assigned = set(group['members'])
        for label in categories:
            pos = positives[label]
            known = complete | pos
            tp, fp = len(assigned & pos), len((assigned & known) - pos)
            fn, tn = len(pos - assigned), len(known - pos - assigned)
            unknown, unknown_selected = len(by_id.keys() - known), len(assigned - known)
            fresh = dict(TP=tp, FP=fp, FN=fn, TN=tn, support=len(pos),
                         unknown=unknown, unknown_selected=unknown_selected,
                         precision=tp/(tp+fp) if tp+fp else None,
                         recall=tp/len(pos) if pos else None,
                         f1=2*tp/(2*tp+fp+fn) if pos else None,
                         f0_5=1.25*tp/(1.25*tp+fp+.25*fn) if pos else None)
            old = saved.pop((rank, label))
            for key, value in fresh.items():
                expected = None if old[key] == '' else float(old[key])
                if not ((value is None and expected is None) or
                        (value is not None and expected is not None and
                         math.isclose(value, expected, rel_tol=0, abs_tol=1e-12))):
                    raise ValueError(f'Category metric differs: {rank}, {label}, {key}')
            output.append(dict(rank=rank, label=label, **fresh))
    if saved:
        raise ValueError('Unverified saved score rows remain')
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--audit', type=Path, required=True)
    parser.add_argument('--raw-parent', type=Path, required=True)
    parser.add_argument('--reference', type=Path, required=True)
    parser.add_argument('--workers', type=int, default=6)
    args = parser.parse_args()
    out, ref = args.audit.resolve(), args.reference.resolve()
    raw = args.raw_parent.resolve() / 'isolation_local_events_run_1'
    report_path = out / 'verification.json'
    if report_path.exists() or read(out / 'archive-verification.json')['status'] != 'passed':
        raise ValueError('Require passed archive verification and fresh workflow output')
    result = dict(status='running', started_at=datetime.now(timezone.utc).isoformat(),
                  command=sys.argv, original_cases=24968, supplemental_cases_used=0,
                  stages=[], checks={})
    save(report_path, result)
    started = time.monotonic()

    def run(label, command):
        entry = dict(stage=label, command=list(map(str, command)),
                     started_at=datetime.now(timezone.utc).isoformat(), status='running')
        result['stages'].append(entry)
        save(report_path, result)
        print(f'Starting {label}', flush=True)
        log_path = out / f'{label}.log'
        with log_path.open('w', encoding='utf-8') as log:
            process = subprocess.Popen(entry['command'], cwd=ROOT, stdout=log, stderr=subprocess.STDOUT)
            while process.poll() is None:
                time.sleep(5)
                elapsed = time.monotonic() - started
                if int(elapsed) % 30 < 5:
                    tail = log_path.read_text(encoding='utf-8', errors='replace').splitlines()[-1:]
                    print(f'{label}: {tail[0] if tail else "running"}', flush=True)
        entry.update(exit_code=process.returncode, completed_at=datetime.now(timezone.utc).isoformat(),
                     status='passed' if process.returncode == 0 else 'failed')
        save(report_path, result)
        if process.returncode:
            raise RuntimeError(f'{label} failed; see {log_path}')

    try:
        original_iso = ref / 'read-decode-one-comparison-20260916/run'
        original_pred = ref / 'pred-comparison-20260916-full'
        # Verify relocated instrumented sources against the original 33-file audit.
        provenance = read(original_pred / 'input-verification.json')
        old_raw = PureWindowsPath(read(original_iso / 'metadata.json')['data_dir']).parent
        for key, info in provenance['sources'].items():
            relative = PureWindowsPath(info['path']).relative_to(old_raw)
            source = raw.joinpath(*relative.parts)
            if sha(source) != info['sha256']:
                raise ValueError(f'Instrumented source mismatch: {key}')
        result['checks']['instrumented_sources'] = dict(files=len(provenance['sources']), all_hashes_match=True)
        run('labels', [sys.executable, '-B', ROOT/'scripts/label_redisraft_directory.py',
            '--input', raw/'run', '--out', out/'labels', '--expected-count', '24968', '--run-id', '0',
            '--iterations-file', out/'historical-iterations.json'])
        result['checks']['labels'] = compare_jsonl(original_iso/'labels.jsonl', out/'labels/scenarios.jsonl')
        labels = out / 'labels/scenarios.jsonl'
        validation = out / 'validation.json'
        shutil.copyfile(ref/'validation.json', validation)
        common = [sys.executable, '-B', ROOT/'scripts/redisraft_isolation.py',
                  '--data-dir', raw/'run', '--labels', labels, '--save-observations', '--progress-every', '1000']
        pred = out / 'pred-comparison-20260916-full/pred-current'
        run('pred-from-raw', [*common, '--out', pred, '--workers', str(args.workers), '--baseline',
                             '--pred-manifest', original_pred/'predicates-manifest.json'])
        result['checks']['pred_current'] = compare_run(original_pred/'pred-current', pred)
        helper = load_module('redisraft_raw_rq2_helpers', ROOT/'results/redisraft-rq2-fresh-20260913/analyze.py')
        helper.site_replay(helper.load_run(pred), pred.parent/'pred-site-observed')
        site = pred.parent / 'pred-site-observed'
        for file in ('groups.json', 'summary.json'):
            if read(site/file) != read(original_pred/'pred-site-observed'/file):
                raise ValueError(f'Site-observed PRED differs: {file}')
        if selections(site/'isolation.log') != selections(original_pred/'pred-site-observed/isolation.log'):
            raise ValueError('Site-observed selected predicates/counts/scores differ')
        result['checks']['pred_site_observed'] = reference_maxima(pred, site_observed=True)
        iso = out / 'read-decode-one-comparison-20260916/run'
        save(report_path, result)
        run('isolation-from-raw', [*common, '--out', iso, '--workers', str(args.workers), '--receiver',
            '--receipt-validation', validation, '--local-events', 'read-decode', '--max-comparisons', '1',
            '--observations-gzip'])
        result['checks']['isolation'] = compare_run(original_iso, iso)
        result['checks']['independent_isolation_maxima'] = reference_maxima(iso)
        result['checks']['independent_pred_current_maxima'] = reference_maxima(pred)
        all_scores = []
        for label, groups, source_csv, variant in (
            ('ISOLATION', iso/'groups.json', ref/'read-decode-one-comparison-20260916/analysis/selected-scores.csv', None),
            ('PRED site observed', site/'groups.json', original_pred/'analysis/selected-scores.csv', 'pred-site-observed')):
            scores = verify_category_scores(labels, groups, source_csv, variant)
            all_scores.extend(dict(method=label, **row) for row in scores)
        with (out/'verified-category-scores.csv').open('w', encoding='utf-8', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=list(all_scores[0]))
            writer.writeheader()
            writer.writerows(all_scores)
        result['checks']['per_category_scores'] = dict(rows=len(all_scores), all_saved_counts_and_metrics_match=True)
        # Independent occurrence-pair witness reference, rerun on the restored raw data.
        sample_dir = out / 'independent-raw-witnesses'
        sample_dir.mkdir()
        audit_code = ROOT / 'results/redisraft-submission-audit-20260918'
        sys.path.insert(0, str(audit_code))
        witness = load_module('redisraft_fresh_raw_witnesses', audit_code/'raw_check.py')
        witness.BASE, witness.OUT = out, sample_dir
        with (out/'independent-raw-witnesses.log').open('w', encoding='utf-8') as log, redirect_stdout(log):
            witness.main()
        sample = read(sample_dir/'raw-check.json')
        result['checks']['independent_raw_witnesses'] = {k: sample[k] for k in
            ('status', 'cases', 'selected_predicate_evaluations')}
        result.update(status='passed', completed_at=datetime.now(timezone.utc).isoformat(),
                      elapsed_seconds=time.monotonic()-started)
        save(report_path, result)
        print(json.dumps(result, indent=2), flush=True)
    except BaseException as error:
        result.update(status='failed', error=repr(error), elapsed_seconds=time.monotonic()-started)
        save(report_path, result)
        raise


if __name__ == '__main__':
    main()
