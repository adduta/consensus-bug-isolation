# RedisRaft local-event dataset archives

These local bundles preserve the schema-5 network/local-event collection from
`C:/modelfuzz_artifact/results/local-events-integration-20260915`.
Original source directories are not moved or modified.

| Archive | Original eligible executions | Original exclusions | Supplemental eligible executions | Completed cohort |
|---|---:|---:|---:|---:|
| `isolation_local_events_run_1.tar.gz` | 24,968 | 32 | 32 | 25,000 |
| `isolation_local_events_run_2.tar.gz` | 24,829 | 171 | 171 | 25,000 |

Each archive contains its entire original run folder, including excluded/raw
artifacts, logs, configuration, validation audits, source provenance and the
`completed_dataset` manifests. It also contains every supplemental run referenced
by that manifest as a sibling directory:

- Run 1: `ile_r1_topup_001` through `ile_r1_topup_004`.
- Run 2: `ile_r2_topup_001` and `ile_r2_topup_002`.

This preserves the manifest's relative paths without renaming or merging cases.
The archive contains more raw attempts than its completed cohort; use the cohort
manifest to select the eligible 25,000. Some supplemental attempts were excluded
as well; their original audits are retained.

**The earlier thesis analysis used the original 24,968-case run-1 cohort, not the
completed 25,000-case cohort.** Packaging does not change those labels, metrics or
selection decisions. Its label inventory and results remain at
[`results/redisraft-local-full-20260916-run1`](../../results/redisraft-local-full-20260916-run1).

## Integrity and provenance

For each run:

- `<run>.archive.json` records original counts, source paths, included roots,
  archive size, SHA-256, inventory SHA-256, packaging script hash and verification.
  `status: verified` means packaging and full read-back checks completed.
- `<run>.files.jsonl.gz` records each archive member, file size, original mtime in
  nanoseconds and SHA-256 of every regular file, including empty files.
- `<run>.tar.gz` contains the data. A `.partial` file is unfinished and must not
  be used as a completed archive.

The packager checks all completed-cohort artifact paths, refuses links/junctions,
checks source size/mtime before and after reading, and rechecks the full inventory
after packaging. Every archived file is read back and compared with the checksum
captured from its source bytes. This verifies packaging integrity, not scientific
correctness of the original collection or labels. Tar permissions are normalized
to 0644 for files and 0755 for directories; file contents and relative paths are
preserved. Original timestamps are recorded in the sidecar inventory.

Large archives and compressed inventories are ignored by Git. Documentation,
packaging script and compact archive metadata can be versioned. No archive is
automatically committed, pushed or uploaded.

## Verify and extract

From the project root in PowerShell:

```powershell
$bundleRoot = 'redisraft/local-events'
foreach ($runName in @('isolation_local_events_run_1', 'isolation_local_events_run_2')) {
    $bundleInfo = Get-Content -Raw "$bundleRoot/$runName.archive.json" | ConvertFrom-Json
    if ($bundleInfo.status -ne 'verified') { throw "Bundle is not verified: $runName" }
    $bundleHash = (Get-FileHash -Algorithm SHA256 "$bundleRoot/$runName.tar.gz").Hash
    if ($bundleHash -ne $bundleInfo.archive_sha256) { throw "Checksum mismatch: $runName" }
}

# Use a fresh destination to avoid replacing any existing extracted files.
$extractRoot = 'data/redisraft-local-events'
if (Test-Path -LiteralPath $extractRoot) { throw "Destination already exists: $extractRoot" }
New-Item -ItemType Directory -Path $extractRoot | Out-Null
tar -xzf "$bundleRoot/isolation_local_events_run_1.tar.gz" -C $extractRoot
if ($LASTEXITCODE -ne 0) { throw 'Run 1 extraction failed' }
tar -xzf "$bundleRoot/isolation_local_events_run_2.tar.gz" -C $extractRoot
if ($LASTEXITCODE -ne 0) { throw 'Run 2 extraction failed' }
```

After extraction, network and local events for an original case are under
`<extractRoot>/<runName>/run/0/tlc_<iteration>.receipts/node_<node>_boot_<boot>.jsonl`.
Use `<extractRoot>/<runName>/completed_dataset/cohort.jsonl` to select the completed
cohort across original and supplemental runs. Its artifact paths are relative to
`<extractRoot>`. Historical absolute paths embedded in provenance remain unchanged.

## Recreate the bundles

Python 3.12+ standard library only; no additional compression package required.
The output directory must not already contain output files for these run names.

```powershell
.venv/Scripts/python.exe -u scripts/archive_redisraft_local_events.py `
  --source-parent 'C:/modelfuzz_artifact/results/local-events-integration-20260915' `
  --out redisraft/local-events-NEW
```

Default gzip level is 1 to keep packaging time reasonable for hundreds of
thousands of files. `--compression-level` accepts 1 through 9. The script checks
available space against a conservative uncompressed bound before compression.
Full verification reads the entire decompressed archive without extracting it.
