#!/usr/bin/env python3
"""Fail-closed source checks for the Android WebView wrapper."""

from pathlib import Path
import xml.etree.ElementTree as ET
import struct

ROOT = Path(__file__).resolve().parents[2]
ANDROID = "{http://schemas.android.com/apk/res/android}"
MANIFEST = ROOT / "android/app/src/main/AndroidManifest.xml"
SOURCE = ROOT / "android/app/src/main/java/com/mamoussa/aicouncil/MainActivity.java"

tree = ET.parse(MANIFEST)
manifest = tree.getroot()
assert manifest.attrib.get("package") is None, "Namespace must be defined by Gradle, not duplicated in the manifest."

permissions = {
    node.attrib.get(ANDROID + "name")
    for node in manifest.findall("uses-permission")
}
assert permissions == {
    "android.permission.INTERNET",
    "android.permission.RECORD_AUDIO",
}, f"Unexpected Android permissions: {permissions}"

application = manifest.find("application")
assert application is not None
assert application.attrib.get(ANDROID + "usesCleartextTraffic") == "false"
assert application.attrib.get(ANDROID + "allowBackup") == "false"
assert application.attrib.get(ANDROID + "icon") == "@mipmap/ic_launcher"
assert application.attrib.get(ANDROID + "roundIcon") == "@mipmap/ic_launcher_round"

activity = application.find("activity")
assert activity is not None
assert activity.attrib.get(ANDROID + "exported") == "true"
assert activity.attrib.get(ANDROID + "name") == ".MainActivity"

source = SOURCE.read_text(encoding="utf-8")
required_source_fragments = [
    'private static final String APP_URL =',
    'private static final String APP_HOST =',
    'settings.setJavaScriptEnabled(true)',
    'settings.setDomStorageEnabled(true)',
    'settings.setAllowFileAccess(false)',
    'settings.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW)',
    'cookieManager.setAcceptCookie(true)',
    'cookieManager.setAcceptThirdPartyCookies(webView, true)',
    '"challenges.cloudflare.com".equalsIgnoreCase(host)',
    '"about:blank".equals(aboutUrl)',
    '"about:srcdoc".equals(aboutUrl)',
    'isHostOrSubdomain(host, "streamlit.app")',
    'isHostOrSubdomain(host, "streamlit.io")',
    'onReceivedHttpError(',
    'showLoadError(',
    'private void retryLoad()',
    'private boolean mainFrameLoadFailed = false;',
    'if (!mainFrameLoadFailed)',
    'mainFrameLoadFailed = true;',
    'handler.cancel()',
    'request.getOrigin()',
    'request.grant(new String[]{PermissionRequest.RESOURCE_AUDIO_CAPTURE})',
]
for fragment in required_source_fragments:
    assert fragment in source, f"Required WebView/Turnstile behavior check missing: {fragment}"

assert "addJavascriptInterface(" not in source, "Do not expose a JavaScript-to-native bridge."
assert "setAllowUniversalAccessFromFileURLs(true)" not in source
assert "setAllowFileAccessFromFileURLs(true)" not in source
assert 'android:usesCleartextTraffic="true"' not in MANIFEST.read_text(encoding="utf-8")

icon = ROOT / "android/store-assets/ai_council_icon_512.png"
assert icon.is_file(), "Generated 512x512 store icon is missing."
data = icon.read_bytes()
assert data.startswith(b"\x89PNG\r\n\x1a\n"), "Store icon is not a PNG."
width, height = struct.unpack(">II", data[16:24])
assert (width, height) == (512, 512), f"Store icon must be square 512x512, found {width}x{height}."

print("ANDROID_MANIFEST_PERMISSION_POLICY=PASS")
print("ANDROID_WEBVIEW_SECURITY_POLICY=PASS")
print("ANDROID_TURNSTILE_WEBVIEW_POLICY=PASS")
print("ANDROID_VISIBLE_LOAD_ERROR_AND_RETRY=PASS")
print("ANDROID_APP_ICON_512=PASS")
