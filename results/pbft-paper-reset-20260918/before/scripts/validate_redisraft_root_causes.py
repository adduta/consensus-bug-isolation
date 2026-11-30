"""Validate RedisRaft root-cause labels against a prior evidence inventory."""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path: Path) -> dict[tuple[int, int], dict]:
    rows = {}
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            row = json.loads(line)
            key = row["run"], row["iteration"]
            if key in rows:
                raise ValueError(f"duplicate scenario identity: {key}")
            rows[key] = row
    return rows


def validate(previous: Path, current: Path, repeat: Path | None = None) -> dict:
    before = load(previous / "scenarios.jsonl")
    after = load(current / "scenarios.jsonl")
    if before.keys() != after.keys():
        raise ValueError("scenario identities changed")

    failures = Counter()
    multi = 0
    for key in sorted(before):
        old, new = before[key], after[key]
        if old["failure_detected"] != new["failure_detected"]:
            raise ValueError(f"failure/pass outcome changed: {key}")
        if old["bug_ids"] != new["bug_ids"]:
            raise ValueError(f"paper bug IDs changed: {key}")
        roots = new.get("root_cause_labels", [])
        evidence = new.get("observed_evidence_labels", [])
        if new["failure_detected"]:
            failures["total"] += 1
            if not roots:
                raise ValueError(f"failure has no root-cause label: {key}")
            if not evidence:
                raise ValueError(f"failure has no evidence label: {key}")
            multi += len(roots) > 1
        elif roots or evidence or new.get("failure_labels"):
            raise ValueError(f"successful scenario has failure labels: {key}")

    deterministic = None
    if repeat is not None:
        names = ("scenarios.jsonl", "failures.jsonl", "summary.json",
                 "unmatched_groups.json", "root_cause_catalog.json",
                 "unresolved_scenarios.jsonl")
        deterministic = {name: sha256(current / name) == sha256(repeat / name)
                         for name in names}
        if not all(deterministic.values()):
            raise ValueError(f"non-deterministic outputs: {deterministic}")

    return {
        "previous": str(previous.resolve()),
        "current": str(current.resolve()),
        "scenario_count": len(after),
        "failure_count": failures["total"],
        "multi_root_cause_scenarios": multi,
        "identity_preserved": True,
        "outcomes_preserved": True,
        "paper_bug_ids_preserved": True,
        "all_failures_have_root_causes": True,
        "successful_scenarios_have_no_failure_labels": True,
        "deterministic_files": deterministic,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--previous", required=True, type=Path)
    parser.add_argument("--current", required=True, type=Path)
    parser.add_argument("--repeat", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    result = validate(args.previous, args.current, args.repeat)
    rendered = json.dumps(result, indent=2) + "\n"
    if args.out:
        args.out.write_text(rendered, encoding="utf-8")
    print(rendered, end="")


if __name__ == "__main__":
    main()
