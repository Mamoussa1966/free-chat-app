from pathlib import Path


def test_android_share_page_redirects_directly_to_release_and_keeps_preview_metadata():
    page = Path("share/index.html").read_text(encoding="utf-8")
    release_url = "https://github.com/Mamoussa1966/free-chat-app/releases/tag/android-v1.0.12"

    assert '<html lang="ar" dir="rtl">' in page
    assert "<title>مجلس العقول — AI Council | Android v1.0.12</title>" in page
    assert 'property="og:title"' in page
    assert 'name="twitter:card" content="summary_large_image"' in page
    assert "releases/download/android-v1.0.12/ai_council_icon_512.png" in page
    assert f'<meta http-equiv="refresh" content="0;url={release_url}">' in page
    assert f'window.location.replace("{release_url}")' in page
    assert f'href="{release_url}"' in page
    assert "class=\"download\"" not in page
    assert "اضغط زر التحميل لتنزيل" not in page
