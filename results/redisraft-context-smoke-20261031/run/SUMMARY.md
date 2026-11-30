# RedisRaft observation-context comparison

Same retained cohort, labels, boot-local histories, one-comparison R-NRD catalog and truth.
Labels overlap and uncertain absent labels remain unknown. Best-fit category maximizes exact F1.
Precision scores assigned failures; successful matches are separate. These are in-cohort diagnostic results.

## any_observer_v1

| Round | Actual predicate | Assigned failures | Success matches | Best label(s) | Precision | Recall | F1 | F0.5 | Increase | Importance |
|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | `"Predicate(at least 1 AppendEntries -> AppendEntries where commit eq index)" > 1` | 1 | 5 | redisraft_info_log_entry_decode_failure, redisraft_persisted_log_entry_decode_failure_unknown_caller, redisraft_requestvote_last_log_entry_decode_failure, redisraft_restore_log_entry_decode_failure | 1.000000 | 1.000000 | 1.000000 | 1.000000 | 0.041666667 | 0.000000000 |

Unassigned failures: 0.

## threshold_observers_v1

| Round | Actual predicate | Assigned failures | Success matches | Best label(s) | Precision | Recall | F1 | F0.5 | Increase | Importance |
|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | `"Predicate(at least 1 AppendEntries -> AppendEntries where commit eq index)" > 1` | 1 | 5 | redisraft_info_log_entry_decode_failure, redisraft_persisted_log_entry_decode_failure_unknown_caller, redisraft_requestvote_last_log_entry_decode_failure, redisraft_restore_log_entry_decode_failure | 1.000000 | 1.000000 | 1.000000 | 1.000000 | 0.041666667 | 0.000000000 |

Unassigned failures: 0.

## Best category F1 comparison

| Full label | Any-observer F1 | Threshold-observer F1 |
|---|---:|---:|
| model_fuzz_appendentries_deserialization_failure | None | None |
| model_fuzz_http_handler_lifecycle_failure | None | None |
| model_fuzz_http_poll_memory_failure | None | None |
| model_fuzz_message_id_registry_concurrency_failure | None | None |
| model_fuzz_message_queue_mutex_corruption | None | None |
| process_heap_corruption_detected_by_allocator | None | None |
| redis_crash_report_memory_test_failure | None | None |
| redis_crash_report_thread_shutdown_failure | None | None |
| redisraft_appendentries_log_file_write_failure | None | None |
| redisraft_appendentries_receive_log_entry_decode_failure | None | None |
| redisraft_appendentries_send_log_entry_decode_failure | None | None |
| redisraft_apply_log_entry_decode_failure | None | None |
| redisraft_flush_error_assertion | None | None |
| redisraft_info_log_entry_decode_failure | 1.0 | 1.0 |
| redisraft_membership_node_allocation_failure | None | None |
| redisraft_missing_membership_node_on_apply | None | None |
| redisraft_peer_connection_state_failure | None | None |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 1.0 | 1.0 |
| redisraft_post_restore_empty_log_index_failure | None | None |
| redisraft_requestvote_last_log_entry_decode_failure | 1.0 | 1.0 |
| redisraft_restore_log_entry_decode_failure | 1.0 | 1.0 |
| redisraft_restore_membership_reconstruction_failure | None | None |
