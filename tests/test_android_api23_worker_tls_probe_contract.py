from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PROBE = (
    ROOT
    / "tests/android_tls_probe/app/src/main/java/com/mamoussa/aicouncil/tlsprobe/TlsProbeActivity.java"
)
MANIFEST = ROOT / "tests/android_tls_probe/app/src/main/AndroidManifest.xml"
WORKFLOW = ROOT / ".github/workflows/android-api23-workers-tls-probe.yml"
RUNNER = ROOT / ".github/scripts/verify_android_api23_worker_tls.py"


def test_api23_probe_uses_platform_tls_and_real_webview_without_weakening_validation():
    source = PROBE.read_text(encoding="utf-8")
    manifest = MANIFEST.read_text(encoding="utf-8")
    workflow = WORKFLOW.read_text(encoding="utf-8")
    runner = RUNNER.read_text(encoding="utf-8")

    assert 'SSLSocketFactory.getDefault()' in source
    assert 'factory.createSocket(HOST, 443)' in source
    assert 'HttpsURLConnection.getDefaultHostnameVerifier().verify(HOST, session)' in source
    assert 'socket.startHandshake()' in source
    assert 'getPeerCertificates()' in source
    assert 'WEBVIEW_HEALTH_PASS' in source
    assert 'WEBVIEW_APP_CONTENT_PASS' in source
    assert "document.querySelector('.st-key-council-brand img')" in source
    assert "var mode=brandReady?'APP_ROOM':(authReady?'AUTH_REQUIRED':'NOT_READY');" in source
    assert "+';generic_root='+(document.querySelector('#root')?'1':'0')" in source
    assert 'mode=APP_ROOM' in source
    assert 'mode=AUTH_REQUIRED' in source
    assert 'تسجيل الدخول إلى مجلس الذكاء الاصطناعي' in source
    assert "input[type='password']" in source
    assert 'WEBVIEW_APP_CONTENT_DIAGNOSTIC' in source
    assert 'WEBVIEW_DIRECT_UPSTREAM_CONTROL_START' in source
    assert 'WEBVIEW_DIRECT_UPSTREAM_CONTROL_PASS' in source
    assert '"worker".equals(activeSmokeTarget)' in source
    assert '"direct".equals(activeSmokeTarget)' in source
    assert 'Direct Streamlit upstream control timed out' in source
    assert 'WEBVIEW_JS_ERROR' in source
    assert "DIRECT_UPSTREAM_URL" in source
    assert 'Neither Worker nor direct Streamlit upstream rendered the AI Council room or sign-in form' in source
    assert 'message.sourceId()' in source
    assert 'safeScriptSource(message.sourceId())' in source
    assert 'WEBVIEW_RUNTIME' in source
    assert 'browserEngine(settings.getUserAgentString())' in source
    assert 'onPageCommitVisible' in source
    assert 'WEBVIEW_ROOT_START' in source
    assert 'WEBVIEW_ROOT_COMMIT' in source
    assert 'Streamlit root navigation/readiness timed out' in source
    assert 'onReceivedSslError' in source
    assert 'WEBVIEW_SUBRESOURCE_SSL_BLOCKED' in source
    assert 'WebView main-frame SSL error' in source
    assert 'failingUrl.equals(currentMainFrameUrl)' in source
    assert 'streamlit_app_content=PASS' in source
    assert 'RESULT=PASS worker_http_invocation_expected=true' in source
    assert 'RESULT=FAIL' in source

    assert 'android.webkit.WebView' in source
    assert 'setJavaScriptEnabled(true)' in source
    assert 'setDomStorageEnabled(true)' in source
    assert 'CookieManager.getInstance()' in source
    assert 'setAcceptCookie(true)' in source
    assert 'setAcceptThirdPartyCookies(webView, true)' in source
    assert 'android.permission.INTERNET' in manifest
    assert 'android:usesCleartextTraffic="false"' in manifest
    assert 'minSdk = 23' in (ROOT / "tests/android_tls_probe/app/build.gradle.kts").read_text(
        encoding="utf-8"
    )

    # The probe must not weaken TLS, install a custom CA, or send app credentials.
    assert 'getOutputStream(' not in source
    assert 'getInputStream(' not in source
    assert 'TrustManager' not in source
    assert 'X509TrustManager' not in source
    assert 'HostnameVerifier() {' not in source
    assert 'setDefaultHostnameVerifier' not in source
    assert 'setDefaultSSLSocketFactory' not in source
    assert 'SSLContext.init' not in source
    assert 'ALLOW_ALL' not in source
    assert 'trustAll' not in source
    assert 'http_request_sent": True' in runner
    assert 'worker_http_invocation_expected": True' in runner
    assert 'api-level: 23' in workflow


