# Handoff

## Current state

The requested September 8/10 RedisRaft ISOLATION and PRED evaluation is complete.
Canonical results and interpretation are in
[REPORT.md](results/redisraft-rq2-fresh-20260913/REPORT.md), with exact methodology
in METHOD.md, all returned predicates in TABLES.md, and all metrics in
`analysis/all-scores.csv` beside them. RESEARCH.md has a concise experiment entry.

Four fresh full native runs use the current 1,260-feature receiver grammar and
unchanged v2.3 diagnosis labels. Same-day cohorts match exactly. ISOLATION has
33/26 groups and 5/2 unassigned failures; current PRED has 4/7 groups and none
unassigned. An explicit site-observed PRED sensitivity produces 18/21 groups.
No production algorithm or label code was changed in this session. Existing
uncommitted source edits were present before it; do not revert them.

## Conclusions to preserve

- ISOLATION has a repeatable high-recall clue for the small AppendEntries
  file-write family, but it does not identify that family's memory/I/O mechanism.
- Whole-partition B-cubed F1 is 29.78/43.99% for ISOLATION versus 75.95/76.14%
  for site-observed PRED on complete single-primary diagnoses. Current PRED
  mostly groups all failures via an INFO callback.
- PRED observation semantics materially affect the comparison. Do not report
  the weak current baseline as evidence that ISOLATION outperforms PRED generally.
- Diagnosis labels are observed conditions/caller paths, not independent
  upstream defect identities or validated repairs. Broad cross-protocol RQ2
  claims are not established by this experiment.
- Combined stdout/stderr file position is not event timing. The audit's files
  named predicate-timing.json explicitly describe physical layout only.

## Verified

54 focused tests; 100-scenario native smoke runs and exact observation replays;
317 native group/numbered-bug score rows; cohort equality and group invariants;
33 instrumentation source files against the supplied source manifest.
Native full runs completed with no additional exclusions. No experiments remain
running. Raw data and prior result directories were not modified.

## Reproduction

```powershell
./results/redisraft-rq2-fresh-20260913/reproduce.ps1 -OutputRoot results/redisraft-rq2-repeat-NEW
```

This requires the recorded source/data state and a fresh directory under results.
Commands, source snapshots, labels, observations, and stdout/stderr are preserved.

## Possible next work, not performed

1. Revise the thesis's RQ2 results/discussion to reflect the measured limitations
   and baseline semantics, and correct its observed-context increase formula.
2. Decide and document the production PRED observation policy before any new
   claims; this session deliberately kept the current runner unchanged.
3. Establish upstream defect identity with controlled reproduction or validated
   repairs, then freeze comparable PBFT/RedisRaft evaluation cohorts.

Last updated: 2026-09-13.

## 2026-09-14: Independent RedisRaft comparison audit

Fresh evidence review requested by the researcher; prior narrative conclusions were not used. New report: `results/redisraft-independent-audit-20260914/REPORT.md`. Production source and earlier results unchanged.

Verified all selected rankings and memberships in eight saved campaign/variant evaluations with an independently implemented checker; matched cohorts/outcomes/label hashes; re-extracted 94 stratified raw cases (seed 20260914), with PRED and receipt observation matches. Current source matches saved snapshots. Scripts and exact commands are in the report.

On complete single-primary diagnostic cases, Sep08/Sep10 B-cubed F1: current PRED .571/.623; site-observed PRED .759/.761; ISOLATION one-comparison .298/.440; two-comparison .230/.203. Current PRED first selects an INFO callback branch and merges nearly all failures; its score is nearly the trivial single-group score. ISOLATION heavily fragments families. Site-observed PRED gives a concrete failed log payload/terminator read clue. Labels describe diagnostic conditions/call paths, not independently established causal defects. Full report includes exclusions, alternative label policies, condition scores including successes, and limits.

Not performed: a new fuzz campaign, held-out validation, source-fix interventions, or exhaustive independent relabelling. Next useful experiment: fixed-feature grouping/selection comparison and post-failure observation ablation, evaluated on new cases with intervention-validated causes; do not assume additional conjunctions solve the problem.

## 2026-09-18: HTML presentation converted to PowerPoint

- Source: `output/presentations/thesis-update-20260918/index.html` (unchanged).
- Output: `output/presentations/thesis-update-20260918/powerpoint/thesis-update-20260918.pptx`.
- Retained 31 slides, 24 native editable tables (377 cells), slide text, source links, and all speaker notes.
- Conversion scripts and private validation records: `tmp/html-pptx-20260918/` (`extract.mjs`, `build.mjs`, `check.mjs`, `verify.py`). Bundled Node v24.19.0 and Artifact Tool were used; HTML geometry came from headless Chrome.
- Package, geometry and reimport checks passed. Every final slide was rendered and reviewed with Artifact Tool. Slide 27's conservative table-overflow warning was checked visually; its table and footnote fit. Microsoft PowerPoint itself was not opened.

## 2026-09-18: Presentation theme and language rewritten

The user rejected the first deck's appearance and requested a different theme, natural explanations, and no semicolons or dash punctuation.

Final deck: `output/presentations/thesis-update-20260918/redesigned/thesis-update-20260918-redesigned.pptx`. The same folder contains the matching HTML and rewritten `slides.json`. Original files remain unchanged.

The new design uses Georgia headings, Segoe UI body text, warm paper backgrounds, burgundy accents, and selected charcoal slides. All 31 slides and speaker notes were rewritten. The deck contains 25 native tables with 401 cells. Source links remain in the notes. Numeric results and scientific caveats were preserved. No research experiments were run.

