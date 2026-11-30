"""Verify restored bundle bytes against packaging and historical thesis inputs.

Streams the complete run-1 archive, verifies every payload, and extracts only
its original campaign into a fresh directory for a raw RQ2 replay. No archived
script is executed and supplemental cases never enter the historical cohort.
"""
import argparse
from collections import Counter
from datetime import datetime, timezone
import gzip
import hashlib
import json
from pathlib import Path, PurePosixPath
import shutil
import subprocess
import sys
import tarfile
import time


def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def save(path, value):
    Path(path).write_text(json.dumps(value, indent=2) + '\n', encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bundle-root', type=Path, required=True)
    parser.add_argument('--reference', type=Path, required=True)
    parser.add_argument('--extract-root', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists() or args.extract_root.exists():
        raise FileExistsError('Both output and extraction directory must be fresh')
    args.out.mkdir(parents=True)
    result = dict(status='running', started_at=datetime.now(timezone.utc).isoformat(),
                  command=sys.argv, python=sys.version,
                  git_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
                  bundle_root=str(args.bundle_root.resolve()),
                  reference=str(args.reference.resolve()), extract_root=str(args.extract_root.resolve()),
                  original_cohort_only=True, bundles=[])
    receipt = args.out / 'archive-verification.json'
    save(receipt, result)
    started = time.monotonic()
    try:
        for run in (1, 2):
            name = f'isolation_local_events_run_{run}'
            metadata = json.loads((args.bundle_root / f'{name}.archive.json').read_bytes())
            archive = args.bundle_root / f'{name}.tar.gz'
            inventory = args.bundle_root / f'{name}.files.jsonl.gz'
            if metadata['status'] != 'verified' or archive.stat().st_size != metadata['archive_bytes']:
                raise ValueError(f'Invalid bundle metadata: {name}')
            if sha(archive) != metadata['archive_sha256'] or sha(inventory) != metadata['manifest_sha256']:
                raise ValueError(f'Bundle checksum mismatch: {name}')
            result['bundles'].append(dict(run=run, archive_sha256=metadata['archive_sha256'],
                inventory_sha256=metadata['manifest_sha256'], compressed_hashes_match=True,
                source_bytes=metadata['source_bytes'], source_files=metadata['source_files']))
            print(f'Run {run}: compressed archive and inventory hashes verified', flush=True)
        name = 'isolation_local_events_run_1'
        metadata = json.loads((args.bundle_root / f'{name}.archive.json').read_bytes())
        if shutil.disk_usage(args.extract_root.parent).free < metadata['source_bytes'] + 2 * 2**30:
            raise OSError('Insufficient free space for safe extraction and analysis outputs')
        members = {}
        with gzip.open(args.bundle_root / f'{name}.files.jsonl.gz', 'rt', encoding='utf-8') as stream:
            for line in stream:
                row = json.loads(line)
                if row['path'] in members:
                    raise ValueError('Duplicate member in inventory')
                members[row['path']] = row
        historical = {}
        cohort = []
        for line in (args.reference / 'read-decode-one-comparison-20260916/run/labels.jsonl').open(encoding='utf-8'):
            row = json.loads(line)
            cohort.append(row['iteration'])
            for artifact in row['files'].values():
                historical[f"{name}/run/{artifact['member']}"] = artifact['sha256']
        validation = json.loads((args.reference / 'validation.json').read_bytes())
        receipt_cases = set()
        for iteration, files in validation['receipt_sha256'].items():
            # The historical validation wrapper includes three excluded cases too.
            for filename, digest in files.items():
                historical[f'{name}/run/0/tlc_{iteration}.receipts/{filename}'] = digest
            receipt_cases.add(int(iteration))
        historical[f'{name}/config.json'] = sha(args.reference / 'collection-config.json')
        historical[f'{name}/audit/validation.json'] = sha(args.reference / 'collection-audit.json')
        historical[f'{name}/audit/receipt-sha256.json'] = validation['source_sha256']
        mismatches = [p for p, digest in historical.items()
                      if p not in members or members[p].get('sha256') != digest]
        if len(cohort) != 24968 or len(set(cohort)) != 24968 or mismatches:
            raise ValueError(f'Historical inventory mismatch: {mismatches[:10]}')
        save(args.out / 'historical-iterations.json', sorted(cohort))
        result.update(historical_artifacts_matched=len(historical), historical_cases=len(cohort),
                      receipt_inventory_cases=len(receipt_cases), historical_inventory_matches=True)
        save(receipt, result)
        print(f'Historical hashes match for {len(historical):,} raw artifacts; {len(cohort):,} original cases', flush=True)
        args.extract_root.mkdir(parents=True)
        destination = args.extract_root.resolve()
        seen = set()
        files = total = extracted = extracted_bytes = 0
        roots = Counter()
        with tarfile.open(args.bundle_root / f'{name}.tar.gz', 'r|gz') as archive:
            for member in archive:
                path = PurePosixPath(member.name)
                if path.is_absolute() or '..' in path.parts or '\\' in member.name or ':' in member.name:
                    raise ValueError(f'Unsafe member: {member.name}')
                member_name = path.as_posix().rstrip('/')
                if member_name in seen or member_name not in members:
                    raise ValueError(f'Duplicate or uninventoried member: {member_name}')
                seen.add(member_name)
                expected = members[member_name]
                if not (member.isdir() or member.isfile()) or member.isdir() != expected['directory']:
                    raise ValueError(f'Unsupported member type: {member_name}')
                should_extract = path.parts[0] == name
                target = destination.joinpath(*path.parts)
                if not target.is_relative_to(destination):
                    raise ValueError('Extraction outside fresh destination')
                if member.isdir():
                    if should_extract:
                        target.mkdir(parents=True, exist_ok=True)
                    continue
                if member.size != expected['bytes']:
                    raise ValueError(f'Member size mismatch: {member_name}')
                digest = hashlib.sha256()
                if should_extract:
                    target.parent.mkdir(parents=True, exist_ok=True)
                    output = target.open('xb')
                else:
                    output = None
                try:
                    with archive.extractfile(member) as stream:
                        while block := stream.read(1024 * 1024):
                            digest.update(block)
                            if output is not None:
                                output.write(block)
                finally:
                    if output is not None:
                        output.close()
                if digest.hexdigest() != expected['sha256']:
                    raise ValueError(f'Member payload hash mismatch: {member_name}')
                files += 1
                total += member.size
                roots[path.parts[0]] += 1
                if should_extract:
                    extracted += 1
                    extracted_bytes += member.size
                if files % 25000 == 0:
                    print(f'Verified {files:,}/{metadata["source_files"]:,} files; {time.monotonic()-started:.1f}s', flush=True)
        if seen != members.keys() or files != metadata['source_files'] or total != metadata['source_bytes']:
            raise ValueError('Archive completeness/count mismatch')
        result.update(status='passed', all_run1_payload_hashes_match=True,
            verified_files=files, verified_bytes=total, archived_files_by_root=dict(roots),
            extracted_original_files=extracted, extracted_original_bytes=extracted_bytes,
            elapsed_seconds=time.monotonic()-started, completed_at=datetime.now(timezone.utc).isoformat())
        save(receipt, result)
        print(json.dumps(result, indent=2), flush=True)
    except BaseException as error:
        result.update(status='failed', error=repr(error), elapsed_seconds=time.monotonic()-started)
        save(receipt, result)
        raise


if __name__ == '__main__':
    main()
