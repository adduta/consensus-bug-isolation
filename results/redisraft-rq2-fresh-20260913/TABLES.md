# Complete selected-predicate tables

These tables show the actual selection order. The diagnosis column is the most frequent recorded diagnosis in that group, chosen only for compact display; the full multi-label scores are in `analysis/all-scores.csv`.

Precision is conditional on known labels. P lower bound additionally counts every unknown group member in the denominator. Recall uses the full retained campaign support, not only the remaining failures. F0.5 weights precision more strongly. Group metrics are in-sample, after removal of earlier groups.

## September 8: ISOLATION

| Rank | Selected predicate | Importance | Group size | Most frequent diagnosis | TP / support | P | P lower bound | R | F1 | F0.5 |
|---:|---|---:|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | `"Predicate(at least 1 RequestVote -> AppendEntries where log_term gt log_term)" > 0` | 0.221227 | 40 | requestvote_last_log_entry_decode_failure | 18 / 1324 | 45.00% | 45.00% | 1.36% | 2.64% | 6.06% |
| 2 | `"Predicate(at least 1 RequestVoteResp -> AppendEntriesResp where term gt term)" > 0` | 0.180187 | 3 | restore_log_entry_decode_failure | 3 / 546 | 100.00% | 100.00% | 0.55% | 1.09% | 2.69% |
| 3 | `"Predicate(at least 1 RequestVote -> RequestVote where peers eq peers)" > 1` | 0.127850 | 144 | requestvote_last_log_entry_decode_failure | 121 / 1324 | 84.03% | 84.03% | 9.14% | 16.49% | 31.84% |
| 4 | `"Predicate(at least 1 AppendEntriesResp -> RequestVoteResp where term gt term)" > 0` | 0.082654 | 2 | info_log_entry_decode_failure | 1 / 156 | 50.00% | 50.00% | 0.64% | 1.27% | 3.05% |
| 5 | `"Predicate(at least 1 AppendEntries -> RequestVoteResp where term eq request_term)" > 1` | 0.074908 | 6 | requestvote_last_log_entry_decode_failure | 4 / 1324 | 66.67% | 66.67% | 0.30% | 0.60% | 1.48% |
| 6 | `"Predicate(at least 1 AppendEntries -> RequestVoteResp where peers isdisjoint peers)" > 0` | 0.061671 | 69 | requestvote_last_log_entry_decode_failure | 51 / 1324 | 73.91% | 73.91% | 3.85% | 7.32% | 15.94% |
| 7 | `"Predicate(at least 1 AppendEntries -> RequestVoteResp where term gt term)" > 0` | 0.057543 | 59 | requestvote_last_log_entry_decode_failure | 30 / 1324 | 51.72% | 50.85% | 2.27% | 4.34% | 9.64% |
| 8 | `"Predicate(at least 1 RequestVoteResp -> AppendEntries where term gt term)" > 0` | 0.039315 | 4 | requestvote_last_log_entry_decode_failure | 3 / 1324 | 75.00% | 75.00% | 0.23% | 0.45% | 1.12% |
| 9 | `"Predicate(at least 1 AppendEntriesResp -> RequestVoteResp where peers ne peers)" > 0` | 0.033610 | 6 | requestvote_last_log_entry_decode_failure | 3 / 1324 | 50.00% | 50.00% | 0.23% | 0.45% | 1.11% |
| 10 | `"Predicate(at least 1 RequestVote -> AppendEntries where index lt index)" > 0` | 0.032264 | 13 | requestvote_last_log_entry_decode_failure | 8 / 1324 | 61.54% | 61.54% | 0.60% | 1.20% | 2.91% |
| 11 | `"Predicate(at least 1 RequestVote -> AppendEntries where index gt index)" > 0` | 0.022863 | 56 | requestvote_last_log_entry_decode_failure | 37 / 1324 | 66.07% | 66.07% | 2.79% | 5.36% | 11.95% |
| 12 | `"Predicate(at least 1 RequestVote -> AppendEntries where peers eq peers)" > 0` | 0.034011 | 33 | requestvote_last_log_entry_decode_failure | 25 / 1324 | 78.12% | 75.76% | 1.89% | 3.69% | 8.61% |
| 13 | `"Predicate(at least 1 AppendEntries -> RequestVote where commit eq index)" > 0` | 0.026576 | 2 | requestvote_last_log_entry_decode_failure | 1 / 1324 | 50.00% | 50.00% | 0.08% | 0.15% | 0.38% |
| 14 | `"Predicate(at least 1 AppendEntries -> RequestVote where peers isdisjoint peers)" > 0` | 0.016695 | 39 | requestvote_last_log_entry_decode_failure | 30 / 1324 | 76.92% | 76.92% | 2.27% | 4.40% | 10.14% |
| 15 | `"Predicate(at least 1 RequestVoteResp -> RequestVoteResp where term eq request_term)" > 0` | 0.011436 | 20 | requestvote_last_log_entry_decode_failure | 15 / 1324 | 75.00% | 75.00% | 1.13% | 2.23% | 5.34% |
| 16 | `"Predicate(at least 1 RequestVoteResp -> RequestVoteResp where request_term gt term)" > 0` | 0.012487 | 53 | requestvote_last_log_entry_decode_failure | 34 / 1324 | 65.38% | 64.15% | 2.57% | 4.94% | 11.10% |
| 17 | `"Predicate(at least 1 AppendEntries -> RequestVote where peers eq peers)" > 0` | 0.008686 | 13 | requestvote_last_log_entry_decode_failure | 10 / 1324 | 76.92% | 76.92% | 0.76% | 1.50% | 3.63% |
| 18 | `"Predicate(at least 1 RequestVoteResp -> RequestVote where peers isdisjoint peers)" > 0` | 0.007527 | 2 | requestvote_last_log_entry_decode_failure | 2 / 1324 | 100.00% | 100.00% | 0.15% | 0.30% | 0.75% |
| 19 | `"Predicate(at least 1 RequestVote -> AppendEntries where peers isdisjoint peers)" > 0` | 0.005655 | 6 | requestvote_last_log_entry_decode_failure | 4 / 1324 | 66.67% | 66.67% | 0.30% | 0.60% | 1.48% |
| 20 | `"Predicate(at least 1 AppendEntries -> RequestVoteResp where peers eq peers)" > 0` | 0.005156 | 89 | requestvote_last_log_entry_decode_failure | 69 / 1324 | 77.53% | 77.53% | 5.21% | 9.77% | 20.54% |
| 21 | `"Predicate(at least 1 RequestVote -> AppendEntriesResp where peers eq peers)" > 0` | 0.004481 | 782 | requestvote_last_log_entry_decode_failure | 592 / 1324 | 76.09% | 75.70% | 44.71% | 56.33% | 66.73% |
| 22 | `"Predicate(at least 1 RequestVote -> AppendEntriesResp where peers ne peers)" > 0` | 0.006753 | 70 | requestvote_last_log_entry_decode_failure | 50 / 1324 | 72.46% | 71.43% | 3.78% | 7.18% | 15.62% |
| 23 | `"Predicate(at least 2 AppendEntriesResp -> AppendEntriesResp where reject ne reject)" > 0` | 0.004967 | 96 | post_restore_empty_log_index_failure | 64 / 365 | 68.82% | 66.67% | 17.53% | 27.95% | 43.42% |
| 24 | `"Predicate(at least 1 AppendEntriesResp -> AppendEntriesResp where term gt term)" > 0` | 0.007458 | 15 | post_restore_empty_log_index_failure | 13 / 365 | 86.67% | 86.67% | 3.56% | 6.84% | 15.29% |
| 25 | `"Predicate(at least 2 AppendEntriesResp -> RequestVote where index lt index)" > 0` | 0.001639 | 4 | requestvote_last_log_entry_decode_failure | 3 / 1324 | 75.00% | 75.00% | 0.23% | 0.45% | 1.12% |
| 26 | `"Predicate(at least 1 RequestVote -> RequestVote where index eq index)" > 0` | 0.000789 | 58 | requestvote_last_log_entry_decode_failure | 53 / 1324 | 91.38% | 91.38% | 4.00% | 7.67% | 17.03% |
| 27 | `"Predicate(at least 1 RequestVote -> RequestVote where index lt index)" > 0` | 0.001110 | 2 | requestvote_last_log_entry_decode_failure | 2 / 1324 | 100.00% | 100.00% | 0.15% | 0.30% | 0.75% |
| 28 | `"Predicate(at least 2 AppendEntriesResp -> AppendEntriesResp where reject eq reject)" > 0` | 0.000396 | 36 | post_restore_empty_log_index_failure | 18 / 365 | 50.00% | 50.00% | 4.93% | 8.98% | 17.68% |
| 29 | `"Predicate(at least 1 AppendEntries -> AppendEntries where term gt term)" > 0` | 0.000993 | 33 | post_restore_empty_log_index_failure | 24 / 365 | 75.00% | 72.73% | 6.58% | 12.09% | 24.34% |
| 30 | `"Predicate(at least 1 AppendEntriesResp -> RequestVote where peers eq peers)" > 0` | 0.000033 | 58 | requestvote_last_log_entry_decode_failure | 52 / 1324 | 89.66% | 89.66% | 3.93% | 7.53% | 16.71% |
| 31 | `"Predicate(at least 1 AppendEntriesResp -> RequestVote where peers isdisjoint peers)" > 0` | 0.000372 | 3 | requestvote_last_log_entry_decode_failure | 2 / 1324 | 66.67% | 66.67% | 0.15% | 0.30% | 0.75% |
| 32 | `"Predicate(at least 1 AppendEntriesResp -> AppendEntriesResp where term eq term)" > 0` | 0.000009 | 164 | post_restore_empty_log_index_failure | 94 / 365 | 59.49% | 57.32% | 25.75% | 35.95% | 47.14% |
| 33 | `"Predicate(at least 1 AppendEntries -> AppendEntries where commit eq index)" > 0` | 0.000006 | 25 | post_restore_empty_log_index_failure | 15 / 365 | 60.00% | 60.00% | 4.11% | 7.69% | 16.13% |

