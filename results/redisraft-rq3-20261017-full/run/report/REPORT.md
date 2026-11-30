# RedisRaft RQ3: event eligibility ablation

Completed full existing RedisRaft cohort; no new simulations or labels.

Runs: 24968; failures: 2618; successes: 22350.

Only candidate eligibility changes. True/false/unobserved states come from the same frozen schema-5 recordings; native ISOLATION selection is recomputed.

## Configurations

| View | Base predicates | Variants | Groups | Assigned | Unassigned |
|---|---:|---:|---:|---:|---:|
| R-N | 420 | 1260 | 38 | 2616 | 2 |
| R-NR | 633 | 1899 | 34 | 2618 | 0 |
| R-NRD | 2236 | 6708 | 5 | 2618 | 0 |

## Best assigned group per label

All four scores use the same highest-F1 group; exact ties use earliest rank. Scores are percentages. Unknown cases are excluded from precision only. N/A denotes an undefined score or zero-support label.

| Category | Support | View | Rank | TP / known | Unknown | Precision | Recall | F1 | F0.5 |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 2 | R-N | 36 | 1/22 | 0 | 4.55 | 50.00 | 8.33 | 5.56 |
| model_fuzz_appendentries_deserialization_failure | 2 | R-NR | 1 | 2/236 | 58 | 0.85 | 100.00 | 1.68 | 1.06 |
| model_fuzz_appendentries_deserialization_failure | 2 | R-NRD | 2 | 2/202 | 8 | 0.99 | 100.00 | 1.96 | 1.23 |
| model_fuzz_http_handler_lifecycle_failure | 16 | R-N | 1 | 1/3 | 0 | 33.33 | 6.25 | 10.53 | 17.86 |
| model_fuzz_http_handler_lifecycle_failure | 16 | R-NR | 6 | 1/3 | 0 | 33.33 | 6.25 | 10.53 | 17.86 |
| model_fuzz_http_handler_lifecycle_failure | 16 | R-NRD | 2 | 7/202 | 8 | 3.47 | 43.75 | 6.42 | 4.25 |
| model_fuzz_http_poll_memory_failure | 22 | R-N | 37 | 5/119 | 14 | 4.20 | 22.73 | 7.09 | 5.02 |
| model_fuzz_http_poll_memory_failure | 22 | R-NR | 1 | 11/237 | 57 | 4.64 | 50.00 | 8.49 | 5.67 |
| model_fuzz_http_poll_memory_failure | 22 | R-NRD | 2 | 9/202 | 8 | 4.46 | 40.91 | 8.04 | 5.42 |
| model_fuzz_message_id_registry_concurrency_failure | 7 | R-N | 35 | 2/77 | 4 | 2.60 | 28.57 | 4.76 | 3.17 |
| model_fuzz_message_id_registry_concurrency_failure | 7 | R-NR | 28 | 2/10 | 0 | 20.00 | 28.57 | 23.53 | 21.28 |
| model_fuzz_message_id_registry_concurrency_failure | 7 | R-NRD | 4 | 2/2 | 0 | 100.00 | 28.57 | 44.44 | 66.67 |
| model_fuzz_message_queue_mutex_corruption | 3 | R-N | 35 | 1/77 | 4 | 1.30 | 33.33 | 2.50 | 1.61 |
| model_fuzz_message_queue_mutex_corruption | 3 | R-NR | 1 | 3/237 | 57 | 1.27 | 100.00 | 2.50 | 1.58 |
| model_fuzz_message_queue_mutex_corruption | 3 | R-NRD | 2 | 1/202 | 8 | 0.50 | 33.33 | 0.98 | 0.62 |
| process_heap_corruption_detected_by_allocator | 11 | R-N | 33 | 2/10 | 0 | 20.00 | 18.18 | 19.05 | 19.61 |
| process_heap_corruption_detected_by_allocator | 11 | R-NR | 1 | 10/246 | 48 | 4.07 | 90.91 | 7.78 | 5.03 |
| process_heap_corruption_detected_by_allocator | 11 | R-NRD | 2 | 8/210 | 0 | 3.81 | 72.73 | 7.24 | 4.70 |
| redis_crash_report_memory_test_failure | 7 | R-N | 14 | 1/22 | 1 | 4.55 | 14.29 | 6.90 | 5.26 |
| redis_crash_report_memory_test_failure | 7 | R-NR | 24 | 1/3 | 0 | 33.33 | 14.29 | 20.00 | 26.32 |
| redis_crash_report_memory_test_failure | 7 | R-NRD | 1 | 7/2044 | 339 | 0.34 | 100.00 | 0.68 | 0.43 |
| redis_crash_report_thread_shutdown_failure | 1 | R-N | 29 | 1/339 | 39 | 0.29 | 100.00 | 0.59 | 0.37 |
| redis_crash_report_thread_shutdown_failure | 1 | R-NR | 22 | 1/9 | 2 | 11.11 | 100.00 | 20.00 | 13.51 |
| redis_crash_report_thread_shutdown_failure | 1 | R-NRD | 1 | 1/2044 | 339 | 0.05 | 100.00 | 0.10 | 0.06 |
| redisraft_appendentries_log_file_write_failure | 14 | R-N | 2 | 14/33 | 5 | 42.42 | 100.00 | 59.57 | 47.95 |
| redisraft_appendentries_log_file_write_failure | 14 | R-NR | 11 | 12/29 | 2 | 41.38 | 85.71 | 55.81 | 46.15 |
| redisraft_appendentries_log_file_write_failure | 14 | R-NRD | 1 | 14/2044 | 339 | 0.68 | 100.00 | 1.36 | 0.85 |
| redisraft_appendentries_receive_log_entry_decode_failure | 12 | R-N | 26 | 3/47 | 3 | 6.38 | 25.00 | 10.17 | 7.50 |
| redisraft_appendentries_receive_log_entry_decode_failure | 12 | R-NR | 8 | 4/10 | 0 | 40.00 | 33.33 | 36.36 | 38.46 |
| redisraft_appendentries_receive_log_entry_decode_failure | 12 | R-NRD | 1 | 12/2045 | 338 | 0.59 | 100.00 | 1.17 | 0.73 |
| redisraft_appendentries_send_log_entry_decode_failure | 7 | R-N | 27 | 1/27 | 3 | 3.70 | 14.29 | 5.88 | 4.35 |
| redisraft_appendentries_send_log_entry_decode_failure | 7 | R-NR | 24 | 1/3 | 0 | 33.33 | 14.29 | 20.00 | 26.32 |
| redisraft_appendentries_send_log_entry_decode_failure | 7 | R-NRD | 4 | 1/2 | 0 | 50.00 | 14.29 | 22.22 | 33.33 |
| redisraft_apply_log_entry_decode_failure | 49 | R-N | 37 | 10/120 | 13 | 8.33 | 20.41 | 11.83 | 9.45 |
| redisraft_apply_log_entry_decode_failure | 49 | R-NR | 22 | 7/11 | 0 | 63.64 | 14.29 | 23.33 | 37.63 |
| redisraft_apply_log_entry_decode_failure | 49 | R-NRD | 1 | 49/2051 | 332 | 2.39 | 100.00 | 4.67 | 2.97 |
| redisraft_flush_error_assertion | 8 | R-N | 37 | 2/119 | 14 | 1.68 | 25.00 | 3.15 | 2.07 |
| redisraft_flush_error_assertion | 8 | R-NR | 21 | 1/4 | 0 | 25.00 | 12.50 | 16.67 | 20.83 |
| redisraft_flush_error_assertion | 8 | R-NRD | 1 | 8/2044 | 339 | 0.39 | 100.00 | 0.78 | 0.49 |
| redisraft_info_log_entry_decode_failure | 468 | R-N | 24 | 126/614 | 29 | 20.52 | 26.92 | 23.29 | 21.55 |
| redisraft_info_log_entry_decode_failure | 468 | R-NR | 19 | 182/937 | 36 | 19.42 | 38.89 | 25.91 | 21.58 |
| redisraft_info_log_entry_decode_failure | 468 | R-NRD | 1 | 467/2292 | 91 | 20.38 | 99.79 | 33.84 | 24.23 |
| redisraft_membership_node_allocation_failure | 1 | R-N | 29 | 1/339 | 39 | 0.29 | 100.00 | 0.59 | 0.37 |
| redisraft_membership_node_allocation_failure | 1 | R-NR | 1 | 1/236 | 58 | 0.42 | 100.00 | 0.84 | 0.53 |
| redisraft_membership_node_allocation_failure | 1 | R-NRD | 1 | 1/2044 | 339 | 0.05 | 100.00 | 0.10 | 0.06 |
| redisraft_missing_membership_node_on_apply | 24 | R-N | 17 | 3/53 | 9 | 5.66 | 12.50 | 7.79 | 6.36 |
| redisraft_missing_membership_node_on_apply | 24 | R-NR | 10 | 1/7 | 0 | 14.29 | 4.17 | 6.45 | 9.62 |
| redisraft_missing_membership_node_on_apply | 24 | R-NRD | 1 | 24/2045 | 338 | 1.17 | 100.00 | 2.32 | 1.46 |
| redisraft_peer_connection_state_failure | 2 | R-N | 31 | 1/4 | 1 | 25.00 | 50.00 | 33.33 | 27.78 |
| redisraft_peer_connection_state_failure | 2 | R-NR | 24 | 1/3 | 0 | 33.33 | 50.00 | 40.00 | 35.71 |
| redisraft_peer_connection_state_failure | 2 | R-NRD | 3 | 1/21 | 0 | 4.76 | 50.00 | 8.70 | 5.81 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 336 | R-N | 24 | 102/641 | 2 | 15.91 | 30.36 | 20.88 | 17.59 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 336 | R-NR | 19 | 109/972 | 1 | 11.21 | 32.44 | 16.67 | 12.90 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 336 | R-NRD | 1 | 336/2380 | 3 | 14.12 | 100.00 | 24.74 | 17.05 |
| redisraft_post_restore_empty_log_index_failure | 293 | R-N | 37 | 61/124 | 9 | 49.19 | 20.82 | 29.26 | 38.66 |
| redisraft_post_restore_empty_log_index_failure | 293 | R-NR | 1 | 293/294 | 0 | 99.66 | 100.00 | 99.83 | 99.73 |
| redisraft_post_restore_empty_log_index_failure | 293 | R-NRD | 2 | 209/210 | 0 | 99.52 | 71.33 | 83.10 | 92.23 |
| redisraft_requestvote_last_log_entry_decode_failure | 2055 | R-N | 24 | 531/639 | 4 | 83.10 | 25.84 | 39.42 | 57.58 |
| redisraft_requestvote_last_log_entry_decode_failure | 2055 | R-NR | 19 | 888/972 | 1 | 91.36 | 43.21 | 58.67 | 74.71 |
| redisraft_requestvote_last_log_entry_decode_failure | 2055 | R-NRD | 1 | 2055/2369 | 14 | 86.75 | 100.00 | 92.90 | 89.11 |
| redisraft_restore_log_entry_decode_failure | 1028 | R-N | 24 | 274/638 | 5 | 42.95 | 26.65 | 32.89 | 38.27 |
| redisraft_restore_log_entry_decode_failure | 1028 | R-NR | 19 | 420/972 | 1 | 43.21 | 40.86 | 42.00 | 42.72 |
| redisraft_restore_log_entry_decode_failure | 1028 | R-NRD | 1 | 1011/2369 | 14 | 42.68 | 98.35 | 59.52 | 48.12 |
| redisraft_restore_membership_reconstruction_failure | 150 | R-N | 24 | 42/545 | 98 | 7.71 | 28.00 | 12.09 | 9.01 |
| redisraft_restore_membership_reconstruction_failure | 150 | R-NR | 20 | 18/151 | 17 | 11.92 | 12.00 | 11.96 | 11.94 |
| redisraft_restore_membership_reconstruction_failure | 150 | R-NRD | 1 | 150/2062 | 321 | 7.27 | 100.00 | 13.56 | 8.93 |

