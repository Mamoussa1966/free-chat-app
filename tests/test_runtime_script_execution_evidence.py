from pathlib import Path
import json

import main

ROOT = Path(__file__).resolve().parents[1]


def test_runtime_report_distinguishes_script_execution_from_process_birth():
    source = (ROOT / "main.py").read_text(encoding="utf-8")

    assert "app_script_execution_started_at_utc" in source
    assert "first_app_script_execution_started_at_utc" in source
    assert "first_script_entry_at_utc" in source
    assert "datetime.now(timezone.utc)" in source
    assert "app_script_execution_started_at_utc = (" in source
    assert '"app_script_execution_started_at_utc": app_started_at_utc or "NOT_PROVEN"' in source
    assert 'runtime_attestation["app_script_execution_started_at_utc"]' in source
    assert "process_started_at_utc" in source
    assert "_MAIN_MODULE_IMPORT_STARTED_MONOTONIC" in source
    assert "_MAIN_MODULE_IMPORT_DURATION_SECONDS" in source
    assert "_MAIN_MODULE_READY_MONOTONIC" in source
    assert "startup_process_to_module_import_seconds" in source
    assert "startup_module_import_seconds" in source
    assert "startup_module_definition_seconds" in source
    assert "startup_process_to_run_app_seconds" in source


def test_main_room_ui_revision_is_exposed_in_public_runtime_and_authenticated_dom():
    main_source = (ROOT / "main.py").read_text(encoding="utf-8")
    identity_source = (ROOT / "public_runtime_identity.py").read_text(encoding="utf-8")
    verifier_source = (ROOT / ".github/scripts/verify_hosted_streamlit_runtime_sha.py").read_text(encoding="utf-8")
    revision = "council-main-room-v4-20261216"

    assert f'MAIN_ROOM_UI_REVISION = "{revision}"' in identity_source
    assert '"main_room_ui_revision": MAIN_ROOM_UI_REVISION' in identity_source
    assert 'payload.get("main_room_ui_revision")' in verifier_source
    assert 'report["main_room_ui_revision"] == MAIN_ROOM_UI_REVISION' in verifier_source

    global_shell_start = main_source.index("def _render_global_shell_policy()")
    global_shell_end = main_source.index("\ndef run_app()", global_shell_start)
    global_shell = main_source[global_shell_start:global_shell_end]
    marker = "id='ai-council-main-room-ui-revision' data-revision='{MAIN_ROOM_UI_REVISION}' hidden"
    assert marker in global_shell
    assert "st.markdown(" in global_shell
    assert "unsafe_allow_html=True" in global_shell

    run_app = main_source[main_source.index("def run_app() -> None:"):]
    global_policy_render = run_app.index("_render_global_shell_policy()")
    auth_gate = run_app.index("auth_gate = ensure_supabase_auth(st)")
    shell_render = run_app.index("_render_main_room_shell()")
    room_title = run_app.index('st.title("غرفة المجلس")', shell_render)
    assert global_policy_render < auth_gate < shell_render < room_title
    assert "st.markdown(" not in run_app[:shell_render]



def test_public_runtime_identity_uses_read_only_github_token_only_for_github_api():
    verifier = (ROOT / ".github/scripts/verify_hosted_streamlit_runtime_sha.py").read_text(encoding="utf-8")
    workflow = (ROOT / ".github/workflows/android-native-streamlit-origin.yml").read_text(encoding="utf-8")

    assert 'if url.startswith("https://api.github.com/"):' in verifier
    assert 'token = os.environ.get("GITHUB_TOKEN", "").strip()' in verifier
    assert 'headers["Authorization"] = f"Bearer {token}"' in verifier
    assert 'headers["X-GitHub-Api-Version"] = "2022-11-28"' in verifier

    live_step = workflow.split(
        "- name: Wait for Streamlit deployment and verify live Git HEAD plus source bundle",
        1,
    )[1]
    assert "GITHUB_TOKEN: ${{ github.token }}" in live_step
    assert "permissions:\n  contents: read" in workflow

