from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_runtime_report_distinguishes_script_execution_from_process_birth():
    source = (ROOT / "main.py").read_text(encoding="utf-8")

    assert "app_script_execution_started_at_utc" in source
    assert "datetime.now(timezone.utc)" in source
    assert "app_script_execution_started_at_utc = (" in source
    assert '"app_script_execution_started_at_utc": (' in source
    assert 'runtime_attestation["app_script_execution_started_at_utc"]' in source
    assert "process_started_at_utc" in source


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
