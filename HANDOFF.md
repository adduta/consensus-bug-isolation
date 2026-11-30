# Predicate semantics repair handoff

## 2026-09-06 predicate semantics repair

Implemented the user-authorized PBFT identity/evaluator/observer repair plus correction of unobserved predicates incorrectly entering run-level statistical context. See `docs/predicate-semantics-impact-2026-09-06.md`. Before/after source snapshots and exact commands are in `results/predicate-semantics-2026-09-06/`. Do not confuse the saved pre-edit dirty sources with Git HEAD.

Full 39,728-predicate grammar rerun on deterministic 56-run campaign/outcome-stratified cohort (28 failures): before 3 groups / macro F1 69.95%; complete repair 6 groups / 64.36%; all failures assigned in both. Intermediate fixed semantics/old context: 5 groups / 51.14%. Labels and input hashes unchanged. All 56 runs had some observer-mask changes. This is an exploratory impact comparison, not a full-corpus thesis update. Caches versioned; historical outputs preserved. Focused tests 52 passed, 8 skipped; known six full-suite failures persist.

Client replies are retained separately and excluded from replica tolerance. Full raw JSON identity excludes outer replica-id but retains nested proof IDs and list order. Receipt chronology remains unverified because matching harness source was not found; no inferred reordering was added. Next: verify harness order and run full-cohort evaluation with resource budgeting before updating thesis tables.



Historical PBFT report headers and README now link to the bounded comparison. Other session notes remain in the working-tree handoff and are not part of this scoped commit.
