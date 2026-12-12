package com.mamoussa.aicouncil;

import android.app.Activity;
import android.app.PendingIntent;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.PackageInfo;
import android.content.pm.PackageInstaller;
import android.content.pm.PackageManager;
import android.content.pm.Signature;
import android.net.Uri;
import android.os.Build;
import android.os.Handler;
import android.os.Looper;
import android.util.Log;
import android.provider.Settings;
import android.view.Gravity;
import android.view.View;
import android.widget.Button;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.TextView;
import android.widget.Toast;

import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.security.MessageDigest;
import java.security.SignatureException;
import java.util.Locale;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * Checks published Android releases through the fixed API 23-tested Worker relay.
 * Android's package installer performs the final signature check and asks the user to confirm.
 */
public final class AndroidUpdateManager {
    private static final String TAG = "AICouncilUpdater";
    private static final String UPDATE_RELAY_HOST =
            "ai-council-streamlit-compat.electroplating-engineer.workers.dev";
    private static final String RELEASES_API =
            "https://" + UPDATE_RELAY_HOST + "/__updates/releases";
    private static final long CHECK_INTERVAL_MS = 6L * 60L * 60L * 1000L;
    private static final long MAX_APK_BYTES = 30L * 1024L * 1024L;
    private static final Pattern RELEASE_TAG = Pattern.compile("^android-v1\\.0\\.(\\d+)$");
    private static final String PREFS_NAME = "ai_council_update_check";
    private static final String PREF_LAST_CHECK = "last_check_ms";
    static final String PREF_PENDING_APK = "pending_apk_path";
    static final String PREF_PENDING_VERSION_CODE = "pending_version_code";
    static final String PREF_PENDING_VERSION_NAME = "pending_version_name";
    static final String PREF_PENDING_REQUIRES_TAP = "pending_install_requires_tap";

    private final Activity activity;
    private final Handler mainHandler = new Handler(Looper.getMainLooper());
    private final ExecutorService executor = Executors.newSingleThreadExecutor();
    private final LinearLayout banner;
    private final TextView bannerText;
    private final Button updateButton;
    private volatile boolean busy = false;
    private volatile boolean activityResumed = false;
    private volatile File pendingUpdateApk;

    private String availableVersionName;
    private long availableVersionCode;
    private String availableApkUrl;
    private String availableChecksumUrl;

    public AndroidUpdateManager(Activity activity, FrameLayout root) {
        this.activity = activity;

        banner = new LinearLayout(activity);
        banner.setOrientation(LinearLayout.HORIZONTAL);
        banner.setGravity(Gravity.CENTER_VERTICAL);
        banner.setPadding(dp(12), dp(8), dp(12), dp(8));
        banner.setBackgroundColor(0xFFF2F6FC);
        banner.setElevation(dp(8));
        banner.setVisibility(View.GONE);

        bannerText = new TextView(activity);
        bannerText.setTextColor(0xFF14243B);
        bannerText.setTextSize(13);
        bannerText.setGravity(Gravity.CENTER_VERTICAL);
        LinearLayout.LayoutParams textParams = new LinearLayout.LayoutParams(
                0,
                LinearLayout.LayoutParams.WRAP_CONTENT,
                1.0f
        );
        banner.addView(bannerText, textParams);

        updateButton = new Button(activity);
        updateButton.setText(R.string.update_install_button);
        // Keep the API 23 acceptance tap target at a fixed, accessible size.
        updateButton.setMinWidth(dp(136));
        updateButton.setMinHeight(dp(48));
        updateButton.setOnClickListener(view -> onUpdateClicked());
        banner.addView(
                updateButton,
                new LinearLayout.LayoutParams(
                        LinearLayout.LayoutParams.WRAP_CONTENT,
                        LinearLayout.LayoutParams.WRAP_CONTENT
                )
        );

        FrameLayout.LayoutParams bannerParams = new FrameLayout.LayoutParams(
                FrameLayout.LayoutParams.MATCH_PARENT,
                FrameLayout.LayoutParams.WRAP_CONTENT,
                Gravity.BOTTOM
        );
        root.addView(banner, bannerParams);
    }

