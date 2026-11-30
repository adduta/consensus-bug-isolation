# Complete assigned-group label scores

All scores are percentages; N/A denotes undefined. Unknown label statuses are not negatives.

## R-N, round 1

`"Predicate(at least 1 AppendEntriesResp -> RequestVoteResp where term gt term)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 3 | 2 | 2266 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 1 | 2 | 15 | 2255 | 3 | 0 | 33.33 | 6.25 | 10.53 | 17.86 |
| model_fuzz_http_poll_memory_failure | 0 | 3 | 22 | 2247 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 3 | 7 | 2261 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 3 | 3 | 2266 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 3 | 11 | 2268 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 3 | 7 | 2261 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 3 | 1 | 2267 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 3 | 14 | 2254 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 3 | 12 | 2257 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 3 | 7 | 2263 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 0 | 3 | 49 | 2226 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_flush_error_assertion | 0 | 3 | 8 | 2260 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 0 | 3 | 468 | 2048 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_membership_node_allocation_failure | 0 | 3 | 1 | 2267 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 3 | 24 | 2245 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 3 | 2 | 2266 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 0 | 3 | 336 | 2268 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_post_restore_empty_log_index_failure | 0 | 3 | 293 | 2033 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_requestvote_last_log_entry_decode_failure | 1 | 2 | 2054 | 539 | 3 | 0 | 33.33 | 0.05 | 0.10 | 0.24 |
| redisraft_restore_log_entry_decode_failure | 2 | 1 | 1026 | 1567 | 3 | 0 | 66.67 | 0.19 | 0.39 | 0.96 |
| redisraft_restore_membership_reconstruction_failure | 0 | 3 | 150 | 2136 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |

## R-N, round 2

`"Predicate(at least 1 RequestVote -> AppendEntries where log_term gt log_term)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 33 | 2 | 2236 | 33 | 5 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 33 | 16 | 2224 | 33 | 5 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 33 | 22 | 2217 | 33 | 5 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 33 | 7 | 2231 | 33 | 5 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 33 | 3 | 2236 | 33 | 5 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 33 | 11 | 2238 | 33 | 5 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 33 | 7 | 2231 | 33 | 5 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 33 | 1 | 2237 | 33 | 5 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 14 | 19 | 0 | 2238 | 33 | 5 | 42.42 | 100.00 | 59.57 | 47.95 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 33 | 12 | 2227 | 33 | 5 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 33 | 7 | 2233 | 33 | 5 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 0 | 33 | 49 | 2196 | 33 | 5 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_flush_error_assertion | 0 | 33 | 8 | 2230 | 33 | 5 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 4 | 33 | 464 | 2018 | 37 | 1 | 10.81 | 0.85 | 1.58 | 3.25 |
| redisraft_membership_node_allocation_failure | 0 | 33 | 1 | 2237 | 33 | 5 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 1 | 32 | 23 | 2216 | 33 | 5 | 3.03 | 4.17 | 3.51 | 3.21 |
| redisraft_peer_connection_state_failure | 0 | 33 | 2 | 2236 | 33 | 5 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 5 | 33 | 331 | 2238 | 38 | 0 | 13.16 | 1.49 | 2.67 | 5.12 |
| redisraft_post_restore_empty_log_index_failure | 2 | 33 | 291 | 2003 | 35 | 3 | 5.71 | 0.68 | 1.22 | 2.31 |
| redisraft_requestvote_last_log_entry_decode_failure | 23 | 15 | 2032 | 526 | 38 | 0 | 60.53 | 1.12 | 2.20 | 5.21 |
| redisraft_restore_log_entry_decode_failure | 9 | 29 | 1019 | 1539 | 38 | 0 | 23.68 | 0.88 | 1.69 | 3.81 |
| redisraft_restore_membership_reconstruction_failure | 2 | 31 | 148 | 2108 | 33 | 5 | 6.06 | 1.33 | 2.19 | 3.55 |

## R-N, round 3

`"Predicate(at least 1 RequestVote -> RequestVote where peers eq peers)" > 1`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 190 | 2 | 2079 | 190 | 45 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 190 | 16 | 2067 | 190 | 45 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 1 | 189 | 21 | 2061 | 190 | 45 | 0.53 | 4.55 | 0.94 | 0.64 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 190 | 7 | 2074 | 190 | 45 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 1 | 190 | 2 | 2079 | 191 | 44 | 0.52 | 33.33 | 1.03 | 0.65 |
| process_heap_corruption_detected_by_allocator | 0 | 190 | 11 | 2081 | 190 | 45 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 1 | 189 | 6 | 2075 | 190 | 45 | 0.53 | 14.29 | 1.02 | 0.65 |
| redis_crash_report_thread_shutdown_failure | 0 | 190 | 1 | 2080 | 190 | 45 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 190 | 14 | 2067 | 190 | 45 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 190 | 12 | 2070 | 190 | 45 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 190 | 7 | 2076 | 190 | 45 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 2 | 189 | 47 | 2040 | 191 | 44 | 1.05 | 4.08 | 1.67 | 1.23 |
| redisraft_flush_error_assertion | 0 | 190 | 8 | 2073 | 190 | 45 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 60 | 169 | 408 | 1882 | 229 | 6 | 26.20 | 12.82 | 17.22 | 21.68 |
| redisraft_membership_node_allocation_failure | 0 | 190 | 1 | 2080 | 190 | 45 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 5 | 186 | 19 | 2062 | 191 | 44 | 2.62 | 20.83 | 4.65 | 3.17 |
| redisraft_peer_connection_state_failure | 0 | 190 | 2 | 2079 | 190 | 45 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 45 | 190 | 291 | 2081 | 235 | 0 | 19.15 | 13.39 | 15.76 | 17.63 |
| redisraft_post_restore_empty_log_index_failure | 11 | 188 | 282 | 1848 | 199 | 36 | 5.53 | 3.75 | 4.47 | 5.05 |
| redisraft_requestvote_last_log_entry_decode_failure | 210 | 23 | 1845 | 518 | 233 | 2 | 90.13 | 10.22 | 18.36 | 35.15 |
| redisraft_restore_log_entry_decode_failure | 104 | 129 | 924 | 1439 | 233 | 2 | 44.64 | 10.12 | 16.49 | 26.53 |
| redisraft_restore_membership_reconstruction_failure | 14 | 177 | 136 | 1962 | 191 | 44 | 7.33 | 9.33 | 8.21 | 7.66 |

## R-N, round 4

`"Predicate(at least 1 AppendEntries -> RequestVoteResp where term gt term)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 95 | 2 | 2174 | 95 | 11 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 95 | 16 | 2162 | 95 | 11 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 95 | 22 | 2155 | 95 | 11 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 95 | 7 | 2169 | 95 | 11 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 95 | 3 | 2174 | 95 | 11 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 95 | 11 | 2176 | 95 | 11 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 1 | 94 | 6 | 2170 | 95 | 11 | 1.05 | 14.29 | 1.96 | 1.29 |
| redis_crash_report_thread_shutdown_failure | 0 | 95 | 1 | 2175 | 95 | 11 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 95 | 14 | 2162 | 95 | 11 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 95 | 12 | 2165 | 95 | 11 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 95 | 7 | 2171 | 95 | 11 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 0 | 95 | 49 | 2134 | 95 | 11 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_flush_error_assertion | 0 | 95 | 8 | 2168 | 95 | 11 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 12 | 89 | 456 | 1962 | 101 | 5 | 11.88 | 2.56 | 4.22 | 6.88 |
| redisraft_membership_node_allocation_failure | 0 | 95 | 1 | 2175 | 95 | 11 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 95 | 24 | 2153 | 95 | 11 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 95 | 2 | 2174 | 95 | 11 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 11 | 95 | 325 | 2176 | 106 | 0 | 10.38 | 3.27 | 4.98 | 7.24 |
| redisraft_post_restore_empty_log_index_failure | 3 | 93 | 290 | 1943 | 96 | 10 | 3.12 | 1.02 | 1.54 | 2.22 |
| redisraft_requestvote_last_log_entry_decode_failure | 59 | 47 | 1996 | 494 | 106 | 0 | 55.66 | 2.87 | 5.46 | 11.90 |
| redisraft_restore_log_entry_decode_failure | 67 | 39 | 961 | 1529 | 106 | 0 | 63.21 | 6.52 | 11.82 | 23.07 |
| redisraft_restore_membership_reconstruction_failure | 9 | 88 | 141 | 2051 | 97 | 9 | 9.28 | 6.00 | 7.29 | 8.36 |

## R-N, round 5

`"Predicate(at least 1 RequestVote -> AppendEntries where index lt commit)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 2 | 2 | 2267 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 2 | 16 | 2255 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 2 | 22 | 2248 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 2 | 7 | 2262 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 2 | 3 | 2267 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 2 | 11 | 2269 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 2 | 7 | 2262 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 2 | 1 | 2268 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 2 | 14 | 2255 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 2 | 12 | 2258 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 2 | 7 | 2264 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 0 | 2 | 49 | 2227 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_flush_error_assertion | 0 | 2 | 8 | 2261 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 1 | 1 | 467 | 2050 | 2 | 0 | 50.00 | 0.21 | 0.43 | 1.05 |
| redisraft_membership_node_allocation_failure | 0 | 2 | 1 | 2268 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 2 | 24 | 2246 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 2 | 2 | 2267 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 0 | 2 | 336 | 2269 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_post_restore_empty_log_index_failure | 0 | 2 | 293 | 2034 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_requestvote_last_log_entry_decode_failure | 2 | 0 | 2053 | 541 | 2 | 0 | 100.00 | 0.10 | 0.19 | 0.48 |
| redisraft_restore_log_entry_decode_failure | 1 | 1 | 1027 | 1567 | 2 | 0 | 50.00 | 0.10 | 0.19 | 0.48 |
| redisraft_restore_membership_reconstruction_failure | 0 | 2 | 150 | 2137 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |

## R-N, round 6

`"Predicate(at least 1 RequestVote -> AppendEntries where index lt index)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 29 | 2 | 2240 | 29 | 5 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 1 | 28 | 15 | 2229 | 29 | 5 | 3.45 | 6.25 | 4.44 | 3.79 |
| model_fuzz_http_poll_memory_failure | 0 | 29 | 22 | 2221 | 29 | 5 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 29 | 7 | 2235 | 29 | 5 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 29 | 3 | 2240 | 29 | 5 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 29 | 11 | 2242 | 29 | 5 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 29 | 7 | 2235 | 29 | 5 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 29 | 1 | 2241 | 29 | 5 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 29 | 14 | 2228 | 29 | 5 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 29 | 12 | 2231 | 29 | 5 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 29 | 7 | 2237 | 29 | 5 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 0 | 29 | 49 | 2200 | 29 | 5 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_flush_error_assertion | 0 | 29 | 8 | 2234 | 29 | 5 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 10 | 23 | 458 | 2028 | 33 | 1 | 30.30 | 2.14 | 3.99 | 8.33 |
| redisraft_membership_node_allocation_failure | 0 | 29 | 1 | 2241 | 29 | 5 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 29 | 24 | 2219 | 29 | 5 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 29 | 2 | 2240 | 29 | 5 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 5 | 29 | 331 | 2242 | 34 | 0 | 14.71 | 1.49 | 2.70 | 5.30 |
| redisraft_post_restore_empty_log_index_failure | 1 | 29 | 292 | 2007 | 30 | 4 | 3.33 | 0.34 | 0.62 | 1.21 |
| redisraft_requestvote_last_log_entry_decode_failure | 33 | 1 | 2022 | 540 | 34 | 0 | 97.06 | 1.61 | 3.16 | 7.53 |
| redisraft_restore_log_entry_decode_failure | 13 | 21 | 1015 | 1547 | 34 | 0 | 38.24 | 1.26 | 2.45 | 5.58 |
| redisraft_restore_membership_reconstruction_failure | 1 | 28 | 149 | 2111 | 29 | 5 | 3.45 | 0.67 | 1.12 | 1.88 |

## R-N, round 7

`"Predicate(at least 1 RequestVoteResp -> AppendEntriesResp where reject ne reject)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 6 | 2 | 2263 | 6 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 6 | 16 | 2251 | 6 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 6 | 22 | 2244 | 6 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 6 | 7 | 2258 | 6 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 6 | 3 | 2263 | 6 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 6 | 11 | 2265 | 6 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 6 | 7 | 2258 | 6 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 6 | 1 | 2264 | 6 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 6 | 14 | 2251 | 6 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 6 | 12 | 2254 | 6 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 6 | 7 | 2260 | 6 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 0 | 6 | 49 | 2223 | 6 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_flush_error_assertion | 0 | 6 | 8 | 2257 | 6 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 1 | 6 | 467 | 2045 | 7 | 0 | 14.29 | 0.21 | 0.42 | 1.01 |
| redisraft_membership_node_allocation_failure | 0 | 6 | 1 | 2264 | 6 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 6 | 24 | 2242 | 6 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 6 | 2 | 2263 | 6 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 1 | 6 | 335 | 2265 | 7 | 0 | 14.29 | 0.30 | 0.58 | 1.37 |
| redisraft_post_restore_empty_log_index_failure | 0 | 6 | 293 | 2030 | 6 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_requestvote_last_log_entry_decode_failure | 4 | 3 | 2051 | 538 | 7 | 0 | 57.14 | 0.19 | 0.39 | 0.96 |
| redisraft_restore_log_entry_decode_failure | 5 | 2 | 1023 | 1566 | 7 | 0 | 71.43 | 0.49 | 0.97 | 2.37 |
| redisraft_restore_membership_reconstruction_failure | 0 | 6 | 150 | 2133 | 6 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |

## R-N, round 8

`"Predicate(at least 1 AppendEntries -> RequestVoteResp where term lt term)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 51 | 2 | 2218 | 51 | 13 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 2 | 50 | 14 | 2207 | 52 | 12 | 3.85 | 12.50 | 5.88 | 4.46 |
| model_fuzz_http_poll_memory_failure | 1 | 50 | 21 | 2200 | 51 | 13 | 1.96 | 4.55 | 2.74 | 2.21 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 51 | 7 | 2213 | 51 | 13 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 51 | 3 | 2218 | 51 | 13 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 51 | 11 | 2220 | 51 | 13 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 1 | 50 | 6 | 2214 | 51 | 13 | 1.96 | 14.29 | 3.45 | 2.37 |
| redis_crash_report_thread_shutdown_failure | 0 | 51 | 1 | 2219 | 51 | 13 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 51 | 14 | 2206 | 51 | 13 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 51 | 12 | 2209 | 51 | 13 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 1 | 50 | 6 | 2216 | 51 | 13 | 1.96 | 14.29 | 3.45 | 2.37 |
| redisraft_apply_log_entry_decode_failure | 0 | 51 | 49 | 2178 | 51 | 13 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_flush_error_assertion | 0 | 51 | 8 | 2212 | 51 | 13 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 16 | 46 | 452 | 2005 | 62 | 2 | 25.81 | 3.42 | 6.04 | 11.17 |
| redisraft_membership_node_allocation_failure | 0 | 51 | 1 | 2219 | 51 | 13 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 51 | 24 | 2197 | 51 | 13 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 51 | 2 | 2218 | 51 | 13 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 13 | 51 | 323 | 2220 | 64 | 0 | 20.31 | 3.87 | 6.50 | 10.98 |
| redisraft_post_restore_empty_log_index_failure | 12 | 40 | 281 | 1996 | 52 | 12 | 23.08 | 4.10 | 6.96 | 11.98 |
| redisraft_requestvote_last_log_entry_decode_failure | 48 | 16 | 2007 | 525 | 64 | 0 | 75.00 | 2.34 | 4.53 | 10.39 |
| redisraft_restore_log_entry_decode_failure | 29 | 35 | 999 | 1533 | 64 | 0 | 45.31 | 2.82 | 5.31 | 11.29 |
| redisraft_restore_membership_reconstruction_failure | 1 | 51 | 149 | 2088 | 52 | 12 | 1.92 | 0.67 | 0.99 | 1.40 |

## R-N, round 9

`"Predicate(at least 1 RequestVoteResp -> AppendEntries where peers isdisjoint peers)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 22 | 2 | 2247 | 22 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 22 | 16 | 2235 | 22 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 22 | 22 | 2228 | 22 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 22 | 7 | 2242 | 22 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 22 | 3 | 2247 | 22 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 22 | 11 | 2249 | 22 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 22 | 7 | 2242 | 22 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 22 | 1 | 2248 | 22 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 22 | 14 | 2235 | 22 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 22 | 12 | 2238 | 22 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 22 | 7 | 2244 | 22 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 0 | 22 | 49 | 2207 | 22 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_flush_error_assertion | 0 | 22 | 8 | 2241 | 22 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 1 | 22 | 467 | 2029 | 23 | 2 | 4.35 | 0.21 | 0.41 | 0.89 |
| redisraft_membership_node_allocation_failure | 0 | 22 | 1 | 2248 | 22 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 1 | 21 | 23 | 2227 | 22 | 3 | 4.55 | 4.17 | 4.35 | 4.46 |
| redisraft_peer_connection_state_failure | 0 | 22 | 2 | 2247 | 22 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 3 | 22 | 333 | 2249 | 25 | 0 | 12.00 | 0.89 | 1.66 | 3.44 |
| redisraft_post_restore_empty_log_index_failure | 0 | 22 | 293 | 2014 | 22 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_requestvote_last_log_entry_decode_failure | 21 | 3 | 2034 | 538 | 24 | 1 | 87.50 | 1.02 | 2.02 | 4.88 |
| redisraft_restore_log_entry_decode_failure | 6 | 18 | 1022 | 1550 | 24 | 1 | 25.00 | 0.58 | 1.14 | 2.67 |
| redisraft_restore_membership_reconstruction_failure | 2 | 21 | 148 | 2118 | 23 | 2 | 8.70 | 1.33 | 2.31 | 4.13 |

## R-N, round 10

