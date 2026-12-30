package com.mamoussa.aicouncil;

import android.Manifest;
import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.graphics.Color;
import android.graphics.drawable.GradientDrawable;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.SystemClock;
import android.view.Gravity;
import android.view.MotionEvent;
import android.view.ViewConfiguration;
import android.view.View;
import android.view.Window;
import android.view.WindowManager;
import android.util.Log;
import android.webkit.CookieManager;
import android.webkit.PermissionRequest;
import android.webkit.SslErrorHandler;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Button;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.ProgressBar;
import android.widget.TextView;
import android.widget.Toast;
import android.webkit.DownloadListener;
import android.net.http.SslError;

import java.util.Locale;
import java.util.UUID;

public final class MainActivity extends Activity {
    // Streamlit's native origin avoids the React Router 404 caused by the proxied browser origin.
    // Android 6 / API 23 keeps the Worker UI route: the native Streamlit TLS chain is not trusted
    // by that legacy platform, while the Worker route is trusted and shows the tested fallback.
    // Update metadata and APK downloads remain on AndroidUpdateRelay for every API level.
    private static final String STREAMLIT_APP_URL =
            "https://free-chat-app-mgbqhrgxmuryjfk2dwxgkv.streamlit.app.streamlit.app";
    private static final String STREAMLIT_APP_HOST =
            "free-chat-app-mgbqhrgxmuryjfk2dwxgkv.streamlit.app.streamlit.app";
    private static final String API23_COMPAT_WORKER_APP_URL =
            "https://ai-council-streamlit-compat.electroplating-engineer.workers.dev";
    private static final String API23_COMPAT_WORKER_APP_HOST =
            "ai-council-streamlit-compat.electroplating-engineer.workers.dev";
    private static final String WEBVIEW_COMPAT_TAG = "AICouncilWebViewCompat";
    private static final String SUPABASE_AUTH_HOST =
            "wzhsilufajemyqtednie.supabase.co";
    private static final int FILE_CHOOSER_REQUEST = 4101;
    private static final int AUDIO_PERMISSION_REQUEST = 4102;
    private static final int UPDATE_NOTIFICATION_PERMISSION_REQUEST = 4103;
    private static final int CAMERA_PERMISSION_REQUEST = 4104;
    private static final String STATE_WEB_VIEW = "ai_council_web_view";
    private static final String STATE_PROCESS_INSTANCE = "ai_council_process_instance";
    private static final String PROCESS_INSTANCE_ID = UUID.randomUUID().toString();
    private static final long WEBVIEW_REFRESH_AFTER_BACKGROUND_MS = 15_000L;
    private static final int WEBVIEW_SAFE_REFRESH_MAX_CHECK_ATTEMPTS = 8;
    private static final long WEBVIEW_SAFE_REFRESH_CHECK_RETRY_MS = 350L;
    private static final String REFRESH_POSITION_PREFERENCES = "ai_council_refresh_button_position";
    private static final String REFRESH_POSITION_CUSTOM_KEY = "has_custom_position";
    private static final String REFRESH_POSITION_LEFT_KEY = "left_dp";
    private static final String REFRESH_POSITION_TOP_KEY = "top_dp";
    // Refresh only when there is no unsubmitted composer content, active media,
    // pending capture or active Council submission. The composer-level submission
    // marker is emitted before provider dispatch; the spinner marker is a second signal.
    // Keep this ES5-compatible for the API 23 compatibility route.
    private static final String SAFE_WEBVIEW_REFRESH_SCRIPT =
            "(function(){"
                    // Streamlit custom components such as st.audio_input may live in same-origin frames.
                    // Inspect every accessible document; cross-origin frames are skipped, never accessed by a bridge.
                    + "var docs=[document];"
                    + "try{for(var f=0;f<window.frames.length&&f<32;f++){"
                    + "try{var frameDoc=window.frames[f].document;if(frameDoc){docs.push(frameDoc);}}catch(frameError){}}"
                    + "}catch(frameListError){}"
                    + "var hasDraft=false,hasFiles=false,hasMedia=false,pendingCapture=false,pendingExecution=false;"
                    + "for(var d=0;d<docs.length;d++){var doc=docs[d];var view=doc.defaultView||window;"
                    + "if(doc.querySelector('#ai-council-submission-cycle[data-pending=true]')||doc.querySelector('#ai-council-request-execution-in-progress')){pendingExecution=true;break;}"
                    + "var composer=doc.querySelector('.st-key-council-composer-panel');"
                    + "var inComposer=!!composer;"
                    + "if(!inComposer){try{var frameElement=doc.defaultView&&doc.defaultView.frameElement;"
                    + "inComposer=!!(frameElement&&frameElement.closest('.st-key-council-composer-panel'));}catch(frameScopeError){}}"
                    + "if(inComposer){var scope=composer||doc;"
                    + "var fields=scope.querySelectorAll('textarea,input[type=text],input[type=search],"
                    + "input[type=email],input[type=password],input[type=number],input[type=url],input[type=tel],"
                    + "[contenteditable=true]');"
                    + "for(var i=0;i<fields.length;i++){var field=fields[i];"
                    + "var style=view.getComputedStyle?view.getComputedStyle(field):null;"
                    + "var visible=!!(field.offsetWidth||field.offsetHeight||(field.getClientRects&&field.getClientRects().length));"
                    + "if(!visible||(style&&(style.display==='none'||style.visibility==='hidden'))){continue;}"
                    + "var editable=field.isContentEditable||(!field.disabled&&!field.readOnly&&field.value!==undefined);"
                    + "if(!editable){continue;}"
                    + "var value=field.value!==undefined?field.value:(field.innerText||'');"
                    + "if(String(value||'').length>0){hasDraft=true;break;}}"
                    + "var fileInputs=scope.querySelectorAll('input[type=file]');"
                    + "for(var j=0;j<fileInputs.length;j++){if(fileInputs[j].files&&fileInputs[j].files.length>0){"
                    + "hasFiles=true;break;}}"
                    + "var buttons=scope.querySelectorAll('button');"
                    + "for(var k=0;k<buttons.length;k++){var button=buttons[k];"
                    + "var buttonStyle=view.getComputedStyle?view.getComputedStyle(button):null;"
                    + "var buttonVisible=!!(button.offsetWidth||button.offsetHeight||(button.getClientRects&&button.getClientRects().length));"
                    + "if(!buttonVisible||(buttonStyle&&(buttonStyle.display==='none'||buttonStyle.visibility==='hidden'))){continue;}"
                    + "var actionable=!button.disabled&&button.getAttribute('aria-disabled')!=='true';"
                    + "if(!actionable){continue;}"
                    + "var label=((button.innerText||button.textContent||'')+' '+"
                    + "(button.getAttribute('aria-label')||'')+' '+(button.getAttribute('title')||'')).toLowerCase();"
                    + "var nativeAudioAction=button.getAttribute('data-testid')==='stAudioInputActionButton';"
                    + "if(label.indexOf('إيقاف التسجيل')>=0||label.indexOf('stop recording')>=0||"
                    + "label.indexOf('حذف التسجيلات والتفريغات')>=0||label.indexOf('حذف التسجيل قبل الإرسال')>=0||"
                    + "label.indexOf('delete recording before sending')>=0||"
                    + "(nativeAudioAction&&(label.indexOf('play')>=0||label.indexOf('pause')>=0))){"
                    + "pendingCapture=true;break;}}}"
                    + "var media=doc.querySelectorAll('audio,video');"
                    + "for(var m=0;m<media.length;m++){"
                    + "if(media[m].srcObject||(!media[m].paused&&!media[m].ended)){"
                    + "hasMedia=true;break;}}"
                    + "if(hasDraft||hasFiles||hasMedia||pendingCapture||pendingExecution){break;}}"
                    + "return !(hasDraft||hasFiles||hasMedia||pendingCapture||pendingExecution);"
                    + "})()";
    // The marker is a public, non-sensitive frontend revision, not an account or runtime secret.
    // Both the previous and freshly loaded page are inspected read-only; no JS bridge is exposed.
    private static final String UI_REVISION_SCRIPT =
            "(function(){var docs=[document];"
                    + "for(var i=0;i<window.frames.length;i++){try{var d=window.frames[i].document;if(d)docs.push(d);}catch(e){}}"
                    + "for(var j=0;j<docs.length;j++){var n=docs[j].querySelector('#ai-council-main-room-ui-revision');"
                    + "if(n){return n.getAttribute('data-revision')||'';}}return '';})()";

