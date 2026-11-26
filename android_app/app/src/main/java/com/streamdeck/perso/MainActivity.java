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

import org.json.JSONObject;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.net.DatagramPacket;
import java.net.DatagramSocket;
import java.net.HttpURLConnection;
import java.net.Inet4Address;
import java.net.InetAddress;
import java.net.InterfaceAddress;
import java.net.NetworkInterface;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Enumeration;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.concurrent.Callable;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicReference;

public class MainActivity extends AppCompatActivity {

    private WebView webView;
    private volatile boolean isFullscreen = false;
    private final ExecutorService bgExecutor = Executors.newSingleThreadExecutor();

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
            return "v1.3.1 (Build 9)";
        }

        /**
         * Découverte universelle automatique d'un PC compagnon StreamDeckPerso sur le réseau Wi-Fi :
         * 1) Broadcast UDP sur le port 8766 (réponse < 200ms).
         * 2) En repli si le routeur isole les broadcasts, scan parallèle du sous-réseau /24 réel du téléphone.
         */
        @JavascriptInterface
        public void discoverPcAsync(final int httpPort) {
            bgExecutor.execute(() -> {
                String resultJson = findCompanionOnLan(httpPort > 0 ? httpPort : 8765);
                final String quoted = resultJson != null ? JSONObject.quote(resultJson) : "null";
                runOnUiThread(() -> {
                    if (webView != null) {
                        webView.evaluateJavascript(
                            "if (window.app && window.app.onNativeDiscoveryResult) { window.app.onNativeDiscoveryResult(" + quoted + "); }",
                            null
                        );
                    }
                });
            });
        }
    }

    @SuppressLint("SetJavaScriptEnabled")
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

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

        webView.setLayerType(View.LAYER_TYPE_HARDWARE, null);
        webView.setHapticFeedbackEnabled(true);
        webView.setWebViewClient(new WebViewClient());
        webView.addJavascriptInterface(new AndroidBridge(), "AndroidBridge");

        applyFullscreen(false);

        webView.loadUrl("file:///android_asset/www/index.html");
    }

    private String findCompanionOnLan(int httpPort) {
        // 1. Rapide : Broadcast UDP vers port 8766
        DatagramSocket udp = null;
        try {
            udp = new DatagramSocket();
            udp.setBroadcast(true);
            udp.setSoTimeout(1100);
            byte[] reqBytes = "STREAMDECK_DISCOVER".getBytes(StandardCharsets.UTF_8);

            Set<InetAddress> targets = new HashSet<>();
            targets.add(InetAddress.getByName("255.255.255.255"));

            Enumeration<NetworkInterface> ifaces = NetworkInterface.getNetworkInterfaces();
            List<String> prefixes = new ArrayList<>();
            if (ifaces != null) {
                for (NetworkInterface ni : Collections.list(ifaces)) {
                    if (!ni.isUp() || ni.isLoopback()) continue;
                    for (InterfaceAddress ia : ni.getInterfaceAddresses()) {
                        InetAddress addr = ia.getAddress();
                        if (addr instanceof Inet4Address && !addr.isLoopbackAddress()) {
                            if (ia.getBroadcast() != null) {
                                targets.add(ia.getBroadcast());
                            }
                            String host = addr.getHostAddress();
                            int lastDot = host.lastIndexOf('.');
                            if (lastDot > 0) {
                                String pfx = host.substring(0, lastDot + 1);
                                if (!pfx.startsWith("127.") && !pfx.startsWith("169.254.") && !prefixes.contains(pfx)) {
                                    prefixes.add(pfx);
                                }
                            }
                        }
                    }
                }
            }

            for (InetAddress bcast : targets) {
                try {
                    udp.send(new DatagramPacket(reqBytes, reqBytes.length, bcast, 8766));
                } catch (Exception ignored) {}
            }

            byte[] buf = new byte[2048];
            DatagramPacket respPacket = new DatagramPacket(buf, buf.length);
            udp.receive(respPacket);
            String raw = new String(respPacket.getData(), 0, respPacket.getLength(), StandardCharsets.UTF_8).trim();
            JSONObject obj = new JSONObject(raw);
            if (obj.has("app_name")) {
                if (!obj.has("ip") || obj.optString("ip").isEmpty()) {
                    obj.put("ip", respPacket.getAddress().getHostAddress());
                }
                return obj.toString();
            }
        } catch (Exception ignored) {
        } finally {
            if (udp != null) {
                try { udp.close(); } catch (Exception ignored) {}
            }
        }

        // 2. Repli : Scan HTTP rapide du sous-réseau réel du téléphone (/24)
        List<String> scanPrefixes = new ArrayList<>();
        try {
            Enumeration<NetworkInterface> ifaces = NetworkInterface.getNetworkInterfaces();
            if (ifaces != null) {
                for (NetworkInterface ni : Collections.list(ifaces)) {
                    if (!ni.isUp() || ni.isLoopback()) continue;
                    for (InterfaceAddress ia : ni.getInterfaceAddresses()) {
                        InetAddress addr = ia.getAddress();
                        if (addr instanceof Inet4Address && !addr.isLoopbackAddress()) {
                            String host = addr.getHostAddress();
                            int lastDot = host.lastIndexOf('.');
                            if (lastDot > 0) {
                                String pfx = host.substring(0, lastDot + 1);
                                if (!pfx.startsWith("127.") && !pfx.startsWith("169.254.") && !scanPrefixes.contains(pfx)) {
                                    scanPrefixes.add(pfx);
                                }
                            }
                        }
                    }
                }
            }
        } catch (Exception ignored) {}

        if (scanPrefixes.isEmpty()) return null;

        ExecutorService pool = Executors.newFixedThreadPool(24);
        AtomicReference<String> found = new AtomicReference<>(null);
        try {
            List<Callable<Void>> tasks = new ArrayList<>();
            for (String pfx : scanPrefixes) {
                for (int i = 1; i <= 254; i++) {
                    final String candidateIp = pfx + i;
                    tasks.add(() -> {
                        if (found.get() != null) return null;
                        HttpURLConnection conn = null;
                        try {
                            URL url = new URL("http://" + candidateIp + ":" + httpPort + "/api/info");
                            conn = (HttpURLConnection) url.openConnection();
                            conn.setConnectTimeout(220);
                            conn.setReadTimeout(280);
                            if (conn.getResponseCode() == 200) {
                                try (BufferedReader br = new BufferedReader(new InputStreamReader(conn.getInputStream(), StandardCharsets.UTF_8))) {
                                    StringBuilder sb = new StringBuilder();
                                    String line;
                                    while ((line = br.readLine()) != null) sb.append(line);
                                    JSONObject info = new JSONObject(sb.toString());
                                    if (info.has("app_name")) {
                                        info.put("ip", candidateIp);
                                        found.compareAndSet(null, info.toString());
                                    }
                                }
                            }
                        } catch (Exception ignored) {
                        } finally {
                            if (conn != null) conn.disconnect();
                        }
                        return null;
                    });
                }
            }
            List<Future<Void>> futures = pool.invokeAll(tasks, 4, TimeUnit.SECONDS);
            for (Future<Void> f : futures) {
                if (!f.isDone()) f.cancel(true);
            }
        } catch (Exception ignored) {
        } finally {
            pool.shutdownNow();
        }
        return found.get();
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
    protected void onDestroy() {
        bgExecutor.shutdownNow();
        super.onDestroy();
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
