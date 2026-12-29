package app.worddiary;

import android.app.Activity;
import android.content.ClipData;
import android.content.ContentValues;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.provider.MediaStore;
import android.webkit.*;
import java.io.*;
import java.net.*;
import java.util.*;
import org.json.JSONObject;

public class MainActivity extends Activity {
    private static final List<String> HOSTS = Arrays.asList("generativelanguage.googleapis.com", "en.wikipedia.org", "bn.wikipedia.org", "news.google.com");
    private WebView web;
    private ValueCallback<Uri[]> pending;
    private Uri shot;
    private volatile String openId = "";

    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        openId = wordFrom(getIntent());
        Daily.schedule(this);
        web = new WebView(this);
        web.setBackgroundColor(0xFF14463A); /* same green as the splash, so nothing flashes white */
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        web.addJavascriptInterface(new Bridge(), "Native");
        web.setWebViewClient(new WebViewClient() {
            @Override public boolean shouldOverrideUrlLoading(WebView v, String link) {
                Uri target = Uri.parse(link);
                String scheme = target.getScheme();
                if ("https".equals(scheme) || "http".equals(scheme)) {
                    try { startActivity(new Intent(Intent.ACTION_VIEW, target)); } catch (Exception ignored) { }
                }
                return true;
            }
        });
        web.setWebChromeClient(new WebChromeClient() {
            @Override public boolean onShowFileChooser(WebView v, ValueCallback<Uri[]> cb, FileChooserParams p) {
                if (pending != null) pending.onReceiveValue(null);
                pending = cb;
                shot = null;
                try {
                    Intent i;
                    if (p.isCaptureEnabled()) {
                        ContentValues cv = new ContentValues();
                        cv.put(MediaStore.Images.Media.DISPLAY_NAME, "words-" + System.currentTimeMillis() + ".jpg");
                        cv.put(MediaStore.Images.Media.MIME_TYPE, "image/jpeg");
                        shot = getContentResolver().insert(MediaStore.Images.Media.EXTERNAL_CONTENT_URI, cv);
                        i = new Intent(MediaStore.ACTION_IMAGE_CAPTURE);
                        i.putExtra(MediaStore.EXTRA_OUTPUT, shot);
                        i.setClipData(ClipData.newRawUri("", shot));
                        i.addFlags(Intent.FLAG_GRANT_WRITE_URI_PERMISSION);
                    } else {
                        i = new Intent(Intent.ACTION_GET_CONTENT);
                        i.addCategory(Intent.CATEGORY_OPENABLE);
                        i.setType("image/*");
                    }
                    startActivityForResult(i, 1);
                } catch (Exception e) {
                    pending.onReceiveValue(null);
                    pending = null;
                }
                return true;
            }
        });
        setContentView(web);
        web.loadUrl("file:///android_asset/index.html");
    }

    /* Reopening from the recent apps list must not jump to the old notification's word again. */
    private static String wordFrom(Intent i) {
        String id = i == null || (i.getFlags() & Intent.FLAG_ACTIVITY_LAUNCHED_FROM_HISTORY) != 0 ? null : i.getStringExtra("word");
        return id == null ? "" : id;
    }

    @Override protected void onNewIntent(Intent i) {
        super.onNewIntent(i);
        openId = wordFrom(i);
        web.evaluateJavascript("window.__open && window.__open()", null);
    }

    @Override public void onRequestPermissionsResult(int code, String[] names, int[] results) {
        web.evaluateJavascript("window.__daily && window.__daily()", null);
    }

    @Override protected void onResume() {
        super.onResume();
        web.evaluateJavascript("window.__daily && window.__daily()", null);
    }

    private void askToNotify() {
        if (android.os.Build.VERSION.SDK_INT >= 33 && checkSelfPermission("android.permission.POST_NOTIFICATIONS") != 0)
            requestPermissions(new String[]{"android.permission.POST_NOTIFICATIONS"}, 2);
    }

    @Override protected void onActivityResult(int code, int result, Intent data) {
        if (code != 1 || pending == null) return;
        Uri[] out = null;
        if (result == RESULT_OK) {
            if (shot != null) out = new Uri[]{shot};
            else if (data != null && data.getData() != null) out = new Uri[]{data.getData()};
        } else if (shot != null) {
            getContentResolver().delete(shot, null, null);
        }
        pending.onReceiveValue(out);
        pending = null;
    }

    @Override public void onBackPressed() {
        web.evaluateJavascript("!!(window.__back && window.__back())", new ValueCallback<String>() {
            @Override public void onReceiveValue(String handled) { if (!"true".equals(handled)) moveTaskToBack(true); }
        });
    }

    /* Network calls run here so that the page is not limited by browser cross-origin rules. */
    private boolean night() {
        return (getResources().getConfiguration().uiMode & android.content.res.Configuration.UI_MODE_NIGHT_MASK)
            == android.content.res.Configuration.UI_MODE_NIGHT_YES;
    }

    @Override public void onConfigurationChanged(android.content.res.Configuration config) {
        super.onConfigurationChanged(config);
        web.evaluateJavascript("window.__daily && window.__daily()", null);
    }

    private class Bridge {
        @JavascriptInterface public boolean night() { return MainActivity.this.night(); }

        @JavascriptInterface public String todayWord() { return Daily.todayWord(MainActivity.this); }

        /* Status and navigation bars follow the page. 0x2000 and 0x10 ask for dark icons on a light bar. */
        @JavascriptInterface public void bars(final boolean dark) {
            runOnUiThread(new Runnable() {
                @Override public void run() {
                    getWindow().setStatusBarColor(dark ? 0xFF101815 : 0xFFF6F3E9);
                    getWindow().setNavigationBarColor(dark ? 0xFF1A2420 : 0xFFFFFDF7);
                    getWindow().getDecorView().setSystemUiVisibility(dark ? 0 : 0x2000 | 0x10);
                    web.setBackgroundColor(dark ? 0xFF101815 : 0xFFF6F3E9);
                }
            });
        }

        @JavascriptInterface public void sync(String words) { Daily.prefs(MainActivity.this).edit().putString("words", words).apply(); }

        @JavascriptInterface public String opened() { String id = openId; openId = ""; return id; }

        @JavascriptInterface public String daily() {
            android.content.SharedPreferences p = Daily.prefs(MainActivity.this);
            return "{\"on\":" + p.getBoolean("on", false) + ",\"hour\":" + p.getInt("hour", 9) + ",\"minute\":" + p.getInt("minute", 0)
                + ",\"allowed\":" + Daily.allowed(MainActivity.this) + "}";
        }

        @JavascriptInterface public void setDaily(final boolean on, int hour, int minute) {
            Daily.prefs(MainActivity.this).edit().putBoolean("on", on).putInt("hour", hour).putInt("minute", minute).remove("due").apply();
            Daily.schedule(MainActivity.this);
            if (on) runOnUiThread(new Runnable() { @Override public void run() { askToNotify(); } });
        }

        @JavascriptInterface public void testDaily() {
            if (android.os.Build.VERSION.SDK_INT >= 33 && checkSelfPermission("android.permission.POST_NOTIFICATIONS") != 0) {
                runOnUiThread(new Runnable() { @Override public void run() {
                    web.evaluateJavascript("window.__tested('Allow notifications, then tap the test again.')", null);
                    askToNotify();
                } });
                return;
            }
            new Thread(new Runnable() {
                @Override public void run() {
                    final String js = "window.__tested(" + JSONObject.quote(Daily.show(MainActivity.this)) + ")";
                    runOnUiThread(new Runnable() { @Override public void run() { web.evaluateJavascript(js, null); } });
                }
            }).start();
        }

        @JavascriptInterface public void http(final int id, final String url, final String key, final String body) {
            new Thread(new Runnable() {
                @Override public void run() {
                    int status = 0;
                    String text = "";
                    try {
                        URL u = new URL(url);
                        if (!"https".equals(u.getProtocol()) || !HOSTS.contains(u.getHost())) throw new IOException("blocked");
                        HttpURLConnection c = (HttpURLConnection) u.openConnection();
                        c.setConnectTimeout(20000);
                        c.setReadTimeout(90000);
                        c.setRequestProperty("User-Agent", "WordDiary/1.0 (Android)");
                        if (body.length() > 0) {
                            c.setInstanceFollowRedirects(false);
                            c.setRequestMethod("POST");
                            c.setDoOutput(true);
                            c.setRequestProperty("Content-Type", "application/json; charset=utf-8");
                            if ("generativelanguage.googleapis.com".equals(u.getHost())) c.setRequestProperty("x-goog-api-key", key);
                            OutputStream o = c.getOutputStream();
                            o.write(body.getBytes("UTF-8"));
                            o.close();
                        }
                        status = c.getResponseCode();
                        InputStream in = status < 400 ? c.getInputStream() : c.getErrorStream();
                        if (in != null) {
                            ByteArrayOutputStream b = new ByteArrayOutputStream();
                            byte[] buf = new byte[8192];
                            for (int n; (n = in.read(buf)) > 0; ) b.write(buf, 0, n);
                            text = b.toString("UTF-8");
                            in.close();
                        }
                    } catch (Exception e) {
                        status = 0;
                    }
                    final String js = "window.__reply(" + id + "," + status + "," + JSONObject.quote(text) + ")";
                    runOnUiThread(new Runnable() {
                        @Override public void run() { web.evaluateJavascript(js, null); }
                    });
                }
            }).start();
        }
    }
}
