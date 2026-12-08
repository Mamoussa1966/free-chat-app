from pathlib import Path


def test_android_share_page_has_bilingual_metadata_and_original_release_icon():
    page = Path("share/index.html").read_text(encoding="utf-8")

    assert '<html lang="ar" dir="rtl">' in page
    assert "<title>مجلس العقول — AI Council | Android v1.0.12</title>" in page
    assert 'property="og:title"' in page
    assert 'name="twitter:card" content="summary_large_image"' in page
    assert "releases/download/android-v1.0.12/ai_council_icon_512.png" in page
    assert "releases/download/android-v1.0.12/app-debug.apk" in page
    assert "releases/tag/android-v1.0.12" in page
    assert "object-fit: contain" in page
