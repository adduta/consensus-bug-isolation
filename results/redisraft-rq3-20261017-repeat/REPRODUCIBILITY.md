# RedisRaft ISOLATION: deterministic repeat

Passed: a separate full execution of all three ablation views produced
byte-identical deterministic outputs to the first execution.

The same 24,968 recorded predicate-observation vectors, outcomes, overlapping
labels, eligibility views, grammar bound and tie rules were used. ISOLATION
selection and per-label evaluation were recomputed; no selected results were
copied into this run. No new RedisRaft executions were generated.

Exact SHA-256 equality covers R-N.json, R-NR.json, R-NRD.json, config.json,
cohort.json and native-verification.json. This includes all 77 selection rounds,
full memberships, unassigned cases, counts, Increase/Importance, per-group
confusion metrics and exact highest-F1 representative choices. Summary values
match apart from elapsed time. Timestamps/output paths and unordered display
of set members in text logs are execution details.

Commands:

```powershell
.venv/Scripts/python.exe -B -u scripts/run_redisraft_ablation_study.py --config configs/redisraft-rq3-ablation.json --out results/redisraft-rq3-20261017-repeat/run
.venv/Scripts/python.exe -B scripts/verify_ablation_repeat.py --first results/redisraft-rq3-20261017-full/run --second results/redisraft-rq3-20261017-repeat/run --out results/redisraft-rq3-20261017-repeat/repeat-verification.json
```

Evidence: [repeat-verification.json](repeat-verification.json),
[execution.log](execution.log), [run metadata](run/metadata.json).

This verifies repeatability of selection/evaluation from fixed observations.
Raw-event observation extraction was not repeated, because those original
recordings have not been located on this machine.
