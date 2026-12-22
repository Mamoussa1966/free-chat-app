import json
from pathlib import Path
import struct
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
ANDROID_NS = "{http://schemas.android.com/apk/res/android}"
APP_LINK_HOST = "ai-council-share-page.onrender.com"
VERSION_PROPERTIES = {}
for line in (ROOT / "android/version.properties").read_text(encoding="utf-8").splitlines():
    if line.strip() and not line.lstrip().startswith("#") and "=" in line:
        key, value = line.split("=", 1)
        VERSION_PROPERTIES[key.strip()] = value.strip()
APP_VERSION_CODE = VERSION_PROPERTIES["appVersionCode"]
APP_VERSION_NAME = VERSION_PROPERTIES["appVersionName"]
RELEASE_TAG = f"android-v{APP_VERSION_NAME}"
APK_URL = f"https://github.com/Mamoussa1966/free-chat-app/releases/download/{RELEASE_TAG}/app-debug.apk"
LOGO_URL = "https://ai-council-share-page.onrender.com/ai_council_brand.png"
ICON_URL = "https://github.com/Mamoussa1966/free-chat-app/releases/download/android-v1.0.17/ai_council_icon_512.png"
LOGO_PATH = ROOT / "share/ai_council_brand.png"
SIGNING_FINGERPRINT = (
    "D5:CB:90:93:17:AB:A2:49:FA:3C:64:BE:5D:21:9E:79:"
    "5E:9A:22:88:CE:5C:33:45:61:93:44:27:9C:2E:54:D8"
)


def test_android_manifest_declares_verified_app_links_for_share_host():
    manifest = ET.parse(ROOT / "android/app/src/main/AndroidManifest.xml").getroot()
    activity = manifest.find("./application/activity")
    assert activity is not None

    app_link_filters = [
        item for item in activity.findall("intent-filter")
        if item.attrib.get(ANDROID_NS + "autoVerify") == "true"
    ]
    assert app_link_filters, "MainActivity must declare a verified Android App Link."

    schemes = set()
    for intent_filter in app_link_filters:
        actions = {node.attrib.get(ANDROID_NS + "name") for node in intent_filter.findall("action")}
        categories = {node.attrib.get(ANDROID_NS + "name") for node in intent_filter.findall("category")}
        assert "android.intent.action.VIEW" in actions
        assert "android.intent.category.DEFAULT" in categories
        assert "android.intent.category.BROWSABLE" in categories
        for data in intent_filter.findall("data"):
            if data.attrib.get(ANDROID_NS + "host") == APP_LINK_HOST:
                schemes.add(data.attrib.get(ANDROID_NS + "scheme"))
                assert data.attrib.get(ANDROID_NS + "pathPrefix") == "/"
    assert {"https", "http"}.issubset(schemes)


def test_assetlinks_json_matches_the_published_package_and_owner_signer():
    assetlinks_path = ROOT / "share/.well-known/assetlinks.json"
    statements = json.loads(assetlinks_path.read_text(encoding="utf-8"))
    matches = [
        statement for statement in statements
        if "delegate_permission/common.handle_all_urls" in statement.get("relation", [])
        and statement.get("target", {}).get("namespace") == "android_app"
        and statement.get("target", {}).get("package_name") == "com.mamoussa.aicouncil"
    ]
    assert len(matches) == 1
    assert matches[0]["target"]["sha256_cert_fingerprints"] == [SIGNING_FINGERPRINT]


def test_share_link_has_google_play_style_app_card_and_direct_android_fallback():
    page = (ROOT / "share/index.html").read_text(encoding="utf-8")
    version = (ROOT / "android/version.properties").read_text(encoding="utf-8")

    # Public Android download entry points track android/version.properties.
    assert f"appVersionCode={APP_VERSION_CODE}" in version
    assert f"appVersionName={APP_VERSION_NAME}" in version
    assert f"{RELEASE_TAG}/app-debug.apk" in APK_URL
    assert ("android-v1.0." + "15") not in page
    assert 'rel="canonical" href="https://ai-council-share-page.onrender.com/"' in page
    assert 'property="og:image" content="' + LOGO_URL + '"' in page
    assert 'property="og:image:secure_url" content="' + LOGO_URL + '"' in page
    assert 'name="twitter:image" content="' + LOGO_URL + '"' in page
    assert 'rel="icon" type="image/png" href="' + LOGO_URL + '"' in page
    assert page.count(LOGO_URL) == 4
    assert page.count("<img ") == 1
    assert '<section class="app-card" aria-label="بطاقة تطبيق مجلس العقول">' in page
    assert '<img class="app-icon" src="' + ICON_URL + '" alt="الشعار الأصلي لتطبيق مجلس العقول — AI Council" width="512" height="512">' in page
    assert '<div class="app-info">' in page
    assert "<h1>مجلس العقول</h1>" in page
    assert '<div class="english">AI Council</div>' in page
    assert f"الإصدار {APP_VERSION_NAME}" in page
    assert "ملف APK الرسمي" in page
    assert 'window.location.replace(apkUrl)' in page
    assert 'var isAndroid = /Android/i.test(navigator.userAgent || "")' in page
    assert APK_URL in page
    assert "هذا الإصدار مخصص لأجهزة Android فقط." in page


def test_android_app_link_uses_the_same_single_share_host_as_social_preview():
    manifest = (ROOT / "android/app/src/main/AndroidManifest.xml").read_text(encoding="utf-8")
    page = (ROOT / "share/index.html").read_text(encoding="utf-8")
    assert APP_LINK_HOST in manifest
    assert 'href="https://ai-council-share-page.onrender.com/"' in page


def test_share_preview_logo_is_a_local_static_png_and_matches_metadata():
    image_bytes = LOGO_PATH.read_bytes()
    assert image_bytes[:8] == bytes((137, 80, 78, 71, 13, 10, 26, 10))
    width, height = struct.unpack(">II", image_bytes[16:24])
    assert (width, height) == (1536, 1024)

    page = (ROOT / "share/index.html").read_text(encoding="utf-8")
    assert page.count(LOGO_URL) == 4
    assert f'property="og:image" content="{LOGO_URL}"' in page
    assert f'property="og:image:secure_url" content="{LOGO_URL}"' in page
    assert f'name="twitter:image" content="{LOGO_URL}"' in page
    assert f'rel="icon" type="image/png" href="{LOGO_URL}"' in page
    assert f'<img class="app-icon" src="{ICON_URL}"' in page
    assert "github.com/Mamoussa1966/free-chat-app/releases/download/android-v1.0.12/ai_council_icon_512.png" not in page
