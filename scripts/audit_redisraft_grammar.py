#!/usr/bin/env python3
"""Audit receiver-grammar coverage against validated RedisRaft receipts.

The existing grammar compares fields between two received messages.  This audit
measures information present in schema-v3 wire payloads that the grammar cannot
currently express: unary values, within-message relations, entry metadata, and
semantic retransmission/sender aggregation.  Candidate features are evaluated
with the same physical-node tolerances (one, two, or three observing nodes) and
cross-tabulated against v1.3 failure labels.  It is an exploratory coverage
audit, not a replacement isolation run.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path

from src.protocols.redisraft_receipts import load_json, read_receipts


_DATA_DIR: Path | None = None


def init_worker(data_dir: str) -> None:
    global _DATA_DIR
    _DATA_DIR = Path(data_dir)


def audit_scenario(task: tuple[int, dict[str, str]]) -> tuple[dict[str, int], dict]:
    iteration, expected = task
    if _DATA_DIR is None:
        raise RuntimeError("worker data directory is unset")
    receipts = _DATA_DIR / "0" / f"tlc_{iteration}.receipts"
    streams = read_receipts(receipts, iteration, expected)
    schema: dict[str, Counter[str]] = {}
    counts = scenario_features(streams, schema)
    return counts, {kind: dict(counter) for kind, counter in schema.items()}


def canonical(value: object) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def relation(left: int, right: int) -> str:
    return "lt" if left < right else "gt" if left > right else "eq"


def add_message_features(features: set[str], payload: dict, sender: str) -> None:
    kind = payload["type"]
    term = int(payload["term"])
    features.add(f"{kind}:present")
    features.add(f"{kind}:term_zero={term == 0}")

    if kind == "append_entries_request":
        entries = payload["entries"]
        prev_idx = int(payload["prev_log_idx"])
        prev_term = int(payload["prev_log_term"])
        commit = int(payload["leader_commit"])
        features.add(f"ae:heartbeat={not entries}")
        features.add(f"ae:entries_count={len(entries)}")
        features.add(f"ae:commit_vs_prev_idx={relation(commit, prev_idx)}")
        features.add(f"ae:prev_term_vs_term={relation(prev_term, term)}")
        features.add(f"ae:leader_matches_sender={int(payload['leader_id']) == int(sender)}")
        entry_types = {int(entry["type"]) for entry in entries}
        entry_terms = [int(entry["term"]) for entry in entries]
        for entry_type in entry_types:
            features.add(f"ae:contains_entry_type={entry_type}")
        if entry_types:
            features.add(f"ae:mixed_entry_types={len(entry_types) > 1}")
        for entry_term in entry_terms:
            features.add(f"ae:entry_term_vs_prev_term={relation(entry_term, prev_term)}")
            features.add(f"ae:entry_term_vs_message_term={relation(entry_term, term)}")

    elif kind == "append_entries_response":
        success = int(payload["success"])
        features.add(f"aeresp:success={success}")
        features.add(f"aeresp:current_idx_zero={int(payload['current_idx']) == 0}")

    elif kind == "request_vote_request":
        prevote = int(payload["prevote"])
        last_idx = int(payload["last_log_idx"])
        last_term = int(payload["last_log_term"])
        features.add(f"rv:prevote={prevote}")
        features.add(f"rv:last_idx_zero={last_idx == 0}")
        features.add(f"rv:last_term_vs_term={relation(last_term, term)}")
        features.add(f"rv:candidate_matches_sender={int(payload['candidate_id']) == int(sender)}")

    elif kind == "request_vote_response":
        prevote = int(payload["prevote"])
        granted = int(payload["vote_granted"])
        request_term = int(payload["request_term"])
        features.add(f"rvresp:prevote={prevote}")
        features.add(f"rvresp:vote_granted={granted}")
        features.add(f"rvresp:request_term_vs_term={relation(request_term, term)}")


def scenario_features(streams: dict, schema: dict) -> dict[str, int]:
    by_node: dict[int, set[str]] = defaultdict(set)
    for (node, _boot), stream in streams.items():
        exact_seen: set[str] = set()
        semantic_seen: set[str] = set()
        exact_senders: dict[str, set[str]] = defaultdict(set)
        semantic_senders: dict[str, set[str]] = defaultdict(set)
        exact_senders_by_kind: dict[tuple[str, str], set[str]] = defaultdict(set)
        semantic_senders_by_kind: dict[tuple[str, str], set[str]] = defaultdict(set)
        previous_seq: int | None = None
        for message in stream:
            row = message.raw_event
            envelope = row["message"]
            payload = load_json(envelope["data"])
            kind = payload["type"]
            schema.setdefault(kind, Counter()).update(payload.keys())
            if kind == "append_entries_request":
                for entry in payload["entries"]:
                    schema.setdefault("append_entry", Counter()).update(entry.keys())
                    schema.setdefault("append_entry.type", Counter()).update([str(int(entry["type"]))])
            for value_key in ("prevote", "success", "vote_granted"):
                if value_key in payload:
                    schema.setdefault(f"{kind}.{value_key}", Counter()).update(
                        [str(int(payload[value_key]))]
                    )

            add_message_features(by_node[node], payload, envelope["from"])
            exact_key = canonical(payload)
            semantic_payload = dict(payload)
            # Transport/correlation and embedded sender identity should not
            # determine whether two senders report the same semantic state.
            for key in ("msg_id", "leader_id", "candidate_id"):
                semantic_payload.pop(key, None)
            semantic_key = canonical(semantic_payload)
            if exact_key in exact_seen:
                by_node[node].add("sequence:repeat_exact_payload")
            if semantic_key in semantic_seen:
                by_node[node].add("sequence:repeat_semantic_payload")
            exact_seen.add(exact_key)
            semantic_seen.add(semantic_key)
            exact_senders[exact_key].add(envelope["from"])
            semantic_senders[semantic_key].add(envelope["from"])
            exact_senders_by_kind[kind, exact_key].add(envelope["from"])
            semantic_senders_by_kind[kind, semantic_key].add(envelope["from"])
            seq = int(row["receive_seq"])
            if previous_seq is not None and seq != previous_seq + 1:
                raise ValueError("non-contiguous receipt stream after validation")
            previous_seq = seq

        if any(len(senders) >= 2 for senders in exact_senders.values()):
            by_node[node].add("sender_support:exact_body_at_least_2")
        if any(len(senders) >= 2 for senders in semantic_senders.values()):
            by_node[node].add("sender_support:semantic_body_at_least_2")
        if any(len(senders) >= 3 for senders in exact_senders.values()):
            by_node[node].add("sender_support:exact_body_at_least_3")
        if any(len(senders) >= 3 for senders in semantic_senders.values()):
            by_node[node].add("sender_support:semantic_body_at_least_3")
        for kind in {
            "append_entries_request",
            "append_entries_response",
            "request_vote_request",
            "request_vote_response",
        }:
            exact_sets = [senders for (current, _), senders in exact_senders_by_kind.items()
                          if current == kind]
            semantic_sets = [senders for (current, _), senders in semantic_senders_by_kind.items()
                             if current == kind]
            for threshold in (2, 3):
                if any(len(senders) >= threshold for senders in exact_sets):
                    by_node[node].add(f"sender_support:{kind}:exact_at_least_{threshold}")
                if any(len(senders) >= threshold for senders in semantic_sets):
                    by_node[node].add(f"sender_support:{kind}:semantic_at_least_{threshold}")

    nodes_by_feature: dict[str, set[int]] = defaultdict(set)
    for node, features in by_node.items():
        for feature in features:
            nodes_by_feature[feature].add(node)
    return {feature: len(nodes) for feature, nodes in nodes_by_feature.items()}


def metrics(tp: int, predicted: int, actual: int, total: int) -> dict:
    fp = predicted - tp
    fn = actual - tp
    tn = total - tp - fp - fn
    precision = tp / predicted if predicted else 0.0
    recall = tp / actual if actual else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    positive_rate = tp / actual if actual else 0.0
    negative_rate = fp / (total - actual) if total != actual else 0.0
    return {
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "tn": tn,
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "positive_rate": positive_rate,
        "negative_rate": negative_rate,
        "rate_difference": positive_rate - negative_rate,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", type=Path, required=True)
    parser.add_argument("--labels", type=Path, required=True)
    parser.add_argument("--validation", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--success-sample", type=int)
    parser.add_argument("--workers", type=int, default=1)
    args = parser.parse_args()

    validation = json.loads(args.validation.read_text(encoding="utf-8"))
    expected_by_iteration = validation["receipt_sha256"]
    target_totals: Counter[str] = Counter()
    feature_support: Counter[str] = Counter()
    intersections: dict[str, Counter[str]] = defaultdict(Counter)
    schema: dict[str, Counter[str]] = {}
    selected_rows = []

    with args.labels.open(encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            iteration = int(row["iteration"])
            expected = expected_by_iteration.get(str(iteration))
            if expected is None:
                continue
            targets = {"any_failure"} if row["failure_detected"] else set()
            targets.update(row.get("failure_labels") or [])
            selected_rows.append((iteration, targets, expected))

    if args.limit is not None:
        selected_rows = selected_rows[: args.limit]
    population_rows = list(selected_rows)
    population_size = len(population_rows)
    population_successes = sum("any_failure" not in row[1] for row in population_rows)
    for _, targets, _ in population_rows:
        target_totals.update(targets)

    if args.success_sample is not None:
        failures = [row for row in selected_rows if "any_failure" in row[1]]
        successes = [row for row in selected_rows if "any_failure" not in row[1]]
        successes.sort(key=lambda row: hashlib.sha256(f"grammar-audit:{row[0]}".encode()).digest())
        selected_rows = failures + successes[: args.success_sample]
        selected_rows.sort(key=lambda row: row[0])
    if args.workers < 1:
        raise ValueError("workers must be positive")

    sampled_successes = sum("any_failure" not in row[1] for row in selected_rows)
    success_weight = (
        population_successes / sampled_successes
        if args.success_sample is not None and sampled_successes
        else 1.0
    )

    processed = 0
    tasks = ((iteration, expected) for iteration, _, expected in selected_rows)
    with Pool(args.workers, initializer=init_worker, initargs=(str(args.data_dir),)) as pool:
        audited = pool.imap(audit_scenario, tasks, chunksize=16)
        for (_, targets, _), (counts, scenario_schema) in zip(selected_rows, audited):
            for kind, counts_by_key in scenario_schema.items():
                schema.setdefault(kind, Counter()).update(counts_by_key)
            wrapped = {
                f"{feature} > {tolerance}"
                for feature, node_count in counts.items()
                for tolerance in range(3)
                if node_count > tolerance
            }
            weight = 1.0 if "any_failure" in targets else success_weight
            for feature in wrapped:
                feature_support[feature] += weight
            for target in targets:
                for feature in wrapped:
                    intersections[target][feature] += weight
            processed += 1
            if processed % 1000 == 0:
                print(f"processed {processed}", flush=True)

    ranked = {}
    for target, actual in target_totals.items():
        rows = []
        for feature, predicted in feature_support.items():
            row = {"feature": feature, "support": predicted}
            row.update(metrics(intersections[target][feature], predicted, actual, population_size))
            rows.append(row)
        ranked[target] = sorted(
            rows,
            key=lambda item: (item["f1"], item["rate_difference"], item["support"]),
            reverse=True,
        )

    result = {
        "kind": "exploratory_receiver_grammar_coverage_audit",
        "inputs": {
            "data_dir": str(args.data_dir.resolve()),
            "labels": str(args.labels.resolve()),
            "validation": str(args.validation.resolve()),
            "limit": args.limit,
            "success_sample": args.success_sample,
            "sample_rule": (
                "all validated failures plus successes with smallest SHA256(grammar-audit:<iteration>)"
                if args.success_sample is not None
                else None
            ),
            "workers": args.workers,
        },
        "scenarios": processed,
        "population_scenarios": population_size,
        "sampled_successes": sampled_successes,
        "population_successes": population_successes,
        "success_weight": success_weight,
        "target_totals": dict(target_totals),
        "payload_schema_occurrences": {
            kind: dict(counter) for kind, counter in sorted(schema.items())
        },
        "feature_support": dict(feature_support),
        "ranked_metrics": ranked,
        "interpretation": (
            "Presence metrics are node-tolerance wrappers over omitted payload/derived features. "
            "They are exploratory univariate associations, not ISOLATION group results and not "
            "evidence of causality. Candidates must be added to the grammar and evaluated on a "
            "held-out campaign before making performance claims."
        ),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
