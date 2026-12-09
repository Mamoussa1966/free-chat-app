from pathlib import Path


def test_android_share_page_has_store_style_listing_and_installation_guide():
    page = Path("share/index.html").read_text(encoding="utf-8")
    apk_url = "https://github.com/Mamoussa1966/free-chat-app/releases/download/android-v1.0.12/app-debug.apk"
    logo_url = "https://github.com/Mamoussa1966/free-chat-app/releases/download/android-v1.0.12/ai_council_icon_512.png"

    assert '<html lang="ar" dir="rtl">' in page
    assert "<title>مجلس العقول — AI Council | Android v1.0.12</title>" in page
    assert 'rel="canonical" href="https://ai-council-share-page.onrender.com/"' in page
    assert 'property="og:title"' in page
    assert f'property="og:image" content="{logo_url}"' in page
    assert f'name="twitter:image" content="{logo_url}"' in page
    assert 'name="twitter:card" content="summary_large_image"' in page
    assert 'aria-label="بطاقة تطبيق مجلس العقول"' in page
    assert f'<img class="app-icon" src="{logo_url}"' in page
    assert "object-fit: contain" in page
    assert "<h1>مجلس العقول</h1>" in page
    assert '<div class="english">AI Council</div>' in page
    assert "تطبيق ذكاء اصطناعي" in page
    assert "Android" in page and "الإصدار 1.0.12" in page
    assert "ملف APK الرسمي" in page
    assert f'<a class="download" href="{apk_url}">' in page
    assert "تنزيل التطبيق — Download APK" in page
    assert 'id="install-heading"' in page
    assert "طريقة تثبيت التطبيق على هاتفك" in page
    assert "Samsung" in page and "Xiaomi" in page and "Huawei" in page
    assert "Install unknown apps" in page
    assert "Allow from this source" in page
    assert "لا تعطّل Google Play Protect" in page
    assert "لا تتجاوز تحذيرًا" in page
    assert "Downloads" in page and "Files" in page
    assert "iPhone أو iPad" in page
    assert "/releases/tag/android-v1.0.12" not in page
    assert "window.location" not in page
    assert 'http-equiv="refresh"' not in page
