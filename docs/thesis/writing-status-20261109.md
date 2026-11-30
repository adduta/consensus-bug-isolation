# Thesis writing status: PBFT and RedisRaft

Update after author review (2026-11-09): the approved methodology, complete
RedisRaft RQ3 table, results overview, observer-context passages and discussion
have now been applied and committed separately in the thesis repository:
`08a69eb` (methodology), `6bbfa16` (results), `df9929d` (discussion).
The compiled draft passes source/reference checks and visual inspection of the
new table panels and revised prose. These commits are local, not pushed.
The audit below records the pre-edit state; its remaining-work checklist is
historical, not an assertion that all listed gaps remain. Background, abstract,
conclusion and the pre-existing PBFT RQ3 passage were outside this approved edit.
Validation evidence: `tmp/thesis-writing-20261109/completion.json`.

Audit date: 2026-11-09. Thesis: `C:/Users/carut/thesis`, branch `main`,
HEAD `8a75cf1`. Research branch: `research-question-3-ablation-study`,
HEAD `dfbf0e85`, with pre-existing modified and untracked research artifacts.
XRPL is explicitly outside this audit's scope, per the user's instruction.

## Where the revision stopped

The evidence supports an unfinished integration/revision pass, not an abrupt
end to a paragraph. The thesis includes substantial updated PBFT/RedisRaft RQ1,
RQ2 and RQ3 material. However:

- `sections/results.tex:506` promises the all-category RedisRaft RQ3 table
  `tab:rq3-redisraft-all`, but no active label/table with that name exists in
  the thesis. Three example-category ablation tables are present.
- `sections/discussion.tex:6` and `:10` retain the September RQ1/RQ2 paragraphs
  verbatim. Only their headings changed; a new RQ3 discussion was appended.
- `sections/methodology.tex:51` still says `% TODO: rewrite` immediately before
  the paragraph explaining the preference expressed by F0.5.
- `sections/introduction.tex:81` announces RQ4, but the methodology, results and
  discussion have no dedicated RQ4 treatment. PBFT/RedisRaft sensitivity evidence
  is available in the research project.
- `sections/abstract.tex` is empty; `sections/conclusion.tex` has only its heading,
  label and commented writing prompts.

**Suggested resumption point:** finish the RedisRaft RQ3 table in `results.tex`,
review the PBFT RQ3 interpretation, then replace the old RQ1/RQ2 discussion.
This is a recommendation based on content gaps, not a claim about the actual
order of the author's editing actions.

## What Git can establish

The local thesis history contains only two commits:

| Commit | Author date, Europe/Amsterdam | Meaning |
|---|---|---|
| `b99a832` | 2026-09-21 21:21:19 | Initial available Overleaf snapshot |
| `8a75cf1` | 2026-10-28 21:10:09 | Latest available Overleaf update; changes 11 files |

The latest commit's committer date is 2026-11-09 20:49:01 Europe/Amsterdam.
The clone reflog begins on November 9. All source filesystem modification
times are also clone-time values. None of these establishes which of the 11
files was edited last on Overleaf. Git's file-list order is not editing order.

All 18 tracked files match HEAD after CRLF-to-LF normalization, verified by
computing Git blob hashes from the on-disk bytes. Git status/diff against the
working tree failed in this execution environment; object-to-object history
inspection and direct file reads worked. No later tracked local edits were
found by the independent hash comparison. No live Overleaf history was queried.

## Writing instructions and evidence found in this project

No standalone current, exhaustive file-by-file thesis-update checklist was
found. The relevant retained sources are:

1. [RESEARCH.md](../../RESEARCH.md), section beginning at line 4101:
   September 25 editorial review, revision order, section responsibilities,
   and suggested replacement paragraphs. This is the closest general update
   plan. Its historical numbers/labels must not be copied as current results.
2. [RESEARCH.md](../../RESEARCH.md), line 4191 onward: September 28 decision
   excluding B-cubed, followed by corrected PBFT labels, semantic/tie ablations
   and the final ISOLATION/PRED comparison at line 4990. These supersede parts
   of the September 25 draft abstract and conclusion.
3. [RQ3 findings](rq3-findings.md), especially its presentation requirements
   at line 128, and [PBFT LaTeX fragment](rq3-pbft.tex): committed writing drafts.
   The findings draft explicitly requests all 22 RedisRaft categories.
