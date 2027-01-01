from __future__ import annotations

import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
from datetime import datetime, timezone

import hotfix16430_deployment_attestation as deployment_attestation
from hotfix16430_deployment_attestation import (
    SOURCE_FILES,
    V26_3_MODULE_FILES,
    _linux_process_started_at_utc,
    compute_source_bundle,
    compute_v26_3_module_fingerprints,
    get_supabase_auth_enabled_setting_status,
    build_runtime_deployment_attestation,
    runtime_attestation_matches_current_checkout,
)
from public_runtime_identity import COUNCIL_RUNTIME_FILES, build_public_runtime_identity

ROOT = Path(__file__).resolve().parents[1]


def test_runtime_attestation_contains_all_required_source_hashes_and_no_secrets():
    report = build_runtime_deployment_attestation(ROOT)
    assert report["schema"] == "hotfix164.30-deployment-source-attestation/v1"
    assert report["repository"] == "Mamoussa1966/free-chat-app"
    assert report["application_release_identity"].startswith("HOTFIX164.30 ")
    assert report["provider_core_identity"] == (ROOT / "VERSION.txt").read_text(encoding="utf-8").strip()
    assert report["source_bundle_complete"] is True
    assert report["missing_source_files"] == []
    assert set(report["source_file_sha256"]) == set(SOURCE_FILES)
    assert len(report["source_bundle_sha256"]) == 64
    assert report["raw_payload_exported"] is False
    assert report["secrets_exported"] is False
    assert report["process_start_time_status"] in {"PASS", "NOT_PROVEN"}
    if report["process_start_time_status"] == "PASS":
        assert report["process_id"] > 0
        started = datetime.fromisoformat(report["process_started_at_utc"].replace("Z", "+00:00"))
        generated = datetime.fromisoformat(report["generated_at_utc"])
        assert started.tzinfo is not None
        assert started <= generated.replace(tzinfo=timezone.utc)
        assert report["process_started_at_source"] == "linux_procfs"
        assert report["process_uptime_seconds_at_attestation"] >= 0
    serialized = json.dumps(report, sort_keys=True)
    assert "API_KEY" not in serialized
    assert "payload_json" not in serialized


def test_source_bundle_is_deterministic_and_changes_when_required_file_changes(tmp_path):
    root = tmp_path
    for rel in SOURCE_FILES:
        file = root / rel
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text("stable:" + rel, encoding="utf-8")
    first = compute_source_bundle(root)
    second = compute_source_bundle(root)
    assert first == second
    assert first["source_bundle_complete"] is True
    assert len(first["source_bundle_sha256"]) == 64
    (root / "main.py").write_text("tampered source", encoding="utf-8")
    changed = compute_source_bundle(root)
    assert changed["source_bundle_sha256"] != first["source_bundle_sha256"]
    assert changed["source_file_sha256"]["main.py"] == hashlib.sha256(b"tampered source").hexdigest()



def test_runtime_attestation_refreshes_when_git_head_changes_without_pid_change(tmp_path, monkeypatch):
    for rel in SOURCE_FILES:
        file = tmp_path / rel
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text("stable:" + rel, encoding="utf-8")

    current_sha = "b" * 40
    monkeypatch.setattr(
        deployment_attestation,
        "_commit_from_git",
        lambda root: (current_sha, "git_rev_parse_HEAD"),
    )
    bundle = compute_source_bundle(tmp_path)
    attestation = {
        "process_id": 1234,
        "process_start_time_status": "PASS",
        "process_started_at_utc": "2026-12-14T08:00:00.000Z",
        "observed_git_commit_sha": current_sha,
        "observed_git_commit_source": "git_rev_parse_HEAD",
        "source_bundle_sha256": bundle["source_bundle_sha256"],
    }

    # Same process and complete source bundle are not enough when checkout HEAD moved.
    assert runtime_attestation_matches_current_checkout(attestation, tmp_path, process_id=1234)
    attestation["observed_git_commit_sha"] = "a" * 40
    assert not runtime_attestation_matches_current_checkout(attestation, tmp_path, process_id=1234)


