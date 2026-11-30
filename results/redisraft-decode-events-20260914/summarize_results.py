"""Build the final compact result from verified saved outputs, without reranking."""
import csv
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path

BASE=Path(__file__).resolve().parent
PILOT=BASE/'pilot-20min'
DATA=PILOT/'processed'
read=lambda path:json.loads(path.read_text())
comparison=read(DATA/'analysis/comparison.json')
verification=read(DATA/'analysis/verification.json')
independent=read(DATA/'independent-verification/verification.json')
assert verification['status']==independent['status']=='passed'
validation=read(DATA/'validation.json')
scores=list(csv.DictReader((DATA/'analysis/selected-scores.csv').open()))
top_scores=[row for row in scores if row['rank']=='1' and row['scope']=='standalone_all_runs'
    and row['axis']=='diagnosis' and row['label'] in
    ('redisraft_post_restore_empty_log_index_failure',
     'redisraft_requestvote_last_log_entry_decode_failure','redisraft_restore_log_entry_decode_failure')]
files=[DATA/'analysis/comparison.json',DATA/'analysis/selected-scores.csv',DATA/'analysis/verification.json',
       DATA/'independent-verification/verification.json',DATA/'independent-verification/selected-local-witnesses.json',
       DATA/'validation.json',DATA/'labels/scenarios.jsonl',BASE/'verify_results.py',Path(__file__)]
report=dict(status='complete',created_at=datetime.now(timezone.utc).isoformat(),
    collection_seconds=read(PILOT/'config.json')['stop_elapsed_seconds'],attempts=validation['requested'],
    retained=validation['retained'],recorded_failures=127,excluded=validation['excluded'],
    excluded_with_failure_markers=7,partition_failures=83,
    excluded_from_partition=independent['excluded_from_partition'],
    views={name:dict(groups=row['summary']['groups'],candidates=row['summary']['predicate_count'],
                    **row['bcubed'],fragmentation=row['fragmentation_rate'],selected=row['selected'])
           for name,row in comparison.items()},
    diagnostic_scores_for_first_predicates=top_scores,
    event_counts=validation['event_counts'],
    temporal_audit=independent['temporal_summary'],
    conclusion='Full-recording clustering improves mainly by merging failures, but the leading new predicate has only post-decoder-failure witnesses in 103 of its 105 assigned cases. This is evidence of failure aftermath, not upstream root-cause identification. The original restoration predicate independently repeats its 20/20 empty-log diagnostic result in this fresh cohort.',
    limitations=['Single exploratory campaign; no held-out validation of newly selected predicates.',
        '353 recording/artifact exclusions (22.0%) include seven failed tests.',
        '44 of 127 failures have incomplete or multiple primary diagnoses and are excluded from partition metrics.',
        '83-case partition includes one ModelFuzz diagnosis and several rare classes.',
        'The largest extended cluster combines several distinct diagnoses; precision drops.',
        'Diagnostic callbacks can inherit restoration context after a crash; context does not establish pre-failure causality.',
        'Temporal audit detects a known local decoder assertion boundary, not every crash or cross-node ordering.',
        'No snapshot-loading or successful-application events were added.'],
    verification=verification,
    source_and_result_sha256={str(path.relative_to(BASE)):hashlib.sha256(path.read_bytes()).hexdigest() for path in files})
with (PILOT/'final-results.json').open('x',encoding='utf-8') as stream:json.dump(report,stream,indent=2)
print('Saved final-results.json')
