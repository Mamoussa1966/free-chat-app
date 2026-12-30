#!/usr/bin/env python3
"""Fail-closed source checks for the Android WebView wrapper and verified App Links."""

from pathlib import Path
import json
import re
import xml.etree.ElementTree as ET
import struct

ROOT = Path(__file__).resolve().parents[2]
ANDROID = "{http://schemas.android.com/apk/res/android}"
MANIFEST = ROOT / "android/app/src/main/AndroidManifest.xml"
SOURCE = ROOT / "android/app/src/main/java/com/mamoussa/aicouncil/MainActivity.java"
STRINGS = ROOT / "android/app/src/main/res/values/strings.xml"
UPDATE_MANAGER = ROOT / "android/app/src/main/java/com/mamoussa/aicouncil/AndroidUpdateManager.java"
UPDATE_RECEIVER = ROOT / "android/app/src/main/java/com/mamoussa/aicouncil/UpdateInstallReceiver.java"
UPDATE_WORKER = ROOT / "android/app/src/main/java/com/mamoussa/aicouncil/UpdateCheckWorker.java"
UPDATE_RELAY = ROOT / "android/app/src/main/java/com/mamoussa/aicouncil/AndroidUpdateRelay.java"
ASSET_LINKS = ROOT / "share/.well-known/assetlinks.json"
VERSION_PROPERTIES = ROOT / "android/version.properties"
BUILD_GRADLE = ROOT / "android/app/build.gradle.kts"
APP_LINK_HOST = "ai-council-share-page.onrender.com"
OWNER_SIGNING_FINGERPRINT = (
    "D5:CB:90:93:17:AB:A2:49:FA:3C:64:BE:5D:21:9E:79:"
    "5E:9A:22:88:CE:5C:33:45:61:93:44:27:9C:2E:54:D8"
)

tree = ET.parse(MANIFEST)
manifest = tree.getroot()
assert manifest.attrib.get("package") is None, "Namespace must be defined by Gradle, not duplicated in the manifest."

permissions = {
    node.attrib.get(ANDROID + "name")
    for node in manifest.findall("uses-permission")
}
assert permissions == {
    "android.permission.INTERNET",
    "android.permission.CAMERA",
    "android.permission.RECORD_AUDIO",
    "android.permission.MODIFY_AUDIO_SETTINGS",
    "android.permission.REQUEST_INSTALL_PACKAGES",
    "android.permission.POST_NOTIFICATIONS",
}, f"Unexpected Android permissions: {permissions}"

camera_features = {
    node.attrib.get(ANDROID + "name"): node
    for node in manifest.findall("uses-feature")
    if node.attrib.get(ANDROID + "name") in {
        "android.hardware.camera",
        "android.hardware.camera.any",
    }
}
for camera_feature in ("android.hardware.camera", "android.hardware.camera.any"):
    assert camera_feature in camera_features
    assert camera_features[camera_feature].attrib.get(ANDROID + "required") == "false", (
        f"{camera_feature} must remain optional; capture is an on-demand feature."
    )

application = manifest.find("application")
assert application is not None
assert application.attrib.get(ANDROID + "usesCleartextTraffic") == "false"
assert application.attrib.get(ANDROID + "allowBackup") == "false"
assert application.attrib.get(ANDROID + "icon") == "@mipmap/ic_launcher"
assert application.attrib.get(ANDROID + "roundIcon") == "@mipmap/ic_launcher_round"

receiver = application.find("receiver")
assert receiver is not None, "Package installer status receiver is required."
assert receiver.attrib.get(ANDROID + "name") == ".UpdateInstallReceiver"
assert receiver.attrib.get(ANDROID + "exported") == "false"

activity = application.find("activity")
assert activity is not None
assert activity.attrib.get(ANDROID + "exported") == "true"
assert activity.attrib.get(ANDROID + "name") == ".MainActivity"

