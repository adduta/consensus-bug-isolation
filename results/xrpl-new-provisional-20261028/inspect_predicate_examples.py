"""Retain deterministic illustrative witnesses; these are not prevalence estimates."""
import gzip
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

base = Path(__file__).resolve().parent
sys.path.insert(0, str(base.parents[1]))
from src.protocols.xrpl_new_codec import decode_packet

run = base / 'run'
cohort = {r['id']: r for r in json.loads((run / 'analysis-cohort.json').read_text())}
selection = json.loads((run / 'selection.json').read_text())
wanted = {(1, 'flip_flags'), (11, 'ok'), (12, 'ok'), (15, 'insufficient_unl_overlap'),
          (16, 'ok'), (7, 'byzzfuzz_4424')}
found = {}


def fields(message):
    return {k: v.hex() if isinstance(v, bytes) else v for k, v in message.fields.items()}


def describe(record, ref):
    row = record['raw_rows'][str(ref['csv_row'])]
    packet = row['possibly_mutated_packet_data'] or row['packet_data']
    before = decode_packet(row['packet_data'], row['message_type'])
    after = decode_packet(packet, row['message_type'])
    return dict(reference=ref, original_fields=fields(before), post_fields=fields(after),
                bytes_changed_on_this_row=packet != row['packet_data'],
                changed_decoded_fields=[k for k, v in after.fields.items() if before.fields[k] != v])


with gzip.open(run / 'selected-witnesses.jsonl.gz', 'rt') as stream:
    for line in stream:
        record = json.loads(line)
        case = cohort[record['id']]
        label = 'ok' if case['outcome'] == 'ok' else case['violation_type']
        key = record['rank'], label
        if key not in wanted or key in found or (label != 'ok' and not record['assigned']):
            continue
        node, witness = next(iter(record['observers'].items()))
        left = describe(record, witness['left_author_rows'][0])
        right = describe(record, witness['right'])
        found[key] = dict(rank=record['rank'], case=record['id'], source_part=case['source_part'],
            outcome=case['outcome'], label=case['violation_type'], label_source=case['label_source'],
            destination=node, predicate=record['predicate'], left=left, right=right,
            left_authors=[r['author'] for r in witness['left_author_rows']],
            right_authors=[r['author'] for r in witness['right_author_rows']],
            ledger_hash_equal=left['post_fields'].get('ledger_hash') == right['post_fields'].get('ledger_hash')
                if 'ledger_hash' in left['post_fields'] else None)
        if len(found) == len(wanted):
            break
assert len(found) == len(wanted)
matched = []
for group in selection['groups']:
    matched.append(dict(rank=group['rank'], predicate=group['predicate'],
        assigned_labels=dict(Counter(cohort[i]['violation_type'] for i in group['assigned'])),
        all_failure_hit_labels=dict(Counter(cohort[i]['violation_type'] for i in group['all_failure_hits'])),
        successful_true=group['successful_true'], successful_false=group['successful_false'],
        successful_unobserved=75-group['successful_true']-group['successful_false']))
inputs = {}
for name in ('selection.json', 'analysis-cohort.json', 'selected-witnesses.jsonl.gz'):
    digest = hashlib.file_digest((run / name).open('rb'), 'sha256').hexdigest()
    inputs[name] = digest
target = base / 'predicate-interpretation-evidence.json'
with target.open('x', encoding='utf-8') as stream:
    json.dump(dict(input_sha256=inputs, example_selection='First retained witness for each specified rank/outcome/category; illustrative only',
        examples=list(found.values()), predicate_matches=matched), stream, indent=2, sort_keys=True)
print(json.dumps(dict(examples=len(found), predicate_match_records=len(matched), output=str(target))))
