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
    assert "يبدأ تنزيل ملف APK فقط بعد ضغطك الصريح" in page
    assert "window.location" not in page
    assert "location.replace" not in page
    assert "setTimeout(" not in page
    assert "http-equiv=\"refresh\"" not in page
    assert "intent:" not in page


def test_download_page_uses_the_official_square_app_icon_and_centers_all_content():
    page = DOWNLOAD.read_text(encoding="utf-8")
    assert ICON_URL in page
    assert 'alt="الشعار الرسمي لتطبيق مجلس العقول AI Council"' in page
    assert 'width="512"' in page and 'height="512"' in page
    assert ".page {" in page and "align-items: center;" in page
    assert ".back {" in page and "display: block;" in page
    assert ".panel {" in page and "width: 100%;" in page and "text-align: center;" in page
    assert ".brand-image {" in page and "width: 450px;" in page and "height: 450px;" in page
    assert "مجلس العقول" in page and "AI Council" in page
    assert "Android — الإصدار 1.0.13" in page

def test_checksum_and_install_instructions_are_collapsible_and_headings_are_not_github_links():
    import re

    page = DOWNLOAD.read_text(encoding="utf-8")

    assert page.count('<details class="disclosure">') == 2
    assert '<summary>التحقق من سلامة الملف — SHA-256</summary>' in page
    assert '<summary>دليل تثبيت APK بالتفصيل — Android</summary>' in page
    assert '<details class="disclosure" open' not in page

    checksum_panel = page.split('<summary>التحقق من سلامة الملف — SHA-256</summary>', 1)[1].split('</details>', 1)[0]
    assert CHECKSUM in checksum_panel
    assert CHECKSUM_FILE_URL in checksum_panel
    assert "تنزيل ملف البصمة النصي SHA-256" in checksum_panel

    install_panel = page.split('<summary>دليل تثبيت APK بالتفصيل — Android</summary>', 1)[1].split('</details>', 1)[0]
    assert '<ol class="install-steps">' in install_panel
    assert "Downloads" in install_panel
    assert "السماح من هذا المصدر" in install_panel
    assert "تثبيت" in install_panel and "حل المشكلات الشائعة" in install_panel and "Google Play Protect" in install_panel

    # The visible headings are disclosure summaries, not links to GitHub.
    assert "releases/tag/" not in page
    assert "/settings" not in page.lower()
    anchors = re.findall(r'<a\b[^>]*href="([^"]+)"', page)
    assert anchors == [
        "../",
        APK_URL,
        CHECKSUM_FILE_URL,
    ]


def test_download_logo_has_zero_vertical_gaps_and_page_does_not_recenter():
    page = DOWNLOAD.read_text(encoding="utf-8")

    # No label, image margins, mobile top padding, or vertical centering.
    assert 'class="eyebrow"' not in page
    assert ".eyebrow" not in page
    assert "margin: 0 auto;\\n      border-radius: 34px;" in page
    assert "max-width: min(92vw, 44svh);\\n        margin: 0 auto;" in page
    assert "max-width: min(92vw, 39svh); margin: 0 auto;" in page
    assert ".panel { padding: 0 10px 10px;" in page
    assert ".panel { padding: 0 8px 6px;" in page
    assert ".back { margin: 0 auto;" in page
    assert "align-items: flex-start;" in page
    assert "overflow-anchor: none;" in page
    assert "padding: 0 8px 9px;" in page
    assert "padding: 0 7px 5px;" in page
    mobile = page.split("@media (max-width: 600px)", 1)[1].split("@media (max-width: 600px) and", 1)[0]
    assert "align-items: center;" not in mobile
    assert "justify-content: center;" in mobile
    # Preserve vertical scrolling when the detailed guide is expanded.
    assert "overflow-y: hidden" not in page
    assert "body { overflow: hidden" not in page


def test_mobile_download_page_fits_phone_viewport_and_doubles_brand_dimensions():
    page = DOWNLOAD.read_text(encoding="utf-8")

    # Brand artwork uses a 450px desktop target, double the previous 225px mobile target.
    assert "@media (max-width: 600px)" in page
    assert "width: 450px;" in page
    assert "height: 450px;" in page
    assert "max-width: min(92vw, 44svh);" in page

    # Use compact responsive spacing instead of clipping the page or forcing
    # a fixed-height viewport; opened disclosure content can still scroll.
    mobile_layout = page.split("@media (max-width: 600px)", 1)[1]
    assert "display: flex;" in mobile_layout
    assert "justify-content: center;" in mobile_layout
    assert "min-height: 100svh;" in mobile_layout
    assert "@media (max-width: 600px) and (max-height: 700px)" in page
    assert "max-width: min(92vw, 39svh);" in page
    assert "font-size: clamp(38px, 13vw, 52px);" in page
    assert "font-size: clamp(29px, 9.5vw, 38px);" in page
    assert "overflow-x: hidden" not in page
    assert "body { overflow: hidden" not in page