    public void onResume() {
        activityResumed = true;
        File pending = pendingUpdateApk;
        if (pending == null || !pending.exists()) {
            pending = restorePendingUpdate();
        }
        if (pending != null && pending.exists()) {
            resumePendingUpdate(pending);
        } else {
            checkForUpdates(false);
        }
    }

    private File restorePendingUpdate() {
        SharedPreferences preferences = activity.getSharedPreferences(PREFS_NAME, Activity.MODE_PRIVATE);
        String path = preferences.getString(PREF_PENDING_APK, null);
        if (path == null || path.trim().isEmpty()) {
            return null;
        }
        File pending = new File(path);
        long pendingVersion = preferences.getLong(PREF_PENDING_VERSION_CODE, -1L);
        if (!pending.isFile() || pendingVersion <= BuildConfig.VERSION_CODE) {
            pending.delete();
            preferences.edit().remove(PREF_PENDING_APK)
                    .remove(PREF_PENDING_VERSION_CODE)
                    .remove(PREF_PENDING_VERSION_NAME)
                    .remove(PREF_PENDING_REQUIRES_TAP)
                    .apply();
            pendingUpdateApk = null;
            return null;
        }
        availableVersionCode = pendingVersion;
        availableVersionName = preferences.getString(PREF_PENDING_VERSION_NAME, "1.0." + pendingVersion);
        pendingUpdateApk = pending;
        return pending;
    }

    public void onPause() {
        activityResumed = false;
    }

    public void checkForUpdates(boolean force) {
        File pending = pendingUpdateApk;
        if (pending != null && pending.exists()) {
            resumePendingUpdate(pending);
            return;
        }

        SharedPreferences preferences = activity.getSharedPreferences(
                PREFS_NAME,
                Activity.MODE_PRIVATE
        );
        long now = System.currentTimeMillis();
        long lastCheck = preferences.getLong(PREF_LAST_CHECK, 0L);
        if (!force && now - lastCheck < CHECK_INTERVAL_MS) {
            return;
        }
        preferences.edit().putLong(PREF_LAST_CHECK, now).apply();

        executor.execute(() -> {
            try {
                JSONArray releases = new JSONArray(readHttpsText(RELEASES_API, 4 * 1024 * 1024));
                JSONObject release = null;
                long releaseVersionCode = -1L;
                for (int index = 0; index < releases.length(); index++) {
                    JSONObject candidateRelease = releases.getJSONObject(index);
                    if (candidateRelease.optBoolean("draft", true)
                            || candidateRelease.optBoolean("prerelease", true)) {
                        continue;
                    }

                    String candidateReleaseTag = candidateRelease.optString("tag_name", "");
                    Matcher candidateTag = RELEASE_TAG.matcher(candidateReleaseTag);
                    if (!candidateTag.matches()) {
                        continue;
                    }

                    long candidateVersionCode = Long.parseLong(candidateTag.group(1));
                    if (candidateVersionCode > releaseVersionCode) {
                        release = candidateRelease;
                        releaseVersionCode = candidateVersionCode;
                    }
                }

                if (release == null) {
                    hideBanner();
                    return;
                }

                String releaseTag = release.optString("tag_name", "");
                PackageInfo installed = getPackageInfo(activity.getPackageName());
                if (releaseVersionCode <= versionCode(installed)) {
                    hideBanner();
                    return;
                }

                JSONArray assets = release.optJSONArray("assets");
                if (assets == null) {
                    throw new IOException("Release assets are missing.");
                }

                String apkUrl = null;
                String checksumUrl = null;
                for (int index = 0; index < assets.length(); index++) {
                    JSONObject asset = assets.getJSONObject(index);
                    String name = asset.optString("name", "");
                    String url = asset.optString("browser_download_url", "");
                    if ("app-debug.apk".equals(name)) {
                        apkUrl = validateUpdateRelayAssetUrl(url, releaseTag, "app-debug.apk");
                    } else if ("app-debug.apk.sha256".equals(name)) {
                        checksumUrl = validateUpdateRelayAssetUrl(url, releaseTag, "app-debug.apk.sha256");
                    }
                }

                if (apkUrl == null || checksumUrl == null) {
                    throw new IOException("The APK or checksum asset is missing.");
                }

                availableVersionName = "1.0." + releaseVersionCode;
                availableVersionCode = releaseVersionCode;
                availableApkUrl = apkUrl;
                availableChecksumUrl = checksumUrl;
                showBanner(activity.getString(
                        R.string.update_available,
                        availableVersionName
                ));
                // Keep discovery eligible until the user completes an explicit install.
                preferences.edit().putLong(PREF_LAST_CHECK, 0L).apply();
                downloadAndPrepareUpdate();
            } catch (Exception exception) {
                // An unavailable update service must never interrupt normal app use.
                hideBanner();
            }
        });
    }

