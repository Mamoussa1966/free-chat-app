from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_webview_refreshes_hosted_ui_after_background_without_discarding_user_work():
    activity = (
        ROOT / "android/app/src/main/java/com/mamoussa/aicouncil/MainActivity.java"
    ).read_text(encoding="utf-8")
    source_checker = (
        ROOT / "android/tools/check_android_source.py"
    ).read_text(encoding="utf-8")
    emulator = (
        ROOT / "android/tools/verify_emulator.sh"
    ).read_text(encoding="utf-8")

    assert "WEBVIEW_REFRESH_AFTER_BACKGROUND_MS = 15_000L" in activity
    assert "SystemClock.elapsedRealtime() - pausedAtElapsedRealtime" in activity
    assert "maybeRefreshWebViewAfterForeground(backgroundDurationMs)" in activity
    assert "webView.getSettings().setCacheMode(WebSettings.LOAD_NO_CACHE)" in activity
    assert "webView.getSettings().setCacheMode(WebSettings.LOAD_DEFAULT)" in activity
    assert "webView.reload();" in activity
    assert "STATE_PROCESS_INSTANCE" in activity
    assert "PROCESS_INSTANCE_ID.equals(" in activity
    assert "WEBVIEW_STATE_RESTORE_SKIPPED=process_recreated" in activity

    safe_probe = activity.split("SAFE_WEBVIEW_REFRESH_SCRIPT =", 1)[1].split(
        "private WebView", 1
    )[0]
    assert "textarea" in safe_probe
    assert "[contenteditable=true]" in safe_probe
    assert "input[type=file]" in safe_probe
    assert "audio,video" in safe_probe
    assert "srcObject" in safe_probe
    assert "إيقاف التسجيل" in safe_probe
    assert "حذف التسجيل قبل الإرسال" in safe_probe
    assert "activeEditor" not in safe_probe
    assert "return !(hasDraft||hasFiles||hasMedia||pendingCapture);" in safe_probe
    assert "media[m].srcObject" in safe_probe
    assert "media[m].paused" in safe_probe
    assert "media[m].ended" in safe_probe
    assert "(!media[m].paused&&!media[m].ended)" in safe_probe
    assert "media[m].src||media[m].currentSrc" not in safe_probe
    assert "source.indexOf('blob:')===0" not in safe_probe
    assert "WEBVIEW_SAFE_REFRESH_MAX_CHECK_ATTEMPTS = 8" in activity
    assert "WEBVIEW_FOREGROUND_REFRESH=CHECK_RETRY" in activity
    assert "targetView.postDelayed(" in activity

    assert "fileChooserCallback != null" in activity
    assert "pendingAudioRequest != null" in activity
    assert "WEBVIEW_FOREGROUND_REFRESH=SKIPPED reason=unsent_user_content_or_active_media" in activity
    assert "webView.clearCache(" not in activity
    assert "cookieManager.removeAllCookies(" not in activity
    assert 'rendered ? "COMPLETE" : (errorPage ? "FAILED" : "TIMEOUT")' in activity

    assert "adb shell input keyevent KEYCODE_HOME" in emulator
    assert "WEBVIEW_FOREGROUND_REFRESH=STARTED" in emulator
    assert "WEBVIEW_FRESH_NETWORK_LOAD=COMPLETE" in emulator
    assert "WEBVIEW_FOREGROUND_REFRESH=PASS" in emulator
    assert "WEBVIEW_FRESH_NETWORK_LOAD=PASS" in emulator

    assert "selected attachments" in source_checker.lower()
