package com.mamoussa.aicouncil;

import android.Manifest;
import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.PackageInfo;
import android.content.pm.PackageManager;
import android.content.pm.Signature;
import android.os.Build;
import android.util.Log;

import androidx.work.BackoffPolicy;
import androidx.work.Constraints;
import androidx.work.ExistingPeriodicWorkPolicy;
import androidx.work.NetworkType;
import androidx.work.PeriodicWorkRequest;
import androidx.work.WorkManager;
import androidx.work.Worker;
import androidx.work.WorkerParameters;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.security.MessageDigest;
import java.util.Locale;
import java.util.concurrent.TimeUnit;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Periodically downloads and verifies an update; Android still requires user approval to install. */
public final class UpdateCheckWorker extends Worker {
    private static final String TAG = "AICouncilUpdateWorker";
    private static final String WORK_NAME = "ai-council-background-update-check";
    private static final String RELEASES_API =
            "https://api.github.com/repos/Mamoussa1966/free-chat-app/releases?per_page=30";
    private static final Pattern RELEASE_TAG =
            Pattern.compile("^android-v1\\.0\\.(\\d+)$");
    private static final long MAX_APK_BYTES = 30L * 1024L * 1024L;
    private static final String CHANNEL_ID = "ai_council_updates";
    private static final int NOTIFICATION_ID = 16016;

    public UpdateCheckWorker(Context context, WorkerParameters parameters) {
        super(context, parameters);
    }

    public static void schedule(Context context) {
        Constraints constraints = new Constraints.Builder()
                .setRequiredNetworkType(NetworkType.CONNECTED)
                .build();
        PeriodicWorkRequest request = new PeriodicWorkRequest.Builder(
                UpdateCheckWorker.class, 12, TimeUnit.HOURS
        )
                .setConstraints(constraints)
                .setInitialDelay(1, TimeUnit.HOURS)
                .setBackoffCriteria(BackoffPolicy.EXPONENTIAL, 1, TimeUnit.MINUTES)
                .build();
        WorkManager.getInstance(context.getApplicationContext()).enqueueUniquePeriodicWork(
                WORK_NAME, ExistingPeriodicWorkPolicy.KEEP, request
        );
    }

    @Override
    public Result doWork() {
        try {
            checkAndPrepareUpdate();
            return Result.success();
        } catch (Exception exception) {
            Log.w(TAG, "Background update check will retry after a transient failure.", exception);
            return Result.retry();
        }
    }