def test_runtime_attestation_refreshes_when_source_bundle_changes_without_pid_or_head_change(tmp_path, monkeypatch):
    for rel in SOURCE_FILES:
        file = tmp_path / rel
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text("stable:" + rel, encoding="utf-8")

    current_sha = "c" * 40
    monkeypatch.setattr(
        deployment_attestation,
        "_commit_from_git",
        lambda root: (current_sha, "git_rev_parse_HEAD"),
    )
    old_bundle = compute_source_bundle(tmp_path)
    attestation = {
        "process_id": 1234,
        "process_start_time_status": "PASS",
        "process_started_at_utc": "2026-12-14T08:00:00.000Z",
        "observed_git_commit_sha": current_sha,
        "observed_git_commit_source": "git_rev_parse_HEAD",
        "source_bundle_sha256": old_bundle["source_bundle_sha256"],
    }
    assert runtime_attestation_matches_current_checkout(attestation, tmp_path, process_id=1234)

    (tmp_path / "main.py").write_text("new checked-out source", encoding="utf-8")
    assert not runtime_attestation_matches_current_checkout(attestation, tmp_path, process_id=1234)
    assert not runtime_attestation_matches_current_checkout(attestation, tmp_path, process_id=4321)


def test_source_bundle_missing_file_fails_closed(tmp_path):
    for rel in SOURCE_FILES[:-1]:
        file = tmp_path / rel
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text("x", encoding="utf-8")
    result = compute_source_bundle(tmp_path)
    assert result["source_bundle_complete"] is False
    assert result["source_bundle_sha256"] == "NOT_PROVEN"
    assert SOURCE_FILES[-1] in result["missing_source_files"]


def test_independent_deployment_gate_fails_closed_when_commit_attestation_is_missing(tmp_path):
    import importlib.util
    gate_path = ROOT / "HOTFIX164.30_DEPLOYMENT_COMMIT_GATE.py"
    spec = importlib.util.spec_from_file_location("hotfix16430_deployment_gate_test", gate_path)
    gate = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(gate)
    evidence = tmp_path / "evidence.json"
    manifest = tmp_path / "manifest.json"
    archive = tmp_path / "candidate.zip"
    checksum = tmp_path / "candidate.zip.sha256"
    evidence.write_text("{}", encoding="utf-8")
    manifest.write_text("{}", encoding="utf-8")
    archive.write_bytes(b"not a zip")
    checksum.write_text("invalid\n", encoding="utf-8")
    result = gate.verify(evidence, manifest, archive, checksum, "a" * 40, "a" * 40)
    assert result["status"] == "NOT_PROVEN"
    assert "DEPLOYMENT_ATTESTATION_MISSING" in result["errors"]
    assert result["live_final_closure_proven"] is False



def test_linux_process_start_time_uses_procfs_start_ticks_not_attestation_clock(tmp_path):
    proc = tmp_path
    (proc / "self").mkdir(parents=True)
    # After the final ')' in comm: field 3 state, fields 4..21, then
    # field 22 starttime at token index 19.
    tokens = ["S"] + ["0"] * 18 + ["500"]
    (proc / "self" / "stat").write_text("4321 (streamlit python worker) " + " ".join(tokens), encoding="ascii")
    (proc / "uptime").write_text("1000.00 2500.00\n", encoding="ascii")

    started = _linux_process_started_at_utc(
        proc,
        wall_clock_seconds=1_700_000_000.0,
        clock_ticks=100,
    )

    assert started == datetime.fromtimestamp(1_699_999_005.0, timezone.utc)


def test_linux_process_start_time_fails_closed_when_procfs_is_incomplete(tmp_path):
    (tmp_path / "self").mkdir(parents=True)
    (tmp_path / "self" / "stat").write_text("123 (streamlit) S 0 0", encoding="ascii")

    assert _linux_process_started_at_utc(
        tmp_path,
        wall_clock_seconds=1_700_000_000.0,
        clock_ticks=100,
    ) is None

def test_conversation_history_helper_is_in_the_runtime_source_fingerprint_contract():
    assert V26_3_MODULE_FILES["conversation_history"] == "conversation_history.py"
    assert (ROOT / V26_3_MODULE_FILES["conversation_history"]).is_file()


