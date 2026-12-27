from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT_PATH = ROOT / ".github" / "scripts" / "verify_hosted_streamlit_runtime_sha.py"
SPEC = importlib.util.spec_from_file_location("hosted_runtime_sha_verifier", SCRIPT_PATH)
assert SPEC is not None and SPEC.loader is not None
VERIFIER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(VERIFIER)


class FakeCodeBlock:
    def __init__(self, payload: dict, *, visible: bool = True):
        self.payload = payload
        self.visible = visible
        self.wait_calls = []
        self.inner_text_calls = []

    def wait_for(self, *, state: str, timeout: int):
        self.wait_calls.append((state, timeout))
        if not self.visible:
            raise TimeoutError("code block did not become visible")

    def inner_text(self, *, timeout: int) -> str:
        self.inner_text_calls.append(timeout)
        return json.dumps(self.payload)


class FakeLocator:
    def __init__(self, block: FakeCodeBlock):
        self.block = block

    @property
    def last(self):
        return self.block


class FakePage:
    def __init__(self, block: FakeCodeBlock):
        self.block = block
        self.goto_calls = []

    def goto(self, url: str, *, wait_until: str, timeout: int):
        self.goto_calls.append((url, wait_until, timeout))

    def locator(self, selector: str):
        assert selector == "pre"
        return FakeLocator(self.block)

    def get_by_text(self, *_args, **_kwargs):
        raise AssertionError("schema matching must happen against parsed JSON, not rendered text")


def test_runtime_probe_reads_json_code_block_before_validating_schema():
    payload = {
        "schema": VERIFIER.PROBE_SCHEMA,
        "result": "PASS",
        "observed_git_commit_sha": "a" * 40,
    }
    block = FakeCodeBlock(payload)
    page = FakePage(block)

    observed = VERIFIER.read_runtime_probe(page)

    assert observed == payload
    assert len(page.goto_calls) == 1
    assert block.wait_calls == [("visible", 20_000)]
    assert block.inner_text_calls == [5_000]


def test_runtime_probe_rejects_a_visible_code_block_with_the_wrong_schema():
    block = FakeCodeBlock({"schema": "unexpected/v1", "result": "PASS"})
    page = FakePage(block)

    with pytest.raises(RuntimeError, match="RUNTIME_PROBE_SCHEMA_MISMATCH"):
        VERIFIER.read_runtime_probe(page)


def test_runtime_probe_reports_missing_code_block_without_relaxing_acceptance():
    block = FakeCodeBlock({}, visible=False)
    page = FakePage(block)

    with pytest.raises(RuntimeError, match="RUNTIME_PROBE_CODE_BLOCK_TIMEOUT"):
        VERIFIER.read_runtime_probe(page)
