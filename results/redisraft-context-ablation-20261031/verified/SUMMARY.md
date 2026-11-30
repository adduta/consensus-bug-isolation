# RedisRaft observation-context comparison

Same retained cohort, labels, boot-local histories, one-comparison R-NRD catalog and truth.
Labels overlap and uncertain absent labels remain unknown. Best-fit category maximizes exact F1.
Precision scores assigned failures; successful matches are separate. These are in-cohort diagnostic results.

## any_observer_v1

| Round | Actual predicate | Assigned failures | Success matches | Best label(s) | Precision | Recall | F1 | F0.5 | Increase | Importance |
|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | `"Predicate(at least 1 LogRestore -> LogRead where applied eq target)" > 0` | 2383 | 26 | redisraft_requestvote_last_log_entry_decode_failure | 0.867455 | 1.000000 | 0.929024 | 0.891076 | 0.883714937 | 0.932974457 |
| 2 | `"Predicate(at least 1 LogDecode -> LogRestore where applied eq index)" > 0` | 210 | 0 | redisraft_post_restore_empty_log_index_failure | 0.995238 | 0.713311 | 0.831014 | 0.922330 | 0.989524828 | 0.984435408 |
| 3 | `"Predicate(at least 1 LogRead -> LogDecode where index lt target)" > 0` | 21 | 130 | model_fuzz_message_id_registry_concurrency_failure | 0.190476 | 0.571429 | 0.285714 | 0.219780 | 0.137947887 | 0.240778711 |
| 4 | `"Predicate(at least 2 AppendEntriesResp -> LogDecode where index lt applied)" > 0` | 2 | 169 | model_fuzz_message_id_registry_concurrency_failure | 1.000000 | 0.285714 | 0.444444 | 0.666667 | 0.010795816 | 0.021135287 |
| 5 | `"Predicate(at least 1 RestoreResult -> AppendEntries where count eq entries_count)" > 0` | 2 | 2547 | model_fuzz_message_id_registry_concurrency_failure | 0.500000 | 0.142857 | 0.222222 | 0.333333 | 0.000665104 | 0.001329324 |

Unassigned failures: 0.

## threshold_observers_v1

| Round | Actual predicate | Assigned failures | Success matches | Best label(s) | Precision | Recall | F1 | F0.5 | Increase | Importance |
|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | `"Predicate(at least 1 LogRestore -> LogRead where applied eq target)" > 0` | 2383 | 26 | redisraft_requestvote_last_log_entry_decode_failure | 0.867455 | 1.000000 | 0.929024 | 0.891076 | 0.883714937 | 0.932974457 |
| 2 | `"Predicate(at least 1 LogDecode -> LogRestore where applied eq index)" > 0` | 210 | 0 | redisraft_post_restore_empty_log_index_failure | 0.995238 | 0.713311 | 0.831014 | 0.922330 | 0.989524828 | 0.984435408 |
| 3 | `"Predicate(at least 1 LogRead -> LogDecode where index lt target)" > 0` | 21 | 130 | model_fuzz_message_id_registry_concurrency_failure | 0.190476 | 0.571429 | 0.285714 | 0.219780 | 0.137947887 | 0.240778711 |
| 4 | `"Predicate(at least 2 AppendEntriesResp -> LogDecode where index lt applied)" > 0` | 2 | 169 | model_fuzz_message_id_registry_concurrency_failure | 1.000000 | 0.285714 | 0.444444 | 0.666667 | 0.010795816 | 0.021135287 |
| 5 | `"Predicate(at least 1 RestoreResult -> AppendEntries where count eq entries_count)" > 0` | 2 | 2547 | model_fuzz_message_id_registry_concurrency_failure | 0.500000 | 0.142857 | 0.222222 | 0.333333 | 0.000665104 | 0.001329324 |

Unassigned failures: 0.

## Best category F1 comparison

| Full label | Any-observer F1 | Threshold-observer F1 |
|---|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0.0196078431372549 | 0.0196078431372549 |
| model_fuzz_http_handler_lifecycle_failure | 0.06422018348623854 | 0.06422018348623854 |
| model_fuzz_http_poll_memory_failure | 0.08035714285714286 | 0.08035714285714286 |
| model_fuzz_message_id_registry_concurrency_failure | 0.4444444444444444 | 0.4444444444444444 |
| model_fuzz_message_queue_mutex_corruption | 0.00975609756097561 | 0.00975609756097561 |
| process_heap_corruption_detected_by_allocator | 0.07239819004524888 | 0.07239819004524888 |
| redis_crash_report_memory_test_failure | 0.006825938566552901 | 0.006825938566552901 |
| redis_crash_report_thread_shutdown_failure | 0.0009779951100244498 | 0.0009779951100244498 |
| redisraft_appendentries_log_file_write_failure | 0.013605442176870748 | 0.013605442176870748 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0.01166747690811862 | 0.01166747690811862 |
| redisraft_appendentries_send_log_entry_decode_failure | 0.2222222222222222 | 0.2222222222222222 |
| redisraft_apply_log_entry_decode_failure | 0.04666666666666667 | 0.04666666666666667 |
| redisraft_flush_error_assertion | 0.007797270955165692 | 0.007797270955165692 |
| redisraft_info_log_entry_decode_failure | 0.3384057971014493 | 0.3384057971014493 |
| redisraft_membership_node_allocation_failure | 0.0009779951100244498 | 0.0009779951100244498 |
| redisraft_missing_membership_node_on_apply | 0.02319961333977767 | 0.02319961333977767 |
| redisraft_peer_connection_state_failure | 0.08695652173913043 | 0.08695652173913043 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 0.24742268041237114 | 0.24742268041237114 |
| redisraft_post_restore_empty_log_index_failure | 0.831013916500994 | 0.831013916500994 |
| redisraft_requestvote_last_log_entry_decode_failure | 0.9290235081374322 | 0.9290235081374322 |
| redisraft_restore_log_entry_decode_failure | 0.5952310862525758 | 0.5952310862525758 |
| redisraft_restore_membership_reconstruction_failure | 0.13562386980108498 | 0.13562386980108498 |