def _runtime_identity_diagnostic_payload():
    return main._build_runtime_diagnostics_payload(
        runtime_commit="a" * 40,
        runtime_commit_source="git_rev_parse_HEAD",
        runtime_commit_proven=True,
        process_diagnostic="process-start-time: test",
        release_identity={
            "gate": "PASS",
            "observed": {"provider_core": "test-provider-core"},
            "runtime_matches_frozen_identity": True,
        },
        runtime_attestation={
            "observed_git_commit_sha": "a" * 40,
            "observed_git_commit_source": "git_rev_parse_HEAD",
            "source_bundle_complete": True,
            "source_bundle_sha256": "d" * 64,
            "app_script_execution_started_at_utc": "2026-12-19T00:00:04Z",
            "process_started_at_utc": "2026-12-19T00:00:00Z",
            "main_module_import_started_at_utc": "2026-12-19T00:00:01Z",
            "main_module_import_completed_at_utc": "2026-12-19T00:00:02Z",
            "main_module_import_duration_seconds": 1.0,
            "main_module_definition_duration_seconds": 1.5,
            "main_module_ready_at_utc": "2026-12-19T00:00:03Z",
            "startup_phase_metrics": {
                "schema": "ai-council-startup-phase-telemetry/v2",
                "script_run_count": 1,
                "first_script_entry_at_utc": "2026-12-19T00:00:04Z",
                "first_module_ready_to_app_seconds": 1.0,
                "phases": {},
            },
        },
    )


def test_authenticated_runtime_copy_report_includes_probe_module_digest():
    from unittest.mock import patch

    probe_identity = {
        "schema": "ai-council-public-runtime-identity/v1",
        "observed_git_commit_sha": "a" * 40,
        "observed_git_commit_source": "git_rev_parse_HEAD",
        "source_bundle_complete": True,
        "source_bundle_sha256": "b" * 64,
        "public_runtime_probe_module_sha256": "c" * 64,
        "result": "PASS",
    }
    with patch("main.build_public_runtime_identity", return_value=probe_identity):
        payload = _runtime_identity_diagnostic_payload()

    marker = "Runtime source identity JSON: "
    assert marker in payload
    identity = json.loads(payload.split(marker, 1)[1])
    assert identity["source_bundle_complete"] is True
    assert identity["public_runtime_probe_schema"] == "ai-council-public-runtime-identity/v1"
    assert identity["public_runtime_probe_result"] == "PASS"
    assert identity["public_runtime_probe_matches_runtime_attestation"] is True
    assert identity["public_runtime_probe_module_sha256"] == "c" * 64
    assert identity["public_runtime_probe_source_bundle_sha256"] == "b" * 64
    assert identity["startup_process_to_module_import_seconds"] == 1.0
    assert identity["startup_module_import_seconds"] == 1.0
    assert identity["startup_module_definition_seconds"] == 1.5
    assert identity["first_app_script_execution_started_at_utc"] == "2026-12-19T00:00:04Z"
    assert identity["startup_module_ready_to_run_app_seconds"] == 1.0
    assert identity["startup_process_to_run_app_seconds"] == 4.0
    # Preserve the legacy HOTFIX164.30 digest's existing meaning and value.
    assert identity["source_bundle_sha256"] == "d" * 64


