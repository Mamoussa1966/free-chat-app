from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_webview_refreshes_hosted_ui_after_background_without_discarding_user_work():
    activity = (
        ROOT / "android/app/src/main/java/com/mamoussa/aicouncil/MainActivity.java"
    ).read_text(encoding="utf-8")
    source_checker = (
        ROOT / "android/tools/check_android_source.py"
    ).read_text(encoding="utf-8")
    app_source = (ROOT / "main.py").read_text(encoding="utf-8")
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
    assert "var composer=doc.querySelector('.st-key-council-composer-panel');" in safe_probe
    assert "var inComposer=!!composer;" in safe_probe
    assert "frameElement.closest('.st-key-council-composer-panel')" in safe_probe
    assert "var scope=composer||doc;" in safe_probe
    assert "scope.querySelectorAll('textarea,input[type=text]" in safe_probe
    assert "scope.querySelectorAll('input[type=file]')" in safe_probe
    assert "scope.querySelectorAll('button')" in safe_probe
    assert "var actionable=!button.disabled&&button.getAttribute('aria-disabled')!=='true';" in safe_probe
    assert "pendingExecution=false" in safe_probe
    assert "#ai-council-request-execution-in-progress" in safe_probe
    assert "#ai-council-submission-cycle[data-pending=true]" in safe_probe
    assert "pendingExecution=true" in safe_probe
    assert "if(!actionable){continue;}" in safe_probe
    assert "audio,video" in safe_probe
    assert "srcObject" in safe_probe
    assert "إيقاف التسجيل" in safe_probe
    assert "حذف التسجيل قبل الإرسال" in safe_probe
    assert "activeEditor" not in safe_probe
    assert "return !(hasDraft||hasFiles||hasMedia||pendingCapture||pendingExecution);" in safe_probe
    assert "id='ai-council-submission-cycle'" in app_source
    assert "submission_pending_for_chat or send_clicked" in app_source
    assert app_source.index("id='ai-council-submission-cycle'") < app_source.index(
        'st.session_state["_council_submission_in_progress"] = {'
    )
    request_block = app_source.split("with send_status_slot.container():", 1)[1].split(
        "except BaseException:", 1
    )[0]
    execution_marker_position = request_block.index(
        'id="ai-council-request-execution-in-progress"'
    )
    spinner_position = request_block.index('with st.spinner("جارٍ"):')
    council_call_position = request_block.index("results = _run_council(")
    assert execution_marker_position < spinner_position < council_call_position
    assert "media[m].srcObject" in safe_probe
    assert "media[m].paused" in safe_probe
    assert "media[m].ended" in safe_probe
    assert "(!media[m].paused&&!media[m].ended)" in safe_probe
    assert "media[m].src||media[m].currentSrc" not in safe_probe
    assert "source.indexOf('blob:')===0" not in safe_probe
    assert "WEBVIEW_SAFE_REFRESH_MAX_CHECK_ATTEMPTS = 8" in activity
    assert "WEBVIEW_FOREGROUND_REFRESH=CHECK_RETRY" in activity
    assert "targetView.postDelayed(" in activity
    # Hidden/non-visible Streamlit controls must not block a safe refresh forever.
    # The same checks run against every accessible same-origin component document.
    assert "window.frames.length" in safe_probe
    assert "frameDoc=window.frames[f].document" in safe_probe
    assert "for(var d=0;d<docs.length;d++){var doc=docs[d]" in safe_probe
    assert "view.getComputedStyle" in safe_probe
    assert "field.getClientRects" in safe_probe
    assert "style.display==='none'" in safe_probe
    assert "style.visibility==='hidden'" in safe_probe
    assert "field.disabled" in safe_probe
    assert "field.readOnly" in safe_probe

    # A package upgrade must invalidate a same-process saved WebView document,
    # while still applying the existing no-draft/no-active-media safety gate.
    assert "wasPackageUpdatedSinceLastLaunch()" in activity
    assert "packageInfo.lastUpdateTime" in activity
    assert "packageInfo.firstInstallTime" in activity
    assert "last_seen_package_update_time" in activity
    assert "last_seen_package_version_code" in activity
    assert "if (packageUpdated)" in activity
    assert "WEBVIEW_PACKAGE_UPGRADE_REFRESH=REQUESTED" in activity
    assert "evaluateWebViewRefreshSafety(getAppHost(), 0)" in activity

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

    assert "selected composer attachments" in source_checker.lower()
