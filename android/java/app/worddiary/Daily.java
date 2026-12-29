package app.worddiary;

import android.app.*;
import android.content.*;
import android.net.Uri;
import android.os.Build;
import java.io.*;
import java.net.*;
import java.util.Calendar;
import org.json.*;

/* The daily word: settings, alarm and notification. */
class Daily {
    static final String ALARM = "app.worddiary.DAILY";
    private static final String CHANNEL = "daily";

    static SharedPreferences prefs(Context c) { return c.getSharedPreferences("daily", Context.MODE_PRIVATE); }

    static String date() { return new java.text.SimpleDateFormat("yyyy-MM-dd", java.util.Locale.US).format(new java.util.Date()); }

    /* The word sent in today's notification, so that the home screen shows the same one. */
    static String todayWord(Context c) { return date().equals(prefs(c).getString("todayDate", "")) ? prefs(c).getString("today", "") : ""; }

    static void schedule(Context c) {
        SharedPreferences p = prefs(c);
        AlarmManager m = (AlarmManager) c.getSystemService(Context.ALARM_SERVICE);
        PendingIntent i = PendingIntent.getBroadcast(c, 1, new Intent(c, DailyReceiver.class).setAction(ALARM), flags());
        m.cancel(i);
        if (!p.getBoolean("on", false)) return;
        long now = System.currentTimeMillis(), due = p.getLong("due", 0);
        /* "due" stays until the alarm has run, so opening the app cannot drop a late one. */
        if (due == 0 || (due <= now && now - due > 12 * 3600000L)) {
            Calendar t = Calendar.getInstance();
            t.set(Calendar.HOUR_OF_DAY, p.getInt("hour", 9));
            t.set(Calendar.MINUTE, p.getInt("minute", 0));
            t.set(Calendar.SECOND, 0);
            t.set(Calendar.MILLISECOND, 0);
            if (t.getTimeInMillis() <= now + 1000) t.add(Calendar.DAY_OF_MONTH, 1);
            due = t.getTimeInMillis();
            p.edit().putLong("due", due).apply();
        }
        m.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, due, i);
    }

    /* 0x04000000 is FLAG_IMMUTABLE. */
    private static int flags() { return PendingIntent.FLAG_UPDATE_CURRENT | 0x04000000; }

    static boolean allowed(Context c) {
        try {
            if (Build.VERSION.SDK_INT >= 33 && c.checkSelfPermission("android.permission.POST_NOTIFICATIONS") != 0) return false;
            return (Boolean) NotificationManager.class.getMethod("areNotificationsEnabled").invoke(c.getSystemService(Context.NOTIFICATION_SERVICE));
        } catch (Exception e) { return true; }
    }

    /* Returns a message for the Settings screen. Call off the main thread. */
    static synchronized String show(Context c) {
        try {
            if (!allowed(c)) return "Notifications are blocked. Allow them in your phone's settings.";
            SharedPreferences p = prefs(c);
            JSONObject shown = new JSONObject(p.getString("shown", "{}"));
            final JSONArray sent = new JSONArray(p.getString("sent", "[]"));
            final JSONObject w = Picker.pick(new JSONArray(p.getString("words", "[]")), shown);
            if (w == null) return "Add a word with a meaning first.";
            /* A receiver gets little time, so the search has a hard limit. */
            final Picker.Article[] found = {null};
            Thread search = new Thread(new Runnable() {
                @Override public void run() {
                    found[0] = Picker.article(w, sent, new Picker.Fetch() {
                        @Override public String get(String url) { return fetch(url); }
                    });
                }
            });
            search.start();
            search.join(8000);
            Picker.Article a = search.isAlive() ? Picker.saved(w.optJSONArray("refs")) : found[0];
            post(c, w, a);
            shown.put(w.optString("id"), System.currentTimeMillis());
            p.edit().putString("today", w.optString("id")).putString("todayDate", date()).apply();
            SharedPreferences.Editor e = p.edit().putString("shown", shown.toString());
            if (a != null && !a.seen) {
                sent.put(a.url);
                JSONArray keep = new JSONArray();
                for (int i = Math.max(0, sent.length() - 500); i < sent.length(); i++) keep.put(sent.getString(i));
                e.putString("sent", keep.toString());
            }
            e.apply();
            return "Sent. Check your notifications.";
        } catch (Exception e) { return "The notification could not be sent."; }
    }

    private static String fetch(String url) {
        try {
            HttpURLConnection c = (HttpURLConnection) new URL(url).openConnection();
            c.setConnectTimeout(3000);
            c.setReadTimeout(3000);
            c.setRequestProperty("User-Agent", "WordDiary/1.0 (Android)");
            if (c.getResponseCode() != 200) return null;
            InputStream in = c.getInputStream();
            ByteArrayOutputStream b = new ByteArrayOutputStream();
            byte[] buf = new byte[8192];
            for (int n; (n = in.read(buf)) > 0; ) b.write(buf, 0, n);
            in.close();
            return b.toString("UTF-8");
        } catch (Exception e) { return null; }
    }

    private static PendingIntent view(Context c, int code, String url) {
        return PendingIntent.getActivity(c, code, new Intent(Intent.ACTION_VIEW, Uri.parse(url)), flags());
    }

    private static void post(Context c, JSONObject w, Picker.Article a) throws Exception {
        NotificationManager m = (NotificationManager) c.getSystemService(Context.NOTIFICATION_SERVICE);
        Notification.Builder b = new Notification.Builder(c);
        /* Channels are newer than the SDK this is compiled against (API 26, always present here). */
        Class<?> channel = Class.forName("android.app.NotificationChannel");
        Object ch = channel.getConstructor(String.class, CharSequence.class, int.class).newInstance(CHANNEL, "Daily word", 3);
        NotificationManager.class.getMethod("createNotificationChannel", channel).invoke(m, ch);
        Notification.Builder.class.getMethod("setChannelId", String.class).invoke(b, CHANNEL);

        String word = w.optString("word"), meaning = w.optString("meaning");
        String note = a == null ? "No article found today." : (a.seen ? "Seen before: " : "New: ") + a.title;
        Intent open = new Intent(c, MainActivity.class).putExtra("word", w.optString("id"))
            .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP | Intent.FLAG_ACTIVITY_SINGLE_TOP);
        b.setSmallIcon(R.drawable.stat).setContentTitle(word).setContentText(meaning)
            .setStyle(new Notification.BigTextStyle().bigText(meaning + "\n" + note))
            .setContentIntent(PendingIntent.getActivity(c, 2, open, flags())).setAutoCancel(true);
        if (a != null) b.addAction(new Notification.Action.Builder(R.drawable.stat, "Read article", view(c, 3, a.url)).build());
        b.addAction(new Notification.Action.Builder(R.drawable.stat, "Search the web",
            view(c, 4, "https://www.google.com/search?q=" + URLEncoder.encode(word, "UTF-8"))).build());
        m.notify(1, b.build());
    }
}
