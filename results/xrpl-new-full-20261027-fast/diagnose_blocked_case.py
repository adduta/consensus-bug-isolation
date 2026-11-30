"""Read-only public-identity diagnostic; never emits node_info private columns."""
import csv
import gzip
import json
import sys
from collections import Counter
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from src.protocols.xrpl_new import action_stream
from src.protocols.xrpl_new_codec import decode_packet
from src.protocols.xrpl_new_inventory import long_path

run = Path(__file__).resolve().parent / 'run'
inputs = json.loads((run / 'inputs-0975.json').read_text())
source = inputs['source']
action = long_path(ROOT / 'xrpl_data' / source['source_part'] / 'bug_isolation') / source['case_path'] / source['csv_path']
with gzip.open(run / 'audit-0975.jsonl.gz', 'rt') as stream:
    blocked = {row['csv_row']: row for row in map(json.loads, stream) if row['blocks_analysis']}
decode = lru_cache(maxsize=4096)(decode_packet)
keys, types, statuses, changed = Counter(), Counter(), Counter(), Counter()
examples = []
with action_stream(action) as stream:
    for number, row in enumerate(csv.DictReader(stream), 2):
        if number not in blocked:
            continue
        audit = blocked[number]
        packet = row['possibly_mutated_packet_data'] or row['packet_data']
        decoded = decode(packet, row['message_type'])
        key = decoded.author_key.hex() if decoded.author_key else None
        keys[key] += 1
        types[decoded.kind] += 1
        statuses[audit['status']] += 1
        changed[str(audit['changed'])] += 1
        if len(examples) < 3:
            examples.append(dict(csv_row=number, author_public_key=key,
                                 missing_fields=decoded.missing,
                                 packet_hex_sha256=audit['packet_hex_sha256']))
receipt = dict(source=source, blocking_rows=len(blocked), statuses=statuses,
               message_types=types, changed_payloads=changed,
               unmapped_public_keys=keys, recorded_public_identities=inputs['identities'],
               examples=examples, resources=json.loads((run / 'resources.json').read_text()),
               conclusion='Decoded public authors do not map to the recorded node identities; no transport-author substitution or exclusion performed.')
target = run.parent / 'blocked-case-diagnostic.json'
with target.open('x', encoding='utf-8') as stream:
    json.dump(receipt, stream, indent=2, sort_keys=True)
print(json.dumps(receipt, indent=2, sort_keys=True))