def test_multi_run_report_uses_first_script_entry_for_startup_elapsed_time():
    from unittest.mock import patch

    attestation = {
        "observed_git_commit_sha": "a" * 40,
        "observed_git_commit_source": "git_rev_parse_HEAD",
        "source_bundle_complete": True,
        "source_bundle_sha256": "d" * 64,
        "process_started_at_utc": "2026-12-21T18:00:00Z",
        "main_module_ready_at_utc": "2026-12-21T18:00:10Z",
        "app_script_execution_started_at_utc": "2026-12-21T18:01:29Z",
        "startup_phase_metrics": {
            "schema": "ai-council-startup-phase-telemetry/v2",
            "script_run_count": 2,
            "first_script_entry_at_utc": "2026-12-21T18:00:10.250Z",
            "first_module_ready_to_app_seconds": 0.25,
            "phases": {},
        },
    }
    with patch(
        "main.build_public_runtime_identity",
        return_value={
            "schema": "ai-council-public-runtime-identity/v1",
            "observed_git_commit_sha": "a" * 40,
            "observed_git_commit_source": "git_rev_parse_HEAD",
            "source_bundle_complete": True,
            "source_bundle_sha256": "b" * 64,
            "public_runtime_probe_module_sha256": "c" * 64,
            "result": "PASS",
        },
    ):
        payload = main._build_runtime_diagnostics_payload(
            runtime_commit="a" * 40,
            runtime_commit_source="git_rev_parse_HEAD",
            runtime_commit_proven=True,
            process_diagnostic="process-start-time: test",
            release_identity={
                "gate": "PASS",
                "observed": {"provider_core": "test"},
                "runtime_matches_frozen_identity": True,
            },
            runtime_attestation=attestation,
        )
    identity = json.loads(payload.split("Runtime source identity JSON: ", 1)[1])
    assert identity["app_script_execution_started_at_utc"] == "2026-12-21T18:01:29Z"
    assert identity["first_app_script_execution_started_at_utc"] == "2026-12-21T18:00:10.250Z"
    assert identity["startup_module_ready_to_run_app_seconds"] == 0.25
    assert identity["startup_process_to_run_app_seconds"] == 10.25


def test_authenticated_runtime_copy_report_fails_closed_when_probe_digest_is_unavailable():
    from unittest.mock import patch

    with patch(
        "main.build_public_runtime_identity",
        side_effect=OSError("private filesystem detail must not be exported"),
    ):
        payload = _runtime_identity_diagnostic_payload()

    marker = "Runtime source identity JSON: "
    identity = json.loads(payload.split(marker, 1)[1])
    assert identity["source_bundle_complete"] is True
    assert identity["public_runtime_probe_result"] == "NOT_PROVEN"
    assert identity["public_runtime_probe_matches_runtime_attestation"] is False
    assert identity["public_runtime_probe_module_sha256"] == "NOT_PROVEN"
    assert identity["public_runtime_probe_source_bundle_sha256"] == "NOT_PROVEN"
    assert "private filesystem detail" not in payload

def test_live_runtime_identity_workflow_watches_both_supabase_auth_modules():
    workflow = (
        ROOT / ".github/workflows/android-native-streamlit-origin.yml"
    ).read_text(encoding="utf-8")

    pull_request_paths = workflow.split("  pull_request:", 1)[1].split(
        "  push:", 1
    )[0]
    push_paths = workflow.split("  push:", 1)[1].split(
        "\npermissions:", 1
    )[0]

    # Runtime identity is relevant to both the Streamlit/Auth bridge and the
    # lower-level Auth transport. A change to either must schedule the live
    # deployment identity check after a protected Production push.
    for paths in (pull_request_paths, push_paths):
        assert '"supabase_streamlit_auth.py"' in paths
        assert '"supabase_auth.py"' in paths
        assert '"tests/test_runtime_script_execution_evidence.py"' in paths

