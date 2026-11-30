"""Evidence-preserving RedisRaft labeller; Python 3.10+, standard library only.

Paper IDs are never inferred from isolation predicates, campaign frequencies,
scenario numbers, or the generic redis_bug flag. See LABEL_METHOD.md for scope.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re
import sys
import tarfile
import zlib

VERSION = "2.3"
NODE = re.compile(r"^logs for node:\s*(\d+)\s*$")
PID = re.compile(r"^(\d+):[A-Z] ")
FRAME = re.compile(r"([^\s(]+)\(([^)]*)\)\[(0x[0-9a-f]+)\]")
FAIL = re.compile(r"REDIS BUG REPORT|ASSERTION FAILED|Assertion .*failed\.|crashed by signal|=== SOFTWARE FAILURE", re.I)
ASSERT = re.compile(r"(?:==> .*?/(src/[^:]+|deps/raft/src/[^:]+):(\d+) '(.+)' is not true|([^ :]+\.c):(\d+): (\w+): Assertion [`'](.+)' failed\.)")
LOG_READ = {"FileRead", "FileGets", "multibulkReadStr", "multibulkReadLen",
            "multibulkReadInt", "multibulkReadLong", "pageGet", "pageReadEntry"}
DIAGNOSTIC = {"handleInfo", "genRedisInfoString", "modulesCollectInfo", "logModulesInfo",
              "memtest_test_linux_anonymous_maps", "bioKillThreads"}
COMMITTED_CONFLICT = re.compile(r"AE prev conflicts with committed entry|AE (?:prev_log_idx|entry index):(\d+) is less than commit idx:(\d+)")

# Stable labels name a failing condition or implementation family, not merely a
# top stack frame.  ``support`` entries point to the exact campaign source tree
# whose hashes are recorded in redisraft/receiver-logging-run-20260908/build/
# source-sha256.json.  Paper IDs remain a separate field.
ROOT_CAUSE_CATALOG = {
    "redisraft_restore_log_entry_decode_failure": {
        "description": "A persisted entry cannot be decoded while raft_restore_log replays the log.",
        "paper_bug_ids": [3],
        "support": ["src/log.c:502-511", "deps/raft/src/raft_server.c:2289-2313"],
    },
    "redisraft_restore_membership_reconstruction_failure": {
        "description": "A membership entry violates raft_handle_append_cfg_change invariants during log restoration.",
        "paper_bug_ids": [3],
        "support": ["deps/raft/src/raft_server.c:263-309", "deps/raft/src/raft_server.c:2289-2313"],
    },
    "redisraft_post_restore_empty_log_index_failure": {
        "description": "The post-restore notice requests the first entry index while the restored log is empty.",
        "paper_bug_ids": [3],
        "support": ["src/raft.c:1522-1530", "deps/raft/src/raft_server.c:1700-1704"],
    },
    "redisraft_peer_connection_state_failure": {
        "description": "Peer polling dereferences or queries an invalid connection state.",
        "paper_bug_ids": [4],
        "support": ["src/raft.c:751-769", "src/connection.c:425-428"],
    },
    "redisraft_missing_membership_node_on_apply": {
        "description": "Applying a membership entry calls raft_node_set_addition_committed for a missing node.",
        "paper_bug_ids": [5],
        "support": ["deps/raft/src/raft_server.c:345-373"],
    },
    "redis_client_query_buffer_poll_failure": {
        "description": "Redis client polling fails while resizing a client query buffer.",
        "paper_bug_ids": [6],
        "support": ["RedisLabs/redisraft issue 649"],
    },
    "redisraft_committed_entry_delete_conflict": {
        "description": "AppendEntries attempts to delete or replace an entry at or below commit_idx.",
        "paper_bug_ids": [2],
        "support": ["deps/raft/src/raft_server.c:375-397", "deps/raft/src/raft_server.c:846-936"],
    },
    "redisraft_appendentries_log_deletion_assertion": {
        "description": "Receiving AppendEntries aborts while raft_delete_entry_from_idx deletes or rolls back existing entries.",
        "paper_bug_ids": [7],
        "support": ["deps/raft/src/raft_server.c:375-407", "deps/raft/src/raft_server.c:846-936", "RedisLabs/redisraft issue 647"],
    },
    "redisraft_appendentries_send_log_entry_decode_failure": {
        "description": "Preparing AppendEntries cannot decode the preceding persisted log entry.",
        "paper_bug_ids": [8],
        "support": ["src/log.c:502-511", "deps/raft/src/raft_server.c:1532-1590"],
    },
    "redisraft_flush_error_assertion": {
        "description": "handleBeforeSleep asserts instead of handling a non-zero raft_flush result.",
        "paper_bug_ids": [8],
        "support": ["src/raft.c:2160-2185", "RedisLabs/redisraft issue 648"],
    },
    "redisraft_requestvote_last_log_entry_decode_failure": {
        "description": "RequestVote comparison cannot decode the local last log entry.",
        "paper_bug_ids": [],
        "support": ["src/log.c:502-511", "deps/raft/src/raft_server_properties.c:225-233", "deps/raft/src/raft_server.c:979-1033"],
    },
    "redisraft_appendentries_receive_log_entry_decode_failure": {
        "description": "AppendEntries receive-side conflict handling cannot decode a local log entry.",
        "paper_bug_ids": [],
        "support": ["src/log.c:502-511", "deps/raft/src/raft_server.c:846-936"],
    },
    "redisraft_apply_log_entry_decode_failure": {
        "description": "The apply/flush path cannot decode the next committed log entry.",
        "paper_bug_ids": [],
        "support": ["src/log.c:502-511", "deps/raft/src/raft_server.c:1212-1241"],
    },
    "redisraft_persisted_log_entry_decode_failure_unknown_caller": {
        "description": "pageGet/pageReadEntry returned no entry, but output interleaving removed the caller frames.",
        "paper_bug_ids": [],
        "support": ["src/log.c:502-511"],
    },
    "redisraft_info_log_entry_decode_failure": {
        "description": "RedisRaft INFO enumeration cannot decode an entry that the in-memory log says exists.",
        "paper_bug_ids": [],
        "support": ["src/redisraft.c:1829-1845", "src/log.c:502-511"],
    },
    "redisraft_appendentries_log_file_write_failure": {
        "description": "AppendEntries crashes in FileWrite while appending a Raft entry; affected logs also report bad file state/write errors.",
        "paper_bug_ids": [],
        "support": ["src/file.c:245-300", "src/log.c:141-190", "deps/raft/src/raft_server.c:846-936"],
    },
    "redisraft_membership_append_missing_node": {
        "description": "A configuration append references a node absent from the membership table.",
        "paper_bug_ids": [],
        "support": ["deps/raft/src/raft_server.c:263-309"],
    },
    "redisraft_membership_append_voting_invariant": {
        "description": "A configuration append attempts to add an already-voting node.",
        "paper_bug_ids": [],
        "support": ["deps/raft/src/raft_server.c:263-309"],
    },
    "redisraft_membership_node_allocation_failure": {
        "description": "A configuration append fails while allocating a new membership node.",
        "paper_bug_ids": [],
        "support": ["deps/raft/src/raft_server.c:272-296"],
    },
    "redisraft_empty_log_first_index_invariant": {
        "description": "raft_get_first_entry_idx is called with current_idx equal to zero outside the confirmed post-restore witness.",
        "paper_bug_ids": [],
        "support": ["deps/raft/src/raft_server.c:1700-1704"],
    },
    "redisraft_entry_cache_contiguity_invariant": {
        "description": "EntryCacheAppend receives an index that is not contiguous with the cache tail.",
        "paper_bug_ids": [],
        "support": ["src/entrycache.c:35-45"],
    },
    "redisraft_membership_reply_type_invariant": {
        "description": "A Redis module call made by the membership path returns a non-integer reply.",
        "paper_bug_ids": [],
        "support": ["src/raft.c:1288-1304"],
    },
    "redisraft_leader_message_follower_transition_failure": {
        "description": "Processing a leader message crashes while becoming follower.",
        "paper_bug_ids": [9],
        "support": ["deps/raft/src/raft_server.c"],
    },
    "redisraft_higher_term_follower_transition_failure": {
        "description": "A higher-term receive path crashes while becoming follower.",
        "paper_bug_ids": [10],
        "support": ["deps/raft/src/raft_server.c"],
    },
    "redisraft_term_persistence_failure": {
        "description": "A receive path crashes while updating/persisting the current term.",
        "paper_bug_ids": [11, 12, 13],
        "support": ["deps/raft/src/raft_server.c"],
    },
    "model_fuzz_http_poll_memory_failure": {
        "description": "The test-network HTTP polling thread fails inside Mongoose allocation or timer dispatch.",
        "paper_bug_ids": [],
        "support": ["deps/test_network/http_server.c:88-140"],
    },
    "model_fuzz_http_handler_lifecycle_failure": {
        "description": "A detached test-network HTTP handler fails during creation, dispatch, or teardown.",
        "paper_bug_ids": [],
        "support": ["deps/test_network/http_server.c:25-140"],
    },
    "model_fuzz_message_id_registry_concurrency_failure": {
        "description": "The unsynchronised test-network message counter/map fails during message-ID allocation.",
        "paper_bug_ids": [],
        "support": ["deps/test_network/client.c:113-130"],
    },
    "model_fuzz_message_queue_mutex_corruption": {
        "description": "The test-network queue/map fails a pthread mutex invariant.",
        "paper_bug_ids": [],
        "support": ["deps/test_network/http_server.c:25-86", "deps/test_network/client.c:1-27"],
    },
    "model_fuzz_appendentries_deserialization_failure": {
        "description": "The test-network AppendEntries deserializer fails while allocating or decoding a request.",
        "paper_bug_ids": [],
        "support": ["src/raft.c handleTestNetworkMessage", "deps/test_network/http_server.c:25-86"],
    },
    "redis_module_info_callback_failure": {
        "description": "A nested Redis crash occurs while collecting the RedisRaft module INFO callback.",
        "paper_bug_ids": [],
        "support": ["Redis crash-report handleInfo/modulesCollectInfo stack"],
    },
    "redis_crash_report_memory_test_failure": {
        "description": "A nested Redis crash occurs in the crash reporter's fast memory test.",
        "paper_bug_ids": [],
        "support": ["Redis crash-report memtest_test_linux_anonymous_maps stack"],
    },
    "redis_crash_report_thread_shutdown_failure": {
        "description": "A nested Redis crash occurs while the crash reporter stops background threads.",
        "paper_bug_ids": [],
        "support": ["Redis crash-report bioKillThreads stack"],
    },
    "process_heap_corruption_detected_by_allocator": {
        "description": "glibc/jemalloc detects corrupted heap metadata without a recoverable owning call chain.",
        "paper_bug_ids": [],
        "support": ["allocator assertion captured in the crash report"],
    },
    "redisraft_native_crash_unresolved_symbol": {
        "description": "RedisRaft crashes at an unsymbolised native offset and no causal named frame is recoverable.",
        "paper_bug_ids": [],
        "support": ["campaign crash stack and source/binary provenance"],
    },
    "redis_process_crash_without_recoverable_backtrace": {
        "description": "The log records a Redis crash/assertion but contains no recoverable causal backtrace.",
        "paper_bug_ids": [],
        "support": ["campaign crash marker without named frames"],
    },
    "model_fuzz_status_failure_without_crash_witness": {
        "description": "ModelFuzz records failure, but no crash/assertion witness is present in the retained log.",
        "paper_bug_ids": [],
        "support": ["scenario status.json"],
    },
}

PAPER_RULE_ROOT_CAUSES = {
    "B2_COMMITTED_ENTRY_CONFLICT": "redisraft_committed_entry_delete_conflict",
    "B3_RESTORE_CONFIGURATION": "redisraft_restore_membership_reconstruction_failure",
    "B3_RESTORE_READ": "redisraft_restore_log_entry_decode_failure",
    "B3_RESTORE_EMPTY_LOG_NOTICE": "redisraft_post_restore_empty_log_index_failure",
    "B4_PEER_POLL": "redisraft_peer_connection_state_failure",
    "B5_APPLY_NODE_ADDITION": "redisraft_missing_membership_node_on_apply",
    "B6_CLIENT_POLL": "redis_client_query_buffer_poll_failure",
    "B7_DELETE_AE_CONFLICT": "redisraft_appendentries_log_deletion_assertion",
    "B8_SEND_AE_LOG_READ": "redisraft_appendentries_send_log_entry_decode_failure",
    "B8_FLUSH_RETURN_ASSERTION": "redisraft_flush_error_assertion",
    "B9_ACCEPT_LEADER_TRANSITION": "redisraft_leader_message_follower_transition_failure",
    "B10_HIGHER_TERM_TRANSITION": "redisraft_higher_term_follower_transition_failure",
    "B11_TERM_UPDATE_CRASH": "redisraft_term_persistence_failure",
    "B12_TERM_UPDATE_CRASH": "redisraft_term_persistence_failure",
    "B13_TERM_UPDATE_CRASH": "redisraft_term_persistence_failure",
}

GENERIC_UNRESOLVED_LABELS = {
    "redisraft_native_crash_unresolved_symbol",
    "redis_process_crash_without_recoverable_backtrace",
    "model_fuzz_status_failure_without_crash_witness",
}


def artifact_rule_class(frames):
    """Original get_bug_class rule order, NOT an authoritative numeric crosswalk.

    Source: raft-rl-test/scripts/analysis/redis_bug_crashes.py:53-91.
    Applied to our parsed windows; the original blank-line parser differs.
    Preserve even its broad substring matching and shadowed duplicate branch.
    """
    text = "".join(f"{f['module']},{f['name']},{f['offset']}\n" for f in frames)
    rules = [
        (",redis_test_" in text or "base64Encode" in text, "ignore"),
        ("raft_restore_log" in text or "callRaftPeriodic" in text, "raft_restore_log"),
        ("raft_node_set_addition_committed" in text, "raft_apply_entry"),
        ("raft_get_entry_from_idx" in text, "raft_get_entry_from_idx"),
        ("handleBeforeSleep" in text or "raft_flush" in text, "handleBeforeSleep"),
        ("raft_node_set_addition_committed" in text, "raft_node_set_addition_committed"),
        ("raft_node_set_snapshot_offset" in text, "raft_node_set_snapshot_offset"),
        (any(s in text for s in ("raft_append_entry", "raftNotifyMembershipEvent", "raft_entry_new")), "raft_append_entry"),
        (any(s in text for s in ("ConnIsConnected", "callHandleNodeStates", "HandleNodeStates")), "ConnIsConnected"),
        ("raft_become_follower" in text and "raft_recv_requestvote_response" in text, "raft_become_follower_requestvote_response"),
        ("raft_become_follower" in text, "raft_become_follower"),
        ("clientsCron" in text, "clientsCron"),
        ("raft_set_current_term" in text and "raft_recv_appendentries" in text, "raft_set_current_term_appendentries"),
        ("raft_set_current_term" in text and "raft_recv_requestvote_response" in text, "raft_set_current_term_requestvote_response"),
        ("raft_set_current_term" in text and "raft_recv_requestvote" in text, "raft_set_current_term_requestvote"),
        ("raft_delete_entry_from_idx" in text, "raft_delete_entry_from_idx"),
        (any(s in text for s in ("redis_test_http_do", "get_message_id", "mg_mgr", "deserializeAEReq")), "ignore"),
        (any(s in text for s in ("libjson-c.so.5", "redis_test_cdeque", "printCrashReport")) or "redisraft.so" not in text, "ignore"),
    ]
    return next((label for match, label in rules if match), "unclassified")


def dump(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=True, separators=(",", ":"))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def named_frames(lines):
    result = []
    for number, line in lines:
        for m in FRAME.finditer(line):
            name = m[2].split("+", 1)[0]
            result.append({"line": number, "name": name,
                           "module": m[1].rsplit("/", 1)[-1], "offset": m[2]})
    return result


def assertions(lines):
    result = []
    for n, line in lines:
        m = ASSERT.search(line)
        if m:
            source, loc, expr = m.group(1, 2, 3) if m[1] else m.group(4, 5, 7)
            result.append({"line": n, "source": source, "source_line": int(loc),
                           "expression": expr, "function": m[6] or ""})
    return result


def stack_windows(lines):
    """Backtrace headers bound windows, NOT blank lines or INFO output.

    A second thread can print its stack through the first thread's INFO output.
    Keep mixed windows marked; never claim that their frames have thread IDs.
    EIP frames preceding a Backtrace are not part of the preceding stack.
    """
    windows = []
    pending = []
    current = None
    in_eip = False
    for n, line in lines:
        if FAIL.search(line) or ASSERT.search(line):
            pending.append((n, line))
        if "------ STACK TRACE" in line or line.strip() == "EIP:":
            in_eip = True
        if line.strip() == "Backtrace:":
            # Consecutive headers without frames are overlapping reports.
            if current is not None and not current["frames"]:
                current["interleaved"] = True
                current["preamble"].extend(pending)
            else:
                current = {"line": n, "frames": [], "preamble": pending[:],
                           "interleaved": False}
                windows.append(current)
            pending = []
            in_eip = False
        elif current is not None and not in_eip:
            current["frames"].extend(named_frames([(n, line)]))
    for window in windows:
        # More than one thread root is definite interleaving. Missing roots do
        # not prove the converse; this is a warning, not a deinterleaving oracle.
        roots = [f for f in window["frames"] if f["name"] in ("clone", "_start")]
        window["interleaved"] |= len(roots) > 1
    return windows


def parse_log(text):
    """Preserve file line numbers; do not pretend stdout/stderr are time ordered.

    A report envelope can contain concurrent stacks. Backtrace windows retain
    frames interrupted by another thread's diagnostic output.
    Unprefixed stderr assertions are node-scoped, never blindly PID-attributed.
    """
    sections = []
    section = None
    orphan = []
    for n, line in enumerate(text.splitlines(), 1):
        match = NODE.match(line)
        if match:
            section = {"node": int(match[1]), "stdout": [], "stderr": []}
            sections.append(section)
            stream = "stdout"
        elif section is not None:
            if "----- Stderr -----" in line:
                stream = "stderr"
            elif "----- Stdout -----" in line:
                stream = "stdout"
            elif not line.startswith("PRED "):
                section[stream].append((n, line))
        else:
            orphan.append((n, line))

    # Normal ModelFuzz logs are node-delimited. Still preserve a malformed or
    # standalone failing log instead of silently turning it into a pass.
    if orphan and FAIL.search("\n".join(line for _, line in orphan)):
        sections.insert(0, {"node": None, "stdout": orphan, "stderr": []})

    reports = []
    for section in sections:
        lines = section["stdout"]
        node_assertions = assertions(section["stderr"])
        node = section["node"]
        pid = None
        life = 0
        context = []
        active = None
        for n, line in lines:
            pm = PID.match(line)
            if pm:
                new_pid = int(pm[1])
                if pid != new_pid:
                    pid = new_pid
                    life += 1
                    active = None
                    context = []
            if "REDIS BUG REPORT START" in line:
                active = {"node": node, "pid": pid, "lifetime": life, "line": n,
                          "lines": [], "context": context[-30:],
                          "node_stderr_assertions": node_assertions}
                reports.append(active)
            elif active is None and FAIL.search(line):
                # Redis may omit START for nested/truncated reports.
                active = {"node": node, "pid": pid, "lifetime": life, "line": n,
                          "lines": [], "context": context[-30:],
                          "node_stderr_assertions": node_assertions}
                reports.append(active)
            if active is not None:
                active["lines"].append((n, line))
                if "REDIS BUG REPORT END" in line:
                    active = None
            elif line.strip():
                context.append((n, line))
        stderr_failure = next(((n, line) for n, line in section["stderr"]
                               if FAIL.search(line)), None)
        if not any(r["node"] == node for r in reports) and stderr_failure:
            reports.append({"node": node, "pid": None, "lifetime": None,
                            "line": stderr_failure[0], "lines": section["stderr"],
                            "context": [], "node_stderr_assertions": node_assertions})

    for r in reports:
        lines = r.pop("lines")
        text = "\n".join(line for _, line in lines)
        boundary = next((i for i, (_, s) in enumerate(lines)
                         if re.match(r"------ (?:REGISTERS|INFO OUTPUT|CLIENT LIST|MODULES INFO|FAST MEMORY)", s)), len(lines))
        r["frames"] = named_frames(lines[:boundary])
        r["later_frames"] = named_frames(lines[boundary:])
        r["stacks"] = stack_windows(lines)
        r["assertions"] = assertions(lines[:boundary])
        r["signals"] = [{"line": n, "signal": int(m[1])} for n, s in lines
                        if (m := re.search(r"crashed by signal: (\d+)", s))]
        r["interleaved"] = sum("------ STACK TRACE" in s for _, s in lines[:boundary]) > 1
        r["end_line"] = lines[-1][0] if lines else r["line"]
        r["complete"] = "REDIS BUG REPORT END" in text
        r["info_terms"] = [{"line": n, "term": int(m[1])} for n, s in lines
                           if (m := re.fullmatch(r"raft_current_term:(\d+)", s))]
        # Store exact relevant raw lines for independent verification.
        r["evidence"] = [(n, s) for n, s in lines if FAIL.search(s) or ASSERT.search(s)
                         or FRAME.search(s) or COMMITTED_CONFLICT.search(s)
                         or s.startswith(("raft_", "process_id:", "redis_git_"))]
    return reports


def classify(r):
    """Return all justified paper labels and a separate evidence category.

    These are operational interpretations of Table 3, not a recovered author
    label file. Incomplete or overlapping call chains remain reviewable.
    """
    frames = {f["name"] for f in r["frames"] if f["name"]}
    a = r["assertions"]
    exprs = {x["expression"] for x in a}
    context = "\n".join(s for _, s in r["context"])
    labels = []

    def add(bug, rule, basis):
        labels.append({"bug_id": bug, "rule": rule, "basis": basis,
                       "attribution": "operational_paper_signature"})

    # Nested stacks retain the interrupted caller below the signal handler.
    # Their presence does not turn a crash inside INFO into another protocol bug.
    if frames & DIAGNOSTIC:
        return [], "diagnostic_callback_crash"
    if any(f.startswith(("redis_test_", "get_message_id", "serialize")) for f in frames) or frames & {"deserializeAEReq", "base64Encode", "mg_mgr_poll"}:
        return [], "instrumentation_path_crash"

    conflict_lines = [(n, s) for n, s in r["context"] + r.get("evidence", [])
                      if (m := COMMITTED_CONFLICT.search(s)) and
                      (m[1] is None or int(m[1]) <= int(m[2]))]
    if conflict_lines and (r["signals"] or a):
        add(2, "B2_COMMITTED_ENTRY_CONFLICT", "Explicit committed-entry conflict followed by failure in this process")

    if "raft_restore_log" in frames:
        if "raft_handle_append_cfg_change" in frames:
            add(3, "B3_RESTORE_CONFIGURATION", "Configuration reconstruction inside raft_restore_log")
        elif frames & LOG_READ or "ety != NULL" in exprs:
            add(3, "B3_RESTORE_READ", "Persisted log read inside raft_restore_log")
    # first_idx is evaluated for the post-restore notice BEFORE that notice is
    # printed (src/raft.c:1525-1530). An empty log makes this accessor assert.
    first_idx_assert = any(x["function"] == "raft_get_first_entry_idx" and
                           x["expression"] == "0 < raft_get_current_idx(me)"
                           for x in r["node_stderr_assertions"] + a)
    # An unrelated libc assertion does not invalidate this node-scoped witness.
    # A competing RedisRaft assertion DOES make PID attribution ambiguous.
    raft_assertions = [x for x in r["node_stderr_assertions"]
                       if "raft" in x["source"] or "raft" in x["function"]]
    single_stderr_expr = len({x["expression"] for x in raft_assertions}) == 1
    loading = "Loading: Redis loading complete" in context and "Raft state after loading log:" not in context
    if (first_idx_assert and single_stderr_expr and "callRaftPeriodic" in frames
            and loading and not (frames & {"raft_recv_requestvote", "raft_send_appendentries"})
            and r["signals"] and r["signals"][0]["signal"] == 6):
        add(3, "B3_RESTORE_EMPTY_LOG_NOTICE", "First-entry accessor aborts in post-restoration notice")
    for bug, needed, rule in [
        (4, {"ConnIsConnected", "HandleNodeStates"}, "B4_PEER_POLL"),
        (5, {"raft_node_set_addition_committed", "raft_handle_apply_cfg_change"}, "B5_APPLY_NODE_ADDITION"),
        (6, {"clientsCron"}, "B6_CLIENT_POLL"),
        (7, {"raft_delete_entry_from_idx", "raft_recv_appendentries"}, "B7_DELETE_AE_CONFLICT"),
    ]:
        if needed <= frames:
            add(bug, rule, " + ".join(sorted(needed)))
    if ("raft_send_appendentries" in frames and (frames & LOG_READ or "ety != NULL" in exprs)
            and not frames & {"raft_restore_log", "raft_recv_requestvote"}):
        add(8, "B8_SEND_AE_LOG_READ", "Corrupt log read while preparing AppendEntries")
    # The report submitted as RedisRaft issue #648 contains only this returned
    # error assertion: the failing send/log-read frames have already unwound.
    # It is therefore a primary operational signature for Table 3 Bug 8, not
    # merely an unattributed caller-side assertion.
    if "handleBeforeSleep" in frames and "e == 0" in exprs:
        add(8, "B8_FLUSH_RETURN_ASSERTION",
            "handleBeforeSleep asserts on the failed raft_flush result (issue #648 signature)")

    # The artifact uses set_current_term + receive caller (lines 81-86).
    # Requiring an exported MetadataWrite symbol was unnecessarily restrictive.
    # Exact names avoid the author's substring overlap with AE responses.
    if "raft_set_current_term" in frames:
        for bug, caller in [(11, "raft_recv_appendentries"), (12, "raft_recv_requestvote"),
                            (13, "raft_recv_requestvote_response")]:
            if caller in frames:
                add(bug, f"B{bug}_TERM_UPDATE_CRASH", f"{caller} -> raft_set_current_term crashes before returning")
    if "raft_become_follower" in frames:
        if "raft_recv_appendentries" in frames:
            add(9, "B9_ACCEPT_LEADER_TRANSITION", "Follower transition within raft_accept_leader")
        elif frames & {"raft_recv_appendentries_response", "raft_recv_requestvote_response", "raft_recv_requestvote"}:
            add(10, "B10_HIGHER_TERM_TRANSITION", "Direct follower-transition call in higher-term receive branch")

    if labels:
        category = "paper_match"
    elif "raft_recv_requestvote" in frames and (frames & LOG_READ or "ety != NULL" in exprs):
        category = "requestvote_log_read"
    elif "handleBeforeSleep" in frames and "e == 0" in exprs:
        category = "flush_return_assertion"
    elif "EntryCacheAppend" in frames:
        category = "entry_cache_append"
    elif "FileWrite" in frames:
        category = "log_file_write"
    elif "raft_handle_append_cfg_change" in frames:
        category = "configuration_append_assertion"
    elif first_idx_assert:
        category = "first_index_assertion_needs_context"
    elif "ety != NULL" in exprs or frames & LOG_READ:
        category = "log_read_needs_caller"
    else:
        category = "unmapped_crash"
    return labels, category


def observable_failure_labels(r):
    """Return every independently observable failure signature in one stack.

    Unlike ``classify``'s primary category, these labels are deliberately
    orthogonal.  They describe evidence present in the report and do not imply
    that the evidence establishes a numbered paper bug or a root cause.
    """
    frames = {f["name"] for f in r["frames"] if f["name"]}
    exprs = {x["expression"] for x in r["assertions"]}
    labels = set()
    observed_log_read = bool(frames & LOG_READ or "raft_get_entry_from_idx" in frames
                             or "ety != NULL" in exprs)

    if frames & DIAGNOSTIC:
        labels.add("diagnostic_callback_crash")
    if (any(f.startswith(("redis_test_", "get_message_id", "serialize")) for f in frames)
            or frames & {"deserializeAEReq", "base64Encode", "mg_mgr_poll"}):
        labels.add("instrumentation_path_crash")
    if "raft_restore_log" in frames and "raft_handle_append_cfg_change" in frames:
        labels.add("restore_configuration")
    if "raft_restore_log" in frames and observed_log_read:
        labels.add("restore_log_read")
    if {"ConnIsConnected", "HandleNodeStates"} <= frames:
        labels.add("peer_connection_poll")
    if {"raft_node_set_addition_committed", "raft_handle_apply_cfg_change"} <= frames:
        labels.add("node_addition_apply")
    if {"clientsCronResizeQueryBuffer", "clientsCron"} <= frames:
        labels.add("client_connection_poll")
    if {"raft_delete_entry_from_idx", "raft_recv_appendentries"} <= frames:
        labels.add("appendentries_log_delete")
    if "raft_send_appendentries" in frames and observed_log_read:
        labels.add("appendentries_log_read")
    if "raft_recv_requestvote" in frames and observed_log_read:
        labels.add("requestvote_log_read")
    if "handleBeforeSleep" in frames and "e == 0" in exprs:
        labels.add("flush_return_assertion")
    if "EntryCacheAppend" in frames:
        labels.add("entry_cache_append")
    if "FileWrite" in frames:
        labels.add("log_file_write")
    if "raft_handle_append_cfg_change" in frames:
        labels.add("configuration_append_assertion")
    if any(x["function"] == "raft_get_first_entry_idx" and
           x["expression"] == "0 < raft_get_current_idx(me)" for x in r["assertions"]):
        labels.add("first_index_assertion_needs_context")
    return sorted(labels)


def root_cause_findings(r, window):
    """Infer implementation conditions from the complete retained stack window.

    A finding is causal only to the granularity supported by the witness.  In
    particular, an INFO or allocator frame is recorded as a secondary failure,
    and a truncated stack keeps its missing-caller status explicit.
    """
    frames = {f["name"] for f in window["frames"] if f["name"]}
    expressions = {x["expression"] for x in r["assertions"]}
    result = {}

    def add(label, confidence, basis, role="primary"):
        if label not in ROOT_CAUSE_CATALOG:
            raise AssertionError(f"Unknown root-cause label: {label}")
        finding = {"label": label, "confidence": confidence, "role": role,
                   "basis": basis, "stack_line": window["line"]}
        previous = result.get(label)
        rank = {"unresolved": 0, "supported": 1, "confirmed": 2}
        if previous is None or rank[confidence] > rank[previous["confidence"]]:
            result[label] = finding

    for finding in window.get("findings", []):
        label = PAPER_RULE_ROOT_CAUSES[finding["rule"]]
        add(label, "confirmed", finding["basis"])

    entry_decode_assertion = "ety != NULL" in expressions
    observed_read = entry_decode_assertion or bool(frames & LOG_READ) or "raft_get_entry_from_idx" in frames
    if observed_read:
        if "raft_restore_log" in frames or "LogLoadEntries" in frames:
            add("redisraft_restore_log_entry_decode_failure", "confirmed" if entry_decode_assertion else "supported",
                "persisted entry read failure in the restoration call chain")
        if "raft_send_appendentries" in frames:
            add("redisraft_appendentries_send_log_entry_decode_failure", "confirmed" if entry_decode_assertion else "supported",
                "persisted entry read failure in raft_send_appendentries")
        if "raft_recv_requestvote" in frames:
            add("redisraft_requestvote_last_log_entry_decode_failure", "confirmed" if entry_decode_assertion else "supported",
                "raft_recv_requestvote reads the local last entry through raft_get_last_log_term")
        if "raft_recv_appendentries" in frames and "raft_apply_entry" not in frames:
            add("redisraft_appendentries_receive_log_entry_decode_failure", "confirmed" if entry_decode_assertion else "supported",
                "persisted entry read failure in AppendEntries conflict handling")
        if "raft_apply_entry" in frames:
            add("redisraft_apply_log_entry_decode_failure", "confirmed" if entry_decode_assertion else "supported",
                "persisted entry read failure while applying the next committed entry")
        if frames & {"handleInfo", "modulesCollectInfo", "genRedisInfoString", "logModulesInfo"}:
            add("redisraft_info_log_entry_decode_failure", "confirmed" if entry_decode_assertion else "supported",
                "RedisRaft INFO iterates LogGet and reaches the persisted-entry read failure", "secondary")
        causal_callers = {"raft_restore_log", "LogLoadEntries", "raft_send_appendentries",
                          "raft_recv_requestvote", "raft_recv_appendentries", "raft_apply_entry",
                          "handleInfo", "modulesCollectInfo", "genRedisInfoString", "logModulesInfo"}
        if entry_decode_assertion and not frames & causal_callers:
            add("redisraft_persisted_log_entry_decode_failure_unknown_caller", "unresolved",
                "src/log.c:509 identifies the failed decoder, but the caller frames are absent")

    if "FileWrite" in frames and "raft_recv_appendentries" in frames:
        add("redisraft_appendentries_log_file_write_failure", "supported",
            "FileWrite -> LogAppend -> raft_append_entry -> raft_recv_appendentries")
    if "EntryCacheAppend" in frames and "cache->start_idx + cache->len == idx" in expressions:
        add("redisraft_entry_cache_contiguity_invariant", "confirmed",
            "entrycache.c assertion records a non-contiguous append index")
    if "raft_handle_append_cfg_change" in frames and frames & {"raft_node_new", "raft_add_node_internal"}:
        add("redisraft_membership_node_allocation_failure", "supported",
            "configuration append fails inside raft_node_new/raft_add_node_internal")
    if "RedisModule_CallReplyType(r) == REDISMODULE_REPLY_INTEGER" in expressions:
        add("redisraft_membership_reply_type_invariant", "confirmed",
            "src/raft.c:1303 assertion records a non-integer RedisModule call reply")
    if "handleBeforeSleep" in frames and "e == 0" in expressions:
        add("redisraft_flush_error_assertion", "confirmed",
            "src/raft.c:2184 asserts on a non-zero raft_flush return")

    if "invalidFunctionWasCalled" in frames:
        add("model_fuzz_http_handler_lifecycle_failure", "supported",
            "Mongoose dispatch reached invalidFunctionWasCalled in the test-network HTTP thread")
    elif "pthread_create" in frames and "start_handler_thread" in frames:
        add("model_fuzz_http_handler_lifecycle_failure", "supported",
            "the detached test-network handler failed during pthread_create")
    elif frames & {"mg_timer_poll", "mg_mgr_poll"} and "redis_test_http_listen" in frames:
        add("model_fuzz_http_poll_memory_failure", "supported",
            "failure is contained in the test-network Mongoose polling thread")
    if "get_message_id" in frames:
        add("model_fuzz_message_id_registry_concurrency_failure", "supported",
            "get_message_id accesses the source-marked non-thread-safe message_counter map")
    if frames & {"pthread_mutex_lock", "pthread_mutex_trylock"} and frames & {"redis_test_cdeque_size", "handler_thread"}:
        add("model_fuzz_message_queue_mutex_corruption", "supported",
            "test-network handler queue fails in pthread mutex handling")
    if "deserializeAEReq" in frames:
        add("model_fuzz_appendentries_deserialization_failure", "supported",
            "AppendEntries test-network deserialization fails in its allocation/decoder chain")

    if "memtest_test_linux_anonymous_maps" in frames:
        add("redis_crash_report_memory_test_failure", "supported",
            "Redis crash reporter fails during its fast memory test", "secondary")
    if "bioKillThreads" in frames:
        add("redis_crash_report_thread_shutdown_failure", "supported",
            "Redis crash reporter fails while cancelling background threads", "secondary")
    if frames & {"je_calloc", "malloc_printerr", "malloc_consolidate"} and not result:
        add("process_heap_corruption_detected_by_allocator", "unresolved",
            "allocator detected invalid heap state without an owning allocation witness")

    return sorted(result.values(), key=lambda item: (item["label"], item["role"], item["stack_line"]))


def analyze_report(r):
    """Classify every captured stack; retain uncertainty instead of discarding it."""
    windows = r.get("stacks") or [{"line": r["line"], "frames": r["frames"],
                                  "preamble": [], "interleaved": r["interleaved"]}]
    findings = []
    categories = []
    obligations = []
    for i, window in enumerate(windows):
        view = {**r, "frames": window["frames"],
                "assertions": assertions(window["preamble"]) if window["preamble"] else r["assertions"] if i == 0 else [],
                "evidence": [(n, s) for n, s in r["evidence"] if n <= window["line"]],
                "signals": [s for s in r["signals"] if s["line"] <= window["line"]] if window["frames"] else r["signals"]}
        window["findings"], window["category"] = classify(view)
        window["observed_failure_labels"] = observable_failure_labels(view)
        window["root_cause_findings"] = root_cause_findings(view, window)
        window["artifact_rule_class"] = artifact_rule_class(window["frames"])
        for finding in window["findings"]:
            finding["stack_line"] = window["line"]
        findings.extend(window["findings"])
        categories.append(window["category"])
        if not window["findings"] and window["category"] != "diagnostic_callback_crash":
            obligations.append({"stack_line": window["line"], "category": window["category"]})
        if window["interleaved"]:
            obligations.append({"stack_line": window["line"], "category": "interleaved_stack_requires_review"})
    r["stacks"] = windows
    r["findings"] = findings
    r["root_cause_findings"] = [finding for window in windows
                                for finding in window["root_cause_findings"]]
    r["category"] = "paper_match" if findings else categories[0]
    r["unmatched_evidence"] = obligations
    r["artifact_rule_classes"] = sorted({w["artifact_rule_class"] for w in windows})
    return r


def scenario_failure_labels(reports, status, log_failure_marker=False):
    """Return exhaustive, evidence-level labels for one failing scenario.

    Numeric paper matches and observable failure symptoms are deliberately
    separate. Every recorded failure gets at least one label, but an unresolved
    crash is never forced into one of the thirteen paper IDs.
    """
    labels = {f"paper_bug_{finding['bug_id']}"
              for report in reports for finding in report["findings"]}
    for report in reports:
        for window in report["stacks"]:
            labels.update(window.get("observed_failure_labels", []))
            category = window["category"]
            if category != "paper_match":
                labels.add(category)
        if not report["stacks"] and not report["findings"]:
            labels.add("unmapped_crash")
        if any(item["category"] == "interleaved_stack_requires_review"
               for item in report["unmatched_evidence"]):
            labels.add("interleaved_stack_requires_review")
    if log_failure_marker and not reports:
        labels.add("unparsed_log_failure")
    if status.get("redis_bug") is True and not reports:
        labels.add("status_redis_bug")
    if status.get("success") is False and not reports and not log_failure_marker:
        labels.add("execution_error")
    return sorted(labels)


def scenario_root_cause_findings(reports, status, log_failure_marker=False):
    """Return one strongest finding per label while preserving multiple causes."""
    strongest = {}
    rank = {"unresolved": 0, "supported": 1, "confirmed": 2}
    for report in reports:
        for finding in report.get("root_cause_findings", []):
            old = strongest.get(finding["label"])
            if old is None or rank[finding["confidence"]] > rank[old["confidence"]]:
                strongest[finding["label"]] = finding
    if not strongest and reports:
        expressions = {item["expression"] for report in reports
                       for item in report.get("assertions", []) + report.get("node_stderr_assertions", [])}
        all_frames = [frame for report in reports for window in report.get("stacks", [])
                      for frame in window.get("frames", [])]
        frame_names = {frame["name"] for frame in all_frames if frame["name"]}
        if "ety != NULL" in expressions:
            label = "redisraft_persisted_log_entry_decode_failure_unknown_caller"
            basis = ("src/log.c:509 proves persisted-entry decode failure; interleaving or "
                     "truncation removed the caller needed to distinguish restore, vote, append, or apply")
        elif any(item.get("function") == "raft_get_first_entry_idx" and
                 item["expression"] == "0 < raft_get_current_idx(me)"
                 for report in reports for item in report.get("node_stderr_assertions", [])):
            label = "redisraft_empty_log_first_index_invariant"
            basis = ("the node-scoped assertion proves an empty-log first-index call; process/caller "
                     "correlation is missing")
        elif frame_names & {"je_calloc", "malloc_printerr", "malloc_consolidate"}:
            label = "process_heap_corruption_detected_by_allocator"
            basis = "allocator detected invalid heap state without an owning allocation witness"
        elif all_frames:
            label = "redisraft_native_crash_unresolved_symbol"
            offsets = [frame["offset"] for frame in all_frames if frame["module"] == "redisraft.so"]
            basis = ("matching unstripped binary/debug symbols are required for RedisRaft offsets=" +
                     ",".join(dict.fromkeys(offsets))[:240])
        else:
            label = "redis_process_crash_without_recoverable_backtrace"
            basis = "failure marker is retained, but no causal backtrace was captured"
        strongest[label] = {"label": label, "confidence": "unresolved", "role": "primary",
                            "basis": basis, "stack_line": None}
    if not strongest and (status.get("redis_bug") is True or status.get("success") is False):
        finding = {"label": "model_fuzz_status_failure_without_crash_witness",
                   "confidence": "unresolved", "role": "primary",
                   "basis": "status.json records failure without a retained crash/assertion stack",
                   "stack_line": None}
        strongest[finding["label"]] = finding
    if not strongest and log_failure_marker:
        finding = {"label": "redis_process_crash_without_recoverable_backtrace",
                   "confidence": "unresolved", "role": "primary",
                   "basis": "log contains a failure marker but the parser recovered no report stack",
                   "stack_line": None}
        strongest[finding["label"]] = finding
    return [strongest[label] for label in sorted(strongest)]


def validate_inventory(rows, run, expected_scenarios=None):
    """Require an exact, contiguous set of logs and statuses for a campaign."""
    ids = {iteration for campaign, iteration in rows if campaign == run}
    if not ids:
        raise ValueError(f"No scenarios found for run {run}")
    count = expected_scenarios if expected_scenarios is not None else max(ids) + 1
    if count <= 0:
        raise ValueError(f"Expected scenario count must be positive, got {count}")
    expected = set(range(count))
    if ids != expected:
        missing = sorted(expected - ids)[:10]
        unexpected = sorted(ids - expected)[:10]
        raise ValueError(f"Incomplete inventory for run {run}: expected {count}, got {len(ids)}; "
                         f"missing={missing}, unexpected={unexpected}")
    for iteration in sorted(ids):
        missing_files = {"log", "status.json"} - rows[run, iteration]["files"].keys()
        if missing_files:
            raise ValueError(f"Scenario {run}/{iteration} lacks required files: {sorted(missing_files)}")
    return count


def scan(archives, out, expected_scenarios=None):
    out.mkdir(parents=True, exist_ok=True)
    rows = {}
    inventory = []
    seen_runs = set()
    for archive in archives:
        match = re.fullmatch(r"run_(\d+)\.tar\.gz", archive.name)
        if not match:
            raise ValueError(f"Archive name must be run_<id>.tar.gz: {archive}")
        run = int(match[1])
        if run in seen_runs:
            raise ValueError(f"Duplicate campaign ID: {run}")
        seen_runs.add(run)
        seen = set()
        counts = Counter()
        print(f"Reading {archive}", file=sys.stderr, flush=True)
        with tarfile.open(archive, "r|gz") as tar:
            for member in tar:
                m = re.fullmatch(rf"run_{run}/(?:0/tlc_(\d+)\.(log|messages.json|status.json)|tlc_traces/tlc_(\d+)\.json)", member.name)
                if not m or not member.isfile():
                    continue
                if member.name in seen:
                    raise ValueError(f"Duplicate member: {member.name}")
                seen.add(member.name)
                iteration = int(m[1] or m[3])
                kind = m[2] or "model_trace"
                counts[kind] += 1
                row = rows.setdefault((run, iteration), {"run": run, "iteration": iteration, "files": {}, "reports": []})
                data = tar.extractfile(member).read()
                row["files"][kind] = {"member": member.name, "sha256": sha(data), "bytes": len(data)}
                if kind == "log":
                    text = data.decode("utf-8", errors="replace")
                    row["decode_errors"] = "\ufffd" in text
                    row["bug_report_marker"] = "REDIS BUG REPORT" in text
                    row["failure_marker"] = bool(FAIL.search(text))
                    if row["failure_marker"]:
                        row["reports"] = parse_log(text)
                        for r in row["reports"]:
                            analyze_report(r)
                    row["sigint_notices"] = len(re.findall(r"Received SIGINT scheduling shutdown", text))
                elif kind == "status.json":
                    status = json.loads(data)
                    if status["iter"] != iteration or status["benchmark"] != "tlc":
                        raise ValueError(f"Identity mismatch: {member.name}")
                    row["status"] = {k: v for k, v in status.items() if k != "choices"}
                    row["scheduled_crashes"] = [c for c in status.get("choices", []) if c["Type"] == "Crash"]
                elif kind == "messages.json":
                    row["compressed_messages"] = zlib.compress(data, 1)
        scenario_count = validate_inventory(rows, run, expected_scenarios)
        inventory.append({"run": run, "archive": str(archive.resolve()),
                          "scenario_count": scenario_count, "file_counts": dict(counts)})
        print(f"Scanned run {run}: {dict(counts)}", file=sys.stderr, flush=True)

    return write_results(rows, inventory, out)


def scan_directory(run_dir, run, out, expected_scenarios=None):
    """Scan one unpacked run while preserving the archive scanner's semantics."""
    run_dir = run_dir.resolve()
    rows = {}
    counts = Counter()
    seen = set()
    inputs = [
        (run_dir / "0", re.compile(r"tlc_(\d+)\.(log|messages.json|status.json)")),
        (run_dir / "tlc_traces", re.compile(r"tlc_(\d+)\.json")),
    ]
    print(f"Reading unpacked run {run_dir}", file=sys.stderr, flush=True)
    for directory, pattern in inputs:
        for path in sorted(directory.iterdir()):
            match = pattern.fullmatch(path.name)
            if not match or not path.is_file():
                continue
            resolved = str(path.resolve())
            if resolved in seen:
                raise ValueError(f"Duplicate input: {resolved}")
            seen.add(resolved)
            iteration = int(match[1])
            kind = match[2] if len(match.groups()) > 1 else "model_trace"
            counts[kind] += 1
            row = rows.setdefault((run, iteration), {"run": run, "iteration": iteration,
                                                       "files": {}, "reports": []})
            data = path.read_bytes()
            row["files"][kind] = {"path": resolved,
                                   "relative": str(path.relative_to(run_dir)),
                                   "sha256": sha(data), "bytes": len(data)}
            if kind == "log":
                text = data.decode("utf-8", errors="replace")
                row["decode_errors"] = "\ufffd" in text
                row["bug_report_marker"] = "REDIS BUG REPORT" in text
                row["failure_marker"] = bool(FAIL.search(text))
                if row["failure_marker"]:
                    row["reports"] = parse_log(text)
                    for report in row["reports"]:
                        analyze_report(report)
                row["sigint_notices"] = len(re.findall(r"Received SIGINT scheduling shutdown", text))
            elif kind == "status.json":
                status = json.loads(data)
                if status["iter"] != iteration or status["benchmark"] != "tlc":
                    raise ValueError(f"Identity mismatch: {path}")
                row["status"] = {key: value for key, value in status.items() if key != "choices"}
                row["scheduled_crashes"] = [choice for choice in status.get("choices", [])
                                             if choice["Type"] == "Crash"]
            elif kind == "messages.json":
                row["compressed_messages"] = zlib.compress(data, 1)
    scenario_count = validate_inventory(rows, run, expected_scenarios)
    inventory = [{"run": run, "directory": str(run_dir), "input_type": "unpacked_directory",
                  "scenario_count": scenario_count, "file_counts": dict(counts)}]
    print(f"Scanned run {run}: {dict(counts)}", file=sys.stderr, flush=True)
    return write_results(rows, inventory, out)


