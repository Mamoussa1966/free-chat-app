package com.mamoussa.aicouncil;

import java.io.IOException;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;

/**
 * Single allowlisted HTTPS transport for foreground and periodic Android updates.
 *
 * Both update paths must use this class so their host, route, TLS, and redirect
 * policy cannot drift independently.
 */
final class AndroidUpdateRelay {
    static final String HOST =
            "ai-council-streamlit-compat.electroplating-engineer.workers.dev";
    static final String RELEASES_API = "https://" + HOST + "/__updates/releases";

    private static final String ASSET_PATH_PATTERN =
            "^/__updates/assets/android-v1\\.0\\.\\d+/app-debug\\.apk(?:\\.sha256)?$";

    private AndroidUpdateRelay() {
    }

    static String validateAssetUrl(
            String value,
            String expectedTag,
            String expectedAssetName
    ) throws Exception {
        if (expectedTag == null || !expectedTag.matches("^android-v1\\.0\\.\\d+$")) {
            throw new IOException("The Android release tag is not approved.");
        }
        if (!"app-debug.apk".equals(expectedAssetName)
                && !"app-debug.apk.sha256".equals(expectedAssetName)) {
            throw new IOException("The Android release asset name is not approved.");
        }

        URL url = new URL(value);
        String expectedPath = "/__updates/assets/" + expectedTag + "/" + expectedAssetName;
        if (!"https".equalsIgnoreCase(url.getProtocol())
                || !HOST.equalsIgnoreCase(url.getHost())
                || url.getPort() != -1
                || url.getUserInfo() != null
                || url.getQuery() != null
                || url.getRef() != null
                || !expectedPath.equals(url.getPath())) {
            throw new IOException("The release asset URL is not an approved Worker relay asset.");
        }
        return value;
    }

    static InputStream openHttpsStream(String urlText, String userAgent) throws Exception {
        URL url = new URL(urlText);
        String path = url.getPath();
        boolean approvedPath = "/__updates/releases".equals(path)
                || path.matches(ASSET_PATH_PATTERN);
        if (!"https".equalsIgnoreCase(url.getProtocol())
                || !HOST.equalsIgnoreCase(url.getHost())
                || url.getPort() != -1
                || url.getUserInfo() != null
                || url.getQuery() != null
                || url.getRef() != null
                || !approvedPath) {
            throw new IOException("Update URL is not an approved Worker relay HTTPS address.");
        }

        HttpURLConnection connection = (HttpURLConnection) url.openConnection();
        connection.setConnectTimeout(15000);
        connection.setReadTimeout(30000);
        // Never follow an HTTP redirect away from the pinned workers.dev origin.
        connection.setInstanceFollowRedirects(false);
        connection.setRequestProperty("User-Agent", userAgent);
        connection.setRequestProperty(
                "Accept",
                "application/json, application/vnd.android.package-archive, text/plain;q=0.9, */*;q=0.8"
        );
        connection.setRequestMethod("GET");

        int status = connection.getResponseCode();
        if (status < 200 || status >= 300) {
            connection.disconnect();
            throw new IOException("Worker update relay request failed with HTTP " + status + ".");
        }
        return new DisconnectingInputStream(connection, connection.getInputStream());
    }

    private static final class DisconnectingInputStream extends java.io.FilterInputStream {
        private final HttpURLConnection connection;

        DisconnectingInputStream(HttpURLConnection connection, InputStream input) {
            super(input);
            this.connection = connection;
        }

        @Override
        public void close() throws IOException {
            try {
                super.close();
            } finally {
                connection.disconnect();
            }
        }
    }
}