    private void onUpdateClicked() {
        if (busy) {
            return;
        }

        File pending = pendingUpdateApk;
        if (pending != null && pending.exists()) {
            Log.i(TAG, "UPDATE_INSTALL_BUTTON_TAPPED versionCode=" + availableVersionCode);
            if (!canInstallPackages()) {
                requestInstallSourcePermission();
            } else {
                activity.getSharedPreferences(PREFS_NAME, Activity.MODE_PRIVATE)
                        .edit().putBoolean(PREF_PENDING_REQUIRES_TAP, false).apply();
                installPendingUpdate(pending);
            }
            return;
        }

        if (availableApkUrl == null || availableChecksumUrl == null) {
            checkForUpdates(true);
            return;
        }

        downloadAndPrepareUpdate();
    }

    private void downloadAndPrepareUpdate() {
        if (busy || availableApkUrl == null || availableChecksumUrl == null) {
            return;
        }

        busy = true;
        mainHandler.post(() -> {
            banner.setVisibility(View.VISIBLE);
            bannerText.setText(R.string.update_downloading_description);
            updateButton.setEnabled(false);
            updateButton.setText(R.string.update_downloading);
        });

        executor.execute(() -> {
            File apkFile = null;
            boolean keepForInstall = false;
            try {
                apkFile = downloadAndVerifyApk(availableApkUrl, availableChecksumUrl);
                validateApkForInstalledPackage(apkFile, availableVersionCode);
                pendingUpdateApk = apkFile;
                activity.getSharedPreferences(PREFS_NAME, Activity.MODE_PRIVATE)
                        .edit()
                        .putString(PREF_PENDING_APK, apkFile.getAbsolutePath())
                        .putLong(PREF_PENDING_VERSION_CODE, availableVersionCode)
                        .putString(PREF_PENDING_VERSION_NAME, availableVersionName)
                        // Staging an APK is not consent to install it. Only the explicit
                        // button handler may clear this guard and open PackageInstaller.
                        .putBoolean(PREF_PENDING_REQUIRES_TAP, true)
                        .apply();
                keepForInstall = true;

                mainHandler.post(() -> {
                    busy = false;
                    showPreparedUpdate();
                });
            } catch (Exception exception) {
                showUpdateFailure(exception);
            } finally {
                if (!keepForInstall && apkFile != null && apkFile.exists()) {
                    apkFile.delete();
                }
            }
        });
    }