## September 8: PRED-current

| Rank | Selected predicate | Importance | Group size | Most frequent diagnosis | TP / support | P | P lower bound | R | F1 | F0.5 |
|---:|---|---:|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | `PRED BRANCH redisraft/src/redisraft.c:1782:5 1` | 0.957538 | 2002 | requestvote_last_log_entry_decode_failure | 1321 / 1324 | 66.52% | 65.98% | 99.77% | 79.82% | 71.27% |
| 2 | `PRED BRANCH redisraft/src/log.c:235:5 1` | 0.499956 | 2 | requestvote_last_log_entry_decode_failure | 2 / 1324 | 100.00% | 100.00% | 0.15% | 0.30% | 0.75% |
| 3 | `PRED BRANCH redisraft/deps/raft/src/raft_server.c:1031:5 1` | 0.000380 | 3 | requestvote_last_log_entry_decode_failure | 1 / 1324 | 100.00% | 33.33% | 0.08% | 0.15% | 0.38% |
| 4 | `PRED BRANCH redisraft/deps/raft/src/raft_server.c:653:9 0` | 0.000294 | 3 | redis_process_crash_without_recoverable_backtrace | 2 / 3 | 66.67% | 66.67% | 66.67% | 66.67% | 66.67% |

## September 8: PRED-site-observed

| Rank | Selected predicate | Importance | Group size | Most frequent diagnosis | TP / support | P | P lower bound | R | F1 | F0.5 |
|---:|---|---:|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | `PRED BRANCH redisraft/src/log.c:235:5 1` | 0.911010 | 964 | requestvote_last_log_entry_decode_failure | 949 / 1324 | 98.65% | 98.44% | 71.68% | 83.03% | 91.74% |
| 2 | `PRED WHILE redisraft/src/test_network_wrapper.c:407:5 0` | 0.936365 | 589 | post_restore_empty_log_index_failure | 345 / 365 | 58.57% | 58.57% | 94.52% | 72.33% | 63.40% |
| 3 | `PRED BRANCH redisraft/src/util.c:393:5 1` | 0.906641 | 175 | requestvote_last_log_entry_decode_failure | 162 / 1324 | 94.19% | 92.57% | 12.24% | 21.66% | 40.26% |
| 4 | `PRED BRANCH redisraft/src/util.c:398:5 1` | 0.847808 | 66 | requestvote_last_log_entry_decode_failure | 57 / 1324 | 90.48% | 86.36% | 4.31% | 8.22% | 18.08% |
| 5 | `PRED BRANCH redisraft/src/log.c:212:5 1` | 0.656524 | 14 | requestvote_last_log_entry_decode_failure | 14 / 1324 | 100.00% | 100.00% | 1.06% | 2.09% | 5.07% |
| 6 | `PRED BRANCH redisraft/deps/raft/src/raft_server.c:188:9 0` | 0.620621 | 11 | restore_membership_reconstruction_failure | 10 / 94 | 100.00% | 90.91% | 10.64% | 19.23% | 37.31% |
| 7 | `PRED BRANCH redisraft/src/log.c:223:5 1` | 0.608002 | 10 | requestvote_last_log_entry_decode_failure | 9 / 1324 | 90.00% | 90.00% | 0.68% | 1.35% | 3.30% |
| 8 | `PRED BRANCH redisraft/deps/raft/src/raft_server.c:291:22 0` | 0.529715 | 10 | requestvote_last_log_entry_decode_failure | 9 / 1324 | 90.00% | 90.00% | 0.68% | 1.35% | 3.30% |
| 9 | `PRED BRANCH redisraft/src/file.c:163:13 1` | 0.351638 | 3 | requestvote_last_log_entry_decode_failure | 1 / 1324 | 50.00% | 33.33% | 0.08% | 0.15% | 0.38% |
| 10 | `PRED BRANCH redisraft/src/log.c:387:5 1` | 0.352644 | 3 | flush_error_assertion | 2 / 42 | 100.00% | 66.67% | 4.76% | 9.09% | 20.00% |
| 11 | `PRED BRANCH redisraft/src/file.c:225:16 1` | 0.064778 | 9 | requestvote_last_log_entry_decode_failure | 7 / 1324 | 77.78% | 77.78% | 0.53% | 1.05% | 2.57% |
| 12 | `PRED BRANCH redisraft/deps/raft/src/raft_server.c:534:5 0` | 0.023549 | 3 | restore_log_entry_decode_failure | 2 / 546 | 66.67% | 66.67% | 0.37% | 0.73% | 1.79% |
| 13 | `PRED BRANCH redisraft/src/file.c:95:9 1` | 0.019565 | 15 | appendentries_log_file_write_failure | 14 / 17 | 93.33% | 93.33% | 82.35% | 87.50% | 90.91% |
| 14 | `PRED BRANCH redisraft/deps/raft/src/raft_server.c:998:5 0` | 0.010169 | 111 | requestvote_last_log_entry_decode_failure | 100 / 1324 | 91.74% | 90.09% | 7.55% | 13.96% | 28.41% |
| 15 | `PRED BRANCH redisraft/deps/raft/src/raft_server.c:833:5 1` | 0.001945 | 4 | post_restore_empty_log_index_failure | 4 / 365 | 100.00% | 100.00% | 1.10% | 2.17% | 5.25% |
| 16 | `PRED BRANCH redisraft/deps/raft/src/raft_server.c:466:5 1` | 0.001135 | 17 | post_restore_empty_log_index_failure | 11 / 365 | 73.33% | 64.71% | 3.01% | 5.79% | 12.94% |
| 17 | `PRED BRANCH redisraft/deps/raft/src/raft_server.c:755:5 1` | 0.000210 | 5 | message_id_registry_concurrency_failure | 2 / 6 | 40.00% | 40.00% | 33.33% | 36.36% | 38.46% |
| 18 | `PRED BRANCH redisraft/deps/raft/src/raft_node.c:106:5 0` | 0.000000 | 1 | appendentries_receive_log_entry_decode_failure | 1 / 10 | 100.00% | 100.00% | 10.00% | 18.18% | 35.71% |

## September 10: ISOLATION

