# AI Council — Required Streamlit Community Cloud Reboot handoff

Date: 2026-12-15 (Asia/Riyadh)
Repository: `Mamoussa1966/free-chat-app`
Production branch at the time of recording: `gitops-v0.4-final`

## Canonical administration URL

**https://share.streamlit.io/**

This is the Streamlit Community Cloud workspace / administration portal. It is the correct destination for the owner to find the deployed AI Council app and use its overflow menu. It is not the public application URL, GitHub repository URL, or Cloudflare Worker URL.

## Owner's required post-update procedure

1. Open `https://share.streamlit.io/`.
2. Sign in with the GitHub account linked to the Streamlit Community Cloud account.
3. Switch to the workspace associated with GitHub repository owner `Mamoussa1966`.
4. Locate the AI Council app deployed from `Mamoussa1966/free-chat-app`.
5. Open the three-dot / overflow menu (`⋮`) beside the app entry.
6. Select **Reboot** and confirm **Reboot** in the confirmation dialog.

The Reboot action is documented by Streamlit as available from the workspace overflow menu. Reboot can interrupt users currently using the app and may take a few minutes while the app redeploys.

## Mandatory assistant handoff convention

At the end of every completed AI Council change that affects the hosted Streamlit app, include the direct administration link `https://share.streamlit.io/` with a clear label such as **Open Streamlit Cloud to Reboot AI Council**. The link must open the administration portal, not the deployed app endpoint. Repeat the concise owner procedure: choose workspace `Mamoussa1966`, locate AI Council, tap `⋮`, choose **Reboot**, and confirm.

Do not substitute the public `*.streamlit.app` URL when the requested action is Reboot from the workspace. The public app URL may be supplied separately only when the user also needs to open the application itself.

For Android-only APK changes, distinguish APK installation/update from Streamlit Cloud Reboot; do not imply that a Cloud Reboot updates an installed APK.

## Official Streamlit references

- Reboot your app: https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app/reboot-your-app
- Manage your app: https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app

These official instructions state that the workspace is at `share.streamlit.io`, that the app's overflow menu is beside its entry, and that the menu provides **Reboot** followed by a confirmation step.

## Project and safety boundaries

This is an operational handoff instruction only. Recording it does not perform a reboot or modify the Production application, GitHub permissions, Streamlit settings, secrets, billing, Cloudflare, Workers, APK, database, Auth/RLS, or user data. Strict $0 policy remains in force.