    private void resumePendingUpdate(File apkFile) {
        if (!apkFile.exists()) {
            pendingUpdateApk = null;
            activity.getSharedPreferences(PREFS_NAME, Activity.MODE_PRIVATE)
                    .edit().remove(PREF_PENDING_APK)
                    .remove(PREF_PENDING_VERSION_CODE)
                    .remove(PREF_PENDING_VERSION_NAME)
                    .remove(PREF_PENDING_REQUIRES_TAP).apply();
            checkForUpdates(true);
            return;
        }

        // Migrate legacy v1.0.16 pending state as well: opening or resuming the
        // app must never reopen Android's installer without a fresh user tap.
        activity.getSharedPreferences(PREFS_NAME, Activity.MODE_PRIVATE)
                .edit().putBoolean(PREF_PENDING_REQUIRES_TAP, true).apply();
        showPreparedUpdate();
    }

    private void showPreparedUpdate() {
        mainHandler.post(() -> {
            banner.setVisibility(View.VISIBLE);
            bannerText.setText(R.string.update_ready);
            updateButton.setEnabled(true);
            updateButton.setText(R.string.update_install_button);
            Log.i(TAG, "UPDATE_STAGED versionCode=" + availableVersionCode);
        });
    }

    private void showInstallPermissionRequired() {
        mainHandler.post(() -> {
            banner.setVisibility(View.VISIBLE);
            bannerText.setText(R.string.update_allow_install_source);
            updateButton.setEnabled(true);
            updateButton.setText(R.string.update_allow_install_button);
        });
    }

    private void requestInstallSourcePermission() {
        bannerText.setText(R.string.update_allow_install_source);
        try {
            activity.startActivity(new Intent(
                    Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES,
                    Uri.parse("package:" + activity.getPackageName())
            ));
        } catch (Exception exception) {
            Toast.makeText(activity, R.string.update_settings_unavailable, Toast.LENGTH_LONG).show();
        }
    }

    private boolean canInstallPackages() {
        return Build.VERSION.SDK_INT < Build.VERSION_CODES.O
                || activity.getPackageManager().canRequestPackageInstalls();
    }

    private void installPendingUpdate(File apkFile) {
        if (busy) {
            return;
        }
        if (apkFile == null || !apkFile.exists()) {
            pendingUpdateApk = null;
            downloadAndPrepareUpdate();
            return;
        }
        if (!canInstallPackages()) {
            showInstallPermissionRequired();
            return;
        }

        busy = true;
        updateButton.setEnabled(false);
        updateButton.setText(R.string.update_downloading);
        bannerText.setText(R.string.update_waiting_install_confirmation);

        executor.execute(() -> {
            try {
                validateApkForInstalledPackage(apkFile, availableVersionCode);
                startPackageInstall(apkFile);
                // Keep the verified APK until PackageInstaller confirms success.
                SharedPreferences preferences = activity.getSharedPreferences(PREFS_NAME, Activity.MODE_PRIVATE);
                preferences.edit()
                        .putLong(PREF_LAST_CHECK, System.currentTimeMillis())
                        .putBoolean(PREF_PENDING_REQUIRES_TAP, false)
                        .apply();
                mainHandler.post(() -> {
                    busy = false;
                    updateButton.setEnabled(true);
                    updateButton.setText(R.string.update_retry);
                    bannerText.setText(R.string.update_waiting_install_confirmation);
                    banner.setVisibility(View.VISIBLE);
                });
            } catch (Exception exception) {
                showUpdateFailure(exception);
            }
        });
    }

    private void showUpdateFailure(Exception exception) {
        String message = exception.getMessage();
        String safeMessage = message == null
                ? activity.getString(R.string.update_failed_generic)
                : message;
        mainHandler.post(() -> {
            banner.setVisibility(View.VISIBLE);
            bannerText.setText(safeMessage);
            updateButton.setEnabled(true);
            updateButton.setText(R.string.update_retry);
            busy = false;
        });
    }