`"Predicate(at least 1 RequestVoteResp -> RequestVote where peers isdisjoint peers)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 17 | 2 | 2252 | 17 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 17 | 16 | 2240 | 17 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 17 | 22 | 2233 | 17 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 17 | 7 | 2247 | 17 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 17 | 3 | 2252 | 17 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 17 | 11 | 2254 | 17 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 17 | 7 | 2247 | 17 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 17 | 1 | 2253 | 17 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 17 | 14 | 2240 | 17 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 17 | 12 | 2243 | 17 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 17 | 7 | 2249 | 17 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 0 | 17 | 49 | 2212 | 17 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_flush_error_assertion | 0 | 17 | 8 | 2246 | 17 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 3 | 15 | 465 | 2036 | 18 | 0 | 16.67 | 0.64 | 1.23 | 2.78 |
| redisraft_membership_node_allocation_failure | 0 | 17 | 1 | 2253 | 17 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 1 | 16 | 23 | 2232 | 17 | 1 | 5.88 | 4.17 | 4.88 | 5.43 |
| redisraft_peer_connection_state_failure | 0 | 17 | 2 | 2252 | 17 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 1 | 17 | 335 | 2254 | 18 | 0 | 5.56 | 0.30 | 0.56 | 1.23 |
| redisraft_post_restore_empty_log_index_failure | 0 | 17 | 293 | 2019 | 17 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_requestvote_last_log_entry_decode_failure | 16 | 2 | 2039 | 539 | 18 | 0 | 88.89 | 0.78 | 1.54 | 3.76 |
| redisraft_restore_log_entry_decode_failure | 7 | 11 | 1021 | 1557 | 18 | 0 | 38.89 | 0.68 | 1.34 | 3.18 |
| redisraft_restore_membership_reconstruction_failure | 1 | 16 | 149 | 2123 | 17 | 1 | 5.88 | 0.67 | 1.20 | 2.29 |

## R-N, round 11

`"Predicate(at least 1 RequestVote -> RequestVoteResp where term gt request_term)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 2 | 2 | 2267 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 2 | 16 | 2255 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 2 | 22 | 2248 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 2 | 7 | 2262 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 2 | 3 | 2267 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 2 | 11 | 2269 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 2 | 7 | 2262 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 2 | 1 | 2268 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 2 | 14 | 2255 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 2 | 12 | 2258 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 2 | 7 | 2264 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 0 | 2 | 49 | 2227 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_flush_error_assertion | 0 | 2 | 8 | 2261 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 0 | 2 | 468 | 2049 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_membership_node_allocation_failure | 0 | 2 | 1 | 2268 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 2 | 24 | 2246 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 2 | 2 | 2267 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 0 | 2 | 336 | 2269 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_post_restore_empty_log_index_failure | 0 | 2 | 293 | 2034 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_requestvote_last_log_entry_decode_failure | 2 | 0 | 2053 | 541 | 2 | 0 | 100.00 | 0.10 | 0.19 | 0.48 |
| redisraft_restore_log_entry_decode_failure | 0 | 2 | 1028 | 1566 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_restore_membership_reconstruction_failure | 0 | 2 | 150 | 2137 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |

## R-N, round 12

`"Predicate(at least 1 RequestVoteResp -> AppendEntries where request_term gt term)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 167 | 2 | 2102 | 167 | 26 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 1 | 166 | 15 | 2091 | 167 | 26 | 0.60 | 6.25 | 1.09 | 0.73 |
| model_fuzz_http_poll_memory_failure | 2 | 165 | 20 | 2085 | 167 | 26 | 1.20 | 9.09 | 2.12 | 1.45 |
| model_fuzz_message_id_registry_concurrency_failure | 1 | 166 | 6 | 2098 | 167 | 26 | 0.60 | 14.29 | 1.15 | 0.74 |
| model_fuzz_message_queue_mutex_corruption | 0 | 167 | 3 | 2102 | 167 | 26 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 167 | 11 | 2104 | 167 | 26 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 167 | 7 | 2097 | 167 | 26 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 167 | 1 | 2103 | 167 | 26 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 167 | 14 | 2090 | 167 | 26 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 167 | 12 | 2093 | 167 | 26 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 167 | 7 | 2099 | 167 | 26 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 3 | 164 | 46 | 2065 | 167 | 26 | 1.80 | 6.12 | 2.78 | 2.09 |
| redisraft_flush_error_assertion | 0 | 167 | 8 | 2096 | 167 | 26 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 48 | 139 | 420 | 1912 | 187 | 6 | 25.67 | 10.26 | 14.66 | 19.74 |
| redisraft_membership_node_allocation_failure | 0 | 167 | 1 | 2103 | 167 | 26 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 3 | 164 | 21 | 2084 | 167 | 26 | 1.80 | 12.50 | 3.14 | 2.17 |
| redisraft_peer_connection_state_failure | 0 | 167 | 2 | 2102 | 167 | 26 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 26 | 167 | 310 | 2104 | 193 | 0 | 13.47 | 7.74 | 9.83 | 11.73 |
| redisraft_post_restore_empty_log_index_failure | 6 | 165 | 287 | 1871 | 171 | 22 | 3.51 | 2.05 | 2.59 | 3.07 |
| redisraft_requestvote_last_log_entry_decode_failure | 172 | 20 | 1883 | 521 | 192 | 1 | 89.58 | 8.37 | 15.31 | 30.46 |
| redisraft_restore_log_entry_decode_failure | 89 | 103 | 939 | 1465 | 192 | 1 | 46.35 | 8.66 | 14.59 | 24.78 |
| redisraft_restore_membership_reconstruction_failure | 16 | 152 | 134 | 1987 | 168 | 25 | 9.52 | 10.67 | 10.06 | 9.73 |

## R-N, round 13

`"Predicate(at least 1 AppendEntries -> RequestVoteResp where peers isdisjoint peers)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 31 | 2 | 2238 | 31 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 31 | 16 | 2226 | 31 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 31 | 22 | 2219 | 31 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 31 | 7 | 2233 | 31 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 31 | 3 | 2238 | 31 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 31 | 11 | 2240 | 31 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 31 | 7 | 2233 | 31 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 31 | 1 | 2239 | 31 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 31 | 14 | 2226 | 31 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 31 | 12 | 2229 | 31 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 31 | 7 | 2235 | 31 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 0 | 31 | 49 | 2198 | 31 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_flush_error_assertion | 0 | 31 | 8 | 2232 | 31 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 4 | 28 | 464 | 2023 | 32 | 0 | 12.50 | 0.85 | 1.60 | 3.36 |
| redisraft_membership_node_allocation_failure | 0 | 31 | 1 | 2239 | 31 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 1 | 30 | 23 | 2218 | 31 | 1 | 3.23 | 4.17 | 3.64 | 3.38 |
| redisraft_peer_connection_state_failure | 0 | 31 | 2 | 2238 | 31 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 1 | 31 | 335 | 2240 | 32 | 0 | 3.12 | 0.30 | 0.54 | 1.08 |
| redisraft_post_restore_empty_log_index_failure | 0 | 31 | 293 | 2005 | 31 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_requestvote_last_log_entry_decode_failure | 30 | 2 | 2025 | 539 | 32 | 0 | 93.75 | 1.46 | 2.87 | 6.87 |
| redisraft_restore_log_entry_decode_failure | 11 | 21 | 1017 | 1547 | 32 | 0 | 34.38 | 1.07 | 2.08 | 4.76 |
| redisraft_restore_membership_reconstruction_failure | 2 | 29 | 148 | 2110 | 31 | 1 | 6.45 | 1.33 | 2.21 | 3.65 |

## R-N, round 14

`"Predicate(at least 1 RequestVoteResp -> AppendEntries where request_term eq term)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 22 | 2 | 2247 | 22 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 22 | 16 | 2235 | 22 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 22 | 22 | 2228 | 22 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 22 | 7 | 2242 | 22 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 22 | 3 | 2247 | 22 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 22 | 11 | 2249 | 22 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 1 | 21 | 6 | 2243 | 22 | 1 | 4.55 | 14.29 | 6.90 | 5.26 |
| redis_crash_report_thread_shutdown_failure | 0 | 22 | 1 | 2248 | 22 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 22 | 14 | 2235 | 22 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 22 | 12 | 2238 | 22 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 22 | 7 | 2244 | 22 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 1 | 21 | 48 | 2208 | 22 | 1 | 4.55 | 2.04 | 2.82 | 3.65 |
| redisraft_flush_error_assertion | 0 | 22 | 8 | 2241 | 22 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 0 | 22 | 468 | 2029 | 22 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_membership_node_allocation_failure | 0 | 22 | 1 | 2248 | 22 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 22 | 24 | 2226 | 22 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 22 | 2 | 2247 | 22 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 1 | 22 | 335 | 2249 | 23 | 0 | 4.35 | 0.30 | 0.56 | 1.17 |
| redisraft_post_restore_empty_log_index_failure | 2 | 20 | 291 | 2016 | 22 | 1 | 9.09 | 0.68 | 1.27 | 2.62 |
| redisraft_requestvote_last_log_entry_decode_failure | 17 | 6 | 2038 | 535 | 23 | 0 | 73.91 | 0.83 | 1.64 | 3.96 |
| redisraft_restore_log_entry_decode_failure | 5 | 18 | 1023 | 1550 | 23 | 0 | 21.74 | 0.49 | 0.95 | 2.23 |
| redisraft_restore_membership_reconstruction_failure | 1 | 21 | 149 | 2118 | 22 | 1 | 4.55 | 0.67 | 1.16 | 2.10 |

## R-N, round 15

`"Predicate(at least 1 RequestVoteResp -> AppendEntries where request_term lt term)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 2 | 2 | 2267 | 2 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 2 | 16 | 2255 | 2 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 2 | 22 | 2248 | 2 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 2 | 7 | 2262 | 2 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 2 | 3 | 2267 | 2 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 2 | 11 | 2269 | 2 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 2 | 7 | 2262 | 2 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 2 | 1 | 2268 | 2 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 2 | 14 | 2255 | 2 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 2 | 12 | 2258 | 2 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 2 | 7 | 2264 | 2 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 0 | 2 | 49 | 2227 | 2 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_flush_error_assertion | 0 | 2 | 8 | 2261 | 2 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 2 | 1 | 466 | 2050 | 3 | 0 | 66.67 | 0.43 | 0.85 | 2.08 |
| redisraft_membership_node_allocation_failure | 0 | 2 | 1 | 2268 | 2 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 2 | 24 | 2246 | 2 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 2 | 2 | 2267 | 2 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 1 | 2 | 335 | 2269 | 3 | 0 | 33.33 | 0.30 | 0.59 | 1.44 |
| redisraft_post_restore_empty_log_index_failure | 0 | 2 | 293 | 2034 | 2 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_requestvote_last_log_entry_decode_failure | 3 | 0 | 2052 | 541 | 3 | 0 | 100.00 | 0.15 | 0.29 | 0.73 |
| redisraft_restore_log_entry_decode_failure | 2 | 1 | 1026 | 1567 | 3 | 0 | 66.67 | 0.19 | 0.39 | 0.96 |
| redisraft_restore_membership_reconstruction_failure | 0 | 2 | 150 | 2137 | 2 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |

## R-N, round 16

`"Predicate(at least 1 AppendEntriesResp -> RequestVoteResp where peers eq peers)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 5 | 2 | 2264 | 5 | 5 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 5 | 16 | 2252 | 5 | 5 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 5 | 22 | 2245 | 5 | 5 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 5 | 7 | 2259 | 5 | 5 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 5 | 3 | 2264 | 5 | 5 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 5 | 11 | 2266 | 5 | 5 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 5 | 7 | 2259 | 5 | 5 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 5 | 1 | 2265 | 5 | 5 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 5 | 14 | 2252 | 5 | 5 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 5 | 12 | 2255 | 5 | 5 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 5 | 7 | 2261 | 5 | 5 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 0 | 5 | 49 | 2224 | 5 | 5 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_flush_error_assertion | 0 | 5 | 8 | 2258 | 5 | 5 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 5 | 4 | 463 | 2047 | 9 | 1 | 55.56 | 1.07 | 2.10 | 4.96 |
| redisraft_membership_node_allocation_failure | 0 | 5 | 1 | 2265 | 5 | 5 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 5 | 24 | 2243 | 5 | 5 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 5 | 2 | 2264 | 5 | 5 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 5 | 5 | 331 | 2266 | 10 | 0 | 50.00 | 1.49 | 2.89 | 6.65 |
| redisraft_post_restore_empty_log_index_failure | 1 | 5 | 292 | 2031 | 6 | 4 | 16.67 | 0.34 | 0.67 | 1.58 |
| redisraft_requestvote_last_log_entry_decode_failure | 9 | 1 | 2046 | 540 | 10 | 0 | 90.00 | 0.44 | 0.87 | 2.15 |
| redisraft_restore_log_entry_decode_failure | 7 | 3 | 1021 | 1565 | 10 | 0 | 70.00 | 0.68 | 1.35 | 3.28 |
| redisraft_restore_membership_reconstruction_failure | 0 | 5 | 150 | 2134 | 5 | 5 | 0.00 | 0.00 | 0.00 | 0.00 |

## R-N, round 17

`"Predicate(at least 1 RequestVote -> AppendEntries where index gt index)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 53 | 2 | 2216 | 53 | 9 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 1 | 52 | 15 | 2205 | 53 | 9 | 1.89 | 6.25 | 2.90 | 2.19 |
| model_fuzz_http_poll_memory_failure | 0 | 53 | 22 | 2197 | 53 | 9 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 53 | 7 | 2211 | 53 | 9 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 53 | 3 | 2216 | 53 | 9 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 53 | 11 | 2218 | 53 | 9 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 53 | 7 | 2211 | 53 | 9 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 53 | 1 | 2217 | 53 | 9 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 53 | 14 | 2204 | 53 | 9 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 53 | 12 | 2207 | 53 | 9 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 53 | 7 | 2213 | 53 | 9 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 0 | 53 | 49 | 2176 | 53 | 9 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_flush_error_assertion | 0 | 53 | 8 | 2210 | 53 | 9 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 16 | 45 | 452 | 2006 | 61 | 1 | 26.23 | 3.42 | 6.05 | 11.24 |
| redisraft_membership_node_allocation_failure | 0 | 53 | 1 | 2217 | 53 | 9 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 3 | 50 | 21 | 2198 | 53 | 9 | 5.66 | 12.50 | 7.79 | 6.36 |
| redisraft_peer_connection_state_failure | 0 | 53 | 2 | 2216 | 53 | 9 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 9 | 53 | 327 | 2218 | 62 | 0 | 14.52 | 2.68 | 4.52 | 7.71 |
| redisraft_post_restore_empty_log_index_failure | 4 | 52 | 289 | 1984 | 56 | 6 | 7.14 | 1.37 | 2.29 | 3.87 |
| redisraft_requestvote_last_log_entry_decode_failure | 53 | 9 | 2002 | 532 | 62 | 0 | 85.48 | 2.58 | 5.01 | 11.51 |
| redisraft_restore_log_entry_decode_failure | 34 | 28 | 994 | 1540 | 62 | 0 | 54.84 | 3.31 | 6.24 | 13.32 |
| redisraft_restore_membership_reconstruction_failure | 9 | 44 | 141 | 2095 | 53 | 9 | 16.98 | 6.00 | 8.87 | 12.43 |

## R-N, round 18

`"Predicate(at least 1 RequestVote -> AppendEntries where peers eq peers)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 43 | 2 | 2226 | 43 | 12 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 1 | 42 | 15 | 2215 | 43 | 12 | 2.33 | 6.25 | 3.39 | 2.66 |
| model_fuzz_http_poll_memory_failure | 2 | 42 | 20 | 2208 | 44 | 11 | 4.55 | 9.09 | 6.06 | 5.05 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 43 | 7 | 2221 | 43 | 12 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 43 | 3 | 2226 | 43 | 12 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 43 | 11 | 2228 | 43 | 12 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 43 | 7 | 2221 | 43 | 12 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 43 | 1 | 2227 | 43 | 12 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 43 | 14 | 2214 | 43 | 12 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 43 | 12 | 2217 | 43 | 12 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 43 | 7 | 2223 | 43 | 12 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 0 | 43 | 49 | 2186 | 43 | 12 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_flush_error_assertion | 0 | 43 | 8 | 2220 | 43 | 12 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 16 | 36 | 452 | 2015 | 52 | 3 | 30.77 | 3.42 | 6.15 | 11.83 |
| redisraft_membership_node_allocation_failure | 0 | 43 | 1 | 2227 | 43 | 12 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 1 | 42 | 23 | 2206 | 43 | 12 | 2.33 | 4.17 | 2.99 | 2.55 |
| redisraft_peer_connection_state_failure | 0 | 43 | 2 | 2226 | 43 | 12 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 12 | 43 | 324 | 2228 | 55 | 0 | 21.82 | 3.57 | 6.14 | 10.79 |
| redisraft_post_restore_empty_log_index_failure | 7 | 37 | 286 | 1999 | 44 | 11 | 15.91 | 2.39 | 4.15 | 7.46 |
| redisraft_requestvote_last_log_entry_decode_failure | 45 | 10 | 2010 | 531 | 55 | 0 | 81.82 | 2.19 | 4.27 | 9.89 |
| redisraft_restore_log_entry_decode_failure | 28 | 27 | 1000 | 1541 | 55 | 0 | 50.91 | 2.72 | 5.17 | 11.22 |
| redisraft_restore_membership_reconstruction_failure | 4 | 39 | 146 | 2100 | 43 | 12 | 9.30 | 2.67 | 4.15 | 6.21 |

## R-N, round 19

`"Predicate(at least 1 RequestVote -> AppendEntries where index eq commit)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 1 | 2 | 2268 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 1 | 16 | 2256 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 1 | 22 | 2249 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 1 | 7 | 2263 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 1 | 3 | 2268 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 1 | 11 | 2270 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 1 | 7 | 2263 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 1 | 1 | 2269 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 1 | 14 | 2256 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 1 | 12 | 2259 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 1 | 7 | 2265 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 0 | 1 | 49 | 2228 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_flush_error_assertion | 0 | 1 | 8 | 2262 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 1 | 1 | 467 | 2050 | 2 | 0 | 50.00 | 0.21 | 0.43 | 1.05 |
| redisraft_membership_node_allocation_failure | 0 | 1 | 1 | 2269 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 1 | 24 | 2247 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 1 | 2 | 2268 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 1 | 1 | 335 | 2270 | 2 | 0 | 50.00 | 0.30 | 0.59 | 1.45 |
| redisraft_post_restore_empty_log_index_failure | 0 | 1 | 293 | 2035 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_requestvote_last_log_entry_decode_failure | 2 | 0 | 2053 | 541 | 2 | 0 | 100.00 | 0.10 | 0.19 | 0.48 |
| redisraft_restore_log_entry_decode_failure | 1 | 1 | 1027 | 1567 | 2 | 0 | 50.00 | 0.10 | 0.19 | 0.48 |
| redisraft_restore_membership_reconstruction_failure | 0 | 1 | 150 | 2138 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |

## R-N, round 20

