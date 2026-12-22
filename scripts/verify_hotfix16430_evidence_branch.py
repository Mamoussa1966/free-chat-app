from __future__ import annotations

"""Fail-closed validation for an isolated HOTFIX164.30 evidence-only branch."""

import argparse
import json
from pathlib import Path
import re
import subprocess

SHA40 = re.compile(r"^[0-9a-f]{40}$")
EXPECTED_BRANCH_PREFIX = "evidence/hotfix16430/"
EXPECTED_EVIDENCE_PATH = "evidence/HOTFIX164.30_DEPLOYMENT_BRIDGE_EVIDENCE.json"


def verify_evidence_branch(
    *,
    production_sha: str,
    evidence_sha: str,
    branch: str,
    evidence_path: str = EXPECTED_EVIDENCE_PATH,
    repo_root: Path | str = Path("."),
) -> dict:
    errors: list[str] = []
    production_sha = str(production_sha or "").strip().lower()
    evidence_sha = str(evidence_sha or "").strip().lower()
    branch = str(branch or "").strip()
    evidence_path = str(evidence_path or "").strip()
    root = Path(repo_root)

    if not SHA40.fullmatch(production_sha):
        errors.append("PRODUCTION_HEAD_SHA_INVALID")
    if not SHA40.fullmatch(evidence_sha):
        errors.append("EVIDENCE_BRANCH_HEAD_SHA_INVALID")
    if not branch.startswith(EXPECTED_BRANCH_PREFIX) or branch.endswith("/"):
        errors.append("EVIDENCE_BRANCH_NAME_INVALID")
    if evidence_path != EXPECTED_EVIDENCE_PATH:
        errors.append("EVIDENCE_PATH_NOT_CANONICAL")
    evidence_file = root / EXPECTED_EVIDENCE_PATH
    if not evidence_file.is_file() or evidence_file.is_symlink():
        errors.append("EVIDENCE_JSON_MISSING_OR_NOT_REGULAR_FILE")

    changed_files: list[str] = []
    if not errors:
        try:
            ancestry = subprocess.run(
                ["git", "-C", str(root), "merge-base", production_sha, evidence_sha],
                capture_output=True,
                text=True,
                check=False,
                timeout=15,
            )
            if ancestry.returncode != 0 or ancestry.stdout.strip().lower() != production_sha:
                errors.append("EVIDENCE_BRANCH_NOT_DESCENDED_FROM_CURRENT_PRODUCTION_HEAD")
            diff = subprocess.run(
                ["git", "-C", str(root), "diff", "--name-only", "--no-renames", production_sha, evidence_sha],
                capture_output=True,
                text=True,
                check=False,
                timeout=15,
            )
            if diff.returncode != 0:
                errors.append("EVIDENCE_BRANCH_DIFF_COULD_NOT_BE_READ")
            else:
                changed_files = sorted(line.strip() for line in diff.stdout.splitlines() if line.strip())
                if changed_files != [EXPECTED_EVIDENCE_PATH]:
                    errors.append("EVIDENCE_BRANCH_MUST_CHANGE_ONLY_THE_REPORT_FILE")
        except (OSError, subprocess.SubprocessError):
            errors.append("EVIDENCE_BRANCH_GIT_VALIDATION_FAILED")

    return {
        "schema": "hotfix16430-evidence-branch-validation/v1",
        "status": "PASS" if not errors else "NOT_PROVEN",
        "production_head_sha": production_sha if SHA40.fullmatch(production_sha) else "NOT_PROVEN",
        "evidence_branch_sha": evidence_sha if SHA40.fullmatch(evidence_sha) else "NOT_PROVEN",
        "evidence_branch": branch,
        "evidence_path": evidence_path,
        "changed_files": changed_files,
        "errors": errors,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--production-sha", required=True)
    parser.add_argument("--evidence-sha", required=True)
    parser.add_argument("--branch", required=True)
    parser.add_argument("--evidence-path", default=EXPECTED_EVIDENCE_PATH)
    parser.add_argument("--repo-root", default=".")
    args = parser.parse_args()
    result = verify_evidence_branch(
        production_sha=args.production_sha,
        evidence_sha=args.evidence_sha,
        branch=args.branch,
        evidence_path=args.evidence_path,
        repo_root=args.repo_root,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if result["status"] == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