    private File downloadAndVerifyApk(String apkUrl, String checksumUrl) throws Exception {
        byte[] checksumBytes = readHttpsBytes(checksumUrl, 4096);
        String checksumText = new String(checksumBytes, java.nio.charset.StandardCharsets.UTF_8).trim();
        String expectedHash = checksumText.split("\\s+")[0].toLowerCase(Locale.ROOT);
        if (!expectedHash.matches("^[0-9a-f]{64}$")) {
            throw new IOException(activity.getString(R.string.update_invalid_checksum));
        }

        File apkFile = File.createTempFile("ai-council-update-", ".apk", activity.getCacheDir());
        try (InputStream input = openHttpsStream(apkUrl);
             FileOutputStream output = new FileOutputStream(apkFile)) {
            byte[] buffer = new byte[16 * 1024];
            long total = 0L;
            int count;
            while ((count = input.read(buffer)) != -1) {
                total += count;
                if (total > MAX_APK_BYTES) {
                    throw new IOException(activity.getString(R.string.update_file_too_large));
                }
                output.write(buffer, 0, count);
            }
            output.getFD().sync();
        } catch (Exception exception) {
            apkFile.delete();
            throw exception;
        }

        String actualHash = sha256(apkFile);
        if (!expectedHash.equals(actualHash)) {
            apkFile.delete();
            throw new IOException(activity.getString(R.string.update_checksum_failed));
        }
        return apkFile;
    }

    private void validateApkForInstalledPackage(File apkFile, long expectedVersionCode) throws Exception {
        PackageManager packageManager = activity.getPackageManager();
        int signingFlags = Build.VERSION.SDK_INT >= Build.VERSION_CODES.P
                ? PackageManager.GET_SIGNING_CERTIFICATES
                : PackageManager.GET_SIGNATURES;

        PackageInfo candidate = packageManager.getPackageArchiveInfo(
                apkFile.getAbsolutePath(),
                signingFlags
        );
        if (candidate == null || !activity.getPackageName().equals(candidate.packageName)) {
            throw new IOException(activity.getString(R.string.update_wrong_package));
        }

        PackageInfo installed = packageManager.getPackageInfo(activity.getPackageName(), signingFlags);
        if (versionCode(candidate) != expectedVersionCode) {
            throw new IOException(activity.getString(R.string.update_version_mismatch));
        }
        if (versionCode(candidate) <= versionCode(installed)) {
            throw new IOException(activity.getString(R.string.update_not_newer));
        }

        Signature[] currentSignatures = signatures(installed);
        Signature[] candidateSignatures = signatures(candidate);
        if (currentSignatures.length != 1
                || candidateSignatures.length != 1
                || !currentSignatures[0].equals(candidateSignatures[0])) {
            throw new IOException(activity.getString(R.string.update_signing_mismatch));
        }
    }

    private void startPackageInstall(File apkFile) throws Exception {
        PackageInstaller installer = activity.getPackageManager().getPackageInstaller();
        PackageInstaller.SessionParams parameters = new PackageInstaller.SessionParams(
                PackageInstaller.SessionParams.MODE_FULL_INSTALL
        );
        parameters.setAppPackageName(activity.getPackageName());
        parameters.setSize(apkFile.length());
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
            parameters.setRequireUserAction(PackageInstaller.SessionParams.USER_ACTION_REQUIRED);
        }

