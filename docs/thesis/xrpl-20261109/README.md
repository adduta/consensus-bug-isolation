# XRPL additions for Alexandra's thesis

Prepared 2026-11-09 against `C:/Users/carut/Downloads/Alexandra_Carutasu___Thesis (4).pdf` (33 pages). The supplied PDF is unchanged. These are editable insertion drafts, not a compiled replacement thesis. No new experiment was run.

## Start here

- [DRAFT.md](DRAFT.md) contains the proposed dataset, methodology, RQ1, results, RQ4 and limitations text, with main tables.
- [appendix-main.md](appendix-main.md) contains all 13 main predicates, ranking counts and all 78 category/group score rows.
- [appendix-strict.md](appendix-strict.md) contains all 18 stricter-arm predicates, ranking counts and all 108 category/group score rows.
- The corresponding `.tex` files are editable LaTeX. Copy the contents of this directory into a folder named `xrpl` in the thesis project. Table fragments use `booktabs`; no additional specialised table package is required.
- [verification.json](verification.json) records checked counts and SHA-256 hashes of result sources. The original outputs remain authoritative for unrounded values and witnesses.

## How this follows the existing thesis

The current PDF places dataset provenance and outcome definitions in Sections 4.1–4.2, adaptation and evaluation rules in Section 5, protocol-specific adaptation findings in Section 6.1, and predicate interpretation in Section 6.2. Table 2 shows the first five PBFT selections. Table 9 shows all five RedisRaft selections. Both show actual predicates, assigned counts, best-fitting labels and percentage scores. The appendices retain full predicates, selection-time counts and full label scores, with identifiers B-I and R-I. XRPL follows this convention with X-I for main selections and X-S for the stricter ablation.

The first five XRPL selections are the main summary, chosen by selection order rather than favourable label scores. A second compact table includes the best group for **every** category, including the two categories with very small support. Full tables are kept in the appendix. Unlike the PBFT and RedisRaft labels, the supplied XRPL categories partition the failures; the draft does not describe all protocols' labels as overlapping.

The PDF's Section 5.4 already defines group precision and full-support recall appropriately. XRPL uses the same definitions. All included XRPL category statuses are known. Successful matches are separate from failure-group precision. All displayed scores are percentages with two decimals, matching the PDF.

## Placement guide

| Existing location | Addition |
|---|---|
| After Section 4.2, RedisRaft Executions | `dataset.tex`, then `categories.tex` |
| Within Section 5.1, Protocol Instantiation | `methodology.tex`; change its heading from `subsection` to `subsubsection` if nested here |
| End of Section 6.1, after RedisRaft | `rq1.tex`; use `subsubsection` to match RedisRaft's heading level |
| End of Section 6.2, after the RedisRaft comparison | `results.tex`; use `subsubsection`, then `main-first-five.tex` and `category-best.tex` |
| Section 5.5, Local-Event Ablation | Add the explicit XRPL exclusion sentence below |
| RQ4 methods/results, currently not a developed results section in this PDF | Split `rq4.tex` after its first paragraph: first paragraph is the controlled method; remaining paragraphs are the XRPL results. Include `context-comparison.tex` |
| Section 7, Discussion | Integrate `limitations.tex` into existing threats/scope discussion |
| After current appendices A and B | `appendix-main.tex`, then `appendix-strict.tex` (or place the latter within the RQ4 appendix) |

Use `\input{xrpl/dataset}` and analogous commands at the appropriate locations. Appendix master files already include their tables. Do not also input those tables separately. Do not place all fragments consecutively at the end of the main text.

The fragments deliberately do not hard-code new table numbers. Add references with these labels after integration:

- `tab:xrpl-categories`
- `tab:xrpl-main-first-five`
- `tab:xrpl-category-best`
- `tab:xrpl-context-comparison`
- `tab:xrpl-X-I-selection` and `tab:xrpl-X-S-selection`

The prose currently says “main summary table”, “category-best table”, and “appendix”; replace these with the corresponding `\ref` calls in the final source. The reference to Section 5.4 assumes the current structure; replace it with the existing evaluation-measures label if numbering changes.

## Small surrounding edits needed for consistency

### Introduction and research-question scope

The PDF's RQ2 currently asks specifically about comparison with PRED and names only PBFT and RedisRaft. XRPL has no PRED result. A suggested revised wording is:

> **RQ2. How effectively does ISOLATION group recorded failure categories across protocols?** How precisely and completely do selected groups capture the evaluated categories, and how does ISOLATION compare with PRED for PBFT and RedisRaft?

This preserves the actual baseline comparison while allowing XRPL's ISOLATION-only evaluation. Alternatively, retain the exact current question and label the XRPL subsection as a supplementary category-grouping evaluation that answers only the ISOLATION part. Do not imply an XRPL comparison with PRED.

