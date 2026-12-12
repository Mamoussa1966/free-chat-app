from __future__ import annotations

from pathlib import Path


def test_controlled_account_acceptance_is_owner_manual_only() -> None:
    workflow = (
        Path(__file__).resolve().parents[1]
        / ".github"
        / "workflows"
        / "controlled-account-acceptance.yml"
    ).read_text(encoding="utf-8")
    triggers = workflow.split("permissions:", 1)[0]

    assert "workflow_dispatch:" in triggers
    assert "push:" not in triggers
    assert "schedule:" not in triggers
    assert "github.event_name == 'workflow_dispatch'" in workflow
    assert "github.actor == 'Mamoussa1966'" in workflow
    assert "environment: acceptance-readonly" in workflow


def test_worker_source_revision_is_recorded_separately_from_production_build_commit() -> None:
    workflow = (
        Path(__file__).resolve().parents[1]
        / ".github"
        / "workflows"
        / "controlled-account-acceptance.yml"
    ).read_text(encoding="utf-8")

    assert 'worker_source_path = "cloudflare/ai-council-cloudflare-canary"' in workflow
    assert '"/commits?path=" + worker_source_path' in workflow
    assert '"/commits/" + target_production_sha + "/check-runs?per_page=100"' in workflow
    assert "expected_commit=target_production_sha" in workflow
    assert 'report["cloudflare"]["target_production_sha"] = target_production_sha' in workflow
    assert 'report["cloudflare"]["build_check_worker_source_commit_sha"] = target_worker_source_sha' in workflow


def test_worker_source_mapping_waits_for_the_build_to_reach_active_traffic() -> None:
    workflow = (
        Path(__file__).resolve().parents[1]
        / ".github"
        / "workflows"
        / "controlled-account-acceptance.yml"
    ).read_text(encoding="utf-8")

    assert "mapping_max_attempts = 19" in workflow
    assert "time.sleep(10)" in workflow
    assert "timeout=8" in workflow
    assert 'if source_mapping.get("status") == "PASS":' in workflow


def test_billable_usage_v1_fallback_is_read_only_and_primary_when_v2_is_restricted() -> None:
    workflow = (
        Path(__file__).resolve().parents[1]
        / ".github"
        / "workflows"
        / "controlled-account-acceptance.yml"
    ).read_text(encoding="utf-8")

    assert 'root + "/billable-usage/info"' in workflow
    assert 'root + "/billable-usage"' in workflow
    assert "summarize_billable_usage_v1_info" in workflow
    assert "summarize_billable_usage_v1" in workflow
    assert 'report["cloudflare"]["billable_usage_v1_summary"] = v1_summary' in workflow
    assert "report[\"cloudflare\"][\"billable_usage_v2_error_codes\"]" in workflow


def test_billable_usage_v2_uses_only_fixed_read_only_query_metrics() -> None:
    workflow = (
        Path(__file__).resolve().parents[1]
        / ".github"
        / "workflows"
        / "controlled-account-acceptance.yml"
    ).read_text(encoding="utf-8")

    assert workflow.count('post_json_diagnostic(\n                  root + "/billable/usage"') == 2
    assert '"Metric": "usage"' in workflow
    assert '"Metric": "cost"' in workflow
    assert '"Granularity": "DAILY"' in workflow
    assert '"TimePeriod": usage_time_period' in workflow
    assert '"cloudflare_billable_usage_post_is_read_only": True' in workflow
    assert 'usage_url = root + "/billable/usage?from="' not in workflow
    assert "graphql_mutations_used" in workflow


def test_controlled_account_inline_readonly_report_script_is_valid_python() -> None:
    import ast
    import textwrap

    workflow = (
        Path(__file__).resolve().parents[1]
        / ".github"
        / "workflows"
        / "controlled-account-acceptance.yml"
    ).read_text(encoding="utf-8")
    step = workflow.split(
        "- name: Read allowlisted account settings and create a sanitized report",
        1,
    )[1]
    heredoc = "          python - <<'PY'\n"
    assert heredoc in step
    source = step.split(heredoc, 1)[1].split("\n          PY\n", 1)[0]
    ast.parse(textwrap.dedent(source))


def test_github_json_array_is_opted_in_only_for_worker_source_history() -> None:
    workflow = (
        Path(__file__).resolve().parents[1]
        / ".github"
        / "workflows"
        / "controlled-account-acceptance.yml"
    ).read_text(encoding="utf-8")

    assert "def get_json(url, token, agent, *, allow_list=False, timeout=25):" in workflow
    assert "allow_list=True" in workflow
    assert "or (allow_list and isinstance(value, list))" in workflow


def test_billable_cost_query_preserves_native_currency_breakdown() -> None:
    workflow = (
        Path(__file__).resolve().parents[1]
        / ".github"
        / "workflows"
        / "controlled-account-acceptance.yml"
    ).read_text(encoding="utf-8")
    cost_block = workflow.split('cost_payload = {', 1)[1].split('}', 1)[0]
    assert '"Metric": "cost"' in cost_block
    assert '"TimePeriod": usage_time_period' in cost_block
    assert '"Granularity"' not in cost_block



def test_active_worker_deployment_is_read_after_production_ref_and_not_pre_gated_by_empty_placeholder() -> None:
    workflow = (
        Path(__file__).resolve().parents[1]
        / ".github"
        / "workflows"
        / "controlled-account-acceptance.yml"
    ).read_text(encoding="utf-8")

    assert "active_versions_for_builds = []" in workflow
    assert 'deployments_url = (' in workflow
    assert "mapping_max_attempts = 19" in workflow
    assert "if not active_versions_for_builds:" not in workflow
    assert 'report["cloudflare"]["deployments_http_status"] = deploy_status' in workflow
    assert "summarize_active_versions_from_cloudflare_check_runs(" in workflow
