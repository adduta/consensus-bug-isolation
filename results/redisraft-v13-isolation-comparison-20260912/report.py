"""Compare the two RedisRaft v1.3 ISOLATION runs with their v1.2 results."""
from __future__ import annotations

import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[2]
CONFIGS = {
    "receiver_20260908": {
        "labels": ROOT / "results/redisraft-receiver-labels-v1.3-20260912",
        "run": ROOT / "results/redisraft-receiver-isolation-v1.3-20260912",
        "old_labels": ROOT / "results/redisraft-receiver-labels-v1.2-20260909",
        "old_run": ROOT / "results/redisraft-receiver-isolation-v1.2-20260909",
    },
    "full_20260910": {
        "labels": ROOT / "results/redisraft-new-campaign-20260911/labels-v1.3",
        "run": ROOT / "results/redisraft-new-campaign-20260911/isolation-v1.3",
        "old_labels": ROOT / "results/redisraft-new-campaign-20260911/labels",
        "old_run": ROOT / "results/redisraft-new-campaign-20260911/isolation",
    },
}
CHOICE = re.compile(
    r"([\d.eE+-]+) (.+) \(f_true: (\d+), f_false: (\d+), "
    r"s_true: (\d+), s_false: (\d+)\)"
)


def read(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def jsonl(path: Path):
    with path.open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream]


def choices(path: Path):
    result = []
    for line in path.read_text(encoding="utf-8").splitlines():
        match = CHOICE.fullmatch(line)
        if match:
            result.append({
                "importance": float(match[1]),
                "predicate": match[2],
                "f_true": int(match[3]),
                "f_false": int(match[4]),
                "s_true": int(match[5]),
                "s_false": int(match[6]),
            })
    return result


def evidence_scores(groups, rows):
    labels = sorted({label for row in rows.values() for label in row["failure_labels"]})
    positives = {
        label: {name for name, row in rows.items() if label in row["failure_labels"]}
        for label in labels
    }
    result = {}
    for label, positive in positives.items():
        candidates = []
        for group in groups:
            members = set(group["members"])
            tp = len(members & positive)
            fp = len(members - positive)
            fn = len(positive - members)
            candidates.append({
                "group": group["group"],
                "size": len(members),
                "TP": tp,
                "FP": fp,
                "FN": fn,
                "precision": tp / (tp + fp) if tp + fp else None,
                "recall": tp / (tp + fn) if tp + fn else None,
                "f1": 2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else None,
            })
        best = max(candidates, key=lambda item: (-1 if item["f1"] is None else item["f1"],
                                                 item["TP"], -item["group"]))
        result[label] = {"support": len(positive), "best": best}
    return result


def analyze(name, config):
    run = config["run"]
    old_run = config["old_run"]
    summary = read(run / "summary.json")
    groups = read(run / "groups.json")
    metrics = read(run / "metrics.json")
    selected_names = {row["name"] for row in jsonl(run / "cohort.jsonl") if not row["exclusions"]}
    label_rows = {
        f"run_{row['run']}/iter_{row['iteration']:05d}": row
        for row in jsonl(config["labels"] / "scenarios.jsonl")
        if f"run_{row['run']}/iter_{row['iteration']:05d}" in selected_names
    }
    old_label_rows = {
        f"run_{row['run']}/iter_{row['iteration']:05d}": row
        for row in jsonl(config["old_labels"] / "scenarios.jsonl")
        if f"run_{row['run']}/iter_{row['iteration']:05d}" in selected_names
    }
    selected_choices = choices(run / "isolation.log")
    if not (len(groups) == len(metrics) == len(selected_choices)):
        raise AssertionError(f"Group/metric/predicate count mismatch for {name}")
    for group, metric, choice in zip(groups, metrics, selected_choices):
        if not (group["group"] == metric["group"] and
                len(group["members"]) == metric["size"] == choice["f_true"]):
            raise AssertionError(f"Group alignment mismatch for {name}, group {group['group']}")
        choice["group"] = group["group"]
        choice["group_size"] = len(group["members"])

    paper_best = {}
    for bug in sorted(summary["per_bug_support"], key=int):
        candidates = [{"group": metric["group"], "size": metric["size"],
                       **metric["per_bug"][bug]} for metric in metrics]
        paper_best[bug] = max(candidates, key=lambda item: (
            -1 if item["f1"] is None else item["f1"], item["TP"], -item["group"]))
    current_evidence = evidence_scores(groups, label_rows)
    old_evidence = evidence_scores(groups, old_label_rows)
    evidence_delta = {}
    for label, current in current_evidence.items():
        old = old_evidence.get(label)
        evidence_delta[label] = {
            "old_support": None if old is None else old["support"],
            "new_support": current["support"],
            "old_best_f1": None if old is None else old["best"]["f1"],
            "new_best_f1": current["best"]["f1"],
            "f1_delta": (None if old is None or old["best"]["f1"] is None
                         or current["best"]["f1"] is None
                         else current["best"]["f1"] - old["best"]["f1"]),
            "new_best": current["best"],
        }
    return {
        "summary": summary,
        "groups_identical_to_v1_2": groups == read(old_run / "groups.json"),
        "paper_metrics_identical_to_v1_2": metrics == read(old_run / "metrics.json"),
        "chosen_predicates": selected_choices,
        "top_predicates_in_selection_order": selected_choices[:10],
        "paper_best_group_per_bug": paper_best,
        "evidence_label_best_group_and_v1_2_delta": evidence_delta,
        "evidence_score_policy": (
            "Absence means the signature was not recorded, not proven causal absence; "
            "best-group F1 is in-sample and reported separately from paper-ID metrics."
        ),
    }


result = {name: analyze(name, config) for name, config in CONFIGS.items()}
output = Path(__file__).with_name("comparison.json")
with output.open("w", encoding="utf-8") as stream:
    json.dump(result, stream, indent=2)
    stream.write("\n")
print(output)