## Category codes

- L01: model_fuzz_appendentries_deserialization_failure
- L02: model_fuzz_http_handler_lifecycle_failure
- L03: model_fuzz_http_poll_memory_failure
- L04: model_fuzz_message_id_registry_concurrency_failure
- L05: model_fuzz_message_queue_mutex_corruption
- L06: process_heap_corruption_detected_by_allocator
- L07: redis_crash_report_memory_test_failure
- L08: redis_crash_report_thread_shutdown_failure
- L09: redisraft_appendentries_log_file_write_failure
- L10: redisraft_appendentries_receive_log_entry_decode_failure
- L11: redisraft_appendentries_send_log_entry_decode_failure
- L12: redisraft_apply_log_entry_decode_failure
- L13: redisraft_flush_error_assertion
- L14: redisraft_info_log_entry_decode_failure
- L15: redisraft_membership_node_allocation_failure
- L16: redisraft_missing_membership_node_on_apply
- L17: redisraft_peer_connection_state_failure
- L18: redisraft_persisted_log_entry_decode_failure_unknown_caller
- L19: redisraft_post_restore_empty_log_index_failure
- L20: redisraft_requestvote_last_log_entry_decode_failure
- L21: redisraft_restore_log_entry_decode_failure
- L22: redisraft_restore_membership_reconstruction_failure

