from __future__ import annotations

"""Fail-closed, privacy-preserving projection of Cloudflare Worker script settings."""

import math
from typing import Any


def _mapping(value: Any) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


def _optional_mapping(
    source: dict[str, Any],
    key: str,
    path: str,
    missing: list[str],
    optional_not_returned: list[str],
) -> dict[str, Any]:
    if key not in source or source[key] is None:
        optional_not_returned.append(path)
        return {}
    if not isinstance(source[key], dict):
        missing.append(path)
        return {}
    return source[key]


def _required_bool(source: Any, key: str, path: str, missing: list[str]) -> bool | str:
    if not isinstance(source, dict) or key not in source or not isinstance(source[key], bool):
        missing.append(path)
        return "not_returned"
    return source[key]


def _optional_bool(
    source: Any,
    key: str,
    path: str,
    missing: list[str],
    optional_not_returned: list[str],
) -> bool | str:
    if not isinstance(source, dict) or key not in source or source[key] is None:
        optional_not_returned.append(path)
        return "not_returned"
    if not isinstance(source[key], bool):
        missing.append(path)
        return "not_returned"
    return source[key]


def _optional_rate(
    source: Any,
    key: str,
    path: str,
    missing: list[str],
    optional_not_returned: list[str],
) -> float | str:
    if not isinstance(source, dict) or key not in source:
        optional_not_returned.append(path)
        return "not_returned"
    value = source[key]
    if value is None:
        optional_not_returned.append(path)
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


def _optional_destinations(
    source: Any,
    key: str,
    path: str,
    missing: list[str],
    optional_not_returned: list[str],
) -> dict[str, Any]:
    if not isinstance(source, dict) or key not in source or source[key] is None:
        optional_not_returned.append(path)
        return {
            "returned": False,
            "count": "not_returned",
            "cloudflare_count": "not_returned",
            "other_count": "not_returned",
        }
    values = source[key]
    if not isinstance(values, list) or any(not isinstance(item, str) for item in values):
        missing.append(path)
        return {
            "returned": False,
            "count": "not_returned",
            "cloudflare_count": "not_returned",
            "other_count": "not_returned",
        }
    cloudflare_count = sum(item.strip().casefold() == "cloudflare" for item in values)
    # Destination names may reveal account/service identifiers; only counts leave this helper.
    return {
        "returned": True,
        "count": len(values),
        "cloudflare_count": cloudflare_count,
        "other_count": len(values) - cloudflare_count,
    }


def summarize_worker_script_observability(settings: Any) -> dict[str, Any]:
    """Project the script-settings schema without confusing omission with disabled.

    The root Observability object and its enabled field are required for this
    per-Worker evidence check. Agents, Issues, Logs, Traces and most nested
    controls are optional in Cloudflare's schema: absence is reported separately
    as optional_not_returned and is never converted to False. If Logs is present,
    its enabled and invocation_logs booleans are required by the API schema.
    """
    root = _mapping(settings)
    missing: list[str] = []
    optional_not_returned: list[str] = []

    if "observability" not in root or root.get("observability") is None:
        missing.append("observability")
        observability: dict[str, Any] = {}
    elif not isinstance(root.get("observability"), dict):
        missing.append("observability")
        observability = {}
    else:
        observability = root["observability"]

    root_enabled = _required_bool(observability, "enabled", "observability.enabled", missing)
    root_rate = _optional_rate(
        observability, "head_sampling_rate", "observability.head_sampling_rate",
        missing, optional_not_returned
    )
    redact_query_string = _optional_bool(
        observability, "redact_query_string", "observability.redact_query_string",
        missing, optional_not_returned
    )

    agents = _optional_mapping(
        observability, "agents", "observability.agents", missing, optional_not_returned
    )
    agents_enabled = _optional_bool(
        agents, "enabled", "observability.agents.enabled", missing, optional_not_returned
    )
    agents_persist = _optional_bool(
        agents, "persist", "observability.agents.persist", missing, optional_not_returned
    )
    agents_rate = _optional_rate(
        agents, "head_sampling_rate", "observability.agents.head_sampling_rate",
        missing, optional_not_returned
    )

    issues = _optional_mapping(
        observability, "issues", "observability.issues", missing, optional_not_returned
    )
    issues_enabled = _optional_bool(
        issues, "enabled", "observability.issues.enabled", missing, optional_not_returned
    )

    logs = _optional_mapping(
        observability, "logs", "observability.logs", missing, optional_not_returned
    )
    logs_present = isinstance(observability.get("logs"), dict)
    if logs_present:
        logs_enabled = _required_bool(logs, "enabled", "observability.logs.enabled", missing)
        logs_invocation = _required_bool(
            logs, "invocation_logs", "observability.logs.invocation_logs", missing
        )
    else:
        logs_enabled = "not_returned"
        logs_invocation = "not_returned"

    logs_persist = _optional_bool(
        logs, "persist", "observability.logs.persist", missing, optional_not_returned
    )
    logs_rate = _optional_rate(
        logs, "head_sampling_rate", "observability.logs.head_sampling_rate",
        missing, optional_not_returned
    )
    logs_destinations = _optional_destinations(
        logs, "destinations", "observability.logs.destinations", missing, optional_not_returned
    )

    traces = _optional_mapping(
        observability, "traces", "observability.traces", missing, optional_not_returned
    )
    traces_enabled = _optional_bool(
        traces, "enabled", "observability.traces.enabled", missing, optional_not_returned
    )
    traces_persist = _optional_bool(
        traces, "persist", "observability.traces.persist", missing, optional_not_returned
    )
    traces_rate = _optional_rate(
        traces, "head_sampling_rate", "observability.traces.head_sampling_rate",
        missing, optional_not_returned
    )
    traces_destinations = _optional_destinations(
        traces, "destinations", "observability.traces.destinations", missing, optional_not_returned
    )
    if "propagation_policy" not in traces:
        optional_not_returned.append("observability.traces.propagation_policy")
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

    issues_enabled = _optional_bool(
        issues, "enabled", "observability.issues.enabled", missing, optional_not_returned
    )

    logpush = _optional_bool(root, "logpush", "logpush", missing, optional_not_returned)
    tags = root.get("tags")
    if "tags" not in root or tags is None:
        optional_not_returned.append("tags")
        tag_count: int | str = "not_returned"
    elif isinstance(tags, list) and all(isinstance(tag, str) for tag in tags):
        tag_count = len(tags)
    else:
        missing.append("tags")
        tag_count = "not_returned"

    tail_consumers = root.get("tail_consumers")
    if "tail_consumers" not in root or tail_consumers is None:
        optional_not_returned.append("tail_consumers")
        tail_consumer_count: int | str = "not_returned"
    elif isinstance(tail_consumers, list) and all(isinstance(item, dict) for item in tail_consumers):
        tail_consumer_count = len(tail_consumers)
    else:
        missing.append("tail_consumers")
        tail_consumer_count = "not_returned"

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
        "observability_issues_enabled": issues_enabled,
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
    }
    missing_fields = sorted(set(missing))
    optional_fields_not_returned = sorted(set(optional_not_returned))
    return {
        "status": "PASS" if not missing_fields else "UNVERIFIED_INCOMPLETE_OBSERVABILITY_SETTINGS",
        "settings": safe_settings,
        "missing_fields": missing_fields,
        "optional_fields_not_returned": optional_fields_not_returned,
    }
