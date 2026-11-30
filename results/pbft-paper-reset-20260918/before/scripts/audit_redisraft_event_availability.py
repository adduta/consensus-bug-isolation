"""Inventory normal event log lines; this does not infer order or evaluate ISOLATION."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
CAMPAIGNS = {
    "sep08": ("redisraft/receiver-logging-run-20260908/full-25000/run/0",
              "results/redisraft-receiver-labels-v2.3-20260912/scenarios.jsonl"),
    "sep10": ("redisraft/full-25000-20260910/run/0",
              "results/redisraft-new-campaign-20260911/labels-v2.3/scenarios.jsonl"),
}
PATTERNS = {
    "application_attempt": r"applying log: \d+, id:",
    "role_change": r"State change:.*term \d+",
    "restoration_summary": r"Raft state after loading log:",
    "membership_snapshot": r"Cluster Membership:",
    "handler_receive": r"recv (?:appendentries|requestvote)_(?:req|resp) ",
    "rpc_send": r"sent (?:appendentries|requestvote)_(?:req|resp) ",
    "snapshot_begin_load": r"begin loading snapshot lii:",
    "snapshot_loaded": r"loaded snapshot sli:",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--sample-size", type=int, default=100)
    args = parser.parse_args()
    if args.sample_size < 2:
        parser.error("sample-size must be at least 2")
    report = {"purpose": __doc__, "sampling": "evenly spaced sorted retained iteration IDs",
              "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "patterns": PATTERNS, "campaigns": {}}
    for day, (directory, labels) in CAMPAIGNS.items():
        label_bytes = (ROOT / labels).read_bytes()
        rows = [json.loads(line) for line in label_bytes.splitlines()]
        # Label schema is inspected explicitly; fail rather than guess IDs.
        ids = sorted(int(row["iteration"]) for row in rows)
        n = min(args.sample_size, len(ids))
        chosen = [ids[i * (len(ids) - 1) // (n - 1)] for i in range(n)]
        counts = Counter()
        examples = {key: [] for key in PATTERNS}
        files = []
        for iteration in chosen:
            path = ROOT / directory / f"tlc_{iteration}.log"
            raw = path.read_bytes()
            hits = Counter()
            for line_no, line in enumerate(raw.decode("utf-8", errors="replace").splitlines(), 1):
                # Restrict matches to timestamped normal RedisRaft log records.
                if not re.match(r"^\d+:[A-Z] \d+ \w+ \d{4} \d\d:\d\d:\d\d\.\d+ ", line):
                    continue
                if "<raft>" not in line:
                    continue
                for key, pattern in PATTERNS.items():
                    if re.search(pattern, line):
                        hits[key] += 1
                        if len(examples[key]) < 2:
                            examples[key].append({"iteration": iteration, "line": line_no, "text": line})
            counts.update(hits.keys())
            files.append({"iteration": iteration, "sha256": hashlib.sha256(raw).hexdigest(),
                          "line_counts": dict(hits)})
        report["campaigns"][day] = {"sample_size": n, "source_directory": directory,
            "labels": labels, "labels_sha256": hashlib.sha256(label_bytes).hexdigest(),
            "scenarios_with_event": {key: counts[key] for key in PATTERNS},
            "examples": examples, "files": files}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("x", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2)
        handle.write("\n")
    for day, data in report["campaigns"].items():
        print(day, data["sample_size"], data["scenarios_with_event"])


if __name__ == "__main__":
    main()
