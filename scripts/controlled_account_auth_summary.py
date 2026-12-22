"""Sanitize the Supabase Auth GitHub identity-linking configuration report.

Only booleans and client-ID presence are returned. Provider secrets and raw
configuration values are deliberately never copied into the report.
"""
from collections.abc import Mapping
from typing import Any

_NOT_RETURNED = "not_returned"
_UNEXPECTED_TYPE = "unexpected_type"


def _boolean_setting(settings: Mapping[str, Any], key: str) -> bool | str:
    if key not in settings:
        return _NOT_RETURNED
    value = settings[key]
    return value if isinstance(value, bool) else _UNEXPECTED_TYPE


def _client_id_presence(settings: Mapping[str, Any]) -> bool | str:
    key = "external_github_client_id"
    if key not in settings:
        return _NOT_RETURNED
    value = settings[key]
    if value is None:
        return False
    if isinstance(value, str):
        return bool(value.strip())
    return _UNEXPECTED_TYPE


def summarize_identity_linking_config(settings: Mapping[str, Any]) -> dict[str, bool | str]:
    """Return only allowlisted state; never return the Client ID or OAuth secret."""
    if not isinstance(settings, Mapping):
        return {
            "external_github_enabled": _UNEXPECTED_TYPE,
            "external_github_client_id_configured": _UNEXPECTED_TYPE,
            "security_manual_linking_enabled": _UNEXPECTED_TYPE,
            "identity_linking_config_status": "UNVERIFIED",
            "scope_note": "Configuration only; does not prove a GitHub identity is linked to the Worker Admin operator.",
        }

    result: dict[str, bool | str] = {
        "external_github_enabled": _boolean_setting(settings, "external_github_enabled"),
        "external_github_client_id_configured": _client_id_presence(settings),
        "security_manual_linking_enabled": _boolean_setting(settings, "security_manual_linking_enabled"),
    }
    values = tuple(result.values())
    if not all(isinstance(value, bool) for value in values):
        status = "UNVERIFIED"
    elif all(values):
        status = "READY_FOR_OWNER_OAUTH"
    else:
        status = "NOT_READY"

    result["identity_linking_config_status"] = status
    result["scope_note"] = (
        "Configuration only; does not prove a GitHub identity is linked to the Worker Admin operator."
    )
    return result