`"Predicate(at least 1 RequestVote -> AppendEntries where peers isdisjoint peers)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 12 | 2 | 2257 | 12 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 12 | 16 | 2245 | 12 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 12 | 22 | 2238 | 12 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 12 | 7 | 2252 | 12 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 12 | 3 | 2257 | 12 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 12 | 11 | 2259 | 12 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 12 | 7 | 2252 | 12 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 12 | 1 | 2258 | 12 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 12 | 14 | 2245 | 12 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 1 | 11 | 11 | 2249 | 12 | 4 | 8.33 | 8.33 | 8.33 | 8.33 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 12 | 7 | 2254 | 12 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 0 | 12 | 49 | 2217 | 12 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_flush_error_assertion | 0 | 12 | 8 | 2251 | 12 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 6 | 10 | 462 | 2041 | 16 | 0 | 37.50 | 1.28 | 2.48 | 5.64 |
| redisraft_membership_node_allocation_failure | 0 | 12 | 1 | 2258 | 12 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 1 | 11 | 23 | 2237 | 12 | 4 | 8.33 | 4.17 | 5.56 | 6.94 |
| redisraft_peer_connection_state_failure | 0 | 12 | 2 | 2257 | 12 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 4 | 12 | 332 | 2259 | 16 | 0 | 25.00 | 1.19 | 2.27 | 5.00 |
| redisraft_post_restore_empty_log_index_failure | 1 | 12 | 292 | 2024 | 13 | 3 | 7.69 | 0.34 | 0.65 | 1.45 |
| redisraft_requestvote_last_log_entry_decode_failure | 14 | 2 | 2041 | 539 | 16 | 0 | 87.50 | 0.68 | 1.35 | 3.30 |
| redisraft_restore_log_entry_decode_failure | 10 | 6 | 1018 | 1562 | 16 | 0 | 62.50 | 0.97 | 1.92 | 4.58 |
| redisraft_restore_membership_reconstruction_failure | 1 | 11 | 149 | 2128 | 12 | 4 | 8.33 | 0.67 | 1.23 | 2.53 |

## R-N, round 21

`"Predicate(at least 1 AppendEntries -> RequestVote where peers isdisjoint peers)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 57 | 2 | 2212 | 57 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 57 | 16 | 2200 | 57 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 57 | 22 | 2193 | 57 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 57 | 7 | 2207 | 57 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 57 | 3 | 2212 | 57 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 57 | 11 | 2214 | 57 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 1 | 56 | 6 | 2208 | 57 | 3 | 1.75 | 14.29 | 3.12 | 2.13 |
| redis_crash_report_thread_shutdown_failure | 0 | 57 | 1 | 2213 | 57 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 57 | 14 | 2200 | 57 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 57 | 12 | 2203 | 57 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 57 | 7 | 2209 | 57 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 0 | 57 | 49 | 2172 | 57 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_flush_error_assertion | 0 | 57 | 8 | 2206 | 57 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 11 | 49 | 457 | 2002 | 60 | 0 | 18.33 | 2.35 | 4.17 | 7.77 |
| redisraft_membership_node_allocation_failure | 0 | 57 | 1 | 2213 | 57 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 57 | 24 | 2191 | 57 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 57 | 2 | 2212 | 57 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 3 | 57 | 333 | 2214 | 60 | 0 | 5.00 | 0.89 | 1.52 | 2.60 |
| redisraft_post_restore_empty_log_index_failure | 1 | 57 | 292 | 1979 | 58 | 2 | 1.72 | 0.34 | 0.57 | 0.95 |
| redisraft_requestvote_last_log_entry_decode_failure | 58 | 2 | 1997 | 539 | 60 | 0 | 96.67 | 2.82 | 5.48 | 12.64 |
| redisraft_restore_log_entry_decode_failure | 25 | 35 | 1003 | 1533 | 60 | 0 | 41.67 | 2.43 | 4.60 | 9.86 |
| redisraft_restore_membership_reconstruction_failure | 2 | 55 | 148 | 2084 | 57 | 3 | 3.51 | 1.33 | 1.93 | 2.65 |

## R-N, round 22

`"Predicate(at least 1 AppendEntries -> RequestVote where peers eq peers)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 42 | 2 | 2227 | 42 | 6 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 42 | 16 | 2215 | 42 | 6 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 42 | 22 | 2208 | 42 | 6 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 42 | 7 | 2222 | 42 | 6 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 42 | 3 | 2227 | 42 | 6 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 42 | 11 | 2229 | 42 | 6 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 42 | 7 | 2222 | 42 | 6 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 42 | 1 | 2228 | 42 | 6 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 42 | 14 | 2215 | 42 | 6 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 42 | 12 | 2218 | 42 | 6 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 42 | 7 | 2224 | 42 | 6 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 0 | 42 | 49 | 2187 | 42 | 6 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_flush_error_assertion | 0 | 42 | 8 | 2221 | 42 | 6 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 8 | 37 | 460 | 2014 | 45 | 3 | 17.78 | 1.71 | 3.12 | 6.17 |
| redisraft_membership_node_allocation_failure | 0 | 42 | 1 | 2228 | 42 | 6 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 42 | 24 | 2206 | 42 | 6 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 42 | 2 | 2227 | 42 | 6 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 6 | 42 | 330 | 2229 | 48 | 0 | 12.50 | 1.79 | 3.12 | 5.68 |
| redisraft_post_restore_empty_log_index_failure | 2 | 40 | 291 | 1996 | 42 | 6 | 4.76 | 0.68 | 1.19 | 2.17 |
| redisraft_requestvote_last_log_entry_decode_failure | 45 | 3 | 2010 | 538 | 48 | 0 | 93.75 | 2.19 | 4.28 | 10.01 |
| redisraft_restore_log_entry_decode_failure | 18 | 30 | 1010 | 1538 | 48 | 0 | 37.50 | 1.75 | 3.35 | 7.38 |
| redisraft_restore_membership_reconstruction_failure | 3 | 39 | 147 | 2100 | 42 | 6 | 7.14 | 2.00 | 3.12 | 4.72 |

## R-N, round 23

`"Predicate(at least 1 AppendEntries -> AppendEntries where term gt term)" > 1`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 20 | 2 | 2249 | 20 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 20 | 16 | 2237 | 20 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 20 | 22 | 2230 | 20 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 20 | 7 | 2244 | 20 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 20 | 3 | 2249 | 20 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 1 | 20 | 10 | 2251 | 21 | 1 | 4.76 | 9.09 | 6.25 | 5.26 |
| redis_crash_report_memory_test_failure | 0 | 20 | 7 | 2244 | 20 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 20 | 1 | 2250 | 20 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 20 | 14 | 2237 | 20 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 20 | 12 | 2240 | 20 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 20 | 7 | 2246 | 20 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 0 | 20 | 49 | 2209 | 20 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_flush_error_assertion | 0 | 20 | 8 | 2243 | 20 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 1 | 20 | 467 | 2031 | 21 | 1 | 4.76 | 0.21 | 0.41 | 0.91 |
| redisraft_membership_node_allocation_failure | 0 | 20 | 1 | 2250 | 20 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 20 | 24 | 2228 | 20 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 20 | 2 | 2249 | 20 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 1 | 20 | 335 | 2251 | 21 | 1 | 4.76 | 0.30 | 0.56 | 1.19 |
| redisraft_post_restore_empty_log_index_failure | 12 | 9 | 281 | 2027 | 21 | 1 | 57.14 | 4.10 | 7.64 | 15.92 |
| redisraft_requestvote_last_log_entry_decode_failure | 9 | 12 | 2046 | 529 | 21 | 1 | 42.86 | 0.44 | 0.87 | 2.10 |
| redisraft_restore_log_entry_decode_failure | 6 | 15 | 1022 | 1553 | 21 | 1 | 28.57 | 0.58 | 1.14 | 2.70 |
| redisraft_restore_membership_reconstruction_failure | 1 | 19 | 149 | 2120 | 20 | 2 | 5.00 | 0.67 | 1.18 | 2.17 |

## R-N, round 24

`"Predicate(at least 1 RequestVote -> RequestVote where index eq index)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 539 | 2 | 1730 | 539 | 104 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 539 | 16 | 1718 | 539 | 104 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 4 | 535 | 18 | 1715 | 539 | 104 | 0.74 | 18.18 | 1.43 | 0.92 |
| model_fuzz_message_id_registry_concurrency_failure | 1 | 538 | 6 | 1726 | 539 | 104 | 0.19 | 14.29 | 0.37 | 0.23 |
| model_fuzz_message_queue_mutex_corruption | 1 | 538 | 2 | 1731 | 539 | 104 | 0.19 | 33.33 | 0.37 | 0.23 |
| process_heap_corruption_detected_by_allocator | 2 | 539 | 9 | 1732 | 541 | 102 | 0.37 | 18.18 | 0.72 | 0.46 |
| redis_crash_report_memory_test_failure | 2 | 537 | 5 | 1727 | 539 | 104 | 0.37 | 28.57 | 0.73 | 0.46 |
| redis_crash_report_thread_shutdown_failure | 0 | 539 | 1 | 1731 | 539 | 104 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 539 | 14 | 1718 | 539 | 104 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 5 | 534 | 7 | 1726 | 539 | 104 | 0.93 | 41.67 | 1.81 | 1.15 |
| redisraft_appendentries_send_log_entry_decode_failure | 1 | 538 | 6 | 1728 | 539 | 104 | 0.19 | 14.29 | 0.37 | 0.23 |
| redisraft_apply_log_entry_decode_failure | 14 | 527 | 35 | 1702 | 541 | 102 | 2.59 | 28.57 | 4.75 | 3.16 |
| redisraft_flush_error_assertion | 3 | 536 | 5 | 1727 | 539 | 104 | 0.56 | 37.50 | 1.10 | 0.69 |
| redisraft_info_log_entry_decode_failure | 126 | 488 | 342 | 1563 | 614 | 29 | 20.52 | 26.92 | 23.29 | 21.55 |
| redisraft_membership_node_allocation_failure | 0 | 539 | 1 | 1731 | 539 | 104 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 6 | 533 | 18 | 1715 | 539 | 104 | 1.11 | 25.00 | 2.13 | 1.38 |
| redisraft_peer_connection_state_failure | 0 | 539 | 2 | 1730 | 539 | 104 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 102 | 539 | 234 | 1732 | 641 | 2 | 15.91 | 30.36 | 20.88 | 17.59 |
| redisraft_post_restore_empty_log_index_failure | 44 | 508 | 249 | 1528 | 552 | 91 | 7.97 | 15.02 | 10.41 | 8.80 |
| redisraft_requestvote_last_log_entry_decode_failure | 531 | 108 | 1524 | 433 | 639 | 4 | 83.10 | 25.84 | 39.42 | 57.58 |
| redisraft_restore_log_entry_decode_failure | 274 | 364 | 754 | 1204 | 638 | 5 | 42.95 | 26.65 | 32.89 | 38.27 |
| redisraft_restore_membership_reconstruction_failure | 42 | 503 | 108 | 1636 | 545 | 98 | 7.71 | 28.00 | 12.09 | 9.01 |

## R-N, round 25

`"Predicate(at least 1 RequestVote -> RequestVote where index ne index)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 31 | 2 | 2238 | 31 | 6 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 31 | 16 | 2226 | 31 | 6 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 31 | 22 | 2219 | 31 | 6 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 31 | 7 | 2233 | 31 | 6 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 31 | 3 | 2238 | 31 | 6 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 31 | 11 | 2240 | 31 | 6 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 31 | 7 | 2233 | 31 | 6 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 31 | 1 | 2239 | 31 | 6 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 31 | 14 | 2226 | 31 | 6 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 31 | 12 | 2229 | 31 | 6 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 31 | 7 | 2235 | 31 | 6 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 1 | 30 | 48 | 2199 | 31 | 6 | 3.23 | 2.04 | 2.50 | 2.89 |
| redisraft_flush_error_assertion | 0 | 31 | 8 | 2232 | 31 | 6 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 7 | 27 | 461 | 2024 | 34 | 3 | 20.59 | 1.50 | 2.79 | 5.79 |
| redisraft_membership_node_allocation_failure | 0 | 31 | 1 | 2239 | 31 | 6 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 31 | 24 | 2217 | 31 | 6 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 31 | 2 | 2238 | 31 | 6 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 6 | 31 | 330 | 2240 | 37 | 0 | 16.22 | 1.79 | 3.22 | 6.20 |
| redisraft_post_restore_empty_log_index_failure | 4 | 28 | 289 | 2008 | 32 | 5 | 12.50 | 1.37 | 2.46 | 4.75 |
| redisraft_requestvote_last_log_entry_decode_failure | 30 | 7 | 2025 | 534 | 37 | 0 | 81.08 | 1.46 | 2.87 | 6.81 |
| redisraft_restore_log_entry_decode_failure | 16 | 21 | 1012 | 1547 | 37 | 0 | 43.24 | 1.56 | 3.00 | 6.80 |
| redisraft_restore_membership_reconstruction_failure | 1 | 31 | 149 | 2108 | 32 | 5 | 3.12 | 0.67 | 1.10 | 1.80 |

## R-N, round 26

`"Predicate(at least 2 AppendEntriesResp -> RequestVote where index lt index)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 1 | 45 | 1 | 2224 | 46 | 4 | 2.17 | 50.00 | 4.17 | 2.69 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 46 | 16 | 2211 | 46 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 46 | 22 | 2204 | 46 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 46 | 7 | 2218 | 46 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 46 | 3 | 2223 | 46 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 46 | 11 | 2225 | 46 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 46 | 7 | 2218 | 46 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 46 | 1 | 2224 | 46 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 46 | 14 | 2211 | 46 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 3 | 44 | 9 | 2216 | 47 | 3 | 6.38 | 25.00 | 10.17 | 7.50 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 46 | 7 | 2220 | 46 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 2 | 44 | 47 | 2185 | 46 | 4 | 4.35 | 4.08 | 4.21 | 4.29 |
| redisraft_flush_error_assertion | 0 | 46 | 8 | 2217 | 46 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 9 | 40 | 459 | 2011 | 49 | 1 | 18.37 | 1.92 | 3.48 | 6.78 |
| redisraft_membership_node_allocation_failure | 0 | 46 | 1 | 2224 | 46 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 46 | 24 | 2202 | 46 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 46 | 2 | 2223 | 46 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 4 | 46 | 332 | 2225 | 50 | 0 | 8.00 | 1.19 | 2.07 | 3.73 |
| redisraft_post_restore_empty_log_index_failure | 4 | 42 | 289 | 1994 | 46 | 4 | 8.70 | 1.37 | 2.36 | 4.19 |
| redisraft_requestvote_last_log_entry_decode_failure | 40 | 9 | 2015 | 532 | 49 | 1 | 81.63 | 1.95 | 3.80 | 8.88 |
| redisraft_restore_log_entry_decode_failure | 17 | 33 | 1011 | 1535 | 50 | 0 | 34.00 | 1.65 | 3.15 | 6.92 |
| redisraft_restore_membership_reconstruction_failure | 1 | 45 | 149 | 2094 | 46 | 4 | 2.17 | 0.67 | 1.02 | 1.50 |

## R-N, round 27

`"Predicate(at least 2 AppendEntriesResp -> RequestVote where index eq index)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 26 | 2 | 2243 | 26 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 26 | 16 | 2231 | 26 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 26 | 22 | 2224 | 26 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 26 | 7 | 2238 | 26 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 26 | 3 | 2243 | 26 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 26 | 11 | 2245 | 26 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 26 | 7 | 2238 | 26 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 26 | 1 | 2244 | 26 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 26 | 14 | 2231 | 26 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 1 | 25 | 11 | 2235 | 26 | 4 | 3.85 | 8.33 | 5.26 | 4.31 |
| redisraft_appendentries_send_log_entry_decode_failure | 1 | 26 | 6 | 2240 | 27 | 3 | 3.70 | 14.29 | 5.88 | 4.35 |
| redisraft_apply_log_entry_decode_failure | 1 | 25 | 48 | 2204 | 26 | 4 | 3.85 | 2.04 | 2.67 | 3.27 |
| redisraft_flush_error_assertion | 0 | 26 | 8 | 2237 | 26 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 4 | 24 | 464 | 2027 | 28 | 2 | 14.29 | 0.85 | 1.61 | 3.45 |
| redisraft_membership_node_allocation_failure | 0 | 26 | 1 | 2244 | 26 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 26 | 24 | 2222 | 26 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 26 | 2 | 2243 | 26 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 4 | 26 | 332 | 2245 | 30 | 0 | 13.33 | 1.19 | 2.19 | 4.39 |
| redisraft_post_restore_empty_log_index_failure | 1 | 25 | 292 | 2011 | 26 | 4 | 3.85 | 0.34 | 0.63 | 1.26 |
| redisraft_requestvote_last_log_entry_decode_failure | 25 | 4 | 2030 | 537 | 29 | 1 | 86.21 | 1.22 | 2.40 | 5.76 |
| redisraft_restore_log_entry_decode_failure | 11 | 18 | 1017 | 1550 | 29 | 1 | 37.93 | 1.07 | 2.08 | 4.81 |
| redisraft_restore_membership_reconstruction_failure | 2 | 24 | 148 | 2115 | 26 | 4 | 7.69 | 1.33 | 2.27 | 3.94 |

## R-N, round 28

`"Predicate(at least 2 AppendEntriesResp -> RequestVote where index gt index)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 2 | 2 | 2267 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 2 | 16 | 2255 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 2 | 22 | 2248 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 2 | 7 | 2262 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 2 | 3 | 2267 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 2 | 11 | 2269 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 2 | 7 | 2262 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 2 | 1 | 2268 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 2 | 14 | 2255 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 2 | 12 | 2258 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 2 | 7 | 2264 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 0 | 2 | 49 | 2227 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_flush_error_assertion | 0 | 2 | 8 | 2261 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 0 | 2 | 468 | 2049 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_membership_node_allocation_failure | 0 | 2 | 1 | 2268 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 2 | 24 | 2246 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 2 | 2 | 2267 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 0 | 2 | 336 | 2269 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_post_restore_empty_log_index_failure | 0 | 2 | 293 | 2034 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_requestvote_last_log_entry_decode_failure | 2 | 0 | 2053 | 541 | 2 | 0 | 100.00 | 0.10 | 0.19 | 0.48 |
| redisraft_restore_log_entry_decode_failure | 1 | 1 | 1027 | 1567 | 2 | 0 | 50.00 | 0.10 | 0.19 | 0.48 |
| redisraft_restore_membership_reconstruction_failure | 0 | 2 | 150 | 2137 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |

## R-N, round 29

