"""Fail-closed path policy for the optional AI Council maintenance agent."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import PurePosixPath
from typing import Iterable

ALLOWED_SOURCE_FILES = {
    "attachment_utils.py",
    "conversation_sidebar.py",
    "export_engine.py",
    "v23_audit_export.py",
}
TEST_PREFIX = "tests/test_agent_generated_"
TEST_SUFFIX = ".py"


def validate_changes(changes: Iterable[tuple[str, str]]) -> list[str]:
    """Return policy violations for (status, path) pairs.

    Source changes must be modifications to an explicitly allowlisted module.
    Tests must be new files only, and every run must include both a source
    change and at least one new regression test. Destructive changes fail
    closed.
    """
    errors: list[str] = []
    source_seen = False
    test_seen = False
    change_list = list(changes)

    if not change_list:
        return []

    for status, raw_path in change_list:
        path = PurePosixPath(raw_path).as_posix()

        if status not in {"M", "A", "??"}:
            errors.append(f"Disallowed change type {status!r}: {path}")
            continue

        if path in ALLOWED_SOURCE_FILES and status == "M":
            source_seen = True
            continue

        if (
            path.startswith(TEST_PREFIX)
            and path.endswith(TEST_SUFFIX)
            and "/" not in path[len("tests/") :]
            and status in {"A", "??"}
        ):
            test_seen = True
            continue

        errors.append(f"Path is outside the AI-agent allowlist: {path}")

    if change_list and not source_seen:
        errors.append("A real source-module change is required.")
    if change_list and not test_seen:
        errors.append("A new focused tests/test_agent_generated_*.py file is required.")

    return errors


def _git_output(*args: str) -> str:
    result = subprocess.run(
        ["git", *args],
        check=True,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    return result.stdout


def collect_changes() -> list[tuple[str, str]]:
    """Collect tracked changes (including staged) and untracked files."""
    output = _git_output("diff", "--name-status", "-z", "HEAD")
    fields = output.split("\0")
    changes: list[tuple[str, str]] = []
    index = 0

    while index + 1 < len(fields):
        status = fields[index]
        path = fields[index + 1]
        index += 2
        if not status or not path:
            continue

        changes.append((status, path))

        # Rename/copy records include a second path; they are rejected anyway.
        if status.startswith(("R", "C")):
            index += 1

    untracked = _git_output("ls-files", "--others", "--exclude-standard", "-z")
    for path in untracked.split("\0"):
        if path:
            changes.append(("??", path))

    return changes


def _write_output(has_changes: bool, changed_paths: list[str]) -> None:
    output_path = os.environ.get("GITHUB_OUTPUT")
    if not output_path:
        return
    with open(output_path, "a", encoding="utf-8") as handle:
        handle.write(f"has_changes={'true' if has_changes else 'false'}\n")
        handle.write(f"changed_paths={','.join(changed_paths)}\n")


def main() -> int:
    changes = collect_changes()
    if not changes:
        print("NO_APPROVED_CHANGES: agent found no defensible patch.")
        _write_output(False, [])
        return 0

    errors = validate_changes(changes)
    if errors:
        for error in errors:
            print(f"POLICY_REJECTED: {error}", file=sys.stderr)
        _write_output(False, [])
        return 2

    paths = sorted(path for _, path in changes)
    print("AI_AGENT_PATH_POLICY=PASS")
    for path in paths:
        print(f"APPROVED_PATH: {path}")
    _write_output(True, paths)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