app_link_filters = [
    item for item in activity.findall("intent-filter")
    if item.attrib.get(ANDROID + "autoVerify") == "true"
]
assert app_link_filters, "Verified Android App Links intent filter is required."
verified_schemes = set()
for intent_filter in app_link_filters:
    actions = {node.attrib.get(ANDROID + "name") for node in intent_filter.findall("action")}
    categories = {node.attrib.get(ANDROID + "name") for node in intent_filter.findall("category")}
    assert "android.intent.action.VIEW" in actions
    assert "android.intent.category.DEFAULT" in categories
    assert "android.intent.category.BROWSABLE" in categories
    for data in intent_filter.findall("data"):
        if data.attrib.get(ANDROID + "host") == APP_LINK_HOST:
            verified_schemes.add(data.attrib.get(ANDROID + "scheme"))
            assert data.attrib.get(ANDROID + "pathPrefix") == "/"
assert {"https", "http"}.issubset(verified_schemes), "Share host must support verified HTTP/HTTPS App Link declarations."

asset_statements = json.loads(ASSET_LINKS.read_text(encoding="utf-8"))
matching_statements = [
    statement for statement in asset_statements
    if "delegate_permission/common.handle_all_urls" in statement.get("relation", [])
    and statement.get("target", {}).get("namespace") == "android_app"
    and statement.get("target", {}).get("package_name") == "com.mamoussa.aicouncil"
]
assert len(matching_statements) == 1, "Digital Asset Links must authorize exactly the AI Council package."
assert matching_statements[0]["target"].get("sha256_cert_fingerprints") == [
    OWNER_SIGNING_FINGERPRINT
], "Digital Asset Links fingerprint must match the persistent owner signing certificate."

version_values = {}
for line in VERSION_PROPERTIES.read_text(encoding="utf-8").splitlines():
    if "=" in line and not line.strip().startswith("#"):
        key, value = line.split("=", 1)
        version_values[key.strip()] = value.strip()
version_code = version_values.get("appVersionCode", "")
version_name = version_values.get("appVersionName", "")
assert version_code.isdigit(), "Android release versionCode must be numeric."
version_match = re.fullmatch(r"1\.0\.(\d+)", version_name)
assert version_match, "Android release versionName must use the 1.0.N sequence."
assert version_code == version_match.group(1), "Android versionCode must match the 1.0.N patch number."

build_gradle = BUILD_GRADLE.read_text(encoding="utf-8")
assert "release {" in build_gradle and "isDebuggable = false" in build_gradle
assert "isMinifyEnabled = false" in build_gradle
assert "WebView.setWebContentsDebuggingEnabled(false);" in SOURCE.read_text(encoding="utf-8")