| Rank | Selected predicate | Importance | Group size | Most frequent diagnosis | TP / support | P | P lower bound | R | F1 | F0.5 |
|---:|---|---:|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | `"Predicate(at least 1 RequestVote -> AppendEntries where log_term gt log_term)" > 0` | 0.264476 | 43 | appendentries_log_file_write_failure | 22 / 22 | 52.38% | 51.16% | 100.00% | 68.75% | 57.89% |
| 2 | `"Predicate(at least 1 AppendEntriesResp -> RequestVoteResp where term gt term)" > 0` | 0.195983 | 4 | requestvote_last_log_entry_decode_failure | 2 / 1668 | 50.00% | 50.00% | 0.12% | 0.24% | 0.59% |
| 3 | `"Predicate(at least 1 RequestVoteResp -> AppendEntries where request_term eq term)" > 1` | 0.176498 | 8 | requestvote_last_log_entry_decode_failure | 6 / 1668 | 75.00% | 75.00% | 0.36% | 0.72% | 1.76% |
| 4 | `"Predicate(at least 1 AppendEntries -> RequestVote where term eq term)" > 0` | 0.138412 | 2 | persisted_log_entry_decode_failure_unknown_caller | 2 / 118 | 100.00% | 100.00% | 1.69% | 3.33% | 7.94% |
| 5 | `"Predicate(at least 1 RequestVoteResp -> RequestVoteResp where reject eq reject)" > 2` | 0.120370 | 2 | persisted_log_entry_decode_failure_unknown_caller | 1 / 118 | 50.00% | 50.00% | 0.85% | 1.67% | 3.97% |
| 6 | `"Predicate(at least 1 AppendEntries -> RequestVoteResp where term gt term)" > 0` | 0.117402 | 129 | restore_log_entry_decode_failure | 69 / 713 | 53.49% | 53.49% | 9.68% | 16.39% | 28.07% |
| 7 | `"Predicate(at least 2 AppendEntriesResp -> RequestVoteResp where reject ne reject)" > 0` | 0.097689 | 2 | requestvote_last_log_entry_decode_failure | 1 / 1668 | 50.00% | 50.00% | 0.06% | 0.12% | 0.30% |
| 8 | `"Predicate(at least 1 RequestVoteResp -> AppendEntriesResp where term ne term)" > 0` | 0.082879 | 2 | restore_log_entry_decode_failure | 1 / 713 | 50.00% | 50.00% | 0.14% | 0.28% | 0.69% |
| 9 | `"Predicate(at least 1 RequestVoteResp -> AppendEntries where peers ne peers)" > 0` | 0.079442 | 44 | requestvote_last_log_entry_decode_failure | 36 / 1668 | 85.71% | 81.82% | 2.16% | 4.21% | 9.80% |
| 10 | `"Predicate(at least 1 RequestVoteResp -> AppendEntries where peers eq peers)" > 1` | 0.047529 | 8 | requestvote_last_log_entry_decode_failure | 7 / 1668 | 87.50% | 87.50% | 0.42% | 0.84% | 2.06% |
| 11 | `"Predicate(at least 1 AppendEntries -> RequestVote where log_term lt log_term)" > 0` | 0.037232 | 79 | requestvote_last_log_entry_decode_failure | 66 / 1668 | 83.54% | 83.54% | 3.96% | 7.56% | 16.63% |
| 12 | `"Predicate(at least 1 RequestVote -> RequestVote where log_term gt log_term)" > 0` | 0.034643 | 9 | requestvote_last_log_entry_decode_failure | 9 / 1668 | 100.00% | 100.00% | 0.54% | 1.07% | 2.64% |
| 13 | `"Predicate(at least 1 RequestVote -> AppendEntries where index gt index)" > 0` | 0.031425 | 92 | requestvote_last_log_entry_decode_failure | 72 / 1668 | 78.26% | 78.26% | 4.32% | 8.18% | 17.68% |
| 14 | `"Predicate(at least 1 AppendEntries -> RequestVoteResp where term eq request_term)" > 1` | 0.031240 | 3 | requestvote_last_log_entry_decode_failure | 3 / 1668 | 100.00% | 100.00% | 0.18% | 0.36% | 0.89% |
| 15 | `"Predicate(at least 1 AppendEntriesResp -> AppendEntriesResp where peers ne peers)" > 0` | 0.020642 | 1336 | requestvote_last_log_entry_decode_failure | 958 / 1668 | 72.52% | 71.71% | 57.43% | 64.10% | 68.90% |
| 16 | `"Predicate(at least 1 RequestVoteResp -> AppendEntriesResp where peers eq peers)" > 0` | 0.013614 | 2 | requestvote_last_log_entry_decode_failure | 2 / 1668 | 100.00% | 100.00% | 0.12% | 0.24% | 0.60% |
| 17 | `"Predicate(at least 1 RequestVoteResp -> AppendEntries where request_term lt term)" > 0` | 0.010553 | 4 | requestvote_last_log_entry_decode_failure | 2 / 1668 | 50.00% | 50.00% | 0.12% | 0.24% | 0.59% |
| 18 | `"Predicate(at least 1 RequestVote -> AppendEntries where peers eq peers)" > 0` | 0.010334 | 7 | requestvote_last_log_entry_decode_failure | 6 / 1668 | 85.71% | 85.71% | 0.36% | 0.72% | 1.77% |
| 19 | `"Predicate(at least 1 RequestVote -> RequestVoteResp where peers eq peers)" > 0` | 0.006278 | 11 | requestvote_last_log_entry_decode_failure | 9 / 1668 | 81.82% | 81.82% | 0.54% | 1.07% | 2.63% |
| 20 | `"Predicate(at least 1 RequestVote -> AppendEntriesResp where peers eq peers)" > 0` | 0.005268 | 334 | requestvote_last_log_entry_decode_failure | 279 / 1668 | 83.78% | 83.53% | 16.73% | 27.89% | 46.50% |
| 21 | `"Predicate(at least 1 RequestVoteResp -> RequestVoteResp where term lt term)" > 0` | 0.014530 | 2 | flush_error_assertion | 1 / 42 | 50.00% | 50.00% | 2.38% | 4.55% | 10.00% |
| 22 | `"Predicate(at least 1 AppendEntries -> AppendEntries where term lt term)" > 0` | 0.002384 | 47 | post_restore_empty_log_index_failure | 26 / 297 | 59.09% | 55.32% | 8.75% | 15.25% | 27.48% |
| 23 | `"Predicate(at least 1 RequestVote -> AppendEntriesResp where index gt index)" > 0` | 0.000821 | 5 | requestvote_last_log_entry_decode_failure | 5 / 1668 | 100.00% | 100.00% | 0.30% | 0.60% | 1.48% |
| 24 | `"Predicate(at least 1 RequestVote -> RequestVote where index eq index)" > 0` | 0.000708 | 32 | requestvote_last_log_entry_decode_failure | 25 / 1668 | 83.33% | 78.12% | 1.50% | 2.94% | 6.99% |
| 25 | `"Predicate(at least 1 AppendEntriesResp -> RequestVote where peers eq peers)" > 0` | 0.000400 | 47 | requestvote_last_log_entry_decode_failure | 44 / 1668 | 93.62% | 93.62% | 2.64% | 5.13% | 11.85% |
| 26 | `"Predicate(at least 1 AppendEntries -> AppendEntries where commit eq index)" > 0` | 0.000025 | 92 | post_restore_empty_log_index_failure | 47 / 297 | 53.41% | 51.09% | 15.82% | 24.42% | 36.21% |

## September 10: PRED-current

| Rank | Selected predicate | Importance | Group size | Most frequent diagnosis | TP / support | P | P lower bound | R | F1 | F0.5 |
|---:|---|---:|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | `PRED BRANCH redisraft/src/redisraft.c:1782:5 1` | 0.949371 | 2333 | requestvote_last_log_entry_decode_failure | 1665 / 1668 | 71.86% | 71.37% | 99.82% | 83.56% | 76.12% |
| 2 | `PRED BRANCH redisraft/src/log.c:235:5 1` | 0.577092 | 3 | requestvote_last_log_entry_decode_failure | 3 / 1668 | 100.00% | 100.00% | 0.18% | 0.36% | 0.89% |
| 3 | `PRED BRANCH redisraft/src/file.c:95:9 1` | 0.002748 | 2 | flush_error_assertion | 1 / 42 | 100.00% | 50.00% | 2.38% | 4.65% | 10.87% |
| 4 | `PRED BRANCH redisraft/deps/raft/src/raft_server.c:1093:9 0` | 0.002106 | 2 | redis_process_crash_without_recoverable_backtrace | 2 / 9 | 100.00% | 100.00% | 22.22% | 36.36% | 58.82% |
| 5 | `PRED BRANCH redisraft/deps/raft/src/raft_server.c:998:5 1` | 0.000303 | 5 | redis_process_crash_without_recoverable_backtrace | 4 / 9 | 80.00% | 80.00% | 44.44% | 57.14% | 68.97% |
| 6 | `PRED BRANCH redisraft/deps/raft/src/raft_server.c:692:13 1` | 0.000344 | 2 | redis_process_crash_without_recoverable_backtrace | 2 / 9 | 100.00% | 100.00% | 22.22% | 36.36% | 58.82% |
| 7 | `PRED BRANCH redisraft/deps/raft/src/raft_node.c:106:5 0` | 0.000000 | 1 | redis_process_crash_without_recoverable_backtrace | 1 / 9 | 100.00% | 100.00% | 11.11% | 20.00% | 38.46% |

