package com.mamoussa.aicouncil;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertTrue;

import android.content.Context;
import android.content.pm.PackageInfo;
import android.content.pm.PackageManager;
import android.content.pm.Signature;
import android.os.Build;

import androidx.test.ext.junit.runners.AndroidJUnit4;
import androidx.test.platform.app.InstrumentationRegistry;

import java.io.File;

import org.junit.Test;
import org.junit.runner.RunWith;

/**
 * Exercises the exact PackageManager metadata path used by the in-app updater.
 * The test APK is its own candidate archive, so the installed package and archive
 * necessarily have the same build signer. This isolates Android 10's archive
 * metadata behavior without using owner signing secrets or changing a public APK.
 */
@RunWith(AndroidJUnit4.class)
public final class AndroidUpdateSignerCompatibilityTest {
    @Test
    public void packageArchiveSignerMetadataMatchesInstalledPackage() throws Exception {
        Context context = InstrumentationRegistry.getInstrumentation().getTargetContext();
        PackageManager packageManager = context.getPackageManager();
        File installedApk = new File(context.getApplicationInfo().sourceDir);

        int archiveFlags = AndroidUpdateManager.archiveSigningFlags();
        assertTrue((archiveFlags & PackageManager.GET_SIGNATURES) != 0);
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) {
            assertTrue((archiveFlags & PackageManager.GET_SIGNING_CERTIFICATES) != 0);
        }

        PackageInfo archive = packageManager.getPackageArchiveInfo(
                installedApk.getAbsolutePath(),
                archiveFlags
        );
        assertNotNull("PackageManager did not parse the installed APK archive", archive);
        assertEquals(context.getPackageName(), archive.packageName);

        int installedFlags = Build.VERSION.SDK_INT >= Build.VERSION_CODES.P
                ? PackageManager.GET_SIGNING_CERTIFICATES
                : PackageManager.GET_SIGNATURES;
        PackageInfo installed = packageManager.getPackageInfo(
                context.getPackageName(),
                installedFlags
        );

        Signature[] candidateSigners = AndroidUpdateManager.signatures(archive);
        Signature[] installedSigners = AndroidUpdateManager.signatures(installed);
        assertEquals(1, candidateSigners.length);
        assertEquals(1, installedSigners.length);
        assertEquals(candidateSigners[0], installedSigners[0]);
    }
}