source = SOURCE.read_text(encoding="utf-8")
assert '"https://free-chat-app-mgbqhrgxmuryjfk2dwxgkv.streamlit.app.streamlit.app"' in source
assert '"free-chat-app-mgbqhrgxmuryjfk2dwxgkv.streamlit.app.streamlit.app"' in source
assert '"https://ai-council-streamlit-compat.electroplating-engineer.workers.dev"' in source
assert '"ai-council-streamlit-compat.electroplating-engineer.workers.dev"' in source
assert "Build.VERSION.SDK_INT <= Build.VERSION_CODES.M" in source
required_source_fragments = [
    'private static final String STREAMLIT_APP_URL =',
    'private static final String STREAMLIT_APP_HOST =',
    'private static final String API23_COMPAT_WORKER_APP_URL =',
    'private static final String API23_COMPAT_WORKER_APP_HOST =',
    'private String getAppUrl()',
    'private String getAppHost()',
    'webView.loadUrl(getAppUrl());',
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
    'if (!mainFrameLoadFailed && !webViewModuleSupportBlocked)',
    'webViewModuleSupportCheckStarted',
    'webViewModuleSupportCheckStarted = false;',
    'webViewModuleSupportBlocked',
    'logCompatibilityPanelVisibility(checkedUrl)',
    'addOnGlobalLayoutListener(',
    'removeOnGlobalLayoutListener(this)',
    'MODULE_SUPPORT=UNSUPPORTED; COMPATIBILITY_PANEL=',
    'getGlobalVisibleRect(panelBounds)',
    'getGlobalVisibleRect(warningBounds)',
    'getGlobalVisibleRect(browserBounds)',
    'WARNING_TEXT_VISIBLE=',
    'OPEN_BROWSER_VISIBLE=',
    "view.evaluateJavascript(",
    'mainFrameLoadFailed = true;',
    'handler.cancel()',
    'request.getOrigin()',
    'request.grant(new String[]{PermissionRequest.RESOURCE_AUDIO_CAPTURE})',
    'request.grant(new String[]{PermissionRequest.RESOURCE_VIDEO_CAPTURE})',
    'PermissionRequest.RESOURCE_VIDEO_CAPTURE',
    'private PermissionRequest pendingCameraRequest;',
    'CAMERA_PERMISSION_REQUEST',
    'Manifest.permission.CAMERA',
    "label.indexOf('حذف التسجيلات والتفريغات')",
    'STATE_PROCESS_INSTANCE',
    'PROCESS_INSTANCE_ID',
    'WEBVIEW_REFRESH_AFTER_BACKGROUND_MS',
    'SAFE_WEBVIEW_REFRESH_SCRIPT',
    '#ai-council-request-execution-in-progress',
    '#ai-council-submission-cycle[data-pending=true]',
    'SystemClock.elapsedRealtime()',
    'maybeRefreshWebViewAfterForeground(backgroundDurationMs)',
    'WebSettings.LOAD_NO_CACHE',
    'WebSettings.LOAD_DEFAULT',
    'WEBVIEW_FOREGROUND_REFRESH=CHECKING_SAFE_TO_RELOAD',
    'WEBVIEW_FOREGROUND_REFRESH=STARTED',
    'unsent_user_content_or_active_media',
    'WEBVIEW_STATE_RESTORE_SKIPPED=process_recreated',
    'rendered ? "COMPLETE" : (errorPage ? "FAILED" : "TIMEOUT")',
    'private Button refreshUiButton;',
    'import android.view.MotionEvent;',
    'import android.view.ViewConfiguration;',
    'private static final String REFRESH_POSITION_PREFERENCES =',
    'private void installRefreshButtonDragging(FrameLayout root)',
    'private boolean refreshButtonTouchActive;',
    'private void moveRefreshButtonFromTouch(',
    '|| refreshButtonTouchActive',
    'moveRefreshButtonFromTouch(root, view, finalDeltaX, finalDeltaY);',
    'MotionEvent.ACTION_DOWN',
    'MotionEvent.ACTION_MOVE',
    'MotionEvent.ACTION_UP',
    'ViewConfiguration.get(this).getScaledTouchSlop()',
    'getSharedPreferences(REFRESH_POSITION_PREFERENCES, MODE_PRIVATE)',
    'refreshUiButton.setOnTouchListener(',
    'view.performClick();',
    'root.requestDisallowInterceptTouchEvent(true);',
    'WEBVIEW_REFRESH_BUTTON_TOUCH=DOWN',
    'WEBVIEW_REFRESH_BUTTON_TOUCH=DRAG_STARTED',
    'WEBVIEW_REFRESH_BUTTON_POSITION=SAVED',
    'private void positionRefreshButton(FrameLayout root)',
    'Gravity.TOP | Gravity.LEFT',
    'refreshBackground.setColor(0xF214243B);',
    'refreshBackground.setCornerRadius(dp(999));',
    'refreshBackground.setStroke(dp(1), 0xCCFFFFFF);',
    'refreshUiButton.setElevation(dp(4));',
    'root.addOnLayoutChangeListener(',
    'private void onUserRefreshClicked()',
    'R.string.web_ui_refresh_button',
    'evaluateJavascript(SAFE_WEBVIEW_REFRESH_SCRIPT',
    'evaluateJavascript(UI_REVISION_SCRIPT',
    'beginFreshWebViewLoad("user_requested_update", true);',
    'finishUserInitiatedUiRefresh(rendered, domResult);',
    "uiRevision='+encodeURIComponent(uiRevision)",
    'WEBVIEW_USER_REFRESH=UPDATED',
    'state_changed_before_navigation',
    'private void finishUserInitiatedUiRefresh(boolean rendered, String domResult)',
]
for fragment in required_source_fragments:
    assert fragment in source, f"Required WebView/Turnstile behavior check missing: {fragment}"

