from __future__ import annotations

"""Fail-closed, privacy-preserving projection of Cloudflare Worker script settings."""

import math
from typing import Any


def _typed_bool(source: Any, key: str, path: str, missing: list[str]) -> bool | str:
    if not isinstance(source, dict) or key not in source or not isinstance(source[key], bool):
        missing.append(path)
        return "not_returned"
    return source[key]


def _typed_rate(source: Any, key: str, path: str, missing: list[str]) -> float | str:
    if not isinstance(source, dict) or key not in source:
        missing.append(path)
        return "not_returned"
    value = source[key]
    # Cloudflare's nullable optional sampling values represent no explicit
    # override; preserve that distinction instead of inventing a numeric rate.
    if value is None:
        return "api_default_not_explicit"
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        missing.append(path)
        return "not_returned"
    try:
        normalized = float(value)
    except (OverflowError, TypeError, ValueError):
        missing.append(path)
        return "not_returned"
    if not math.isfinite(normalized) or not 0 <= normalized <= 1:
        missing.append(path)
        return "not_returned"
    return normalized


def _destination_summary(source: Any, key: str, path: str, missing: list[str]) -> dict[str, Any]:
    if not isinstance(source, dict) or key not in source:
        missing.append(path)
        return {"returned": False, "count": "not_returned", "cloudflare_count": "not_returned", "other_count": "not_returned"}
    values = source[key]
    if not isinstance(values, list) or any(not isinstance(item, str) for item in values):
        missing.append(path)
        return {"returned": False, "count": "not_returned", "cloudflare_count": "not_returned", "other_count": "not_returned"}
    cloudflare_count = sum(item.strip().casefold() == "cloudflare" for item in values)
    # Destination names are potentially environment/account identifiers. Emit
    # counts only; never return the names or original API object.
    return {
        "returned": True,
        "count": len(values),
        "cloudflare_count": cloudflare_count,
        "other_count": len(values) - cloudflare_count,
    }


def _mapping(value: Any) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


def summarize_worker_script_observability(settings: Any) -> dict[str, Any]:
    """Return an allowlisted summary; any absent or malformed control stays UNVERIFIED.

    This is a metadata completeness check, not an account-plan, ingestion, or
    billing measurement. Explicit null propagation policy means Cloudflare
    reports the account-level propagation feature as not enabled.
    """
    root = _mapping(settings)
    observability = _mapping(root.get("observability"))
    agents = _mapping(observability.get("agents"))
    logs = _mapping(observability.get("logs"))
    traces = _mapping(observability.get("traces"))
    issues = _mapping(observability.get("issues"))
    missing: list[str] = []

    logpush = _typed_bool(root, "logpush", "logpush", missing)
    root_enabled = _typed_bool(observability, "enabled", "observability.enabled", missing)
    root_rate = _typed_rate(observability, "head_sampling_rate", "observability.head_sampling_rate", missing)

    agents_enabled = _typed_bool(agents, "enabled", "observability.agents.enabled", missing)
    agents_persist = _typed_bool(agents, "persist", "observability.agents.persist", missing)
    agents_rate = _typed_rate(agents, "head_sampling_rate", "observability.agents.head_sampling_rate", missing)

    logs_enabled = _typed_bool(logs, "enabled", "observability.logs.enabled", missing)
    logs_invocation = _typed_bool(logs, "invocation_logs", "observability.logs.invocation_logs", missing)
    logs_persist = _typed_bool(logs, "persist", "observability.logs.persist", missing)
    logs_rate = _typed_rate(logs, "head_sampling_rate", "observability.logs.head_sampling_rate", missing)
    logs_destinations = _destination_summary(logs, "destinations", "observability.logs.destinations", missing)

    redact_query_string = _typed_bool(
        observability, "redact_query_string", "observability.redact_query_string", missing
    )

    traces_enabled = _typed_bool(traces, "enabled", "observability.traces.enabled", missing)
    traces_persist = _typed_bool(traces, "persist", "observability.traces.persist", missing)
    traces_rate = _typed_rate(traces, "head_sampling_rate", "observability.traces.head_sampling_rate", missing)
    traces_destinations = _destination_summary(
        traces, "destinations", "observability.traces.destinations", missing
    )
    if "propagation_policy" not in traces:
        missing.append("observability.traces.propagation_policy")
        propagation_policy = "not_returned"
    else:
        raw_policy = traces["propagation_policy"]
        if raw_policy is None:
            propagation_policy = "not_enabled_for_account"
        elif isinstance(raw_policy, str) and raw_policy in {"authenticated", "accept"}:
            propagation_policy = raw_policy
        else:
            missing.append("observability.traces.propagation_policy")
            propagation_policy = "not_returned"

    issues_enabled = _typed_bool(issues, "enabled", "observability.issues.enabled", missing)

    tags = root.get("tags")
    tail_consumers = root.get("tail_consumers")
    tag_count = len(tags) if isinstance(tags, list) else "not_returned"
    tail_consumer_count = len(tail_consumers) if isinstance(tail_consumers, list) else "not_returned"

    safe_settings = {
        "logpush": logpush,
        "tag_count": tag_count,
        "tail_consumer_count": tail_consumer_count,
        "observability_object_returned": isinstance(root.get("observability"), dict),
        "observability_enabled": root_enabled,
        "observability_head_sampling_rate": root_rate,
        "observability_agents_enabled": agents_enabled,
        "observability_agents_persist": agents_persist,
        "observability_agents_head_sampling_rate": agents_rate,
        "observability_logs_enabled": logs_enabled,
        "observability_invocation_logs_enabled": logs_invocation,
        "observability_logs_persist": logs_persist,
        "observability_logs_head_sampling_rate": logs_rate,
        "observability_logs_destinations": logs_destinations,
        "observability_redact_query_string": redact_query_string,
        "observability_traces_enabled": traces_enabled,
        "observability_traces_persist": traces_persist,
        "observability_traces_head_sampling_rate": traces_rate,
        "observability_traces_destinations": traces_destinations,
        "observability_traces_propagation_policy": propagation_policy,
        "observability_issues_enabled": issues_enabled,
    }
    missing_fields = sorted(set(missing))
    return {
        "status": "PASS" if not missing_fields else "UNVERIFIED_INCOMPLETE_OBSERVABILITY_SETTINGS",
        "settings": safe_settings,
        "missing_fields": missing_fields,
    }
