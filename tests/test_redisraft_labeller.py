from scripts.label_redisraft import (
    PAPER_RULE_ROOT_CAUSES,
    ROOT_CAUSE_CATALOG,
    observable_failure_labels,
    root_cause_findings,
    scenario_failure_labels,
    scenario_root_cause_findings,
)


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


def assertion(expression):
    return {"expression": expression, "function": "", "source": "src/log.c",
            "source_line": 509, "line": 1}


def window(*names, findings=()):
    return {"line": 10, "frames": [frame(name) for name in names],
            "findings": list(findings)}


def test_requestvote_and_nested_info_failures_keep_distinct_causal_roles():
    view = {"frames": [], "assertions": [assertion("ety != NULL")]}
    findings = root_cause_findings(
        view, window("modulesCollectInfo", "raft_get_entry_from_idx",
                     "raft_get_last_log_term", "raft_recv_requestvote"))
    assert [(item["label"], item["role"]) for item in findings] == [
        ("redisraft_info_log_entry_decode_failure", "secondary"),
        ("redisraft_requestvote_last_log_entry_decode_failure", "primary"),
    ]
    assert {item["confidence"] for item in findings} == {"confirmed"}


def test_paper_rule_maps_to_root_cause_without_changing_bug_id():
    paper = {"bug_id": 8, "rule": "B8_SEND_AE_LOG_READ",
             "basis": "send path", "attribution": "operational_paper_signature"}
    findings = root_cause_findings(
        {"frames": [], "assertions": []},
        window("raft_send_appendentries", findings=[paper]))
    assert findings[0]["label"] == "redisraft_appendentries_send_log_entry_decode_failure"
    assert findings[0]["confidence"] == "confirmed"


def test_truncated_decode_assertion_records_exact_missing_caller():
    report = {
        "root_cause_findings": [],
        "assertions": [assertion("ety != NULL")],
        "node_stderr_assertions": [],
        "stacks": [window()],
    }
    findings = scenario_root_cause_findings([report], {}, True)
    assert [item["label"] for item in findings] == [
        "redisraft_persisted_log_entry_decode_failure_unknown_caller"]
    assert findings[0]["confidence"] == "unresolved"
    assert "caller" in findings[0]["basis"]


def test_test_network_message_registry_has_implementation_specific_label():
    findings = root_cause_findings(
        {"frames": [], "assertions": []},
        window("redis_test_map_get", "get_message_id", "redis_test_send_message"))
    assert [item["label"] for item in findings] == [
        "model_fuzz_message_id_registry_concurrency_failure"]


def test_every_paper_rule_has_a_deterministic_root_cause_mapping():
    for rule, expected in PAPER_RULE_ROOT_CAUSES.items():
        paper = {"bug_id": int(rule[1:].split("_", 1)[0]), "rule": rule,
                 "basis": rule, "attribution": "operational_paper_signature"}
        findings = root_cause_findings(
            {"frames": [], "assertions": []}, window(findings=[paper]))
        assert findings[0]["label"] == expected
        assert findings[0]["confidence"] == "confirmed"


def test_appendentries_deletion_is_not_overstated_as_committed_entry_conflict():
    assert PAPER_RULE_ROOT_CAUSES["B7_DELETE_AE_CONFLICT"] == (
        "redisraft_appendentries_log_deletion_assertion")
    assert ROOT_CAUSE_CATALOG["redisraft_appendentries_log_deletion_assertion"][
        "paper_bug_ids"] == [7]
    assert ROOT_CAUSE_CATALOG["redisraft_committed_entry_delete_conflict"][
        "paper_bug_ids"] == [2]


def test_nonpaper_callers_split_the_shared_log_decode_assertion():
    cases = {
        "raft_recv_requestvote": "redisraft_requestvote_last_log_entry_decode_failure",
        "raft_recv_appendentries": "redisraft_appendentries_receive_log_entry_decode_failure",
        "raft_apply_entry": "redisraft_apply_log_entry_decode_failure",
        "modulesCollectInfo": "redisraft_info_log_entry_decode_failure",
    }
    for caller, expected in cases.items():
        findings = root_cause_findings(
            {"frames": [], "assertions": [assertion("ety != NULL")]},
            window("raft_get_entry_from_idx", caller))
        assert expected in {item["label"] for item in findings}
        assert all(item["label"] != "redisraft_flush_error_assertion" for item in findings)


def test_implementation_specific_nonpaper_boundaries():
    cases = [
        (("FileWrite", "raft_recv_appendentries"), (),
         "redisraft_appendentries_log_file_write_failure"),
        (("EntryCacheAppend",), ("cache->start_idx + cache->len == idx",),
         "redisraft_entry_cache_contiguity_invariant"),
        (("raft_node_new", "raft_handle_append_cfg_change"), (),
         "redisraft_membership_node_allocation_failure"),
        (("raft_become_precandidate",),
         ("RedisModule_CallReplyType(r) == REDISMODULE_REPLY_INTEGER",),
         "redisraft_membership_reply_type_invariant"),
        (("handleBeforeSleep",), ("e == 0",), "redisraft_flush_error_assertion"),
        (("invalidFunctionWasCalled", "mg_mgr_poll"), (),
         "model_fuzz_http_handler_lifecycle_failure"),
        (("mg_timer_poll", "mg_mgr_poll", "redis_test_http_listen"), (),
         "model_fuzz_http_poll_memory_failure"),
        (("pthread_mutex_lock", "redis_test_cdeque_size", "handler_thread"), (),
         "model_fuzz_message_queue_mutex_corruption"),
        (("deserializeAEReq",), (), "model_fuzz_appendentries_deserialization_failure"),
        (("memtest_test_linux_anonymous_maps",), (),
         "redis_crash_report_memory_test_failure"),
        (("bioKillThreads",), (), "redis_crash_report_thread_shutdown_failure"),
    ]
    for names, expressions, expected in cases:
        view = {"frames": [], "assertions": [assertion(expr) for expr in expressions]}
        findings = root_cause_findings(view, window(*names))
        assert expected in {item["label"] for item in findings}


def test_fallbacks_distinguish_missing_caller_backtrace_and_status():
    first_index = assertion("0 < raft_get_current_idx(me)")
    first_index["function"] = "raft_get_first_entry_idx"
    cases = [
        ({"root_cause_findings": [], "assertions": [],
          "node_stderr_assertions": [first_index], "stacks": [window()]}, {},
         "redisraft_empty_log_first_index_invariant"),
        ({"root_cause_findings": [], "assertions": [],
          "node_stderr_assertions": [], "stacks": [window()]}, {},
         "redis_process_crash_without_recoverable_backtrace"),
    ]
    for report, status, expected in cases:
        assert scenario_root_cause_findings([report], status, True)[0]["label"] == expected
    assert scenario_root_cause_findings([], {"success": False}, False)[0]["label"] == (
        "model_fuzz_status_failure_without_crash_witness")
