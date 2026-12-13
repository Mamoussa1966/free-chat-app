package com.mamoussa.aicouncil.tlsprobe;

import android.app.Activity;
import android.graphics.Bitmap;
import android.net.Uri;
import android.net.http.SslError;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.util.Log;
import android.webkit.SslErrorHandler;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.TextView;

import java.security.MessageDigest;
import java.security.cert.Certificate;
import java.security.cert.X509Certificate;
import java.util.Locale;

import javax.net.ssl.HttpsURLConnection;
import javax.net.ssl.SSLPeerUnverifiedException;
import javax.net.ssl.SSLSession;
import javax.net.ssl.SSLSocket;
import javax.net.ssl.SSLSocketFactory;

/**
 * Android 6 acceptance probe: platform TLS trust + strict hostname validation,
 * followed by real WebView GET requests to the isolated compatibility Worker.
 * No custom trust manager, CA, certificate bypass, or app release is involved.
 */
public final class TlsProbeActivity extends Activity {
    private static final String TAG = "AI_COUNCIL_TLS_PROBE";
    private static final String HOST =
            "ai-council-streamlit-compat.electroplating-engineer.workers.dev";
    private static final String DIRECT_UPSTREAM_HOST =
            "free-chat-app-qmqyxzh2oe2n3qwcvqvpdh.streamlit.app";
    private static final String DIRECT_UPSTREAM_URL = "https://" + DIRECT_UPSTREAM_HOST;
    private static final String BASE_URL = "https://" + HOST;
    private static final String HEALTH_URL = BASE_URL + "/__compat_health";
    private final Handler mainHandler = new Handler(Looper.getMainLooper());
    private TextView output;
    private WebView webView;
    private int rootPollAttempts = 0;
    private boolean terminal = false;
    private boolean rootCheckStarted = false;
    private boolean rootNavigationStarted = false;
    private boolean rootNavigationCommitted = false;
    private String currentMainFrameUrl;
    private int lastLoggedProgressBucket = -1;
    private String activeSmokeTarget = "worker";
    private boolean directUpstreamControlStarted = false;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        output = new TextView(this);
        output.setText("Checking Android 6 TLS and WebView compatibility…");
        output.setPadding(24, 24, 24, 24);
        setContentView(output);
        new Thread(this::runTlsProbe, "ai-council-api23-tls-probe").start();
    }

    private void emit(String line) {
        Log.i(TAG, line);
        runOnUiThread(() -> output.append("\n" + line));
    }

    private void runTlsProbe() {
        SSLSocket socket = null;
        try {
            emit("TLS_START host=" + HOST + " api=" + android.os.Build.VERSION.SDK_INT
                    + " tls_socket_http_request_sent=false");
            SSLSocketFactory factory = (SSLSocketFactory) SSLSocketFactory.getDefault();
            socket = (SSLSocket) factory.createSocket(HOST, 443);
            socket.setSoTimeout(15000);
            socket.startHandshake();

            SSLSession session = socket.getSession();
            boolean hostnameVerified =
                    HttpsURLConnection.getDefaultHostnameVerifier().verify(HOST, session);
            if (!hostnameVerified) {
                throw new SSLPeerUnverifiedException(
                        "Default HTTPS hostname verifier rejected " + HOST
                );
            }

            Certificate[] chain = session.getPeerCertificates();
            emit("TLS_HANDSHAKE_PASS host=" + HOST
                    + " protocol=" + session.getProtocol()
                    + " cipher=" + session.getCipherSuite()
                    + " hostname_verification=PASS"
                    + " platform_trust_validation=PASS"
                    + " certificate_chain_count=" + chain.length
                    + " tls_socket_http_request_sent=false");

            for (int i = 0; i < chain.length; i++) {
                if (!(chain[i] instanceof X509Certificate)) {
                    emit("CERT_" + i + " type=" + chain[i].getType());
                    continue;
                }
                X509Certificate certificate = (X509Certificate) chain[i];
                String fingerprint = hex(MessageDigest.getInstance("SHA-256")
                        .digest(certificate.getEncoded()));
                emit("CERT_" + i
                        + " subject=" + certificate.getSubjectX500Principal().getName()
                        + " issuer=" + certificate.getIssuerX500Principal().getName()
                        + " sha256=" + fingerprint
                        + " not_before=" + certificate.getNotBefore().getTime()
                        + " not_after=" + certificate.getNotAfter().getTime());
            }

            runOnUiThread(this::startWebViewSmoke);
        } catch (Exception error) {
            String message = error.getClass().getSimpleName() + ":"
                    + String.valueOf(error.getMessage()).replace('\n', ' ').replace('\r', ' ');
            finishFail("TLS " + message, false);
        } finally {
            if (socket != null) {
                try {
                    socket.close();
                } catch (Exception ignored) {
                    // Closing the TLS socket sends no HTTP request.
                }
            }
        }
    }

    private void startWebViewSmoke() {
        if (terminal) return;
        webView = new WebView(this);
        android.webkit.WebSettings settings = webView.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setAllowFileAccess(false);
        settings.setAllowContentAccess(true);
        settings.setMixedContentMode(android.webkit.WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        settings.setUseWideViewPort(true);
        settings.setLoadWithOverviewMode(true);
        settings.setUserAgentString(settings.getUserAgentString());
        emit("WEBVIEW_RUNTIME api=" + android.os.Build.VERSION.SDK_INT
                + " engine=" + browserEngine(settings.getUserAgentString()));
        android.webkit.CookieManager cookieManager = android.webkit.CookieManager.getInstance();
        cookieManager.setAcceptCookie(true);
        cookieManager.setAcceptThirdPartyCookies(webView, true);
        webView.setWebViewClient(new WebViewClient() {
            @Override
            public void onPageStarted(WebView view, String url, Bitmap favicon) {
                super.onPageStarted(view, url, favicon);
                currentMainFrameUrl = url;
                if (isSmokeUrl(url) && isRootPath(url)) {
                    rootNavigationStarted = true;
                    emit("WEBVIEW_ROOT_START target=" + activeSmokeTarget
                            + " host=" + Uri.parse(url).getHost());
                }
            }

            @Override
            public void onPageCommitVisible(WebView view, String url) {
                super.onPageCommitVisible(view, url);
                if (isSmokeUrl(url) && isRootPath(url)) {
                    rootNavigationCommitted = true;
                    emit("WEBVIEW_ROOT_COMMIT target=" + activeSmokeTarget
                            + " host=" + Uri.parse(url).getHost());
                    startRootCheck(view);
                }
            }

            @Override
            public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                String requestedUrl = request.getUrl().toString();
                if (isSafeInternalFrame(requestedUrl) || isSmokeUrl(requestedUrl)) {
                    return false;
                }
                Uri blocked = request.getUrl();
                finishFail("External top-level navigation blocked host="
                        + (blocked == null ? "unknown" : blocked.getHost())
                        + " scheme=" + (blocked == null ? "unknown" : blocked.getScheme()), true);
                return true;
            }

            @Override
            public void onReceivedError(WebView view, WebResourceRequest request,
                                        WebResourceError error) {
                if (request.isForMainFrame()) {
                    finishFail("WebView main-frame error target=" + activeSmokeTarget
                            + " code=" + error.getErrorCode()
                            + " description=" + error.getDescription(), true);
                } else {
                    Uri failed = request.getUrl();
                    emit("WEBVIEW_SUBRESOURCE_NETWORK_ERROR code=" + error.getErrorCode()
                            + " host=" + (failed == null ? "unknown" : failed.getHost())
                            + " path=" + (failed == null ? "unknown" : failed.getPath()));
                }
            }

            @Override
            public void onReceivedHttpError(WebView view, WebResourceRequest request,
                                            android.webkit.WebResourceResponse response) {
                if (response.getStatusCode() >= 400) {
                    Uri failed = request.getUrl();
                    if (request.isForMainFrame()) {
                        finishFail("WebView main-frame HTTP target=" + activeSmokeTarget
                                + " status=" + response.getStatusCode()
                                + " host=" + (failed == null ? "unknown" : failed.getHost())
                                + " path=" + (failed == null ? "unknown" : failed.getPath()), true);
                    } else {
                        emit("WEBVIEW_SUBRESOURCE_HTTP_ERROR status=" + response.getStatusCode()
                                + " host=" + (failed == null ? "unknown" : failed.getHost())
                                + " path=" + (failed == null ? "unknown" : failed.getPath()));
                    }
                }
            }

            @Override
            public void onReceivedSslError(WebView view, SslErrorHandler handler, SslError error) {
                String failingUrl = error == null ? null : error.getUrl();
                boolean mainFrameSslError = failingUrl != null
                        && (failingUrl.equals(currentMainFrameUrl)
                        || failingUrl.equals(view.getUrl()));
                int primaryError = error == null ? -1 : error.getPrimaryError();
                handler.cancel();
                if (!mainFrameSslError) {
                    Uri failed = failingUrl == null ? null : Uri.parse(failingUrl);
                    emit("WEBVIEW_SUBRESOURCE_SSL_BLOCKED primary=" + primaryError
                            + " host=" + (failed == null ? "unknown" : failed.getHost())
                            + " path=" + (failed == null ? "unknown" : failed.getPath())
                            + " main_frame_host=" + (currentMainFrameUrl == null
                            ? "unknown" : Uri.parse(currentMainFrameUrl).getHost()));
                    return;
                }
                Uri failed = failingUrl == null ? null : Uri.parse(failingUrl);
                finishFail("WebView main-frame SSL error target=" + activeSmokeTarget
                        + " primary=" + primaryError + " host="
                        + (failed == null ? "unknown" : failed.getHost()), true);
            }

            @Override
            public void onPageFinished(WebView view, String url) {
                if (terminal || !isSmokeUrl(url)) return;
                String path = Uri.parse(url).getPath();
                if (isWorkerUrl(url) && "/__compat_health".equals(path)) {
                    view.evaluateJavascript(
                            "(function(){return document.body ? document.body.innerText : '';})()",
                            value -> {
                                if (terminal) return;
                                if (value != null
                                        && value.contains("ai-council-streamlit-compat")
                                        && value.contains("ok")
                                        && value.contains("true")) {
                                    emit("WEBVIEW_HEALTH_PASS endpoint=" + HEALTH_URL);
                                    rootPollAttempts = 0;
                                    rootCheckStarted = false;
                                    rootNavigationStarted = false;
                                    rootNavigationCommitted = false;
                                    lastLoggedProgressBucket = -1;
                                    view.loadUrl(BASE_URL + "/");
                                    mainHandler.postDelayed(() -> {
                                        if (!terminal && "worker".equals(activeSmokeTarget)) {
                                            finishFail("Worker Streamlit root navigation/readiness timed out"
                                                    + " url=" + view.getUrl()
                                                    + " progress=" + view.getProgress()
                                                    + " page_started=" + rootNavigationStarted
                                                    + " page_committed=" + rootNavigationCommitted, true);
                                        }
                                    }, 75000);
                                } else {
                                    finishFail("Compatibility health response did not match service identity: "
                                            + value, true);
                                }
                            });
                } else if ("/".equals(path) || path == null || path.isEmpty()) {
                    startRootCheck(view);
                }
            }
        });
        webView.setWebChromeClient(new WebChromeClient() {
            @Override
            public boolean onConsoleMessage(android.webkit.ConsoleMessage message) {
                if (message != null
                        && message.messageLevel() == android.webkit.ConsoleMessage.MessageLevel.ERROR) {
                    String safe = message.message() == null ? "" : message.message();
                    safe = safe.replaceAll("(?i)(https?://|wss?://)[^\\s\\\"'<>]+", "$1[redacted-url]");
                    safe = safe.replaceAll("[A-Za-z0-9_-]{20,}\\.[A-Za-z0-9_-]{20,}\\.[A-Za-z0-9_-]{20,}", "[redacted]");
                    safe = safe.replaceAll("[\\r\\n]", " ");
                    if (safe.length() > 280) safe = safe.substring(0, 280);
                    emit("WEBVIEW_JS_ERROR target=" + activeSmokeTarget
                            + " source=" + safeScriptSource(message.sourceId())
                            + " line=" + message.lineNumber() + " message=" + safe);
                    return true;
                }
                return super.onConsoleMessage(message);
            }

            @Override
            public void onProgressChanged(WebView view, int progress) {
                super.onProgressChanged(view, progress);
                if (terminal || !isSmokeUrl(view.getUrl()) || !isRootPath(view.getUrl())) return;
                int bucket = (progress / 25) * 25;
                if (bucket != lastLoggedProgressBucket) {
                    lastLoggedProgressBucket = bucket;
                    emit("WEBVIEW_ROOT_PROGRESS target=" + activeSmokeTarget
                            + " progress=" + progress + " host=" + Uri.parse(view.getUrl()).getHost());
                }
            }
        });
        setContentView(webView);
        emit("WEBVIEW_START health_and_root_http_requests_expected=true");
        webView.loadUrl(HEALTH_URL);
    }

    private boolean isRootPath(String url) {
        String path = Uri.parse(url).getPath();
        return path == null || path.isEmpty() || "/".equals(path);
    }

    private void startRootCheck(WebView view) {
        if (terminal || rootCheckStarted) return;
        rootCheckStarted = true;
        verifyStreamlitRoot(view);
    }

    private void verifyStreamlitRoot(WebView view) {
        if (terminal) return;
        view.evaluateJavascript(
                "(function(){"
                        + "var image=document.querySelector('.st-key-council-brand img');"
                        + "var brandReady=!!(image && image.complete && image.naturalWidth>0);"
                        + "var appRoot=!!(document.querySelector('[data-testid=stApp]') || document.querySelector('.stApp'));"
                        + "var headings=Array.prototype.slice.call(document.querySelectorAll('h1'));"
                        + "var authHeading=headings.some(function(h){return (h.innerText||h.textContent||'').indexOf('تسجيل الدخول إلى مجلس الذكاء الاصطناعي')>=0;});"
                        + "var emailInput=!!document.querySelector(\"input[aria-label='البريد الإلكتروني'],input[placeholder='البريد الإلكتروني']\");"
                        + "var emailLabel=Array.prototype.slice.call(document.querySelectorAll('[data-testid=stTextInput]')).some(function(el){return /البريد الإلكتروني/.test(el.innerText||el.textContent||'');});"
                        + "var passwordInput=!!document.querySelector(\"input[type='password']\");"
                        + "var loginButton=Array.prototype.slice.call(document.querySelectorAll('button')).some(function(b){return /تسجيل الدخول/.test(b.innerText||b.textContent||'');});"
                        + "var authReady=!!(appRoot && authHeading && (emailInput||emailLabel) && passwordInput && loginButton);"
                        + "var mode=brandReady?'APP_ROOM':(authReady?'AUTH_REQUIRED':'NOT_READY');"
                        + "return 'mode='+mode+';app_root='+(appRoot?'1':'0')+';brand='+(brandReady?'1':'0')"
                        + "+';auth_heading='+(authHeading?'1':'0')+';email='+((emailInput||emailLabel)?'1':'0')"
                        + "+';password='+(passwordInput?'1':'0')+';login_button='+(loginButton?'1':'0')"
                        + "+';ready_state='+document.readyState"
                        + "+';title='+encodeURIComponent(document.title)"
                        + "+';generic_root='+(document.querySelector('#root')?'1':'0')"
                        + "+';body_len='+(document.body?(document.body.innerText||'').length:0)"
                        + "+';html_len='+(document.documentElement?document.documentElement.outerHTML.length:0)"
                        + "+';module_script_count='+document.querySelectorAll('script[type=module]').length"
                        + "+';module_support='+(('noModule' in document.createElement('script'))?'1':'0')"
                        + "+';scripts='+encodeURIComponent(Array.prototype.slice.call(document.scripts).map(function(s){try{var u=new URL(s.src,location.href);return u.host+u.pathname;}catch(e){return 'inline';}}).slice(0,12).join('|'))"
                        + "+';body_preview='+encodeURIComponent((document.body?(document.body.innerText||''):'').replace(/\\s+/g,' ').slice(0,160))"
                        + "+';h1='+encodeURIComponent(headings.map(function(h){return (h.innerText||h.textContent||'').trim();}).join('|').slice(0,240));"
                        + "})()",
                value -> {
                    if (terminal) return;
                    if (value != null
                            && (value.contains("mode=APP_ROOM") || value.contains("mode=AUTH_REQUIRED"))) {
                        final String readiness = value.replaceAll("[\\r\\n]", " ");
                        if ("worker".equals(activeSmokeTarget)) {
                            emit("WEBVIEW_APP_CONTENT_PASS target=worker host=" + HOST + " " + readiness);
                            emit("RESULT=PASS worker_http_invocation_expected=true"
                                    + " http_request_sent=true"
                                    + " tls_trust_validation=PASS"
                                    + " hostname_verification=PASS"
                                    + " webview_health=PASS"
                                    + " streamlit_app_content=PASS");
                            terminal = true;
                        } else {
                            emit("WEBVIEW_DIRECT_UPSTREAM_CONTROL_PASS host="
                                    + DIRECT_UPSTREAM_HOST + " " + readiness);
                            finishFail("Worker content did not render but direct Streamlit upstream did", true);
                        }
                    } else if (++rootPollAttempts < 30) {
                        mainHandler.postDelayed(() -> verifyStreamlitRoot(view), 1500);
                    } else {
                        emit("WEBVIEW_APP_CONTENT_DIAGNOSTIC target=" + activeSmokeTarget
                                + " " + (value == null ? "evaluation=null" : value));
                        if ("worker".equals(activeSmokeTarget) && !directUpstreamControlStarted) {
                            directUpstreamControlStarted = true;
                            activeSmokeTarget = "direct";
                            rootPollAttempts = 0;
                            rootCheckStarted = false;
                            rootNavigationStarted = false;
                            rootNavigationCommitted = false;
                            lastLoggedProgressBucket = -1;
                            emit("WEBVIEW_DIRECT_UPSTREAM_CONTROL_START host=" + DIRECT_UPSTREAM_HOST);
                            view.loadUrl(DIRECT_UPSTREAM_URL + "/");
                            mainHandler.postDelayed(() -> {
                                if (!terminal && "direct".equals(activeSmokeTarget)) {
                                    finishFail("Direct Streamlit upstream control timed out"
                                            + " url_host=" + (view.getUrl() == null
                                            ? "unknown" : Uri.parse(view.getUrl()).getHost())
                                            + " progress=" + view.getProgress(), true);
                                }
                            }, 60000);
                        } else {
                            finishFail("Neither Worker nor direct Streamlit upstream rendered the AI Council room or sign-in form", true);
                        }
                    }
                });
    }

    private static String browserEngine(String userAgent) {
        if (userAgent == null) return "unknown";
        int start = userAgent.indexOf("Chrome/");
        if (start < 0) return "unknown";
        int end = userAgent.indexOf(' ', start);
        if (end < 0) end = userAgent.length();
        return userAgent.substring(start, end).replaceAll("[^A-Za-z0-9./_-]", "");
    }

    private static String safeScriptSource(String sourceId) {
        if (sourceId == null || sourceId.trim().isEmpty()) return "inline";
        try {
            Uri uri = Uri.parse(sourceId);
            String scheme = uri.getScheme();
            String host = uri.getHost();
            if (host == null || (!"https".equalsIgnoreCase(scheme)
                    && !"http".equalsIgnoreCase(scheme))) {
                return "non-http-source";
            }
            String path = uri.getPath();
            return host + (path == null ? "/" : path);
        } catch (Exception ignored) {
            return "unknown";
        }
    }

    private boolean isWorkerUrl(String value) {
        Uri uri = Uri.parse(value);
        return "https".equalsIgnoreCase(uri.getScheme())
                && HOST.equalsIgnoreCase(uri.getHost());
    }

    private boolean isSmokeUrl(String value) {
        if (value == null) return false;
        Uri uri = Uri.parse(value);
        String scheme = uri.getScheme();
        String host = uri.getHost();
        if (!"https".equalsIgnoreCase(scheme) || host == null) return false;
        String normalized = host.toLowerCase(Locale.ROOT);
        return HOST.equalsIgnoreCase(normalized)
                || DIRECT_UPSTREAM_HOST.equalsIgnoreCase(normalized)
                || normalized.equals("share.streamlit.io")
                || normalized.endsWith(".streamlit.io")
                || normalized.endsWith(".streamlit.app")
                || normalized.equals("challenges.cloudflare.com")
                || normalized.equals("wzhsilufajemyqtednie.supabase.co");
    }

    private boolean isSafeInternalFrame(String value) {
        return "about:blank".equalsIgnoreCase(value)
                || "about:srcdoc".equalsIgnoreCase(value);
    }

    private void finishFail(String message, boolean httpRequestSent) {
        if (terminal) return;
        terminal = true;
        emit("RESULT=FAIL error=" + message.replace('\n', ' ').replace('\r', ' ')
                + " http_request_sent=" + httpRequestSent);
    }

    private static String hex(byte[] bytes) {
        StringBuilder value = new StringBuilder(bytes.length * 2);
        for (byte item : bytes) {
            value.append(String.format(Locale.ROOT, "%02X", item & 0xff));
        }
        return value.toString();
    }
}
