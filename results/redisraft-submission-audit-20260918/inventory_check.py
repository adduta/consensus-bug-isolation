"""Recompute collection, diagnosis and provenance counters from frozen records."""
from collections import Counter
import json
from pathlib import Path
import sys

from audit import BASE, OUT, ROOT, gold_labels, jsonl, read, sha


def main():
    rows = {f"run_{r['run']}/iter_{r['iteration']:05d}":r for r in jsonl(BASE/'labels/scenarios.jsonl')}
    gold, excluded = gold_labels(rows)
    failures = [r for r in rows.values() if r['failure_detected']]
    collection = read(BASE/'collection-audit.json')
    ledger = collection['ledger']
    assert len(ledger)==collection['attempted']==25000
    assert len({r['iteration'] for r in ledger})==25000
    retained = {r['iteration'] for r in ledger if r['retained']}
    assert retained == {r['iteration'] for r in rows.values()}
    summary = read(BASE/'labels/summary.json')
    assert sha(ROOT/'scripts/label_redisraft.py')==summary['script_sha256']
    assert dict(Counter(r['classification'] for r in rows.values())) == {
        k:summary['counts'][k] for k in {r['classification'] for r in rows.values()}}
    source_inventory = read(BASE/'pred-comparison-20260916-full/input-verification.json')['sources']
    source_checks = {name:sha(Path(v['path']))==v['sha256'] for name,v in source_inventory.items()}
    assert all(source_checks.values())
    raw_results = read(OUT/'raw-check.json')
    witness_stats = Counter()
    for r in raw_results['checked']:
        first = r['selected_predicate_checks'][0]
        if not first['true']:
            continue
        status = 'failure' if r['failure_detected'] else 'success'
        witness_stats['matching_'+status] += 1
        if all(w['preceding_decode_null_sequences'] for w in first['examples']):
            witness_stats['matching_'+status+'_first_witness_after_null'] += 1
    result = dict(status='passed',script_sha256=sha(Path(__file__)),
        attempted=25000,retained=len(rows),excluded_from_collection=25000-len(rows),
        collection_exclusion_reasons=dict(Counter(reason for r in ledger if not r['retained'] for reason in r['reasons'])),
        failures=len(failures),partition_scored=len(gold),partition_excluded=excluded,
        excluded_fraction=(len(failures)-len(gold))/len(failures),
        scored_family_counts=dict(Counter(gold.values())),
        unique_raw_log_hashes=len({r['files']['log']['sha256'] for r in rows.values()}),
        failure_source_combinations=dict(Counter('|'.join(r['failure_sources']) for r in failures)),
        failures_with_harness_success_true=sum(r['status'].get('success') is True for r in failures),
        label_confidence_counts=dict(Counter(r['review_status'] for r in failures)),
        interleaved_and_scored=[n for n in gold if 'interleaved_stack_requires_review' in rows[n]['failure_labels']],
        paper_ids=dict(Counter(str(b) for r in failures for b in r['bug_ids'])),
        recorded_diagnostic_labels=len({label for r in failures for label in r['root_cause_labels']}),
        built_pred_source_hash_checks=source_checks,
        labeller_hash_matches_frozen_inventory=True,
        sampled_selected_witness_context=dict(witness_stats),
        caveat='Full inventory/provenance counters, sampled raw replay; retained raw files were not all rehashed in this audit.')
    (OUT/'inventory-check.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k not in ('built_pred_source_hash_checks','interleaved_and_scored')},indent=2))


if __name__=='__main__':
    main()
