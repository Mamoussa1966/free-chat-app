import unittest
import hashlib
from unittest.mock import patch
from providers import transcribe_audio_gemini

class VoiceResilienceTests(unittest.TestCase):
    def test_invalid_audio_type(self):
        result = transcribe_audio_gemini("not-bytes", "audio/wav", "dummy")
        self.assertIn("invalid_audio", result["error"])
    def test_invalid_audio_mime(self):
        result = transcribe_audio_gemini(b"audio", "text/plain", "dummy")
        self.assertIn("invalid_audio_mime", result["error"])
    def test_fixed_primary_model_is_used(self):
        fake = {
            "candidates": [{"content": {"parts": [{"text": "hello"}]}}],
            "modelVersion": "gemini-3.5-flash-lite",
            "responseId": "voice-response-001",
        }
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
        def setting(names):
            for name in names:
                if name in settings:
                    return settings[name]
            return None
        with patch("providers._setting", side_effect=setting):
            with patch("providers._post", return_value=fake) as post:
                result = transcribe_audio_gemini(b"audio", "audio/webm; codecs=opus", "dummy", ("gemini-3.1-flash-lite",))
        self.assertEqual(result["status"], "SUCCESS")
        self.assertEqual(result["model"], "gemini-3.5-flash-lite")
        self.assertEqual(result["provider_model_version"], "gemini-3.5-flash-lite")
        self.assertEqual(result["provider_response_id"], "voice-response-001")
        self.assertEqual(post.call_args.args[2]["contents"][0]["parts"][1]["inlineData"]["mimeType"], "audio/webm")

    def test_voice_model_identity_mismatch_stops_without_fallback(self):
        fake = {
            "candidates": [{"content": {"parts": [{"text": "hello"}]}}],
            "modelVersion": "gemini-3.6-flash",
            "responseId": "voice-mismatch-001",
        }
        settings = {
            "GEMINI_API_ZERO_COST_CONFIRMED": "true",
            "GEMINI_PROJECT_ID": "ai-council-test-1",
            "GEMINI_API_ZERO_COST_CONFIRMED_PROJECT_ID": "ai-council-test-1",
            "GEMINI_API_ZERO_COST_CONFIRMED_KEY_SHA256": hashlib.sha256(b"dummy").hexdigest(),
            "GEMINI_API_ZERO_COST_CONFIRMED_BILLING_TIER": "FREE",
            "GEMINI_API_ZERO_COST_CONFIRMED_KEY_TYPE": "AUTH",
        }
        def setting(names):
            for name in names:
                if name in settings:
                    return settings[name]
            return None
        with patch("providers._setting", side_effect=setting):
            with patch("providers._post", return_value=fake) as post:
                result = transcribe_audio_gemini(
                    b"audio", "audio/wav", "dummy",
                    ("gemini-3.1-flash-lite", "gemini-3.5-flash-lite"),
                )
        self.assertEqual(result["status"], "FAILED")
        self.assertEqual(result["attempted_models"], ["gemini-3.5-flash-lite"])
        self.assertEqual(post.call_count, 1)

if __name__ == "__main__": unittest.main()
