# RedisRaft field-comparison grammar ablation

## Configuration

`scripts.rq2_redisraft_features` accepts `--max-comparisons 1` (default) or `2`.
The one-comparison grammar contains 548 predicates. The two-comparison grammar
contains 3,212: the original 548 plus 2,664 two-comparison conjunctions.

Each conjunction must hold on one ordered event pair in one destination/affected
node scheduler stream. For example:

```text
AppendEntries->AppendEntries:term lt term AND index lt index
```

This does not mean that a term comparison can hold on one pair and an index
comparison on another pair somewhere else in the execution. Observation requires
an ordered pair of the specified types; truth requires all comparisons together.
Different field pairs may share a field, as in the existing full-grammar builder.
Comparisons on the same field pair are not combined. Operators and type categories
are unchanged. Existence, counts, node streams and field meanings are unchanged.

The implementation uses bit masks to eliminate conjunctions whose atomic
comparisons fail on each pair. It does not derive conjunction truth by intersecting
whole-execution atomic feature sets.

## Reproduction

Run from the repository root with the existing Python 3.12 project environment.
Use fresh output paths; extraction/evaluation reject existing output directories.

```powershell
.venv/Scripts/python -m pytest tests/test_redisraft_grammar.py tests/test_group_quality.py tests/test_redisraft_protocol.py tests/test_run_analysis_cli.py tests/test_cache_protocol.py tests/test_predicates_generic.py -q
.venv/Scripts/python -m scripts.rq2_redisraft_features --max-comparisons 2 --out results/redisraft-grammar2-data
.venv/Scripts/python -m scripts.rq2_compatibility --data results/redisraft-grammar2-data --out results/redisraft-grammar2-compatibility.json
.venv/Scripts/python -m scripts.rq2_evaluate --stream-features --data results/redisraft-grammar2-data --out results/redisraft-grammar2-groups
.venv/Scripts/python -m scripts.rq2_verify --data results/redisraft-grammar2-data --results results/redisraft-grammar2-groups
.venv/Scripts/python -m scripts.rq2_tables --results results/redisraft-grammar2-groups --out results/redisraft-grammar2-tables
```

`--stream-features` reads feature rows once per variant, aggregates reports without
retaining all per-execution observation dictionaries, and preserves the existing
grouping rule. Artifact verification also streams the larger feature table.
The full manifest and per-predicate failed-execution sets remain in memory.

## Experimental controls and limits

Compare the same natural, deduplicated and three balanced cohorts. Keep outcome
and symptom labels, ranking, removal, tie-breaking and post-hoc matching fixed.
Verify that projecting the expanded features onto the original names gives the
original truth and observation sets for every execution. Rerun the old feature
table with the streaming backend and require unchanged scores. Size comparators
must remain identical. No label-directed predicate selection is performed.

This is exploratory symptom separation on the existing archived traces. It does
not validate defect identities, receiver processing order, or pre-crash causality.
More candidates can introduce spurious associations; positive Increase does not
establish statistical significance. Do not tune this experiment after seeing its
scores and describe it as an independent confirmation.

The dated execution, comparison checker and results are under
`results/redisraft-two-comparisons-2026-09-06/`.
