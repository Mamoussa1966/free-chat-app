from __future__ import annotations

from cloudflare_observability_attestation import summarize_worker_script_observability


def _complete_settings() -> dict:
    return {
        "logpush": False,
        "tags": ["canary"],
        "tail_consumers": [],
        "observability": {
            "enabled": True,
            "head_sampling_rate": 0.25,
            "agents": {"enabled": False, "persist": False, "head_sampling_rate": 0.5},
            "issues": {"enabled": False},
            "logs": {
                "enabled": False,
                "invocation_logs": False,
                "destinations": [],
                "head_sampling_rate": 0.0,
                "persist": False,
            },
            "redact_query_string": True,
            "traces": {
                "destinations": ["cloudflare", "external-sink"],
                "enabled": False,
                "head_sampling_rate": 0.1,
                "persist": False,
                "propagation_policy": "authenticated",
            },
        },
    }


def test_complete_settings_pass_and_keep_an_allowlisted_summary() -> None:
    result = summarize_worker_script_observability(_complete_settings())
    assert result["status"] == "PASS"
    assert result["missing_fields"] == []
    assert result["settings"]["observability_agents_enabled"] is False
    assert result["settings"]["observability_redact_query_string"] is True
    assert result["settings"]["observability_traces_propagation_policy"] == "authenticated"
    assert result["settings"]["observability_traces_destinations"] == {
        "returned": True, "count": 2, "cloudflare_count": 1, "other_count": 1
    }


def test_missing_root_observability_object_fails_closed() -> None:
    result = summarize_worker_script_observability({"logpush": False})
    assert result["status"] == "UNVERIFIED_INCOMPLETE_OBSERVABILITY_SETTINGS"
    assert "observability" in result["missing_fields"]
    assert "observability.enabled" in result["missing_fields"]


def test_missing_required_root_enabled_fails_closed() -> None:
    result = summarize_worker_script_observability({"observability": {}})
    assert result["status"] == "UNVERIFIED_INCOMPLETE_OBSERVABILITY_SETTINGS"
    assert "observability.enabled" in result["missing_fields"]


def test_optional_subobjects_absent_are_not_assumed_disabled() -> None:
    result = summarize_worker_script_observability({"observability": {"enabled": False}})
    assert result["status"] == "PASS"
    assert result["settings"]["observability_enabled"] is False
    assert result["settings"]["observability_agents_enabled"] == "not_returned"
    assert result["settings"]["observability_issues_enabled"] == "not_returned"
    assert result["settings"]["observability_logs_enabled"] == "not_returned"
    assert result["settings"]["observability_traces_enabled"] == "not_returned"
    assert "observability.agents" in result["optional_fields_not_returned"]
    assert "observability.logs" in result["optional_fields_not_returned"]
    assert "observability.traces" in result["optional_fields_not_returned"]


def test_present_logs_object_requires_enabled_and_invocation_logs_booleans() -> None:
    result = summarize_worker_script_observability({
        "observability": {"enabled": True, "logs": {"enabled": True}}
    })
    assert result["status"] == "UNVERIFIED_INCOMPLETE_OBSERVABILITY_SETTINGS"
    assert "observability.logs.invocation_logs" in result["missing_fields"]


def test_sparse_logs_object_with_required_fields_passes_and_keeps_optional_missing() -> None:
    result = summarize_worker_script_observability({
        "observability": {"enabled": True, "logs": {"enabled": True, "invocation_logs": False}}
    })
    assert result["status"] == "PASS"
    assert result["settings"]["observability_logs_enabled"] is True
    assert result["settings"]["observability_logs_persist"] == "not_returned"
    assert "observability.logs.persist" in result["optional_fields_not_returned"]
    assert "observability.logs.destinations" in result["optional_fields_not_returned"]


def test_missing_optional_fields_are_not_reported_as_false_or_blocking() -> None:
    result = summarize_worker_script_observability({"observability": {"enabled": True}})
    assert result["status"] == "PASS"
    for key in (
        "observability_head_sampling_rate",
        "observability_redact_query_string",
        "observability_agents_persist",
        "observability_logs_head_sampling_rate",
        "observability_traces_persist",
        "observability_traces_propagation_policy",
    ):
        assert result["settings"][key] in {"not_returned", "api_default_not_explicit"}
    assert result["settings"]["observability_traces_destinations"]["returned"] is False
    assert "observability.head_sampling_rate" in result["optional_fields_not_returned"]