def refresh(previous, logs, out):
    """Reparse cached raw failure logs only after checking their archive hashes.

    Reuses the full 50k inventory and saved messages, NEVER old classifications.
    Changing failure-discovery markers requires a new archive scan instead.
    """
    if previous.resolve() == out.resolve():
        raise ValueError("Refresh output must differ from its input directory")
    rows = {}
    with (previous / "scenarios.jsonl").open(encoding="utf-8") as stream:
        for line in stream:
            row = json.loads(line)
            rows[row["run"], row["iteration"]] = {**row, "reports": []}
    with (previous / "failures.jsonl").open(encoding="utf-8") as stream:
        for line in stream:
            old = json.loads(line)
            key = old["run"], old["iteration"]
            row = rows[key]
            row["messages"] = old["messages"]
            if not old["reports"]:
                continue
            path = logs / f"run_{key[0]}_tlc_{key[1]}.log"
            data = path.read_bytes()
            if sha(data) != row["files"]["log"]["sha256"]:
                raise ValueError(f"Cached log differs from scanned archive: {path}")
            row["reports"] = [analyze_report(r) for r in parse_log(data.decode("utf-8", errors="replace"))]
    inventory = json.loads((previous / "summary.json").read_text(encoding="utf-8"))["inputs"]
    for item in inventory:
        validate_inventory(rows, item["run"], item.get("scenario_count"))
    return write_results(rows, inventory, out)


