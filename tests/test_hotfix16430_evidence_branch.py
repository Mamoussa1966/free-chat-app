from __future__ import annotations

from pathlib import Path
import subprocess

from scripts.verify_hotfix16430_evidence_branch import (
    EXPECTED_EVIDENCE_PATH,
    verify_evidence_branch,
)


def _git(repo: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout.strip()


def _repo_with_evidence(tmp_path: Path) -> tuple[Path, str, str]:
    repo = tmp_path / "repo"
    repo.mkdir()
    _git(repo, "init", "-b", "gitops-v0.4-final")
    _git(repo, "config", "user.name", "AI Council test")
    _git(repo, "config", "user.email", "ci@example.invalid")
    (repo / "main.py").write_text("production source\n", encoding="utf-8")
    (repo / "VERSION.txt").write_text("frozen-core\n", encoding="utf-8")
    _git(repo, "add", "main.py", "VERSION.txt")
    _git(repo, "commit", "-m", "production baseline")
    production_sha = _git(repo, "rev-parse", "HEAD")

    _git(repo, "checkout", "-b", "evidence/hotfix16430/test-run")
    evidence_file = repo / EXPECTED_EVIDENCE_PATH
    evidence_file.parent.mkdir(parents=True)
    evidence_file.write_text('{"schema":"fresh"}\n', encoding="utf-8")
    _git(repo, "add", EXPECTED_EVIDENCE_PATH)
    _git(repo, "commit", "-m", "add fresh runtime evidence")
    evidence_sha = _git(repo, "rev-parse", "HEAD")
    return repo, production_sha, evidence_sha


def test_valid_evidence_only_branch_passes(tmp_path):
    repo, production_sha, evidence_sha = _repo_with_evidence(tmp_path)
    result = verify_evidence_branch(
        production_sha=production_sha,
        evidence_sha=evidence_sha,
        branch="evidence/hotfix16430/test-run",
        repo_root=repo,
    )
    assert result["status"] == "PASS", result["errors"]
    assert result["changed_files"] == [EXPECTED_EVIDENCE_PATH]


def test_evidence_branch_with_source_code_change_fails(tmp_path):
    repo, production_sha, _ = _repo_with_evidence(tmp_path)
    (repo / "main.py").write_text("tampered source\n", encoding="utf-8")
    _git(repo, "add", "main.py")
    _git(repo, "commit", "-m", "unexpected source change")
    evidence_sha = _git(repo, "rev-parse", "HEAD")

    result = verify_evidence_branch(
        production_sha=production_sha,
        evidence_sha=evidence_sha,
        branch="evidence/hotfix16430/test-run",
        repo_root=repo,
    )
    assert result["status"] == "NOT_PROVEN"
    assert "EVIDENCE_BRANCH_MUST_CHANGE_ONLY_THE_REPORT_FILE" in result["errors"]


def test_evidence_branch_from_stale_non_ancestor_is_rejected(tmp_path):
    repo, production_sha, _ = _repo_with_evidence(tmp_path)
    other = tmp_path / "other"
    other.mkdir()
    _git(other, "init", "-b", "evidence/hotfix16430/unrelated")
    _git(other, "config", "user.name", "AI Council test")
    _git(other, "config", "user.email", "ci@example.invalid")
    target = other / EXPECTED_EVIDENCE_PATH
    target.parent.mkdir(parents=True)
    target.write_text('{"schema":"fresh"}\n', encoding="utf-8")
    _git(other, "add", EXPECTED_EVIDENCE_PATH)
    _git(other, "commit", "-m", "unrelated evidence root")
    unrelated_sha = _git(other, "rev-parse", "HEAD")
    _git(repo, "fetch", str(other), unrelated_sha)

    result = verify_evidence_branch(
        production_sha=production_sha,
        evidence_sha=unrelated_sha,
        branch="evidence/hotfix16430/unrelated",
        repo_root=repo,
    )
    assert result["status"] == "NOT_PROVEN"
    assert "EVIDENCE_BRANCH_NOT_DESCENDED_FROM_CURRENT_PRODUCTION_HEAD" in result["errors"]


def test_non_evidence_branch_name_is_rejected(tmp_path):
    repo, production_sha, evidence_sha = _repo_with_evidence(tmp_path)
    result = verify_evidence_branch(
        production_sha=production_sha,
        evidence_sha=evidence_sha,
        branch="gitops-v0.4-final",
        repo_root=repo,
    )
    assert result["status"] == "NOT_PROVEN"
    assert "EVIDENCE_BRANCH_NAME_INVALID" in result["errors"]