4. [RQ3 study ledger](../../research-question-3-ablation-study.md): completed
   experiments and provenance. Its October 25 raw replay supersedes the older
   writing draft's statement that fresh full-corpus raw inspection was unavailable.
   The replay reproduced the earlier results; it does not require replacing their
   numerical conclusions.
5. [Older per-file change manifest](../../tmp/thesis-redisraft-20260916/changes.json):
   a September 16 record of an earlier prepared thesis revision, including file
   summaries and hashes. This is an implementation record, not proof that every
   proposed change reached the current Overleaf manuscript. In particular, it
   describes a filled conclusion, whereas the current conclusion is empty.
6. [Table generator](../../scripts/build_thesis_results.py), lines 563 onward:
   explicitly maps generated output to `results.tex`, `redisraft-result.tex`,
   `pbft_results_appendix.tex`, `redisraft_appendix.tex` and `appendix.tex`.
   This is useful provenance, not a safe way to resume prose editing: regenerating
   those files would overwrite subsequent manual changes. It was not executed.

The old change manifest and generator are untracked local artifacts. The latest
observer-context work is also present as local/untracked files, rather than all
being included in the branch's October 24 HEAD. Both committed and current local
documentation were inspected, with this distinction preserved.

## File-by-file cross-check

Paths below are relative to `C:/Users/carut/thesis`. Changed/unchanged means the
difference between the two available commits, not an assessment of correctness.

| File | Git change | Content status and next action |
|---|---|---|
| `sections/introduction.tex` | Modified | Updated protocol-adapter framing and RQ1–RQ4. RQ4 is still a promise without a corresponding results section. |
| `sections/background.tex` | Unchanged | Still says instrumentation is unnecessary and adaptation needs only a lightweight specification; reconcile with RedisRaft instrumentation and the adapter details. No new literature validation was performed. |
| `sections/isolation.tex` | Modified | Substantial method rewrite: local events/lifetimes, body equality, three observation states, ranking/ties. Ends normally. Defines the any-observer baseline; explain the alternate context policy if reporting sensitivity experiments. |
| `sections/datasets.tex` | Modified | Current PBFT effect categories and RedisRaft 24,968/2,618 cohort are described. Line 42 promises exact PBFT label rules in methodology, where those rules are not actually enumerated; repair this cross-reference or supply the definitions. |
| `sections/methodology.tex` | Modified | Instrumentation, known/unknown label denominators and controlled local-event ablations are present. F0.5 rewrite TODO remains at line 51. Add PBFT/RedisRaft RQ4 design and update raw-replay provenance where relevant. |
| `sections/results.tex` | Modified | RQ1, PBFT RQ2, included RedisRaft RQ2, and both RQ3 case studies are present. Missing all-label RedisRaft RQ3 table; PBFT RQ3 causal wording needs revision; no RQ4 subsection. |
| `sections/redisraft-result.tex` | Modified | Five ISOLATION groups, PRED comparison and diagnostic limits are written through to a normal closing paragraph. No abrupt cutoff found. |
| `sections/pbft_results_appendix.tex` | Added | Complete baseline RQ2 catalog advertised: 19 ISOLATION and seven PRED groups, current label supports 45/46/366/8/0. Ends with a closed table. |
| `sections/redisraft_appendix.tex` | Modified | Baseline RQ2 catalogs and per-label score tables are present. They do not supply the missing three-configuration RQ3 all-category table. Ends with a closed table. |
| `sections/appendix.tex` | Modified | Both result appendices are included. |
| `sections/discussion.tex` | Modified, partly | RQ1/RQ2 body text is identical to September; still PBFT-centric and uses Quorum Stall/older View-Change language. RQ3 is new and ends normally. Rewrite RQ1/RQ2 around both protocols and current categories; add RQ4/limitations. |
| `sections/abstract.tex` | Unchanged | Zero bytes; unwritten. |
| `sections/conclusion.tex` | Unchanged | Heading and commented outline only; unwritten. |
| `main.tex` | Modified | Adds colon formatting for table captions; ACM placeholder metadata remains. |
| `references.bib`, both `.bst` files, `sections/acmart.cls` | Unchanged | No changes in the latest commit; bibliography completeness was not audited. |

## Is results.tex finished?

