from scripts.label_redisraft import observable_failure_labels, scenario_failure_labels


def frame(name):
    return {"name": name, "module": "redisraft.so", "offset": name, "line": 1}


def test_observed_signatures_are_orthogonal_to_primary_paper_category():
    view = {
        "frames": [frame("raft_restore_log"), frame("raft_recv_requestvote"),
                   frame("raft_get_entry_from_idx")],
        "assertions": [],
    }
    observed = observable_failure_labels(view)
    assert observed == ["requestvote_log_read", "restore_log_read"]

    report = {
        "findings": [{"bug_id": 3}],
        "stacks": [{"category": "paper_match", "observed_failure_labels": observed}],
        "unmatched_evidence": [],
    }
    assert scenario_failure_labels([report], {}, True) == [
        "paper_bug_3", "requestvote_log_read", "restore_log_read"]
