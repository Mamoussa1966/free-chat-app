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
    summary = result["settings"]
    assert summary["observability_agents_enabled"] is False
    assert summary["observability_redact_query_string"] is True
    assert summary["observability_traces_propagation_policy"] == "authenticated"
    assert summary["observability_traces_destinations"] == {
        "returned": True,
        "count": 2,
        "cloudflare_count": 1,
        "other_count": 1,
    }


def test_missing_observability_object_fails_closed() -> None:
    result = summarize_worker_script_observability({"logpush": False})

    assert result["status"] == "UNVERIFIED_INCOMPLETE_OBSERVABILITY_SETTINGS"
    assert "observability.enabled" in result["missing_fields"]
    assert "observability.agents.enabled" in result["missing_fields"]
    assert "observability.issues.enabled" in result["missing_fields"]
    assert result["settings"]["observability_enabled"] == "not_returned"


def test_missing_agents_and_issues_controls_are_unverified() -> None:
    settings = _complete_settings()
    del settings["observability"]["agents"]
    del settings["observability"]["issues"]

    result = summarize_worker_script_observability(settings)

    assert "observability.agents.enabled" in result["missing_fields"]
    assert "observability.agents.persist" in result["missing_fields"]
    assert "observability.agents.head_sampling_rate" in result["missing_fields"]
    assert "observability.issues.enabled" in result["missing_fields"]


def test_missing_persist_sampling_redaction_and_propagation_are_unverified() -> None:
    settings = _complete_settings()
    observability = settings["observability"]
    del observability["head_sampling_rate"]
    del observability["redact_query_string"]
    del observability["agents"]["persist"]
    del observability["logs"]["persist"]
    del observability["logs"]["head_sampling_rate"]
    del observability["traces"]["persist"]
    del observability["traces"]["head_sampling_rate"]
    del observability["traces"]["propagation_policy"]

    result = summarize_worker_script_observability(settings)

    for field in (
        "observability.head_sampling_rate",
        "observability.redact_query_string",
        "observability.agents.persist",
        "observability.logs.persist",
        "observability.logs.head_sampling_rate",
        "observability.traces.persist",
        "observability.traces.head_sampling_rate",
        "observability.traces.propagation_policy",
    ):
        assert field in result["missing_fields"]


def test_malformed_types_and_out_of_range_rates_do_not_pass() -> None:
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

    rendered = repr(result)
    assert "private-destination-name" not in rendered
    assert "external-sink" not in rendered
    assert result["settings"]["observability_logs_destinations"]["other_count"] == 1


def test_empty_destinations_are_verified_but_missing_arrays_are_not() -> None:
    settings = _complete_settings()
    result = summarize_worker_script_observability(settings)
    assert result["status"] == "PASS"
    assert result["settings"]["observability_logs_destinations"]["count"] == 0

    del settings["observability"]["traces"]["destinations"]
    result = summarize_worker_script_observability(settings)
    assert result["status"] == "UNVERIFIED_INCOMPLETE_OBSERVABILITY_SETTINGS"
    assert "observability.traces.destinations" in result["missing_fields"]


def test_explicit_null_trace_policy_is_not_conflated_with_missing() -> None:
    settings = _complete_settings()
    settings["observability"]["traces"]["propagation_policy"] = None

    result = summarize_worker_script_observability(settings)

    assert result["status"] == "PASS"
    assert result["settings"]["observability_traces_propagation_policy"] == "not_enabled_for_account"

    del settings["observability"]["traces"]["propagation_policy"]
    result = summarize_worker_script_observability(settings)
    assert result["status"] == "UNVERIFIED_INCOMPLETE_OBSERVABILITY_SETTINGS"
    assert "observability.traces.propagation_policy" in result["missing_fields"]


def test_missing_logpush_is_not_reported_as_disabled() -> None:
    settings = _complete_settings()
    del settings["logpush"]

    result = summarize_worker_script_observability(settings)

    assert result["status"] == "UNVERIFIED_INCOMPLETE_OBSERVABILITY_SETTINGS"
    assert result["settings"]["logpush"] == "not_returned"
    assert "logpush" in result["missing_fields"]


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
