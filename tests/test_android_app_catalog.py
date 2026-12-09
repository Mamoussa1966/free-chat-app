from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "catalog" / "index.html"
DOWNLOAD = ROOT / "catalog" / "download" / "index.html"

APK_URL = "https://github.com/Mamoussa1966/free-chat-app/releases/download/android-v1.0.13/app-debug.apk"
ICON_URL = "https://github.com/Mamoussa1966/free-chat-app/releases/download/android-v1.0.13/ai_council_icon_512.png"
CHECKSUM = "3dedf815ab4b065996203dd0177371358046aa29500370ad774782afdad61ad9"
CHECKSUM_FILE_URL = "https://github.com/Mamoussa1966/free-chat-app/releases/download/android-v1.0.13/app-debug.apk.sha256"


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
    assert CHECKSUM in page
    assert "Download APK — تحميل التطبيق" in page
    assert "تفاصيل الإصدار والتحقق من الملف" not in page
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

def test_checksum_and_install_instructions_are_collapsible_and_headings_are_not_github_links():
    import re

    page = DOWNLOAD.read_text(encoding="utf-8")

    assert page.count('<details class="disclosure">') == 2
    assert '<summary>بصمة SHA-256 لملف APK</summary>' in page
    assert '<summary>تعليمات تثبيت ملف APK</summary>' in page
    assert '<details class="disclosure" open' not in page

    checksum_panel = page.split('<summary>بصمة SHA-256 لملف APK</summary>', 1)[1].split('</details>', 1)[0]
    assert CHECKSUM in checksum_panel
    assert CHECKSUM_FILE_URL in checksum_panel
    assert "تنزيل ملف التحقق SHA-256" in checksum_panel

    install_panel = page.split('<summary>تعليمات تثبيت ملف APK</summary>', 1)[1].split('</details>', 1)[0]
    assert '<ol class="install-steps">' in install_panel
    assert "Downloads" in install_panel
    assert "السماح من هذا المصدر / Allow from this source" in install_panel
    assert "اضغط" in install_panel and "تثبيت" in install_panel

    # The visible headings are disclosure summaries, not links to GitHub.
    assert "releases/tag/" not in page
    assert "/settings" not in page.lower()
    anchors = re.findall(r'<a\b[^>]*href="([^"]+)"', page)
    assert anchors == [
        "../",
        APK_URL,
        CHECKSUM_FILE_URL,
        "https://support.google.com/pixelphone/answer/7391672?hl=ar",
    ]

def test_mobile_download_page_doubles_branding_and_remains_responsive():
    page = DOWNLOAD.read_text(encoding="utf-8")

    # The mobile logo was 225px; its design size is now doubled to 450px.
    # max-width caps the rendered size to the actual phone viewport.
    assert "@media (max-width: 600px)" in page
    assert "width: 450px;" in page
    assert "height: 450px;" in page
    assert "max-width: min(88vw, 450px);" in page
    assert "font-size: clamp(38px, 12vw, 52px);" in page
    assert "font-size: clamp(30px, 9vw, 38px);" in page

    # Short phones receive a compact layout, but the document is never
    # locked to viewport height or clipped; longer content can scroll.
    assert "@media (max-width: 600px) and (max-height: 700px)" in page
    assert "overflow-x: hidden" not in page
    assert "body { overflow: hidden" not in page


def test_apk_installation_guide_is_professional_detailed_and_safety_oriented():
    page = DOWNLOAD.read_text(encoding="utf-8")
    assert '<summary>تعليمات تثبيت ملف APK</summary>' in page
    guide = page.split('<summary>تعليمات تثبيت ملف APK</summary>', 1)[1].split('</details>', 1)[0]
    for phrase in [
        "قبل التنزيل", "تحقق من المصدر", "SHA-256", "Downloads",
        "Allow from this source", "Google Play Protect", "حلول سريعة",
        "التطبيق غير مثبت", "تعارض مع إصدار موجود", "إرشادات Google الرسمية",
    ]:
        assert phrase in guide
    assert "https://support.google.com/pixelphone/answer/7391672?hl=ar" in guide
    assert "لا توقف Google Play Protect" in guide
    assert "لا تحذف نسخة مثبتة" in guide