    private void checkAndPrepareUpdate() throws Exception {
        Context context = getApplicationContext();
        JSONArray releases = new JSONArray(readHttpsText(RELEASES_API, 4 * 1024 * 1024));
        JSONObject latestRelease = null;
        long latestVersionCode = -1L;
        for (int index = 0; index < releases.length(); index++) {
            JSONObject candidate = releases.getJSONObject(index);
            if (candidate.optBoolean("draft", true) || candidate.optBoolean("prerelease", true)) {
                continue;
            }
            Matcher tag = RELEASE_TAG.matcher(candidate.optString("tag_name", ""));
            if (!tag.matches()) {
                continue;
            }
            long code = Long.parseLong(tag.group(1));
            if (code > latestVersionCode) {
                latestVersionCode = code;
                latestRelease = candidate;
            }
        }

        if (latestRelease == null || latestVersionCode <= BuildConfig.VERSION_CODE) {
            Log.i(TAG, "BACKGROUND_UPDATE_CHECK_NO_NEW_RELEASE");
            return;
        }

        SharedPreferences preferences = context.getSharedPreferences(
                "ai_council_update_check", Context.MODE_PRIVATE
        );
        String oldPath = preferences.getString(AndroidUpdateManager.PREF_PENDING_APK, null);
        long oldCode = preferences.getLong(AndroidUpdateManager.PREF_PENDING_VERSION_CODE, -1L);
        if (oldPath != null && oldCode >= latestVersionCode && new File(oldPath).isFile()) {
            Log.i(TAG, "BACKGROUND_UPDATE_ALREADY_PREPARED");
            return;
        }

        JSONArray assets = latestRelease.optJSONArray("assets");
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
                apkUrl = validateReleaseAssetUrl(url);
            } else if ("app-debug.apk.sha256".equals(name)) {
                checksumUrl = validateReleaseAssetUrl(url);
            }
        }
        if (apkUrl == null || checksumUrl == null) {
            throw new IOException("The APK or checksum asset is missing.");
        }

        File apkFile = downloadAndVerifyApk(apkUrl, checksumUrl, latestVersionCode);
        try {
            validateInstalledPackage(context, apkFile, latestVersionCode);
        } catch (Exception exception) {
            apkFile.delete();
            throw exception;
        }
        if (oldPath != null && !oldPath.equals(apkFile.getAbsolutePath())) {
            new File(oldPath).delete();
        }
        preferences.edit()
                .putString(AndroidUpdateManager.PREF_PENDING_APK, apkFile.getAbsolutePath())
                .putLong(AndroidUpdateManager.PREF_PENDING_VERSION_CODE, latestVersionCode)
                .putString(AndroidUpdateManager.PREF_PENDING_VERSION_NAME, "1.0." + latestVersionCode)
                .putBoolean(AndroidUpdateManager.PREF_PENDING_REQUIRES_TAP, false)
                .apply();
        postUpdateNotification(context, latestVersionCode);
        Log.i(TAG, "BACKGROUND_UPDATE_PREPARED versionCode=" + latestVersionCode);
    }

    private File downloadAndVerifyApk(String apkUrl, String checksumUrl, long versionCode)
            throws Exception {
        String checksumText = new String(
                readHttpsBytes(checksumUrl, 4096),
                java.nio.charset.StandardCharsets.UTF_8
        ).trim();
        String expectedHash = checksumText.split("\\s+")[0].toLowerCase(Locale.ROOT);
        if (!expectedHash.matches("^[0-9a-f]{64}$")) {
            throw new IOException("The update checksum is invalid.");
        }

        File directory = new File(getApplicationContext().getFilesDir(), "updates");
        if (!directory.isDirectory() && !directory.mkdirs()) {
            throw new IOException("Unable to prepare the private update directory.");
        }
        File apkFile = new File(directory, "ai-council-update-" + versionCode + ".apk");
        File temporaryFile = new File(directory, apkFile.getName() + ".part");
        temporaryFile.delete();
        try (InputStream input = openHttpsStream(apkUrl);
             FileOutputStream output = new FileOutputStream(temporaryFile)) {
            byte[] buffer = new byte[16 * 1024];
            long total = 0L;
            int count;
            while ((count = input.read(buffer)) != -1) {
                total += count;
                if (total > MAX_APK_BYTES) {
                    throw new IOException("The update APK exceeds the size limit.");
                }
                output.write(buffer, 0, count);
            }
            output.getFD().sync();
        } catch (Exception exception) {
            temporaryFile.delete();
            throw exception;
        }

        if (!expectedHash.equals(sha256(temporaryFile))) {
            temporaryFile.delete();
            throw new IOException("The update APK checksum did not match.");
        }
        if (apkFile.exists() && !apkFile.delete()) {
            temporaryFile.delete();
            throw new IOException("Unable to replace the previous cached update.");
        }
        if (!temporaryFile.renameTo(apkFile)) {
            temporaryFile.delete();
            throw new IOException("Unable to finalize the downloaded update.");
        }
        return apkFile;
    }

    private void validateInstalledPackage(Context context, File apkFile, long expectedVersion)
            throws Exception {
        PackageManager manager = context.getPackageManager();
        int flags = Build.VERSION.SDK_INT >= Build.VERSION_CODES.P
                ? PackageManager.GET_SIGNING_CERTIFICATES : PackageManager.GET_SIGNATURES;
        PackageInfo installed = manager.getPackageInfo(context.getPackageName(), flags);
        PackageInfo candidate = manager.getPackageArchiveInfo(apkFile.getAbsolutePath(), flags);
        if (candidate == null || !context.getPackageName().equals(candidate.packageName)) {
            throw new IOException("The downloaded package is not AI Council.");
        }
        if (versionCode(candidate) != expectedVersion
                || versionCode(candidate) <= versionCode(installed)) {
            throw new IOException("The downloaded package version is not a valid upgrade.");
        }
        Signature[] installedSigners = signatures(installed);
        Signature[] candidateSigners = signatures(candidate);
        if (installedSigners.length != 1 || candidateSigners.length != 1
                || !installedSigners[0].equals(candidateSigners[0])) {
            throw new IOException("The downloaded package signing certificate does not match.");
        }
    }

    private long versionCode(PackageInfo info) {
        return Build.VERSION.SDK_INT >= Build.VERSION_CODES.P
                ? info.getLongVersionCode() : info.versionCode;
    }

    @SuppressWarnings("deprecation")
    private Signature[] signatures(PackageInfo info) {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P && info.signingInfo != null) {
            return info.signingInfo.getApkContentsSigners();
        }
        return info.signatures == null ? new Signature[0] : info.signatures;
    }

    private void postUpdateNotification(Context context, long versionCode) {
        if (Build.VERSION.SDK_INT >= 33
                && context.checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS)
                != PackageManager.PERMISSION_GRANTED) {
            Log.i(TAG, "BACKGROUND_UPDATE_NOTIFICATION_PERMISSION_NOT_GRANTED");
            return;
        }
        NotificationManager manager = (NotificationManager) context.getSystemService(
                Context.NOTIFICATION_SERVICE
        );
        if (manager == null) {
            return;
        }
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            manager.createNotificationChannel(new NotificationChannel(
                    CHANNEL_ID,
                    context.getString(R.string.update_background_notification_title),
                    NotificationManager.IMPORTANCE_DEFAULT
            ));
        }
        Intent openApp = new Intent(context, MainActivity.class);
        openApp.setFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP);
        int flags = PendingIntent.FLAG_UPDATE_CURRENT;
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) {
            flags |= PendingIntent.FLAG_IMMUTABLE;
        }
        PendingIntent contentIntent = PendingIntent.getActivity(
                context, NOTIFICATION_ID, openApp, flags
        );
        Notification.Builder builder = Build.VERSION.SDK_INT >= Build.VERSION_CODES.O
                ? new Notification.Builder(context, CHANNEL_ID)
                : new Notification.Builder(context);
        Notification notification = builder
                .setSmallIcon(android.R.drawable.stat_sys_download_done)
                .setContentTitle(context.getString(R.string.update_background_notification_title))
                .setContentText(context.getString(
                        R.string.update_background_notification_body, "1.0." + versionCode
                ))
                .setContentIntent(contentIntent)
                .setAutoCancel(true)
                .setPriority(Notification.PRIORITY_DEFAULT)
                .build();
        manager.notify(NOTIFICATION_ID, notification);
    }

    private String validateReleaseAssetUrl(String value) throws Exception {
        URL url = new URL(value);
        if (!"https".equalsIgnoreCase(url.getProtocol())
                || !"github.com".equalsIgnoreCase(url.getHost())
                || !url.getPath().contains("/releases/download/")) {
            throw new IOException("The release asset URL is not an approved GitHub HTTPS asset.");
        }
        return value;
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

    private InputStream openHttpsStream(String value) throws Exception {
        URL url = new URL(value);
        String host = url.getHost().toLowerCase(Locale.ROOT);
        if (!"https".equalsIgnoreCase(url.getProtocol())
                || !("github.com".equals(host) || "api.github.com".equals(host))) {
            throw new IOException("Update URL is not an approved GitHub HTTPS address.");
        }
        HttpURLConnection connection = (HttpURLConnection) url.openConnection();
        connection.setConnectTimeout(15000);
        connection.setReadTimeout(30000);
        connection.setInstanceFollowRedirects(true);
        connection.setRequestProperty("User-Agent", "AI-Council-Android-Background-Updater");
        connection.setRequestProperty("Accept", "application/vnd.github+json");
        connection.setRequestMethod("GET");
        int status = connection.getResponseCode();
        if (status < 200 || status >= 300) {
            connection.disconnect();
            throw new IOException("GitHub update request failed with HTTP " + status + ".");
        }
        return new DisconnectingInputStream(connection, connection.getInputStream());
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
