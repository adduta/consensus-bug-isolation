"""Re-run RedisRaft classification on a saved evidence-preserving label set."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import label_redisraft as labeller


def reclassify(previous: Path, out: Path) -> bool:
    if previous.resolve() == out.resolve():
        raise ValueError("Output must differ from the source label directory")
    scenario_path = previous / "scenarios.jsonl"
    failure_path = previous / "failures.jsonl"
    summary_path = previous / "summary.json"
    rows = {}
    with scenario_path.open(encoding="utf-8") as stream:
        for line in stream:
            row = json.loads(line)
            key = row["run"], row["iteration"]
            if key in rows:
                raise ValueError(f"Duplicate saved scenario identity: {key}")
            rows[key] = {**row, "reports": []}

    expected_failures = {key for key, row in rows.items() if row.get("failure_detected")}
    loaded_failures = set()
    with failure_path.open(encoding="utf-8") as stream:
        for line in stream:
            saved = json.loads(line)
            key = saved["run"], saved["iteration"]
            if key not in rows or key in loaded_failures:
                raise ValueError(f"Unexpected or duplicate saved failure identity: {key}")
            loaded_failures.add(key)
            rows[key]["reports"] = [labeller.analyze_report(report)
                                     for report in saved["reports"]]
            rows[key]["messages"] = saved.get("messages", [])
    if loaded_failures != expected_failures:
        raise ValueError("Saved failure inventory differs from scenario failure markers: "
                         f"missing={sorted(expected_failures-loaded_failures)[:10]}, "
                         f"extra={sorted(loaded_failures-expected_failures)[:10]}")

    prior_summary = json.loads(summary_path.read_text(encoding="utf-8"))
    incomplete = labeller.write_results(rows, prior_summary["inputs"], out)
    provenance = {
        "mode": "saved_evidence_reclassification",
        "source": str(previous.resolve()),
        "source_scenarios_sha256": labeller.sha(scenario_path.read_bytes()),
        "source_failures_sha256": labeller.sha(failure_path.read_bytes()),
        "source_summary_sha256": labeller.sha(summary_path.read_bytes()),
        "labeller_version": labeller.VERSION,
        "labeller_sha256": labeller.sha(Path(labeller.__file__).read_bytes()),
        "limitation": "Failure discovery and parsing are inherited from the saved source labels.",
    }
    (out / "reclassification.json").write_text(
        json.dumps(provenance, indent=2) + "\n", encoding="utf-8")
    return incomplete


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--previous", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--require-complete", action="store_true")
    args = parser.parse_args()
    incomplete = reclassify(args.previous, args.out)
    return 2 if incomplete and args.require_complete else 0


if __name__ == "__main__":
    raise SystemExit(main())