def test_api23_webview_probe_uses_kvm_and_preserves_runner_diagnostics():
    workflow = WORKFLOW.read_text(encoding="utf-8")
    runner = RUNNER.read_text(encoding="utf-8")
    assert "Enable KVM for Android API 23 emulator" in workflow
    assert "test -r /dev/kvm && test -w /dev/kvm" in workflow
    assert "disable-linux-hw-accel: false" in workflow
    assert "disable-linux-hw-accel: true" not in workflow
    assert "runner-preflight.txt" in workflow
    assert "API 23 TLS and app-content capability diagnostic" in workflow
    assert "android-api23-workers-webview" in workflow
    assert "artifacts/android-api23-workers-webview" in runner


def test_api23_failure_classification_distinguishes_tls_and_webview_failures():
    source = PROBE.read_text(encoding="utf-8")
    runner = RUNNER.read_text(encoding="utf-8")
    assert 'if "Trust anchor for certification path not found" in worker_capture:' in runner
    assert 'elif "SSLPeerUnverifiedException" in worker_capture:' in runner
    assert 'elif "SSLHandshakeException" in worker_capture:' in runner
    assert '"TLS_HANDSHAKE_REJECTED"' in runner
    assert '"WORKER_WEBVIEW_TLS_FAILED"' in runner
    assert 'worker_capture = captured.split("WEBVIEW_DIRECT_UPSTREAM_CONTROL_START", 1)[0]' in runner
    assert 'WORKER_APP_CONTENT_NOT_READY_DIRECT_UPSTREAM_TLS_BLOCKED' in runner
    assert '"direct_upstream_tls_blocked"' in runner
    assert '"webview_runtime"' in runner
    assert '"nonfatal_subresource_ssl_blocks"' in runner
    assert '"WEBVIEW_SUBRESOURCE_SSL_BLOCKED"' in runner
    assert '"STREAMLIT_WEBVIEW_ROOT_NAVIGATION_TIMEOUT"' in runner
    assert '"WORKER_APP_JS_ERROR"' in runner
    assert '"WORKER_APP_CONTENT_NOT_READY_DIRECT_UPSTREAM_TLS_BLOCKED"' in runner
    assert '"STREAMLIT_WEBVIEW_ROOT_NAVIGATION_TIMEOUT"' in runner
    assert '"worker_app_content_diagnostic"' in runner
    assert '"direct_upstream_control"' in runner
    assert '"webview_js_errors"' in runner
    assert '"WORKER_APP_CONTENT_PROXY_FAILURE"' in runner
    assert '"BOTH_WORKER_AND_UPSTREAM_APP_CONTENT_NOT_READY"' in runner
    assert '"WEBVIEW_SUBRESOURCE_HTTP_ERROR"' in runner
    assert '"WEBVIEW_SUBRESOURCE_NETWORK_ERROR"' in runner
    assert 'WEBVIEW_APP_CONTENT_PASS' in runner
    assert "module_script_count=" in source
    assert "module_support=" in source
    assert 'elif ("module_script_count=" in worker_capture' in runner
    assert 'classification = "BLOCKED_UNSUPPORTED_WEBVIEW_MODULES"' in runner
    assert 'if report["status"] == "BLOCKED_UNSUPPORTED_WEBVIEW_MODULES":' in runner
    assert "API 23 WebView lacks native JavaScript module support" in runner
    assert '"streamlit_app_content"' in runner
    assert '"WORKER_WEBVIEW_HTTP_FAILED"' in runner
    assert '"WORKER_WEBVIEW_NETWORK_FAILED"' in runner


def test_api23_probe_parses_whitespace_delimited_adb_device_rows():
    runner = RUNNER.read_text(encoding="utf-8")
    assert "def find_booted_emulator(devices: str) -> str:" in runner
    assert 'row[0].startswith("emulator-") and len(row) > 1 and row[1] == "device"' in runner
    assert "emulator_serial = find_booted_emulator(devices)" in runner
    assert '["adb", "-s", emulator_serial, "install", "-r", str(APK)]' in runner
    assert '"\\tdevice" not in devices' not in runner
