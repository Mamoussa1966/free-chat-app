package com.mamoussa.aicouncil;

import android.content.pm.PackageInfo;
import android.content.pm.PackageManager;
import android.content.pm.Signature;
import android.os.Build;

import java.io.File;

/**
 * One signer-metadata implementation shared by the foreground and periodic updaters.
 *
 * Archive parsing requests both signer flags on Android P+ because PackageManager
 * implementations may populate the legacy archive field only. Installed-package
 * queries continue to use the modern API on Android P+.
 */
final class AndroidUpdateSignatureVerifier {
    private AndroidUpdateSignatureVerifier() {
    }

    static int installedPackageFlags() {
        return Build.VERSION.SDK_INT >= Build.VERSION_CODES.P
                ? PackageManager.GET_SIGNING_CERTIFICATES
                : PackageManager.GET_SIGNATURES;
    }

    @SuppressWarnings("deprecation")
    static int archiveSigningFlags() {
        return Build.VERSION.SDK_INT >= Build.VERSION_CODES.P
                ? PackageManager.GET_SIGNING_CERTIFICATES | PackageManager.GET_SIGNATURES
                : PackageManager.GET_SIGNATURES;
    }

    static PackageInfo getInstalledPackageInfo(PackageManager manager, String packageName)
            throws PackageManager.NameNotFoundException {
        return manager.getPackageInfo(packageName, installedPackageFlags());
    }

    static PackageInfo getArchivePackageInfo(PackageManager manager, File apkFile) {
        return manager.getPackageArchiveInfo(apkFile.getAbsolutePath(), archiveSigningFlags());
    }

    @SuppressWarnings("deprecation")
    static Signature[] signatures(PackageInfo info) {
        if (info == null) {
            return new Signature[0];
        }
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P && info.signingInfo != null) {
            Signature[] currentSigners = info.signingInfo.getApkContentsSigners();
            if (currentSigners != null && currentSigners.length > 0) {
                return currentSigners;
            }
        }
        return info.signatures == null ? new Signature[0] : info.signatures;
    }

    static boolean hasMatchingSingleSigner(PackageInfo installed, PackageInfo candidate) {
        Signature[] installedSigners = signatures(installed);
        Signature[] candidateSigners = signatures(candidate);
        return installedSigners.length == 1
                && candidateSigners.length == 1
                && installedSigners[0].equals(candidateSigners[0]);
    }
}