`"Predicate(at least 1 RequestVote -> AppendEntriesResp where peers eq peers)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 339 | 2 | 1930 | 339 | 39 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 2 | 337 | 14 | 1920 | 339 | 39 | 0.59 | 12.50 | 1.13 | 0.73 |
| model_fuzz_http_poll_memory_failure | 3 | 336 | 19 | 1914 | 339 | 39 | 0.88 | 13.64 | 1.66 | 1.09 |
| model_fuzz_message_id_registry_concurrency_failure | 1 | 338 | 6 | 1926 | 339 | 39 | 0.29 | 14.29 | 0.58 | 0.37 |
| model_fuzz_message_queue_mutex_corruption | 0 | 339 | 3 | 1930 | 339 | 39 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 2 | 339 | 9 | 1932 | 341 | 37 | 0.59 | 18.18 | 1.14 | 0.73 |
| redis_crash_report_memory_test_failure | 0 | 339 | 7 | 1925 | 339 | 39 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 1 | 338 | 0 | 1932 | 339 | 39 | 0.29 | 100.00 | 0.59 | 0.37 |
| redisraft_appendentries_log_file_write_failure | 0 | 339 | 14 | 1918 | 339 | 39 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 1 | 338 | 11 | 1922 | 339 | 39 | 0.29 | 8.33 | 0.57 | 0.37 |
| redisraft_appendentries_send_log_entry_decode_failure | 2 | 338 | 5 | 1928 | 340 | 38 | 0.59 | 28.57 | 1.15 | 0.73 |
| redisraft_apply_log_entry_decode_failure | 6 | 335 | 43 | 1894 | 341 | 37 | 1.76 | 12.24 | 3.08 | 2.12 |
| redisraft_flush_error_assertion | 2 | 337 | 6 | 1926 | 339 | 39 | 0.59 | 25.00 | 1.15 | 0.73 |
| redisraft_info_log_entry_decode_failure | 57 | 307 | 411 | 1744 | 364 | 14 | 15.66 | 12.18 | 13.70 | 14.81 |
| redisraft_membership_node_allocation_failure | 1 | 338 | 0 | 1932 | 339 | 39 | 0.29 | 100.00 | 0.59 | 0.37 |
| redisraft_missing_membership_node_on_apply | 1 | 338 | 23 | 1910 | 339 | 39 | 0.29 | 4.17 | 0.55 | 0.36 |
| redisraft_peer_connection_state_failure | 1 | 338 | 1 | 1931 | 339 | 39 | 0.29 | 50.00 | 0.59 | 0.37 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 37 | 339 | 299 | 1932 | 376 | 2 | 9.84 | 11.01 | 10.39 | 10.05 |
| redisraft_post_restore_empty_log_index_failure | 26 | 320 | 267 | 1716 | 346 | 32 | 7.51 | 8.87 | 8.14 | 7.75 |
| redisraft_requestvote_last_log_entry_decode_failure | 320 | 55 | 1735 | 486 | 375 | 3 | 85.33 | 15.57 | 26.34 | 45.01 |
| redisraft_restore_log_entry_decode_failure | 140 | 235 | 888 | 1333 | 375 | 3 | 37.33 | 13.62 | 19.96 | 27.69 |
| redisraft_restore_membership_reconstruction_failure | 20 | 322 | 130 | 1817 | 342 | 36 | 5.85 | 13.33 | 8.13 | 6.59 |

## R-N, round 30

`"Predicate(at least 1 RequestVote -> AppendEntriesResp where peers ne peers)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 28 | 2 | 2241 | 28 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 28 | 16 | 2229 | 28 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 28 | 22 | 2222 | 28 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 28 | 7 | 2236 | 28 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 28 | 3 | 2241 | 28 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 28 | 11 | 2243 | 28 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 28 | 7 | 2236 | 28 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 28 | 1 | 2242 | 28 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 28 | 14 | 2229 | 28 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 28 | 12 | 2232 | 28 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 28 | 7 | 2238 | 28 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 1 | 27 | 48 | 2202 | 28 | 3 | 3.57 | 2.04 | 2.60 | 3.11 |
| redisraft_flush_error_assertion | 0 | 28 | 8 | 2235 | 28 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 7 | 24 | 461 | 2027 | 31 | 0 | 22.58 | 1.50 | 2.81 | 5.91 |
| redisraft_membership_node_allocation_failure | 0 | 28 | 1 | 2242 | 28 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 28 | 24 | 2220 | 28 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 28 | 2 | 2241 | 28 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 3 | 28 | 333 | 2243 | 31 | 0 | 9.68 | 0.89 | 1.63 | 3.26 |
| redisraft_post_restore_empty_log_index_failure | 3 | 25 | 290 | 2011 | 28 | 3 | 10.71 | 1.02 | 1.87 | 3.70 |
| redisraft_requestvote_last_log_entry_decode_failure | 25 | 6 | 2030 | 535 | 31 | 0 | 80.65 | 1.22 | 2.40 | 5.74 |
| redisraft_restore_log_entry_decode_failure | 10 | 21 | 1018 | 1547 | 31 | 0 | 32.26 | 0.97 | 1.89 | 4.34 |
| redisraft_restore_membership_reconstruction_failure | 6 | 23 | 144 | 2116 | 29 | 2 | 20.69 | 4.00 | 6.70 | 11.28 |

## R-N, round 31

`"Predicate(at least 1 AppendEntriesResp -> RequestVote where term eq term)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 4 | 2 | 2265 | 4 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 4 | 16 | 2253 | 4 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 4 | 22 | 2246 | 4 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 4 | 7 | 2260 | 4 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 4 | 3 | 2265 | 4 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 4 | 11 | 2267 | 4 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 4 | 7 | 2260 | 4 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 4 | 1 | 2266 | 4 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 4 | 14 | 2253 | 4 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 4 | 12 | 2256 | 4 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 4 | 7 | 2262 | 4 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 0 | 4 | 49 | 2225 | 4 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_flush_error_assertion | 0 | 4 | 8 | 2259 | 4 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 0 | 4 | 468 | 2047 | 4 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_membership_node_allocation_failure | 0 | 4 | 1 | 2266 | 4 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 4 | 24 | 2244 | 4 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 1 | 3 | 1 | 2266 | 4 | 1 | 25.00 | 50.00 | 33.33 | 27.78 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 1 | 4 | 335 | 2267 | 5 | 0 | 20.00 | 0.30 | 0.59 | 1.40 |
| redisraft_post_restore_empty_log_index_failure | 0 | 4 | 293 | 2032 | 4 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_requestvote_last_log_entry_decode_failure | 3 | 2 | 2052 | 539 | 5 | 0 | 60.00 | 0.15 | 0.29 | 0.72 |
| redisraft_restore_log_entry_decode_failure | 2 | 3 | 1026 | 1565 | 5 | 0 | 40.00 | 0.19 | 0.39 | 0.95 |
| redisraft_restore_membership_reconstruction_failure | 0 | 4 | 150 | 2135 | 4 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |

## R-N, round 32

`"Predicate(at least 1 AppendEntriesResp -> RequestVote where peers eq peers)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 87 | 2 | 2182 | 87 | 7 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 2 | 86 | 14 | 2171 | 88 | 6 | 2.27 | 12.50 | 3.85 | 2.72 |
| model_fuzz_http_poll_memory_failure | 1 | 86 | 21 | 2164 | 87 | 7 | 1.15 | 4.55 | 1.83 | 1.35 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 87 | 7 | 2177 | 87 | 7 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 87 | 3 | 2182 | 87 | 7 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 87 | 11 | 2184 | 87 | 7 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 87 | 7 | 2177 | 87 | 7 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 87 | 1 | 2183 | 87 | 7 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 87 | 14 | 2170 | 87 | 7 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 87 | 12 | 2173 | 87 | 7 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 1 | 86 | 6 | 2180 | 87 | 7 | 1.15 | 14.29 | 2.13 | 1.41 |
| redisraft_apply_log_entry_decode_failure | 2 | 85 | 47 | 2144 | 87 | 7 | 2.30 | 4.08 | 2.94 | 2.52 |
| redisraft_flush_error_assertion | 0 | 87 | 8 | 2176 | 87 | 7 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 9 | 83 | 459 | 1968 | 92 | 2 | 9.78 | 1.92 | 3.21 | 5.38 |
| redisraft_membership_node_allocation_failure | 0 | 87 | 1 | 2183 | 87 | 7 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 87 | 24 | 2161 | 87 | 7 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 87 | 2 | 2182 | 87 | 7 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 7 | 87 | 329 | 2184 | 94 | 0 | 7.45 | 2.08 | 3.26 | 4.92 |
| redisraft_post_restore_empty_log_index_failure | 12 | 77 | 281 | 1959 | 89 | 5 | 13.48 | 4.10 | 6.28 | 9.24 |
| redisraft_requestvote_last_log_entry_decode_failure | 77 | 17 | 1978 | 524 | 94 | 0 | 81.91 | 3.75 | 7.17 | 15.84 |
| redisraft_restore_log_entry_decode_failure | 28 | 66 | 1000 | 1502 | 94 | 0 | 29.79 | 2.72 | 4.99 | 9.97 |
| redisraft_restore_membership_reconstruction_failure | 1 | 86 | 149 | 2053 | 87 | 7 | 1.15 | 0.67 | 0.84 | 1.00 |

## R-N, round 33

`"Predicate(at least 1 AppendEntriesResp -> AppendEntriesResp where term gt term)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 8 | 2 | 2261 | 8 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 1 | 7 | 15 | 2250 | 8 | 2 | 12.50 | 6.25 | 8.33 | 10.42 |
| model_fuzz_http_poll_memory_failure | 0 | 8 | 22 | 2242 | 8 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 8 | 7 | 2256 | 8 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 8 | 3 | 2261 | 8 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 2 | 8 | 9 | 2263 | 10 | 0 | 20.00 | 18.18 | 19.05 | 19.61 |
| redis_crash_report_memory_test_failure | 0 | 8 | 7 | 2256 | 8 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 8 | 1 | 2262 | 8 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 8 | 14 | 2249 | 8 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 8 | 12 | 2252 | 8 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 8 | 7 | 2258 | 8 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 0 | 8 | 49 | 2221 | 8 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_flush_error_assertion | 0 | 8 | 8 | 2255 | 8 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 0 | 8 | 468 | 2043 | 8 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_membership_node_allocation_failure | 0 | 8 | 1 | 2262 | 8 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 8 | 24 | 2240 | 8 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 8 | 2 | 2261 | 8 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 0 | 8 | 336 | 2263 | 8 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_post_restore_empty_log_index_failure | 9 | 1 | 284 | 2035 | 10 | 0 | 90.00 | 3.07 | 5.94 | 13.51 |
| redisraft_requestvote_last_log_entry_decode_failure | 1 | 7 | 2054 | 534 | 8 | 2 | 12.50 | 0.05 | 0.10 | 0.24 |
| redisraft_restore_log_entry_decode_failure | 0 | 8 | 1028 | 1560 | 8 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_restore_membership_reconstruction_failure | 0 | 8 | 150 | 2131 | 8 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |

## R-N, round 34

`"Predicate(at least 1 AppendEntriesResp -> RequestVote where peers isdisjoint peers)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 2 | 2 | 2267 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 2 | 16 | 2255 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 2 | 22 | 2248 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 2 | 7 | 2262 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 2 | 3 | 2267 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 2 | 11 | 2269 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 2 | 7 | 2262 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 2 | 1 | 2268 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 2 | 14 | 2255 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 2 | 12 | 2258 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 2 | 7 | 2264 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 0 | 2 | 49 | 2227 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_flush_error_assertion | 0 | 2 | 8 | 2261 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 0 | 2 | 468 | 2049 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_membership_node_allocation_failure | 0 | 2 | 1 | 2268 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 2 | 24 | 2246 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 2 | 2 | 2267 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 0 | 2 | 336 | 2269 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_post_restore_empty_log_index_failure | 2 | 0 | 291 | 2036 | 2 | 0 | 100.00 | 0.68 | 1.36 | 3.32 |
| redisraft_requestvote_last_log_entry_decode_failure | 0 | 2 | 2055 | 539 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_restore_log_entry_decode_failure | 0 | 2 | 1028 | 1566 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_restore_membership_reconstruction_failure | 0 | 2 | 150 | 2137 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |

## R-N, round 35

`"Predicate(at least 2 AppendEntriesResp -> AppendEntriesResp where term eq term)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 77 | 2 | 2192 | 77 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 77 | 16 | 2180 | 77 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 2 | 75 | 20 | 2175 | 77 | 4 | 2.60 | 9.09 | 4.04 | 3.03 |
| model_fuzz_message_id_registry_concurrency_failure | 2 | 75 | 5 | 2189 | 77 | 4 | 2.60 | 28.57 | 4.76 | 3.17 |
| model_fuzz_message_queue_mutex_corruption | 1 | 76 | 2 | 2193 | 77 | 4 | 1.30 | 33.33 | 2.50 | 1.61 |
| process_heap_corruption_detected_by_allocator | 0 | 77 | 11 | 2194 | 77 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 77 | 7 | 2187 | 77 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 77 | 1 | 2193 | 77 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 77 | 14 | 2180 | 77 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 1 | 76 | 11 | 2184 | 77 | 4 | 1.30 | 8.33 | 2.25 | 1.56 |
| redisraft_appendentries_send_log_entry_decode_failure | 1 | 76 | 6 | 2190 | 77 | 4 | 1.30 | 14.29 | 2.38 | 1.59 |
| redisraft_apply_log_entry_decode_failure | 4 | 74 | 45 | 2155 | 78 | 3 | 5.13 | 8.16 | 6.30 | 5.54 |
| redisraft_flush_error_assertion | 1 | 76 | 7 | 2187 | 77 | 4 | 1.30 | 12.50 | 2.35 | 1.58 |
| redisraft_info_log_entry_decode_failure | 9 | 70 | 459 | 1981 | 79 | 2 | 11.39 | 1.92 | 3.29 | 5.74 |
| redisraft_membership_node_allocation_failure | 0 | 77 | 1 | 2193 | 77 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 77 | 24 | 2171 | 77 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 77 | 2 | 2192 | 77 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 4 | 77 | 332 | 2194 | 81 | 0 | 4.94 | 1.19 | 1.92 | 3.03 |
| redisraft_post_restore_empty_log_index_failure | 20 | 58 | 273 | 1978 | 78 | 3 | 25.64 | 6.83 | 10.78 | 16.53 |
| redisraft_requestvote_last_log_entry_decode_failure | 51 | 29 | 2004 | 512 | 80 | 1 | 63.75 | 2.48 | 4.78 | 10.74 |
| redisraft_restore_log_entry_decode_failure | 20 | 60 | 1008 | 1508 | 80 | 1 | 25.00 | 1.95 | 3.61 | 7.42 |
| redisraft_restore_membership_reconstruction_failure | 3 | 74 | 147 | 2065 | 77 | 4 | 3.90 | 2.00 | 2.64 | 3.28 |

## R-N, round 36

`"Predicate(at least 1 AppendEntries -> AppendEntries where term gt term)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 1 | 21 | 1 | 2248 | 22 | 0 | 4.55 | 50.00 | 8.33 | 5.56 |
| model_fuzz_http_handler_lifecycle_failure | 2 | 20 | 14 | 2237 | 22 | 0 | 9.09 | 12.50 | 10.53 | 9.62 |
| model_fuzz_http_poll_memory_failure | 1 | 21 | 21 | 2229 | 22 | 0 | 4.55 | 4.55 | 4.55 | 4.55 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 22 | 7 | 2242 | 22 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 22 | 3 | 2247 | 22 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 22 | 11 | 2249 | 22 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 22 | 7 | 2242 | 22 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 22 | 1 | 2248 | 22 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 22 | 14 | 2235 | 22 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 22 | 12 | 2238 | 22 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 22 | 7 | 2244 | 22 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 1 | 21 | 48 | 2208 | 22 | 0 | 4.55 | 2.04 | 2.82 | 3.65 |
| redisraft_flush_error_assertion | 0 | 22 | 8 | 2241 | 22 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 0 | 22 | 468 | 2029 | 22 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_membership_node_allocation_failure | 0 | 22 | 1 | 2248 | 22 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 22 | 24 | 2226 | 22 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 22 | 2 | 2247 | 22 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 0 | 22 | 336 | 2249 | 22 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_post_restore_empty_log_index_failure | 19 | 3 | 274 | 2033 | 22 | 0 | 86.36 | 6.48 | 12.06 | 24.93 |
| redisraft_requestvote_last_log_entry_decode_failure | 1 | 21 | 2054 | 520 | 22 | 0 | 4.55 | 0.05 | 0.10 | 0.23 |
| redisraft_restore_log_entry_decode_failure | 0 | 22 | 1028 | 1546 | 22 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_restore_membership_reconstruction_failure | 0 | 22 | 150 | 2117 | 22 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |

## R-N, round 37

`"Predicate(at least 1 AppendEntriesResp -> AppendEntriesResp where term eq term)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 119 | 2 | 2150 | 119 | 14 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 1 | 118 | 15 | 2139 | 119 | 14 | 0.84 | 6.25 | 1.48 | 1.02 |
| model_fuzz_http_poll_memory_failure | 5 | 114 | 17 | 2136 | 119 | 14 | 4.20 | 22.73 | 7.09 | 5.02 |
| model_fuzz_message_id_registry_concurrency_failure | 2 | 117 | 5 | 2147 | 119 | 14 | 1.68 | 28.57 | 3.17 | 2.07 |
| model_fuzz_message_queue_mutex_corruption | 0 | 119 | 3 | 2150 | 119 | 14 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 4 | 119 | 7 | 2152 | 123 | 10 | 3.25 | 36.36 | 5.97 | 3.98 |
| redis_crash_report_memory_test_failure | 0 | 119 | 7 | 2145 | 119 | 14 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 119 | 1 | 2151 | 119 | 14 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 119 | 14 | 2138 | 119 | 14 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 119 | 12 | 2141 | 119 | 14 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 119 | 7 | 2147 | 119 | 14 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 10 | 110 | 39 | 2119 | 120 | 13 | 8.33 | 20.41 | 11.83 | 9.45 |
| redisraft_flush_error_assertion | 2 | 117 | 6 | 2146 | 119 | 14 | 1.68 | 25.00 | 3.15 | 2.07 |
| redisraft_info_log_entry_decode_failure | 11 | 114 | 457 | 1937 | 125 | 8 | 8.80 | 2.35 | 3.71 | 5.68 |
| redisraft_membership_node_allocation_failure | 0 | 119 | 1 | 2151 | 119 | 14 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 119 | 24 | 2129 | 119 | 14 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 119 | 2 | 2150 | 119 | 14 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 10 | 119 | 326 | 2152 | 129 | 4 | 7.75 | 2.98 | 4.30 | 5.87 |
| redisraft_post_restore_empty_log_index_failure | 61 | 63 | 232 | 1973 | 124 | 9 | 49.19 | 20.82 | 29.26 | 38.66 |
| redisraft_requestvote_last_log_entry_decode_failure | 56 | 72 | 1999 | 469 | 128 | 5 | 43.75 | 2.73 | 5.13 | 10.91 |
| redisraft_restore_log_entry_decode_failure | 22 | 106 | 1006 | 1462 | 128 | 5 | 17.19 | 2.14 | 3.81 | 7.14 |
| redisraft_restore_membership_reconstruction_failure | 5 | 115 | 145 | 2024 | 120 | 13 | 4.17 | 3.33 | 3.70 | 3.97 |

## R-N, round 38

`"Predicate(at least 1 AppendEntries -> AppendEntries where commit eq commit)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 35 | 2 | 2234 | 35 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 1 | 34 | 15 | 2223 | 35 | 3 | 2.86 | 6.25 | 3.92 | 3.21 |
| model_fuzz_http_poll_memory_failure | 0 | 35 | 22 | 2215 | 35 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 35 | 7 | 2229 | 35 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 35 | 3 | 2234 | 35 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 35 | 11 | 2236 | 35 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 35 | 7 | 2229 | 35 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 35 | 1 | 2235 | 35 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 35 | 14 | 2222 | 35 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 35 | 12 | 2225 | 35 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 35 | 7 | 2231 | 35 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 1 | 34 | 48 | 2195 | 35 | 3 | 2.86 | 2.04 | 2.38 | 2.65 |
| redisraft_flush_error_assertion | 0 | 35 | 8 | 2228 | 35 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 3 | 34 | 465 | 2017 | 37 | 1 | 8.11 | 0.64 | 1.19 | 2.44 |
| redisraft_membership_node_allocation_failure | 0 | 35 | 1 | 2235 | 35 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 35 | 24 | 2213 | 35 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 35 | 2 | 2234 | 35 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 3 | 35 | 333 | 2236 | 38 | 0 | 7.89 | 0.89 | 1.60 | 3.07 |
| redisraft_post_restore_empty_log_index_failure | 22 | 14 | 271 | 2022 | 36 | 2 | 61.11 | 7.51 | 13.37 | 25.17 |
| redisraft_requestvote_last_log_entry_decode_failure | 16 | 22 | 2039 | 519 | 38 | 0 | 42.11 | 0.78 | 1.53 | 3.62 |
| redisraft_restore_log_entry_decode_failure | 7 | 31 | 1021 | 1537 | 38 | 0 | 18.42 | 0.68 | 1.31 | 2.97 |
| redisraft_restore_membership_reconstruction_failure | 0 | 35 | 150 | 2104 | 35 | 3 | 0.00 | 0.00 | 0.00 | 0.00 |