def _load_hosted_runtime_probe_module():
    import importlib.util

    source = ROOT / ".github" / "scripts" / "verify_hosted_streamlit_runtime_sha.py"
    spec = importlib.util.spec_from_file_location(
        "ai_council_hosted_runtime_probe_test", source
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_hosted_runtime_probe_reports_navigation_timeout_without_page_details():
    module = _load_hosted_runtime_probe_module()
    timeout_error = type("TimeoutError", (Exception,), {})

    class Page:
        def goto(self, *args, **kwargs):
            raise timeout_error("private URL or page detail")

    try:
        module.read_runtime_probe(Page())
    except RuntimeError as exc:
        assert str(exc) == "RUNTIME_PROBE_NAVIGATION_TIMEOUT"
    else:
        raise AssertionError("Expected a navigation timeout to be classified.")


def test_hosted_runtime_probe_reports_schema_timeout_without_page_details():
    module = _load_hosted_runtime_probe_module()
    timeout_error = type("TimeoutError", (Exception,), {})

    class Locator:
        def wait_for(self, *args, **kwargs):
            raise timeout_error("private page content")

    class Page:
        def goto(self, *args, **kwargs):
            return None

        def get_by_text(self, *args, **kwargs):
            return Locator()

    try:
        module.read_runtime_probe(Page())
    except RuntimeError as exc:
        assert str(exc) == "RUNTIME_PROBE_SCHEMA_TIMEOUT"
    else:
        raise AssertionError("Expected a schema visibility timeout to be classified.")


def test_hosted_runtime_probe_reports_code_block_timeout_without_content():
    module = _load_hosted_runtime_probe_module()
    timeout_error = type("TimeoutError", (Exception,), {})

    class LastLocator:
        def inner_text(self, *args, **kwargs):
            raise timeout_error("private response body")

    class Locator:
        last = LastLocator()

        def wait_for(self, *args, **kwargs):
            return None

    class Page:
        def goto(self, *args, **kwargs):
            return None

        def get_by_text(self, *args, **kwargs):
            return Locator()

        def locator(self, *args, **kwargs):
            return Locator()

    try:
        module.read_runtime_probe(Page())
    except RuntimeError as exc:
        assert str(exc) == "RUNTIME_PROBE_CODE_BLOCK_TIMEOUT"
    else:
        raise AssertionError("Expected a code-block timeout to be classified.")


def test_hosted_runtime_probe_rejects_invalid_json_with_fixed_code():
    module = _load_hosted_runtime_probe_module()

    class LastLocator:
        def inner_text(self, *args, **kwargs):
            return "not-json"

    class Locator:
        last = LastLocator()

        def wait_for(self, *args, **kwargs):
            return None

    class Page:
        def goto(self, *args, **kwargs):
            return None

        def get_by_text(self, *args, **kwargs):
            return Locator()

        def locator(self, *args, **kwargs):
            return Locator()

    try:
        module.read_runtime_probe(Page())
    except RuntimeError as exc:
        assert str(exc) == "RUNTIME_PROBE_JSON_INVALID"
    else:
        raise AssertionError("Expected invalid probe JSON to be rejected.")


def test_hosted_runtime_failure_export_never_includes_exception_message():
    module = _load_hosted_runtime_probe_module()
    sensitive_detail = "private response token or query string"
    assert module._safe_probe_failure_code(RuntimeError(sensitive_detail)) == "RuntimeError"
    assert module._safe_probe_failure_code(
        RuntimeError("RUNTIME_PROBE_SCHEMA_TIMEOUT")
    ) == "RUNTIME_PROBE_SCHEMA_TIMEOUT"


def test_hosted_runtime_probe_returns_valid_public_payload():
    module = _load_hosted_runtime_probe_module()
    expected = {"schema": module.PROBE_SCHEMA, "result": "PASS"}

    class LastLocator:
        def inner_text(self, *args, **kwargs):
            return json.dumps(expected)

    class Locator:
        last = LastLocator()

        def wait_for(self, *args, **kwargs):
            return None

    class Page:
        def goto(self, *args, **kwargs):
            return None

        def get_by_text(self, *args, **kwargs):
            return Locator()

        def locator(self, *args, **kwargs):
            return Locator()

    assert module.read_runtime_probe(Page()) == expected


def test_hosted_runtime_probe_rejects_non_object_json_payload():
    module = _load_hosted_runtime_probe_module()

    class LastLocator:
        def inner_text(self, *args, **kwargs):
            return json.dumps(["not", "an", "object"])

    class Locator:
        last = LastLocator()

        def wait_for(self, *args, **kwargs):
            return None

    class Page:
        def goto(self, *args, **kwargs):
            return None

        def get_by_text(self, *args, **kwargs):
            return Locator()

        def locator(self, *args, **kwargs):
            return Locator()

    try:
        module.read_runtime_probe(Page())
    except RuntimeError as exc:
        assert str(exc) == "RUNTIME_PROBE_PAYLOAD_INVALID"
    else:
        raise AssertionError("Expected a non-object payload to be rejected.")

def test_hosted_runtime_probe_reuses_one_page_after_schema_timeouts():
    module = _load_hosted_runtime_probe_module()
    timeout_error = type("TimeoutError", (Exception,), {})
    expected = {"schema": module.PROBE_SCHEMA, "result": "PASS"}

    class Locator:
        last = None

        def __init__(self):
            self.wait_calls = 0
            self.last = self

        def wait_for(self, *args, **kwargs):
            self.wait_calls += 1
            if self.wait_calls < 3:
                raise timeout_error("private page content")

        def inner_text(self, *args, **kwargs):
            return json.dumps(expected)

    class Page:
        def __init__(self):
            self.goto_calls = 0
            self.locator_instance = Locator()

        def goto(self, *args, **kwargs):
            self.goto_calls += 1

        def get_by_text(self, *args, **kwargs):
            return self.locator_instance

        def locator(self, *args, **kwargs):
            return self.locator_instance

    page = Page()
    attempts = {"count": 0}
    payload = module.read_runtime_probe_until_available(
        page,
        deadline=module.time.monotonic() + 5,
        on_attempt=lambda: attempts.__setitem__("count", attempts["count"] + 1),
        sleep_fn=lambda _seconds: None,
    )

    assert payload == expected
    assert page.goto_calls == 1
    assert page.locator_instance.wait_calls == 3
    assert attempts["count"] == 3


def test_hosted_runtime_probe_retries_navigation_on_same_page():
    module = _load_hosted_runtime_probe_module()
    timeout_error = type("TimeoutError", (Exception,), {})
    expected = {"schema": module.PROBE_SCHEMA, "result": "PASS"}

    class Locator:
        last = None

        def __init__(self):
            self.wait_calls = 0
            self.last = self

        def wait_for(self, *args, **kwargs):
            self.wait_calls += 1

        def inner_text(self, *args, **kwargs):
            return json.dumps(expected)

    class Page:
        def __init__(self):
            self.goto_calls = 0
            self.locator_instance = Locator()

        def goto(self, *args, **kwargs):
            self.goto_calls += 1
            if self.goto_calls == 1:
                raise timeout_error("private URL detail")

        def get_by_text(self, *args, **kwargs):
            return self.locator_instance

        def locator(self, *args, **kwargs):
            return self.locator_instance

    page = Page()
    attempts = {"count": 0}
    payload = module.read_runtime_probe_until_available(
        page,
        deadline=module.time.monotonic() + 5,
        on_attempt=lambda: attempts.__setitem__("count", attempts["count"] + 1),
        sleep_fn=lambda _seconds: None,
    )

    assert payload == expected
    assert page.goto_calls == 2
    assert page.locator_instance.wait_calls == 1
    assert attempts["count"] == 2

def test_hosted_runtime_probe_keeps_browser_context_open_outside_retry_loop():
    source = (
        ROOT / ".github" / "scripts" / "verify_hosted_streamlit_runtime_sha.py"
    ).read_text(encoding="utf-8")
    context_creation = source.index("context = browser.new_context(")
    retry_loop = source.index("while time.monotonic() < deadline:", context_creation)
    context_close = source.index("context.close()", retry_loop)

    assert source.count("context = browser.new_context(") == 1
    assert context_creation < retry_loop < context_close