## Changes in percentage points

| Comparison | Category | Precision | Recall | F1 | F0.5 |
|---|---|---:|---:|---:|---:|
| R-NR minus R-N | model_fuzz_appendentries_deserialization_failure | -3.70 | +50.00 | -6.65 | -4.50 |
| R-NR minus R-N | model_fuzz_http_handler_lifecycle_failure | +0.00 | +0.00 | +0.00 | +0.00 |
| R-NR minus R-N | model_fuzz_http_poll_memory_failure | +0.44 | +27.27 | +1.40 | +0.65 |
| R-NR minus R-N | model_fuzz_message_id_registry_concurrency_failure | +17.40 | +0.00 | +18.77 | +18.10 |
| R-NR minus R-N | model_fuzz_message_queue_mutex_corruption | -0.03 | +66.67 | +0.00 | -0.03 |
| R-NR minus R-N | process_heap_corruption_detected_by_allocator | -15.93 | +72.73 | -11.27 | -14.58 |
| R-NR minus R-N | redis_crash_report_memory_test_failure | +28.79 | +0.00 | +13.10 | +21.05 |
| R-NR minus R-N | redis_crash_report_thread_shutdown_failure | +10.82 | +0.00 | +19.41 | +13.15 |
| R-NR minus R-N | redisraft_appendentries_log_file_write_failure | -1.04 | -14.29 | -3.76 | -1.79 |
| R-NR minus R-N | redisraft_appendentries_receive_log_entry_decode_failure | +33.62 | +8.33 | +26.19 | +30.96 |
| R-NR minus R-N | redisraft_appendentries_send_log_entry_decode_failure | +29.63 | +0.00 | +14.12 | +21.97 |
| R-NR minus R-N | redisraft_apply_log_entry_decode_failure | +55.30 | -6.12 | +11.50 | +28.18 |
| R-NR minus R-N | redisraft_flush_error_assertion | +23.32 | -12.50 | +13.52 | +18.77 |
| R-NR minus R-N | redisraft_info_log_entry_decode_failure | -1.10 | +11.97 | +2.62 | +0.04 |
| R-NR minus R-N | redisraft_membership_node_allocation_failure | +0.13 | +0.00 | +0.26 | +0.16 |
| R-NR minus R-N | redisraft_missing_membership_node_on_apply | +8.63 | -8.33 | -1.34 | +3.26 |
| R-NR minus R-N | redisraft_peer_connection_state_failure | +8.33 | +0.00 | +6.67 | +7.94 |
| R-NR minus R-N | redisraft_persisted_log_entry_decode_failure_unknown_caller | -4.70 | +2.08 | -4.21 | -4.68 |
| R-NR minus R-N | redisraft_post_restore_empty_log_index_failure | +50.47 | +79.18 | +70.57 | +61.07 |
| R-NR minus R-N | redisraft_requestvote_last_log_entry_decode_failure | +8.26 | +17.37 | +19.25 | +17.13 |
| R-NR minus R-N | redisraft_restore_log_entry_decode_failure | +0.26 | +14.20 | +9.11 | +4.45 |
| R-NR minus R-N | redisraft_restore_membership_reconstruction_failure | +4.21 | -16.00 | -0.13 | +2.92 |
| R-NRD minus R-N | model_fuzz_appendentries_deserialization_failure | -3.56 | +50.00 | -6.37 | -4.32 |
| R-NRD minus R-N | model_fuzz_http_handler_lifecycle_failure | -29.87 | +37.50 | -4.10 | -13.61 |
| R-NRD minus R-N | model_fuzz_http_poll_memory_failure | +0.25 | +18.18 | +0.94 | +0.40 |
| R-NRD minus R-N | model_fuzz_message_id_registry_concurrency_failure | +97.40 | +0.00 | +39.68 | +63.49 |
| R-NRD minus R-N | model_fuzz_message_queue_mutex_corruption | -0.80 | +0.00 | -1.52 | -0.99 |
| R-NRD minus R-N | process_heap_corruption_detected_by_allocator | -16.19 | +54.55 | -11.81 | -14.91 |
| R-NRD minus R-N | redis_crash_report_memory_test_failure | -4.20 | +85.71 | -6.21 | -4.84 |
| R-NRD minus R-N | redis_crash_report_thread_shutdown_failure | -0.25 | +0.00 | -0.49 | -0.31 |
| R-NRD minus R-N | redisraft_appendentries_log_file_write_failure | -41.74 | +0.00 | -58.21 | -47.09 |
| R-NRD minus R-N | redisraft_appendentries_receive_log_entry_decode_failure | -5.80 | +75.00 | -9.00 | -6.77 |
| R-NRD minus R-N | redisraft_appendentries_send_log_entry_decode_failure | +46.30 | +0.00 | +16.34 | +28.99 |
| R-NRD minus R-N | redisraft_apply_log_entry_decode_failure | -5.94 | +79.59 | -7.17 | -6.48 |
| R-NRD minus R-N | redisraft_flush_error_assertion | -1.29 | +75.00 | -2.37 | -1.58 |
| R-NRD minus R-N | redisraft_info_log_entry_decode_failure | -0.15 | +72.86 | +10.55 | +2.69 |
| R-NRD minus R-N | redisraft_membership_node_allocation_failure | -0.25 | +0.00 | -0.49 | -0.31 |
| R-NRD minus R-N | redisraft_missing_membership_node_on_apply | -4.49 | +87.50 | -5.47 | -4.89 |
| R-NRD minus R-N | redisraft_peer_connection_state_failure | -20.24 | +0.00 | -24.64 | -21.96 |
| R-NRD minus R-N | redisraft_persisted_log_entry_decode_failure_unknown_caller | -1.79 | +69.64 | +3.86 | -0.54 |
| R-NRD minus R-N | redisraft_post_restore_empty_log_index_failure | +50.33 | +50.51 | +53.84 | +53.58 |
| R-NRD minus R-N | redisraft_requestvote_last_log_entry_decode_failure | +3.65 | +74.16 | +53.48 | +31.53 |
| R-NRD minus R-N | redisraft_restore_log_entry_decode_failure | -0.27 | +71.69 | +26.63 | +9.86 |
| R-NRD minus R-N | redisraft_restore_membership_reconstruction_failure | -0.43 | +72.00 | +1.48 | -0.08 |
| R-NRD minus R-NR | model_fuzz_appendentries_deserialization_failure | +0.14 | +0.00 | +0.28 | +0.18 |
| R-NRD minus R-NR | model_fuzz_http_handler_lifecycle_failure | -29.87 | +37.50 | -4.10 | -13.61 |
| R-NRD minus R-NR | model_fuzz_http_poll_memory_failure | -0.19 | -9.09 | -0.46 | -0.25 |
| R-NRD minus R-NR | model_fuzz_message_id_registry_concurrency_failure | +80.00 | +0.00 | +20.92 | +45.39 |
| R-NRD minus R-NR | model_fuzz_message_queue_mutex_corruption | -0.77 | -66.67 | -1.52 | -0.96 |
| R-NRD minus R-NR | process_heap_corruption_detected_by_allocator | -0.26 | -18.18 | -0.54 | -0.32 |
| R-NRD minus R-NR | redis_crash_report_memory_test_failure | -32.99 | +85.71 | -19.32 | -25.89 |
| R-NRD minus R-NR | redis_crash_report_thread_shutdown_failure | -11.06 | +0.00 | -19.90 | -13.45 |
| R-NRD minus R-NR | redisraft_appendentries_log_file_write_failure | -40.69 | +14.29 | -54.45 | -45.30 |
| R-NRD minus R-NR | redisraft_appendentries_receive_log_entry_decode_failure | -39.41 | +66.67 | -35.20 | -37.73 |
| R-NRD minus R-NR | redisraft_appendentries_send_log_entry_decode_failure | +16.67 | +0.00 | +2.22 | +7.02 |
| R-NRD minus R-NR | redisraft_apply_log_entry_decode_failure | -61.25 | +85.71 | -18.67 | -34.67 |
| R-NRD minus R-NR | redisraft_flush_error_assertion | -24.61 | +87.50 | -15.89 | -20.34 |
| R-NRD minus R-NR | redisraft_info_log_entry_decode_failure | +0.95 | +60.90 | +7.93 | +2.65 |
| R-NRD minus R-NR | redisraft_membership_node_allocation_failure | -0.37 | +0.00 | -0.75 | -0.47 |
| R-NRD minus R-NR | redisraft_missing_membership_node_on_apply | -13.11 | +95.83 | -4.13 | -8.15 |
| R-NRD minus R-NR | redisraft_peer_connection_state_failure | -28.57 | +0.00 | -31.30 | -29.90 |
| R-NRD minus R-NR | redisraft_persisted_log_entry_decode_failure_unknown_caller | +2.90 | +67.56 | +8.08 | +4.14 |
| R-NRD minus R-NR | redisraft_post_restore_empty_log_index_failure | -0.14 | -28.67 | -16.73 | -7.49 |
| R-NRD minus R-NR | redisraft_requestvote_last_log_entry_decode_failure | -4.61 | +56.79 | +34.23 | +14.40 |
| R-NRD minus R-NR | redisraft_restore_log_entry_decode_failure | -0.53 | +57.49 | +17.52 | +5.41 |
| R-NRD minus R-NR | redisraft_restore_membership_reconstruction_failure | -4.65 | +88.00 | +1.60 | -3.01 |