## R-NR, round 1

`"Predicate(at least 1 LogRestore -> LogRestore where applied eq index)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 2 | 234 | 0 | 2035 | 236 | 58 | 0.85 | 100.00 | 1.68 | 1.06 |
| model_fuzz_http_handler_lifecycle_failure | 11 | 226 | 5 | 2031 | 237 | 57 | 4.64 | 68.75 | 8.70 | 5.71 |
| model_fuzz_http_poll_memory_failure | 11 | 226 | 11 | 2024 | 237 | 57 | 4.64 | 50.00 | 8.49 | 5.67 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 236 | 7 | 2028 | 236 | 58 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 3 | 234 | 0 | 2035 | 237 | 57 | 1.27 | 100.00 | 2.50 | 1.58 |
| process_heap_corruption_detected_by_allocator | 10 | 236 | 1 | 2035 | 246 | 48 | 4.07 | 90.91 | 7.78 | 5.03 |
| redis_crash_report_memory_test_failure | 0 | 236 | 7 | 2028 | 236 | 58 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 236 | 1 | 2034 | 236 | 58 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 236 | 14 | 2021 | 236 | 58 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 236 | 12 | 2024 | 236 | 58 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 236 | 7 | 2030 | 236 | 58 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 1 | 235 | 48 | 1994 | 236 | 58 | 0.42 | 2.04 | 0.70 | 0.50 |
| redisraft_flush_error_assertion | 0 | 236 | 8 | 2027 | 236 | 58 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 53 | 231 | 415 | 1820 | 284 | 10 | 18.66 | 11.32 | 14.10 | 16.52 |
| redisraft_membership_node_allocation_failure | 1 | 235 | 0 | 2035 | 236 | 58 | 0.42 | 100.00 | 0.84 | 0.53 |
| redisraft_missing_membership_node_on_apply | 1 | 236 | 23 | 2012 | 237 | 57 | 0.42 | 4.17 | 0.77 | 0.51 |
| redisraft_peer_connection_state_failure | 0 | 236 | 2 | 2033 | 236 | 58 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 48 | 236 | 288 | 2035 | 284 | 10 | 16.90 | 14.29 | 15.48 | 16.30 |
| redisraft_post_restore_empty_log_index_failure | 293 | 1 | 0 | 2035 | 294 | 0 | 99.66 | 100.00 | 99.83 | 99.73 |
| redisraft_requestvote_last_log_entry_decode_failure | 55 | 229 | 2000 | 312 | 284 | 10 | 19.37 | 2.68 | 4.70 | 8.62 |
| redisraft_restore_log_entry_decode_failure | 53 | 231 | 975 | 1337 | 284 | 10 | 18.66 | 5.16 | 8.08 | 12.25 |
| redisraft_restore_membership_reconstruction_failure | 1 | 235 | 149 | 1904 | 236 | 58 | 0.42 | 0.67 | 0.52 | 0.46 |

## R-NR, round 2

`"Predicate(at least 1 AppendEntriesResp -> LogRestore where index gt index)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 46 | 2 | 2223 | 46 | 22 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 46 | 16 | 2211 | 46 | 22 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 46 | 22 | 2204 | 46 | 22 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 46 | 7 | 2218 | 46 | 22 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 46 | 3 | 2223 | 46 | 22 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 46 | 11 | 2225 | 46 | 22 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 46 | 7 | 2218 | 46 | 22 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 46 | 1 | 2224 | 46 | 22 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 46 | 14 | 2211 | 46 | 22 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 46 | 12 | 2214 | 46 | 22 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 46 | 7 | 2220 | 46 | 22 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 1 | 46 | 48 | 2183 | 47 | 21 | 2.13 | 2.04 | 2.08 | 2.11 |
| redisraft_flush_error_assertion | 0 | 46 | 8 | 2217 | 46 | 22 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 23 | 42 | 445 | 2009 | 65 | 3 | 35.38 | 4.91 | 8.63 | 15.80 |
| redisraft_membership_node_allocation_failure | 0 | 46 | 1 | 2224 | 46 | 22 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 46 | 24 | 2202 | 46 | 22 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 46 | 2 | 2223 | 46 | 22 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 22 | 46 | 314 | 2225 | 68 | 0 | 32.35 | 6.55 | 10.89 | 18.09 |
| redisraft_post_restore_empty_log_index_failure | 0 | 46 | 293 | 1990 | 46 | 22 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_requestvote_last_log_entry_decode_failure | 67 | 1 | 1988 | 540 | 68 | 0 | 98.53 | 3.26 | 6.31 | 14.40 |
| redisraft_restore_log_entry_decode_failure | 29 | 39 | 999 | 1529 | 68 | 0 | 42.65 | 2.82 | 5.29 | 11.15 |
| redisraft_restore_membership_reconstruction_failure | 3 | 44 | 147 | 2095 | 47 | 21 | 6.38 | 2.00 | 3.05 | 4.44 |

## R-NR, round 3

`"Predicate(at least 1 RequestVote -> LogRestore where index ne index)" > 1`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 40 | 2 | 2229 | 40 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 40 | 16 | 2217 | 40 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 1 | 39 | 21 | 2211 | 40 | 4 | 2.50 | 4.55 | 3.23 | 2.75 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 40 | 7 | 2224 | 40 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 40 | 3 | 2229 | 40 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 40 | 11 | 2231 | 40 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 40 | 7 | 2224 | 40 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 40 | 1 | 2230 | 40 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 40 | 14 | 2217 | 40 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 40 | 12 | 2220 | 40 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 40 | 7 | 2226 | 40 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 0 | 40 | 49 | 2189 | 40 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_flush_error_assertion | 0 | 40 | 8 | 2223 | 40 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 4 | 38 | 464 | 2013 | 42 | 2 | 9.52 | 0.85 | 1.57 | 3.14 |
| redisraft_membership_node_allocation_failure | 0 | 40 | 1 | 2230 | 40 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 40 | 24 | 2208 | 40 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 40 | 2 | 2229 | 40 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 4 | 40 | 332 | 2231 | 44 | 0 | 9.09 | 1.19 | 2.11 | 3.91 |
| redisraft_post_restore_empty_log_index_failure | 0 | 40 | 293 | 1996 | 40 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_requestvote_last_log_entry_decode_failure | 40 | 4 | 2015 | 537 | 44 | 0 | 90.91 | 1.95 | 3.81 | 8.96 |
| redisraft_restore_log_entry_decode_failure | 21 | 23 | 1007 | 1545 | 44 | 0 | 47.73 | 2.04 | 3.92 | 8.72 |
| redisraft_restore_membership_reconstruction_failure | 11 | 29 | 139 | 2110 | 40 | 4 | 27.50 | 7.33 | 11.58 | 17.74 |

## R-NR, round 4

`"Predicate(at least 1 LogRestore -> RequestVote where index lt index)" > 1`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 0 | 2 | 2269 | 0 | 3 | N/A | 0.00 | N/A | N/A |
| model_fuzz_http_handler_lifecycle_failure | 0 | 0 | 16 | 2257 | 0 | 3 | N/A | 0.00 | N/A | N/A |
| model_fuzz_http_poll_memory_failure | 0 | 0 | 22 | 2250 | 0 | 3 | N/A | 0.00 | N/A | N/A |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 0 | 7 | 2264 | 0 | 3 | N/A | 0.00 | N/A | N/A |
| model_fuzz_message_queue_mutex_corruption | 0 | 0 | 3 | 2269 | 0 | 3 | N/A | 0.00 | N/A | N/A |
| process_heap_corruption_detected_by_allocator | 0 | 0 | 11 | 2271 | 0 | 3 | N/A | 0.00 | N/A | N/A |
| redis_crash_report_memory_test_failure | 0 | 0 | 7 | 2264 | 0 | 3 | N/A | 0.00 | N/A | N/A |
| redis_crash_report_thread_shutdown_failure | 0 | 0 | 1 | 2270 | 0 | 3 | N/A | 0.00 | N/A | N/A |
| redisraft_appendentries_log_file_write_failure | 0 | 0 | 14 | 2257 | 0 | 3 | N/A | 0.00 | N/A | N/A |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 0 | 12 | 2260 | 0 | 3 | N/A | 0.00 | N/A | N/A |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 0 | 7 | 2266 | 0 | 3 | N/A | 0.00 | N/A | N/A |
| redisraft_apply_log_entry_decode_failure | 0 | 0 | 49 | 2229 | 0 | 3 | N/A | 0.00 | N/A | N/A |
| redisraft_flush_error_assertion | 0 | 0 | 8 | 2263 | 0 | 3 | N/A | 0.00 | N/A | N/A |
| redisraft_info_log_entry_decode_failure | 2 | 0 | 466 | 2051 | 2 | 1 | 100.00 | 0.43 | 0.85 | 2.10 |
| redisraft_membership_node_allocation_failure | 0 | 0 | 1 | 2270 | 0 | 3 | N/A | 0.00 | N/A | N/A |
| redisraft_missing_membership_node_on_apply | 0 | 0 | 24 | 2248 | 0 | 3 | N/A | 0.00 | N/A | N/A |
| redisraft_peer_connection_state_failure | 0 | 0 | 2 | 2269 | 0 | 3 | N/A | 0.00 | N/A | N/A |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 3 | 0 | 333 | 2271 | 3 | 0 | 100.00 | 0.89 | 1.77 | 4.31 |
| redisraft_post_restore_empty_log_index_failure | 0 | 0 | 293 | 2036 | 0 | 3 | N/A | 0.00 | N/A | N/A |
| redisraft_requestvote_last_log_entry_decode_failure | 2 | 0 | 2053 | 541 | 2 | 1 | 100.00 | 0.10 | 0.19 | 0.48 |
| redisraft_restore_log_entry_decode_failure | 2 | 0 | 1026 | 1568 | 2 | 1 | 100.00 | 0.19 | 0.39 | 0.97 |
| redisraft_restore_membership_reconstruction_failure | 1 | 0 | 149 | 2139 | 1 | 2 | 100.00 | 0.67 | 1.32 | 3.25 |

## R-NR, round 5

`"Predicate(at least 1 RequestVoteResp -> LogRestore where )" > 1`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 6 | 2 | 2263 | 6 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 6 | 16 | 2251 | 6 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 6 | 22 | 2244 | 6 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 6 | 7 | 2258 | 6 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 6 | 3 | 2263 | 6 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 6 | 11 | 2265 | 6 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 1 | 5 | 6 | 2259 | 6 | 2 | 16.67 | 14.29 | 15.38 | 16.13 |
| redis_crash_report_thread_shutdown_failure | 0 | 6 | 1 | 2264 | 6 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 6 | 14 | 2251 | 6 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 6 | 12 | 2254 | 6 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 6 | 7 | 2260 | 6 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 1 | 6 | 48 | 2223 | 7 | 1 | 14.29 | 2.04 | 3.57 | 6.49 |
| redisraft_flush_error_assertion | 0 | 6 | 8 | 2257 | 6 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 3 | 5 | 465 | 2046 | 8 | 0 | 37.50 | 0.64 | 1.26 | 3.00 |
| redisraft_membership_node_allocation_failure | 0 | 6 | 1 | 2264 | 6 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 6 | 24 | 2242 | 6 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 6 | 2 | 2263 | 6 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 2 | 6 | 334 | 2265 | 8 | 0 | 25.00 | 0.60 | 1.16 | 2.72 |
| redisraft_post_restore_empty_log_index_failure | 0 | 6 | 293 | 2030 | 6 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_requestvote_last_log_entry_decode_failure | 6 | 2 | 2049 | 539 | 8 | 0 | 75.00 | 0.29 | 0.58 | 1.44 |
| redisraft_restore_log_entry_decode_failure | 4 | 4 | 1024 | 1564 | 8 | 0 | 50.00 | 0.39 | 0.77 | 1.89 |
| redisraft_restore_membership_reconstruction_failure | 0 | 6 | 150 | 2133 | 6 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |

## R-NR, round 6

`"Predicate(at least 1 AppendEntriesResp -> RequestVoteResp where term gt term)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 3 | 2 | 2266 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 1 | 2 | 15 | 2255 | 3 | 0 | 33.33 | 6.25 | 10.53 | 17.86 |
| model_fuzz_http_poll_memory_failure | 0 | 3 | 22 | 2247 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 3 | 7 | 2261 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 3 | 3 | 2266 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 3 | 11 | 2268 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 3 | 7 | 2261 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 3 | 1 | 2267 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 3 | 14 | 2254 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 3 | 12 | 2257 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 3 | 7 | 2263 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 0 | 3 | 49 | 2226 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_flush_error_assertion | 0 | 3 | 8 | 2260 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 0 | 3 | 468 | 2048 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_membership_node_allocation_failure | 0 | 3 | 1 | 2267 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 3 | 24 | 2245 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 3 | 2 | 2266 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 0 | 3 | 336 | 2268 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_post_restore_empty_log_index_failure | 0 | 3 | 293 | 2033 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_requestvote_last_log_entry_decode_failure | 1 | 2 | 2054 | 539 | 3 | 0 | 33.33 | 0.05 | 0.10 | 0.24 |
| redisraft_restore_log_entry_decode_failure | 2 | 1 | 1026 | 1567 | 3 | 0 | 66.67 | 0.19 | 0.39 | 0.96 |
| redisraft_restore_membership_reconstruction_failure | 0 | 3 | 150 | 2136 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |

## R-NR, round 7

`"Predicate(at least 1 RequestVote -> AppendEntries where index gt commit)" > 1`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 1 | 2 | 2268 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 1 | 16 | 2256 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 1 | 22 | 2249 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 1 | 7 | 2263 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 1 | 3 | 2268 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 1 | 11 | 2270 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 1 | 7 | 2263 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 1 | 1 | 2269 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 1 | 0 | 13 | 2257 | 1 | 1 | 100.00 | 7.14 | 13.33 | 27.78 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 1 | 12 | 2259 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 1 | 7 | 2265 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 0 | 1 | 49 | 2228 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_flush_error_assertion | 0 | 1 | 8 | 2262 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 1 | 1 | 467 | 2050 | 2 | 0 | 50.00 | 0.21 | 0.43 | 1.05 |
| redisraft_membership_node_allocation_failure | 0 | 1 | 1 | 2269 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 1 | 24 | 2247 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 1 | 2 | 2268 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 1 | 1 | 335 | 2270 | 2 | 0 | 50.00 | 0.30 | 0.59 | 1.45 |
| redisraft_post_restore_empty_log_index_failure | 0 | 1 | 293 | 2035 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_requestvote_last_log_entry_decode_failure | 1 | 1 | 2054 | 540 | 2 | 0 | 50.00 | 0.05 | 0.10 | 0.24 |
| redisraft_restore_log_entry_decode_failure | 1 | 1 | 1027 | 1567 | 2 | 0 | 50.00 | 0.10 | 0.19 | 0.48 |
| redisraft_restore_membership_reconstruction_failure | 0 | 1 | 150 | 2138 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |

## R-NR, round 8

`"Predicate(at least 1 AppendEntries -> LogRestore where term eq term)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 10 | 2 | 2259 | 10 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 10 | 16 | 2247 | 10 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 10 | 22 | 2240 | 10 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 10 | 7 | 2254 | 10 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 10 | 3 | 2259 | 10 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 10 | 11 | 2261 | 10 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 10 | 7 | 2254 | 10 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 10 | 1 | 2260 | 10 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 10 | 14 | 2247 | 10 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 4 | 6 | 8 | 2254 | 10 | 0 | 40.00 | 33.33 | 36.36 | 38.46 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 10 | 7 | 2256 | 10 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 4 | 6 | 45 | 2223 | 10 | 0 | 40.00 | 8.16 | 13.56 | 22.47 |
| redisraft_flush_error_assertion | 0 | 10 | 8 | 2253 | 10 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 0 | 10 | 468 | 2041 | 10 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_membership_node_allocation_failure | 0 | 10 | 1 | 2260 | 10 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 10 | 24 | 2238 | 10 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 10 | 2 | 2259 | 10 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 0 | 10 | 336 | 2261 | 10 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_post_restore_empty_log_index_failure | 0 | 10 | 293 | 2026 | 10 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_requestvote_last_log_entry_decode_failure | 2 | 8 | 2053 | 533 | 10 | 0 | 20.00 | 0.10 | 0.19 | 0.48 |
| redisraft_restore_log_entry_decode_failure | 0 | 10 | 1028 | 1558 | 10 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_restore_membership_reconstruction_failure | 0 | 10 | 150 | 2129 | 10 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |

## R-NR, round 9

`"Predicate(at least 1 RequestVote -> LogRestore where )" > 1`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 49 | 2 | 2220 | 49 | 7 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 1 | 48 | 15 | 2209 | 49 | 7 | 2.04 | 6.25 | 3.08 | 2.36 |
| model_fuzz_http_poll_memory_failure | 0 | 49 | 22 | 2201 | 49 | 7 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 49 | 7 | 2215 | 49 | 7 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 49 | 3 | 2220 | 49 | 7 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 49 | 11 | 2222 | 49 | 7 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 49 | 7 | 2215 | 49 | 7 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 49 | 1 | 2221 | 49 | 7 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 1 | 48 | 13 | 2209 | 49 | 7 | 2.04 | 7.14 | 3.17 | 2.38 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 49 | 12 | 2211 | 49 | 7 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 49 | 7 | 2217 | 49 | 7 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 0 | 49 | 49 | 2180 | 49 | 7 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_flush_error_assertion | 0 | 49 | 8 | 2214 | 49 | 7 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 6 | 48 | 462 | 2003 | 54 | 2 | 11.11 | 1.28 | 2.30 | 4.39 |
| redisraft_membership_node_allocation_failure | 0 | 49 | 1 | 2221 | 49 | 7 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 2 | 47 | 22 | 2201 | 49 | 7 | 4.08 | 8.33 | 5.48 | 4.55 |
| redisraft_peer_connection_state_failure | 0 | 49 | 2 | 2220 | 49 | 7 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 7 | 49 | 329 | 2222 | 56 | 0 | 12.50 | 2.08 | 3.57 | 6.25 |
| redisraft_post_restore_empty_log_index_failure | 0 | 49 | 293 | 1987 | 49 | 7 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_requestvote_last_log_entry_decode_failure | 50 | 6 | 2005 | 535 | 56 | 0 | 89.29 | 2.43 | 4.74 | 10.97 |
| redisraft_restore_log_entry_decode_failure | 29 | 27 | 999 | 1541 | 56 | 0 | 51.79 | 2.82 | 5.35 | 11.58 |
| redisraft_restore_membership_reconstruction_failure | 5 | 45 | 145 | 2094 | 50 | 6 | 10.00 | 3.33 | 5.00 | 7.14 |

