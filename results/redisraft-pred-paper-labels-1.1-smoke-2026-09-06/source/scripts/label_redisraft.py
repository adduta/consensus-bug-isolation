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

VERSION = "1.1"
NODE = re.compile(r"^logs for node:\s*(\d+)\s*$")
PID = re.compile(r"^(\d+):[A-Z] ")
FRAME = re.compile(r"([^\s(]+)\(([^)]*)\)\[(0x[0-9a-f]+)\]")
FAIL = re.compile(r"REDIS BUG REPORT|ASSERTION FAILED|Assertion .*failed\.|crashed by signal|=== SOFTWARE FAILURE")
ASSERT = re.compile(r"(?:==> .*?/(src/[^:]+|deps/raft/src/[^:]+):(\d+) '(.+)' is not true|([^ :]+\.c):(\d+): (\w+): Assertion [`'](.+)' failed\.)")
LOG_READ = {"FileRead", "FileGets", "multibulkReadStr", "multibulkReadLen",
            "multibulkReadInt", "multibulkReadLong", "pageGet", "pageReadEntry"}
DIAGNOSTIC = {"handleInfo", "genRedisInfoString", "modulesCollectInfo", "logModulesInfo",
              "memtest_test_linux_anonymous_maps", "bioKillThreads"}
COMMITTED_CONFLICT = re.compile(r"AE prev conflicts with committed entry|AE (?:prev_log_idx|entry index):(\d+) is less than commit idx:(\d+)")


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
        if not any(r["node"] == node for r in reports) and node_assertions:
            reports.append({"node": node, "pid": None, "lifetime": None,
                            "line": node_assertions[0]["line"], "lines": [],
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
    r["category"] = "paper_match" if findings else categories[0]
    r["unmatched_evidence"] = obligations
    r["artifact_rule_classes"] = sorted({w["artifact_rule_class"] for w in windows})
    return r


def scan(archives, out):
    out.mkdir(parents=True, exist_ok=True)
    rows = {}
    inventory = []
    for archive in archives:
        run = int(re.fullmatch(r"run_(\d+)\.tar\.gz", archive.name)[1])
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
                    if FAIL.search(text):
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
        ids = {i for r, i in rows if r == run}
        if ids != set(range(25000)):
            raise ValueError(f"Expected 25,000 scenarios in run {run}, got {len(ids)}")
        inventory.append({"run": run, "archive": str(archive.resolve()), "file_counts": dict(counts)})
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
    for run in (2, 5):
        if {i for r, i in rows if r == run} != set(range(25000)):
            raise ValueError(f"Incomplete inventory for run {run}")
    inventory = json.loads((previous / "summary.json").read_text(encoding="utf-8"))["inputs"]
    return write_results(rows, inventory, out)


def write_results(rows, inventory, out):
    out.mkdir(parents=True, exist_ok=True)
    summary = Counter()
    per_bug = Counter()
    per_artifact = Counter()
    per_rule = Counter()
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
            row["classification"] = ("partial_paper_match" if unmatched and bugs else
                                     "unmatched_failure" if unmatched else
                                     "paper_matched" if bugs else
                                     "diagnostic_only" if reports else
                                     "execution_error" if status.get("success") is False else
                                     "no_recorded_failure")
            summary[row["classification"]] += 1
            summary["total_scenarios"] += 1
            summary["bug_report_scenarios"] += bool(row.get("bug_report_marker"))
            summary["status_redis_bug_scenarios"] += bool(status.get("redis_bug"))
            summary["multi_label_scenarios"] += len(bugs) > 1
            summary["scheduled_crash_choices"] += len(row.get("scheduled_crashes", []))
            summary["sigint_notices"] += row.get("sigint_notices", 0)
            summary["instrumentation_path_scenarios"] += "instrumentation_path_crash" in row["evidence_categories"]
            summary["diagnostic_callback_scenarios"] += "diagnostic_callback_crash" in row["evidence_categories"]
            summary["interleaved_stack_scenarios"] += any(w["interleaved"] for r in reports for w in r["stacks"])
            per_bug.update(bugs)
            per_artifact.update(row["artifact_rule_classes"])
            per_rule.update({f["rule"] for r in reports for f in r["findings"]})
            sf.write(dump(row) + "\n")
            if reports or row["classification"] == "execution_error":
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
              "failure_scope": "Recorded crash reports/assertions and explicit execution errors; not a client-history oracle",
              "unmatched_groups": len(group_rows)}
    (out / "summary.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return bool(summary["unmatched_failure"] or summary["partial_paper_match"] or summary["diagnostic_only"] or summary["execution_error"])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("archives", nargs="*", type=Path)
    p.add_argument("--refresh", type=Path, help="Previous scan inventory; reparse SHA-verified raw failure logs")
    p.add_argument("--logs", type=Path, default=Path("investigation/logs"))
    p.add_argument("--out", type=Path, default=Path("results/paper_labels"))
    p.add_argument("--require-complete", action="store_true", help="Exit 2 if target failure attribution is incomplete")
    args = p.parse_args()
    if bool(args.archives) == bool(args.refresh):
        p.error("Supply either archives or --refresh, not both")
    incomplete = refresh(args.refresh, args.logs, args.out) if args.refresh else scan(args.archives, args.out)
    return 2 if incomplete and args.require_complete else 0


if __name__ == "__main__":
    sys.exit(main())
