from __future__ import annotations

"""Public-safe, read-only runtime source identity used by the anonymous probe."""

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

import hotfix16430_deployment_attestation as attestation


SCHEMA = "ai-council-public-runtime-identity/v1"
MAIN_ROOM_UI_REVISION = "council-main-room-v4-20261216"
COUNCIL_RUNTIME_FILES = {
    "council_chairman": "council_chairman.py",
    "council_deterministic_audit": "council_deterministic_audit.py",
    "council_auditor_seat": "council_auditor_seat.py",
}


def build_public_runtime_identity(root: Path | str | None = None, *, loaded_modules=None) -> dict:
    """Report current public source identity without touching secrets or user state.

    The probe hashes itself and verifies all registered loaded Council logic modules
    in addition to the frozen HOTFIX164.30 source bundle. The legacy nine-file
    manifest remains unchanged; the combined public fingerprint binds all three.
    """
    base = Path(root).resolve() if root is not None else Path(__file__).resolve().parent
    commit, commit_source = attestation._commit_from_git(base)
    bundle = attestation.compute_source_bundle(base)

    modules = sys.modules if loaded_modules is None else loaded_modules
    council_module_hashes: dict[str, str] = {}
    council_modules_complete = True
    for module_name, relative_path in COUNCIL_RUNTIME_FILES.items():
        digest = "NOT_PROVEN"
        try:
            module = modules.get(module_name)
            raw_origin = getattr(module, "__file__", None) if module is not None else None
            candidate = Path(str(raw_origin)) if raw_origin else None
            expected = base / relative_path
            if (
                candidate is not None
                and not candidate.is_symlink()
                and not expected.is_symlink()
                and candidate.resolve(strict=True) == expected.resolve(strict=True)
                and expected.is_file()
            ):
                digest = attestation._sha256(expected)
        except (OSError, RuntimeError, TypeError, ValueError):
            digest = "NOT_PROVEN"
        council_module_hashes[module_name] = digest
        if digest == "NOT_PROVEN" or len(digest) != 64:
            council_modules_complete = False

    council_runtime_bundle_sha256 = "NOT_PROVEN"
    if council_modules_complete:
        encoded_council = json.dumps(
            council_module_hashes, sort_keys=True, separators=(",", ":"), ensure_ascii=True
        )
        council_runtime_bundle_sha256 = hashlib.sha256(encoded_council.encode("utf-8")).hexdigest()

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
        and council_modules_complete
        and len(council_runtime_bundle_sha256) == 64
    )
    combined_bundle_hash = "NOT_PROVEN"
    if bundle_complete:
        fingerprint = {
            "hotfix16430_source_bundle_sha256": bundle["source_bundle_sha256"],
            "public_runtime_probe_module_sha256": module_hash,
            "council_runtime_bundle_sha256": council_runtime_bundle_sha256,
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
        "council_runtime_modules_complete": council_modules_complete,
        "council_runtime_module_sha256": council_module_hashes,
        "council_runtime_bundle_sha256": council_runtime_bundle_sha256,
        "result": result,
    }