## R-NR, round 10

`"Predicate(at least 2 AppendEntriesResp -> LogRestore where index eq applied)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 7 | 2 | 2262 | 7 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 7 | 16 | 2250 | 7 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 7 | 22 | 2243 | 7 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 7 | 7 | 2257 | 7 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 7 | 3 | 2262 | 7 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 7 | 11 | 2264 | 7 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 7 | 7 | 2257 | 7 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 7 | 1 | 2263 | 7 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 7 | 14 | 2250 | 7 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 7 | 12 | 2253 | 7 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 7 | 7 | 2259 | 7 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 0 | 7 | 49 | 2222 | 7 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_flush_error_assertion | 0 | 7 | 8 | 2256 | 7 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 0 | 7 | 468 | 2044 | 7 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_membership_node_allocation_failure | 0 | 7 | 1 | 2263 | 7 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 1 | 6 | 23 | 2242 | 7 | 0 | 14.29 | 4.17 | 6.45 | 9.62 |
| redisraft_peer_connection_state_failure | 0 | 7 | 2 | 2262 | 7 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 0 | 7 | 336 | 2264 | 7 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_post_restore_empty_log_index_failure | 0 | 7 | 293 | 2029 | 7 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_requestvote_last_log_entry_decode_failure | 4 | 3 | 2051 | 538 | 7 | 0 | 57.14 | 0.19 | 0.39 | 0.96 |
| redisraft_restore_log_entry_decode_failure | 3 | 4 | 1025 | 1564 | 7 | 0 | 42.86 | 0.29 | 0.58 | 1.42 |
| redisraft_restore_membership_reconstruction_failure | 0 | 7 | 150 | 2132 | 7 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |

## R-NR, round 11

`"Predicate(at least 1 RequestVote -> AppendEntries where log_term gt log_term)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 29 | 2 | 2240 | 29 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 29 | 16 | 2228 | 29 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 29 | 22 | 2221 | 29 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 29 | 7 | 2235 | 29 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 29 | 3 | 2240 | 29 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 29 | 11 | 2242 | 29 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 29 | 7 | 2235 | 29 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 29 | 1 | 2241 | 29 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 12 | 17 | 2 | 2240 | 29 | 2 | 41.38 | 85.71 | 55.81 | 46.15 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 29 | 12 | 2231 | 29 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 29 | 7 | 2237 | 29 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 0 | 29 | 49 | 2200 | 29 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_flush_error_assertion | 0 | 29 | 8 | 2234 | 29 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 1 | 29 | 467 | 2022 | 30 | 1 | 3.33 | 0.21 | 0.40 | 0.85 |
| redisraft_membership_node_allocation_failure | 0 | 29 | 1 | 2241 | 29 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 1 | 28 | 23 | 2220 | 29 | 2 | 3.45 | 4.17 | 3.77 | 3.57 |
| redisraft_peer_connection_state_failure | 0 | 29 | 2 | 2240 | 29 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 2 | 29 | 334 | 2242 | 31 | 0 | 6.45 | 0.60 | 1.09 | 2.17 |
| redisraft_post_restore_empty_log_index_failure | 0 | 29 | 293 | 2007 | 29 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_requestvote_last_log_entry_decode_failure | 17 | 14 | 2038 | 527 | 31 | 0 | 54.84 | 0.83 | 1.63 | 3.90 |
| redisraft_restore_log_entry_decode_failure | 5 | 26 | 1023 | 1542 | 31 | 0 | 16.13 | 0.49 | 0.94 | 2.17 |
| redisraft_restore_membership_reconstruction_failure | 2 | 27 | 148 | 2112 | 29 | 2 | 6.90 | 1.33 | 2.23 | 3.76 |

## R-NR, round 12

`"Predicate(at least 1 AppendEntries -> RequestVoteResp where term gt term)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 94 | 2 | 2175 | 94 | 9 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 94 | 16 | 2163 | 94 | 9 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 94 | 22 | 2156 | 94 | 9 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 94 | 7 | 2170 | 94 | 9 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 94 | 3 | 2175 | 94 | 9 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 94 | 11 | 2177 | 94 | 9 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 1 | 93 | 6 | 2171 | 94 | 9 | 1.06 | 14.29 | 1.98 | 1.31 |
| redis_crash_report_thread_shutdown_failure | 0 | 94 | 1 | 2176 | 94 | 9 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 94 | 14 | 2163 | 94 | 9 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 94 | 12 | 2166 | 94 | 9 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 94 | 7 | 2172 | 94 | 9 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 1 | 94 | 48 | 2135 | 95 | 8 | 1.05 | 2.04 | 1.39 | 1.17 |
| redisraft_flush_error_assertion | 0 | 94 | 8 | 2169 | 94 | 9 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 10 | 89 | 458 | 1962 | 99 | 4 | 10.10 | 2.14 | 3.53 | 5.79 |
| redisraft_membership_node_allocation_failure | 0 | 94 | 1 | 2176 | 94 | 9 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 94 | 24 | 2154 | 94 | 9 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 94 | 2 | 2175 | 94 | 9 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 9 | 94 | 327 | 2177 | 103 | 0 | 8.74 | 2.68 | 4.10 | 6.02 |
| redisraft_post_restore_empty_log_index_failure | 0 | 94 | 293 | 1942 | 94 | 9 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_requestvote_last_log_entry_decode_failure | 58 | 44 | 1997 | 497 | 102 | 1 | 56.86 | 2.82 | 5.38 | 11.77 |
| redisraft_restore_log_entry_decode_failure | 62 | 40 | 966 | 1528 | 102 | 1 | 60.78 | 6.03 | 10.97 | 21.59 |
| redisraft_restore_membership_reconstruction_failure | 9 | 87 | 141 | 2052 | 96 | 7 | 9.38 | 6.00 | 7.32 | 8.43 |

## R-NR, round 13

`"Predicate(at least 1 RequestVote -> AppendEntries where index lt commit)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 2 | 2 | 2267 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 2 | 16 | 2255 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 2 | 22 | 2248 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 2 | 7 | 2262 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 2 | 3 | 2267 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 2 | 11 | 2269 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 2 | 7 | 2262 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 2 | 1 | 2268 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 2 | 14 | 2255 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 2 | 12 | 2258 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 2 | 7 | 2264 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 0 | 2 | 49 | 2227 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_flush_error_assertion | 0 | 2 | 8 | 2261 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 1 | 1 | 467 | 2050 | 2 | 0 | 50.00 | 0.21 | 0.43 | 1.05 |
| redisraft_membership_node_allocation_failure | 0 | 2 | 1 | 2268 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 2 | 24 | 2246 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 2 | 2 | 2267 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 0 | 2 | 336 | 2269 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_post_restore_empty_log_index_failure | 0 | 2 | 293 | 2034 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_requestvote_last_log_entry_decode_failure | 2 | 0 | 2053 | 541 | 2 | 0 | 100.00 | 0.10 | 0.19 | 0.48 |
| redisraft_restore_log_entry_decode_failure | 1 | 1 | 1027 | 1567 | 2 | 0 | 50.00 | 0.10 | 0.19 | 0.48 |
| redisraft_restore_membership_reconstruction_failure | 0 | 2 | 150 | 2137 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |

## R-NR, round 14

`"Predicate(at least 1 RequestVote -> RequestVote where peers eq peers)" > 1`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 144 | 2 | 2125 | 144 | 29 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 144 | 16 | 2113 | 144 | 29 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 144 | 22 | 2106 | 144 | 29 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 144 | 7 | 2120 | 144 | 29 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 144 | 3 | 2125 | 144 | 29 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 144 | 11 | 2127 | 144 | 29 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 144 | 7 | 2120 | 144 | 29 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 144 | 1 | 2126 | 144 | 29 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 144 | 14 | 2113 | 144 | 29 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 144 | 12 | 2116 | 144 | 29 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 144 | 7 | 2122 | 144 | 29 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 1 | 143 | 48 | 2086 | 144 | 29 | 0.69 | 2.04 | 1.04 | 0.80 |
| redisraft_flush_error_assertion | 0 | 144 | 8 | 2119 | 144 | 29 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 44 | 125 | 424 | 1926 | 169 | 4 | 26.04 | 9.40 | 13.81 | 19.23 |
| redisraft_membership_node_allocation_failure | 0 | 144 | 1 | 2126 | 144 | 29 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 4 | 140 | 20 | 2108 | 144 | 29 | 2.78 | 16.67 | 4.76 | 3.33 |
| redisraft_peer_connection_state_failure | 0 | 144 | 2 | 2125 | 144 | 29 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 29 | 144 | 307 | 2127 | 173 | 0 | 16.76 | 8.63 | 11.39 | 14.11 |
| redisraft_post_restore_empty_log_index_failure | 0 | 144 | 293 | 1892 | 144 | 29 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_requestvote_last_log_entry_decode_failure | 156 | 16 | 1899 | 525 | 172 | 1 | 90.70 | 7.59 | 14.01 | 28.44 |
| redisraft_restore_log_entry_decode_failure | 74 | 98 | 954 | 1470 | 172 | 1 | 43.02 | 7.20 | 12.33 | 21.56 |
| redisraft_restore_membership_reconstruction_failure | 7 | 137 | 143 | 2002 | 144 | 29 | 4.86 | 4.67 | 4.76 | 4.82 |

## R-NR, round 15

`"Predicate(at least 1 RequestVote -> AppendEntries where index lt index)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 29 | 2 | 2240 | 29 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 1 | 28 | 15 | 2229 | 29 | 4 | 3.45 | 6.25 | 4.44 | 3.79 |
| model_fuzz_http_poll_memory_failure | 0 | 29 | 22 | 2221 | 29 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 29 | 7 | 2235 | 29 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 29 | 3 | 2240 | 29 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 29 | 11 | 2242 | 29 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 29 | 7 | 2235 | 29 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 29 | 1 | 2241 | 29 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 29 | 14 | 2228 | 29 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 29 | 12 | 2231 | 29 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 29 | 7 | 2237 | 29 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 0 | 29 | 49 | 2200 | 29 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_flush_error_assertion | 0 | 29 | 8 | 2234 | 29 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 9 | 23 | 459 | 2028 | 32 | 1 | 28.12 | 1.92 | 3.60 | 7.55 |
| redisraft_membership_node_allocation_failure | 0 | 29 | 1 | 2241 | 29 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 29 | 24 | 2219 | 29 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 29 | 2 | 2240 | 29 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 4 | 29 | 332 | 2242 | 33 | 0 | 12.12 | 1.19 | 2.17 | 4.27 |
| redisraft_post_restore_empty_log_index_failure | 0 | 29 | 293 | 2007 | 29 | 4 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_requestvote_last_log_entry_decode_failure | 32 | 1 | 2023 | 540 | 33 | 0 | 96.97 | 1.56 | 3.07 | 7.32 |
| redisraft_restore_log_entry_decode_failure | 12 | 21 | 1016 | 1547 | 33 | 0 | 36.36 | 1.17 | 2.26 | 5.17 |
| redisraft_restore_membership_reconstruction_failure | 1 | 28 | 149 | 2111 | 29 | 4 | 3.45 | 0.67 | 1.12 | 1.88 |

## R-NR, round 16

`"Predicate(at least 2 AppendEntriesResp -> LogRestore where index eq index)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 4 | 2 | 2265 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 4 | 16 | 2253 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 4 | 22 | 2246 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 4 | 7 | 2260 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 4 | 3 | 2265 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 4 | 11 | 2267 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 4 | 7 | 2260 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 4 | 1 | 2266 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 4 | 14 | 2253 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 4 | 12 | 2256 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 4 | 7 | 2262 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 0 | 4 | 49 | 2225 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_flush_error_assertion | 0 | 4 | 8 | 2259 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 1 | 3 | 467 | 2048 | 4 | 0 | 25.00 | 0.21 | 0.42 | 1.03 |
| redisraft_membership_node_allocation_failure | 0 | 4 | 1 | 2266 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 4 | 24 | 2244 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 4 | 2 | 2265 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 0 | 4 | 336 | 2267 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_post_restore_empty_log_index_failure | 0 | 4 | 293 | 2032 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_requestvote_last_log_entry_decode_failure | 4 | 0 | 2051 | 541 | 4 | 0 | 100.00 | 0.19 | 0.39 | 0.97 |
| redisraft_restore_log_entry_decode_failure | 1 | 3 | 1027 | 1565 | 4 | 0 | 25.00 | 0.10 | 0.19 | 0.48 |
| redisraft_restore_membership_reconstruction_failure | 0 | 4 | 150 | 2135 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |

## R-NR, round 17

`"Predicate(at least 1 AppendEntriesResp -> LogRestore where index eq index)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 298 | 2 | 1971 | 298 | 41 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 298 | 16 | 1959 | 298 | 41 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 5 | 293 | 17 | 1957 | 298 | 41 | 1.68 | 22.73 | 3.12 | 2.06 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 298 | 7 | 1966 | 298 | 41 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 298 | 3 | 1971 | 298 | 41 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 298 | 11 | 1973 | 298 | 41 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 1 | 297 | 6 | 1967 | 298 | 41 | 0.34 | 14.29 | 0.66 | 0.42 |
| redis_crash_report_thread_shutdown_failure | 0 | 298 | 1 | 1972 | 298 | 41 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 298 | 14 | 1959 | 298 | 41 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 298 | 12 | 1962 | 298 | 41 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 2 | 297 | 5 | 1969 | 299 | 40 | 0.67 | 28.57 | 1.31 | 0.83 |
| redisraft_apply_log_entry_decode_failure | 1 | 297 | 48 | 1932 | 298 | 41 | 0.34 | 2.04 | 0.58 | 0.40 |
| redisraft_flush_error_assertion | 1 | 297 | 7 | 1966 | 298 | 41 | 0.34 | 12.50 | 0.65 | 0.42 |
| redisraft_info_log_entry_decode_failure | 39 | 281 | 429 | 1770 | 320 | 19 | 12.19 | 8.33 | 9.90 | 11.16 |
| redisraft_membership_node_allocation_failure | 0 | 298 | 1 | 1972 | 298 | 41 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 5 | 293 | 19 | 1955 | 298 | 41 | 1.68 | 20.83 | 3.11 | 2.06 |
| redisraft_peer_connection_state_failure | 0 | 298 | 2 | 1971 | 298 | 41 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 41 | 298 | 295 | 1973 | 339 | 0 | 12.09 | 12.20 | 12.15 | 12.12 |
| redisraft_post_restore_empty_log_index_failure | 0 | 298 | 293 | 1738 | 298 | 41 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_requestvote_last_log_entry_decode_failure | 305 | 32 | 1750 | 509 | 337 | 2 | 90.50 | 14.84 | 25.50 | 44.81 |
| redisraft_restore_log_entry_decode_failure | 140 | 197 | 888 | 1371 | 337 | 2 | 41.54 | 13.62 | 20.51 | 29.46 |
| redisraft_restore_membership_reconstruction_failure | 19 | 284 | 131 | 1855 | 303 | 36 | 6.27 | 12.67 | 8.39 | 6.98 |

## R-NR, round 18

`"Predicate(at least 1 RequestVote -> LogRestore where index gt index)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 186 | 2 | 2083 | 186 | 32 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 186 | 16 | 2071 | 186 | 32 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 186 | 22 | 2064 | 186 | 32 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 186 | 7 | 2078 | 186 | 32 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 186 | 3 | 2083 | 186 | 32 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 186 | 11 | 2085 | 186 | 32 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 186 | 7 | 2078 | 186 | 32 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 186 | 1 | 2084 | 186 | 32 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 186 | 14 | 2071 | 186 | 32 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 1 | 185 | 11 | 2075 | 186 | 32 | 0.54 | 8.33 | 1.01 | 0.66 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 186 | 7 | 2080 | 186 | 32 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 0 | 186 | 49 | 2043 | 186 | 32 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_flush_error_assertion | 0 | 186 | 8 | 2077 | 186 | 32 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 53 | 161 | 415 | 1890 | 214 | 4 | 24.77 | 11.32 | 15.54 | 20.02 |
| redisraft_membership_node_allocation_failure | 0 | 186 | 1 | 2084 | 186 | 32 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 5 | 181 | 19 | 2067 | 186 | 32 | 2.69 | 20.83 | 4.76 | 3.26 |
| redisraft_peer_connection_state_failure | 0 | 186 | 2 | 2083 | 186 | 32 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 32 | 186 | 304 | 2085 | 218 | 0 | 14.68 | 9.52 | 11.55 | 13.25 |
| redisraft_post_restore_empty_log_index_failure | 0 | 186 | 293 | 1850 | 186 | 32 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_requestvote_last_log_entry_decode_failure | 203 | 14 | 1852 | 527 | 217 | 1 | 93.55 | 9.88 | 17.87 | 34.72 |
| redisraft_restore_log_entry_decode_failure | 93 | 124 | 935 | 1444 | 217 | 1 | 42.86 | 9.05 | 14.94 | 24.53 |
| redisraft_restore_membership_reconstruction_failure | 13 | 174 | 137 | 1965 | 187 | 31 | 6.95 | 8.67 | 7.72 | 7.24 |

## R-NR, round 19