def write_results(rows, inventory, out):
    out.mkdir(parents=True, exist_ok=True)
    summary = Counter()
    per_bug = Counter()
    per_artifact = Counter()
    per_rule = Counter()
    per_label = Counter()
    per_root_cause = Counter()
    per_review_status = Counter()
    unresolved_groups = defaultdict(list)
    unresolved_rows = []
    groups = defaultdict(list)
    with (out / "scenarios.jsonl").open("w", encoding="utf-8", newline="\n") as sf, (out / "failures.jsonl").open("w", encoding="utf-8", newline="\n") as ff:
        for key, row in sorted(rows.items()):
            reports = row.pop("reports")
            compressed = row.pop("compressed_messages", None)
            messages = row.pop("messages", [])
            if reports and compressed:
                messages = [{"index": i, **{k: v for k, v in msg.items() if k != "data"},
                             "data": {k: v for k, v in msg["data"].items() if k != "entries"}}
                            for i, msg in enumerate(json.loads(zlib.decompress(compressed)))]
            bugs = sorted({f["bug_id"] for r in reports for f in r["findings"]})
            unmatched = [r for r in reports if r["unmatched_evidence"]]
            row["bug_ids"] = bugs
            row["report_count"] = len(reports)
            row["unmatched_report_count"] = len(unmatched)
            row["artifact_rule_classes"] = sorted({c for r in reports for c in r["artifact_rule_classes"]})
            row["evidence_categories"] = sorted({w["category"] for r in reports for w in r["stacks"]})
            status = row.get("status", {})
            log_failure_marker = bool(row.get("failure_marker", row.get("bug_report_marker")))
            row["failure_sources"] = sorted(source for source, present in [
                ("log_crash_or_assertion", log_failure_marker),
                ("status_redis_bug", status.get("redis_bug") is True),
                ("status_success_false", status.get("success") is False),
            ] if present)
            row["failure_detected"] = bool(row["failure_sources"] or reports)
            row["failure_labels"] = scenario_failure_labels(reports, status, log_failure_marker)
            row["observed_evidence_labels"] = list(row["failure_labels"])
            row["root_cause_findings"] = scenario_root_cause_findings(
                reports, status, log_failure_marker)
            row["root_cause_labels"] = [finding["label"]
                                        for finding in row["root_cause_findings"]]
            confidences = {finding["confidence"] for finding in row["root_cause_findings"]}
            row["review_status"] = ("not_applicable" if not row["failure_detected"] else
                                    "unresolved" if confidences == {"unresolved"} else
                                    "partial" if "unresolved" in confidences else
                                    "confirmed" if confidences == {"confirmed"} else
                                    "supported")
            row["classification"] = ("partial_paper_match" if unmatched and bugs else
                                     "unmatched_failure" if unmatched else
                                     "paper_matched" if bugs else
                                     "diagnostic_only" if reports else
                                     "unparsed_log_failure" if log_failure_marker else
                                     "status_redis_bug" if status.get("redis_bug") is True else
                                     "execution_error" if status.get("success") is False else
                                     "no_recorded_failure")
            if row["failure_detected"] and not row["failure_labels"]:
                raise AssertionError(f"Recorded failure has no label: {key}")
            if row["failure_detected"] and not row["root_cause_labels"]:
                raise AssertionError(f"Recorded failure has no root-cause label: {key}")
            if not row["failure_detected"] and (row["failure_labels"] or row["root_cause_labels"]):
                raise AssertionError(f"Successful scenario has failure labels: {key}")
            summary[row["classification"]] += 1
            summary["total_scenarios"] += 1
            summary["bug_report_scenarios"] += bool(row.get("bug_report_marker"))
            summary["log_failure_marker_scenarios"] += log_failure_marker
            summary["recorded_failure_scenarios"] += row["failure_detected"]
            summary["status_failure_scenarios"] += status.get("success") is False
            summary["status_redis_bug_scenarios"] += bool(status.get("redis_bug"))
            summary["multi_label_scenarios"] += len(bugs) > 1
            summary["multi_root_cause_scenarios"] += len(row["root_cause_labels"]) > 1
            summary["specific_root_cause_scenarios"] += (row["failure_detected"] and
                any(label not in GENERIC_UNRESOLVED_LABELS for label in row["root_cause_labels"]))
            summary["fully_resolved_root_cause_scenarios"] += (row["failure_detected"] and
                row["review_status"] in {"confirmed", "supported"})
            summary["scheduled_crash_choices"] += len(row.get("scheduled_crashes", []))
            summary["sigint_notices"] += row.get("sigint_notices", 0)
            summary["instrumentation_path_scenarios"] += "instrumentation_path_crash" in row["evidence_categories"]
            summary["diagnostic_callback_scenarios"] += "diagnostic_callback_crash" in row["evidence_categories"]
            summary["interleaved_stack_scenarios"] += any(w["interleaved"] for r in reports for w in r["stacks"])
            per_bug.update(bugs)
            per_artifact.update(row["artifact_rule_classes"])
            per_rule.update({f["rule"] for r in reports for f in r["findings"]})
            per_label.update(row["failure_labels"])
            per_root_cause.update(row["root_cause_labels"])
            per_review_status.update([row["review_status"]])
            for finding in row["root_cause_findings"]:
                if finding["confidence"] == "unresolved":
                    unresolved_groups[(finding["label"], finding["basis"])].append(key)
            if row["review_status"] in {"partial", "unresolved"}:
                unresolved_rows.append({
                    "run": row["run"], "iteration": row["iteration"],
                    "review_status": row["review_status"],
                    "root_cause_labels": row["root_cause_labels"],
                    "unresolved_findings": [finding for finding in row["root_cause_findings"]
                                            if finding["confidence"] == "unresolved"],
                })
            sf.write(dump(row) + "\n")
            if row["failure_detected"]:
                ff.write(dump({**row, "reports": reports, "messages": messages}) + "\n")
            for r in unmatched:
                for obligation in r["unmatched_evidence"]:
                    w = next(w for w in r["stacks"] if w["line"] == obligation["stack_line"])
                    signature = dump({"category": obligation["category"],
                                      "artifact_rule_class": w["artifact_rule_class"],
                                      "frames": list(dict.fromkeys(f["name"] for f in w["frames"] if f["name"]))})
                    groups[signature].append({"run": key[0], "iteration": key[1], "node": r["node"], "pid": r["pid"], "line": w["line"]})
    group_rows = [{"signature": json.loads(k), "scenario_count": len({(o["run"], o["iteration"]) for o in v}),
                   "occurrences": v} for k, v in groups.items()]
    group_rows.sort(key=lambda g: (-g["scenario_count"], dump(g["signature"])))
    (out / "unmatched_groups.json").write_text(json.dumps(group_rows, indent=2) + "\n", encoding="utf-8")
    result = {"version": VERSION, "script_sha256": sha(Path(__file__).read_bytes()),
              "inputs": inventory, "counts": dict(summary),
              "per_bug_scenarios": {str(b): per_bug[b] for b in range(1, 14)},
              "per_artifact_rule_scenarios": dict(sorted(per_artifact.items())),
              "per_rule_scenarios": dict(sorted(per_rule.items())),
              "per_failure_label_scenarios": dict(sorted(per_label.items())),
              "per_root_cause_scenarios": dict(sorted(per_root_cause.items())),
              "per_review_status_scenarios": dict(sorted(per_review_status.items())),
              "unresolved_root_cause_groups": [
                  {"label": label, "missing_evidence": basis,
                   "scenario_count": len(set(members)),
                   "examples": [{"run": run, "iteration": iteration}
                                for run, iteration in sorted(set(members))[:10]]}
                  for (label, basis), members in sorted(
                      unresolved_groups.items(), key=lambda item: (-len(set(item[1])), item[0]))],
              "failure_scope": "Union of crash/assertion text, status redis_bug=true, and status success=false; not a client-history oracle",
              "unmatched_groups": len(group_rows)}
    (out / "summary.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    (out / "root_cause_catalog.json").write_text(
        json.dumps(ROOT_CAUSE_CATALOG, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    with (out / "unresolved_scenarios.jsonl").open("w", encoding="utf-8", newline="\n") as stream:
        for row in unresolved_rows:
            stream.write(dump(row) + "\n")
    print(json.dumps(result, indent=2))
    return bool(summary["unmatched_failure"] or summary["partial_paper_match"] or
                summary["diagnostic_only"] or summary["unparsed_log_failure"] or
                summary["status_redis_bug"] or summary["execution_error"])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("archives", nargs="*", type=Path)
    p.add_argument("--refresh", type=Path, help="Previous scan inventory; reparse SHA-verified raw failure logs")
    p.add_argument("--logs", type=Path, default=Path("investigation/logs"))
    p.add_argument("--run-dir", type=Path, help="Unpacked run directory containing 0/ and tlc_traces/")
    p.add_argument("--run-id", type=int, help="Campaign ID assigned to --run-dir")
    p.add_argument("--expected-scenarios", type=int,
                   help="Require exactly this many contiguous scenario IDs (default: infer from statuses)")
    p.add_argument("--out", type=Path, default=Path("results/paper_labels"))
    p.add_argument("--require-complete", action="store_true", help="Exit 2 if target failure attribution is incomplete")
    args = p.parse_args()
    modes = bool(args.archives) + bool(args.refresh) + bool(args.run_dir)
    if modes != 1:
        p.error("Supply exactly one of archives, --refresh, or --run-dir")
    if bool(args.run_dir) != (args.run_id is not None):
        p.error("--run-dir and --run-id must be supplied together")
    if args.refresh:
        if args.expected_scenarios is not None:
            p.error("--expected-scenarios is not used with --refresh; the saved inventory is authoritative")
        incomplete = refresh(args.refresh, args.logs, args.out)
    elif args.run_dir:
        incomplete = scan_directory(args.run_dir, args.run_id, args.out, args.expected_scenarios)
    else:
        incomplete = scan(args.archives, args.out, args.expected_scenarios)
    return 2 if incomplete and args.require_complete else 0


if __name__ == "__main__":
    sys.exit(main())