## September 10: PRED-site-observed

| Rank | Selected predicate | Importance | Group size | Most frequent diagnosis | TP / support | P | P lower bound | R | F1 | F0.5 |
|---:|---|---:|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | `PRED BRANCH redisraft/src/log.c:235:5 1` | 0.910241 | 1228 | requestvote_last_log_entry_decode_failure | 1215 / 1668 | 99.02% | 98.94% | 72.84% | 83.94% | 92.38% |
| 2 | `PRED WHILE redisraft/src/test_network_wrapper.c:407:5 0` | 0.927114 | 569 | post_restore_empty_log_index_failure | 283 / 297 | 49.82% | 49.74% | 95.29% | 65.43% | 55.08% |
| 3 | `PRED BRANCH redisraft/src/util.c:393:5 1` | 0.902903 | 201 | requestvote_last_log_entry_decode_failure | 190 / 1668 | 96.45% | 94.53% | 11.39% | 20.38% | 38.68% |
| 4 | `PRED BRANCH redisraft/src/log.c:223:5 1` | 0.836801 | 71 | requestvote_last_log_entry_decode_failure | 65 / 1668 | 91.55% | 91.55% | 3.90% | 7.48% | 16.65% |
| 5 | `PRED BRANCH redisraft/deps/raft/src/raft_server.c:188:9 0` | 0.712116 | 23 | restore_membership_reconstruction_failure | 23 / 102 | 100.00% | 100.00% | 22.55% | 36.80% | 59.28% |
| 6 | `PRED BRANCH redisraft/src/log.c:212:5 1` | 0.698670 | 20 | requestvote_last_log_entry_decode_failure | 19 / 1668 | 95.00% | 95.00% | 1.14% | 2.25% | 5.43% |
| 7 | `PRED BRANCH redisraft/src/util.c:398:5 1` | 0.680464 | 17 | requestvote_last_log_entry_decode_failure | 15 / 1668 | 88.24% | 88.24% | 0.90% | 1.78% | 4.32% |
| 8 | `PRED BRANCH redisraft/src/file.c:163:13 1` | 0.577604 | 9 | restore_log_entry_decode_failure | 5 / 713 | 62.50% | 55.56% | 0.70% | 1.39% | 3.36% |
| 9 | `PRED BRANCH redisraft/deps/raft/src/raft_server.c:291:22 0` | 0.459082 | 9 | requestvote_last_log_entry_decode_failure | 9 / 1668 | 100.00% | 100.00% | 0.54% | 1.07% | 2.64% |
| 10 | `PRED BRANCH redisraft/src/log.c:387:5 1` | 0.413686 | 4 | requestvote_last_log_entry_decode_failure | 4 / 1668 | 100.00% | 100.00% | 0.24% | 0.48% | 1.19% |
| 11 | `PRED BRANCH redisraft/src/file.c:95:9 1` | 0.042551 | 33 | appendentries_log_file_write_failure | 19 / 22 | 57.58% | 57.58% | 86.36% | 69.09% | 61.69% |
| 12 | `PRED BRANCH redisraft/src/file.c:225:16 1` | 0.020560 | 4 | requestvote_last_log_entry_decode_failure | 4 / 1668 | 100.00% | 100.00% | 0.24% | 0.48% | 1.19% |
| 13 | `PRED BRANCH redisraft/deps/raft/src/raft_server.c:1038:5 1` | 0.017940 | 2 | redis_process_crash_without_recoverable_backtrace | 1 / 9 | 50.00% | 50.00% | 11.11% | 18.18% | 29.41% |
| 14 | `PRED BRANCH redisraft/deps/raft/src/raft_server.c:1093:9 0` | 0.013971 | 19 | requestvote_last_log_entry_decode_failure | 14 / 1668 | 77.78% | 73.68% | 0.84% | 1.66% | 4.02% |
| 15 | `PRED BRANCH redisraft/src/connection.c:181:5 1` | 0.010214 | 10 | requestvote_last_log_entry_decode_failure | 6 / 1668 | 60.00% | 60.00% | 0.36% | 0.72% | 1.76% |
| 16 | `PRED WHILE redisraft/deps/raft/src/raft_server.c:1586:7 1` | 0.007433 | 4 | requestvote_last_log_entry_decode_failure | 2 / 1668 | 66.67% | 50.00% | 0.12% | 0.24% | 0.60% |
| 17 | `PRED BRANCH redisraft/deps/raft/src/raft_server.c:998:5 0` | 0.006573 | 109 | requestvote_last_log_entry_decode_failure | 90 / 1668 | 84.91% | 82.57% | 5.40% | 10.15% | 21.51% |
| 18 | `PRED BRANCH redisraft/deps/raft/src/raft_server.c:833:5 1` | 0.002944 | 4 | post_restore_empty_log_index_failure | 2 / 297 | 66.67% | 50.00% | 0.67% | 1.33% | 3.24% |
| 19 | `PRED BRANCH redisraft/deps/raft/src/raft_server.c:466:5 1` | 0.000601 | 8 | post_restore_empty_log_index_failure | 5 / 297 | 71.43% | 62.50% | 1.68% | 3.29% | 7.69% |
| 20 | `PRED BRANCH redisraft/deps/raft/src/raft_server.c:692:13 1` | 0.000239 | 2 | appendentries_receive_log_entry_decode_failure | 1 / 10 | 100.00% | 50.00% | 10.00% | 18.18% | 35.71% |
| 21 | `PRED BRANCH redisraft/deps/raft/src/raft_server.c:755:5 1` | 0.000130 | 2 | post_restore_empty_log_index_failure | 1 / 297 | 50.00% | 50.00% | 0.34% | 0.67% | 1.64% |

## Source conditions for all selected PRED sites

Values 1 and 0 mean that the displayed expression evaluated true or false at least once. They do not mean the site was merely visited or unvisited. Sources were hash-checked against the supplied build manifest.

### PRED BRANCH redisraft/src/redisraft.c:1782:5

Condition: `rr->raft`

Source: [saved redisraft/src/redisraft.c](input-audit/build-source/redisraft/src/redisraft.c:1782).

Excerpt begins at line 1774:

```c

    RedisModule_InfoAddSection(ctx, "general");
    RedisModule_InfoAddFieldCString(ctx, "dbid", rr->snapshot_info.dbid);
    RedisModule_InfoAddFieldLongLong(ctx, "node_id", rr->config.id);
    RedisModule_InfoAddFieldCString(ctx, "state", getStateStr(rr));
    RedisModule_InfoAddFieldCString(ctx, "role", rr->raft ? raft_get_state_str(rr->raft) : "(none)");

    char *voting = "-";
    if (RR_PREDICATE(1253, "BRANCH", "redisraft/src/redisraft.c", 1782, 5, (rr->raft))) {
        voting = raft_node_is_voting(raft_get_my_node(rr->raft)) ? "yes" : "no";
    }
    RedisModule_InfoAddFieldCString(ctx, "is_voting", voting);
    RedisModule_InfoAddFieldLongLong(ctx, "voted_for", rr->raft ? raft_get_voted_for(rr->raft) : -1);
    RedisModule_InfoAddFieldLongLong(ctx, "leader_id", rr->raft ? raft_get_leader_id(rr->raft) : -1);
    RedisModule_InfoAddFieldLongLong(ctx, "current_term", rr->raft ? raft_get_current_term(rr->raft) : 0);
    RedisModule_InfoAddFieldLongLong(ctx, "num_nodes", rr->raft ? raft_get_num_nodes(rr->raft) : 0);
    RedisModule_InfoAddFieldLongLong(ctx, "num_voting_nodes", rr->raft ? raft_get_num_voting_nodes(rr->raft) : 0);

    long long now = RedisModule_Milliseconds();
    int num_nodes = rr->raft ? raft_get_num_nodes(rr->raft) : 0;
    for (int i = 0; i < num_nodes; i++) {
        raft_node_t *rn = raft_get_node_from_idx(rr->raft, i);
        Node *n = raft_node_get_udata(rn);
```