video_permission_policy = source.split(
    "private void handleWebPermissionRequest(PermissionRequest request)", 1
)[1].split("    @Override\n    public void onRequestPermissionsResult", 1)[0]
assert "origin != null" in video_permission_policy
assert '"https".equalsIgnoreCase(origin.getScheme())' in video_permission_policy
assert "origin.getUserInfo() == null" in video_permission_policy
assert "getAppHost().equalsIgnoreCase(host)" in video_permission_policy
assert "(origin.getPort() == -1 || origin.getPort() == 443)" in video_permission_policy
assert "resources.length != 1" in video_permission_policy
assert "PermissionRequest.RESOURCE_VIDEO_CAPTURE.equals(resource)" in video_permission_policy
assert "Manifest.permission.CAMERA" in video_permission_policy
assert "new String[]{Manifest.permission.CAMERA}" in video_permission_policy
assert "CAMERA_PERMISSION_REQUEST" in video_permission_policy
assert "request.deny()" in video_permission_policy

refresh_completion = source.split(
    "private void finishUserInitiatedUiRefresh(", 1
)[1].split("private void onUserRefreshClicked()", 1)[0]
assert refresh_completion.count("Toast.makeText") == 1, (
    "Only a genuine WebView refresh failure may produce a completion notification."
)
assert "R.string.web_ui_refresh_failed" in refresh_completion

# Retired normal-completion Toasts must not exist in resources or Android Java sources.
retired_refresh_completion_key = "web_ui_refresh_loaded_unverified"
retired_refresh_completion_text = "تمت إعادة تحميل الواجهة، لكن تعذر مقارنة بصمة الإصدار السابقة."
strings_source = STRINGS.read_text(encoding="utf-8")
assert f'name="{retired_refresh_completion_key}"' not in strings_source
assert retired_refresh_completion_text not in strings_source
java_source_root = ROOT / "android/app/src/main/java"
for java_path in java_source_root.rglob("*.java"):
    java_source = java_path.read_text(encoding="utf-8")
    assert retired_refresh_completion_key not in java_source, (
        f"Retired refresh completion message is still referenced in {java_path}."
    )
for completion_message in (
    "web_ui_refresh_loaded_unverified",
    "web_ui_refresh_updated",
    "web_ui_refresh_current",
    "web_ui_refresh_loaded_verified",
):
    assert f"R.string.{completion_message}" not in refresh_completion, (
        f"Routine WebView refresh completion must remain silent: {completion_message}"
    )