It has 761 lines and ends with a complete synthesis sentence about interpretable
relationships identifying execution behaviour to inspect. The RedisRaft RQ3
discussion covers the empty-log, RequestVote-decode and log-write examples and
their trade-offs. It does not end midway through a sentence or table.

It is nevertheless incomplete relative to its own promises and the writing plan:

1. At line 506 it references `tab:rq3-redisraft-all`. Source checks excluding
   LaTeX comments find no definition anywhere. The existing appendix contains
   baseline RQ2 tables, not the promised network/restoration/read-decode comparison.
   Use the retained [66 representative-category rows](../../results/redisraft-rq3-raw-20261025-full/run/best-category-scores.csv)
   and [raw replay report](../../results/redisraft-rq3-raw-20261025-full/run/RAW-REPORT.md)
   to supply all 22 categories across the three configurations.
2. At lines 492–498, the PBFT RQ3 prose claims an exact invariant-violation
   boundary and a shared mechanistic root, and generalizes the unchanged timeout
   result to absence of local-event diagnostic value for liveness. The retained
   [findings draft](rq3-findings.md) supports a narrower interpretation: useful
   associations with recorded effects, overlapping OC/SB labels, and unchanged
   representative scores for this timeout category in this experiment. A
   cross-operand comparison can match an unchanged asymmetric operation.
3. The same passage contains visible editing joins such as `space.Conversely`;
   line 339 similarly joins the heading/prose and `committed.Table`. These are
   cleanup indicators, not proof of when the file was last edited.
4. No RQ4 section follows the RQ3 ending despite its introduction.

## PBFT/RedisRaft findings not yet integrated

These are distinct from unfinished writing already visible in the October 28
snapshot:

- **PBFT observer-context comparison, October 30:** any-observer selects 19
  groups and threshold-observer 20. The first three groups and all supported
  categories' best-group scores are unchanged. Later selections differ.
  Source: [completed comparison](../pbft-context-ablation.md), line 82 onward.
- **RedisRaft observer-context comparison, October 31:** both policies retain
  the same five predicates, memberships and representative scores for all 22
  categories. Source: [verified summary](../../results/redisraft-context-ablation-20261031/verified/SUMMARY.md)
  and the October 31 completion entry in [HANDOFF.md](../../HANDOFF.md).
- **Earlier PBFT RQ4 evidence:** the September 28 semantic-equality and tie
  experiments are recorded in [RESEARCH.md](../../RESEARCH.md), line 4206 onward,
  but have no dedicated sensitivity-results treatment in the thesis.

These studies support a scoped PBFT/RedisRaft RQ4 answer. They do not establish
that every design choice named in RQ4 has been evaluated.

## Resume checklist

- [ ] Add the missing complete RedisRaft RQ3 category table and resolve its reference.
- [ ] Revise PBFT RQ3 causal/general claims at `results.tex:492`–`:498` to match the evidence.
- [ ] Replace the September RQ1/RQ2 discussion paragraphs with both protocols' current findings.
- [ ] Add PBFT/RedisRaft RQ4 methods, results and discussion, or explicitly narrow/defer its promised scope.
- [ ] Finish the F0.5 paragraph marked TODO and repair the PBFT label-rule cross-reference.
- [ ] Align background claims with the actual instrumentation/adapter requirements.
- [ ] Write the abstract and conclusion from the finalized results; do not copy the superseded B-cubed drafts.
- [ ] Compile the thesis and check cross-references, table layout and template metadata.

## Verification and limitations

History inspection commands (run from `C:/Users/carut/thesis`):

```powershell
git log --all --format='%h %aI %cI %s' --name-status
git diff b99a832 8a75cf1 --stat
git diff b99a832 8a75cf1 -- sections/discussion.tex
git ls-tree -r HEAD
rg -n 'tab:rq3-redisraft-all|TODO|RQ4' sections -g '*.tex'
```

Direct reads, blob-hash comparison and comment-aware source checks were performed.
The source check finds the missing RQ3 table reference and no duplicate active
labels. Begin/end environment counts balance. The apparent second `alg:eval`
label belongs to a fully commented old algorithm and is not an active duplicate.
These are source checks, not a successful LaTeX compilation. No experiments,
full numeric revalidation, literature audit or remote synchronization was run.
The thesis files were not changed.
