from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "catalog" / "index.html"
DOWNLOAD = ROOT / "catalog" / "download" / "index.html"

APK_URL = "https://github.com/Mamoussa1966/free-chat-app/releases/download/android-v1.0.13/app-debug.apk"
RELEASE_URL = "https://github.com/Mamoussa1966/free-chat-app/releases/tag/android-v1.0.13"
ICON_URL = "https://github.com/Mamoussa1966/free-chat-app/releases/download/android-v1.0.13/ai_council_icon_512.png"
CHECKSUM = "3dedf815ab4b065996203dd0177371358046aa29500370ad774782afdad61ad9"


def test_catalog_card_opens_the_manual_download_landing_page():
    page = CATALOG.read_text(encoding="utf-8")
    assert 'href="download/"' in page
    assert "مجلس العقول" in page
    assert "AI Council" in page
    assert "الإصدار 1.0.13" in page
    assert "تنزيل مجاني" in page
    assert "data-search=" in page
    assert "addEventListener(\"input\"" in page
    # The catalogue does not download the APK directly or claim to be Google Play.
    assert APK_URL not in page
    assert "ليس متجر Google Play" in page
    assert "تقييمات أو أعداد تنزيلات غير موثقة" in page


def test_download_landing_page_waits_for_an_explicit_user_click():
    page = DOWNLOAD.read_text(encoding="utf-8")
    assert APK_URL in page
    assert RELEASE_URL in page
    assert CHECKSUM in page
    assert "Download APK — تحميل التطبيق" in page
    assert "تفاصيل الإصدار والتحقق من الملف" in page
    assert "لن يبدأ تنزيل التطبيق إلا بعد الضغط" in page
    assert "window.location" not in page
    assert "location.replace" not in page
    assert "setTimeout(" not in page
    assert "http-equiv=\"refresh\"" not in page
    assert "intent:" not in page


def test_download_page_uses_the_official_square_app_icon_and_centers_all_content():
    page = DOWNLOAD.read_text(encoding="utf-8")
    assert ICON_URL in page
    assert 'alt="الشعار الرسمي لتطبيق AI Council — مجلس العقول"' in page
    assert 'width="512"' in page and 'height="512"' in page
    assert ".page {" in page and "align-items: center;" in page
    assert ".back {" in page and "justify-content: center;" in page
    assert ".panel {" in page and "width: 100%;" in page and "text-align: center;" in page
    assert ".brand-image {" in page and "margin: 0 auto 20px;" in page
    assert "2. صفحة تنزيل التطبيق" in page
    assert "Android — الإصدار 1.0.13" in page
