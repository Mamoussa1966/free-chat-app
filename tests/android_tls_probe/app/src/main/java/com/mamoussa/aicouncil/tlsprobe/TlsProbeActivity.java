package com.mamoussa.aicouncil.tlsprobe;

import android.app.Activity;
import android.os.Bundle;
import android.util.Log;
import android.widget.TextView;

import java.net.SocketTimeoutException;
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
 * Android 6 trust-store probe. It completes a TLS handshake and strict
 * hostname verification, but deliberately sends no HTTP request or payload.
 */
public final class TlsProbeActivity extends Activity {
    private static final String TAG = "AI_COUNCIL_TLS_PROBE";
    private static final String HOST =
            "ai-council-cloudflare-canary.electroplating-engineer.workers.dev";
    private TextView output;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        output = new TextView(this);
        output.setText("Checking Android 6 TLS trust for the existing workers.dev host…");
        output.setPadding(24, 24, 24, 24);
        setContentView(output);

        new Thread(this::runProbe, "ai-council-api23-tls-probe").start();
    }

    private void emit(String line) {
        Log.i(TAG, line);
        runOnUiThread(() -> output.append("\n" + line));
    }

    private void runProbe() {
        SSLSocket socket = null;
        try {
            emit("START host=" + HOST + " api=" + android.os.Build.VERSION.SDK_INT
                    + " http_request_sent=false");

            SSLSocketFactory factory = (SSLSocketFactory) SSLSocketFactory.getDefault();
            // Supplying the DNS host to createSocket enables hostname-based SNI
            // on Android's default TLS provider.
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
                    + " http_request_sent=false");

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

            emit("RESULT=PASS worker_http_invocation_expected=false");
        } catch (Exception error) {
            String message = error.getClass().getSimpleName() + ":"
                    + String.valueOf(error.getMessage()).replace('\n', ' ').replace('\r', ' ');
            emit("RESULT=FAIL error=" + message
                    + " http_request_sent=false");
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

    private static String hex(byte[] bytes) {
        StringBuilder value = new StringBuilder(bytes.length * 2);
        for (byte item : bytes) {
            value.append(String.format(Locale.ROOT, "%02X", item & 0xff));
        }
        return value.toString();
    }
}
