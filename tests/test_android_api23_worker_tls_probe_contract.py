from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PROBE = (
    ROOT
    / "tests/android_tls_probe/app/src/main/java/com/mamoussa/aicouncil/tlsprobe/TlsProbeActivity.java"
)
MANIFEST = ROOT / "tests/android_tls_probe/app/src/main/AndroidManifest.xml"
WORKFLOW = ROOT / ".github/workflows/android-api23-workers-tls-probe.yml"
RUNNER = ROOT / ".github/scripts/verify_android_api23_worker_tls.py"


def test_api23_worker_probe_uses_platform_trust_and_strict_hostname_validation_without_http():
    source = PROBE.read_text(encoding="utf-8")
    manifest = MANIFEST.read_text(encoding="utf-8")
    workflow = WORKFLOW.read_text(encoding="utf-8")
    runner = RUNNER.read_text(encoding="utf-8")

    assert 'SSLSocketFactory.getDefault()' in source
    assert 'factory.createSocket(HOST, 443)' in source
    assert 'HttpsURLConnection.getDefaultHostnameVerifier().verify(HOST, session)' in source
    assert 'socket.startHandshake()' in source
    assert 'getPeerCertificates()' in source
    assert 'RESULT=PASS' in source and 'RESULT=FAIL' in source

    assert 'android.permission.INTERNET' in manifest
    assert 'android:usesCleartextTraffic="false"' in manifest
    assert 'minSdk = 23' in (ROOT / "tests/android_tls_probe/app/build.gradle.kts").read_text(
        encoding="utf-8"
    )

    # The probe must not issue application data, fetch /health, or weaken TLS.
    assert 'getOutputStream(' not in source
    assert 'getInputStream(' not in source
    assert 'HttpURLConnection' not in source.replace(
        'HttpsURLConnection.getDefaultHostnameVerifier()', ''
    )
    for forbidden in (
        "TrustManager",
        "X509TrustManager",
        "HostnameVerifier() {",
        "setDefaultHostnameVerifier",
        "setDefaultSSLSocketFactory",
        "SSLContext.init",
        "ALLOW_ALL",
        "trustAll",
    ):
        assert forbidden not in source
    assert 'http_request_sent=false' in source
    assert 'worker_http_invocation_expected=false' in source
    assert 'http_request_sent": False' in runner
    assert 'worker_http_invocation_expected": False' in runner
    assert 'api-level: 23' in workflow
    assert 'worker_http_invocation_expected' in source or 'http_request_sent=false' in source
