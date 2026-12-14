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

    marker = 'id=\\'ai-council-main-room-ui-revision\\' data-revision=\\'{MAIN_ROOM_UI_REVISION}\\' hidden'
    assert marker in main_source
    auth_gate = main_source.index("auth_gate = ensure_supabase_auth(st)")
    marker_position = main_source.index("ai-council-main-room-ui-revision")
    room_title = main_source.index('st.title("غرفة المجلس")', marker_position)
    assert auth_gate < marker_position < room_title
