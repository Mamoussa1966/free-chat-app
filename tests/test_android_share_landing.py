from pathlib import Path


def test_android_share_page_downloads_apk_directly_and_keeps_preview_metadata():
    page = Path("share/index.html").read_text(encoding="utf-8")
    apk_url = "https://github.com/Mamoussa1966/free-chat-app/releases/download/android-v1.0.12/app-debug.apk"

    assert '<html lang="ar" dir="rtl">' in page
    assert "<title>مجلس العقول — AI Council | Android v1.0.12</title>" in page
    assert 'property="og:title"' in page
    assert 'name="twitter:card" content="summary_large_image"' in page
    assert "releases/download/android-v1.0.12/ai_council_icon_512.png" in page
    assert f'var apkUrl = "{apk_url}"' in page
    assert f'window.location.replace(apkUrl)' in page
    assert f'href="{apk_url}"' in page
    assert "/releases/tag/android-v1.0.12" not in page
    assert "iPhone أو iPad" in page
    assert "Android" in page