    private static final String STREAMLIT_HOSTED_CHROME_POLICY_SCRIPT =
            "(function(){try{"
                    + "var docs=[document];"
                    + "try{for(var f=0;f<window.frames.length&&f<32;f++){"
                    + "try{var frameDoc=window.frames[f].document;if(frameDoc){docs.push(frameDoc);}}catch(frameError){}}"
                    + "}catch(frameListError){}"
                    + "var result={targets:0,hidden:0,visible:0,observers:0};"
                    + "var selector='[data-testid=stToolbarActions],[data-testid=stAppDeployButton],[data-testid=stStatusWidget]';"
                    + "var hide=function(el){if(!el||!el.style){return;}el.style.setProperty('display','none','important');"
                    + "el.style.setProperty('visibility','hidden','important');"
                    + "el.style.setProperty('pointer-events','none','important');};"
                    + "var isHostedLink=function(el){var host=(el.hostname||'').toLowerCase();"
                    + "var label=(el.textContent||el.innerText||'').replace(/\\s+/g,' ').toLowerCase();"
                    + "return host==='streamlit.io'||/(^|\\.)streamlit\\.io$/.test(host)||label.indexOf('hosted with streamlit')>=0;};"
                    + "var applyForDocument=function(doc){"
                    + "var nodes=doc.querySelectorAll(selector);"
                    + "for(var i=0;i<nodes.length;i++){result.targets++;hide(nodes[i]);}"
                    + "var candidates=doc.querySelectorAll('a[href],button,[role=button]');"
                    + "for(var j=0;j<candidates.length;j++){if(isHostedLink(candidates[j])){result.targets++;hide(candidates[j]);}}"
                    + "};"
                    + "for(var d=0;d<docs.length;d++){(function(doc){var win=doc.defaultView||window;"
                    + "var apply=function(){applyForDocument(doc);};apply();"
                    + "if(doc.documentElement&&win.MutationObserver&&!win.__aiCouncilHostedChromeObserver){"
                    + "var observer=new win.MutationObserver(function(){apply();});"
                    + "observer.observe(doc.documentElement,{childList:true,subtree:true,attributes:true,"
                    + "attributeFilter:['href','data-testid','aria-label','title']});"
                    + "win.__aiCouncilHostedChromeObserver=observer;}"
                    + "if(win.__aiCouncilHostedChromeObserver){result.observers++;}"
                    + "})(docs[d]);}"
                    + "for(var q=0;q<docs.length;q++){(function(doc){var win=doc.defaultView||window;"
                    + "var nodes=doc.querySelectorAll(selector);"
                    + "for(var n=0;n<nodes.length;n++){var style=win.getComputedStyle?win.getComputedStyle(nodes[n]):null;"
                    + "if(style&&(style.display==='none'||style.visibility==='hidden')){result.hidden++;}else{result.visible++;}}"
                    + "var candidates=doc.querySelectorAll('a[href],button,[role=button]');"
                    + "for(var a=0;a<candidates.length;a++){if(isHostedLink(candidates[a])){"
                    + "var linkStyle=win.getComputedStyle?win.getComputedStyle(candidates[a]):null;"
                    + "if(linkStyle&&(linkStyle.display==='none'||linkStyle.visibility==='hidden')){result.hidden++;}else{result.visible++;}}}"
                    + "})(docs[q]);}"
                    + "return 'status='+(result.visible===0&&result.observers>0?'PASS':'FAIL')"
                    + "+';targets='+result.targets+';hidden='+result.hidden+';visible='+result.visible+';observers='+result.observers;"
                    + "}catch(error){return 'status=FAIL;error='+String(error);}})()";

    private WebView webView;
    private AndroidUpdateManager updateManager;
    private ProgressBar progressBar;
    private LinearLayout errorPanel;
    private TextView errorDetails;
    private ValueCallback<Uri[]> fileChooserCallback;
    private PermissionRequest pendingAudioRequest;
    private PermissionRequest pendingCameraRequest;
    private boolean mainFrameLoadFailed = false;
    private boolean webViewModuleSupportCheckStarted = false;
    private boolean webViewModuleSupportBlocked = false;
    private String currentMainFrameUrl;
    private Button openBrowserButton;
    private long pausedAtElapsedRealtime = 0L;
    private boolean freshNetworkLoadInProgress = false;
    private Button refreshUiButton;
    private boolean userInitiatedUiRefresh = false;
    private String uiRevisionBeforeUserRefresh = "";
    private float refreshTouchDownRawX;
    private float refreshTouchDownRawY;
    private int refreshTouchStartLeftPx;
    private int refreshTouchStartTopPx;
    private boolean refreshButtonWasDragged;
    private boolean refreshButtonTouchActive;

    private boolean wasPackageUpdatedSinceLastLaunch() {
        try {
            android.content.pm.PackageInfo packageInfo =
                    getPackageManager().getPackageInfo(getPackageName(), 0);
            android.content.SharedPreferences preferences = getSharedPreferences(
                    "ai_council_webview_state", MODE_PRIVATE
            );
            long currentUpdateTime = packageInfo.lastUpdateTime;
            long previousUpdateTime = preferences.getLong("last_seen_package_update_time", 0L);
            int currentVersionCode = packageInfo.versionCode;
            int previousVersionCode = preferences.getInt("last_seen_package_version_code", -1);

            // On the first launch after this guard is introduced, lastUpdateTime > firstInstallTime
            // detects an app that was upgraded before the preference existed.
            boolean upgradedSinceInstall = previousUpdateTime == 0L
                    && currentUpdateTime > packageInfo.firstInstallTime;
            boolean updateTimestampChanged = previousUpdateTime > 0L
                    && previousUpdateTime != currentUpdateTime;
            boolean versionCodeIncreased = previousVersionCode > 0
                    && currentVersionCode > previousVersionCode;
            boolean packageUpdated = upgradedSinceInstall
                    || updateTimestampChanged
                    || versionCodeIncreased;

            preferences.edit()
                    .putLong("last_seen_package_update_time", currentUpdateTime)
                    .putInt("last_seen_package_version_code", currentVersionCode)
                    .apply();
            if (packageUpdated) {
                Log.i(WEBVIEW_COMPAT_TAG,
                        "WEBVIEW_PACKAGE_UPGRADE=DETECTED versionCode=" + currentVersionCode);
            }
            return packageUpdated;
        } catch (PackageManager.NameNotFoundException exception) {
            Log.w(WEBVIEW_COMPAT_TAG, "WEBVIEW_PACKAGE_UPGRADE=CHECK_UNAVAILABLE");
            return false;
        }
    }

