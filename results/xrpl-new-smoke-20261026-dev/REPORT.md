# xrpl_new network-trace smoke / bounded pilot

Analyzed 4 cases. Unassigned failures: 0.

Order is recipient-directed interceptor CSV order. These predicates do not prove root causes, signature validity, or receiver processing order.

This bounded format/resource pilot is not a final evaluation.

## close_time_zero

Label provenance: ga_recorded_violation_pool_merge.

Precision=0.5; recall=1.0; F1=0.6666666666666666; F0.5=0.5555555555555556.
Selection round: 1. Predicate: `"Predicate(at least 1 Proposal -> Proposal where peers isdisjoint peers)" > 3`.

## rare_or_unknown

Label provenance: ga_recorded_violation_backup_merge.

Precision=0.5; recall=1.0; F1=0.6666666666666666; F0.5=0.5555555555555556.
Selection round: 1. Predicate: `"Predicate(at least 1 Proposal -> Proposal where peers isdisjoint peers)" > 3`.

## Every selection round

1. `"Predicate(at least 1 Proposal -> Proposal where peers isdisjoint peers)" > 3` — 2 assigned failures; 0 successful matches.
