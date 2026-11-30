"""Compare RedisRaft receiver grammar v1.4 with matching v1.3 runs."""
from __future__ import annotations

import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[2]
CONFIGS = {
    "receiver_20260908": {
        "labels": ROOT / "results/redisraft-receiver-labels-v1.3-20260912/scenarios.jsonl",
        "run": ROOT / "results/redisraft-receiver-isolation-v1.4-20260912",
        "previous": ROOT / "results/redisraft-receiver-isolation-v1.3-20260912",
    },
    "receiver_20260910": {
        "labels": ROOT / "results/redisraft-new-campaign-20260911/labels-v1.3/scenarios.jsonl",
        "run": ROOT / "results/redisraft-new-campaign-20260911/isolation-v1.4",
        "previous": ROOT / "results/redisraft-new-campaign-20260911/isolation-v1.3",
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


def score(groups, positive):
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
    return max(candidates, key=lambda item: (
        -1 if item["f1"] is None else item["f1"], item["TP"], -item["group"]))


def paper_scores(metrics, support):
    result = {}
    for bug in sorted(support, key=int):
        candidates = [{"group": metric["group"], "size": metric["size"],
                       **metric["per_bug"][bug]} for metric in metrics]
        result[bug] = {
            "support": support[bug],
            "best": max(candidates, key=lambda item: (
                -1 if item["f1"] is None else item["f1"], item["TP"], -item["group"])),
        }
    return result


def evidence_scores(groups, rows):
    labels = sorted({label for row in rows.values() for label in row["failure_labels"]})
    return {
        label: {
            "support": sum(label in row["failure_labels"] for row in rows.values()),
            "best": score(groups, {name for name, row in rows.items()
                                    if label in row["failure_labels"]}),
        }
        for label in labels
    }


def deltas(current, previous):
    result = {}
    for key, value in current.items():
        old = previous.get(key)
        result[key] = {
            "support": value.get("support"),
            "best": value.get("best", value),
            "previous_best": None if old is None else old.get("best", old),
        }
        current_f1 = result[key]["best"]["f1"]
        old_best = result[key]["previous_best"]
        result[key]["f1_delta"] = (None if old_best is None or current_f1 is None
                                      or old_best["f1"] is None
                                      else current_f1 - old_best["f1"])
    return result


def analyze(name, config):
    run, previous = config["run"], config["previous"]
    summary, old_summary = read(run / "summary.json"), read(previous / "summary.json")
    groups, old_groups = read(run / "groups.json"), read(previous / "groups.json")
    metrics, old_metrics = read(run / "metrics.json"), read(previous / "metrics.json")
    selected = {row["name"] for row in jsonl(run / "cohort.jsonl") if not row["exclusions"]}
    old_selected = {row["name"] for row in jsonl(previous / "cohort.jsonl") if not row["exclusions"]}
    if selected != old_selected:
        raise AssertionError(f"Cohort mismatch for {name}")
    rows = {f"run_{row['run']}/iter_{row['iteration']:05d}": row
            for row in jsonl(config["labels"]) if f"run_{row['run']}/iter_{row['iteration']:05d}" in selected}

    selected_choices = choices(run / "isolation.log")
    if not (len(groups) == len(metrics) == len(selected_choices)):
        raise AssertionError(f"Group/metric/predicate mismatch for {name}")
    for group, metric, choice in zip(groups, metrics, selected_choices):
        if not (group["group"] == metric["group"] and
                len(group["members"]) == metric["size"] == choice["f_true"]):
            raise AssertionError(f"Group alignment mismatch for {name}")
        choice.update(group=group["group"], group_size=len(group["members"]))

    current_paper = paper_scores(metrics, summary["per_bug_support"])
    previous_paper = paper_scores(old_metrics, old_summary["per_bug_support"])
    current_evidence = evidence_scores(groups, rows)
    previous_evidence = evidence_scores(old_groups, rows)
    return {
        "summary": summary,
        "previous_summary": old_summary,
        "chosen_predicates": selected_choices,
        "paper_best": deltas(current_paper, previous_paper),
        "evidence_best": deltas(current_evidence, previous_evidence),
        "score_policy": {
            "paper": "Per-bug unknown labels excluded, matching metrics.json.",
            "evidence": "Absence means signature not recorded; all selected scenarios scored.",
            "selection": "Best group chosen post hoc by F1, then TP, then earliest group.",
        },
        "validation": {
            "cohort_equal_to_v13": True,
            "group_metric_predicate_alignment": True,
            "selected_scenarios": len(selected),
            "labelled_selected_scenarios": len(rows),
        },
    }


result = {name: analyze(name, config) for name, config in CONFIGS.items()}
output = Path(__file__).with_name("comparison.json")
output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
print(output)
