from __future__ import annotations

"""Public-safe, read-only runtime source identity used by the anonymous probe."""

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

import hotfix16430_deployment_attestation as attestation


SCHEMA = "ai-council-public-runtime-identity/v1"
MAIN_ROOM_UI_REVISION = "council-main-room-v2-20261214"


def build_public_runtime_identity(root: Path | str | None = None) -> dict:
    """Report current public source identity without touching secrets or user state.

    The probe module hashes itself in addition to the frozen HOTFIX164.30 source
    bundle. This makes the published probe implementation part of the evidence
    without changing the existing HOTFIX164.30 manifest or release contract.
    """
    base = Path(root).resolve() if root is not None else Path(__file__).resolve().parent
    commit, commit_source = attestation._commit_from_git(base)
    bundle = attestation.compute_source_bundle(base)

    module_path = base / "public_runtime_identity.py"
    module_hash = "NOT_PROVEN"
    try:
        if module_path.is_file() and not module_path.is_symlink():
            module_hash = attestation._sha256(module_path)
    except OSError:
        module_hash = "NOT_PROVEN"

    bundle_complete = (
        bundle.get("source_bundle_complete") is True
        and len(module_hash) == 64
        and module_hash != "NOT_PROVEN"
    )
    combined_bundle_hash = "NOT_PROVEN"
    if bundle_complete:
        fingerprint = {
            "hotfix16430_source_bundle_sha256": bundle["source_bundle_sha256"],
            "public_runtime_probe_module_sha256": module_hash,
        }
        encoded = json.dumps(
            fingerprint, sort_keys=True, separators=(",", ":"), ensure_ascii=True
        )
        combined_bundle_hash = hashlib.sha256(encoded.encode("utf-8")).hexdigest()

    generated_at = datetime.now(timezone.utc)
    commit_proven = len(str(commit or "")) == 40
    result = (
        "PASS"
        if commit_proven
        and commit_source == "git_rev_parse_HEAD"
        and bundle_complete
        else "NOT_PROVEN"
    )
    return {
        "schema": SCHEMA,
        "main_room_ui_revision": MAIN_ROOM_UI_REVISION,
        "repository": attestation.REPOSITORY,
        "expected_deployment_branch": attestation.EXPECTED_BRANCH,
        "generated_at_utc": generated_at.isoformat(timespec="seconds"),
        "observed_git_commit_sha": commit,
        "observed_git_commit_source": commit_source,
        "source_bundle_sha256": combined_bundle_hash,
        "source_bundle_complete": bundle_complete,
        "public_runtime_probe_module_sha256": module_hash,
        "result": result,
    }
