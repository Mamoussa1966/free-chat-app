# AI Council for Android — free APK distribution

This is a small native Android shell around the existing, owner-operated AI Council web application. It opens the current production site inside an Android WebView; it does not copy the Python/Streamlit backend into the phone and it does not change the production application.

## One-tap Android share link

The single customer-facing URL is:

https://ai-council-share-page.onrender.com/

Android App Links associate that HTTPS host with package `com.mamoussa.aicouncil`. The association is published at `share/.well-known/assetlinks.json` and uses the SHA-256 fingerprint of the persistent owner signing certificate. The Android manifest declares the host with `android:autoVerify="true"`.

- If a supported AI Council APK is installed and Android has verified the domain, tapping the share URL opens AI Council directly. No browser landing page or second download button is shown.
- If the app is not installed, the browser fallback immediately navigates to the official versioned APK asset.
- The link preview uses only the original AI Council 512px logo, Arabic/English app identity, and app description.
- iPhone/iPad cannot install Android APK files; the fallback page identifies the Android-only limitation.
- The first App Links-capable build is v1.0.13. Existing v1.0.12 installations do not contain the required App Links intent filter. Their first tap on the same link will therefore start the v1.0.13 APK download. Because v1.0.12 and v1.0.13 are signed by the same persistent owner key, v1.0.13 installs as a normal in-place update and preserves the app and its local WebView data. After that update, the same share URL opens the app directly once Android verifies the host.

Android App Links require both the matching manifest intent filter and the website's publicly served Digital Asset Links JSON file. Do not change the package name, signing key, signing certificate fingerprint, or Render host without updating both sides and publishing a new APK.

## Download

The public APK and its SHA-256 checksum are published in the repository's GitHub Releases under tags beginning with `android-v`:

https://github.com/Mamoussa1966/free-chat-app/releases

Download the asset named `app-debug.apk` on the Android phone. The filename is retained for compatibility with older in-app updater versions; since v1.0.15 the APK bytes are built from the non-debuggable Gradle `release` variant, not the `debug` variant. Open it from Downloads and follow Android's installation prompt. Depending on the browser and Android version, the phone may ask to allow that browser to install unknown apps. Only install APK files linked from this repository's Releases page and verify the checksum shown in the release notes.

## What the app does

- Shows the existing AI Council production site in an app window.
- Uses the exact repository brand artwork to generate square Android launcher icons and a 512x512 store-ready icon.
- Retains the WebView's first-party cookies and web storage between app launches.
- Keeps Streamlit-hosted navigation, Cloudflare Turnstile challenge frames, and the approved Supabase Auth origin inside the Android WebView.
- Enables third-party cookies required by the hosted Turnstile widget while keeping the WebView's default User-Agent unchanged.
- Shows an Arabic error and retry screen when the main page fails to load instead of leaving a blank screen.
- Supports the system file picker for attachments.
- Declares `CAMERA`, `RECORD_AUDIO` and `MODIFY_AUDIO_SETTINGS` for Android WebView capture/routing. Microphone and camera runtime permissions are requested only when their respective capture controls are used; WebView capture grants remain restricted to the exact AI Council origin. Both `android.hardware.camera` and `android.hardware.camera.any` are optional for installation; devices without a camera remain installable.
- Opens other HTTPS domains, email links and phone links externally.
- Cancels TLS certificate errors. Clear-text HTTP is disabled.
- Does not include provider API keys, Supabase service-role keys, Cloudflare tokens, passwords, or any other project secrets.

The phone needs an internet connection. The app is a WebView client, not a separate offline AI engine. Google OAuth flows that leave the approved in-app origins may complete in the external browser and may require a separate sign-in in the app.

## Automatic web updates and verified Android APK updates

The Android package is a thin WebView shell around the hosted AI Council service. The Python/Streamlit interface, room layout, branding and other web-delivered features are served remotely. When those files are updated and the hosted service redeploys, the installed APK displays the updated app on its next page load; no APK download is needed for web-only changes.

For native Android changes, the app checks the latest public `android-vX.Y.Z` GitHub Release whenever it returns to the foreground (at most once every six hours) and also schedules a WorkManager check every 12 hours while the app is not open. The background worker requires a network connection, downloads the APK and detached SHA-256 checksum into private app storage, verifies the checksum, package ID, version code and exact match with the installed signing certificate, then posts an update notification when Android notification permission is available. Tapping the notification opens AI Council and shows the staged update; the user must then press the in-app Install update button before Android's `PackageInstaller` confirmation screen is opened. If notifications are denied, the verified update remains cached and is shown the next time the app opens. Opening or resuming AI Council never starts the Android installer. WorkManager is best-effort: Android may defer periodic jobs during Doze, battery restrictions or when the device is force-stopped; the foreground check remains the fallback.

On Android 8 and later, each device may need to allow AI Council to install apps from this source once in Android Settings. After that permission is granted, the user returns to AI Council and explicitly presses Install update to begin the verified installation flow. The user must still approve the Android system confirmation; standard consumer Android does not allow the app to bypass that system consent. The update check and download use public GitHub endpoints; no paid service or provider API is involved. If Android aborts or the user declines installation, the verified APK remains staged and the in-app retry control stays available. The app does not reopen the installer automatically.

## Owner-controlled signing key

Production APK publishing fails closed unless all four repository Actions secrets are present. Keep the owner-controlled JKS signing key and an encrypted offline backup securely. Never commit the keystore or paste its password or Base64 data into a chat, issue, PR, log or source file.

Repository Actions secrets:
- `ANDROID_KEYSTORE_BASE64`
- `ANDROID_KEYSTORE_PASSWORD`
- `ANDROID_KEY_ALIAS`
- `ANDROID_KEY_PASSWORD`

Pull-request validation can build using the disposable runner key, but the Production release job requires the persistent key and will stop before publishing if it is absent.

## Rebuild locally

Requirements: JDK 17, Android SDK platform 35 and build-tools 35.0.0, Gradle 8.9, Python 3, and Pillow.

From the repository root:

```bash
python3 -m pip install Pillow
python3 android/tools/generate_icons.py
python3 android/tools/check_android_source.py
gradle --no-daemon :app:lintRelease :app:assembleRelease -p android
```

The CI workflow runs icon/source checks, Release-variant lint and assembly, a fail-closed `application-debuggable` rejection, package/signature/checksum/zip-alignment verification, and an Android Emulator install/launch check before publishing. Production builds require the persistent owner signing key; pull-request builds use the disposable runner key solely for non-public validation.

## Package identity

- Application ID: `com.mamoussa.aicouncil`
- Minimum Android version: Android 6.0 (API 23)
- Target SDK: API 34
- Display name: `AI Council`