def test_auditor_seat_is_bound_to_both_runtime_source_fingerprint_contracts():
    assert V26_3_MODULE_FILES["council_auditor_seat"] == "council_auditor_seat.py"
    assert COUNCIL_RUNTIME_FILES["council_auditor_seat"] == "council_auditor_seat.py"
    assert (ROOT / "council_auditor_seat.py").is_file()


def test_v26_3_fingerprints_bind_imported_modules_to_exact_checkout_files(tmp_path):
    from types import SimpleNamespace

    loaded = {}
    expected_hashes = {}
    for module_name, relative_path in V26_3_MODULE_FILES.items():
        source = tmp_path / relative_path
        source.parent.mkdir(parents=True, exist_ok=True)
        payload = ("module:" + module_name).encode("utf-8")
        source.write_bytes(payload)
        expected_hashes[module_name] = hashlib.sha256(payload).hexdigest()
        loaded[module_name] = SimpleNamespace(__file__=str(source))

    result = compute_v26_3_module_fingerprints(tmp_path, loaded)
    assert result["status"] == "PASS"
    assert set(result["modules"]) == set(V26_3_MODULE_FILES)
    for module_name, expected in expected_hashes.items():
        row = result["modules"][module_name]
        assert row["module_loaded"] is True
        assert row["module_origin_matches_deployment_checkout"] is True
        assert row["source_file_sha256"] == expected
        assert row["status"] == "PASS"


def test_v26_3_fingerprints_fail_closed_for_missing_or_external_module(tmp_path):
    from types import SimpleNamespace

    loaded = {}
    module_name, relative_path = next(iter(V26_3_MODULE_FILES.items()))
    external = tmp_path / "external.py"
    external.write_text("not the deployment checkout", encoding="utf-8")
    loaded[module_name] = SimpleNamespace(__file__=str(external))

    result = compute_v26_3_module_fingerprints(tmp_path, loaded)
    assert result["status"] == "NOT_PROVEN"
    assert result["modules"][module_name]["source_file_sha256"] == "NOT_PROVEN"


def test_supabase_auth_enabled_status_is_boolean_only_and_fails_closed():
    assert get_supabase_auth_enabled_setting_status(
        {"SUPABASE_AUTH_ENABLED": "true"}, {}
    ) == "ENABLED"
    assert get_supabase_auth_enabled_setting_status(
        {"SUPABASE_AUTH_ENABLED": "0"}, {}
    ) == "DISABLED"
    assert get_supabase_auth_enabled_setting_status(
        {}, {"SUPABASE_AUTH_ENABLED": "yes"}
    ) == "ENABLED"
    assert get_supabase_auth_enabled_setting_status({}, {}) == "UNSET"


def test_runtime_attestation_exposes_only_sanitized_v26_3_and_auth_statuses():
    report = build_runtime_deployment_attestation(ROOT, loaded_modules={})
    assert report["v26_3_loaded_module_fingerprint_status"] == "NOT_PROVEN"
    assert set(report["v26_3_loaded_module_fingerprints"]) == set(V26_3_MODULE_FILES)
    assert report["supabase_auth_enabled_setting_status"] in {
        "ENABLED", "DISABLED", "UNSET", "UNKNOWN"
    }
    serialized = json.dumps(report, sort_keys=True)
    assert "SUPABASE_AUTH_ENABLED" not in serialized
    assert "secret-value" not in serialized



