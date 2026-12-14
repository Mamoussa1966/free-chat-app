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
    revision = "council-main-room-v2-20261214"

    assert f'MAIN_ROOM_UI_REVISION = "{revision}"' in identity_source
    assert '"main_room_ui_revision": MAIN_ROOM_UI_REVISION' in identity_source
    assert 'payload.get("main_room_ui_revision")' in verifier_source
    assert 'report["main_room_ui_revision"] == MAIN_ROOM_UI_REVISION' in verifier_source

    shell_start = main_source.index("def _render_main_room_shell()")
    shell_end = main_source.index("def _active_chat_without_initialization()", shell_start)
    shell = main_source[shell_start:shell_end]
    marker = "id='ai-council-main-room-ui-revision' data-revision='{MAIN_ROOM_UI_REVISION}' hidden"
    assert marker in shell

    run_app = main_source[main_source.index("def run_app() -> None:"):]
    auth_gate = run_app.index("auth_gate = ensure_supabase_auth(st)")
    shell_render = run_app.index("_render_main_room_shell()")
    room_title = run_app.index('st.title("غرفة المجلس")', shell_render)
    assert auth_gate < shell_render < room_title
    assert "st.markdown(" not in run_app[:shell_render]
