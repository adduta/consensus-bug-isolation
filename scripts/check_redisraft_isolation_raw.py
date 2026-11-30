"""Finish the ISOLATION-only raw replay audit without running PRED."""
import argparse
from collections import Counter
import csv
from datetime import datetime, timezone
import gzip
import importlib.util
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.audit_redisraft_raw_rq2 import (
    compare_jsonl, compare_run, load_module, read, reference_maxima, save, sha,
    selections, verify_category_scores,
)
from src.analysis.cache import build_predicates
from src.protocols.redisraft_local_v5 import (
    LocalAugmentedProtocol, project_local_events, read_local_events,
)


def normalize_artifact_hashes(value):
    """Compare relative artifact keys across platform-specific separators."""
    if value is None:
        return None
    normalized = {}
    for path, digest in value.items():
        key = path.replace('\\', '/')
        if key in normalized:
            raise ValueError(f'Duplicate normalized artifact path: {key}')
        normalized[key] = digest
    return normalized


def independent_witnesses(reference, fresh, raw, labels, output):
    audit_dir = ROOT / 'results/redisraft-submission-audit-20260918'
    sys.path.insert(0, str(audit_dir))
    module = load_module('raw_isolation_pair_reference', audit_dir / 'raw_check.py')
    # Import only its occurrence-pair witness function; do not invoke the old
    # main(), which additionally checks PRED and is outside the current scope.
    sample = {r['name'] for r in read(audit_dir/'raw-check.json')['checked']}
    indexed_labels = {f"run_{r['run']}/iter_{r['iteration']:05d}": r
                      for r in map(json.loads, labels.open(encoding='utf-8'))}
    catalog = read(fresh / 'predicates.json')
    selected = selections(fresh / 'isolation.log')
    indices = [catalog.index(row['predicate']) for row in selected]
    saved = {}
    with gzip.open(fresh / 'observations.jsonl.gz', 'rt', encoding='utf-8') as stream:
        for line in stream:
            row = json.loads(line)
            if row['name'] in sample:
                saved[row['name']] = row
    if saved.keys() != sample:
        raise ValueError('Independent sample is missing an execution')
    objects = {str(p): p for p in build_predicates(LocalAugmentedProtocol(), max_assertions=1)[0]}
    hashes = read(reference / 'validation.json')['receipt_sha256']
    evidence = []
    for count, name in enumerate(sorted(sample), 1):
        row = indexed_labels[name]
        iteration = row['iteration']
        streams = project_local_events(read_local_events(raw/'0'/f'tlc_{iteration}.receipts',
            iteration, hashes[str(iteration)]), 'read-decode')
        checks = []
        for j, selected_row in zip(indices, selected):
            expression = selected_row['predicate']
            base, tolerance = expression.rsplit(' > ', 1)
            observed, true, examples = module.witness(streams, objects[base.strip('"')], int(tolerance))
            if observed != (j in saved[name]['observed']) or true != (j in saved[name]['true']):
                raise ValueError(f'Independent witness differs: {name}, {expression}')
            checks.append(dict(predicate=expression, observed=observed, true=true, examples=examples))
        evidence.append(dict(name=name, iteration=iteration, selected_predicate_checks=checks))
        if count % 25 == 0:
            print(f'Independent raw witness cases: {count}/{len(sample)}', flush=True)
    result = dict(status='passed', cases=len(evidence), selected_predicate_evaluations=len(evidence)*len(selected),
                  method='Independent occurrence-pair comparison on raw streams; production parser reused',
                  checked=evidence)
    save(output, result)
    return {k: v for k, v in result.items() if k != 'checked'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--audit', type=Path, required=True)
    parser.add_argument('--reference', type=Path, required=True)
    parser.add_argument('--raw-parent', type=Path, required=True)
    parser.add_argument('--receipt-name', default='isolation-verification.json')
    args = parser.parse_args()
    out, reference = args.audit.resolve(), args.reference.resolve()
    if Path(args.receipt_name).name != args.receipt_name:
        raise ValueError('Receipt name must be a filename, not a path')
    receipt = out / args.receipt_name
    if receipt.exists():
        raise FileExistsError(receipt)
    result = dict(status='running', scope='ISOLATION only; PRED not executed',
        command=sys.argv, python=sys.version,
        started_at=datetime.now(timezone.utc).isoformat(),
        reference=str(reference), raw_parent=str(args.raw_parent.resolve()),
        code_sha256={p: sha(ROOT/p) for p in (
            'scripts/check_redisraft_isolation_raw.py',
            'scripts/audit_redisraft_raw_rq2.py',
            'results/redisraft-submission-audit-20260918/raw_check.py')},
        archive_verification_sha256=sha(out/'archive-verification.json'), checks={})
    save(receipt, result)
    started = time.monotonic()
    try:
        archive = read(out/'archive-verification.json')
        if archive['status'] != 'passed':
            raise ValueError('Archive verification has not passed')
        result['checks']['archive'] = dict(files=archive['verified_files'],
            historical_artifact_hashes_matched=archive['historical_artifacts_matched'], status='passed')
        labels_meta = read(out/'labels-replayed/metadata.json')
        if labels_meta['status'] != 'completed':
            raise ValueError('Full independent label replay has not completed')
        labels = out/'labels-replayed/scenarios.jsonl'
        original = reference/'read-decode-one-comparison-20260916/run'
        fresh = out/'read-decode-one-comparison-20260916/run'
        if read(fresh/'metadata.json')['status'] != 'complete':
            raise ValueError('Native raw ISOLATION replay has not completed')
        result['checks']['labels'] = compare_jsonl(original/'labels.jsonl', labels)
        result['checks']['raw_isolation'] = compare_run(original, fresh)
        if read(original/'metrics.json') != read(fresh/'metrics.json'):
            raise ValueError('Native per-paper-ID confusion metrics differ')
        result['checks']['independent_maxima'] = reference_maxima(fresh)
        scores = verify_category_scores(labels, fresh/'groups.json',
            reference/'read-decode-one-comparison-20260916/analysis/selected-scores.csv')
        with (out/'verified-isolation-category-scores.csv').open('w', encoding='utf-8', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=list(scores[0]))
            writer.writeheader()
            writer.writerows(scores)
        result['checks']['category_scores'] = dict(rows=len(scores), all_counts_and_scores_match=True)
        # Independently rerun collection validation across all 25,000 attempts,
        # including the original exclusions, without adding supplemental cases.
        current = read(out/'local-event-validation/validation.json')
        old = read(reference/'collection-audit.json')
        for key in ('attempted', 'retained', 'excluded', 'event_counts', 'outcomes', 'contexts', 'harness_errors'):
            if current[key] != old[key]:
                raise ValueError(f'Collection validation differs: {key}')
        actual_cases = {r['iteration']: r for r in current['ledger']}
        for row in old['ledger']:
            actual = actual_cases[row['iteration']]
            for key in ('retained', 'event_counts', 'outcomes', 'contexts', 'sha256', 'artifact_sha256'):
                left, right = actual.get(key), row.get(key)
                if key == 'artifact_sha256':
                    left, right = normalize_artifact_hashes(left), normalize_artifact_hashes(right)
                if left != right:
                    raise ValueError(f'Per-case collection validation differs: {row["iteration"]}, {key}')
        result['checks']['local_events'] = {k: current[k] for k in
            ('attempted', 'retained', 'excluded', 'event_counts', 'outcomes', 'contexts')}
        result['checks']['local_events']['all_cases_match_historical_validation'] = True
        result['checks']['local_events']['artifact_path_comparison'] = (
            'Directory separators normalized to / only; artifact names and SHA256 values unchanged')
        result['checks']['local_events']['incomplete_operation_records'] = sum(
            len(r.get('incomplete_operations', [])) for r in current['ledger'] if r['retained'])
        result['checks']['local_events']['uninitialized_or_missing_lifetime_records'] = sum(
            len(r.get('uninitialized_or_missing_lifetimes', [])) for r in current['ledger'] if r['retained'])
        save(receipt, result)
        raw = args.raw_parent.resolve()/'isolation_local_events_run_1/run'
        result['checks']['independent_raw_witnesses'] = independent_witnesses(
            reference, fresh, raw, labels, out/'independent-isolation-witnesses.json')
        result.update(status='passed', completed_at=datetime.now(timezone.utc).isoformat(),
                      elapsed_seconds=time.monotonic()-started)
        save(receipt, result)
        summary = read(fresh/'summary.json')
        counts = result['checks']['local_events']['event_counts']
        event_rows = [
            '| Network message handoffs | ' + f"{counts['message_received']:,}" + ' |',
            *[f'| {name}, entry / return | {counts.get(name+":0", 0):,} / {counts.get(name+":1", 0):,} |'
              for name in ('LogRestore', 'LogRead', 'LogDecode')],
            f'| RestoreResult | {counts.get("RestoreResult:1", 0):,} |',
            f'| LogPersist / LogApply | {sum(v for k,v in counts.items() if k.startswith("LogPersist:")):,} / '
                f'{sum(v for k,v in counts.items() if k.startswith("LogApply:")):,} |',
        ]
        report = f'''# RedisRaft RQ2: verification from restored raw recordings

Status: **PASSED**, completed {result['completed_at']}.

The ISOLATION result was recomputed from the restored original run-1 recordings,
using the same 24,968 retained executions and frozen binary outcomes. Independent
relabelling from those raw logs also matches every original label record. The
32 later supplemental executions and run 2 are outside this historical replay.
PRED was not executed in this audit.

| Check | Result |
|---|---|
| Run-1 bundle payloads | All {archive['verified_files']:,} files match their inventory hashes |
| Historical raw artifact hashes | All {archive['historical_artifacts_matched']:,} match |
| Labels rederived from raw logs | All {result['checks']['labels']['rows']:,} records match |
| Predicate catalog | {summary['predicate_count']:,} definitions, identical |
| Raw-recomputed observations | Every true, false and unobserved state matches for all {summary['selected']:,} executions |
| Selected predicates and groups | All {summary['groups']} rounds, memberships, counts and scores match |
| Failed executions assigned | {summary['failed']:,}; {len(summary['unassigned'])} unassigned |
| Independent candidate-ranking check | Every selected round has maximum Importance with the recorded counts |
| Per-category evaluation | All {len(scores)} rows reproduce the saved confusion counts and P/R/F1/F0.5 |
| Independent raw pair witnesses | {result['checks']['independent_raw_witnesses']['cases']} cases; {result['checks']['independent_raw_witnesses']['selected_predicate_evaluations']} evaluations match |
| Original collection validation | All 25,000 attempts reproduce the 24,968 retained / 32 excluded split and event totals |

The following totals come from fresh structural validation of the retained raw
streams and match the original collection audit:

| Event family | Recorded events |
|---|---:|
{chr(10).join(event_rows)}

The validator checks schema 5, finalized manifests, file hashes, node/boot/PID
identity, contiguous receive sequences, process-start markers, event fields,
entry/return outcomes and read/decode call linkage. Incomplete calls and absent
uninitialized lifetime streams remain recorded explicitly under the original
policy; they are not silently converted into completed operations. The ordering
boundary is serialized network/local handoff, not completed handler execution.

These checks support reproducibility and computational consistency of the
reported ISOLATION results. Replaying the labeller establishes agreement with
the recorded diagnostic rules, not independent proof of underlying root causes.

## Reproduction and evidence

The restored immutable bundles and inventories are in `redisraft/local-events/`.
Original campaign extraction: `data/redisraft-local-events-restored-20261025/`.
Historical results remain in `results/redisraft-local-full-20260916-run1/`.

This audit directory contains:

- `archive-verification.json`: archive/payload/historical hash verification.
- `{receipt.name}`: machine-readable final comparisons.
- `read-decode-one-comparison-20260916/run/metadata.json`: exact raw ISOLATION command, environment and source hashes.
- `labels-replayed/metadata.json`: exact independent relabelling command and source hashes.
- `local-event-validation/validation.json`: full structural validation and exclusions.
- `verified-isolation-category-scores.csv`: all 110 verified per-category rows.
- `independent-isolation-witnesses.json`: raw occurrence-pair evidence.
- `local-event-examples.json`: file/line examples of the four local event families.
- `isolation-only-scope.json`: scope change excluding PRED; the earlier partial controller output is marked superseded.

Final comparison command, after the raw replay, labelling and collection validator
have completed in fresh directories:

```powershell
.venv/Scripts/python.exe -B scripts/check_redisraft_isolation_raw.py --audit results/redisraft-rq2-raw-verification-20261025 --reference results/redisraft-local-full-20260916-run1 --raw-parent data/redisraft-local-events-restored-20261025
```

The checker refuses to overwrite its final receipt. For an independent new run,
use fresh audit/extraction directories and the recorded generation commands.
The initial checker receipt remains as `isolation-verification.json`: it stopped
on `/` versus `\\` in relative artifact-map keys. The second comparison normalizes
only these separators; all file hashes, recordings and experiment results remain
unchanged. `--receipt-name isolation-verification-r2.json` preserves both attempts.
'''
        (out/'REPORT.md').write_text(report, encoding='utf-8')
        print(json.dumps(result, indent=2), flush=True)
    except BaseException as error:
        result.update(status='failed', error=repr(error), elapsed_seconds=time.monotonic()-started)
        save(receipt, result)
        raise


if __name__ == '__main__':
    main()