## Selected predicate families

| View | Family | Selected predicates | Assigned failures |
|---|---|---:|---:|
| R-N | network-network | 38 | 2616 |
| R-N | network-local | 0 | 0 |
| R-N | local-network | 0 | 0 |
| R-N | local-local | 0 | 0 |
| R-NR | network-network | 11 | 375 |
| R-NR | network-local | 15 | 1912 |
| R-NR | local-network | 7 | 37 |
| R-NR | local-local | 1 | 294 |
| R-NRD | network-network | 0 | 0 |
| R-NRD | network-local | 1 | 2 |
| R-NRD | local-network | 1 | 2 |
| R-NRD | local-local | 3 | 2614 |

## Selected predicate in every round

| View | Round | Predicate | Assigned | Full failure matches | Successful matches | Increase | Importance |
|---|---:|---|---:|---:|---:|---:|---:|
| R-N | 1 | `"Predicate(at least 1 AppendEntriesResp -> RequestVoteResp where term gt term)" > 0` | 3 | 3 | 4 | 0.283876894809 | 0.187153984691 |
| R-N | 2 | `"Predicate(at least 1 RequestVote -> AppendEntries where log_term gt log_term)" > 0` | 38 | 38 | 89 | 0.0916368408494 | 0.152953205513 |
| R-N | 3 | `"Predicate(at least 1 RequestVote -> RequestVote where peers eq peers)" > 1` | 235 | 246 | 907 | 0.073419804077 | 0.132811438634 |
| R-N | 4 | `"Predicate(at least 1 AppendEntries -> RequestVoteResp where term gt term)" > 0` | 106 | 126 | 459 | 0.072334960284 | 0.129129596189 |
| R-N | 5 | `"Predicate(at least 1 RequestVote -> AppendEntries where index lt commit)" > 0` | 2 | 2 | 5 | 0.151608325449 | 0.11284995137 |
| R-N | 6 | `"Predicate(at least 1 RequestVote -> AppendEntries where index lt index)" > 0` | 34 | 46 | 156 | 0.0457981971503 | 0.0832578806502 |
| R-N | 7 | `"Predicate(at least 1 RequestVoteResp -> AppendEntriesResp where reject ne reject)" > 0` | 7 | 14 | 62 | 0.0405355697786 | 0.0698695756106 |
| R-N | 8 | `"Predicate(at least 1 AppendEntries -> RequestVoteResp where term lt term)" > 0` | 64 | 76 | 476 | 0.0292408155127 | 0.0554807270491 |
| R-N | 9 | `"Predicate(at least 1 RequestVoteResp -> AppendEntries where peers isdisjoint peers)" > 0` | 25 | 47 | 196 | 0.0352319542211 | 0.0650108484819 |
| R-N | 10 | `"Predicate(at least 1 RequestVoteResp -> RequestVote where peers isdisjoint peers)" > 0` | 18 | 37 | 232 | 0.0164976076555 | 0.031614495583 |
| R-N | 11 | `"Predicate(at least 1 RequestVote -> RequestVoteResp where term gt request_term)" > 0` | 2 | 5 | 24 | 0.0180387794024 | 0.0300920907695 |
| R-N | 12 | `"Predicate(at least 1 RequestVoteResp -> AppendEntries where request_term gt term)" > 0` | 193 | 369 | 2176 | 0.0135830474063 | 0.0266406302127 |
| R-N | 13 | `"Predicate(at least 1 AppendEntries -> RequestVoteResp where peers isdisjoint peers)" > 0` | 32 | 119 | 533 | 0.0281614562488 | 0.0530693817274 |
| R-N | 14 | `"Predicate(at least 1 RequestVoteResp -> AppendEntries where request_term eq term)" > 0` | 23 | 102 | 782 | 0.0199990579813 | 0.0381656177604 |
| R-N | 15 | `"Predicate(at least 1 RequestVoteResp -> AppendEntries where request_term lt term)" > 0` | 3 | 22 | 207 | 0.0132890365449 | 0.0243632774889 |
| R-N | 16 | `"Predicate(at least 1 AppendEntriesResp -> RequestVoteResp where peers eq peers)" > 0` | 10 | 42 | 217 | 0.00782097937815 | 0.0152526928548 |
| R-N | 17 | `"Predicate(at least 1 RequestVote -> AppendEntries where index gt index)" > 0` | 62 | 198 | 658 | 0.00688575899844 | 0.0136011388041 |
| R-N | 18 | `"Predicate(at least 1 RequestVote -> AppendEntries where peers eq peers)" > 0` | 55 | 170 | 792 | 0.0204770868595 | 0.0394476837851 |
| R-N | 19 | `"Predicate(at least 1 RequestVote -> AppendEntries where index eq commit)" > 0` | 2 | 17 | 68 | 0.017229273562 | 0.0290794235508 |
| R-N | 20 | `"Predicate(at least 1 RequestVote -> AppendEntries where peers isdisjoint peers)" > 0` | 16 | 262 | 871 | 0.00794369423037 | 0.0155557657812 |
| R-N | 21 | `"Predicate(at least 1 AppendEntries -> RequestVote where peers isdisjoint peers)" > 0` | 60 | 303 | 1302 | 0.00537091501205 | 0.0106381264285 |
| R-N | 22 | `"Predicate(at least 1 AppendEntries -> RequestVote where peers eq peers)" > 0` | 48 | 258 | 1640 | 0.0108664728373 | 0.0212909855017 |
| R-N | 23 | `"Predicate(at least 1 AppendEntries -> AppendEntries where term gt term)" > 1` | 22 | 29 | 287 | 0.00532588976448 | 0.0105182995557 |
| R-N | 24 | `"Predicate(at least 1 RequestVote -> RequestVote where index eq index)" > 0` | 643 | 1400 | 8653 | 0.00354513844941 | 0.00706181526003 |
| R-N | 25 | `"Predicate(at least 1 RequestVote -> RequestVote where index ne index)" > 0` | 37 | 450 | 3777 | 0.00589412517974 | 0.0116584847229 |
| R-N | 26 | `"Predicate(at least 2 AppendEntriesResp -> RequestVote where index lt index)" > 0` | 50 | 353 | 2855 | 0.00112380911859 | 0.00224325058686 |
| R-N | 27 | `"Predicate(at least 2 AppendEntriesResp -> RequestVote where index eq index)" > 0` | 30 | 368 | 3389 | 0.00243409522875 | 0.00484489370031 |
| R-N | 28 | `"Predicate(at least 2 AppendEntriesResp -> RequestVote where index gt index)" > 0` | 2 | 56 | 537 | 0.00331193053081 | 0.00641891896258 |
| R-N | 29 | `"Predicate(at least 1 RequestVote -> AppendEntriesResp where peers eq peers)" > 0` | 378 | 1766 | 11262 | 0.00170846781511 | 0.00341037800273 |
| R-N | 30 | `"Predicate(at least 1 RequestVote -> AppendEntriesResp where peers ne peers)" > 0` | 31 | 1044 | 8293 | 0.00132404719424 | 0.00264194629169 |
| R-N | 31 | `"Predicate(at least 1 AppendEntriesResp -> RequestVote where term eq term)" > 0` | 5 | 77 | 617 | 0.000766643384538 | 0.00152894723485 |
| R-N | 32 | `"Predicate(at least 1 AppendEntriesResp -> RequestVote where peers eq peers)" > 0` | 94 | 1862 | 13009 | 0.000259495753709 | 0.000518815328182 |
| R-N | 33 | `"Predicate(at least 1 AppendEntriesResp -> AppendEntriesResp where term gt term)" > 0` | 10 | 91 | 734 | 0.00163761311769 | 0.00326208806674 |
| R-N | 34 | `"Predicate(at least 1 AppendEntriesResp -> RequestVote where peers isdisjoint peers)" > 0` | 2 | 972 | 8157 | 0.000100095447079 | 0.000200028337322 |
| R-N | 35 | `"Predicate(at least 2 AppendEntriesResp -> AppendEntriesResp where term eq term)" > 0` | 81 | 1082 | 8682 | 1.99982675965e-05 | 3.99955122145e-05 |
| R-N | 36 | `"Predicate(at least 1 AppendEntries -> AppendEntries where term gt term)" > 0` | 22 | 202 | 2120 | 0.00169833116392 | 0.00338685002125 |
| R-N | 37 | `"Predicate(at least 1 AppendEntriesResp -> AppendEntriesResp where term eq term)" > 0` | 133 | 2508 | 20504 | 2.49735439453e-06 | 4.99469564486e-06 |
| R-N | 38 | `"Predicate(at least 1 AppendEntries -> AppendEntries where commit eq commit)" > 0` | 38 | 2611 | 22314 | 5.32246570675e-07 | 1.06449256679e-06 |
| R-NR | 1 | `"Predicate(at least 1 LogRestore -> LogRestore where applied eq index)" > 0` | 294 | 294 | 0 | 0.894724114304 | 0.799238215006 |
| R-NR | 2 | `"Predicate(at least 1 AppendEntriesResp -> LogRestore where index gt index)" > 0` | 68 | 86 | 2 | 0.804659717964 | 0.649410488487 |
| R-NR | 3 | `"Predicate(at least 1 RequestVote -> LogRestore where index ne index)" > 1` | 44 | 48 | 16 | 0.271218607306 | 0.3491933497 |
| R-NR | 4 | `"Predicate(at least 1 LogRestore -> RequestVote where index lt index)" > 1` | 3 | 7 | 2 | 0.504502046385 | 0.222407596354 |
| R-NR | 5 | `"Predicate(at least 1 RequestVoteResp -> LogRestore where )" > 1` | 8 | 8 | 20 | 0.159094146133 | 0.200227345605 |
| R-NR | 6 | `"Predicate(at least 1 AppendEntriesResp -> RequestVoteResp where term gt term)" > 0` | 3 | 3 | 4 | 0.30645921735 | 0.194763107984 |
| R-NR | 7 | `"Predicate(at least 1 RequestVote -> AppendEntries where index gt commit)" > 1` | 2 | 2 | 1 | 0.478778467909 | 0.151622846011 |
| R-NR | 8 | `"Predicate(at least 1 AppendEntries -> LogRestore where term eq term)" > 0` | 10 | 10 | 43 | 0.101558382372 | 0.15165088608 |
| R-NR | 9 | `"Predicate(at least 1 RequestVote -> LogRestore where )" > 1` | 56 | 107 | 48 | 0.0835808443184 | 0.144146081836 |
| R-NR | 10 | `"Predicate(at least 2 AppendEntriesResp -> LogRestore where index eq applied)" > 0` | 7 | 8 | 16 | 0.095256916996 | 0.138538894131 |
| R-NR | 11 | `"Predicate(at least 1 RequestVote -> AppendEntries where log_term gt log_term)" > 0` | 31 | 38 | 89 | 0.0806603773585 | 0.136719656379 |
| R-NR | 12 | `"Predicate(at least 1 AppendEntries -> RequestVoteResp where term gt term)" > 0` | 103 | 126 | 459 | 0.0658827170045 | 0.118848267641 |
| R-NR | 13 | `"Predicate(at least 1 RequestVote -> AppendEntries where index lt commit)" > 0` | 2 | 2 | 5 | 0.129716437409 | 0.107141226395 |
| R-NR | 14 | `"Predicate(at least 1 RequestVote -> RequestVote where peers eq peers)" > 1` | 173 | 246 | 907 | 0.0537707874002 | 0.0996454913925 |
| R-NR | 15 | `"Predicate(at least 1 RequestVote -> AppendEntries where index lt index)" > 0` | 33 | 46 | 156 | 0.0610438525693 | 0.107947037872 |
| R-NR | 16 | `"Predicate(at least 2 AppendEntriesResp -> LogRestore where index eq index)" > 0` | 4 | 5 | 14 | 0.0547581073897 | 0.0845259528894 |
| R-NR | 17 | `"Predicate(at least 1 AppendEntriesResp -> LogRestore where index eq index)" > 0` | 339 | 495 | 1615 | 0.0406603284672 | 0.0772846587079 |
| R-NR | 18 | `"Predicate(at least 1 RequestVote -> LogRestore where index gt index)" > 0` | 218 | 486 | 338 | 0.0411049259766 | 0.0778866401619 |
| R-NR | 19 | `"Predicate(at least 1 RequestVote -> LogRestore where index lt index)" > 0` | 973 | 1369 | 1613 | 0.0639962308096 | 0.120056670034 |
| R-NR | 20 | `"Predicate(at least 1 RequestVote -> LogRestore where index eq index)" > 0` | 168 | 632 | 647 | 0.143471783947 | 0.248594460294 |
| R-NR | 21 | `"Predicate(at least 1 AppendEntries -> LogRestore where commit gt index)" > 1` | 4 | 22 | 300 | 0.00833377413383 | 0.0162409450501 |
| R-NR | 22 | `"Predicate(at least 1 LogRestore -> AppendEntries where index lt commit)" > 1` | 11 | 171 | 1524 | 0.00335909266792 | 0.00667779698356 |
| R-NR | 23 | `"Predicate(at least 1 LogRestore -> AppendEntries where index gt index)" > 1` | 3 | 64 | 517 | 0.00261446886447 | 0.00517769266944 |
| R-NR | 24 | `"Predicate(at least 1 AppendEntriesResp -> RequestVote where term eq term)" > 0` | 3 | 77 | 617 | 0.00180183332167 | 0.00357953256983 |
| R-NR | 25 | `"Predicate(at least 1 AppendEntriesResp -> LogRestore where index eq applied)" > 0` | 7 | 337 | 1632 | 0.00182411440731 | 0.00363439522579 |
| R-NR | 26 | `"Predicate(at least 1 AppendEntries -> LogRestore where commit eq index)" > 1` | 3 | 36 | 658 | 0.0015180382425 | 0.0030196708849 |
| R-NR | 27 | `"Predicate(at least 2 AppendEntriesResp -> AppendEntriesResp where index lt index)" > 0` | 21 | 740 | 6132 | 0.000776563964615 | 0.00155159584591 |
| R-NR | 28 | `"Predicate(at least 1 LogRestore -> AppendEntries where index gt index)" > 0` | 10 | 645 | 6178 | 0.000244534307462 | 0.000488897492223 |
| R-NR | 29 | `"Predicate(at least 1 AppendEntries -> AppendEntries where term gt term)" > 0` | 3 | 202 | 2120 | 0.000652059669733 | 0.00130193001664 |
| R-NR | 30 | `"Predicate(at least 1 LogRestore -> AppendEntries where index gt commit)" > 0` | 4 | 450 | 3686 | 0.000487245309285 | 0.000973587559726 |
| R-NR | 31 | `"Predicate(at least 1 AppendEntries -> LogRestore where commit eq index)" > 0` | 3 | 641 | 6163 | 0.000183661750627 | 0.000367182159158 |
| R-NR | 32 | `"Predicate(at least 1 LogRestore -> AppendEntries where index eq commit)" > 0` | 4 | 1150 | 11100 | 0.000121438833623 | 0.000242836273143 |
| R-NR | 33 | `"Predicate(at least 1 LogRestore -> RequestVote where index gt index)" > 0` | 2 | 737 | 7747 | 6.95964053128e-05 | 0.000139177458281 |
| R-NR | 34 | `"Predicate(at least 1 AppendEntries -> AppendEntries where )" > 1` | 1 | 2440 | 20536 | 3.89375044415e-06 | 0 |
| R-NRD | 1 | `"Predicate(at least 1 LogRestore -> LogRead where applied eq target)" > 0` | 2383 | 2383 | 26 | 0.883714936967 | 0.932974457341 |
| R-NRD | 2 | `"Predicate(at least 1 LogDecode -> LogRestore where applied eq index)" > 0` | 210 | 294 | 0 | 0.989524828385 | 0.984435408125 |
| R-NRD | 3 | `"Predicate(at least 1 LogRead -> LogDecode where index lt target)" > 0` | 21 | 932 | 130 | 0.137947887056 | 0.240778711431 |
| R-NRD | 4 | `"Predicate(at least 2 AppendEntriesResp -> LogDecode where index lt applied)" > 0` | 2 | 24 | 169 | 0.0107958164237 | 0.0211352874801 |
| R-NRD | 5 | `"Predicate(at least 1 RestoreResult -> AppendEntries where count eq entries_count)" > 0` | 2 | 361 | 2547 | 0.000665104269454 | 0.00132932439957 |

## Interpretation limits

- Assigned-group precision excludes successful matches and earlier assignments.
- Labels describe overlapping recorded effects, not independent root causes.
- Small-support results are descriptive; no significance or new-campaign claim is made.
- Witnesses are deterministic examples, not an independently adjudicated sample.
- Send-position reconstruction is inferred receipt and does not prove processing order.
- Greedy selection can change category coverage through earlier assignments.
- Raw recordings for this full cohort are unavailable locally; event observations are reused with explicit authorization.
- This rerun does not independently re-evaluate raw event pairs or validate event-level witnesses.
- Cached per-execution membership examples are not raw-event witnesses or evidence of causality.
- No new executions, labelling, observation extraction, or new observation caches were generated.

Complete group memberships, all group-label scores and native scores are in the parent view JSON files.
