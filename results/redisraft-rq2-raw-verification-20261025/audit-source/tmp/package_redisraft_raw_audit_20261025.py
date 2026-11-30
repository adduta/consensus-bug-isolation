"""Preserve compact audit evidence and executing source snapshots."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import zipfile

repo = Path.cwd()
out = repo/'results/redisraft-rq2-raw-verification-20261025'
archive = out/'compact-evidence.zip'
if archive.exists():
    raise FileExistsError(archive)
verification = json.loads((out/'isolation-verification-r2.json').read_bytes())
if verification['status'] != 'passed':
    raise ValueError('Require passing final comparison')

def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()

config = json.loads((repo/'configs/redisraft-rq3-ablation.json').read_bytes())
protected = {name: sha(repo/config['source_run']/name) == digest
             for name, digest in config['expected_input_sha256'].items()}
if not all(protected.values()):
    raise ValueError('A protected historical input changed')
(out/'original-inputs-after-audit.json').open('x', encoding='utf-8').write(
    json.dumps(dict(all_match=True, files=protected), indent=2)+'\n')
snapshot = out/'audit-source'
for relative in ('scripts/verify_redisraft_restored_archive.py',
                 'scripts/audit_redisraft_raw_rq2.py',
                 'scripts/check_redisraft_isolation_raw.py',
                 'tests/test_redisraft_raw_rq2_audit.py',
                 'tests/test_redisraft_raw_artifact_paths.py',
                 'results/redisraft-submission-audit-20260918/raw_check.py',
                 'results/redisraft-submission-audit-20260918/audit.py',
                 'tmp/package_redisraft_raw_audit_20261025.py'):
    target = snapshot/relative
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(repo/relative, target)

full_validation = out/'local-event-validation/validation.json'
v = json.loads(full_validation.read_bytes())
summary = {k: value for k, value in v.items() if k != 'ledger'}
summary.update(full_validation_sha256=sha(full_validation), original_attempt_rows=len(v['ledger']))
(out/'local-event-validation-summary.json').open('x', encoding='utf-8').write(json.dumps(summary, indent=2)+'\n')
with (out/'REPORT.md').open('a', encoding='utf-8') as stream:
    stream.write('''
## Additional integrity evidence

`gzip-content-comparison.json` confirms that the full freshly recomputed and
historical observation files have identical **uncompressed bytes**, with SHA256
`51031ec1101b9c76ef76694dac40a81ee6ab82d40f1aa267d4cc095fc9b52e7e`.
Their gzip containers have different timestamp headers. All five protected
historical RQ3 input hashes were rechecked after the audit and remain unchanged.

`compact-evidence.zip` preserves the reports, comparisons, complete selected
groups/predicates, score rows, independent witnesses, source snapshots and logs.
`compact-evidence.json` records its checksum. The full local validation ledger,
duplicate observation cache, duplicate label inventory, and raw datasets remain
outside this compact ZIP. The raw bundles under `redisraft/local-events/` must
be preserved and supplied separately for complete reproduction.
''')

files = [out/name for name in (
    'REPORT.md', 'archive-verification.json', 'isolation-verification.json',
    'isolation-verification-r2.json', 'gzip-content-comparison.json',
    'local-event-examples.json', 'verified-isolation-category-scores.csv',
    'independent-isolation-witnesses.json', 'local-event-validation-summary.json',
    'original-inputs-after-audit.json', 'isolation-only-scope.json',
    'workflow-before-isolation-only.json', 'saved-thesis-table-check.json',
    'prefix-state-check-1000.json', 'isolation-from-raw.log',
    'labels-replayed.log', 'local-event-validation.log',
    'final-check.log', 'final-check-r2.log', 'historical-iterations.json',
    'labels-replayed/metadata.json', 'labels-replayed/summary.json',
    'read-decode-one-comparison-20260916/run/metadata.json',
    'read-decode-one-comparison-20260916/run/summary.json',
    'read-decode-one-comparison-20260916/run/predicates.json',
    'read-decode-one-comparison-20260916/run/groups.json',
    'read-decode-one-comparison-20260916/run/isolation.log',
    'read-decode-one-comparison-20260916/run/metrics.json')]
files += sorted(p for p in snapshot.rglob('*') if p.is_file())
files += sorted(p for p in (out/'read-decode-one-comparison-20260916/run/source').rglob('*') if p.is_file())
files = sorted(set(files))
payloads = {p.relative_to(out).as_posix(): dict(bytes=p.stat().st_size, sha256=sha(p)) for p in files}
manifest = out/'compact-payload-manifest.json'
manifest.open('x', encoding='utf-8').write(json.dumps(payloads, indent=2)+'\n')
with zipfile.ZipFile(archive, 'x', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for path in [*files, manifest]:
        z.write(path, path.relative_to(out).as_posix())
with zipfile.ZipFile(archive) as z:
    if z.testzip() is not None:
        raise ValueError('ZIP CRC failure')
    for name, value in payloads.items():
        with z.open(name) as stream:
            digest = hashlib.file_digest(stream, 'sha256').hexdigest()
        if digest != value['sha256']:
            raise ValueError(f'Archived payload hash mismatch: {name}')
receipt = dict(status='verified', created_at=datetime.now(timezone.utc).isoformat(),
               archive=archive.name, archive_bytes=archive.stat().st_size,
               archive_sha256=sha(archive), verified_payloads=len(payloads),
               raw_datasets_included=False, original_results_unchanged=True)
(out/'compact-evidence.json').open('x', encoding='utf-8').write(json.dumps(receipt, indent=2)+'\n')
print(json.dumps(receipt, indent=2))
