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



def test_api23_tls_probe_uses_kvm_and_preserves_runner_diagnostics():
    workflow = WORKFLOW.read_text(encoding="utf-8")
    assert "Enable KVM for Android API 23 emulator" in workflow
    assert "test -r /dev/kvm && test -w /dev/kvm" in workflow
    assert "disable-linux-hw-accel: false" in workflow
    assert "disable-linux-hw-accel: true" not in workflow
    assert "runner-preflight.txt" in workflow


def test_api23_tls_failure_classification_does_not_call_every_handshake_error_a_trust_anchor():
    runner = RUNNER.read_text(encoding="utf-8")
    assert 'if "Trust anchor for certification path not found" in captured:' in runner
    assert 'elif "SSLPeerUnverifiedException" in captured:' in runner
    assert 'elif "SSLHandshakeException" in captured:' in runner
    assert '"TLS_HANDSHAKE_REJECTED"' in runner


def test_api23_tls_probe_parses_whitespace_delimited_adb_device_rows():
    runner = RUNNER.read_text(encoding="utf-8")
    assert "def find_booted_emulator(devices: str) -> str:" in runner
    assert 'row[0].startswith("emulator-") and len(row) > 1 and row[1] == "device"' in runner
    assert "emulator_serial = find_booted_emulator(devices)" in runner
    assert '["adb", "-s", emulator_serial, "install", "-r", str(APK)]' in runner
    assert '"\\tdevice" not in devices' not in runner


def test_api23_tls_probe_targets_only_the_isolated_compatibility_worker():
    source = PROBE.read_text(encoding="utf-8")
    runner = RUNNER.read_text(encoding="utf-8")
    workflow = WORKFLOW.read_text(encoding="utf-8")

    expected_host = "ai-council-streamlit-compat.electroplating-engineer.workers.dev"
    assert expected_host in source
    assert f'HOST = "{expected_host}"' in runner
    assert "push:" in workflow
    assert "cloudflare/streamlit-compat-api23-20261212" in workflow
    assert 'api-level: 23' in workflow