assert "Gravity.TOP | Gravity.RIGHT" not in source, "Native refresh card must not remain in the upper-right corner."
assert "addJavascriptInterface(" not in source, "Do not expose a JavaScript-to-native bridge."
assert "webView.clearCache(" not in source, "A UI refresh must not clear WebView storage."
assert "cookieManager.removeAllCookies(" not in source, "A UI refresh must preserve authenticated cookies."
assert "window.frames.length" in source and "frameDoc=window.frames[f].document" in source, (
    "Foreground refresh must inspect accessible same-origin component frames."
)
assert "for(var d=0;d<docs.length;d++){var doc=docs[d]" in source, (
    "Foreground refresh must apply safety checks to every accessible document."
)
assert "doc.querySelector('.st-key-council-composer-panel')" in source, (
    "Foreground refresh must identify the actual message composer."
)
assert "scope.querySelectorAll('textarea,input[type=text]" in source, (
    "Foreground refresh must protect unsubmitted text in the composer, not unrelated app fields."
)
assert "scope.querySelectorAll('input[type=file]')" in source, (
    "Foreground refresh must protect selected composer attachments."
)
assert "scope.querySelectorAll('button')" in source, (
    "Foreground refresh must inspect only composer recorder controls."
)
assert "var actionable=!button.disabled&&button.getAttribute('aria-disabled')!=='true';" in source, (
    "Disabled recorder/delete controls must not be treated as pending user content."
)
assert "doc.querySelectorAll('audio,video')" in source, (
    "Foreground refresh must protect active media in the page and components."
)
assert "media[m].srcObject" in source, (
    "Foreground refresh must preserve a live MediaRecorder preview."
)

update_manager = UPDATE_MANAGER.read_text(encoding="utf-8")
required_update_fragments = [
    "AndroidUpdateRelay.RELEASES_API",
    "AndroidUpdateRelay.validateAssetUrl",
    "AndroidUpdateRelay.openHttpsStream",
    'Pattern.compile("^android-v1\\\\.0\\\\.(\\\\d+)$")',
    'MessageDigest.getInstance("SHA-256")',
    "AndroidUpdateSignatureVerifier.getArchivePackageInfo(",
    "AndroidUpdateSignatureVerifier.getInstalledPackageInfo(",
    "AndroidUpdateSignatureVerifier.hasMatchingSingleSigner(installed, candidate)",
    "PackageInstaller.SessionParams.USER_ACTION_REQUIRED",
    "session.commit(statusPendingIntent.getIntentSender())",
    "commitAttempted = true;",
    "commitSubmitted = true;",
    "if (!commitAttempted)",
    "UPDATE_PACKAGE_INSTALL_COMMIT_ATTEMPTED",
    "UPDATE_PACKAGE_INSTALL_COMMIT_SUBMITTED",
    "UPDATE_PACKAGE_INSTALL_COMMIT_RESULT_UNCERTAIN",
    "UPDATE_PACKAGE_INSTALL_POST_COMMIT_ERROR",
    "Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES",
]
for fragment in required_update_fragments:
    assert fragment in update_manager, f"Required safe update behavior missing: {fragment}"

# Keep the platform-specific archive flags and legacy metadata fallback in the
# single verifier shared by both foreground and WorkManager paths.
signature_verifier = (
    ROOT / "android/app/src/main/java/com/mamoussa/aicouncil/AndroidUpdateSignatureVerifier.java"
).read_text(encoding="utf-8")
required_signer_fragments = [
    "manager.getPackageArchiveInfo(apkFile.getAbsolutePath(), archiveSigningFlags())",
    "PackageManager.GET_SIGNING_CERTIFICATES | PackageManager.GET_SIGNATURES",
    "getApkContentsSigners()",
    "currentSigners != null && currentSigners.length > 0",
    "info.signatures == null ? new Signature[0] : info.signatures",
    "installedSigners.length == 1",
    "candidateSigners.length == 1",
    "installedSigners[0].equals(candidateSigners[0])",
]
for fragment in required_signer_fragments:
    assert fragment in signature_verifier, f"Required shared signer behavior missing: {fragment}"

worker_source = UPDATE_WORKER.read_text(encoding="utf-8")
required_worker_signer_fragments = [
    "AndroidUpdateSignatureVerifier.getArchivePackageInfo(",
    "AndroidUpdateSignatureVerifier.getInstalledPackageInfo(",
    "AndroidUpdateSignatureVerifier.hasMatchingSingleSigner(installed, candidate)",
]
for fragment in required_worker_signer_fragments:
    assert fragment in worker_source, f"Background updater signer behavior missing: {fragment}"

