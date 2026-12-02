from pathlib import Path

from scripts.controlled_account_auth_summary import summarize_identity_linking_config


def test_ready_configuration_reports_only_booleans_and_presence():
    result = summarize_identity_linking_config(
        {
            "external_github_enabled": True,
            "external_github_client_id": "public-client-id-value",
            "security_manual_linking_enabled": True,
            "unrelated_private_value": "must-not-be-copied",
        }
    )

    assert result == {
        "external_github_enabled": True,
        "external_github_client_id_configured": True,
        "security_manual_linking_enabled": True,
        "identity_linking_config_status": "READY_FOR_OWNER_OAUTH",
        "scope_note": "Configuration only; does not prove a GitHub identity is linked to the Worker Admin operator.",
    }
    assert "public-client-id-value" not in repr(result)
    assert "must-not-be-copied" not in repr(result)


def test_explicitly_disabled_configuration_is_not_ready():
    result = summarize_identity_linking_config(
        {
            "external_github_enabled": False,
            "external_github_client_id": None,
            "security_manual_linking_enabled": True,
        }
    )

    assert result["identity_linking_config_status"] == "NOT_READY"
    assert result["external_github_enabled"] is False
    assert result["external_github_client_id_configured"] is False


def test_missing_fields_remain_unverified_not_false():
    result = summarize_identity_linking_config({})

    assert result["identity_linking_config_status"] == "UNVERIFIED"
    assert result["external_github_enabled"] == "not_returned"
    assert result["external_github_client_id_configured"] == "not_returned"
    assert result["security_manual_linking_enabled"] == "not_returned"


def test_unexpected_types_remain_unverified():
    result = summarize_identity_linking_config(
        {
            "external_github_enabled": 1,
            "external_github_client_id": ["not", "a", "string"],
            "security_manual_linking_enabled": "true",
        }
    )

    assert result["identity_linking_config_status"] == "UNVERIFIED"
    assert result["external_github_enabled"] == "unexpected_type"
    assert result["external_github_client_id_configured"] == "unexpected_type"
    assert result["security_manual_linking_enabled"] == "unexpected_type"


def test_empty_client_id_is_not_configured():
    result = summarize_identity_linking_config(
        {
            "external_github_enabled": True,
            "external_github_client_id": "   ",
            "security_manual_linking_enabled": True,
        }
    )

    assert result["external_github_client_id_configured"] is False
    assert result["identity_linking_config_status"] == "NOT_READY"


def test_non_mapping_response_fails_closed():
    result = summarize_identity_linking_config(None)  # type: ignore[arg-type]

    assert result["identity_linking_config_status"] == "UNVERIFIED"
    assert result["external_github_enabled"] == "unexpected_type"


def test_controlled_account_workflow_uses_only_sanitized_summary():
    workflow = Path(".github/workflows/controlled-account-acceptance.yml").read_text(
        encoding="utf-8"
    )

    assert "summarize_identity_linking_config(auth)" in workflow
    assert 'report["supabase"]["github_identity_linking"]' in workflow
    assert "external_github_secret" not in workflow