def test_public_runtime_identity_exposes_only_allowlisted_source_metadata(tmp_path, monkeypatch):
    for rel in SOURCE_FILES:
        target = tmp_path / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("public-probe:" + rel, encoding="utf-8")
    (tmp_path / "public_runtime_identity.py").write_text("probe module", encoding="utf-8")
    loaded_modules = {}
    for module_name, relative_path in COUNCIL_RUNTIME_FILES.items():
        target = tmp_path / relative_path
        target.write_text("loaded module:" + relative_path, encoding="utf-8")
        loaded_modules[module_name] = SimpleNamespace(__file__=str(target))

    production_sha = "d" * 40
    monkeypatch.setattr(
        deployment_attestation,
        "_commit_from_git",
        lambda root: (production_sha, "git_rev_parse_HEAD"),
    )

    report = build_public_runtime_identity(tmp_path, loaded_modules=loaded_modules)
    assert report["schema"] == "ai-council-public-runtime-identity/v1"
    assert report["repository"] == "Mamoussa1966/free-chat-app"
    assert report["main_room_ui_revision"] == "council-main-room-v4-20261216"
    assert report["expected_deployment_branch"] == "gitops-v0.4-final"
    assert report["observed_git_commit_sha"] == production_sha
    assert report["observed_git_commit_source"] == "git_rev_parse_HEAD"
    assert report["source_bundle_complete"] is True
    assert len(report["source_bundle_sha256"]) == 64
    assert len(report["public_runtime_probe_module_sha256"]) == 64
    assert report["council_runtime_modules_complete"] is True
    assert set(report["council_runtime_module_sha256"]) == set(COUNCIL_RUNTIME_FILES)
    assert all(len(value) == 64 for value in report["council_runtime_module_sha256"].values())
    assert len(report["council_runtime_bundle_sha256"]) == 64
    assert report["result"] == "PASS"
    assert set(report) == {
        "schema", "main_room_ui_revision", "repository", "expected_deployment_branch", "generated_at_utc",
        "observed_git_commit_sha", "observed_git_commit_source",
        "source_bundle_sha256", "source_bundle_complete",
        "public_runtime_probe_module_sha256", "council_runtime_modules_complete",
        "council_runtime_module_sha256", "council_runtime_bundle_sha256", "result",
    }
    serialized = json.dumps(report, sort_keys=True)
    for forbidden in ("process_id", "process_started_at", "SUPABASE", "API_KEY", "secret"):
        assert forbidden not in serialized


def test_public_runtime_identity_fails_closed_when_source_bundle_is_incomplete(tmp_path, monkeypatch):
    for rel in SOURCE_FILES[:-1]:
        target = tmp_path / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("partial:" + rel, encoding="utf-8")
    (tmp_path / "public_runtime_identity.py").write_text("probe module", encoding="utf-8")
    monkeypatch.setattr(
        deployment_attestation,
        "_commit_from_git",
        lambda root: ("e" * 40, "git_rev_parse_HEAD"),
    )

    report = build_public_runtime_identity(tmp_path)
    assert report["source_bundle_complete"] is False
    assert report["source_bundle_sha256"] == "NOT_PROVEN"
    assert report["result"] == "NOT_PROVEN"


def test_public_runtime_probe_runs_before_auth_and_stops_without_session_access():
    source = (ROOT / "main.py").read_text(encoding="utf-8")
    run_app = source[source.index("def run_app() -> None:"):]
    assert run_app.index("_render_public_runtime_identity_probe()") < run_app.index(
        "ensure_supabase_auth(st)"
    )
    probe_start = source.index("def _render_public_runtime_identity_probe()")
    run_start = source.index("def run_app() -> None:", probe_start)
    probe_source = source[probe_start:run_start]
    assert 'st.query_params.get("runtime_probe", "")' in probe_source
    assert 'if requested != "1":' in probe_source
    assert "build_public_runtime_identity()" in probe_source
    assert "st.stop()" in probe_source
    assert "st.session_state" not in probe_source
    assert "ensure_supabase_auth" not in probe_source


def test_public_runtime_identity_fails_closed_when_council_module_is_not_loaded(tmp_path, monkeypatch):
    for rel in SOURCE_FILES:
        target = tmp_path / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("public-probe:" + rel, encoding="utf-8")
    (tmp_path / "public_runtime_identity.py").write_text("probe module", encoding="utf-8")
    loaded_modules = {}
    for module_name, relative_path in COUNCIL_RUNTIME_FILES.items():
        target = tmp_path / relative_path
        target.write_text("loaded module:" + relative_path, encoding="utf-8")
        loaded_modules[module_name] = SimpleNamespace(__file__=str(target))
    loaded_modules.pop("council_deterministic_audit")

    monkeypatch.setattr(
        deployment_attestation,
        "_commit_from_git",
        lambda root: ("f" * 40, "git_rev_parse_HEAD"),
    )
    report = build_public_runtime_identity(tmp_path, loaded_modules=loaded_modules)
    assert report["council_runtime_modules_complete"] is False
    assert report["source_bundle_complete"] is False
    assert report["source_bundle_sha256"] == "NOT_PROVEN"
    assert report["result"] == "NOT_PROVEN"
