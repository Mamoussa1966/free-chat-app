package com.mamoussa.aicouncil;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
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
 * Exercises the exact shared PackageManager metadata path used by both updater flows.
 * The test APK is its own candidate archive, so the installed package and archive
 * necessarily have the same build signer. This isolates Android 10 archive metadata
 * behavior without owner signing secrets or changing a public APK.
 */
@RunWith(AndroidJUnit4.class)
public final class AndroidUpdateSignerCompatibilityTest {
    @Test
    public void packageArchiveSignerMetadataMatchesInstalledPackage() throws Exception {
        Context context = InstrumentationRegistry.getInstrumentation().getTargetContext();
        PackageManager packageManager = context.getPackageManager();
        File installedApk = new File(context.getApplicationInfo().sourceDir);

        int archiveFlags = AndroidUpdateSignatureVerifier.archiveSigningFlags();
        assertTrue((archiveFlags & PackageManager.GET_SIGNATURES) != 0);
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) {
            assertTrue((archiveFlags & PackageManager.GET_SIGNING_CERTIFICATES) != 0);
            assertTrue((AndroidUpdateSignatureVerifier.installedPackageFlags()
                    & PackageManager.GET_SIGNING_CERTIFICATES) != 0);
        }

        PackageInfo archive = AndroidUpdateSignatureVerifier.getArchivePackageInfo(
                packageManager,
                installedApk
        );
        assertNotNull("PackageManager did not parse the installed APK archive", archive);
        assertEquals(context.getPackageName(), archive.packageName);

        PackageInfo installed = AndroidUpdateSignatureVerifier.getInstalledPackageInfo(
                packageManager,
                context.getPackageName()
        );

        Signature[] candidateSigners = AndroidUpdateSignatureVerifier.signatures(archive);
        Signature[] installedSigners = AndroidUpdateSignatureVerifier.signatures(installed);
        assertEquals(1, candidateSigners.length);
        assertEquals(1, installedSigners.length);
        assertEquals(candidateSigners[0], installedSigners[0]);
        assertTrue(AndroidUpdateSignatureVerifier.hasMatchingSingleSigner(installed, archive));
    }

    @Test
    public void legacyArchiveSignatureFallbackAndSingleSignerPolicyRemainStrict() {
        // On API 28+, a PackageInfo with no modern signingInfo models an archive
        // implementation that supplies only the deprecated signatures field.
        PackageInfo legacyArchive = new PackageInfo();
        Signature signer = new Signature(new byte[]{1, 3, 3, 7});
        legacyArchive.signatures = new Signature[]{signer};

        Signature[] extracted = AndroidUpdateSignatureVerifier.signatures(legacyArchive);
        assertEquals(1, extracted.length);
        assertEquals(signer, extracted[0]);
        assertTrue(AndroidUpdateSignatureVerifier.hasMatchingSingleSigner(
                legacyArchive,
                legacyArchive
        ));

        PackageInfo multiSignerArchive = new PackageInfo();
        multiSignerArchive.signatures = new Signature[]{
                signer,
                new Signature(new byte[]{7, 3, 3, 1})
        };
        assertFalse(AndroidUpdateSignatureVerifier.hasMatchingSingleSigner(
                legacyArchive,
                multiSignerArchive
        ));
    }
}
