from __future__ import annotations

import unittest

from attachment_utils import is_image, normalize_uploaded_files
from main import _prepare_submission_uploads


class FakeUpload:
    def __init__(self, name: str, data: bytes, mime: str):
        self.name = name
        self._data = data
        self.type = mime

    def getvalue(self) -> bytes:
        return self._data


class SubmissionImageValidationTests(unittest.TestCase):
    def test_generic_mime_png_is_normalized_before_attachment_processing(self):
        png = b"\x89PNG\r\n\x1a\n" + b"image payload"
        prepared = _prepare_submission_uploads(
            [FakeUpload("photo.png", png, "application/octet-stream")]
        )
        normalized = normalize_uploaded_files(prepared)
        self.assertEqual(normalized[0]["mime"], "image/png")
        self.assertTrue(is_image(normalized[0]))

    def test_generic_mime_image_extension_requires_matching_signature(self):
        with self.assertRaises(ValueError):
            _prepare_submission_uploads(
                [FakeUpload("photo.png", b"not a PNG", "application/octet-stream")]
            )

    def test_image_extension_and_declared_mime_must_agree(self):
        png = b"\x89PNG\r\n\x1a\n" + b"image payload"
        with self.assertRaises(ValueError):
            _prepare_submission_uploads(
                [FakeUpload("photo.png", png, "image/jpeg")]
            )

    def test_unsupported_image_mime_without_extension_is_rejected_cleanly(self):
        with self.assertRaises(ValueError):
            _prepare_submission_uploads(
                [FakeUpload("photo", b"arbitrary", "image/svg+xml")]
            )

    def test_valid_gif_signature_is_accepted_and_normalized(self):
        gif = b"GIF89a" + b"\x01\x00\x01\x00\x00\x00\x00"
        prepared = _prepare_submission_uploads(
            [FakeUpload("photo.gif", gif, "image/gif")]
        )
        normalized = normalize_uploaded_files(prepared)
        self.assertEqual(normalized[0]["mime"], "image/gif")
        self.assertTrue(is_image(normalized[0]))

    def test_invalid_gif_signature_is_rejected(self):
        with self.assertRaises(ValueError):
            _prepare_submission_uploads(
                [FakeUpload("photo.gif", b"not-a-gif", "image/gif")]
            )

    def test_duplicate_payload_cannot_hide_invalid_image_candidate(self):
        payload = b"not a PNG"
        uploads = [
            FakeUpload("payload.bin", payload, "application/octet-stream"),
            FakeUpload("spoofed.png", payload, "application/octet-stream"),
        ]
        with self.assertRaises(ValueError):
            _prepare_submission_uploads(uploads)


if __name__ == "__main__":
    unittest.main()
