from pathlib import Path

from scripts.ai_agent_guard import validate_changes


def test_agent_guard_accepts_one_allowlisted_source_and_new_regression_test():
    changes = [
        ("M", "attachment_utils.py"),
        ("??", "tests/test_agent_generated_filename_validation.py"),
    ]
    assert validate_changes(changes) == []


def test_agent_guard_rejects_changes_to_protected_or_unlisted_paths():
    changes = [
        ("M", "providers.py"),
        ("??", "tests/test_agent_generated_provider_change.py"),
    ]
    errors = validate_changes(changes)
    assert any("outside the AI-agent allowlist" in error for error in errors)
    assert any("real source-module change" in error for error in errors)


def test_agent_guard_rejects_modification_of_existing_tests():
    changes = [
        ("M", "export_engine.py"),
        ("M", "tests/test_backup_restore.py"),
    ]
    errors = validate_changes(changes)
    assert any("outside the AI-agent allowlist" in error for error in errors)
    assert any("new focused" in error for error in errors)


def test_agent_guard_rejects_destructive_changes():
    changes = [
        ("D", "attachment_utils.py"),
        ("??", "tests/test_agent_generated_deleted_module.py"),
    ]
    errors = validate_changes(changes)
    assert any("Disallowed change type" in error for error in errors)
    assert any("real source-module change" in error for error in errors)


def test_agent_guard_accepts_no_change_as_a_noop():
    assert validate_changes([]) == []

 
def test_agent_cooldown_uses_artifact_time_and_blocks_manual_bypass():
    workflow = Path(".github/workflows/ai-maintenance-agent.yml").read_text(encoding="utf-8")
    assert "Date.parse(a.created_at)" in workflow
    assert "Date.parse(run.created_at)" not in workflow
    assert "if (context.eventName === 'schedule')" not in workflow
    assert workflow.index("Persist 30-minute model-call cooldown before invocation") < workflow.index(
        "Run Gemini CLI with file-only tool allowlist"
    )
