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

## Automatic web updates and verified Android APK updates

The Android package is a thin WebView shell around the hosted AI Council service. The Python/Streamlit interface, room layout, branding and other web-delivered features are served remotely. When those files are updated and the hosted service redeploys, the installed APK displays the updated app on its next page load; no APK download is needed for web-only changes.

For native Android changes, the app checks the latest public `android-vX.Y.Z` GitHub Release when it opens (at most once every six hours). When a newer release exists, it shows an Arabic update banner. After the user taps **تحديث**, the app downloads the APK and detached SHA-256 checksum, verifies the checksum, package ID, version code and exact match with the installed signing certificate, then passes the APK to Android's `PackageInstaller`. Android displays its normal installation confirmation; the app never silently replaces itself.

On Android 8 and later, the user may need to allow AI Council to install app updates from this source once in Android Settings. Returning to AI Council and tapping **تحديث** again starts the verified update. Public GitHub endpoints are used; no paid service or provider API is involved.

The version badge beside the canonical logo and the APK build both read `android/version.properties`, preventing the displayed version from drifting from the published package.

## Owner-controlled signing key — required before Production merge

Production APK publishing fails closed unless all four repository Actions secrets are present. Create one long-lived owner-controlled JKS signing key locally and keep a secure offline backup. Never commit the keystore or paste its password or Base64 data into a chat, issue, PR, log or source file.

Example local key creation (choose your own strong passwords and retain them securely):

```bash
keytool -genkeypair -v \
  -keystore ai-council-release.jks \
  -storetype JKS \
  -keyalg RSA -keysize 4096 -validity 10000 \
  -alias aicouncil \
  -dname "CN=AI Council, O=AI Council, C=SA"
base64 -w0 ai-council-release.jks
```

In the repository's **Settings → Secrets and variables → Actions**, create these four repository secrets:

- `ANDROID_KEYSTORE_BASE64`: the Base64 output of the JKS file.
- `ANDROID_KEYSTORE_PASSWORD`: the JKS store password.
- `ANDROID_KEY_ALIAS`: `aicouncil` (or the alias selected during key creation).
- `ANDROID_KEY_PASSWORD`: the private key password.

Do not merge this updater PR or trigger a Production APK release until the four secrets have been saved. Pull-request validation can build using the disposable runner key, but the Production release job requires the persistent key and will stop before publishing if it is absent.

## One-time migration from earlier preview APKs

The already-published v1.0.9 and v1.0.11 APKs were signed with different disposable GitHub runner keys. Android cannot accept a new certificate as an in-place update. Users on those preview builds must uninstall **AI Council only** once, then install the first stable-key APK. This clears the local WebView session/cookies, so they must sign in again. Server-side account conversations remain stored in the existing AI Council account. The separate Streamlit app and server data are not deleted.

After that one-time migration, every future APK signed with the same owner-controlled key and a higher version code can update over the existing installation without uninstalling it or clearing its app data. Android still shows its normal installation confirmation.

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