    private void logWebViewProviderVersion() {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.O) {
            Log.i(WEBVIEW_COMPAT_TAG, "WEBVIEW_PROVIDER_VERSION=UNAVAILABLE_BELOW_API_26");
            return;
        }
        try {
            android.content.pm.PackageInfo provider = WebView.getCurrentWebViewPackage();
            if (provider == null) {
                Log.w(WEBVIEW_COMPAT_TAG, "WEBVIEW_PROVIDER_VERSION=NOT_AVAILABLE");
                return;
            }
            Log.i(WEBVIEW_COMPAT_TAG,
                    "WEBVIEW_PROVIDER_VERSION=" + String.valueOf(provider.versionName)
                            + "; PACKAGE=" + provider.packageName);
        } catch (RuntimeException exception) {
            Log.w(WEBVIEW_COMPAT_TAG,
                    "WEBVIEW_PROVIDER_VERSION=CHECK_FAILED type="
                            + exception.getClass().getSimpleName());
        }
    }

    private String getAppUrl() {
        return Build.VERSION.SDK_INT <= Build.VERSION_CODES.M
                ? API23_COMPAT_WORKER_APP_URL
                : STREAMLIT_APP_URL;
    }

    private String getAppHost() {
        return Build.VERSION.SDK_INT <= Build.VERSION_CODES.M
                ? API23_COMPAT_WORKER_APP_HOST
                : STREAMLIT_APP_HOST;
    }

    private void beginFreshWebViewLoad(String reason, boolean reloadCurrentPage) {
        if (webView == null) {
            return;
        }
        freshNetworkLoadInProgress = true;
        webView.getSettings().setCacheMode(WebSettings.LOAD_NO_CACHE);
        Log.i(WEBVIEW_COMPAT_TAG, "WEBVIEW_FRESH_NETWORK_LOAD=STARTED reason=" + reason);
        webView.stopLoading();
        if (reloadCurrentPage && webView.getUrl() != null) {
            webView.reload();
        } else {
            webView.loadUrl(getAppUrl());
        }
    }

    private void finishFreshWebViewLoad(String outcome) {
        if (!freshNetworkLoadInProgress) {
            return;
        }
        freshNetworkLoadInProgress = false;
        if (webView != null) {
            // Restore ordinary HTTP caching after this one fresh navigation. Cookies and
            // DOM storage are deliberately retained; neither is cleared by this refresh.
            webView.getSettings().setCacheMode(WebSettings.LOAD_DEFAULT);
        }
        Log.i(WEBVIEW_COMPAT_TAG, "WEBVIEW_FRESH_NETWORK_LOAD=" + outcome);
    }

    private void applyNativeStreamlitChromePolicy(WebView targetView, String checkedUrl) {
        if (targetView == null || checkedUrl == null || !checkedUrl.equals(currentMainFrameUrl)
                || isFinishing()) {
            return;
        }
        targetView.evaluateJavascript(STREAMLIT_HOSTED_CHROME_POLICY_SCRIPT, result -> {
            if (webView != targetView || !checkedUrl.equals(currentMainFrameUrl) || isFinishing()) {
                return;
            }
            boolean passed = result != null && result.contains("status=PASS");
            Log.i(WEBVIEW_COMPAT_TAG,
                    "STREAMLIT_HOSTED_CHROME_POLICY=" + (passed ? "PASS" : "FAIL")
                            + ";details=" + String.valueOf(result));
        });
    }

    private String parseJavascriptRevision(String result) {
        if (result == null) {
            return "";
        }
        String value = result.trim();
        // evaluateJavascript serializes the returned JavaScript string as JSON.
        if (value.length() >= 2 && value.startsWith("\"") && value.endsWith("\"")) {
            value = value.substring(1, value.length() - 1);
        }
        return value.matches("[A-Za-z0-9._-]{1,80}") ? value : "";
    }

    private String revisionFromDomAcceptance(String domResult) {
        if (domResult == null) {
            return "";
        }
        String marker = ";uiRevision=";
        int start = domResult.indexOf(marker);
        if (start < 0) {
            return "";
        }
        start += marker.length();
        int end = domResult.indexOf(';', start);
        String encoded = end >= 0 ? domResult.substring(start, end) : domResult.substring(start);
        String revision = Uri.decode(encoded);
        return revision.matches("[A-Za-z0-9._-]{1,80}") ? revision : "";
    }

    private void positionRefreshButton(FrameLayout root) {
        if (root == null || refreshUiButton == null || root.getWidth() <= 0 || root.getHeight() <= 0
                || refreshButtonTouchActive) {
            return;
        }
        float density = getResources().getDisplayMetrics().density;
        int viewportWidthDp = Math.round(root.getWidth() / density);
        // Keep the default location aligned with the lower edge of the hosted logo/version row.
        int brandHeightDp = viewportWidthDp > 768
                ? 347
                : Math.round(viewportWidthDp * 2f / 3f);
        int bottomGapDp = Math.max(12, Math.min(24, Math.round(viewportWidthDp * 0.025f)));
        int defaultLeftPx = dp(12);
        int defaultTopPx = dp(Math.max(8, brandHeightDp - bottomGapDp - 34));

        android.content.SharedPreferences preferences =
                getSharedPreferences(REFRESH_POSITION_PREFERENCES, MODE_PRIVATE);
        int leftPx = defaultLeftPx;
        int topPx = defaultTopPx;
        if (preferences.getBoolean(REFRESH_POSITION_CUSTOM_KEY, false)) {
            leftPx = Math.round(preferences.getFloat(REFRESH_POSITION_LEFT_KEY, 12f) * density);
            topPx = Math.round(preferences.getFloat(REFRESH_POSITION_TOP_KEY,
                    (float) (defaultTopPx / density)) * density);
        }
        applyRefreshButtonPosition(root, leftPx, topPx);
    }

    private void applyRefreshButtonPosition(FrameLayout root, int leftPx, int topPx) {
        if (root == null || refreshUiButton == null || root.getWidth() <= 0 || root.getHeight() <= 0) {
            return;
        }
        int buttonHeight = dp(36);
        int buttonWidth = refreshUiButton.getWidth() > 0
                ? refreshUiButton.getWidth()
                : refreshUiButton.getMeasuredWidth();
        if (buttonWidth <= 0) {
            refreshUiButton.measure(
                    View.MeasureSpec.makeMeasureSpec(root.getWidth(), View.MeasureSpec.AT_MOST),
                    View.MeasureSpec.makeMeasureSpec(buttonHeight, View.MeasureSpec.AT_MOST)
            );
            buttonWidth = refreshUiButton.getMeasuredWidth();
        }
        if (buttonWidth <= 0) {
            buttonWidth = dp(116);
        }
        int maxLeft = Math.max(0, root.getWidth() - buttonWidth);
        int maxTop = Math.max(0, root.getHeight() - buttonHeight);
        int boundedLeft = Math.max(0, Math.min(leftPx, maxLeft));
        int boundedTop = Math.max(0, Math.min(topPx, maxTop));

        FrameLayout.LayoutParams params =
                (FrameLayout.LayoutParams) refreshUiButton.getLayoutParams();
        if (params == null) {
            params = new FrameLayout.LayoutParams(
                    FrameLayout.LayoutParams.WRAP_CONTENT,
                    buttonHeight,
                    Gravity.TOP | Gravity.LEFT
            );
        }
        if (params.gravity == (Gravity.TOP | Gravity.LEFT)
                && params.height == buttonHeight
                && params.leftMargin == boundedLeft
                && params.topMargin == boundedTop
                && params.rightMargin == 0
                && params.bottomMargin == 0) {
            return;
        }
        params.width = FrameLayout.LayoutParams.WRAP_CONTENT;
        params.height = buttonHeight;
        params.gravity = Gravity.TOP | Gravity.LEFT;
        params.setMargins(boundedLeft, boundedTop, 0, 0);
        refreshUiButton.setLayoutParams(params);
    }

    private void moveRefreshButtonFromTouch(
            FrameLayout root, View view, float deltaX, float deltaY
    ) {
        int buttonWidth = view.getWidth();
        int buttonHeight = view.getHeight();
        int maxLeft = Math.max(0, root.getWidth() - buttonWidth);
        int maxTop = Math.max(0, root.getHeight() - buttonHeight);
        int nextLeft = Math.max(0, Math.min(
                refreshTouchStartLeftPx + Math.round(deltaX), maxLeft));
        int nextTop = Math.max(0, Math.min(
                refreshTouchStartTopPx + Math.round(deltaY), maxTop));
        applyRefreshButtonPosition(root, nextLeft, nextTop);
    }

    private void saveRefreshButtonPosition(FrameLayout root) {
        if (root == null || refreshUiButton == null) {
            return;
        }
        FrameLayout.LayoutParams params =
                (FrameLayout.LayoutParams) refreshUiButton.getLayoutParams();
        if (params == null) {
            return;
        }
        float density = getResources().getDisplayMetrics().density;
        boolean saved = getSharedPreferences(REFRESH_POSITION_PREFERENCES, MODE_PRIVATE)
                .edit()
                .putBoolean(REFRESH_POSITION_CUSTOM_KEY, true)
                .putFloat(REFRESH_POSITION_LEFT_KEY, params.leftMargin / density)
                .putFloat(REFRESH_POSITION_TOP_KEY, params.topMargin / density)
                .commit();
        Log.i(WEBVIEW_COMPAT_TAG,
                saved ? "WEBVIEW_REFRESH_BUTTON_POSITION=SAVED"
                        : "WEBVIEW_REFRESH_BUTTON_POSITION=SAVE_FAILED");
    }

    private void installRefreshButtonDragging(FrameLayout root) {
        if (refreshUiButton == null || root == null) {
            return;
        }
        final int touchSlop = ViewConfiguration.get(this).getScaledTouchSlop();
        refreshUiButton.setOnTouchListener((view, event) -> {
            switch (event.getActionMasked()) {
                case MotionEvent.ACTION_DOWN: {
                    FrameLayout.LayoutParams params =
                            (FrameLayout.LayoutParams) view.getLayoutParams();
                    refreshTouchDownRawX = event.getRawX();
                    refreshTouchDownRawY = event.getRawY();
                    refreshTouchStartLeftPx = params.leftMargin;
                    refreshTouchStartTopPx = params.topMargin;
                    refreshButtonWasDragged = false;
                    refreshButtonTouchActive = true;
                    root.requestDisallowInterceptTouchEvent(true);
                    view.setPressed(true);
                    Log.i(WEBVIEW_COMPAT_TAG,
                            "WEBVIEW_REFRESH_BUTTON_TOUCH=DOWN rawX=" + refreshTouchDownRawX
                                    + " rawY=" + refreshTouchDownRawY
                                    + " left=" + refreshTouchStartLeftPx
                                    + " top=" + refreshTouchStartTopPx);
                    return true;
                }
                case MotionEvent.ACTION_MOVE: {
                    float deltaX = event.getRawX() - refreshTouchDownRawX;
                    float deltaY = event.getRawY() - refreshTouchDownRawY;
                    if (!refreshButtonWasDragged) {
                        if (Math.hypot(deltaX, deltaY) <= touchSlop) {
                            return true;
                        }
                        refreshButtonWasDragged = true;
                        view.setPressed(false);
                        Log.i(WEBVIEW_COMPAT_TAG,
                                "WEBVIEW_REFRESH_BUTTON_TOUCH=DRAG_STARTED dx=" + deltaX
                                        + " dy=" + deltaY + " touchSlop=" + touchSlop);
                    }
                    moveRefreshButtonFromTouch(root, view, deltaX, deltaY);
                    return true;
                }
                case MotionEvent.ACTION_UP: {
                    view.setPressed(false);
                    if (refreshButtonWasDragged) {
                        // Apply the final pointer coordinates as MOVE delivery can be coalesced.
                        float finalDeltaX = event.getRawX() - refreshTouchDownRawX;
                        float finalDeltaY = event.getRawY() - refreshTouchDownRawY;
                        moveRefreshButtonFromTouch(root, view, finalDeltaX, finalDeltaY);
                        saveRefreshButtonPosition(root);
                        Log.i(WEBVIEW_COMPAT_TAG,
                                "WEBVIEW_REFRESH_BUTTON_TOUCH=DRAG_FINISHED finalDx=" + finalDeltaX
                                        + " finalDy=" + finalDeltaY);
                    } else {
                        Log.i(WEBVIEW_COMPAT_TAG, "WEBVIEW_REFRESH_BUTTON_TOUCH=TAP");
                        view.performClick();
                    }
                    refreshButtonTouchActive = false;
                    root.requestDisallowInterceptTouchEvent(false);
                    refreshButtonWasDragged = false;
                    return true;
                }
                case MotionEvent.ACTION_CANCEL: {
                    view.setPressed(false);
                    if (refreshButtonWasDragged) {
                        moveRefreshButtonFromTouch(
                                root, view,
                                event.getRawX() - refreshTouchDownRawX,
                                event.getRawY() - refreshTouchDownRawY
                        );
                        saveRefreshButtonPosition(root);
                    }
                    Log.w(WEBVIEW_COMPAT_TAG, "WEBVIEW_REFRESH_BUTTON_TOUCH=CANCEL");
                    refreshButtonTouchActive = false;
                    root.requestDisallowInterceptTouchEvent(false);
                    refreshButtonWasDragged = false;
                    return true;
                }
                default:
                    return true;
            }
        });
    }

    private void restoreRefreshButton() {
        if (refreshUiButton != null) {
            refreshUiButton.setEnabled(true);
            refreshUiButton.setText(R.string.web_ui_refresh_button);
        }
    }

    private void finishUserInitiatedUiRefresh(boolean rendered, String domResult) {
        if (!userInitiatedUiRefresh) {
            return;
        }
        userInitiatedUiRefresh = false;
        String currentRevision = revisionFromDomAcceptance(domResult);
        if (!rendered) {
            Log.w(WEBVIEW_COMPAT_TAG, "WEBVIEW_USER_REFRESH=NOT_VERIFIED");
            Toast.makeText(this, R.string.web_ui_refresh_failed, Toast.LENGTH_LONG).show();
        } else if (currentRevision.isEmpty()) {
            // A completed page reload is intentionally quiet. Preserve the diagnostic
            // state without displaying a stale/unverified completion toast to the user.
            Log.i(WEBVIEW_COMPAT_TAG, "WEBVIEW_USER_REFRESH=LOADED_UNVERIFIED");
        } else if (!uiRevisionBeforeUserRefresh.isEmpty()
                && !uiRevisionBeforeUserRefresh.equals(currentRevision)) {
            Log.i(WEBVIEW_COMPAT_TAG,
                    "WEBVIEW_USER_REFRESH=UPDATED previous=" + uiRevisionBeforeUserRefresh
                            + " current=" + currentRevision);
        } else if (!uiRevisionBeforeUserRefresh.isEmpty()) {
            Log.i(WEBVIEW_COMPAT_TAG,
                    "WEBVIEW_USER_REFRESH=ALREADY_CURRENT revision=" + currentRevision);
        } else {
            Log.i(WEBVIEW_COMPAT_TAG,
                    "WEBVIEW_USER_REFRESH=LOADED_CURRENT_REVISION_VERIFIED revision=" + currentRevision
                            + " previous_revision=NOT_AVAILABLE");
        }
        uiRevisionBeforeUserRefresh = "";
        restoreRefreshButton();
    }

    private void onUserRefreshClicked() {
        if (userInitiatedUiRefresh) {
            return;
        }
        if (webView == null || refreshUiButton == null
                || fileChooserCallback != null || pendingAudioRequest != null || pendingCameraRequest != null) {
            Toast.makeText(this, R.string.web_ui_refresh_not_ready, Toast.LENGTH_LONG).show();
            return;
        }
        String activeUrl = webView.getUrl();
        Uri activeUri = activeUrl == null ? null : Uri.parse(activeUrl);
        if (activeUri == null || !getAppHost().equalsIgnoreCase(activeUri.getHost())) {
            Toast.makeText(this, R.string.web_ui_refresh_not_ready, Toast.LENGTH_LONG).show();
            return;
        }

        WebView targetView = webView;
        refreshUiButton.setEnabled(false);
        refreshUiButton.setText(R.string.web_ui_refresh_checking);
        Log.i(WEBVIEW_COMPAT_TAG, "WEBVIEW_USER_REFRESH=CHECKING_SAFE_TO_RELOAD");
        targetView.evaluateJavascript(SAFE_WEBVIEW_REFRESH_SCRIPT, safetyResult -> {
            if (webView != targetView || isFinishing()) {
                restoreRefreshButton();
                return;
            }
            if (!"true".equals(safetyResult)) {
                Log.i(WEBVIEW_COMPAT_TAG,
                        "WEBVIEW_USER_REFRESH=BLOCKED reason=unsent_user_content_or_active_media_or_request_in_progress");
                Toast.makeText(this, R.string.web_ui_refresh_blocked, Toast.LENGTH_LONG).show();
                restoreRefreshButton();
                return;
            }
            String currentUrl = targetView.getUrl();
            Uri currentUri = currentUrl == null ? null : Uri.parse(currentUrl);
            if (currentUri == null || !getAppHost().equalsIgnoreCase(currentUri.getHost())
                    || fileChooserCallback != null || pendingAudioRequest != null || pendingCameraRequest != null) {
                Toast.makeText(this, R.string.web_ui_refresh_not_ready, Toast.LENGTH_LONG).show();
                restoreRefreshButton();
                return;
            }
            targetView.evaluateJavascript(UI_REVISION_SCRIPT, revisionResult -> {
                if (webView != targetView || isFinishing()) {
                    restoreRefreshButton();
                    return;
                }
                String previousRevision = parseJavascriptRevision(revisionResult);
                // Re-check immediately before navigation: protect text/files/media that may
                // have changed while the previous revision marker was being read.
                targetView.evaluateJavascript(SAFE_WEBVIEW_REFRESH_SCRIPT, finalSafetyResult -> {
                    if (webView != targetView || isFinishing()) {
                        restoreRefreshButton();
                        return;
                    }
                    if (!"true".equals(finalSafetyResult)
                            || fileChooserCallback != null || pendingAudioRequest != null || pendingCameraRequest != null) {
                        Log.i(WEBVIEW_COMPAT_TAG,
                                "WEBVIEW_USER_REFRESH=BLOCKED reason=state_changed_before_navigation");
                        Toast.makeText(this, R.string.web_ui_refresh_blocked, Toast.LENGTH_LONG).show();
                        restoreRefreshButton();
                        return;
                    }
                    String latestUrl = targetView.getUrl();
                    Uri latestUri = latestUrl == null ? null : Uri.parse(latestUrl);
                    if (latestUri == null || !getAppHost().equalsIgnoreCase(latestUri.getHost())) {
                        Toast.makeText(this, R.string.web_ui_refresh_not_ready, Toast.LENGTH_LONG).show();
                        restoreRefreshButton();
                        return;
                    }
                    uiRevisionBeforeUserRefresh = previousRevision;
                    userInitiatedUiRefresh = true;
                    Log.i(WEBVIEW_COMPAT_TAG,
                            "WEBVIEW_USER_REFRESH=STARTED previous="
                                    + (uiRevisionBeforeUserRefresh.isEmpty()
                                    ? "NOT_AVAILABLE" : uiRevisionBeforeUserRefresh));
                    beginFreshWebViewLoad("user_requested_update", true);
                });
            });
        });
    }

    private void maybeRefreshWebViewAfterForeground(long backgroundDurationMs) {
        if (backgroundDurationMs < WEBVIEW_REFRESH_AFTER_BACKGROUND_MS) {
            return;
        }
        if (webView == null || fileChooserCallback != null || pendingAudioRequest != null || pendingCameraRequest != null) {
            Log.i(WEBVIEW_COMPAT_TAG,
                    "WEBVIEW_FOREGROUND_REFRESH=SKIPPED reason=activity_operation_pending");
            return;
        }
        String currentUrl = webView.getUrl();
        Uri currentUri = currentUrl == null ? null : Uri.parse(currentUrl);
        if (currentUri == null || !getAppHost().equalsIgnoreCase(currentUri.getHost())) {
            Log.i(WEBVIEW_COMPAT_TAG,
                    "WEBVIEW_FOREGROUND_REFRESH=SKIPPED reason=not_on_app_origin");
            return;
        }

        Log.i(WEBVIEW_COMPAT_TAG, "WEBVIEW_FOREGROUND_REFRESH=CHECKING_SAFE_TO_RELOAD");
        evaluateWebViewRefreshSafety(getAppHost(), 0);
    }

    private void evaluateWebViewRefreshSafety(String expectedHost, int attempt) {
        WebView targetView = webView;
        if (targetView == null || isFinishing() || pausedAtElapsedRealtime > 0L) {
            return;
        }
        targetView.evaluateJavascript(SAFE_WEBVIEW_REFRESH_SCRIPT, result -> {
            if (webView != targetView || isFinishing() || pausedAtElapsedRealtime > 0L) {
                return;
            }
            String activeUrl = targetView.getUrl();
            Uri activeUri = activeUrl == null ? null : Uri.parse(activeUrl);
            if (activeUri == null || !expectedHost.equalsIgnoreCase(activeUri.getHost())) {
                Log.i(WEBVIEW_COMPAT_TAG,
                        "WEBVIEW_FOREGROUND_REFRESH=SKIPPED reason=not_on_app_origin_after_check");
                return;
            }
            if (result == null || "null".equals(result) || "undefined".equals(result)) {
                if (attempt < WEBVIEW_SAFE_REFRESH_MAX_CHECK_ATTEMPTS) {
                    Log.i(WEBVIEW_COMPAT_TAG,
                            "WEBVIEW_FOREGROUND_REFRESH=CHECK_RETRY attempt=" + (attempt + 1));
                    targetView.postDelayed(
                            () -> evaluateWebViewRefreshSafety(expectedHost, attempt + 1),
                            WEBVIEW_SAFE_REFRESH_CHECK_RETRY_MS
                    );
                } else {
                    Log.i(WEBVIEW_COMPAT_TAG,
                            "WEBVIEW_FOREGROUND_REFRESH=SKIPPED reason=webview_script_not_ready");
                }
                return;
            }
            if (!"true".equals(result)) {
                Log.i(WEBVIEW_COMPAT_TAG,
                        "WEBVIEW_FOREGROUND_REFRESH=SKIPPED reason=unsent_user_content_or_active_media_or_request_in_progress");
                return;
            }
            Log.i(WEBVIEW_COMPAT_TAG, "WEBVIEW_FOREGROUND_REFRESH=STARTED");
            beginFreshWebViewLoad("foreground_resume", true);
        });
    }

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        Log.i(WEBVIEW_COMPAT_TAG,
                "MAIN_ACTIVITY_ON_CREATE sdk=" + Build.VERSION.SDK_INT
                        + " host=" + getAppHost());
        logWebViewProviderVersion();

        Window window = getWindow();
        window.setStatusBarColor(Color.rgb(20, 36, 59));
        window.setNavigationBarColor(Color.rgb(20, 36, 59));
        window.setSoftInputMode(WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE);

        FrameLayout root = new FrameLayout(this);
        root.setBackgroundColor(Color.WHITE);

        webView = new WebView(this);
        webView.setBackgroundColor(Color.WHITE);
        configureWebView();

        errorPanel = new LinearLayout(this);
        errorPanel.setOrientation(LinearLayout.VERTICAL);
        errorPanel.setGravity(Gravity.CENTER);
        errorPanel.setPadding(dp(28), dp(24), dp(28), dp(24));
        errorPanel.setBackgroundColor(Color.WHITE);
        errorPanel.setVisibility(View.GONE);

        TextView errorTitle = new TextView(this);
        errorTitle.setText(R.string.web_load_error_title);
        errorTitle.setTextSize(20);
        errorTitle.setTextColor(Color.rgb(20, 36, 59));
        errorTitle.setGravity(Gravity.CENTER);
        errorPanel.addView(
                errorTitle,
                new LinearLayout.LayoutParams(
                        LinearLayout.LayoutParams.MATCH_PARENT,
                        LinearLayout.LayoutParams.WRAP_CONTENT
                )
        );

        errorDetails = new TextView(this);
        errorDetails.setTextSize(15);
        errorDetails.setTextColor(Color.rgb(75, 85, 99));
        errorDetails.setGravity(Gravity.CENTER);
        errorDetails.setPadding(0, dp(12), 0, dp(20));
        errorPanel.addView(
                errorDetails,
                new LinearLayout.LayoutParams(
                        LinearLayout.LayoutParams.MATCH_PARENT,
                        LinearLayout.LayoutParams.WRAP_CONTENT
                )
        );

        Button retryButton = new Button(this);
        retryButton.setText(R.string.web_load_retry);
        retryButton.setOnClickListener(view -> retryLoad());
        errorPanel.addView(
                retryButton,
                new LinearLayout.LayoutParams(
                        LinearLayout.LayoutParams.WRAP_CONTENT,
                        LinearLayout.LayoutParams.WRAP_CONTENT
                )
        );

        openBrowserButton = new Button(this);
        openBrowserButton.setText(R.string.web_load_open_browser);
        openBrowserButton.setVisibility(View.GONE);
        openBrowserButton.setOnClickListener(view -> openAppInBrowser());
        errorPanel.addView(
                openBrowserButton,
                new LinearLayout.LayoutParams(
                        LinearLayout.LayoutParams.WRAP_CONTENT,
                        LinearLayout.LayoutParams.WRAP_CONTENT
                )
        );

        progressBar = new ProgressBar(this, null, android.R.attr.progressBarStyleHorizontal);
        progressBar.setMax(100);
        progressBar.setProgress(0);
        progressBar.setVisibility(View.VISIBLE);

        root.addView(
                webView,
                new FrameLayout.LayoutParams(
                        FrameLayout.LayoutParams.MATCH_PARENT,
                        FrameLayout.LayoutParams.MATCH_PARENT
                )
        );
        root.addView(
                errorPanel,
                new FrameLayout.LayoutParams(
                        FrameLayout.LayoutParams.MATCH_PARENT,
                        FrameLayout.LayoutParams.MATCH_PARENT
                )
        );
        FrameLayout.LayoutParams progressParams = new FrameLayout.LayoutParams(
                FrameLayout.LayoutParams.MATCH_PARENT,
                dp(3),
                Gravity.TOP
        );
        root.addView(progressBar, progressParams);

        // Small native refresh card: far left, aligned with the hosted version badge
        // at the lower edge of the fixed logo. APK installation remains a separate flow.
        refreshUiButton = new Button(this);
        refreshUiButton.setText(R.string.web_ui_refresh_button);
        refreshUiButton.setTextSize(10);
        refreshUiButton.setAllCaps(false);
        refreshUiButton.setMinWidth(0);
        refreshUiButton.setMinimumWidth(0);
        refreshUiButton.setMinimumHeight(dp(36));
        refreshUiButton.setPadding(dp(12), 0, dp(12), 0);
        refreshUiButton.setTextColor(Color.WHITE);
        GradientDrawable refreshBackground = new GradientDrawable();
        refreshBackground.setColor(0xF214243B);
        refreshBackground.setCornerRadius(dp(999));
        refreshBackground.setStroke(dp(1), 0xCCFFFFFF);
        refreshUiButton.setBackground(refreshBackground);
        refreshUiButton.setElevation(dp(4));
        refreshUiButton.setContentDescription(getString(R.string.web_ui_refresh_button));
        refreshUiButton.setEnabled(false);
        refreshUiButton.setOnClickListener(view -> onUserRefreshClicked());
        FrameLayout.LayoutParams refreshParams = new FrameLayout.LayoutParams(
                FrameLayout.LayoutParams.WRAP_CONTENT,
                dp(36),
                Gravity.TOP | Gravity.LEFT
        );
        refreshParams.setMargins(dp(12), dp(4), 0, 0);
        root.addView(refreshUiButton, refreshParams);
        installRefreshButtonDragging(root);
        setContentView(root);
        root.addOnLayoutChangeListener((view, left, top, right, bottom, oldLeft, oldTop, oldRight, oldBottom) ->
                positionRefreshButton(root));
        root.post(() -> positionRefreshButton(root));

        updateManager = new AndroidUpdateManager(this, root);
        UpdateCheckWorker.schedule(this);
        android.content.SharedPreferences updatePreferences = getSharedPreferences(
                "ai_council_update_check", MODE_PRIVATE
        );
        if (Build.VERSION.SDK_INT >= 33
                && checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS)
                != PackageManager.PERMISSION_GRANTED
                && !updatePreferences.getBoolean("notification_permission_asked", false)) {
            updatePreferences.edit().putBoolean("notification_permission_asked", true).apply();
            requestPermissions(
                    new String[]{Manifest.permission.POST_NOTIFICATIONS},
                    UPDATE_NOTIFICATION_PERMISSION_REQUEST
            );
        }

        boolean packageUpdated = wasPackageUpdatedSinceLastLaunch();
        boolean sameProcessInstance = savedInstanceState != null
                && PROCESS_INSTANCE_ID.equals(
                        savedInstanceState.getString(STATE_PROCESS_INSTANCE)
                );
        if (sameProcessInstance) {
            Bundle webState = savedInstanceState.getBundle(STATE_WEB_VIEW);
            if (webState != null && webView.restoreState(webState) != null) {
                Log.i(WEBVIEW_COMPAT_TAG, "WEBVIEW_STATE_RESTORED=same_process_configuration_change");
                if (packageUpdated) {
                    // A package upgrade can leave a same-process Activity snapshot alive.
                    // Refresh only after the normal no-draft/no-active-media safety check.
                    Log.i(WEBVIEW_COMPAT_TAG, "WEBVIEW_PACKAGE_UPGRADE_REFRESH=REQUESTED");
                    evaluateWebViewRefreshSafety(getAppHost(), 0);
                }
                return;
            }
        } else if (savedInstanceState != null) {
            // Android can restore Activity state after killing the app process. Never restore
            // the old WebView document across a process restart; fetch the current hosted UI.
            Log.i(WEBVIEW_COMPAT_TAG, "WEBVIEW_STATE_RESTORE_SKIPPED=process_recreated");
        }
        beginFreshWebViewLoad("activity_create", false);
    }

    private void configureWebView() {
        // Never expose the hosted app or its WebView storage through remote DevTools.
        WebView.setWebContentsDebuggingEnabled(false);
        WebSettings settings = webView.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setDatabaseEnabled(false);
        settings.setAllowFileAccess(false);
        settings.setAllowContentAccess(true);
        settings.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        settings.setJavaScriptCanOpenWindowsAutomatically(false);
        settings.setSupportMultipleWindows(false);
        settings.setMediaPlaybackRequiresUserGesture(true);
        settings.setBuiltInZoomControls(false);
        settings.setDisplayZoomControls(false);
        settings.setSupportZoom(false);
        settings.setUseWideViewPort(true);
        settings.setLoadWithOverviewMode(true);
        // Preserve Android WebView's default User-Agent for the whole Turnstile session.
        settings.setUserAgentString(settings.getUserAgentString());

        CookieManager cookieManager = CookieManager.getInstance();
        cookieManager.setAcceptCookie(true);
        // Cloudflare Turnstile in the hosted AI Council page uses a cross-origin challenge frame.
        cookieManager.setAcceptThirdPartyCookies(webView, true);

        webView.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(
                    WebView view,
                    WebResourceRequest request
            ) {
                return handleNavigation(request.getUrl());
            }

            @Override
            public boolean shouldOverrideUrlLoading(WebView view, String url) {
                return handleNavigation(Uri.parse(url));
            }

            @Override
            public void onPageStarted(WebView view, String url, android.graphics.Bitmap favicon) {
                String pageHost = Uri.parse(url).getHost();
                Log.i(WEBVIEW_COMPAT_TAG,
                        "WEBVIEW_MAIN_FRAME_STARTED host=" + (pageHost == null ? "none" : pageHost));
                currentMainFrameUrl = url;
                mainFrameLoadFailed = false;
                // Every main-frame navigation can pass through another redirect/challenge page.
                // Re-arm the module probe so a later onPageStarted cannot hide the only warning.
                webViewModuleSupportCheckStarted = false;
                webViewModuleSupportBlocked = false;
                errorPanel.setVisibility(View.GONE);
                progressBar.setProgress(0);
                progressBar.setVisibility(View.VISIBLE);
            }

            @Override
            public void onPageFinished(WebView view, String url) {
                String pageHost = Uri.parse(url).getHost();
                Log.i(WEBVIEW_COMPAT_TAG,
                        "WEBVIEW_MAIN_FRAME_FINISHED host=" + (pageHost == null ? "none" : pageHost));
                if (getAppHost().equalsIgnoreCase(pageHost) && url.equals(currentMainFrameUrl)) {
                    // Apply inside the top-level WebView document. This also reaches Community
                    // Cloud chrome outside Streamlit's own app root, which an embedded component
                    // cannot reliably access across the hosting frame boundary.
                    applyNativeStreamlitChromePolicy(view, url);
                }
                progressBar.setProgress(100);
                progressBar.setVisibility(View.GONE);
                if (getAppHost().equals(Uri.parse(url).getHost())
                        && url.equals(currentMainFrameUrl)
                        && !webViewModuleSupportCheckStarted) {
                    webViewModuleSupportCheckStarted = true;
                    final String checkedUrl = url;
                    view.evaluateJavascript(
                            "(function(){try{return ('noModule' in document.createElement('script'))"
                                    + "&&new Function('return ({})?.value ?? true;')()===true;"
                                    + "}catch(e){return false;}})()",
                            result -> {
                                // A redirect may have started while evaluateJavascript was pending.
                                // Never let an obsolete page hide or replace the current page's warning.
                                if (!checkedUrl.equals(currentMainFrameUrl)) {
                                    return;
                                }
                                boolean modulesSupported = "true".equals(result);
                                webViewModuleSupportBlocked = !modulesSupported;
                                progressBar.setVisibility(View.GONE);
                                if (modulesSupported) {
                                    Log.i(
                                            WEBVIEW_COMPAT_TAG,
                                            "MODULE_SUPPORT=SUPPORTED; COMPATIBILITY_PANEL=HIDDEN; MODERN_JS_FEATURES=SUPPORTED"
                                    );
                                    if (!mainFrameLoadFailed) {
                                        errorPanel.setVisibility(View.GONE);
                                    }
                                } else {
                                    errorDetails.setText(R.string.web_load_error_webview_too_old);
                                    openBrowserButton.setVisibility(View.VISIBLE);
                                    errorPanel.setVisibility(View.VISIBLE);
                                    logCompatibilityPanelVisibility(checkedUrl);
                                    finishUserInitiatedUiRefresh(false, "");
                                }

                                if (!modulesSupported) {
                                    Log.i(WEBVIEW_COMPAT_TAG,
                                            "STREAMLIT_DOM_ACCEPTANCE=SKIPPED reason=unsupported_webview");
                                    return;
                                }

                                // Streamlit mounts its .stApp root asynchronously after the
                                // HTML onPageFinished callback. Poll only fixed DOM booleans and
                                // stop immediately if this URL is no longer the active main frame.
                                probeStreamlitDom(view, checkedUrl, 0);
                            }
                    );
                }
                if (!mainFrameLoadFailed && !webViewModuleSupportBlocked) {
                    errorPanel.setVisibility(View.GONE);
                }
            }

            @Override
            public void onReceivedError(
                    WebView view,
                    WebResourceRequest request,
                    WebResourceError error
            ) {
                super.onReceivedError(view, request, error);
                if (request.isForMainFrame()) {
                    mainFrameLoadFailed = true;
                    showLoadError(
                            getString(R.string.web_load_error_network)
                                    + " ("
                                    + error.getErrorCode()
                                    + ")"
                    );
                }
            }

            @Override
            public void onReceivedHttpError(
                    WebView view,
                    WebResourceRequest request,
                    android.webkit.WebResourceResponse response
            ) {
                super.onReceivedHttpError(view, request, response);
                if (request.isForMainFrame() && response.getStatusCode() >= 400) {
                    mainFrameLoadFailed = true;
                    showLoadError(
                            getString(R.string.web_load_error_http)
                                    + " ("
                                    + response.getStatusCode()
                                    + ")"
                    );
                }
            }

            @Override
            public void onReceivedSslError(
                    WebView view,
                    SslErrorHandler handler,
                    SslError error
            ) {
                String failingUrl = error == null ? null : error.getUrl();
                boolean mainFrameSslError = failingUrl != null
                        && (failingUrl.equals(currentMainFrameUrl)
                        || failingUrl.equals(view.getUrl()));
                handler.cancel();
                if (!mainFrameSslError) {
                    // Reject untrusted subresources without covering a successfully loaded app
                    // with the full-screen main-frame network error panel.
                    return;
                }
                mainFrameLoadFailed = true;
                showLoadError(getString(R.string.ssl_error_message));
            }
        });

        webView.setWebChromeClient(new WebChromeClient() {
            @Override
            public void onProgressChanged(WebView view, int newProgress) {
                progressBar.setProgress(newProgress);
                progressBar.setVisibility(newProgress >= 100 ? View.GONE : View.VISIBLE);
            }

            @Override
            public boolean onShowFileChooser(
                    WebView view,
                    ValueCallback<Uri[]> callback,
                    FileChooserParams params
            ) {
                if (fileChooserCallback != null) {
                    fileChooserCallback.onReceiveValue(null);
                }
                fileChooserCallback = callback;
                try {
                    Intent chooserIntent = params.createIntent();
                    startActivityForResult(chooserIntent, FILE_CHOOSER_REQUEST);
                    return true;
                } catch (ActivityNotFoundException exception) {
                    fileChooserCallback = null;
                    Toast.makeText(
                            MainActivity.this,
                            R.string.file_picker_unavailable,
                            Toast.LENGTH_LONG
                    ).show();
                    return false;
                }
            }

            @Override
            public void onPermissionRequest(final PermissionRequest request) {
                runOnUiThread(() -> handleWebPermissionRequest(request));
            }

            @Override
            public void onPermissionRequestCanceled(PermissionRequest request) {
                if (pendingAudioRequest == request) {
                    pendingAudioRequest = null;
                }
                if (pendingCameraRequest == request) {
                    pendingCameraRequest = null;
                }
            }
        });

        DownloadListener downloadListener = (url, userAgent, contentDisposition, mimeType, length) -> {
            try {
                startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(url)));
            } catch (ActivityNotFoundException exception) {
                Toast.makeText(
                        MainActivity.this,
                        R.string.download_unavailable,
                        Toast.LENGTH_LONG
                ).show();
            }
        };
        webView.setDownloadListener(downloadListener);
    }

    private void showLoadError(String message) {
        finishFreshWebViewLoad("FAILED");
        progressBar.setVisibility(View.GONE);
        if (openBrowserButton != null) {
            openBrowserButton.setVisibility(View.GONE);
        }
        errorDetails.setText(message);
        errorPanel.setVisibility(View.VISIBLE);
        finishUserInitiatedUiRefresh(false, "");
        restoreRefreshButton();
    }

    private void openAppInBrowser() {
        try {
            Intent browserIntent = new Intent(Intent.ACTION_VIEW, Uri.parse(getAppUrl()));
            browserIntent.addCategory(Intent.CATEGORY_BROWSABLE);
            startActivity(browserIntent);
        } catch (ActivityNotFoundException exception) {
            Toast.makeText(
                    this,
                    R.string.external_link_unavailable,
                    Toast.LENGTH_LONG
            ).show();
        }
    }

    private void retryLoad() {
        mainFrameLoadFailed = false;
        webViewModuleSupportCheckStarted = false;
        webViewModuleSupportBlocked = false;
        if (openBrowserButton != null) {
            openBrowserButton.setVisibility(View.GONE);
        }
        errorPanel.setVisibility(View.GONE);
        progressBar.setProgress(0);
        progressBar.setVisibility(View.VISIBLE);
        beginFreshWebViewLoad("retry", false);
    }

    private void probeStreamlitDom(WebView targetView, String checkedUrl, int attempt) {
        if (targetView == null || !checkedUrl.equals(currentMainFrameUrl)) {
            return;
        }
        targetView.evaluateJavascript(
                "(function(){"
                        + "var docs=[document];"
                        + "for(var i=0;i<window.frames.length;i++){try{var frameDoc=window.frames[i].document;if(frameDoc)docs.push(frameDoc);}catch(e){}}"
                        + "var root=false,main=false,mainContent=false,appTitle=false,notFound=false;"
                        + "for(var j=0;j<docs.length;j++){var d=docs[j];"
                        + "root=root||!!d.querySelector('.stAppViewContainer,.stApp');"
                        + "main=main||!!d.querySelector('.stMain');"
                        + "var c=d.querySelector('.stMainBlockContainer');"
                        + "mainContent=mainContent||!!c&&c.innerText.trim().length>0;"
                        + "appTitle=appTitle||((d.title||'').indexOf('AI Council')>=0);"
                        + "var pageText=d.body?d.body.innerText:'';"
                        + "notFound=notFound||pageText.indexOf('Unexpected Application Error')>=0||pageText.indexOf('404 Not Found')>=0;}"
                        + "var frames=document.getElementsByTagName('iframe');var hosts=[];"
                        + "for(var k=0;k<frames.length&&k<8;k++){try{var a=document.createElement('a');a.href=frames[k].src;hosts.push(a.host||'unknown');}catch(e){hosts.push('unknown');}}"
                        + "var docTitle=encodeURIComponent(document.title||'');"
                        + "var uiRevision='';"
                        + "for(var r=0;r<docs.length;r++){var marker=docs[r].querySelector('#ai-council-main-room-ui-revision');"
                        + "if(marker){uiRevision=marker.getAttribute('data-revision')||'';if(uiRevision)break;}}"
                        + "return 'streamlitRoot='+(root?'true':'false')+';streamlitMain='+(main?'true':'false')"
                        + "+';mainContent='+(mainContent?'true':'false')+';appTitle='+(appTitle?'true':'false')"
                        + "+';notFound='+(notFound?'true':'false')+';frameCount='+frames.length+';frameHosts='+hosts.join(',')+';docTitle='+docTitle+';uiRevision='+encodeURIComponent(uiRevision)+';accessibleDocuments='+docs.length+';readyState='+document.readyState;"
                        + "})()",
                domResult -> {
                    if (!checkedUrl.equals(currentMainFrameUrl)) {
                        return;
                    }
                    boolean rendered = domResult != null
                            && domResult.contains("streamlitRoot=true")
                            && domResult.contains("streamlitMain=true")
                            && domResult.contains("mainContent=true")
                            && domResult.contains("appTitle=true")
                            && domResult.contains("notFound=false");
                    boolean errorPage = domResult != null && domResult.contains("notFound=true");
                    if (rendered || errorPage || attempt >= 420) {
                        if (rendered) {
                            // Reapply after Streamlit's asynchronous React mount and verify that
                            // no hosted chrome target remains visible in the rendered document.
                            applyNativeStreamlitChromePolicy(targetView, checkedUrl);
                        }
                        String outcome = rendered ? "COMPLETE" : (errorPage ? "FAILED" : "TIMEOUT");
                        finishFreshWebViewLoad(outcome);
                        finishUserInitiatedUiRefresh(rendered, domResult);
                        if (rendered && refreshUiButton != null) {
                            refreshUiButton.setEnabled(true);
                            refreshUiButton.setText(R.string.web_ui_refresh_button);
                        }
                        Log.i(
                                WEBVIEW_COMPAT_TAG,
                                "STREAMLIT_DOM_ACCEPTANCE=" + domResult + ";attempt=" + attempt
                        );
                        return;
                    }
                    targetView.postDelayed(
                            () -> probeStreamlitDom(targetView, checkedUrl, attempt + 1),
                            1000L
                    );
                }
        );
    }

    private void logCompatibilityPanelVisibility(String checkedUrl) {
        // API 23's AOSP image does not expose a reliable UiAutomation hierarchy.
        // Observe the first completed layout pass, then verify the real native View bounds.
        errorPanel.getViewTreeObserver().addOnGlobalLayoutListener(
                new android.view.ViewTreeObserver.OnGlobalLayoutListener() {
                    @Override
                    public void onGlobalLayout() {
                        android.view.ViewTreeObserver observer = errorPanel.getViewTreeObserver();
                        if (observer.isAlive()) {
                            observer.removeOnGlobalLayoutListener(this);
                        }
                        if (!checkedUrl.equals(currentMainFrameUrl)) {
                            return;
                        }

                        android.graphics.Rect panelBounds = new android.graphics.Rect();
                        android.graphics.Rect warningBounds = new android.graphics.Rect();
                        android.graphics.Rect browserBounds = new android.graphics.Rect();
                        boolean panelVisible = errorPanel.isShown()
                                && errorPanel.getGlobalVisibleRect(panelBounds)
                                && panelBounds.width() > 0
                                && panelBounds.height() > 0;
                        boolean warningTextVisible = panelVisible
                                && errorDetails.isShown()
                                && errorDetails.getText().toString().equals(
                                        getString(R.string.web_load_error_webview_too_old)
                                )
                                && errorDetails.getGlobalVisibleRect(warningBounds)
                                && warningBounds.width() > 0
                                && warningBounds.height() > 0;
                        boolean browserActionVisible = panelVisible
                                && openBrowserButton.isShown()
                                && openBrowserButton.getText().toString().equals(
                                        getString(R.string.web_load_open_browser)
                                )
                                && openBrowserButton.getGlobalVisibleRect(browserBounds)
                                && browserBounds.width() > 0
                                && browserBounds.height() > 0;

                        String evidence = "MODULE_SUPPORT=UNSUPPORTED; COMPATIBILITY_PANEL="
                                + (panelVisible && warningTextVisible && browserActionVisible
                                ? "VISIBLE" : "NOT_VISIBLE")
                                + "; WARNING_TEXT_VISIBLE=" + warningTextVisible
                                + "; OPEN_BROWSER_VISIBLE=" + browserActionVisible
                                + "; MODERN_JS_FEATURES=UNSUPPORTED"
                                + "; PANEL_BOUNDS=" + panelBounds.flattenToString()
                                + "; WARNING_BOUNDS=" + warningBounds.flattenToString()
                                + "; BROWSER_BOUNDS=" + browserBounds.flattenToString();
                        Log.i(WEBVIEW_COMPAT_TAG, evidence);
                    }
                }
        );
    }

    private boolean handleNavigation(Uri uri) {
        if (uri == null) {
            return true;
        }

        String scheme = uri.getScheme();
        String host = uri.getHost();

        // Cloudflare Turnstile creates these internal frames; do not launch them as external apps.
        if ("about".equalsIgnoreCase(scheme)) {
            String aboutUrl = uri.toString().toLowerCase(Locale.ROOT);
            return !("about:blank".equals(aboutUrl) || "about:srcdoc".equals(aboutUrl));
        }

        if ("https".equalsIgnoreCase(scheme) && isTrustedInAppHost(host)) {
            return false;
        }

        // Keep only the documented external actions outside the app. Plain HTTP and unknown
        // schemes are blocked rather than handed to another installed application.
        if ("https".equalsIgnoreCase(scheme)
                || "mailto".equalsIgnoreCase(scheme)
                || "tel".equalsIgnoreCase(scheme)) {
            try {
                startActivity(new Intent(Intent.ACTION_VIEW, uri));
            } catch (ActivityNotFoundException exception) {
                Toast.makeText(this, R.string.external_link_unavailable, Toast.LENGTH_LONG).show();
            }
        }
        return true;
    }

    private boolean isTrustedInAppHost(String host) {
        if (host == null) {
            return false;
        }

        return getAppHost().equalsIgnoreCase(host)
                || SUPABASE_AUTH_HOST.equalsIgnoreCase(host)
                || isHostOrSubdomain(host, "streamlit.app")
                || isHostOrSubdomain(host, "streamlit.io")
                || "challenges.cloudflare.com".equalsIgnoreCase(host);
    }

    private boolean isHostOrSubdomain(String host, String domain) {
        String normalizedHost = host.toLowerCase(Locale.ROOT);
        String normalizedDomain = domain.toLowerCase(Locale.ROOT);
        return normalizedHost.equals(normalizedDomain)
                || normalizedHost.endsWith("." + normalizedDomain);
    }

    private void handleWebPermissionRequest(PermissionRequest request) {
        Uri origin = request.getOrigin();
        String host = origin == null ? null : origin.getHost();
        String[] resources = request.getResources();

        // Fail closed: only one explicitly supported capture resource from the exact
        // AI Council WebView origin may reach Android's runtime permission prompt.
        boolean trustedOrigin = origin != null
                && "https".equalsIgnoreCase(origin.getScheme())
                && origin.getUserInfo() == null
                && getAppHost().equalsIgnoreCase(host)
                && (origin.getPort() == -1 || origin.getPort() == 443);
        if (!trustedOrigin || resources == null || resources.length != 1) {
            request.deny();
            return;
        }
        if (pendingAudioRequest != null || pendingCameraRequest != null) {
            request.deny();
            return;
        }

        String resource = resources[0];
        if (PermissionRequest.RESOURCE_AUDIO_CAPTURE.equals(resource)) {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M
                    && checkSelfPermission(Manifest.permission.RECORD_AUDIO)
                    != PackageManager.PERMISSION_GRANTED) {
                pendingAudioRequest = request;
                requestPermissions(
                        new String[]{Manifest.permission.RECORD_AUDIO},
                        AUDIO_PERMISSION_REQUEST
                );
                return;
            }
            request.grant(new String[]{PermissionRequest.RESOURCE_AUDIO_CAPTURE});
            return;
        }

        if (PermissionRequest.RESOURCE_VIDEO_CAPTURE.equals(resource)) {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M
                    && checkSelfPermission(Manifest.permission.CAMERA)
                    != PackageManager.PERMISSION_GRANTED) {
                pendingCameraRequest = request;
                requestPermissions(
                        new String[]{Manifest.permission.CAMERA},
                        CAMERA_PERMISSION_REQUEST
                );
                return;
            }
            request.grant(new String[]{PermissionRequest.RESOURCE_VIDEO_CAPTURE});
            return;
        }

        // No location, MIDI, protected-media or multi-resource grants are permitted.
        request.deny();
    }

    @Override
    public void onRequestPermissionsResult(
            int requestCode,
            String[] permissions,
            int[] grantResults
    ) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults);
        if (requestCode == AUDIO_PERMISSION_REQUEST) {
            PermissionRequest request = pendingAudioRequest;
            pendingAudioRequest = null;
            if (request == null) {
                return;
            }
            if (grantResults.length > 0
                    && grantResults[0] == PackageManager.PERMISSION_GRANTED) {
                request.grant(new String[]{PermissionRequest.RESOURCE_AUDIO_CAPTURE});
            } else {
                request.deny();
            }
            return;
        }

        if (requestCode == CAMERA_PERMISSION_REQUEST) {
            PermissionRequest request = pendingCameraRequest;
            pendingCameraRequest = null;
            if (request == null) {
                return;
            }
            if (grantResults.length > 0
                    && grantResults[0] == PackageManager.PERMISSION_GRANTED) {
                request.grant(new String[]{PermissionRequest.RESOURCE_VIDEO_CAPTURE});
            } else {
                request.deny();
            }
        }
    }

    @Override
    protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        super.onActivityResult(requestCode, resultCode, data);
        if (requestCode != FILE_CHOOSER_REQUEST || fileChooserCallback == null) {
            return;
        }

        Uri[] results = WebChromeClient.FileChooserParams.parseResult(resultCode, data);
        fileChooserCallback.onReceiveValue(results);
        fileChooserCallback = null;
    }

    @Override
    protected void onSaveInstanceState(Bundle outState) {
        outState.putString(STATE_PROCESS_INSTANCE, PROCESS_INSTANCE_ID);
        if (webView != null) {
            Bundle webState = new Bundle();
            webView.saveState(webState);
            outState.putBundle(STATE_WEB_VIEW, webState);
        }
        super.onSaveInstanceState(outState);
    }

    @Override
    public void onBackPressed() {
        if (webView != null && webView.canGoBack()) {
            webView.goBack();
        } else {
            super.onBackPressed();
        }
    }

    @Override
    protected void onResume() {
        super.onResume();
        Log.i(WEBVIEW_COMPAT_TAG, "MAIN_ACTIVITY_ON_RESUME");
        long backgroundDurationMs = pausedAtElapsedRealtime > 0L
                ? SystemClock.elapsedRealtime() - pausedAtElapsedRealtime
                : 0L;
        pausedAtElapsedRealtime = 0L;
        if (updateManager != null) {
            updateManager.onResume();
        }
        maybeRefreshWebViewAfterForeground(backgroundDurationMs);
    }

    @Override
    protected void onPause() {
        pausedAtElapsedRealtime = SystemClock.elapsedRealtime();
        Log.i(WEBVIEW_COMPAT_TAG, "MAIN_ACTIVITY_ON_PAUSE");
        if (updateManager != null) {
            updateManager.onPause();
        }
        super.onPause();
    }

    @Override
    protected void onDestroy() {
        if (updateManager != null) {
            updateManager.close();
            updateManager = null;
        }
        if (fileChooserCallback != null) {
            fileChooserCallback.onReceiveValue(null);
            fileChooserCallback = null;
        }
        if (pendingAudioRequest != null) {
            pendingAudioRequest.deny();
            pendingAudioRequest = null;
        }
        if (pendingCameraRequest != null) {
            pendingCameraRequest.deny();
            pendingCameraRequest = null;
        }
        if (webView != null) {
            webView.loadUrl("about:blank");
            webView.stopLoading();
            webView.destroy();
            webView = null;
        }
        super.onDestroy();
    }

    private int dp(int value) {
        return Math.round(value * getResources().getDisplayMetrics().density);
    }
}