`"Predicate(at least 1 RequestVote -> LogRestore where index lt index)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 863 | 2 | 1406 | 863 | 110 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 2 | 862 | 14 | 1395 | 864 | 109 | 0.23 | 12.50 | 0.45 | 0.29 |
| model_fuzz_http_poll_memory_failure | 4 | 859 | 18 | 1391 | 863 | 110 | 0.46 | 18.18 | 0.90 | 0.58 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 863 | 7 | 1401 | 863 | 110 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 863 | 3 | 1406 | 863 | 110 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 1 | 863 | 10 | 1408 | 864 | 109 | 0.12 | 9.09 | 0.23 | 0.14 |
| redis_crash_report_memory_test_failure | 1 | 862 | 6 | 1402 | 863 | 110 | 0.12 | 14.29 | 0.23 | 0.14 |
| redis_crash_report_thread_shutdown_failure | 0 | 863 | 1 | 1407 | 863 | 110 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 863 | 14 | 1394 | 863 | 110 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 863 | 12 | 1397 | 863 | 110 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 1 | 863 | 6 | 1403 | 864 | 109 | 0.12 | 14.29 | 0.23 | 0.14 |
| redisraft_apply_log_entry_decode_failure | 3 | 860 | 46 | 1369 | 863 | 110 | 0.35 | 6.12 | 0.66 | 0.43 |
| redisraft_flush_error_assertion | 1 | 862 | 7 | 1401 | 863 | 110 | 0.12 | 12.50 | 0.23 | 0.14 |
| redisraft_info_log_entry_decode_failure | 182 | 755 | 286 | 1296 | 937 | 36 | 19.42 | 38.89 | 25.91 | 21.58 |
| redisraft_membership_node_allocation_failure | 0 | 863 | 1 | 1407 | 863 | 110 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 2 | 861 | 22 | 1387 | 863 | 110 | 0.23 | 8.33 | 0.45 | 0.29 |
| redisraft_peer_connection_state_failure | 1 | 862 | 1 | 1407 | 863 | 110 | 0.12 | 50.00 | 0.23 | 0.14 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 109 | 863 | 227 | 1408 | 972 | 1 | 11.21 | 32.44 | 16.67 | 12.90 |
| redisraft_post_restore_empty_log_index_failure | 0 | 863 | 293 | 1173 | 863 | 110 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_requestvote_last_log_entry_decode_failure | 888 | 84 | 1167 | 457 | 972 | 1 | 91.36 | 43.21 | 58.67 | 74.71 |
| redisraft_restore_log_entry_decode_failure | 420 | 552 | 608 | 1016 | 972 | 1 | 43.21 | 40.86 | 42.00 | 42.72 |
| redisraft_restore_membership_reconstruction_failure | 59 | 811 | 91 | 1328 | 870 | 103 | 6.78 | 39.33 | 11.57 | 8.13 |

## R-NR, round 20

`"Predicate(at least 1 RequestVote -> LogRestore where index eq index)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 151 | 2 | 2118 | 151 | 17 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 151 | 16 | 2106 | 151 | 17 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 151 | 22 | 2099 | 151 | 17 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 1 | 150 | 6 | 2114 | 151 | 17 | 0.66 | 14.29 | 1.27 | 0.82 |
| model_fuzz_message_queue_mutex_corruption | 0 | 151 | 3 | 2118 | 151 | 17 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 151 | 11 | 2120 | 151 | 17 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 151 | 7 | 2113 | 151 | 17 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 151 | 1 | 2119 | 151 | 17 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 151 | 14 | 2106 | 151 | 17 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 151 | 12 | 2109 | 151 | 17 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 151 | 7 | 2115 | 151 | 17 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 0 | 151 | 49 | 2078 | 151 | 17 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_flush_error_assertion | 0 | 151 | 8 | 2112 | 151 | 17 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 32 | 130 | 436 | 1921 | 162 | 6 | 19.75 | 6.84 | 10.16 | 14.34 |
| redisraft_membership_node_allocation_failure | 0 | 151 | 1 | 2119 | 151 | 17 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 3 | 148 | 21 | 2100 | 151 | 17 | 1.99 | 12.50 | 3.43 | 2.39 |
| redisraft_peer_connection_state_failure | 0 | 151 | 2 | 2118 | 151 | 17 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 17 | 151 | 319 | 2120 | 168 | 0 | 10.12 | 5.06 | 6.75 | 8.43 |
| redisraft_post_restore_empty_log_index_failure | 0 | 151 | 293 | 1885 | 151 | 17 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_requestvote_last_log_entry_decode_failure | 153 | 15 | 1902 | 526 | 168 | 0 | 91.07 | 7.45 | 13.77 | 28.05 |
| redisraft_restore_log_entry_decode_failure | 63 | 105 | 965 | 1463 | 168 | 0 | 37.50 | 6.13 | 10.54 | 18.53 |
| redisraft_restore_membership_reconstruction_failure | 18 | 133 | 132 | 2006 | 151 | 17 | 11.92 | 12.00 | 11.96 | 11.94 |

## R-NR, round 21

`"Predicate(at least 1 AppendEntries -> LogRestore where commit gt index)" > 1`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 4 | 2 | 2265 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 4 | 16 | 2253 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 1 | 3 | 21 | 2247 | 4 | 0 | 25.00 | 4.55 | 7.69 | 13.16 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 4 | 7 | 2260 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 4 | 3 | 2265 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 4 | 11 | 2267 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 4 | 7 | 2260 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 4 | 1 | 2266 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 4 | 14 | 2253 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 4 | 12 | 2256 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 4 | 7 | 2262 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 2 | 2 | 47 | 2227 | 4 | 0 | 50.00 | 4.08 | 7.55 | 15.38 |
| redisraft_flush_error_assertion | 1 | 3 | 7 | 2260 | 4 | 0 | 25.00 | 12.50 | 16.67 | 20.83 |
| redisraft_info_log_entry_decode_failure | 0 | 4 | 468 | 2047 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_membership_node_allocation_failure | 0 | 4 | 1 | 2266 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 4 | 24 | 2244 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 4 | 2 | 2265 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 0 | 4 | 336 | 2267 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_post_restore_empty_log_index_failure | 0 | 4 | 293 | 2032 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_requestvote_last_log_entry_decode_failure | 0 | 4 | 2055 | 537 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_restore_log_entry_decode_failure | 1 | 3 | 1027 | 1565 | 4 | 0 | 25.00 | 0.10 | 0.19 | 0.48 |
| redisraft_restore_membership_reconstruction_failure | 0 | 4 | 150 | 2135 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |

## R-NR, round 22

`"Predicate(at least 1 LogRestore -> AppendEntries where index lt commit)" > 1`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 9 | 2 | 2260 | 9 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 9 | 16 | 2248 | 9 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 9 | 22 | 2241 | 9 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 9 | 7 | 2255 | 9 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 9 | 3 | 2260 | 9 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 9 | 11 | 2262 | 9 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 1 | 8 | 6 | 2256 | 9 | 2 | 11.11 | 14.29 | 12.50 | 11.63 |
| redis_crash_report_thread_shutdown_failure | 1 | 8 | 0 | 2262 | 9 | 2 | 11.11 | 100.00 | 20.00 | 13.51 |
| redisraft_appendentries_log_file_write_failure | 0 | 9 | 14 | 2248 | 9 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 9 | 12 | 2251 | 9 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 1 | 8 | 6 | 2258 | 9 | 2 | 11.11 | 14.29 | 12.50 | 11.63 |
| redisraft_apply_log_entry_decode_failure | 7 | 4 | 42 | 2225 | 11 | 0 | 63.64 | 14.29 | 23.33 | 37.63 |
| redisraft_flush_error_assertion | 1 | 8 | 7 | 2255 | 9 | 2 | 11.11 | 12.50 | 11.76 | 11.36 |
| redisraft_info_log_entry_decode_failure | 0 | 9 | 468 | 2042 | 9 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_membership_node_allocation_failure | 0 | 9 | 1 | 2261 | 9 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 9 | 24 | 2239 | 9 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 9 | 2 | 2260 | 9 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 2 | 9 | 334 | 2262 | 11 | 0 | 18.18 | 0.60 | 1.15 | 2.63 |
| redisraft_post_restore_empty_log_index_failure | 0 | 9 | 293 | 2027 | 9 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_requestvote_last_log_entry_decode_failure | 1 | 8 | 2054 | 533 | 9 | 2 | 11.11 | 0.05 | 0.10 | 0.24 |
| redisraft_restore_log_entry_decode_failure | 1 | 8 | 1027 | 1560 | 9 | 2 | 11.11 | 0.10 | 0.19 | 0.47 |
| redisraft_restore_membership_reconstruction_failure | 0 | 9 | 150 | 2130 | 9 | 2 | 0.00 | 0.00 | 0.00 | 0.00 |

## R-NR, round 23

`"Predicate(at least 1 LogRestore -> AppendEntries where index gt index)" > 1`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 3 | 2 | 2266 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 3 | 16 | 2254 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 3 | 22 | 2247 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 3 | 7 | 2261 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 3 | 3 | 2266 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 3 | 11 | 2268 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 3 | 7 | 2261 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 3 | 1 | 2267 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 3 | 14 | 2254 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 3 | 12 | 2257 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 3 | 7 | 2263 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 3 | 0 | 46 | 2229 | 3 | 0 | 100.00 | 6.12 | 11.54 | 24.59 |
| redisraft_flush_error_assertion | 0 | 3 | 8 | 2260 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 1 | 2 | 467 | 2049 | 3 | 0 | 33.33 | 0.21 | 0.42 | 1.04 |
| redisraft_membership_node_allocation_failure | 0 | 3 | 1 | 2267 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 3 | 24 | 2245 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 3 | 2 | 2266 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 0 | 3 | 336 | 2268 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_post_restore_empty_log_index_failure | 0 | 3 | 293 | 2033 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_requestvote_last_log_entry_decode_failure | 0 | 3 | 2055 | 538 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_restore_log_entry_decode_failure | 0 | 3 | 1028 | 1565 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_restore_membership_reconstruction_failure | 0 | 3 | 150 | 2136 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |

## R-NR, round 24

`"Predicate(at least 1 AppendEntriesResp -> RequestVote where term eq term)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 3 | 2 | 2266 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 3 | 16 | 2254 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 3 | 22 | 2247 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 3 | 7 | 2261 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 3 | 3 | 2266 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 3 | 11 | 2268 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 1 | 2 | 6 | 2262 | 3 | 0 | 33.33 | 14.29 | 20.00 | 26.32 |
| redis_crash_report_thread_shutdown_failure | 0 | 3 | 1 | 2267 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 3 | 14 | 2254 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 3 | 12 | 2257 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 1 | 2 | 6 | 2264 | 3 | 0 | 33.33 | 14.29 | 20.00 | 26.32 |
| redisraft_apply_log_entry_decode_failure | 1 | 2 | 48 | 2227 | 3 | 0 | 33.33 | 2.04 | 3.85 | 8.20 |
| redisraft_flush_error_assertion | 0 | 3 | 8 | 2260 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 0 | 3 | 468 | 2048 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_membership_node_allocation_failure | 0 | 3 | 1 | 2267 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 3 | 24 | 2245 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 1 | 2 | 1 | 2267 | 3 | 0 | 33.33 | 50.00 | 40.00 | 35.71 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 0 | 3 | 336 | 2268 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_post_restore_empty_log_index_failure | 0 | 3 | 293 | 2033 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_requestvote_last_log_entry_decode_failure | 0 | 3 | 2055 | 538 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_restore_log_entry_decode_failure | 0 | 3 | 1028 | 1565 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_restore_membership_reconstruction_failure | 0 | 3 | 150 | 2136 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |

## R-NR, round 25

`"Predicate(at least 1 AppendEntriesResp -> LogRestore where index eq applied)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 6 | 2 | 2263 | 6 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 6 | 16 | 2251 | 6 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 6 | 22 | 2244 | 6 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 1 | 5 | 6 | 2259 | 6 | 1 | 16.67 | 14.29 | 15.38 | 16.13 |
| model_fuzz_message_queue_mutex_corruption | 0 | 6 | 3 | 2263 | 6 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 6 | 11 | 2265 | 6 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 6 | 7 | 2258 | 6 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 6 | 1 | 2264 | 6 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 6 | 14 | 2251 | 6 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 6 | 12 | 2254 | 6 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 1 | 5 | 6 | 2261 | 6 | 1 | 16.67 | 14.29 | 15.38 | 16.13 |
| redisraft_apply_log_entry_decode_failure | 2 | 5 | 47 | 2224 | 7 | 0 | 28.57 | 4.08 | 7.14 | 12.99 |
| redisraft_flush_error_assertion | 0 | 6 | 8 | 2257 | 6 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 0 | 6 | 468 | 2045 | 6 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_membership_node_allocation_failure | 0 | 6 | 1 | 2264 | 6 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 6 | 24 | 2242 | 6 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 6 | 2 | 2263 | 6 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 1 | 6 | 335 | 2265 | 7 | 0 | 14.29 | 0.30 | 0.58 | 1.37 |
| redisraft_post_restore_empty_log_index_failure | 0 | 6 | 293 | 2030 | 6 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_requestvote_last_log_entry_decode_failure | 2 | 4 | 2053 | 537 | 6 | 1 | 33.33 | 0.10 | 0.19 | 0.48 |
| redisraft_restore_log_entry_decode_failure | 1 | 5 | 1027 | 1563 | 6 | 1 | 16.67 | 0.10 | 0.19 | 0.48 |
| redisraft_restore_membership_reconstruction_failure | 0 | 6 | 150 | 2133 | 6 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |

## R-NR, round 26

`"Predicate(at least 1 AppendEntries -> LogRestore where commit eq index)" > 1`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 2 | 2 | 2267 | 2 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 2 | 16 | 2255 | 2 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 2 | 22 | 2248 | 2 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 2 | 7 | 2262 | 2 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 2 | 3 | 2267 | 2 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 2 | 11 | 2269 | 2 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 2 | 7 | 2262 | 2 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 2 | 1 | 2268 | 2 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 2 | 14 | 2255 | 2 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 1 | 1 | 11 | 2259 | 2 | 1 | 50.00 | 8.33 | 14.29 | 25.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 2 | 7 | 2264 | 2 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 1 | 2 | 48 | 2227 | 3 | 0 | 33.33 | 2.04 | 3.85 | 8.20 |
| redisraft_flush_error_assertion | 0 | 2 | 8 | 2261 | 2 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 0 | 2 | 468 | 2049 | 2 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_membership_node_allocation_failure | 0 | 2 | 1 | 2268 | 2 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 2 | 24 | 2246 | 2 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 2 | 2 | 2267 | 2 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 1 | 2 | 335 | 2269 | 3 | 0 | 33.33 | 0.30 | 0.59 | 1.44 |
| redisraft_post_restore_empty_log_index_failure | 0 | 2 | 293 | 2034 | 2 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_requestvote_last_log_entry_decode_failure | 1 | 1 | 2054 | 540 | 2 | 1 | 50.00 | 0.05 | 0.10 | 0.24 |
| redisraft_restore_log_entry_decode_failure | 0 | 2 | 1028 | 1566 | 2 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_restore_membership_reconstruction_failure | 0 | 2 | 150 | 2137 | 2 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |

## R-NR, round 27

`"Predicate(at least 2 AppendEntriesResp -> AppendEntriesResp where index lt index)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 20 | 2 | 2249 | 20 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 20 | 16 | 2237 | 20 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 20 | 22 | 2230 | 20 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 3 | 17 | 4 | 2247 | 20 | 1 | 15.00 | 42.86 | 22.22 | 17.24 |
| model_fuzz_message_queue_mutex_corruption | 0 | 20 | 3 | 2249 | 20 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 20 | 11 | 2251 | 20 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 1 | 19 | 6 | 2245 | 20 | 1 | 5.00 | 14.29 | 7.41 | 5.75 |
| redis_crash_report_thread_shutdown_failure | 0 | 20 | 1 | 2250 | 20 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 20 | 14 | 2237 | 20 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 4 | 17 | 8 | 2243 | 21 | 0 | 19.05 | 33.33 | 24.24 | 20.83 |
| redisraft_appendentries_send_log_entry_decode_failure | 1 | 19 | 6 | 2247 | 20 | 1 | 5.00 | 14.29 | 7.41 | 5.75 |
| redisraft_apply_log_entry_decode_failure | 8 | 12 | 41 | 2217 | 20 | 1 | 40.00 | 16.33 | 23.19 | 31.01 |
| redisraft_flush_error_assertion | 2 | 18 | 6 | 2245 | 20 | 1 | 10.00 | 25.00 | 14.29 | 11.36 |
| redisraft_info_log_entry_decode_failure | 1 | 19 | 467 | 2032 | 20 | 1 | 5.00 | 0.21 | 0.41 | 0.91 |
| redisraft_membership_node_allocation_failure | 0 | 20 | 1 | 2250 | 20 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 20 | 24 | 2228 | 20 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 20 | 2 | 2249 | 20 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 1 | 20 | 335 | 2251 | 21 | 0 | 4.76 | 0.30 | 0.56 | 1.19 |
| redisraft_post_restore_empty_log_index_failure | 0 | 20 | 293 | 2016 | 20 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_requestvote_last_log_entry_decode_failure | 0 | 20 | 2055 | 521 | 20 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_restore_log_entry_decode_failure | 4 | 17 | 1024 | 1551 | 21 | 0 | 19.05 | 0.39 | 0.76 | 1.80 |
| redisraft_restore_membership_reconstruction_failure | 1 | 19 | 149 | 2120 | 20 | 1 | 5.00 | 0.67 | 1.18 | 2.17 |

## R-NR, round 28

`"Predicate(at least 1 LogRestore -> AppendEntries where index gt index)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 10 | 2 | 2259 | 10 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 10 | 16 | 2247 | 10 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 10 | 22 | 2240 | 10 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 2 | 8 | 5 | 2256 | 10 | 0 | 20.00 | 28.57 | 23.53 | 21.28 |
| model_fuzz_message_queue_mutex_corruption | 0 | 10 | 3 | 2259 | 10 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 10 | 11 | 2261 | 10 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 10 | 7 | 2254 | 10 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 10 | 1 | 2260 | 10 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 10 | 14 | 2247 | 10 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 10 | 12 | 2250 | 10 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 10 | 7 | 2256 | 10 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 6 | 4 | 43 | 2225 | 10 | 0 | 60.00 | 12.24 | 20.34 | 33.71 |
| redisraft_flush_error_assertion | 1 | 9 | 7 | 2254 | 10 | 0 | 10.00 | 12.50 | 11.11 | 10.42 |
| redisraft_info_log_entry_decode_failure | 0 | 10 | 468 | 2041 | 10 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_membership_node_allocation_failure | 0 | 10 | 1 | 2260 | 10 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 10 | 24 | 2238 | 10 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 10 | 2 | 2259 | 10 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 0 | 10 | 336 | 2261 | 10 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_post_restore_empty_log_index_failure | 0 | 10 | 293 | 2026 | 10 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_requestvote_last_log_entry_decode_failure | 1 | 9 | 2054 | 532 | 10 | 0 | 10.00 | 0.05 | 0.10 | 0.24 |
| redisraft_restore_log_entry_decode_failure | 0 | 10 | 1028 | 1558 | 10 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_restore_membership_reconstruction_failure | 0 | 10 | 150 | 2129 | 10 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |

## R-NR, round 29