relay_source = UPDATE_RELAY.read_text(encoding="utf-8")
for path_name, updater_source in (("foreground", update_manager), ("background", worker_source)):
    assert "AndroidUpdateRelay.RELEASES_API" in updater_source, (
        f"{path_name} updater must use the shared Worker metadata endpoint."
    )
    assert "AndroidUpdateRelay.validateAssetUrl" in updater_source, (
        f"{path_name} updater must use the shared Worker asset validator."
    )
    assert "AndroidUpdateRelay.openHttpsStream" in updater_source, (
        f"{path_name} updater must use the shared Worker HTTPS transport."
    )
    assert "api.github.com/repos/Mamoussa1966/free-chat-app/releases?per_page=30" not in updater_source
    assert "setInstanceFollowRedirects(true)" not in updater_source

assert 'ai-council-streamlit-compat.electroplating-engineer.workers.dev' in relay_source
assert '"/__updates/releases"' in relay_source
assert '"/__updates/assets/' in relay_source
assert "setInstanceFollowRedirects(false)" in relay_source
assert "setInstanceFollowRedirects(true)" not in relay_source
assert "https://api.github.com/repos/Mamoussa1966/free-chat-app/releases?per_page=30" not in relay_source

download_flow = update_manager.split("private void downloadAndPrepareUpdate()", 1)[1].split(
    "private void resumePendingUpdate(", 1
)[0]
resume_flow = update_manager.split("private void resumePendingUpdate(", 1)[1].split(
    "private void showPreparedUpdate()", 1
)[0]
click_flow = update_manager.split("private void onUpdateClicked()", 1)[1].split(
    "private void downloadAndPrepareUpdate()", 1
)[0]
assert ".putBoolean(PREF_PENDING_REQUIRES_TAP, true)" in download_flow
assert "installPendingUpdate(" not in download_flow, "Downloading an update must never open PackageInstaller."
assert "installPendingUpdate(" not in resume_flow, "Activity resume must never open PackageInstaller."
assert "installPendingUpdate(pending)" in click_flow, "Only the explicit update-button handler may start installation."

worker_source = UPDATE_WORKER.read_text(encoding="utf-8")
assert ".putBoolean(AndroidUpdateManager.PREF_PENDING_REQUIRES_TAP, true)" in worker_source
receiver_source = UPDATE_RECEIVER.read_text(encoding="utf-8")
assert "INSTALL_FAILED_ABORTED" in receiver_source
assert "status == PackageInstaller.STATUS_FAILURE_ABORTED" in receiver_source
assert "sanitizeStatusDetail" in receiver_source
assert "statusDetail=" in receiver_source
assert "last_install_status_detail" in receiver_source
assert "PACKAGE_INSTALL_CONFIRMATION_LAUNCHED" in receiver_source
assert "PACKAGE_INSTALL_CONFIRMATION_LAUNCH_FAILED" in receiver_source
assert "R.string.update_install_aborted" in receiver_source
assert "androidx.work:work-runtime:2.10.1" in BUILD_GRADLE.read_text(encoding="utf-8")
assert "UpdateCheckWorker.schedule(this)" in SOURCE.read_text(encoding="utf-8")
assert "PeriodicWorkRequest" in worker_source and "12, TimeUnit.HOURS" in worker_source
assert "ExistingPeriodicWorkPolicy.UPDATE" in worker_source
assert "ExistingPeriodicWorkPolicy.KEEP" not in worker_source
assert "BACKGROUND_UPDATE_WORK_ENQUEUE_REQUESTED policy=UPDATE" in worker_source
assert "BACKGROUND_UPDATE_WORK_ENQUEUE=SUCCESS policy=UPDATE" in worker_source
assert "BACKGROUND_UPDATE_WORK_ENQUEUE=FAILED type=" in worker_source
assert "BACKGROUND_UPDATE_WORK_STATE count=" in worker_source
assert "PREF_PENDING_APK" in worker_source and "MessageDigest.getInstance(\"SHA-256\")" in worker_source
assert "AndroidUpdateSignatureVerifier.getArchivePackageInfo(" in worker_source
assert "AndroidUpdateSignatureVerifier.getInstalledPackageInfo(" in worker_source
assert "AndroidUpdateSignatureVerifier.hasMatchingSingleSigner(installed, candidate)" in worker_source
assert "getPackageArchiveInfo(" not in worker_source
assert "getApkContentsSigners()" not in worker_source
assert "POST_NOTIFICATIONS" in MANIFEST.read_text(encoding="utf-8")
receiver_source = UPDATE_RECEIVER.read_text(encoding="utf-8")
assert "PackageInstaller.STATUS_PENDING_USER_ACTION" in receiver_source
assert "context.startActivity(confirmation)" in receiver_source
assert "PREF_PENDING_APK" in receiver_source and "STATUS_SUCCESS" in receiver_source
assert "setAllowUniversalAccessFromFileURLs(true)" not in source
assert "setAllowFileAccessFromFileURLs(true)" not in source
assert 'android:usesCleartextTraffic="true"' not in MANIFEST.read_text(encoding="utf-8")