After the paragraph introducing PBFT and RedisRaft case studies in Section 1, add:

> We additionally adapt newly supplied XRP Ledger recordings to the framework. This case study evaluates network-message predicates over Proposal and Validation messages, including trust-dependent author and observer support. XRPL is included in the protocol-adaptation and category-grouping analysis and in the observation-context ablation. The PRED comparison and the local-event evaluation remain restricted to PBFT and RedisRaft.

Update the section roadmap to mention XRPL alongside the other case studies and RQ4's observation-context comparison.

### Section 4 opening

Suggested replacement:

> The evaluation uses execution traces from PBFT, RedisRaft, and XRPL. Each retained dataset contains executions with and without recorded failures, allowing ISOLATION to compare patterns across these outcomes. For PBFT and RedisRaft, ISOLATION and PRED use the same retained executions. XRPL is evaluated using ISOLATION alone. The datasets differ in how executions were generated, which events were recorded, and how evaluation labels were obtained.

### Sections 5.3 and 5.4

Qualify “Within each protocol, PRED and ISOLATION analyse the same retained executions” as “For PBFT and RedisRaft, PRED and ISOLATION analyse the same retained executions.” Add:

> The XRPL analysis uses the same group-evaluation measures but has no PRED baseline. Its supplied categories have known status for all 902 included failures and are evaluated without additional relabelling.

### Section 5.5 and Section 6.3

Add at the beginning of the local-event scope:

> XRPL is excluded from this comparison because the evaluated adapter uses only network messages and does not include local ledger events. Its network-only results do not establish whether adding such observations would improve isolation.

This is a scope statement, not a claim that no other files or local information exist anywhere in the supplied recordings.

### Section 6.2 opening

Change the blanket “labels are retained as overlapping categories” to distinguish the sources:

> PBFT and RedisRaft retain overlapping effect and diagnostic labels. XRPL retains the supplied categories, which partition its included failures. All category labels are used only after predicate selection.

Extend the table-display paragraph with:

> The XRPL summary shows the first five of 13 selected predicates. All selected predicates and complete category scores are reported in the appendix. Its category-best table evaluates ISOLATION alone.

### Discussion and conclusion

Keep any claim of outperforming PRED scoped to the evaluated PBFT/RedisRaft comparisons and relevant categories. Add XRPL as evidence that the framework accepts another recording format with explicit trust and identity rules. Do not call it a newly supported consensus family: the original ISOLATION already supported XRPL.

RQ4's XRPL comparison should be reported alongside the PBFT/RedisRaft context ablations, but this insertion package does not rewrite their existing results. Do not select the stricter XRPL arm as the main result because it has higher scores for some categories.

## Table notation

- `peers` denotes the accumulated set of distinct eligible decoded authors.
- The inner `at least k` threshold concerns support for the earlier message body.
- `observers > t` means at least t+1 observer nodes within one eligible recorded group.
- L/R are earlier/later in the interceptor history, not proven receiver order.
- X-I1–X-I13 are the **any-observer main result**.
- X-S1–X-S18 are the **threshold-observer ablation**, selected independently. Matching IDs across arms do not imply matching predicates or memberships.
- The full supplied category identifiers are retained to avoid inventing diagnoses for opaque labels such as `byzzfuzz_4424`.

## Evidence and regeneration

Main evidence: `results/xrpl-new-context-ablation-20261030/run/selection.json`, `metrics.json`, `cohort-accounting.json`, `analysis-cohort.json`, and `verification.json`.

Strict-arm evidence is the retained `baseline-selection.json` and `baseline-metrics.json` in the same directory. It corresponds to the earlier provisional result, not the main policy. The run's original verification confirms unchanged truth, replay of the old result, ordinary-set selection, saved-state reproduction and literal witnesses.

Command executed from the repository root:

```powershell
.venv/Scripts/python.exe -B scripts/build_xrpl_thesis_additions.py
```

The generator checks all 186 category/group rows directly against memberships and the supplied categories, exact-rational best-group selection, no duplicate assignments, cohort outcome consistency, and successful-match unions. It regenerates the text fragments and tables from `prose.json` and retained JSON results. It replaces only its generated files in this insertion directory. Edit `prose.json` rather than generated prose files if regeneration is required.

The 33-page reference PDF was extracted with bundled `pypdf`, and pages 16 and 30 were rendered with bundled Poppler and visually inspected for main-table and appendix conventions. Text extraction is retained under `tmp/pdfs/xrpl-thesis-20261109/`.

**Not yet verified:** final LaTeX compilation and float placement in the current thesis project. No current LaTeX source project was supplied and no local LaTeX compiler was found. The supplied PDF and older repository TeX fragments were not edited. Table widths, heading depth, references and page breaks must be checked after insertion into the current source. No new empirical claims depend on that typesetting step.
