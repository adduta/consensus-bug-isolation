"""Compare saved scheduler features with raw PRED occurrence features, runs 2/5 only.

Run with python -m scripts.compare_redisraft_pred --out <fresh-directory>.
Use --limit-per-campaign 10 for a smoke test. No archives are extracted or modified.
"""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import platform
import subprocess
import sys
import tarfile
import time

from scripts.rq2_evaluate import evaluate, feature_rows
from src.analysis.redisraft_grammar import SchedulerGrammar
from src.protocols.redisraft_evidence import pred_features


CAMPAIGNS = ('run_2', 'run_5')


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def write(path, value):
    path.write_text(json.dumps(value, indent=2), encoding='utf-8')


def select_rows(path, limit=None):
    rows, counts = [], Counter()
    for row in feature_rows(path):
        if row['campaign'] not in CAMPAIGNS:
            continue
        if not row['primary_eligible']:
            continue
        if limit is not None and counts[row['campaign']] >= limit:
            continue
        rows.append(row)
        counts[row['campaign']] += 1
    if set(counts) != set(CAMPAIGNS) or len({r['id'] for r in rows}) != len(rows):
        raise ValueError('Missing campaign or duplicate selected ID')
    return rows


def verify_groups(folder, rows):
    expected = {r['id'] for r in rows if r['outcome'] == 'observed_target_crash'}
    result = read(folder/'isolation-groups.json')
    assigned = [i for g in result['groups'] for i in g['assigned']]
    all_ids = assigned + result['unassigned']
    if len(all_ids) != len(set(all_ids)) or set(all_ids) != expected:
        raise ValueError('Group coverage or disjointness failure')
    if set(read(folder/'cohort.json')) != {r['id'] for r in rows}:
        raise ValueError('Evaluation cohort mismatch')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, default=Path('results/redisraft-two-comparisons-2026-09-06/data'))
    parser.add_argument('--audit', type=Path, default=Path('redisraft/results/audit-v2'))
    parser.add_argument('--archives', type=Path, default=Path('redisraft'))
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--limit-per-campaign', type=int)
    args = parser.parse_args()
    if args.limit_per_campaign is not None and args.limit_per_campaign < 1:
        parser.error('--limit-per-campaign must be positive')
    args.out.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    meta = dict(command=[sys.executable, '-m', 'scripts.compare_redisraft_pred', *sys.argv[1:]],
        started_at=datetime.now(timezone.utc).isoformat(), python=platform.python_version(),
        platform=platform.platform(), machine=platform.node(), campaigns=list(CAMPAIGNS),
        commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
        branch=subprocess.check_output(['git', 'branch', '--show-current'], text=True).strip(),
        repetitions=1, seed=None, limit_per_campaign=args.limit_per_campaign,
        policy='Reuse verified saved scheduler observations; freshly parse raw PRED logs; rerun identical ISOLATION grouping on matched cohorts.',
        status='running', hashes={}, steps={})
    status = subprocess.check_output(['git', 'status', '--porcelain'], text=True)
    meta['git_dirty'] = bool(status.strip())
    (args.out/'git-status-before.txt').write_text(status, encoding='utf-8')
    write(args.out/'metadata.json', meta)
    try:
        source_meta = read(args.data/'metadata.json')
        if 'completed' not in source_meta:
            raise ValueError('Incomplete saved features')
        names = source_meta['grammar']
        if names != SchedulerGrammar(source_meta['max_comparisons']).names:
            raise ValueError('Saved/current grammar mismatch')
        meta['source_differences'] = {}
        for name, digest in source_meta['sources'].items():
            if sha(Path(name)) != digest:
                # Evidence labels are frozen in the hashed manifest. This module
                # does not compute scheduler observations; validate those below.
                if Path(name).name != 'redisraft_evidence.py':
                    raise ValueError('Feature source changed: '+name)
                meta['source_differences'][name] = dict(saved=digest, current=sha(Path(name)),
                    policy='Keep saved audit labels; fresh PRED parsing and raw scheduler spot checks.')
        inputs = [args.data/name for name in ('metadata.json', 'manifest.jsonl', 'features.jsonl')]
        inputs += [Path(__file__), Path('scripts/rq2_evaluate.py'), Path('src/analysis/group_quality.py'),
                   Path('src/analysis/fault_localization.py'), Path('src/protocols/redisraft_evidence.py')]
        meta['hashes'] = {str(p): sha(p) for p in inputs}
        rows = select_rows(args.data/'manifest.jsonl', args.limit_per_campaign)
        by_id = {r['id']: r for r in rows}
        write(args.out/'selection.json', sorted(by_id))
        with (args.out/'manifest.jsonl').open('w', encoding='utf-8') as stream:
            for row in rows:
                stream.write(json.dumps(row)+'\n')
        seen = set()
        check_ids = {r['id'] for c in CAMPAIGNS for r in [r for r in rows if r['campaign'] == c][:3]}
        check_features = {}
        with (args.out/'scheduler-features.jsonl').open('w', encoding='utf-8') as stream:
            for f in feature_rows(args.data/'features.jsonl'):
                if f['id'] not in by_id:
                    continue
                if f['id'] in seen or f['successful'] != (by_id[f['id']]['outcome'] == 'no_observed_target_failure'):
                    raise ValueError('Invalid saved feature join')
                if not set(f['true']) <= set(f['observed']) <= set(range(len(names))):
                    raise ValueError('Invalid saved feature values')
                seen.add(f['id'])
                if f['id'] in check_ids:
                    check_features[f['id']] = f
                stream.write(json.dumps(f)+'\n')
        if seen != set(by_id):
            raise ValueError('Missing saved feature')
        manifests = [read(args.audit/f'{campaign}_predicates.json')['predicates'] for campaign in CAMPAIGNS]
        if manifests[0] != manifests[1]:
            raise ValueError('PRED manifests differ')
        manifest = manifests[0]
        pred_names = sorted(f"PRED {p['kind']} {p['file']}:{p['line']}:{p['column']} {v}"
                            for p in manifest for v in (0, 1))
        if len(set(pred_names)) != len(pred_names):
            raise ValueError('Duplicate PRED names')
        pred_index = {name: i for i, name in enumerate(pred_names)}
        write(args.out/'pred-manifest.json', manifest)
        write(args.out/'scheduler-grammar.json', names)
        write(args.out/'pred-grammar.json', pred_names)
        missing_pred, parsed, checked = [], set(), set()
        grammar = SchedulerGrammar(source_meta['max_comparisons'])
        with (args.out/'pred-features.jsonl').open('w', encoding='utf-8') as stream:
            for campaign in CAMPAIGNS:
                tick = time.monotonic()
                archive = args.archives/f'{campaign}.tar.gz'
                digest = sha(archive)
                selected = {r['available']['log']['member']: r for r in rows if r['campaign'] == campaign}
                traces = {r['available']['trace.json']['member']: r for r in selected.values() if r['id'] in check_ids}
                if any(r['archive_sha256'] != digest for r in selected.values()):
                    raise ValueError('Archive hash mismatch')
                meta['hashes'][str(archive)] = digest
                meta['hashes'][str(args.audit/f'{campaign}_predicates.json')] = sha(args.audit/f'{campaign}_predicates.json')
                count = 0
                with tarfile.open(archive, 'r|gz') as tar:
                    for member in tar:
                        if member.name in traces:
                            row = traces[member.name]
                            raw = tar.extractfile(member).read()
                            if hashlib.sha256(raw).hexdigest() != row['available']['trace.json']['sha256']:
                                raise ValueError('Trace hash mismatch')
                            truth, observed = grammar.evaluate(json.loads(raw)['event_trace']['Events'])
                            expected = check_features[row['id']]
                            if truth != {names[i] for i in expected['true']} or observed != {names[i] for i in expected['observed']}:
                                raise ValueError('Fresh scheduler feature mismatch')
                            checked.add(row['id'])
                        if member.name not in selected:
                            continue
                        row = selected[member.name]
                        raw = tar.extractfile(member).read()
                        if row['id'] in parsed or hashlib.sha256(raw).hexdigest() != row['available']['log']['sha256']:
                            raise ValueError('Duplicate log or raw log hash mismatch')
                        truth, unknown = pred_features(raw, manifest)
                        if unknown:
                            raise ValueError(f'Unknown PRED sites in {row["id"]}: {unknown}')
                        parsed.add(row['id'])
                        if not truth:
                            missing_pred.append(row['id'])
                        else:
                            stream.write(json.dumps(dict(id=row['id'],
                                successful=row['outcome'] == 'no_observed_target_failure',
                                true=sorted(pred_index[n] for n in truth), observed=list(range(len(pred_names))),
                                event_count=row['event_count'], message_count=row['message_count']))+'\n')
                        count += 1
                        if count % 5000 == 0:
                            print(campaign, count, 'PRED logs', flush=True)
                meta['steps'][campaign] = dict(logs=count, seconds=time.monotonic()-tick)
                write(args.out/'metadata.json', meta)
                print(campaign, 'PRED complete', count, flush=True)
        if parsed != set(by_id):
            raise ValueError('Missing raw logs')
        if checked != check_ids:
            raise ValueError('Missing raw scheduler checks')
        meta['raw_scheduler_checks'] = sorted(checked)
        write(args.out/'missing-pred.json', missing_pred)
        missing = set(missing_pred)
        common = [r for r in rows if r['id'] not in missing]
        counts = Counter(label for r in common for label in r['families'] if label != 'unclassified')
        targets = sorted(label for label, count in counts.items() if count >= 200)
        summary = dict(selected=len(rows), matched=len(common), missing_pred=len(missing),
            symptom_memberships=dict(counts), frequent_targets=targets,
            scheduler_predicates=len(names), pred_conditions=len(manifest), pred_features=len(pred_names), variants={})
        variants = [('pooled', common)] + [(c, [r for r in common if r['campaign'] == c]) for c in CAMPAIGNS]
        for variant, cohort in variants:
            summary['variants'][variant] = {}
            for method, filename, grammar in [('scheduler', 'scheduler-features.jsonl', names), ('pred', 'pred-features.jsonl', pred_names)]:
                print('Grouping', variant, method, len(cohort), flush=True)
                tick = time.monotonic()
                folder = args.out/variant/method
                scores = evaluate(cohort, args.out/filename, grammar, folder, targets)
                verify_groups(folder, cohort)
                summary['variants'][variant][method] = scores['isolation']
                meta['steps'][variant+'/'+method] = dict(seconds=time.monotonic()-tick)
            # Size comparators must be identical, checking matched outcomes and cohorts.
            for comparator in ('event_count', 'message_count'):
                if read(args.out/variant/'scheduler'/f'{comparator}-groups.json') != read(args.out/variant/'pred'/f'{comparator}-groups.json'):
                    raise ValueError('Matched size comparators differ')
        write(args.out/'summary.json', summary)
        meta['status'] = 'complete'
        print(json.dumps(summary, indent=2), flush=True)
    except Exception as error:
        meta['status'] = 'failed'
        meta['error'] = repr(error)
        raise
    finally:
        meta['seconds'] = time.monotonic()-started
        meta['finished_at'] = datetime.now(timezone.utc).isoformat()
        write(args.out/'metadata.json', meta)


if __name__ == '__main__':
    main()
