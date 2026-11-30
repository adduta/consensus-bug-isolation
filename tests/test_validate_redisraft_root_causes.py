import json

import pytest

from scripts.validate_redisraft_root_causes import validate


def write_rows(directory, rows):
    directory.mkdir()
    text = "".join(json.dumps(row, sort_keys=True) + "\n" for row in rows)
    (directory / "scenarios.jsonl").write_text(text)
    for name in ("failures.jsonl", "summary.json", "unmatched_groups.json",
                 "root_cause_catalog.json", "unresolved_scenarios.jsonl"):
        (directory / name).write_text("{}\n")


def test_validation_preserves_identity_outcome_and_paper_ids(tmp_path):
    previous = tmp_path / "previous"
    current = tmp_path / "current"
    repeat = tmp_path / "repeat"
    old = [
        {"run": 0, "iteration": 0, "failure_detected": True, "bug_ids": [3]},
        {"run": 0, "iteration": 1, "failure_detected": False, "bug_ids": []},
    ]
    new = [
        {**old[0], "root_cause_labels": ["restore", "info"],
         "observed_evidence_labels": ["paper_bug_3"], "failure_labels": ["paper_bug_3"]},
        {**old[1], "root_cause_labels": [], "observed_evidence_labels": [],
         "failure_labels": []},
    ]
    write_rows(previous, old)
    write_rows(current, new)
    write_rows(repeat, new)
    result = validate(previous, current, repeat)
    assert result["scenario_count"] == 2
    assert result["failure_count"] == 1
    assert result["multi_root_cause_scenarios"] == 1
    assert all(result["deterministic_files"].values())


def test_validation_rejects_outcome_change(tmp_path):
    previous = tmp_path / "previous"
    current = tmp_path / "current"
    write_rows(previous, [{"run": 0, "iteration": 0,
                           "failure_detected": False, "bug_ids": []}])
    write_rows(current, [{"run": 0, "iteration": 0,
                          "failure_detected": True, "bug_ids": [],
                          "root_cause_labels": ["x"],
                          "observed_evidence_labels": ["x"], "failure_labels": ["x"]}])
    with pytest.raises(ValueError, match="outcome changed"):
        validate(previous, current)