        int sessionId = installer.createSession(parameters);
        try (PackageInstaller.Session session = installer.openSession(sessionId);
             InputStream input = new FileInputStream(apkFile)) {
            try (OutputStream output = session.openWrite("base.apk", 0, apkFile.length())) {
                byte[] buffer = new byte[16 * 1024];
                int count;
                while ((count = input.read(buffer)) != -1) {
                    output.write(buffer, 0, count);
                }
                session.fsync(output);
            }

            Intent callbackIntent = new Intent(activity, UpdateInstallReceiver.class);
            int pendingIntentFlags = PendingIntent.FLAG_UPDATE_CURRENT;
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
                pendingIntentFlags |= PendingIntent.FLAG_MUTABLE;
            }
            PendingIntent statusPendingIntent = PendingIntent.getBroadcast(
                    activity,
                    sessionId,
                    callbackIntent,
                    pendingIntentFlags
            );
            session.commit(statusPendingIntent.getIntentSender());
        } catch (Exception exception) {
            installer.abandonSession(sessionId);
            throw exception;
        }
    }

    private String readHttpsText(String url, int maximumBytes) throws Exception {
        return new String(readHttpsBytes(url, maximumBytes), java.nio.charset.StandardCharsets.UTF_8);
    }

    private byte[] readHttpsBytes(String url, int maximumBytes) throws Exception {
        try (InputStream input = openHttpsStream(url);
             ByteArrayOutputStream output = new ByteArrayOutputStream()) {
            byte[] buffer = new byte[8192];
            int total = 0;
            int count;
            while ((count = input.read(buffer)) != -1) {
                total += count;
                if (total > maximumBytes) {
                    throw new IOException("The update metadata exceeds the size limit.");
                }
                output.write(buffer, 0, count);
            }
            return output.toByteArray();
        }
    }

    private InputStream openHttpsStream(String urlText) throws Exception {
        URL url = new URL(urlText);
        String path = url.getPath();
        boolean approvedPath = "/__updates/releases".equals(path)
                || path.matches(
                        "^/__updates/assets/android-v1\\.0\\.\\d+/app-debug\\.apk(?:\\.sha256)?$"
                );
        if (!"https".equalsIgnoreCase(url.getProtocol())
                || !UPDATE_RELAY_HOST.equalsIgnoreCase(url.getHost())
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
        connection.setInstanceFollowRedirects(false);
        connection.setRequestProperty("User-Agent", "AI-Council-Android-Updater");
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

    private String validateUpdateRelayAssetUrl(
            String value,
            String expectedTag,
            String expectedAssetName
    ) throws Exception {
        URL url = new URL(value);
        String expectedPath = "/__updates/assets/" + expectedTag + "/" + expectedAssetName;
        if (!"https".equalsIgnoreCase(url.getProtocol())
                || !UPDATE_RELAY_HOST.equalsIgnoreCase(url.getHost())
                || url.getPort() != -1
                || url.getUserInfo() != null
                || url.getQuery() != null
                || url.getRef() != null
                || !expectedPath.equals(url.getPath())) {
            throw new IOException("The release asset URL is not an approved Worker relay asset.");
        }
        return value;
    }

    private PackageInfo getPackageInfo(String packageName) throws PackageManager.NameNotFoundException {
        return activity.getPackageManager().getPackageInfo(packageName, 0);
    }

    private long versionCode(PackageInfo info) {
        return Build.VERSION.SDK_INT >= Build.VERSION_CODES.P
                ? info.getLongVersionCode()
                : info.versionCode;
    }

    @SuppressWarnings("deprecation")
    private Signature[] signatures(PackageInfo info) {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P && info.signingInfo != null) {
            return info.signingInfo.getApkContentsSigners();
        }
        return info.signatures == null ? new Signature[0] : info.signatures;
    }

    private String sha256(File file) throws Exception {
        MessageDigest digest = MessageDigest.getInstance("SHA-256");
        try (InputStream input = new FileInputStream(file)) {
            byte[] buffer = new byte[16 * 1024];
            int count;
            while ((count = input.read(buffer)) != -1) {
                digest.update(buffer, 0, count);
            }
        }

        StringBuilder result = new StringBuilder();
        for (byte value : digest.digest()) {
            result.append(String.format(Locale.ROOT, "%02x", value & 0xff));
        }
        return result.toString();
    }

    private void showBanner(String message) {
        mainHandler.post(() -> {
            bannerText.setText(message);
            updateButton.setEnabled(true);
            updateButton.setText(R.string.update_install_button);
            banner.setVisibility(View.VISIBLE);
        });
    }

    private void hideBanner() {
        mainHandler.post(() -> banner.setVisibility(View.GONE));
    }

    public void close() {
        executor.shutdownNow();
    }

    private int dp(int value) {
        return Math.round(value * activity.getResources().getDisplayMetrics().density);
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
