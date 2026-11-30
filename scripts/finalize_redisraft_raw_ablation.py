"""Verify and package completed raw RedisRaft RQ3 results; never run PRED."""
import argparse
import csv
from datetime import datetime, timezone
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.run_redisraft_ablation_study import save, sha, jsonl
from src.analysis.ablation_redisraft import build_context
from src.protocols.redisraft_local_v5 import read_local_events, project_local_events


def csv_file(path, rows):
    with path.open('x', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def uncompressed_sha(path):
    with gzip.open(path, 'rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def finalize(run, observation_reference):
    metadata = json.loads((run/'metadata.json').read_bytes())
    if metadata['status'] != 'complete' or metadata['input_mode'] != 'raw_schema5_recordings' or metadata['smoke']:
        raise ValueError('Require a complete full raw-data study')
    receipt_path = run/'raw-reproduction-verification.json'
    if receipt_path.exists():
        raise FileExistsError(receipt_path)
    config = json.loads((run/'config.json').read_bytes())
    summary = json.loads((run/'summary.json').read_bytes())
    comparison = json.loads((run/'historical-comparison.json').read_bytes())
    if not comparison['passed']:
        raise ValueError('Historical result comparison failed')
    fresh_digest = uncompressed_sha(run/metadata['observations_file'])
    original_digest = uncompressed_sha(observation_reference)
    if fresh_digest != original_digest:
        raise ValueError('Raw-recomputed observation bytes differ from the historical observation source')
    _, contexts = build_context(config)
    audit = ROOT/'results/redisraft-submission-audit-20260918'
    sys.path.insert(0, str(audit))
    spec = importlib.util.spec_from_file_location('rq3_raw_pair_reference', audit/'raw_check.py')
    reference = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(reference)
    rows = {f"run_{r['run']}/iter_{r['iteration']:05d}": r for r in jsonl(ROOT/config['labels_file'])}
    hashes = json.loads((ROOT/config['receipt_validation_file']).read_bytes())['receipt_sha256']
    raw = (ROOT/config['raw_data_dir']).resolve()
    witnesses = json.loads((run/'raw-event-witnesses.json').read_bytes())
    checked, covered = [], set()
    for i, witness in enumerate(witnesses, 1):
        row = rows[witness['execution']]
        streams = project_local_events(read_local_events(raw/'0'/f"tlc_{row['iteration']}.receipts",
            row['iteration'], hashes[str(row['iteration'])]), 'read-decode')
        base, tolerance = witness['predicate'].rsplit(' > ', 1)
        pred = contexts[witness['view']]['by_name'][base.strip('"')]
        observed, true, examples = reference.witness(streams, pred, int(tolerance))
        if not observed or not true:
            raise ValueError(f'Independent witness failed: {witness["view"]}/{witness["rank"]}')
        if witness['role'] == 'assigned_failure':
            covered.add((witness['view'], witness['rank']))
        # Confirm exported raw row references point to literal source rows.
        for pair in witness['pairs']:
            for side in ('left', 'right'):
                item = pair[side]
                with Path(item['source_file']).open(encoding='utf-8') as stream:
                    for number, line in enumerate(stream, 1):
                        if number == item['source_line']:
                            actual = json.loads(line)
                            break
                    else:
                        raise ValueError('Witness row reference is outside the file')
                if actual != item['raw_event']:
                    raise ValueError('Witness source row differs')
        checked.append(dict(view=witness['view'],rank=witness['rank'],execution=witness['execution'],
                            role=witness['role'],observed=observed,true=true,examples=examples))
        if i % 20 == 0:
            print(f'Independent raw witness checks: {i}/{len(witnesses)}', flush=True)
    results = {view['name']: json.loads((run/f"{view['name']}.json").read_bytes()) for view in config['views']}
    expected = {(view,g['rank']) for view,result in results.items() for g in result['selection']['groups']}
    if covered != expected:
        raise ValueError('Not every selected round has an assigned raw witness')
    save(run/'independent-raw-witness-verification.json',dict(status='passed',checks=checked,
        selected_rounds_covered=len(covered), witness_roles_checked=len(checked),
        method='Independent occurrence-pair comparison; production parser reused; source rows checked literally'))
    display = {v['name']:v.get('display_name',v['name']) for v in config['views']}
    # Reuse existing full category names, never replace categories with numeric codes.
    names = {
        'model_fuzz_appendentries_deserialization_failure':'Harness AppendEntries deserialization failure',
        'model_fuzz_http_handler_lifecycle_failure':'Harness HTTP handler lifecycle failure',
        'model_fuzz_http_poll_memory_failure':'Harness HTTP polling memory failure',
        'model_fuzz_message_id_registry_concurrency_failure':'Harness message-ID registry concurrency failure',
        'model_fuzz_message_queue_mutex_corruption':'Harness message-queue mutex corruption',
        'process_heap_corruption_detected_by_allocator':'Heap corruption detected by allocator',
        'redis_crash_report_memory_test_failure':'Crash-report memory-test failure',
        'redis_crash_report_thread_shutdown_failure':'Crash-report thread-shutdown failure',
        'redisraft_appendentries_log_file_write_failure':'AppendEntries log-write failure',
        'redisraft_appendentries_receive_log_entry_decode_failure':'AppendEntries receive-side log-entry decoding failure',
        'redisraft_appendentries_send_log_entry_decode_failure':'AppendEntries send-side log-entry decoding failure',
        'redisraft_apply_log_entry_decode_failure':'Log-entry decoding failure during application',
        'redisraft_flush_error_assertion':'Flush-error assertion',
        'redisraft_info_log_entry_decode_failure':'INFO callback log-entry decoding failure',
        'redisraft_membership_node_allocation_failure':'Membership-node allocation failure',
        'redisraft_missing_membership_node_on_apply':'Missing membership node during application',
        'redisraft_peer_connection_state_failure':'Peer-connection state failure',
        'redisraft_persisted_log_entry_decode_failure_unknown_caller':'Persisted-log-entry decoding failure, caller unknown',
        'redisraft_post_restore_empty_log_index_failure':'Empty log after restoration',
        'redisraft_requestvote_last_log_entry_decode_failure':'RequestVote last-log-entry decoding failure',
        'redisraft_restore_log_entry_decode_failure':'Log-entry decoding failure during restoration',
        'redisraft_restore_membership_reconstruction_failure':'Membership reconstruction failure during restoration',
    }
    groups, all_scores, best, assignments = [], [], [], []
    cohort = json.loads((run/'cohort.json').read_bytes())
    failures = [r['id'] for r in cohort if not r['successful']]
    for view, result in results.items():
        by_id = {}
        for group in result['selection']['groups']:
            groups.append(dict(configuration=display[view],configuration_id=view,round=group['rank'],
                predicate=group['predicate'],assigned=len(group['assigned']),
                full_failure_matches=len(group['all_failure_hits']),successful_matches=group['successful_true'],
                failure_false=group['failure_false'],successful_false=group['successful_false'],
                increase=group['increase'],importance=group['importance']))
            by_id.update({name:group for name in group['assigned']})
        for name in failures:
            group = by_id.get(name)
            assignments.append(dict(configuration=display[view],configuration_id=view,execution=name,
                round=group['rank'] if group else '',predicate=group['predicate'] if group else ''))
        all_scores.extend(dict(configuration=display[view],failure_category=names[row['label']],**row)
                          for row in result['scores']['per_group'])
        best.extend(dict(configuration=display[view],failure_category=names[label],**row)
                    for label,row in result['scores']['best'].items())
    csv_file(run/'selected-predicates.csv',groups)
    csv_file(run/'all-category-scores.csv',all_scores)
    csv_file(run/'best-category-scores.csv',best)
    csv_file(run/'failure-assignments.csv',assignments)
    receipt = dict(status='passed',completed_at=datetime.now(timezone.utc).isoformat(),
        command=sys.argv,finalizer_sha256=sha(Path(__file__)),input_mode=metadata['input_mode'],
        historical_results=comparison,uncompressed_observations_identical=True,
        uncompressed_sha256=fresh_digest,observations_reference_used_only_after_selection=str(observation_reference),
        selected_rounds=len(groups),all_group_category_score_rows=len(all_scores),
        best_group_rows=len(best),failure_assignment_rows=len(assignments),
        raw_witness_roles_independently_verified=len(checked),raw_round_witnesses_covered=len(covered))
    save(receipt_path,receipt)
    # The shared reporter has a PBFT-specific ordering sentence. Correct only
    # that prose in this raw RedisRaft output, with explicit postprocess hashes.
    shared_report = run/'report/REPORT.md'
    original_text = shared_report.read_text(encoding='utf-8')
    old_sentence = '- Send-position reconstruction is inferred receipt and does not prove processing order.'
    revised_text = original_text.replace(old_sentence,
        '- Raw schema-5 sequence records serialized network/local handoff order; it does not prove completed message handling.')
    if revised_text != original_text:
        before_report_hash = sha(shared_report)
        shared_report.write_text(revised_text,encoding='utf-8')
        report_receipt = json.loads((run/'report/verification.json').read_bytes())
        report_receipt['raw_ordering_prose_postprocess'] = dict(
            before_sha256=before_report_hash,after_sha256=sha(shared_report),
            finalizer_sha256=sha(Path(__file__)),scores_and_tables_unchanged=True)
        save(run/'report/verification.json',report_receipt)
    lines = ['# RedisRaft RQ3 rerun from raw recordings','', '**Status: passed.**','',
        'All three configurations were recomputed from the restored original schema-5 recordings. '
        'The original 24,968 executions, including 2,618 failures, 22 overlapping labels and one-comparison bound were retained. '
        'Supplemental cases, run 2 and PRED were not used.','',
        '| Configuration | Groups | Assigned failures | Unassigned failures | Matches previous results |',
        '|---|---:|---:|---:|---|']
    for view, stats in summary['configurations'].items():
        lines.append(f'| {display[view]} | {stats["groups"]} | {stats["assigned"]} | {stats["unassigned"]} | Yes, every result field |')
    lines += ['',f'All **{len(groups)} selected rounds**, **{len(all_scores):,} group/category score rows**, '
        f'**{len(best)} representative-group rows** and **{len(assignments):,} failure/view assignments** were retained. '
        'All three view JSON files are identical to their previous results.','',
        '## What was recomputed','',
        'Each raw execution was parsed and validated, then evaluated once with the full native predicate catalog. '
        'The freshly computed states were projected into the three candidate vocabularies without filtering their shared histories. '
        'Tests compare this projection with separate native evaluations. No previous observation file or selected group fed selection. '
        'Native Increase/Importance selection, greedy failure removal and earliest-round exact best-F1 reporting were preserved.','',
        'After selection, the historical observation file was read for verification only. '
        'The full newly generated observation contents are byte-identical after decompression; SHA256: '
        f'`{fresh_digest}`.','',
        f'Production ordinary-set ISOLATION independently reproduced all {len(groups)} bitset selection rounds. '
        f'Every selected round has a raw assigned-execution witness; {len(checked)} assigned/successful witness roles '
        'also pass independent occurrence-pair evaluation and literal file/line verification.','',
        '## Evidence','',
        '- `metadata.json`, `config.json`, `source/`: raw inputs, exact command, environment and source hashes.',
        '- `observations-from-raw.jsonl.gz`: fresh output of raw predicate evaluation.',
        '- View JSON files and `native-verification.json`: every selection, membership and score.',
        '- `selected-predicates.csv`: full chosen predicate for every round.',
        '- `all-category-scores.csv`, `best-category-scores.csv`: complete readable category tables.',
        '- `failure-assignments.csv`: all failure/view assignments, including unassigned cases.',
        '- `raw-event-witnesses.json`, `independent-raw-witness-verification.json`: raw event-pair evidence.',
        '- `historical-comparison.json`, `raw-reproduction-verification.json`: complete reproduction checks.',
        '- `report/`: independently validated standard tables, representative groups and pairwise changes.','',
        '## Interpretation','',
        'The raw replay reproduces the previous findings: restoration provides a focused empty-log effect hint, '
        'while adding read/decode events gives broad coverage of RequestVote decoding failures. '
        'Some smaller categories are absorbed into that broad group. '
        'The added events change available diagnostic relationships and the specificity of groups; '
        'these recorded associations do not establish a unique root cause. '
        'The ordering boundary is serialized handoff, not completed message handling.','']
    (run/'RAW-REPORT.md').write_text('\n'.join(lines),encoding='utf-8')
    # Preserve executing finalizer and the independent reference along with native snapshots.
    for path in (Path(__file__),audit/'raw_check.py',audit/'audit.py',
                 ROOT/'configs/redisraft-rq3-raw-ablation.json',
                 ROOT/'tests/test_redisraft_raw_ablation.py',
                 ROOT/'tmp/check_raw_rq3_projection_20261025.py'):
        target=run/'source'/path.relative_to(ROOT)
        target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(path,target)
    included = sorted(p for p in run.rglob('*') if p.is_file() and
        p.name not in (metadata['observations_file'],'compact-evidence.zip','compact-payload-manifest.json','compact-evidence.json'))
    payloads={p.relative_to(run).as_posix():dict(bytes=p.stat().st_size,sha256=sha(p)) for p in included}
    save(run/'compact-payload-manifest.json',payloads)
    archive=run/'compact-evidence.zip'
    with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in [*included,run/'compact-payload-manifest.json']:z.write(p,p.relative_to(run).as_posix())
    with zipfile.ZipFile(archive) as z:
        if z.testzip() is not None:raise ValueError('Evidence archive CRC failure')
        for name,expected in payloads.items():
            with z.open(name) as stream:
                if hashlib.file_digest(stream,'sha256').hexdigest()!=expected['sha256']:
                    raise ValueError(f'Evidence payload mismatch: {name}')
    save(run/'compact-evidence.json',dict(status='verified',sha256=sha(archive),bytes=archive.stat().st_size,
        payloads=len(payloads),raw_dataset_included=False,duplicate_observation_output_included=False))
    print(json.dumps(receipt,indent=2),flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run',type=Path,required=True)
    parser.add_argument('--observation-reference',type=Path,required=True)
    args=parser.parse_args()
    finalize(args.run.resolve(),args.observation_reference.resolve())