### PRED BRANCH redisraft/src/log.c:235:5

Condition: `FileRead(&p->file, e->data, length) != length || FileRead(&p->file, crlf, 2) != 2 || crlf[0] != '\r' || crlf[1] != '\n'`

Source: [saved redisraft/src/log.c](input-audit/build-source/redisraft/src/log.c:235).

Excerpt begins at line 227:

```c
        !multibulkReadLen(&p->file, '$', &length)))) {
        return NULL;
    }

    char crlf[2];
    raft_entry_t *e = raft_entry_new(length);

    /* data */
    if (RR_PREDICATE(750, "BRANCH", "redisraft/src/log.c", 235, 5, (FileRead(&p->file, e->data, length) != length ||
        FileRead(&p->file, crlf, 2) != 2 ||
        crlf[0] != '\r' || crlf[1] != '\n'))) {
        goto error;
    }

    /* crc */
    long crc;
    if (RR_PREDICATE(751, "BRANCH", "redisraft/src/log.c", 243, 5, (!multibulkReadLong(&p->file, &crc)))) {
        goto error;
    }
    if (RR_PREDICATE(752, "BRANCH", "redisraft/src/log.c", 246, 5, (read_crc != NULL))) {
        *read_crc = crc;
    }

```

### PRED BRANCH redisraft/deps/raft/src/raft_server.c:1031:5

Condition: `req->last_log_term < ety_term || (req->last_log_term == ety_term && req->last_log_idx < current_idx)`

Source: [saved redisraft/deps/raft/src/raft_server.c](input-audit/build-source/redisraft/deps/raft/src/raft_server.c:1031).

Excerpt begins at line 1023:

```c
            goto done;
        }
    }

    /* Below we check if log is more up-to-date... */
    raft_index_t current_idx = raft_get_current_idx(me);
    raft_term_t ety_term = raft_get_last_log_term(me);

    if (RR_PREDICATE(135, "BRANCH", "redisraft/deps/raft/src/raft_server.c", 1031, 5, (req->last_log_term < ety_term ||
        (req->last_log_term == ety_term && req->last_log_idx < current_idx)))) {
        goto done;
    }

    resp->vote_granted = 1;

    if (RR_PREDICATE(136, "BRANCH", "redisraft/deps/raft/src/raft_server.c", 1038, 5, (!req->prevote))) {
        /* It shouldn't be possible for a leader or candidate to grant a vote
         * Both states would have voted for themselves */
        assert(!(raft_is_leader(me) || raft_is_candidate(me)));

        e = raft_vote_for_nodeid(me, req->candidate_id);
        if (RR_PREDICATE(137, "BRANCH", "redisraft/deps/raft/src/raft_server.c", 1044, 9, (e != 0))) {
            resp->vote_granted = 0;
```

### PRED BRANCH redisraft/deps/raft/src/raft_server.c:653:9

Condition: `e != 0`

Source: [saved redisraft/deps/raft/src/raft_server.c](input-audit/build-source/redisraft/deps/raft/src/raft_server.c:653).

Excerpt begins at line 645:

```c
    if (RR_PREDICATE(85, "BRANCH", "redisraft/deps/raft/src/raft_server.c", 645, 5, (raft_is_single_node_voting_cluster(me) && !raft_is_leader(me)))) {
        // need to update term on new leadership
        int e = raft_set_current_term(me, me->current_term + 1);
        if (RR_PREDICATE(86, "BRANCH", "redisraft/deps/raft/src/raft_server.c", 648, 9, (e != 0))) {
            return e;
        }

        e = raft_become_leader(me);
        if (RR_PREDICATE(87, "BRANCH", "redisraft/deps/raft/src/raft_server.c", 653, 9, (e != 0))) {
            return e;
        }
    }

    /* needs to be outside state check, as can become a followr and still timeout */
    if (RR_PREDICATE(88, "BRANCH", "redisraft/deps/raft/src/raft_server.c", 659, 5, (me->node_transferring_leader_to != RAFT_NODE_ID_NONE))) {
        me->transfer_leader_time -= msec_since_last_period;
        if (RR_PREDICATE(89, "BRANCH", "redisraft/deps/raft/src/raft_server.c", 661, 9, (me->transfer_leader_time < 0))) {
            raft_reset_transfer_leader(me, 1);
        }
    }

    if (RR_PREDICATE(90, "BRANCH", "redisraft/deps/raft/src/raft_server.c", 666, 5, (me->state == RAFT_STATE_LEADER)))
    {
```

### PRED WHILE redisraft/src/test_network_wrapper.c:407:5

Condition: `n_wrapper->signal == 0`

Source: [saved redisraft/src/test_network_wrapper.c](input-audit/build-source/redisraft/src/test_network_wrapper.c:407).

Excerpt begins at line 399:

```c
    return 0;
}

void* poll_redis_test_messages(void *arg) {
    LOG_NOTICE("Test network starting message polling thread");

    TestNetworkWrapper *n_wrapper = (TestNetworkWrapper*) arg;
    redis_test_client *n_client = n_wrapper->client;
    while(RR_PREDICATE(1457, "WHILE", "redisraft/src/test_network_wrapper.c", 407, 5, (n_wrapper->signal == 0))) {
        if (RR_PREDICATE(1458, "BRANCH", "redisraft/src/test_network_wrapper.c", 408, 9, (redis_test_have_message(n_client)))) {
            redis_test_message *message = redis_test_receive_message(n_client);
            if(RR_PREDICATE(1459, "BRANCH", "redisraft/src/test_network_wrapper.c", 410, 13, (message != NULL))) {
                handleTestNetworkMessage(n_wrapper, message, n_wrapper->user_data);
                // TODO need to free allocated memory
            }
        }
        usleep(1);
    }
    return NULL;
}

int TestNetworkRunClient(RedisRaftCtx* rr) {
    // Start the server and run a thread to read messages
```

### PRED BRANCH redisraft/src/util.c:393:5

Condition: `!multibulkReadLen(fp, '$', &len) || len > (int) size`

Source: [saved redisraft/src/util.c](input-audit/build-source/redisraft/src/util.c:393).

Excerpt begins at line 385:

```c
    return true;
}

bool multibulkReadStr(File *fp, char *buf, size_t size)
{
    int len;
    char crlf[2];

    if (RR_PREDICATE(1502, "BRANCH", "redisraft/src/util.c", 393, 5, (!multibulkReadLen(fp, '$', &len) ||
        len > (int) size))) {
        return false;
    }

    if (RR_PREDICATE(1503, "BRANCH", "redisraft/src/util.c", 398, 5, (FileRead(fp, buf, len) != len ||
        FileRead(fp, crlf, 2) != 2 ||
        crlf[0] != '\r' || crlf[1] != '\n'))) {
        return false;
    }

    buf[size - 1] = '\0';
    return true;
}

```

### PRED BRANCH redisraft/src/util.c:398:5

Condition: `FileRead(fp, buf, len) != len || FileRead(fp, crlf, 2) != 2 || crlf[0] != '\r' || crlf[1] != '\n'`

Source: [saved redisraft/src/util.c](input-audit/build-source/redisraft/src/util.c:398).

Excerpt begins at line 390:

```c
    int len;
    char crlf[2];

    if (RR_PREDICATE(1502, "BRANCH", "redisraft/src/util.c", 393, 5, (!multibulkReadLen(fp, '$', &len) ||
        len > (int) size))) {
        return false;
    }

    if (RR_PREDICATE(1503, "BRANCH", "redisraft/src/util.c", 398, 5, (FileRead(fp, buf, len) != len ||
        FileRead(fp, crlf, 2) != 2 ||
        crlf[0] != '\r' || crlf[1] != '\n'))) {
        return false;
    }

    buf[size - 1] = '\0';
    return true;
}

int multibulkWriteLen(void *buf, size_t cap, char prefix, int len)
{
    return safesnprintf(buf, cap, "%c%d\r\n", prefix, len);
}

```

