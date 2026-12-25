import unittest
import hashlib
from unittest.mock import patch

from providers import (
    GEMINI_VOICE_TRANSCRIPTION_MODELS,
    GEMINI_ZERO_COST_MODEL_ALLOWLIST,
    ProviderError,
    transcribe_audio_gemini,
)


class VoiceTests(unittest.TestCase):
    def _free_tier_settings(self, extra=None):
        settings = {
            "GEMINI_API_ZERO_COST_CONFIRMED": "true",
            "GEMINI_PROJECT_ID": "ai-council-test-1",
            "GEMINI_API_ZERO_COST_CONFIRMED_PROJECT_ID": "ai-council-test-1",
            "GEMINI_API_ZERO_COST_CONFIRMED_KEY_SHA256": hashlib.sha256(
                b"dummy"
            ).hexdigest(),
            "GEMINI_API_ZERO_COST_CONFIRMED_BILLING_TIER": "FREE",
            "GEMINI_API_ZERO_COST_CONFIRMED_KEY_TYPE": "AUTH",
        }
        settings.update(extra or {})

        def setting(names):
            for name in names:
                if name in settings:
                    return settings[name]
            return None

        return setting

    @staticmethod
    def _gemini_response(model, text="السلام عليكم"):
        return {
            "modelVersion": model,
            "candidates": [
                {"content": {"parts": [{"text": text}]}}
            ],
        }

    def test_voice_requires_credential(self):
        result = transcribe_audio_gemini(b"audio", "audio/wav", None)
        self.assertEqual(result["status"], "FAILED")
        self.assertIn("not_configured", result["error"])

    def test_empty_audio_is_rejected(self):
        result = transcribe_audio_gemini(b"", "audio/wav", "dummy")
        self.assertIn("empty_audio", result["error"])

    def test_voice_models_are_exactly_two_fixed_allowlisted_lite_models(self):
        self.assertEqual(
            GEMINI_VOICE_TRANSCRIPTION_MODELS,
            ("gemini-3.5-flash-lite", "gemini-3.1-flash-lite"),
        )
        self.assertEqual(len(GEMINI_VOICE_TRANSCRIPTION_MODELS), 2)
        self.assertTrue(
            all(model in GEMINI_ZERO_COST_MODEL_ALLOWLIST
                for model in GEMINI_VOICE_TRANSCRIPTION_MODELS)
        )

    def test_voice_uses_fixed_primary_not_secret_override_or_council_cascade(self):
        # A legacy Secret or the six-model Council cascade must not replace
        # the dedicated voice-only model pair.
        setting = self._free_tier_settings({
            "GEMINI_TRANSCRIBE_MODEL": "gemini-3.8-flash",
        })
        response = self._gemini_response("gemini-3.5-flash-lite")
        with patch("providers._setting", side_effect=setting):
            with patch("providers._post", return_value=response) as post:
                result = transcribe_audio_gemini(
                    b"audio",
                    "audio/wav",
                    "dummy",
                    ("gemini-3.8-flash", "gemini-3.7-flash"),
                )

        self.assertEqual(result["status"], "SUCCESS")
        self.assertEqual(result["model"], "gemini-3.5-flash-lite")
        self.assertEqual(result["attempted_models"], ["gemini-3.5-flash-lite"])
        self.assertIn(
            "/models/gemini-3.5-flash-lite:generateContent",
            post.call_args.args[0],
        )

    def test_voice_primary_timeout_falls_back_within_dedicated_budget(self):
        setting = self._free_tier_settings()
        response = self._gemini_response("gemini-3.1-flash-lite")
        with patch("providers._setting", side_effect=setting):
            with patch(
                "providers._post",
                side_effect=[
                    ProviderError("network timeout", error_class="timeout"),
                    response,
                ],
            ) as post:
                result = transcribe_audio_gemini(
                    b"audio",
                    "audio/wav",
                    "dummy",
                )

        self.assertEqual(result["status"], "SUCCESS")
        self.assertEqual(result["model"], "gemini-3.1-flash-lite")
        self.assertEqual(
            result["attempted_models"],
            ["gemini-3.5-flash-lite", "gemini-3.1-flash-lite"],
        )
        self.assertEqual(post.call_count, 2)
        for call in post.call_args_list:
            self.assertLessEqual(call.kwargs["timeout"], 18.0)
            self.assertTrue(call.kwargs["enforce_total_deadline"])
            self.assertIsNotNone(call.kwargs["deadline"])
        self.assertEqual(
            post.call_args_list[0].kwargs["deadline"],
            post.call_args_list[1].kwargs["deadline"],
        )

    def test_voice_fallback_uses_only_the_second_fixed_lite_model(self):
        setting = self._free_tier_settings()
        response = self._gemini_response("gemini-3.1-flash-lite")
        with patch("providers._setting", side_effect=setting):
            with patch(
                "providers._post",
                side_effect=[
                    ProviderError(
                        "Gemini model unavailable",
                        404,
                        "model_not_found_or_invalid",
                    ),
                    response,
                ],
            ) as post:
                result = transcribe_audio_gemini(
                    b"audio",
                    "audio/wav",
                    "dummy",
                    ("gemini-3.8-flash", "gemini-3.7-flash"),
                )

        self.assertEqual(result["status"], "SUCCESS")
        self.assertEqual(result["model"], "gemini-3.1-flash-lite")
        self.assertEqual(
            result["attempted_models"],
            ["gemini-3.5-flash-lite", "gemini-3.1-flash-lite"],
        )
        self.assertEqual(post.call_count, 2)
        self.assertIn(
            "/models/gemini-3.5-flash-lite:generateContent",
            post.call_args_list[0].args[0],
        )
        self.assertIn(
            "/models/gemini-3.1-flash-lite:generateContent",
            post.call_args_list[1].args[0],
        )


if __name__ == "__main__":
    unittest.main()
