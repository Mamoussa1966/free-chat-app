from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "catalog" / "index.html"
DOWNLOAD = ROOT / "catalog" / "download" / "index.html"

VERSION_PROPERTIES = {}
for line in (ROOT / "android/version.properties").read_text(encoding="utf-8").splitlines():
    if line.strip() and not line.lstrip().startswith("#") and "=" in line:
        key, value = line.split("=", 1)
        VERSION_PROPERTIES[key.strip()] = value.strip()
APP_VERSION_NAME = VERSION_PROPERTIES["appVersionName"]
RELEASE_TAG = f"android-v{APP_VERSION_NAME}"
APK_URL = f"https://github.com/Mamoussa1966/free-chat-app/releases/download/{RELEASE_TAG}/app-debug.apk"
ICON_URL = "https://github.com/Mamoussa1966/free-chat-app/releases/download/android-v1.0.17/ai_council_icon_512.png"
CHECKSUM_FILE_URL = f"{APK_URL}.sha256"


def test_catalog_card_opens_the_manual_download_landing_page():
    page = CATALOG.read_text(encoding="utf-8")
    assert 'href="download/"' in page
    assert "مجلس العقول" in page
    assert "AI Council" in page
    assert f"الإصدار {APP_VERSION_NAME}" in page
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
    assert "fddf284f421055d023cedfaf063b55591740f478d40292814ed57d97d3ad29c0" not in page
    assert "بصمة SHA-256 الرسمية مرفقة في ملف التحقق النصي لهذا الإصدار." in page
    assert "تحميل أحدث إصدار — Download APK" in page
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
    assert f"Android — الإصدار {APP_VERSION_NAME}" in page

def test_checksum_and_install_instructions_are_collapsible_and_headings_are_not_github_links():
    import re

    page = DOWNLOAD.read_text(encoding="utf-8")

    assert page.count('<details class="disclosure">') == 2
    assert '<summary>التحقق من سلامة الملف — SHA-256</summary>' in page
    assert '<summary>دليل تثبيت APK بالتفصيل — Android</summary>' in page
    assert '<details class="disclosure" open' not in page

    checksum_panel = page.split('<summary>التحقق من سلامة الملف — SHA-256</summary>', 1)[1].split('</details>', 1)[0]
    assert "بصمة SHA-256 الرسمية مرفقة في ملف التحقق النصي لهذا الإصدار." in checksum_panel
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
        APK_URL,
        CHECKSUM_FILE_URL,
        "../",
    ]


def test_mobile_logo_is_visually_lifted_and_whitespace_below_is_collapsed():
    page = DOWNLOAD.read_text(encoding="utf-8")

    # Keep the original image asset untouched; reposition it with layout CSS only.
    assert ICON_URL in page
    assert 'width="512"' in page and 'height="512"' in page
    assert "margin: -10px auto -25px;" in page
    assert "transform: translateY(-10px) scale(min(1.5, calc((100vw - 38px) / min(92vw, 34svh))));" in page
    assert "transform-origin: center bottom;" in page
    assert "margin: -8px auto -22px;" in page
    assert "transform: translateY(-8px) scale(min(1.5, calc((100vw - 32px) / min(92vw, 27svh))));" in page
    assert "transform-origin: center bottom;" in page
    assert "class=\"eyebrow\"" not in page
    assert ".eyebrow" not in page

    # The app card is first; navigation follows the card on phone layouts.
    panel = page.index('<section class="panel"')
    back = page.index('<a class="back"')
    assert panel < back
    mobile = page.split("@media (max-width: 600px)", 1)[1].split("@media (max-width: 600px) and", 1)[0]
    assert ".page {" in mobile and "min-height: 100svh;" in mobile
    assert ".panel {" in mobile and "justify-content: center;" in mobile
    assert "order: 1;" in mobile and "order: 2;" in mobile
    assert "width: min(92vw, 34svh);" in mobile
    assert "height: auto;" in mobile
    assert "max-width: min(92vw, 34svh);" in mobile
    assert "max-height: min(92vw, 34svh);" in mobile
    assert ".notice { order: 3;" in mobile
    assert "padding: 0 8px;" in mobile
    short = page.split("@media (max-width: 600px) and (max-height: 700px)", 1)[1]
    assert "width: min(92vw, 27svh);" in short
    assert "height: auto;" in short
    assert "max-width: min(92vw, 27svh);" in short
    assert "max-height: min(92vw, 27svh);" in short
    # Keep expanded installation instructions readable with natural scrolling.
    assert "overflow-y: hidden" not in page
    assert "body { overflow: hidden" not in page


def test_mobile_download_page_fits_phone_viewport_and_doubles_brand_dimensions():
    page = DOWNLOAD.read_text(encoding="utf-8")

    # Brand artwork uses a 450px desktop target, double the previous 225px mobile target.
    assert "@media (max-width: 600px)" in page
    assert "width: 450px;" in page
    assert "transform: scale(min(1.1, calc((100vw - 78px) / 450px)));" in page
    assert "height: 450px;" in page
    assert "max-width: min(92vw, 34svh);" in page

    # Use compact responsive spacing instead of clipping the page or forcing
    # a fixed-height viewport; opened disclosure content can still scroll.
    mobile_layout = page.split("@media (max-width: 600px)", 1)[1]
    assert "display: flex;" in mobile_layout
    assert "justify-content: center;" in mobile_layout
    assert "min-height: 100svh;" in mobile_layout
    assert "@media (max-width: 600px) and (max-height: 700px)" in page
    assert "max-width: min(92vw, 27svh);" in page
    assert "font-size: clamp(38px, 13vw, 52px);" in page
    assert "font-size: clamp(29px, 9.5vw, 38px);" in page
    assert "overflow-x: hidden" not in page
    assert "body { overflow: hidden" not in page

