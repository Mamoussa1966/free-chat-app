from pathlib import Path


def test_android_share_page_matches_google_play_style_single_app_row():
    page = Path("share/index.html").read_text(encoding="utf-8")
    logo_url = "https://github.com/Mamoussa1966/free-chat-app/releases/download/android-v1.0.12/ai_council_icon_512.png"
    apk_url = "https://github.com/Mamoussa1966/free-chat-app/releases/download/android-v1.0.12/app-debug.apk"

    assert '<html lang="ar" dir="rtl">' in page
    assert 'href="https://ai-council-share-page.onrender.com/"' in page
    assert 'property="og:url" content="https://ai-council-share-page.onrender.com/"' in page
    assert f'property="og:image" content="{logo_url}"' in page
    assert f'name="twitter:image" content="{logo_url}"' in page
    assert page.count("<img") == 1
    assert f'src="{logo_url}"' in page
    assert "الشعار الأصلي لتطبيق مجلس العقول" in page
    assert "<h1>مجلس العقول</h1>" in page
    assert "AI Council" in page
    assert "Android" in page and "الإصدار 1.0.12" in page
    assert f'href="{apk_url}"' in page
    assert "تحميل التطبيق — Download APK" in page
    assert "grid-template-columns: minmax(0, 1fr) 104px" in page
    assert "طريقة تثبيت التطبيق على هاتفك" in page
    assert "Install unknown apps" in page
    assert "Allow from this source" in page
    assert "Google Play Protect" in page
    assert "/releases/tag/android-v1.0.12" not in page
    assert "window.location" not in page
    assert 'http-equiv="refresh"' not in page