### PRED BRANCH redisraft/src/log.c:212:5

Condition: `num_elements != ENTRY_ELEM_COUNT || strncmp(ENTRY_STR, str, strlen(ENTRY_STR)) != 0`

Source: [saved redisraft/src/log.c](input-audit/build-source/redisraft/src/log.c:212).

Excerpt begins at line 204:

```c
    char str[64] = {0};
    int num_elements;

    if (RR_PREDICATE(747, "BRANCH", "redisraft/src/log.c", 207, 5, (!multibulkReadLen(&p->file, '*', &num_elements) ||
        !multibulkReadStr(&p->file, str, sizeof(str))))) {
        return NULL;
    }

    if (RR_PREDICATE(748, "BRANCH", "redisraft/src/log.c", 212, 5, (num_elements != ENTRY_ELEM_COUNT ||
        strncmp(ENTRY_STR, str, strlen(ENTRY_STR)) != 0))) {
        return NULL;
    }

    raft_term_t term;
    raft_entry_id_t id;
    raft_session_t session_id;
    int type, length;

    /* header */
    if (RR_PREDICATE(749, "BRANCH", "redisraft/src/log.c", 223, 5, (!multibulkReadLong(&p->file, &term) ||
        !multibulkReadInt(&p->file, &id) ||
        !multibulkReadUInt64(&p->file, &session_id) ||
        !multibulkReadInt(&p->file, &type) ||
```

### PRED BRANCH redisraft/deps/raft/src/raft_server.c:188:9

Condition: `!raft_node_is_voting(node) && voting`

Source: [saved redisraft/deps/raft/src/raft_server.c](input-audit/build-source/redisraft/deps/raft/src/raft_server.c:188).

Excerpt begins at line 180:

```c
    if (RR_PREDICATE(39, "BRANCH", "redisraft/deps/raft/src/raft_server.c", 180, 5, (id == RAFT_NODE_ID_NONE)))
        return NULL;

    /* set to voting if node already exists */
    raft_node_t* node = raft_get_node(me, id);
    if (RR_PREDICATE(40, "BRANCH", "redisraft/deps/raft/src/raft_server.c", 185, 5, (node)))
    {
        /* node can be promoted only from a non voting state into a voting one */
        if (RR_PREDICATE(41, "BRANCH", "redisraft/deps/raft/src/raft_server.c", 188, 9, (!raft_node_is_voting(node) && voting)))
        {
            raft_node_set_voting(node, 1);
            return node;
        }
        else
            /* we shouldn't add a node with the same voting mode twice */
            return NULL;
    }

    node = raft_node_new(udata, id, voting);
    if (RR_PREDICATE(42, "BRANCH", "redisraft/deps/raft/src/raft_server.c", 199, 5, (!node)))
        return NULL;

    void* p = raft_realloc(me->nodes, sizeof(void*) * (me->num_nodes + 1));
```

### PRED BRANCH redisraft/src/log.c:223:5

Condition: `!multibulkReadLong(&p->file, &term) || !multibulkReadInt(&p->file, &id) || !multibulkReadUInt64(&p->file, &session_id) || !multibulkReadInt(&p->file, &type) || !multibulkReadLen(&p->file, '$', &length)`

Source: [saved redisraft/src/log.c](input-audit/build-source/redisraft/src/log.c:223).

Excerpt begins at line 215:

```c
    }

    raft_term_t term;
    raft_entry_id_t id;
    raft_session_t session_id;
    int type, length;

    /* header */
    if (RR_PREDICATE(749, "BRANCH", "redisraft/src/log.c", 223, 5, (!multibulkReadLong(&p->file, &term) ||
        !multibulkReadInt(&p->file, &id) ||
        !multibulkReadUInt64(&p->file, &session_id) ||
        !multibulkReadInt(&p->file, &type) ||
        !multibulkReadLen(&p->file, '$', &length)))) {
        return NULL;
    }

    char crlf[2];
    raft_entry_t *e = raft_entry_new(length);

    /* data */
    if (RR_PREDICATE(750, "BRANCH", "redisraft/src/log.c", 235, 5, (FileRead(&p->file, e->data, length) != length ||
        FileRead(&p->file, crlf, 2) != 2 ||
        crlf[0] != '\r' || crlf[1] != '\n'))) {
```

### PRED BRANCH redisraft/deps/raft/src/raft_server.c:291:22

Condition: `!node`

Source: [saved redisraft/deps/raft/src/raft_server.c](input-audit/build-source/redisraft/deps/raft/src/raft_server.c:291).

Excerpt begins at line 283:

```c
        case RAFT_LOGTYPE_ADD_NONVOTING_NODE:
            if (RR_PREDICATE(51, "BRANCH", "redisraft/deps/raft/src/raft_server.c", 284, 13, (!is_self)))
            {
                assert(!node || !raft_node_is_voting(node));
                if (RR_PREDICATE(52, "BRANCH", "redisraft/deps/raft/src/raft_server.c", 287, 17, (node && !raft_node_is_active(node))))
                {
                    raft_node_set_active(node, 1);
                }
                else if (RR_PREDICATE(53, "BRANCH", "redisraft/deps/raft/src/raft_server.c", 291, 22, (!node)))
                {
                    node = raft_add_node_internal(me, ety, NULL, node_id, is_self, 0);
                    assert(node);
                    assert(!raft_node_is_voting(node));
                }
             }
            break;

        case RAFT_LOGTYPE_REMOVE_NODE:
            if (RR_PREDICATE(54, "BRANCH", "redisraft/deps/raft/src/raft_server.c", 301, 13, (node))) {
                raft_node_set_active(node, 0);
            }
            break;

```

### PRED BRANCH redisraft/src/file.c:163:13

Condition: `len > remaining`

Source: [saved redisraft/src/file.c](input-audit/build-source/redisraft/src/file.c:163).

Excerpt begins at line 155:

```c
    }

    while (true) {
        ssize_t count = file->rend - file->rpos;
        if (RR_PREDICATE(700, "BRANCH", "redisraft/src/file.c", 159, 9, (count != 0))) {
            /* Exhaust the buffer first */
            char *pos = memchr(file->rpos, '\n', count);
            size_t len = pos ? pos - file->rpos + 1 : count;
            if (RR_PREDICATE(701, "BRANCH", "redisraft/src/file.c", 163, 13, (len > remaining))) {
                return -1;
            }

            memcpy(dest, file->rpos, len);
            file->rpos += len;
            file->roffset += len;
            dest += len;
            remaining -= len;

            if (RR_PREDICATE(702, "BRANCH", "redisraft/src/file.c", 173, 13, (pos))) {
                return (ssize_t) (cap - remaining);
            }
        }

```

### PRED BRANCH redisraft/src/log.c:387:5

Condition: `*calc_crc != read_crc`

Source: [saved redisraft/src/log.c](input-audit/build-source/redisraft/src/log.c:387).

Excerpt begins at line 379:

```c
    unsigned char buf[1024];

    /* generate the entry as it should be on disk, and calculate crc */
    off = generateEntryHeader(e, buf, sizeof(buf));
    *calc_crc = sc_crc32(current_crc, buf, off);
    *calc_crc = sc_crc32(*calc_crc, (unsigned char *) e->data, e->data_len);
    *calc_crc = sc_crc32(*calc_crc, (unsigned char *) "\r\n", 2);

    if (RR_PREDICATE(763, "BRANCH", "redisraft/src/log.c", 387, 5, (*calc_crc != read_crc))) {
        return true;
    }

    return false;
}

static int pageLoadEntries(LogPage *p)
{
    long calc_crc = 0, read_crc = 0;

    p->num_entries = 0;

    if (RR_PREDICATE(764, "BRANCH", "redisraft/src/log.c", 400, 5, (pageReadHeader(p, &read_crc) != RR_OK))) {
        return RR_ERROR;
```

### PRED BRANCH redisraft/src/file.c:225:16

Condition: `rd == 0`

Source: [saved redisraft/src/file.c](input-audit/build-source/redisraft/src/file.c:225).

Excerpt begins at line 217:

