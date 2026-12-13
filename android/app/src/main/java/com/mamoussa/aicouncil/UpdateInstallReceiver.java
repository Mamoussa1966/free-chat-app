package com.mamoussa.aicouncil;

import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageInstaller;
import android.os.Build;
import android.util.Log;
import android.widget.Toast;

import java.io.File;
import java.util.Locale;

public final class UpdateInstallReceiver extends BroadcastReceiver {
    private static final String TAG = "AICouncilUpdater";

    @Override
    @SuppressWarnings("deprecation")
    public void onReceive(Context context, Intent intent) {
        int status = intent.getIntExtra(
                PackageInstaller.EXTRA_STATUS,
                PackageInstaller.STATUS_FAILURE
        );
        int sessionId = intent.getIntExtra(PackageInstaller.EXTRA_SESSION_ID, -1);
        String detail = intent.getStringExtra(PackageInstaller.EXTRA_STATUS_MESSAGE);
        Log.i(TAG,
                "PACKAGE_INSTALL_CALLBACK sessionId=" + sessionId
                        + " status=" + status
                        + " statusMessagePresent=" + (detail != null && !detail.isEmpty())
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
                context.startActivity(confirmation);
            } else {
                Log.w(TAG, "PACKAGE_INSTALL_CONFIRMATION_INTENT_MISSING sessionId=" + sessionId);
            }
            return;
        }

        if (status == PackageInstaller.STATUS_SUCCESS) {
            Log.i(TAG, "PACKAGE_INSTALL_SUCCESS sessionId=" + sessionId);
            android.content.SharedPreferences preferences = context.getSharedPreferences(
                    "ai_council_update_check", Context.MODE_PRIVATE
            );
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

        // Preserve a cancelled/failed update, but require another explicit tap to retry.
        context.getSharedPreferences("ai_council_update_check", Context.MODE_PRIVATE)
                .edit()
                .putBoolean(AndroidUpdateManager.PREF_PENDING_REQUIRES_TAP, true)
                .putLong("last_check_ms", 0L)
                .apply();

        boolean aborted = status == PackageInstaller.STATUS_FAILURE_ABORTED
                || (detail != null
                && detail.toUpperCase(Locale.ROOT).contains("INSTALL_FAILED_ABORTED"));
        Log.w(TAG,
                "PACKAGE_INSTALL_FAILURE sessionId=" + sessionId
                        + " status=" + status
                        + " abortedClassification=" + aborted
        );
        String message;
        if (aborted) {
            message = context.getString(R.string.update_install_aborted);
        } else {
            message = context.getString(R.string.update_install_failed)
                    + (detail == null ? "" : " (" + detail + ")");
        }
        Toast.makeText(context, message, Toast.LENGTH_LONG).show();
    }
}
