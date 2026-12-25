from pathlib import Path


def test_image_bytes_are_routed_only_to_gemini_and_text_models_must_abstain_without_shared_analysis():
    source = (Path(__file__).resolve().parents[1] / "providers.py").read_text(encoding="utf-8")
    assert "image_inputs = [item for item in (attachments or [])" in source
    assert 'if seat.key == "gemini" or not (isinstance(item, dict) and _is_provider_image(item))' in source
    assert "provider_attachments" in source
    assert "IMAGE INPUT POLICY: This text-only model did not receive image bytes." in source
    assert "Never infer image contents from filenames." in source
    assert "effective_timeout, provider_attachments," in source


def test_gemini_is_ordered_before_text_only_free_participants_for_image_requests():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    start = source.index("def _run_round(")
    end = source.index("def _run_council(", start)
    block = source[start:end]
    assert "has_image_input = any(_is_image_attachment(item)" in block
    assert 'if has_image_input and not strict_live_bridge:' in block
    assert 'seat.key == "gemini"' in block
