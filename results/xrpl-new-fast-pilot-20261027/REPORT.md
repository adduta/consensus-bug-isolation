# xrpl_new network-trace smoke / bounded pilot

Analyzed 4 cases. Unassigned failures: 0.

Order is recipient-directed interceptor CSV order. These predicates do not prove root causes, signature validity, or receiver processing order.

This bounded format/resource pilot is not a final evaluation.

## close_time_zero

Label provenance: ga_recorded_violation_pool_merge.

Precision=0.5; recall=1.0; F1=0.6666666666666666; F0.5=0.5555555555555556.
Selection round: 1. Predicate: `"Predicate(at least 1 Proposal -> Proposal where close_time ne close_time, previous_ledger eq previous_ledger)" > 3`.

## rare_or_unknown

Label provenance: ga_recorded_violation_backup_merge.

Precision=0.5; recall=1.0; F1=0.6666666666666666; F0.5=0.5555555555555556.
Selection round: 1. Predicate: `"Predicate(at least 1 Proposal -> Proposal where close_time ne close_time, previous_ledger eq previous_ledger)" > 3`.

## Every selection round

1. `"Predicate(at least 1 Proposal -> Proposal where close_time ne close_time, previous_ledger eq previous_ledger)" > 3` — 2 assigned failures; 0 successful matches.

## Full configuration and label provenance

| Source part | Full case/configuration identifier | Outcome | Category | Label source |
|---|---|---|---|---|
| part-00 | insufficient_unl_overlap/2026_10_13_19h36m_50s/xrpld_3.1.0-local/random-delay-sparse_set_rules__partition-open_late_part_groups__byzz-none/no_fitness/G2T2 | ok |  | isolated_configuration |
| part-00 | rare_or_unknown/2026_06_15_08h32m_00s/xrpld_3.1.0-local/delay-sparse_rules__partition-flex_bi_part_groups__byzz-sparse_rules/num_getledger_hashes_max_seq/G37T1 | violation | rare_or_unknown | ga_recorded_violation_backup_merge |
| part-01 | close_time_zero/2026_09_16_11h11m_55s/xrpld_3.1.0-local/delay-sparse_set_rules__partition-open_late_part_groups__byzz-sparse_set_rules/mean_validation_time/G19T6 | violation | close_time_zero | ga_recorded_violation_pool_merge |
| part-01 | insufficient_unl_overlap/2026_10_15_12h57m_19s/xrpld_3.1.0-local/random-delay-sparse_set_rules__partition-open_late_part_groups__byzz-none/no_fitness/G2T2 | ok |  | isolated_configuration |
