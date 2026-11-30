"""Audit RedisRaft label coverage against observable crash signatures."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re


ASSERTION = re.compile(
    r"(?:==> .*?/(?:src/[^:]+|deps/raft/src/[^:]+):(\d+) '(.+)' is not true|"
    r"[^ :]+\.c:(\d+): \w+: Assertion [`'](.+)' failed\.)"
)


def window_expressions(report: dict, window: dict, index: int) -> set[str]:
    """Use the same stack-local assertion scope as the production labeller."""
    if not window.get("preamble"):
        return ({item["expression"] for item in report.get("assertions", [])}
                if index == 0 else set())
    expressions = set()
    for _, line in window["preamble"]:
        match = ASSERTION.search(line)
        if match:
            expressions.add(match[2] or match[4])
    return expressions


def audit(path: Path) -> dict:
    scenarios = Counter()
    examples = defaultdict(list)

    def observe(name: str, iteration: int) -> None:
        scenarios[name] += 1
        if len(examples[name]) < 5:
            examples[name].append(iteration)

    with path.open(encoding="utf-8") as stream:
        for line in stream:
            row = json.loads(line)
            iteration = row["iteration"]
            row_signatures = set()
            for report in row["reports"]:
                for index, window in enumerate(report["stacks"]):
                    frames = {frame["name"] for frame in window["frames"]}
                    expressions = window_expressions(report, window, index)
                    if "raft_restore_log" in frames:
                        row_signatures.add("restore_log")
                    if {"ConnIsConnected", "HandleNodeStates"} <= frames:
                        row_signatures.add("peer_connection")
                    if {
                        "raft_node_set_addition_committed",
                        "raft_handle_apply_cfg_change",
                    } <= frames:
                        row_signatures.add("node_addition")
                    if {"clientsCronResizeQueryBuffer", "clientsCron"} <= frames:
                        row_signatures.add("client_connection_poll")
                    if {"raft_delete_entry_from_idx", "raft_recv_appendentries"} <= frames:
                        row_signatures.add("appendentries_log_delete")
                    if "raft_send_appendentries" in frames and (
                        "raft_get_entry_from_idx" in frames or "ety != NULL" in expressions
                    ):
                        row_signatures.add("appendentries_log_read")
                    if "handleBeforeSleep" in frames and "e == 0" in expressions:
                        row_signatures.add("flush_return_assertion")
                    if "raft_recv_requestvote" in frames and (
                        "raft_get_entry_from_idx" in frames or "ety != NULL" in expressions
                    ):
                        row_signatures.add("requestvote_log_read")
                    if "raft_become_follower" in frames:
                        row_signatures.add("follower_transition_needs_message_state")
                    if "raft_set_current_term" in frames:
                        row_signatures.add("term_update_needs_before_after_state")
                    for finding in window.get("findings", []):
                        suffix = "interleaved" if window.get("interleaved") else "single_stack"
                        row_signatures.add(f"finding_{finding['rule']}_{suffix}")
            for signature in row_signatures:
                observe(signature, iteration)
            for bug_id in row["bug_ids"]:
                observe(f"assigned_paper_bug_{bug_id}", iteration)
            for label in row.get("failure_labels", []):
                observe(f"emitted_{label}", iteration)

    return {
        "input": str(path.resolve()),
        "scenario_counts": dict(sorted(scenarios.items())),
        "example_iterations": dict(sorted(examples.items())),
        "interpretation": {
            "requestvote_log_read": (
                "A reproducible observed crash signature, but not one of the paper's "
                "Bug 1-13 definitions; retain as an evidence label."
            ),
            "follower_transition_needs_message_state": (
                "Stack evidence alone cannot distinguish paper Bugs 9 and 10."
            ),
            "term_update_needs_before_after_state": (
                "Stack evidence alone cannot establish paper Bugs 11-13."
            ),
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("failures", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    result = audit(args.failures)
    rendered = json.dumps(result, indent=2) + "\n"
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(rendered, encoding="utf-8")
    print(rendered, end="")


if __name__ == "__main__":
    main()