Build scripts and checks are in `tmp/thesis-redesign-20260918/`: `author.mjs`, `extract.mjs`, `build.mjs`, `check.mjs`, `verify.py`. Use the bundled Node runtime with `RUNTIME_NODE_MODULES` set to the bundled dependencies. Authoring writes the matching HTML and JSON. Extraction uses headless Chrome. Building requires new final and receipt filenames if rerun because the finalizer refuses overwrites.

Package, geometry, font, source value, punctuation and content checks passed. All 31 final PPTX slides were reimported, rendered and visually reviewed with Artifact Tool. Conservative table overflow warnings on slides 2, 5 and 27 were checked in those renders and no clipping was visible. Microsoft PowerPoint itself was not opened. Validation: `validation-v2.json` and `content-check.json` in the private build folder.

## 2026-09-18: Slide 13 replaced with a concrete example

The user found the implementation rules on slide 13 unhelpful. Replaced them with the scenario 18 records at sequences 15 and 39 and the selected comparison of earlier applied with later target. Technical boundaries and the warning that equality alone does not establish an invalid read are retained in the notes.

Final updated deck: `output/presentations/thesis-update-20260918/redesigned/thesis-update-20260918-redesigned-slide13.pptx`. The user's saved PowerPoint contained newer manual edits than the HTML source. The final artifact therefore copies the user's entire package and replaces only slide 13, its notes and their relationship parts. Every other package part was verified unchanged. Do not rebuild this deck from HTML because that would discard the user's manual edits. The HTML and JSON contain the new example but are not synchronized with those manual edits.

The revised slide passed content, source value, punctuation and visual checks. The final merged deck passed package, font, layout and import checks and contains 25 native tables. Validation receipt: `tmp/thesis-redesign-20260918/validation-slide13.json`. Finalization script: `finalize-preserved.mjs`. Microsoft PowerPoint itself was not opened. Files ending v3 and v4 are intermediate full rebuilds, not the deliverable.

## 2026-09-18: Slides 11 to 31 rewritten for the thesis meeting

Latest deliverable: `output/presentations/thesis-update-20260918/clearer-rewrite/thesis-update-20260918-clearer.pptx`.

The user requested more natural, concise explanations for a professor who knows Raft but has no context on the RedisRaft work. Rewrote slide bodies and notes from 11 through 31. Slide 11 now explains what the original ModelFuzz records lacked and why node recordings and local events were added. Subsequent slides explain the events, predicates, evaluation and result tradeoffs using the recorded examples. File layout details moved into notes. Scientific limitations and every number in the existing quantitative tables remain intact.

The source was the user's edited deck with the slide 13 replacement, saved privately as `tmp/thesis-clarity-20260918/source.pptx`. Slides 1 to 10 and all package parts outside the edited slides, notes and relationships remain byte identical. Their rendered images also match exactly. Keep this PowerPoint as the source for later edits, since older HTML lacks the user's manual changes.

Reproduction files in `tmp/thesis-clarity-20260918/`: `rewrite.mjs`, `author.mjs`, `extract.mjs`, `build.mjs`, `merge.py`, `finalize.mjs`, `verify.py`, `check.mjs`. The workflow uses the bundled Node runtime and Artifact Tool, Chrome for HTML geometry and the bundled Python for ZIP preservation and verification. Set `RUNTIME_NODE_MODULES` to the bundled Node packages before finalization. Use new output and receipt names for another revision.

Checks passed for all 21 rewritten slides, 332 edited table cells, quantitative table values, speaker notes, citations and punctuation. All 31 final slides were reimported and rendered. Every revised slide was visually reviewed. Conservative table warnings on slides 26 and 27 showed no clipping in those renders. Slide 5 is unchanged. Final validation receipt: `tmp/thesis-clarity-20260918/validation.json`. Microsoft PowerPoint itself was not opened. No research code or experiment results were changed.

## 2026-09-18: PBFT clients now included as separate observers

Implemented the user's request to retain client observations. Latest complete result: `results/pbft-client-observers-20260918-r2/REPORT.md`. The unsuffixed attempt is marked invalid because its first delivery filter missed numeric client omission callbacks. Do not use it.

Production files changed: `src/protocols/base.py`, `src/protocols/pbft.py`, `scripts/main.py`. Client predicates use independent local histories, separate observation context and client OR aggregation. Clients never increase replica tolerance. Replies reflect mutations and exclude dropped or omitted deliveries, including numeric client endpoints. Raw logs, labels, comparison bound and native ranking are unchanged. The previous replica omission repair remains in place.

Full 2,800-run comparison completed. All 420 failures assigned, 416 single-label failures scored. Client-enabled B-cubed P/R/F1/F0.5 = 88.56/22.80/36.26/56.16 percent, versus 90.92/22.63/36.24/56.70 for replica-only ISOLATION and 80.97/58.32/67.80/75.14 for PRED. Client inclusion does not solve fragmentation. Two reply-disagreement predicates assign 33 failures, with literal raw-history witnesses saved. All replica histories and the earlier 30-group replica-only replay match exactly.

Tests: 45 focused passed, eight legacy missing-fixture skips. Broader checks found three pre-existing failures documented in the report. New runners: `scripts/compare_pbft_clients.py` and `scripts/report_pbft_clients.py`. New regression suite: `tests/test_pbft_client_observations.py`. Changes are uncommitted. No collection or analysis process remains running. Do not update the thesis to claim a performance improvement from client inclusion.
