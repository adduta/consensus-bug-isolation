# GitHub publication scope — 2026-11-29

The researcher authorized committing and pushing the pending work, excluding datasets.
Target: `origin` (`adduta/consensus-bug-isolation`), branch `research-question-3-ablation-study`.

Included: pending adapters, runners, tests, pinned dependencies, configurations, documentation,
thesis Markdown/LaTeX, presentations, aggregate reports, category scores, selected groups and
source snapshots retained with earlier experiments. Historical exploratory results remain
historical; publishing them does not promote them to final evaluation results.

Excluded: original/extracted datasets under `data/`, `xrpl_data/` and RedisRaft recording
directories; temporary workspaces; per-execution JSONL datasets, raw witnesses, input manifests,
recording receipts, trace caches/count matrices, raw logs and compressed evidence bundles.
These artifacts remain on disk, unchanged. Small archive provenance receipts are retained.
An excluded duplicate thesis ZIP has editable source equivalents in the publication.

The explicit staging list was prepared from Git's untracked-file inventory and tracked
modifications. It contains 12,426 paths before this publication note and subsequent handoff
updates, totaling 885,658,480 bytes before Git compression/deduplication. The inventory excluded
60,098 generated-result files, in addition to raw recording roots and temporary workspaces.
Local review records are `tmp/publish-included.json`, `tmp/publish-exclusions.json`, and
`tmp/publish-paths.txt`; they are not datasets to be uploaded.

No experiments were rerun. Pre-publication check:

```powershell
.venv/Scripts/python.exe -B -m pytest tests/test_xrpl_new.py tests/test_xrpl_new_codec.py tests/test_xrpl_new_context.py tests/test_xrpl_new_isolation.py tests/test_xrpl_new_ordering.py tests/test_finalize_xrpl_new.py tests/test_pbft_context.py tests/test_redisraft_context.py tests/test_redisraft_raw_ablation.py tests/test_redisraft_raw_artifact_paths.py tests/test_redisraft_raw_rq2_audit.py -q -p no:cacheprovider --basetemp tmp/p1129a --tb=short
```

Result: 63 passed in 18.94 seconds. These are targeted checks, not a fresh full-cohort
evaluation or a claim that every historical regression test was rerun.

Full experiment reproduction still requires the locally retained datasets and per-execution
artifacts documented by each runner. Publishing summary tables does not make this repository
a standalone copy of the data. No dataset or local result was deleted.

On 2026-11-30, review of the local branch's ancestry found commits that added
recordings and later removed them. For publication, the reviewed final tree is
committed as a snapshot with GitHub's existing `main` tip as its parent. The
local research branch retains its original commit history. The publication
tree excludes the recording directories, including recordings already present
on the remote `main` branch.
