"""Freeze completed, structurally valid schema-v4 scenarios without changing labels."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import shutil
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from src.protocols.redisraft_evidence import feedback_errors
from src.protocols.redisraft_local_events import LocalState, read_local_events
from scripts.label_redisraft import FAIL

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw', type=Path, required=True, help='Pilot folder containing config.json and run/')
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--limit', type=int, help='Explicit live snapshot for a pipeline smoke test')
    args = parser.parse_args()
    raw = args.raw.resolve()
    collection = json.loads((raw/'config.json').read_text())
    user_stopped = ((raw/'user-stop-request.json').is_file() and 'finished_at' in collection
        and collection.get('error') == "RuntimeError('Fuzzer exited before time budget: 0')"
        and (raw/'run/_run.log').read_text(encoding='utf-8',errors='replace').rstrip().endswith('Completed.'))
    if args.limit is None and collection['status'] != 'collected_pending_validation' and not user_stopped:
        raise ValueError('Full cohort preparation requires completed collection')
    if args.limit is not None and args.limit < 1:
        raise ValueError('limit must be positive')
    source = raw/'run'
    ids = sorted({int(re.match(r'tlc_(\d+)', p.name)[1]) for p in (source/'0').iterdir()
                  if re.match(r'tlc_\d+', p.name)})
    if args.limit is not None:
        # Live smoke selects only fully written bundles; the final audit includes
        # every attempted ID and reports startup/interruption exclusions.
        ids = [i for i in ids if all(p.is_file() for p in (
            source/'0'/f'tlc_{i}.log', source/'0'/f'tlc_{i}.status.json',
            source/'0'/f'tlc_{i}.messages.json', source/'tlc_traces'/f'tlc_{i}.json',
            source/'0'/f'tlc_{i}.receipts'/'manifest.json'))][:args.limit]
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    cohort = out/'cohort'
    (cohort/'0').mkdir(parents=True)
    (cohort/'tlc_traces').mkdir()
    ledger = []
    accepted = {}
    totals = Counter()
    presence = Counter()
    for iteration in ids:
        files = [source/'0'/f'tlc_{iteration}.{ext}' for ext in ('log', 'status.json', 'messages.json')]
        files.append(source/'tlc_traces'/f'tlc_{iteration}.json')
        inbox = source/'0'/f'tlc_{iteration}.receipts'
        reasons = []
        counts = Counter()
        hashes = {}
        raw_evidence = {}
        try:
            if files[1].is_file():
                status = json.loads(files[1].read_bytes())
                raw_evidence.update(status_success=status.get('success'), redis_bug=status.get('redis_bug'),
                                    execution_error=status.get('error'))
            if files[0].is_file():
                log_bytes = files[0].read_bytes()
                raw_evidence['log_failure_marker'] = bool(FAIL.search(log_bytes.decode('utf-8',errors='replace')))
            for path in files:
                if not path.is_file():
                    reasons.append('missing_'+path.name)
            if not (inbox/'manifest.json').is_file():
                reasons.append('missing_finalized_receipts')
            if not reasons:
                status = json.loads(files[1].read_bytes())
                trace = json.loads(files[3].read_bytes())
                reasons.extend(feedback_errors(status, trace, iteration))
                if b'RR_RECEIPT_ERROR' in files[0].read_bytes():
                    reasons.append('receipt_error_in_log')
                hashes = {p.name:sha(p) for p in inbox.glob('*.jsonl')}
                hashes['manifest.json'] = sha(inbox/'manifest.json')
                streams = read_local_events(inbox, iteration, hashes)
                for stream in streams.values():
                    for event in stream:
                        key = type(event).__name__
                        if isinstance(event, LocalState):
                            key += ':'+str(event.phase)
                        counts[key] += 1
        except (ValueError, KeyError, TypeError, OSError) as error:
            reasons.append(type(error).__name__+':'+str(error))
        if not reasons:
            for path in files:
                destination = cohort/path.relative_to(source)
                shutil.copyfile(path, destination)
                if sha(path) != sha(destination):
                    raise ValueError('Copy verification failed')
            destination = cohort/'0'/inbox.name
            shutil.copytree(inbox, destination)
            read_local_events(destination, iteration, hashes)
            accepted[str(iteration)] = hashes
            totals.update(counts)
            presence.update(counts.keys())
        ledger.append(dict(iteration=iteration, retained=not reasons, reasons=reasons,
                           event_counts=dict(counts), raw_evidence=raw_evidence))
    report = dict(status='complete', created_at=datetime.now(timezone.utc).isoformat(),
        raw=str(raw), collection_config_sha256=sha(raw/'config.json'),
        collection_config=collection, script_sha256=sha(Path(__file__)),
        user_requested_early_stop=user_stopped,
        label_source_sha256=sha(ROOT/'scripts/label_redisraft.py'),
        ranking_source_sha256=sha(ROOT/'src/analysis/fault_localization.py'),
        schema=4, requested=len(ids), retained=len(accepted), excluded=len(ids)-len(accepted),
        limit=args.limit, receipt_sha256=accepted, event_counts=dict(totals),
        scenarios_with_event=dict(presence), ledger=ledger)
    (out/'validation.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    shutil.copyfile(__file__, out/'prepare-source.py')
    print(json.dumps({k:report[k] for k in ('requested','retained','excluded','event_counts','scenarios_with_event')}, indent=2))
    if not accepted:
        raise ValueError('No eligible scenarios')

if __name__ == '__main__':
    main()
