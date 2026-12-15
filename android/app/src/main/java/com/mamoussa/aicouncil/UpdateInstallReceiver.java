package com.mamoussa.aicouncil;

import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.PackageInstaller;
import android.os.Build;
import android.util.Log;
import android.widget.Toast;

import java.io.File;
import java.util.Locale;

public final class UpdateInstallReceiver extends BroadcastReceiver {
    private static final String TAG = "AICouncilUpdater";
    private static final String PREFS_NAME = "ai_council_update_check";
    private static final String PREF_LAST_INSTALL_STATUS = "last_install_status";
    private static final String PREF_LAST_INSTALL_SESSION_ID = "last_install_session_id";
    private static final String PREF_LAST_INSTALL_DETAIL = "last_install_status_detail";
    private static final String PREF_LAST_INSTALL_STAGE = "last_install_stage";
    private static final String PREF_LAST_INSTALL_CALLBACK_MS = "last_install_callback_ms";
    private static final int MAX_STATUS_DETAIL_CHARS = 180;

    static String sanitizeStatusDetail(String value) {
        if (value == null || value.trim().isEmpty()) {
            return "";
        }
        StringBuilder safe = new StringBuilder();
        boolean previousWasSpace = false;
        for (int index = 0; index < value.length() && safe.length() < MAX_STATUS_DETAIL_CHARS; index++) {
            char character = value.charAt(index);
            if (Character.isISOControl(character) || Character.isWhitespace(character)) {
                if (!previousWasSpace && safe.length() > 0) {
                    safe.append(' ');
                    previousWasSpace = true;
                }
            } else {
                safe.append(character);
                previousWasSpace = false;
            }
        }
        return safe.toString().trim();
    }

    private static void saveInstallCallback(
            SharedPreferences preferences,
            int status,
            int sessionId,
            String detail,
            String stage
    ) {
        preferences.edit()
                .putInt(PREF_LAST_INSTALL_STATUS, status)
                .putInt(PREF_LAST_INSTALL_SESSION_ID, sessionId)
                .putString(PREF_LAST_INSTALL_DETAIL, detail)
                .putString(PREF_LAST_INSTALL_STAGE, stage)
                .putLong(PREF_LAST_INSTALL_CALLBACK_MS, System.currentTimeMillis())
                .apply();
    }

    @Override
    @SuppressWarnings("deprecation")
    public void onReceive(Context context, Intent intent) {
        int status = intent.getIntExtra(
                PackageInstaller.EXTRA_STATUS,
                PackageInstaller.STATUS_FAILURE
        );
        int sessionId = intent.getIntExtra(PackageInstaller.EXTRA_SESSION_ID, -1);
        String detail = sanitizeStatusDetail(
                intent.getStringExtra(PackageInstaller.EXTRA_STATUS_MESSAGE)
        );
        SharedPreferences preferences = context.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE);
        saveInstallCallback(preferences, status, sessionId, detail, "callback_received");
        Log.i(TAG,
                "PACKAGE_INSTALL_CALLBACK sessionId=" + sessionId
                        + " status=" + status
                        + " statusDetail=" + (detail.isEmpty() ? "NONE" : detail)
        );

        if (status == PackageInstaller.STATUS_PENDING_USER_ACTION) {
            Intent confirmation;
            if (Build.VERSION.SDK_INT >= 33) {
                confirmation = intent.getParcelableExtra(Intent.EXTRA_INTENT, Intent.class);
            } else {
                confirmation = intent.getParcelableExtra(Intent.EXTRA_INTENT);
            }
            Log.i(TAG,
                    "PACKAGE_INSTALL_PENDING_USER_ACTION sessionId=" + sessionId
                            + " confirmationIntentPresent=" + (confirmation != null)
            );
            if (confirmation != null) {
                confirmation.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                try {
                    context.startActivity(confirmation);
                    saveInstallCallback(preferences, status, sessionId, detail, "confirmation_activity_launched");
                    Log.i(TAG, "PACKAGE_INSTALL_CONFIRMATION_LAUNCHED sessionId=" + sessionId);
                } catch (RuntimeException exception) {
                    saveInstallCallback(preferences, status, sessionId, detail, "confirmation_activity_launch_failed");
                    Log.e(TAG, "PACKAGE_INSTALL_CONFIRMATION_LAUNCH_FAILED sessionId=" + sessionId
                            + " type=" + exception.getClass().getSimpleName());
                    Toast.makeText(
                            context,
                            R.string.update_install_confirmation_open_failed,
                            Toast.LENGTH_LONG
                    ).show();
                }
            } else {
                saveInstallCallback(preferences, status, sessionId, detail, "confirmation_intent_missing");
                Log.w(TAG, "PACKAGE_INSTALL_CONFIRMATION_INTENT_MISSING sessionId=" + sessionId);
                Toast.makeText(
                        context,
                        R.string.update_install_confirmation_missing,
                        Toast.LENGTH_LONG
                ).show();
            }
            return;
        }

        if (status == PackageInstaller.STATUS_SUCCESS) {
            saveInstallCallback(preferences, status, sessionId, detail, "install_succeeded");
            Log.i(TAG, "PACKAGE_INSTALL_SUCCESS sessionId=" + sessionId);
            String pendingPath = preferences.getString(AndroidUpdateManager.PREF_PENDING_APK, null);
            if (pendingPath != null) {
                new File(pendingPath).delete();
            }
            preferences.edit()
                    .remove(AndroidUpdateManager.PREF_PENDING_APK)
                    .remove(AndroidUpdateManager.PREF_PENDING_VERSION_CODE)
                    .remove(AndroidUpdateManager.PREF_PENDING_VERSION_NAME)
                    .remove(AndroidUpdateManager.PREF_PENDING_REQUIRES_TAP)
                    .putLong("last_check_ms", System.currentTimeMillis())
                    .apply();
            Toast.makeText(context, R.string.update_install_success, Toast.LENGTH_LONG).show();
            return;
        }

        // Keep the verified APK and require a fresh explicit tap after any failure.
        preferences.edit()
                .putBoolean(AndroidUpdateManager.PREF_PENDING_REQUIRES_TAP, true)
                .putLong("last_check_ms", 0L)
                .apply();

        boolean aborted = status == PackageInstaller.STATUS_FAILURE_ABORTED
                || (detail.toUpperCase(Locale.ROOT).contains("INSTALL_FAILED_ABORTED"));
        String detailForLog = detail.isEmpty() ? "NONE" : detail;
        Log.w(TAG,
                "PACKAGE_INSTALL_FAILURE sessionId=" + sessionId
                        + " status=" + status
                        + " statusDetail=" + detailForLog
                        + " abortedClassification=" + aborted
        );
        saveInstallCallback(preferences, status, sessionId, detail, aborted ? "install_aborted" : "install_failed");

        String message;
        if (aborted && !detail.isEmpty()) {
            message = context.getString(R.string.update_install_aborted_detail, status, detail);
        } else if (aborted) {
            message = context.getString(R.string.update_install_aborted_code, status);
        } else if (!detail.isEmpty()) {
            message = context.getString(R.string.update_install_failed_detail, status, detail);
        } else {
            message = context.getString(R.string.update_install_failed);
        }
        Toast.makeText(context, message, Toast.LENGTH_LONG).show();
    }
}
