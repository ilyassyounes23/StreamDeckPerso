package com.streamdeck.perso;

import android.annotation.SuppressLint;
import android.content.Context;
import android.graphics.Color;
import android.os.Build;
import android.os.Bundle;
import android.os.VibrationEffect;
import android.os.Vibrator;
import android.view.HapticFeedbackConstants;
import android.view.View;
import android.view.WindowManager;
import android.webkit.JavascriptInterface;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import androidx.appcompat.app.AppCompatActivity;
import androidx.core.view.WindowCompat;
import androidx.core.view.WindowInsetsCompat;
import androidx.core.view.WindowInsetsControllerCompat;

public class MainActivity extends AppCompatActivity {

    private WebView webView;
    private volatile boolean isFullscreen = false;

    public class AndroidBridge {
        @JavascriptInterface
        public void setFullscreen(final boolean enabled) {
            runOnUiThread(() -> applyFullscreen(enabled));
        }

        @JavascriptInterface
        public void triggerHaptic(final String style) {
            runOnUiThread(() -> performTactileFeedback(style));
        }

        @JavascriptInterface
        public String getAppVersion() {
            return "v1.3.0 (Build 8)";
        }
    }

    @SuppressLint("SetJavaScriptEnabled")
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        // Keep screen awake while acting as a physical deck controller
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);

        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) {
            WindowManager.LayoutParams lp = getWindow().getAttributes();
            lp.layoutInDisplayCutoutMode = WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES;
            getWindow().setAttributes(lp);
        }

        getWindow().setStatusBarColor(Color.parseColor("#0B0D11"));
        getWindow().setNavigationBarColor(Color.parseColor("#0B0D11"));

        webView = new WebView(this);
        webView.setBackgroundColor(Color.parseColor("#0B0D11"));
        setContentView(webView);

        WebSettings webSettings = webView.getSettings();
        webSettings.setJavaScriptEnabled(true);
        webSettings.setDomStorageEnabled(true);
        webSettings.setDatabaseEnabled(true);
        webSettings.setAllowFileAccess(true);
        webSettings.setAllowContentAccess(true);
        webSettings.setAllowFileAccessFromFileURLs(true);
        webSettings.setAllowUniversalAccessFromFileURLs(true);
        webSettings.setMediaPlaybackRequiresUserGesture(false);

        // Hardware acceleration & clean haptic feel
        webView.setLayerType(View.LAYER_TYPE_HARDWARE, null);
        webView.setHapticFeedbackEnabled(true);
        webView.setWebViewClient(new WebViewClient());
        webView.addJavascriptInterface(new AndroidBridge(), "AndroidBridge");

        // Start in normal mobile-first ergonomics (system bars visible so keyboard adjustResize works smoothly)
        applyFullscreen(false);

        webView.loadUrl("file:///android_asset/www/index.html");
    }

    /**
     * Bascule dynamiquement le mode Plein Ecran "Pure Deck" :
     * - Plein ecran : masque barres statut + navigation Android (swipe transitoire) et etend sous l'encoche.
     * - Mode normal : restaure les barres systeme et setDecorFitsSystemWindows(true) pour que adjustResize
     *   redimensionne proprement la WebView quand le clavier apparait dans les Reglages.
     */
    private void applyFullscreen(boolean enabled) {
        this.isFullscreen = enabled;
        View decor = getWindow().getDecorView();
        WindowInsetsControllerCompat controller = WindowCompat.getInsetsController(getWindow(), decor);

        if (enabled) {
            WindowCompat.setDecorFitsSystemWindows(getWindow(), false);
            if (controller != null) {
                controller.setSystemBarsBehavior(
                    WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE
                );
                controller.hide(WindowInsetsCompat.Type.systemBars());
            }
            decor.setSystemUiVisibility(
                View.SYSTEM_UI_FLAG_LAYOUT_STABLE
                | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION
                | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN
                | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
                | View.SYSTEM_UI_FLAG_FULLSCREEN
                | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY
            );
        } else {
            WindowCompat.setDecorFitsSystemWindows(getWindow(), true);
            if (controller != null) {
                controller.show(WindowInsetsCompat.Type.systemBars());
                controller.setAppearanceLightStatusBars(false);
                controller.setAppearanceLightNavigationBars(false);
            }
            decor.setSystemUiVisibility(View.SYSTEM_UI_FLAG_LAYOUT_STABLE);
        }
    }

    private void performTactileFeedback(String style) {
        if (webView != null) {
            int feedbackConst = HapticFeedbackConstants.VIRTUAL_KEY;
            if ("long".equals(style) || "edit".equals(style)) {
                feedbackConst = HapticFeedbackConstants.LONG_PRESS;
            } else if ("press".equals(style) || "tap".equals(style)) {
                feedbackConst = Build.VERSION.SDK_INT >= Build.VERSION_CODES.M
                    ? HapticFeedbackConstants.CONTEXT_CLICK
                    : HapticFeedbackConstants.VIRTUAL_KEY;
            }
            boolean did = webView.performHapticFeedback(
                feedbackConst,
                HapticFeedbackConstants.FLAG_IGNORE_GLOBAL_SETTING
            );
            if (did) return;
        }

        try {
            Vibrator vibrator = (Vibrator) getSystemService(Context.VIBRATOR_SERVICE);
            if (vibrator != null && vibrator.hasVibrator()) {
                int ms = "long".equals(style) ? 28 : ("error".equals(style) ? 45 : 14);
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                    int amp = "long".equals(style) ? 180 : 110;
                    vibrator.vibrate(VibrationEffect.createOneShot(ms, amp));
                } else {
                    vibrator.vibrate(ms);
                }
            }
        } catch (Exception ignored) {}
    }

    @Override
    public void onWindowFocusChanged(boolean hasFocus) {
        super.onWindowFocusChanged(hasFocus);
        if (hasFocus && isFullscreen) {
            applyFullscreen(true);
        }
    }

    @Override
    public void onBackPressed() {
        if (isFullscreen && webView != null) {
            webView.evaluateJavascript(
                "if (window.app && window.app.exitFullscreenFromNative) { window.app.exitFullscreenFromNative(); }",
                null
            );
            return;
        }
        if (webView != null && webView.canGoBack()) {
            webView.goBack();
        } else {
            super.onBackPressed();
        }
    }
}