```c
        struct iovec iov[2] = {
            {.iov_base = dest,      .iov_len = remaining        },
            {.iov_base = file->buf, .iov_len = sizeof(file->buf)},
        };

        ssize_t rd = readv(file->fd, iov, 2);
        if (RR_PREDICATE(707, "BRANCH", "redisraft/src/file.c", 223, 9, (rd < 0))) {
            return -1;
        } else if (RR_PREDICATE(708, "BRANCH", "redisraft/src/file.c", 225, 16, (rd == 0))) {
            return (ssize_t) (cap - remaining);
        }

        if (RR_PREDICATE(709, "BRANCH", "redisraft/src/file.c", 229, 9, (rd >= (ssize_t) iov[0].iov_len))) {
            file->roffset += iov[0].iov_len;
            file->rpos = file->buf;
            file->rend = file->buf + (rd - iov[0].iov_len);

            return (ssize_t) cap;
        }

        remaining -= rd;
        dest += count;
        file->roffset += rd;
```

### PRED BRANCH redisraft/deps/raft/src/raft_server.c:534:5

Condition: `raft_node_is_voting(me->node)`

Source: [saved redisraft/deps/raft/src/raft_server.c](input-audit/build-source/redisraft/deps/raft/src/raft_server.c:534).

Excerpt begins at line 526:

```c
    if (RR_PREDICATE(75, "BRANCH", "redisraft/deps/raft/src/raft_server.c", 526, 5, (e != 0))) {
        return e;
    }

    for (int i = 0; i < me->num_nodes; i++) {
        raft_node_set_voted_for_me(me->nodes[i], 0);
    }

    if (RR_PREDICATE(76, "BRANCH", "redisraft/deps/raft/src/raft_server.c", 534, 5, (raft_node_is_voting(me->node)))) {
        e = raft_vote(me, me->node);
        if (RR_PREDICATE(77, "BRANCH", "redisraft/deps/raft/src/raft_server.c", 536, 9, (e != 0))) {
            return e;
        }
    }

    me->leader_id = RAFT_NODE_ID_NONE;
    raft_set_state(me, RAFT_STATE_CANDIDATE);

    for (int i = 0; i < me->num_nodes; i++) {
        raft_node_t *node = me->nodes[i];

        if (RR_PREDICATE(78, "BRANCH", "redisraft/deps/raft/src/raft_server.c", 547, 9, (me->node != node && raft_node_is_voting(node)))) {
            raft_send_requestvote(me, node);
```

### PRED BRANCH redisraft/src/file.c:95:9

Condition: `wr < 0`

Source: [saved redisraft/src/file.c](input-audit/build-source/redisraft/src/file.c:95).

Excerpt begins at line 87:

```c

    while (true) {
        size_t count = file->wpos - wbegin;
        if (RR_PREDICATE(694, "BRANCH", "redisraft/src/file.c", 90, 9, (count == 0))) {
            break;
        }

        ssize_t wr = write(file->fd, wbegin, count);
        if (RR_PREDICATE(695, "BRANCH", "redisraft/src/file.c", 95, 9, (wr < 0))) {
            /* Adjust userspace buffer if there was a partial write. */
            memmove(file->buf, wbegin, count);
            file->wpos = file->buf + count;
            file->rpos = file->rend = NULL;
            LOG_WARNING("error, fd: %d, write(): %s", file->fd, strerror(errno));
            return RR_ERROR;
        }

        wbegin += wr;
    }

    /* Clear read and write buffers */
    file->wpos = file->buf;
    file->rpos = file->rend = NULL;
```

### PRED BRANCH redisraft/deps/raft/src/raft_server.c:998:5

Condition: `req->prevote && me->leader_id != RAFT_NODE_ID_NONE && me->leader_id != req->candidate_id && me->timeout_elapsed < me->election_timeout`

Source: [saved redisraft/deps/raft/src/raft_server.c](input-audit/build-source/redisraft/deps/raft/src/raft_server.c:998).

Excerpt begins at line 990:

```c
             req->prevote, req->term, req->candidate_id, req->last_log_idx,
             req->last_log_term);

    resp->prevote = req->prevote;
    resp->request_term = req->term;
    resp->vote_granted = 0;

    /* Reject request if we have a leader, during prevote */
    if (RR_PREDICATE(129, "BRANCH", "redisraft/deps/raft/src/raft_server.c", 998, 5, (req->prevote &&
        me->leader_id != RAFT_NODE_ID_NONE &&
        me->leader_id != req->candidate_id &&
        me->timeout_elapsed < me->election_timeout))) {
        goto done;
    }

    /* Update the term only if this is not a prevote request */
    if (RR_PREDICATE(130, "BRANCH", "redisraft/deps/raft/src/raft_server.c", 1006, 5, (!req->prevote && me->current_term < req->term))) {
        e = raft_set_current_term(me, req->term);
        if (RR_PREDICATE(131, "BRANCH", "redisraft/deps/raft/src/raft_server.c", 1008, 9, (e != 0))) {
            goto done;
        }

        raft_become_follower(me);
```

### PRED BRANCH redisraft/deps/raft/src/raft_server.c:833:5

Condition: `req->term < me->current_term`

Source: [saved redisraft/deps/raft/src/raft_server.c](input-audit/build-source/redisraft/deps/raft/src/raft_server.c:833).

Excerpt begins at line 825:

```c
             "lead:%d, id:%ld, t:%ld, pli:%ld, plt:%ld, lc:%ld ent:%ld",
             raft_get_nodeid(me), raft_node_get_id(node),
             req->leader_id, req->msg_id, req->term, req->prev_log_idx,
             req->prev_log_term, req->leader_commit, req->n_entries);

    resp->msg_id = req->msg_id;
    resp->success = 0;

    if (RR_PREDICATE(110, "BRANCH", "redisraft/deps/raft/src/raft_server.c", 833, 5, (req->term < me->current_term))) {
        /* 1. Reply false if term < currentTerm (§5.1) */
        raft_log(me, "AE term:%ld is less than current term:%ld",
                 req->term, me->current_term);
        goto out;
    }

    if (RR_PREDICATE(111, "BRANCH", "redisraft/deps/raft/src/raft_server.c", 840, 5, (req->term > me->current_term))) {
        e = raft_set_current_term(me, req->term);
        if (RR_PREDICATE(112, "BRANCH", "redisraft/deps/raft/src/raft_server.c", 842, 9, (e != 0))) {
            goto out;
        }
    }

    /* update current leader because ae->term is up to date */
```

### PRED BRANCH redisraft/deps/raft/src/raft_server.c:466:5

Condition: `raft_is_single_node_voting_cluster(me)`

Source: [saved redisraft/deps/raft/src/raft_server.c](input-audit/build-source/redisraft/deps/raft/src/raft_server.c:466).

Excerpt begins at line 458:

```c
    }

    raft_index_t current_idx = raft_get_current_idx(me);

    raft_node_set_match_idx(me->node, current_idx);
    me->next_sync_index = current_idx + 1;

    /* Commit noop immediately if this is a single node cluster. */
    if (RR_PREDICATE(70, "BRANCH", "redisraft/deps/raft/src/raft_server.c", 466, 5, (raft_is_single_node_voting_cluster(me)))) {
        raft_set_commit_idx(me, current_idx);
    }

    raft_set_state(me, RAFT_STATE_LEADER);
    raft_update_quorum_meta(me, me->msg_id);
    raft_clear_incoming_snapshot(me, 0);
    raft_reset_transfer_leader(me, 0);
    me->timeout_elapsed = 0;

    for (int i = 0; i < me->num_nodes; i++) {
        raft_node_t *node = me->nodes[i];

        if (RR_PREDICATE(71, "BRANCH", "redisraft/deps/raft/src/raft_server.c", 479, 9, (me->node == node))) {
            continue;
```

### PRED BRANCH redisraft/deps/raft/src/raft_server.c:755:5

Condition: `resp->success == 0`

Source: [saved redisraft/deps/raft/src/raft_server.c](input-audit/build-source/redisraft/deps/raft/src/raft_server.c:755).

Excerpt begins at line 747:

```c
        if (RR_PREDICATE(100, "BRANCH", "redisraft/deps/raft/src/raft_server.c", 747, 9, (e != 0))) {
            return e;
        }

        raft_become_follower(me);
        return 0;
    }

    if (RR_PREDICATE(101, "BRANCH", "redisraft/deps/raft/src/raft_server.c", 755, 5, (resp->success == 0))) {
        /* Stale response -- ignore */
        if (RR_PREDICATE(102, "BRANCH", "redisraft/deps/raft/src/raft_server.c", 757, 9, (resp->current_idx < raft_node_get_match_idx(node)))) {
            return 0;
        }

        raft_index_t current_idx = raft_get_current_idx(me);
        raft_index_t next = min(resp->current_idx + 1, current_idx);
        assert(0 < next);

        raft_node_set_next_idx(node, next);

        /* retry */
        raft_send_appendentries(me, node);
        return 0;
```

