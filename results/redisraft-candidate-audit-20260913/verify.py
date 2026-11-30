"""Independent scalar collision check and artifact-integrity check after the audit."""
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]
metadata = json.loads((BASE/'metadata.json').read_text())
assert metadata['status'] == 'complete'
checked = 0
for kind, root in [('input_sha256', ROOT), ('source_sha256', ROOT), ('output_sha256', BASE)]:
    for relative, digest in metadata[kind].items():
        with (root/relative).open('rb') as stream:
            assert hashlib.file_digest(stream, 'sha256').hexdigest() == digest, relative
        checked += 1
details = {}
pooled = []
for day in ('08','10'):
    source = ROOT/f'results/redisraft-rq2-fresh-20260913/sep{day}-isolation'
    labels = {}
    for line in (source/'labels.jsonl').open():
        row = json.loads(line)
        if not row['failure_detected'] or row['review_status'] not in ('confirmed','supported'):
            continue
        primary = {f['label'] for f in row['root_cause_findings']
                   if f['role']=='primary' and f['confidence'] in ('confirmed','supported')}
        if len(primary)==1:
            labels[f"run_{row['run']}/iter_{row['iteration']:05d}"] = next(iter(primary))
    vectors = []
    for line in (source/'observations.jsonl').open():
        row = json.loads(line)
        if row['name'] in labels:
            vectors.append((tuple(sorted(row['true'])), tuple(sorted(row['observed'])), labels[row['name']]))
    details[day] = vectors
    pooled.extend(vectors)
details['pooled'] = pooled
result = {}
for key, vectors in details.items():
    directory = BASE/('pooled' if key=='pooled' else f'sep{key}')
    saved = json.loads((directory/'collision-summary.json').read_text())
    result[key] = {}
    for mode in ('truth','ternary'):
        buckets = defaultdict(Counter)
        for true, observed, label in vectors:
            buckets[true if mode=='truth' else (true, observed)][label] += 1
        mixed = [c for c in buckets.values() if len(c)>1]
        counts = dict(cases=len(vectors), distinct_vectors=len(buckets), mixed_diagnosis_buckets=len(mixed),
                      cases_in_mixed_buckets=sum(sum(c.values()) for c in mixed),
                      minimum_deterministic_classification_errors=sum(sum(c.values())-max(c.values()) for c in mixed))
        assert all(saved[mode][k] == v for k,v in counts.items())
        result[key][mode] = counts
report = dict(status='passed', hashed_files_verified=checked,
              collision_checks='Independent tuple/set representation without NumPy packing', results=result)
(BASE/'verification.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report))
