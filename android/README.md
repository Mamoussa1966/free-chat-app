# AI Council for Android — free APK distribution

This is a small native Android shell around the existing, owner-operated AI Council web application. It opens the current production site inside an Android WebView; it does not copy the Python/Streamlit backend into the phone and it does not change the production application.

## Download

The public APK and its SHA-256 checksum are published in the repository's GitHub Releases under tags beginning with `android-v`:

https://github.com/Mamoussa1966/free-chat-app/releases

Download the asset named `app-debug.apk` on the Android phone. Open it from Downloads and follow Android's installation prompt. Depending on the browser and Android version, the phone may ask to allow that browser to install unknown apps. Only install APK files linked from this repository's Releases page and verify the checksum shown in the release notes.

## What the app does

- Shows the existing AI Council production site in an app window.
- Uses the exact repository brand artwork to generate square Android launcher icons and a 512x512 store-ready icon.
- Retains the WebView's first-party cookies and web storage between app launches.
- Keeps Streamlit-hosted navigation, Cloudflare Turnstile challenge frames, and the approved Supabase Auth origin inside the Android WebView.
- Enables third-party cookies required by the hosted Turnstile widget while keeping the WebView's default User-Agent unchanged.
- Shows an Arabic error and retry screen when the main page fails to load instead of leaving a blank screen.
- Supports the system file picker for attachments.
- Requests Android microphone permission only when the AI Council page requests audio capture; the request is restricted to the exact AI Council origin.
- Opens other HTTPS domains, email links and phone links externally.
- Cancels TLS certificate errors. Clear-text HTTP is disabled.
- Does not include provider API keys, Supabase service-role keys, Cloudflare tokens, passwords, or any other project secrets.

The phone needs an internet connection. The app is a WebView client, not a separate offline AI engine. Google OAuth flows that leave the approved in-app origins may complete in the external browser and may require a separate sign-in in the app.

## Updates without downloading another APK

The Android package is a thin WebView shell around the hosted AI Council service. The Python/Streamlit interface, room layout, branding, and other web-delivered features are served remotely. When those files are updated and the hosted service redeploys, the existing installed APK displays the updated app on its next page load; no new APK file is required for web-only changes.

Changes to the native Android shell itself (Java code, Android permissions, embedded launcher resources, or package configuration) are different: they require a newly built APK and Android's normal installation confirmation. An ordinary Android app cannot silently replace its own installed package. This project does not request device-owner privileges, install packages in the background, or use a paid app store.

The displayed **الإصدار 1.0.9** label identifies the currently published Android shell. Web-only updates do not change that native package version.

## Signing and future updates

The first public build is a **debug-signed community APK** produced by GitHub Actions. No private signing key is stored in this public repository. GitHub-hosted build jobs use an isolated debug key, so a later build may have a different signing certificate. Until a private owner-controlled signing key is configured, installing a later build may require uninstalling the previous APK first and then installing the new one. Uninstalling removes local WebView cookies and local app data; sign in again after reinstalling. Server-side conversations remain governed by the existing AI Council account and storage.

Do not trust APKs or update instructions sent outside the repository's official Releases page.

## Rebuild locally

Requirements: JDK 17, Android SDK platform 35 and build-tools 35.0.0, Gradle 8.9, Python 3, and Pillow.

From the repository root:

```bash
python3 -m pip install Pillow
python3 android/tools/generate_icons.py
python3 android/tools/check_android_source.py
gradle --no-daemon :app:lintDebug :app:assembleDebug -p android
```

The CI workflow runs the same icon/source checks, Android lint, APK signing verification, and package metadata checks before publishing.

## Package identity

- Application ID: `com.mamoussa.aicouncil`
- Minimum Android version: Android 6.0 (API 23)
- Target SDK: API 34
- Display name: `AI Council`