### PRED BRANCH redisraft/deps/raft/src/raft_node.c:106:5

Condition: `node->max_seen_msgid < msg_id`

Source: [saved redisraft/deps/raft/src/raft_node.c](input-audit/build-source/redisraft/deps/raft/src/raft_node.c:106).

Excerpt begins at line 98:

```c

raft_msg_id_t raft_node_get_next_msgid(raft_node_t *node)
{
    return node->next_msgid;
}

void raft_node_update_max_seen_msg_id(raft_node_t *node, raft_msg_id_t msg_id)
{
    if (RR_PREDICATE(27, "BRANCH", "redisraft/deps/raft/src/raft_node.c", 106, 5, (node->max_seen_msgid < msg_id))) {
        node->max_seen_msgid = msg_id;
    }
}

raft_msg_id_t raft_node_get_max_seen_msg_id(raft_node_t *node)
{
    return node->max_seen_msgid;
}

void* raft_node_get_udata(raft_node_t *node)
{
    return node->udata;
}

```

### PRED BRANCH redisraft/deps/raft/src/raft_server.c:1093:9

Condition: `!raft_is_precandidate(me) || resp->request_term != me->current_term + 1`

Source: [saved redisraft/deps/raft/src/raft_server.c](input-audit/build-source/redisraft/deps/raft/src/raft_server.c:1093).

Excerpt begins at line 1085:

```c
        }

        raft_become_follower(me);
        return 0;
    }

    if (RR_PREDICATE(141, "BRANCH", "redisraft/deps/raft/src/raft_server.c", 1091, 5, (resp->prevote))) {
        /* Validate prevote is not stale */
        if (RR_PREDICATE(142, "BRANCH", "redisraft/deps/raft/src/raft_server.c", 1093, 9, (!raft_is_precandidate(me) ||
            resp->request_term != me->current_term + 1))) {
            return 0;
        }
    } else {
        /* Validate reqvote is not stale */
        if (RR_PREDICATE(143, "BRANCH", "redisraft/deps/raft/src/raft_server.c", 1099, 9, (!raft_is_candidate(me) || resp->request_term != me->current_term))) {
            return 0;
        }
    }

    if (RR_PREDICATE(144, "BRANCH", "redisraft/deps/raft/src/raft_server.c", 1104, 5, (resp->vote_granted))) {
        if (RR_PREDICATE(145, "BRANCH", "redisraft/deps/raft/src/raft_server.c", 1105, 9, (node))) {
            raft_node_set_voted_for_me(node, 1);
        }
```

### PRED BRANCH redisraft/deps/raft/src/raft_server.c:692:13

Condition: `me->last_acked_msg_id == quorum_id`

Source: [saved redisraft/deps/raft/src/raft_server.c](input-audit/build-source/redisraft/deps/raft/src/raft_server.c:692).

Excerpt begins at line 684:

```c
             * responses for append entry requests from the cluster, so we
             * conclude that cluster is operational and quorum exists. In that
             * case, we save the current quorum msg id and update the
             * quorum_timeout timer. Otherwise, it means quorum does not exist.
             * We should step down and become a follower.
             */
            raft_msg_id_t quorum_id = quorum_msg_id(me);

            if (RR_PREDICATE(93, "BRANCH", "redisraft/deps/raft/src/raft_server.c", 692, 13, (me->last_acked_msg_id == quorum_id)))
            {
                raft_log(me, "quorum does not exist, stepping down");
                raft_become_follower(me);
            }

            raft_update_quorum_meta(me, quorum_id);
	    }
    }
    else if (RR_PREDICATE(94, "BRANCH", "redisraft/deps/raft/src/raft_server.c", 701, 10, (me->election_timeout_rand <= me->timeout_elapsed)))
    {
        int e = raft_election_start(me, 0);
        if (RR_PREDICATE(95, "BRANCH", "redisraft/deps/raft/src/raft_server.c", 704, 9, (0 != e)))
            return e;
    }
```

### PRED BRANCH redisraft/deps/raft/src/raft_server.c:1038:5

Condition: `!req->prevote`

Source: [saved redisraft/deps/raft/src/raft_server.c](input-audit/build-source/redisraft/deps/raft/src/raft_server.c:1038).

Excerpt begins at line 1030:

```c

    if (RR_PREDICATE(135, "BRANCH", "redisraft/deps/raft/src/raft_server.c", 1031, 5, (req->last_log_term < ety_term ||
        (req->last_log_term == ety_term && req->last_log_idx < current_idx)))) {
        goto done;
    }

    resp->vote_granted = 1;

    if (RR_PREDICATE(136, "BRANCH", "redisraft/deps/raft/src/raft_server.c", 1038, 5, (!req->prevote))) {
        /* It shouldn't be possible for a leader or candidate to grant a vote
         * Both states would have voted for themselves */
        assert(!(raft_is_leader(me) || raft_is_candidate(me)));

        e = raft_vote_for_nodeid(me, req->candidate_id);
        if (RR_PREDICATE(137, "BRANCH", "redisraft/deps/raft/src/raft_server.c", 1044, 9, (e != 0))) {
            resp->vote_granted = 0;
        }

        /* must be in an election. */
        me->leader_id = RAFT_NODE_ID_NONE;
        me->timeout_elapsed = 0;
    }

```

### PRED BRANCH redisraft/src/connection.c:181:5

Condition: `!reply`

Source: [saved redisraft/src/connection.c](input-audit/build-source/redisraft/src/connection.c:181).

Excerpt begins at line 173:

```c
    }
}

static void handleAuth(redisAsyncContext *c, void *r, void *privdata)
{
    Connection *conn = privdata;

    redisReply *reply = r;
    if (RR_PREDICATE(649, "BRANCH", "redisraft/src/connection.c", 181, 5, (!reply))) {
        LOG_WARNING("Redis connection authentication failed: connection died");
        ConnMarkDisconnected(conn);
    } else if (RR_PREDICATE(650, "BRANCH", "redisraft/src/connection.c", 184, 12, (reply->type == REDIS_REPLY_ERROR))) {
        LOG_WARNING("Redis connection authentication failed: %s", reply->str);
        redisAsyncDisconnect(ConnGetRedisCtx(conn));
        ConnMarkDisconnected(conn);
    } else if (RR_PREDICATE(651, "BRANCH", "redisraft/src/connection.c", 188, 12, (reply->type != REDIS_REPLY_STATUS || strcmp("OK", reply->str) != 0))) {
        LOG_WARNING("Redis connection authentication failed: unexpected response");
        redisAsyncDisconnect(ConnGetRedisCtx(conn));
        ConnMarkDisconnected(conn);
    } else {
        connectionSuccess(conn);
        return;
    }
```

### PRED WHILE redisraft/deps/raft/src/raft_server.c:1586:7

Condition: `raft_node_get_next_idx(node) <= raft_get_current_idx(me)`

Source: [saved redisraft/deps/raft/src/raft_server.c](input-audit/build-source/redisraft/deps/raft/src/raft_server.c:1586).

Excerpt begins at line 1578:

```c
        raft_node_set_next_idx(node, next_idx + req.n_entries);
        raft_node_set_next_msgid(node, req.msg_id + 1);
        raft_entry_release_list(req.entries, req.n_entries);

        if (RR_PREDICATE(203, "BRANCH", "redisraft/deps/raft/src/raft_server.c", 1582, 9, (e != 0))) {
            return e;
        }

    } while (RR_PREDICATE(204, "WHILE", "redisraft/deps/raft/src/raft_server.c", 1586, 7, (raft_node_get_next_idx(node) <= raft_get_current_idx(me))));

    return 0;
}

int raft_send_appendentries_all(raft_server_t* me)
{
    int i, e;
    int ret = 0;

    for (i = 0; i < me->num_nodes; i++)
    {
        if (RR_PREDICATE(205, "BRANCH", "redisraft/deps/raft/src/raft_server.c", 1598, 9, (me->node == me->nodes[i])))
            continue;

```