def test_malformed_required_and_present_optional_values_do_not_pass() -> None:
    settings = _complete_settings()
    settings["logpush"] = "false"
    settings["observability"]["enabled"] = 1
    settings["observability"]["head_sampling_rate"] = 1.2
    settings["observability"]["logs"]["enabled"] = "false"
    settings["observability"]["traces"]["destinations"] = ["cloudflare", 4]
    result = summarize_worker_script_observability(settings)
    assert result["status"] == "UNVERIFIED_INCOMPLETE_OBSERVABILITY_SETTINGS"
    for field in (
        "logpush",
        "observability.enabled",
        "observability.head_sampling_rate",
        "observability.logs.enabled",
        "observability.traces.destinations",
    ):
        assert field in result["missing_fields"]


def test_destination_names_are_never_returned() -> None:
    settings = _complete_settings()
    settings["observability"]["logs"]["destinations"] = ["private-destination-name"]
    settings["observability"]["traces"]["destinations"] = ["cloudflare", "private-destination-name"]
    result = summarize_worker_script_observability(settings)
    assert "private-destination-name" not in repr(result)
    assert "external-sink" not in repr(result)
    assert result["settings"]["observability_logs_destinations"]["other_count"] == 1


def test_empty_destinations_are_verified_but_absent_destinations_are_optional() -> None:
    settings = _complete_settings()
    result = summarize_worker_script_observability(settings)
    assert result["status"] == "PASS"
    assert result["settings"]["observability_logs_destinations"]["count"] == 0
    del settings["observability"]["traces"]["destinations"]
    result = summarize_worker_script_observability(settings)
    assert result["status"] == "PASS"
    assert "observability.traces.destinations" in result["optional_fields_not_returned"]


def test_null_propagation_policy_is_distinct_from_omitted_policy() -> None:
    settings = _complete_settings()
    settings["observability"]["traces"]["propagation_policy"] = None
    result = summarize_worker_script_observability(settings)
    assert result["status"] == "PASS"
    assert result["settings"]["observability_traces_propagation_policy"] == "not_enabled_for_account"
    del settings["observability"]["traces"]["propagation_policy"]
    result = summarize_worker_script_observability(settings)
    assert result["status"] == "PASS"
    assert result["settings"]["observability_traces_propagation_policy"] == "not_returned"
    assert "observability.traces.propagation_policy" in result["optional_fields_not_returned"]


def test_missing_logpush_is_not_reported_as_disabled() -> None:
    result = summarize_worker_script_observability({"observability": {"enabled": True}})
    assert result["status"] == "PASS"
    assert result["settings"]["logpush"] == "not_returned"
    assert "logpush" in result["optional_fields_not_returned"]


def test_malformed_optional_subobject_is_unverified() -> None:
    result = summarize_worker_script_observability({
        "observability": {"enabled": True, "agents": "disabled"}
    })
    assert result["status"] == "UNVERIFIED_INCOMPLETE_OBSERVABILITY_SETTINGS"
    assert "observability.agents" in result["missing_fields"]


def test_non_mapping_payload_fails_closed() -> None:
    result = summarize_worker_script_observability(None)
    assert result["status"] == "UNVERIFIED_INCOMPLETE_OBSERVABILITY_SETTINGS"
    assert result["missing_fields"]


def test_unhashable_propagation_policy_is_unverified_not_an_exception() -> None:
    settings = _complete_settings()
    settings["observability"]["traces"]["propagation_policy"] = {"unsafe": "payload"}
    result = summarize_worker_script_observability(settings)
    assert result["status"] == "UNVERIFIED_INCOMPLETE_OBSERVABILITY_SETTINGS"
    assert "observability.traces.propagation_policy" in result["missing_fields"]
    assert result["settings"]["observability_traces_propagation_policy"] == "not_returned"


def test_extreme_integer_sampling_rate_is_unverified_without_overflow() -> None:
    settings = _complete_settings()
    settings["observability"]["head_sampling_rate"] = 10**10000
    result = summarize_worker_script_observability(settings)
    assert result["status"] == "UNVERIFIED_INCOMPLETE_OBSERVABILITY_SETTINGS"
    assert "observability.head_sampling_rate" in result["missing_fields"]
    assert result["settings"]["observability_head_sampling_rate"] == "not_returned"