`"Predicate(at least 1 AppendEntries -> AppendEntries where term gt term)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 3 | 2 | 2266 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 3 | 16 | 2254 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 3 | 22 | 2247 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 3 | 7 | 2261 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 3 | 3 | 2266 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 3 | 11 | 2268 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 3 | 7 | 2261 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 3 | 1 | 2267 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 3 | 14 | 2254 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 3 | 12 | 2257 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 3 | 7 | 2263 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 0 | 3 | 49 | 2226 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_flush_error_assertion | 0 | 3 | 8 | 2260 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 0 | 3 | 468 | 2048 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_membership_node_allocation_failure | 0 | 3 | 1 | 2267 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 3 | 24 | 2245 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 3 | 2 | 2266 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 0 | 3 | 336 | 2268 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_post_restore_empty_log_index_failure | 0 | 3 | 293 | 2033 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_requestvote_last_log_entry_decode_failure | 2 | 1 | 2053 | 540 | 3 | 0 | 66.67 | 0.10 | 0.19 | 0.48 |
| redisraft_restore_log_entry_decode_failure | 2 | 1 | 1026 | 1567 | 3 | 0 | 66.67 | 0.19 | 0.39 | 0.96 |
| redisraft_restore_membership_reconstruction_failure | 0 | 3 | 150 | 2136 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |

## R-NR, round 30

`"Predicate(at least 1 LogRestore -> AppendEntries where index gt commit)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 4 | 2 | 2265 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 4 | 16 | 2253 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 4 | 22 | 2246 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 4 | 7 | 2260 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 4 | 3 | 2265 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 4 | 11 | 2267 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 4 | 7 | 2260 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 4 | 1 | 2266 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 4 | 14 | 2253 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 1 | 3 | 11 | 2257 | 4 | 0 | 25.00 | 8.33 | 12.50 | 17.86 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 4 | 7 | 2262 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 3 | 1 | 46 | 2228 | 4 | 0 | 75.00 | 6.12 | 11.32 | 23.08 |
| redisraft_flush_error_assertion | 0 | 4 | 8 | 2259 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 0 | 4 | 468 | 2047 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_membership_node_allocation_failure | 0 | 4 | 1 | 2266 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 4 | 24 | 2244 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 4 | 2 | 2265 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 0 | 4 | 336 | 2267 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_post_restore_empty_log_index_failure | 0 | 4 | 293 | 2032 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_requestvote_last_log_entry_decode_failure | 0 | 4 | 2055 | 537 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_restore_log_entry_decode_failure | 0 | 4 | 1028 | 1564 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_restore_membership_reconstruction_failure | 0 | 4 | 150 | 2135 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |

## R-NR, round 31

`"Predicate(at least 1 AppendEntries -> LogRestore where commit eq index)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 3 | 2 | 2266 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 3 | 16 | 2254 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 3 | 22 | 2247 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 3 | 7 | 2261 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 3 | 3 | 2266 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 3 | 11 | 2268 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 3 | 7 | 2261 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 3 | 1 | 2267 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 3 | 14 | 2254 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 1 | 2 | 11 | 2258 | 3 | 0 | 33.33 | 8.33 | 13.33 | 20.83 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 3 | 7 | 2263 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 2 | 1 | 47 | 2228 | 3 | 0 | 66.67 | 4.08 | 7.69 | 16.39 |
| redisraft_flush_error_assertion | 0 | 3 | 8 | 2260 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 1 | 2 | 467 | 2049 | 3 | 0 | 33.33 | 0.21 | 0.42 | 1.04 |
| redisraft_membership_node_allocation_failure | 0 | 3 | 1 | 2267 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 3 | 24 | 2245 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 3 | 2 | 2266 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 0 | 3 | 336 | 2268 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_post_restore_empty_log_index_failure | 0 | 3 | 293 | 2033 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_requestvote_last_log_entry_decode_failure | 1 | 2 | 2054 | 539 | 3 | 0 | 33.33 | 0.05 | 0.10 | 0.24 |
| redisraft_restore_log_entry_decode_failure | 0 | 3 | 1028 | 1565 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_restore_membership_reconstruction_failure | 0 | 3 | 150 | 2136 | 3 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |

## R-NR, round 32

`"Predicate(at least 1 LogRestore -> AppendEntries where index eq commit)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 4 | 2 | 2265 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 4 | 16 | 2253 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 4 | 22 | 2246 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 4 | 7 | 2260 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 4 | 3 | 2265 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 4 | 11 | 2267 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 4 | 7 | 2260 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 4 | 1 | 2266 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 4 | 14 | 2253 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 4 | 12 | 2256 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 4 | 7 | 2262 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 1 | 3 | 48 | 2226 | 4 | 0 | 25.00 | 2.04 | 3.77 | 7.69 |
| redisraft_flush_error_assertion | 1 | 3 | 7 | 2260 | 4 | 0 | 25.00 | 12.50 | 16.67 | 20.83 |
| redisraft_info_log_entry_decode_failure | 1 | 3 | 467 | 2048 | 4 | 0 | 25.00 | 0.21 | 0.42 | 1.03 |
| redisraft_membership_node_allocation_failure | 0 | 4 | 1 | 2266 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 4 | 24 | 2244 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 4 | 2 | 2265 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 0 | 4 | 336 | 2267 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_post_restore_empty_log_index_failure | 0 | 4 | 293 | 2032 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_requestvote_last_log_entry_decode_failure | 0 | 4 | 2055 | 537 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_restore_log_entry_decode_failure | 2 | 2 | 1026 | 1566 | 4 | 0 | 50.00 | 0.19 | 0.39 | 0.96 |
| redisraft_restore_membership_reconstruction_failure | 0 | 4 | 150 | 2135 | 4 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |

## R-NR, round 33

`"Predicate(at least 1 LogRestore -> RequestVote where index gt index)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 1 | 2 | 2268 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 1 | 16 | 2256 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 1 | 22 | 2249 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 1 | 7 | 2263 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 1 | 3 | 2268 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 1 | 11 | 2270 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 1 | 7 | 2263 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 1 | 1 | 2269 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 1 | 14 | 2256 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 1 | 12 | 2259 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 1 | 7 | 2265 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 0 | 1 | 49 | 2228 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_flush_error_assertion | 0 | 1 | 8 | 2262 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 0 | 1 | 468 | 2050 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_membership_node_allocation_failure | 0 | 1 | 1 | 2269 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 1 | 24 | 2247 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 1 | 2 | 2268 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 1 | 1 | 335 | 2270 | 2 | 0 | 50.00 | 0.30 | 0.59 | 1.45 |
| redisraft_post_restore_empty_log_index_failure | 0 | 1 | 293 | 2035 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_requestvote_last_log_entry_decode_failure | 1 | 1 | 2054 | 540 | 2 | 0 | 50.00 | 0.05 | 0.10 | 0.24 |
| redisraft_restore_log_entry_decode_failure | 1 | 0 | 1027 | 1568 | 1 | 1 | 100.00 | 0.10 | 0.19 | 0.48 |
| redisraft_restore_membership_reconstruction_failure | 0 | 1 | 150 | 2138 | 1 | 1 | 0.00 | 0.00 | 0.00 | 0.00 |

## R-NR, round 34

`"Predicate(at least 1 AppendEntries -> AppendEntries where )" > 1`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 1 | 2 | 2268 | 1 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 1 | 16 | 2256 | 1 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 1 | 22 | 2249 | 1 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 1 | 7 | 2263 | 1 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 0 | 1 | 3 | 2268 | 1 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 1 | 11 | 2270 | 1 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 1 | 7 | 2263 | 1 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 1 | 1 | 2269 | 1 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 1 | 14 | 2256 | 1 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 1 | 12 | 2259 | 1 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 1 | 7 | 2265 | 1 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 0 | 1 | 49 | 2228 | 1 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_flush_error_assertion | 0 | 1 | 8 | 2262 | 1 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 0 | 1 | 468 | 2050 | 1 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_membership_node_allocation_failure | 0 | 1 | 1 | 2269 | 1 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 1 | 24 | 2247 | 1 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 1 | 2 | 2268 | 1 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 0 | 1 | 336 | 2270 | 1 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_post_restore_empty_log_index_failure | 0 | 1 | 293 | 2035 | 1 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_requestvote_last_log_entry_decode_failure | 0 | 1 | 2055 | 540 | 1 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_restore_log_entry_decode_failure | 1 | 0 | 1027 | 1568 | 1 | 0 | 100.00 | 0.10 | 0.19 | 0.48 |
| redisraft_restore_membership_reconstruction_failure | 0 | 1 | 150 | 2138 | 1 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |

## R-NRD, round 1

`"Predicate(at least 1 LogRestore -> LogRead where applied eq target)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 2044 | 2 | 225 | 2044 | 339 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 9 | 2037 | 7 | 220 | 2046 | 337 | 0.44 | 56.25 | 0.87 | 0.55 |
| model_fuzz_http_poll_memory_failure | 13 | 2032 | 9 | 218 | 2045 | 338 | 0.64 | 59.09 | 1.26 | 0.79 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 2044 | 7 | 220 | 2044 | 339 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 2 | 2043 | 1 | 226 | 2045 | 338 | 0.10 | 66.67 | 0.20 | 0.12 |
| process_heap_corruption_detected_by_allocator | 3 | 2044 | 8 | 227 | 2047 | 336 | 0.15 | 27.27 | 0.29 | 0.18 |
| redis_crash_report_memory_test_failure | 7 | 2037 | 0 | 227 | 2044 | 339 | 0.34 | 100.00 | 0.68 | 0.43 |
| redis_crash_report_thread_shutdown_failure | 1 | 2043 | 0 | 227 | 2044 | 339 | 0.05 | 100.00 | 0.10 | 0.06 |
| redisraft_appendentries_log_file_write_failure | 14 | 2030 | 0 | 227 | 2044 | 339 | 0.68 | 100.00 | 1.36 | 0.85 |
| redisraft_appendentries_receive_log_entry_decode_failure | 12 | 2033 | 0 | 227 | 2045 | 338 | 0.59 | 100.00 | 1.17 | 0.73 |
| redisraft_appendentries_send_log_entry_decode_failure | 6 | 2040 | 1 | 226 | 2046 | 337 | 0.29 | 85.71 | 0.58 | 0.37 |
| redisraft_apply_log_entry_decode_failure | 49 | 2002 | 0 | 227 | 2051 | 332 | 2.39 | 100.00 | 4.67 | 2.97 |
| redisraft_flush_error_assertion | 8 | 2036 | 0 | 227 | 2044 | 339 | 0.39 | 100.00 | 0.78 | 0.49 |
| redisraft_info_log_entry_decode_failure | 467 | 1825 | 1 | 226 | 2292 | 91 | 20.38 | 99.79 | 33.84 | 24.23 |
| redisraft_membership_node_allocation_failure | 1 | 2043 | 0 | 227 | 2044 | 339 | 0.05 | 100.00 | 0.10 | 0.06 |
| redisraft_missing_membership_node_on_apply | 24 | 2021 | 0 | 227 | 2045 | 338 | 1.17 | 100.00 | 2.32 | 1.46 |
| redisraft_peer_connection_state_failure | 1 | 2043 | 1 | 226 | 2044 | 339 | 0.05 | 50.00 | 0.10 | 0.06 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 336 | 2044 | 0 | 227 | 2380 | 3 | 14.12 | 100.00 | 24.74 | 17.05 |
| redisraft_post_restore_empty_log_index_failure | 84 | 2010 | 209 | 26 | 2094 | 289 | 4.01 | 28.67 | 7.04 | 4.84 |
| redisraft_requestvote_last_log_entry_decode_failure | 2055 | 314 | 0 | 227 | 2369 | 14 | 86.75 | 100.00 | 92.90 | 89.11 |
| redisraft_restore_log_entry_decode_failure | 1011 | 1358 | 17 | 210 | 2369 | 14 | 42.68 | 98.35 | 59.52 | 48.12 |
| redisraft_restore_membership_reconstruction_failure | 150 | 1912 | 0 | 227 | 2062 | 321 | 7.27 | 100.00 | 13.56 | 8.93 |

## R-NRD, round 2

`"Predicate(at least 1 LogDecode -> LogRestore where applied eq index)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 2 | 200 | 0 | 2069 | 202 | 8 | 0.99 | 100.00 | 1.96 | 1.23 |
| model_fuzz_http_handler_lifecycle_failure | 7 | 195 | 9 | 2062 | 202 | 8 | 3.47 | 43.75 | 6.42 | 4.25 |
| model_fuzz_http_poll_memory_failure | 9 | 193 | 13 | 2057 | 202 | 8 | 4.46 | 40.91 | 8.04 | 5.42 |
| model_fuzz_message_id_registry_concurrency_failure | 0 | 202 | 7 | 2062 | 202 | 8 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_queue_mutex_corruption | 1 | 201 | 2 | 2068 | 202 | 8 | 0.50 | 33.33 | 0.98 | 0.62 |
| process_heap_corruption_detected_by_allocator | 8 | 202 | 3 | 2069 | 210 | 0 | 3.81 | 72.73 | 7.24 | 4.70 |
| redis_crash_report_memory_test_failure | 0 | 202 | 7 | 2062 | 202 | 8 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 202 | 1 | 2068 | 202 | 8 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 202 | 14 | 2055 | 202 | 8 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 202 | 12 | 2058 | 202 | 8 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 202 | 7 | 2064 | 202 | 8 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 0 | 202 | 49 | 2027 | 202 | 8 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_flush_error_assertion | 0 | 202 | 8 | 2061 | 202 | 8 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 0 | 202 | 468 | 1849 | 202 | 8 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_membership_node_allocation_failure | 0 | 202 | 1 | 2068 | 202 | 8 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 202 | 24 | 2046 | 202 | 8 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 202 | 2 | 2067 | 202 | 8 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 0 | 202 | 336 | 2069 | 202 | 8 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_post_restore_empty_log_index_failure | 209 | 1 | 84 | 2035 | 210 | 0 | 99.52 | 71.33 | 83.10 | 92.23 |
| redisraft_requestvote_last_log_entry_decode_failure | 0 | 202 | 2055 | 339 | 202 | 8 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_restore_log_entry_decode_failure | 0 | 202 | 1028 | 1366 | 202 | 8 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_restore_membership_reconstruction_failure | 0 | 202 | 150 | 1937 | 202 | 8 | 0.00 | 0.00 | 0.00 | 0.00 |

## R-NRD, round 3

`"Predicate(at least 1 LogRead -> LogDecode where index lt target)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 21 | 2 | 2248 | 21 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 21 | 16 | 2236 | 21 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 21 | 22 | 2229 | 21 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 4 | 17 | 3 | 2247 | 21 | 0 | 19.05 | 57.14 | 28.57 | 21.98 |
| model_fuzz_message_queue_mutex_corruption | 0 | 21 | 3 | 2248 | 21 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 21 | 11 | 2250 | 21 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 21 | 7 | 2243 | 21 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 21 | 1 | 2249 | 21 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 21 | 14 | 2236 | 21 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 21 | 12 | 2239 | 21 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 21 | 7 | 2245 | 21 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 0 | 21 | 49 | 2208 | 21 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_flush_error_assertion | 0 | 21 | 8 | 2242 | 21 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 0 | 21 | 468 | 2030 | 21 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_membership_node_allocation_failure | 0 | 21 | 1 | 2249 | 21 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 21 | 24 | 2227 | 21 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 1 | 20 | 1 | 2249 | 21 | 0 | 4.76 | 50.00 | 8.70 | 5.81 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 0 | 21 | 336 | 2250 | 21 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_post_restore_empty_log_index_failure | 0 | 21 | 293 | 2015 | 21 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_requestvote_last_log_entry_decode_failure | 0 | 21 | 2055 | 520 | 21 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_restore_log_entry_decode_failure | 16 | 5 | 1012 | 1563 | 21 | 0 | 76.19 | 1.56 | 3.05 | 7.19 |
| redisraft_restore_membership_reconstruction_failure | 0 | 21 | 150 | 2118 | 21 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |

## R-NRD, round 4

`"Predicate(at least 2 AppendEntriesResp -> LogDecode where index lt applied)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 2 | 2 | 2267 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 2 | 16 | 2255 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 2 | 22 | 2248 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 2 | 0 | 5 | 2264 | 2 | 0 | 100.00 | 28.57 | 44.44 | 66.67 |
| model_fuzz_message_queue_mutex_corruption | 0 | 2 | 3 | 2267 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 2 | 11 | 2269 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 2 | 7 | 2262 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 2 | 1 | 2268 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 2 | 14 | 2255 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 2 | 12 | 2258 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 1 | 1 | 6 | 2265 | 2 | 0 | 50.00 | 14.29 | 22.22 | 33.33 |
| redisraft_apply_log_entry_decode_failure | 0 | 2 | 49 | 2227 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_flush_error_assertion | 0 | 2 | 8 | 2261 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 1 | 1 | 467 | 2050 | 2 | 0 | 50.00 | 0.21 | 0.43 | 1.05 |
| redisraft_membership_node_allocation_failure | 0 | 2 | 1 | 2268 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 2 | 24 | 2246 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 2 | 2 | 2267 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 0 | 2 | 336 | 2269 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_post_restore_empty_log_index_failure | 0 | 2 | 293 | 2034 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_requestvote_last_log_entry_decode_failure | 0 | 2 | 2055 | 539 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_restore_log_entry_decode_failure | 0 | 2 | 1028 | 1566 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_restore_membership_reconstruction_failure | 0 | 2 | 150 | 2137 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |

## R-NRD, round 5

`"Predicate(at least 1 RestoreResult -> AppendEntries where count eq entries_count)" > 0`

| Label | TP | FP | FN | TN | Known assigned | Unknown assigned | Precision | Recall | F1 | F0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| model_fuzz_appendentries_deserialization_failure | 0 | 2 | 2 | 2267 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_handler_lifecycle_failure | 0 | 2 | 16 | 2255 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_http_poll_memory_failure | 0 | 2 | 22 | 2248 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| model_fuzz_message_id_registry_concurrency_failure | 1 | 1 | 6 | 2263 | 2 | 0 | 50.00 | 14.29 | 22.22 | 33.33 |
| model_fuzz_message_queue_mutex_corruption | 0 | 2 | 3 | 2267 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| process_heap_corruption_detected_by_allocator | 0 | 2 | 11 | 2269 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_memory_test_failure | 0 | 2 | 7 | 2262 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redis_crash_report_thread_shutdown_failure | 0 | 2 | 1 | 2268 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_log_file_write_failure | 0 | 2 | 14 | 2255 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_receive_log_entry_decode_failure | 0 | 2 | 12 | 2258 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_appendentries_send_log_entry_decode_failure | 0 | 2 | 7 | 2264 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_apply_log_entry_decode_failure | 0 | 2 | 49 | 2227 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_flush_error_assertion | 0 | 2 | 8 | 2261 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_info_log_entry_decode_failure | 0 | 2 | 468 | 2049 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_membership_node_allocation_failure | 0 | 2 | 1 | 2268 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_missing_membership_node_on_apply | 0 | 2 | 24 | 2246 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_peer_connection_state_failure | 0 | 2 | 2 | 2267 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_persisted_log_entry_decode_failure_unknown_caller | 0 | 2 | 336 | 2269 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_post_restore_empty_log_index_failure | 0 | 2 | 293 | 2034 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_requestvote_last_log_entry_decode_failure | 0 | 2 | 2055 | 539 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| redisraft_restore_log_entry_decode_failure | 1 | 1 | 1027 | 1567 | 2 | 0 | 50.00 | 0.10 | 0.19 | 0.48 |
| redisraft_restore_membership_reconstruction_failure | 0 | 2 | 150 | 2137 | 2 | 0 | 0.00 | 0.00 | 0.00 | 0.00 |