native_refresh_test = ROOT / "android/tools/verify_native_ui_refresh.py"
native_refresh_test_source = native_refresh_test.read_text(encoding="utf-8")
for fragment in (
    'LABEL = "تحديث التطبيق"',
    're.fullmatch(r"\\[(\\d+),(\\d+)\\]\\[(\\d+),(\\d+)\\]", bounds)',
    '"WEBVIEW_USER_REFRESH=STARTED"',
    '"WEBVIEW_FRESH_NETWORK_LOAD=COMPLETE"',
    '"WEBVIEW_USER_REFRESH=UPDATED"',
    '"WEBVIEW_USER_REFRESH=ALREADY_CURRENT"',
    '"WEBVIEW_USER_REFRESH=LOADED_UNVERIFIED"',
    'ANDROID_NATIVE_UI_REFRESH=PASS',
):
    assert fragment in native_refresh_test_source, (
        f"Native UI refresh acceptance contract missing: {fragment}"
    )

emulator_script = (ROOT / "android/tools/verify_emulator.sh").read_text(encoding="utf-8")
assert "python3 android/tools/verify_native_ui_refresh.py" in emulator_script
assert "ANDROID_LEGACY_REFRESH_TOAST=ABSENT" in emulator_script
assert "LEGACY_REFRESH_TOAST_TEXT" in native_refresh_test_source

icon = ROOT / "android/store-assets/ai_council_icon_512.png"
assert icon.is_file(), "Generated 512x512 store icon is missing."
data = icon.read_bytes()
assert data.startswith(b"\x89PNG\r\n\x1a\n"), "Store icon is not a PNG."
width, height = struct.unpack(">II", data[16:24])
assert (width, height) == (512, 512), f"Store icon must be square 512x512, found {width}x{height}."

print("ANDROID_MANIFEST_PERMISSION_POLICY=PASS")
print("ANDROID_WEBVIEW_SECURITY_POLICY=PASS")
print("ANDROID_RELEASE_NOT_DEBUGGABLE=PASS")
print("ANDROID_TURNSTILE_WEBVIEW_POLICY=PASS")
print("ANDROID_VISIBLE_LOAD_ERROR_AND_RETRY=PASS")
print("ANDROID_SIGNED_IN_PLACE_UPDATE_POLICY=PASS")
print("ANDROID_UPDATER_EXPLICIT_USER_CONSENT=PASS")
print("ANDROID_BACKGROUND_PERIODIC_UPDATE_POLICY=PASS")
print("ANDROID_APP_LINK_MANIFEST_AND_ASSET_ASSOCIATION=PASS")
print("ANDROID_APP_LINK_RELEASE_VERSION=PASS")
print("ANDROID_APP_ICON_512=PASS")
