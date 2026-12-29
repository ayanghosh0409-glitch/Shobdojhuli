package app.worddiary;

import android.content.*;

public class DailyReceiver extends BroadcastReceiver {
    @Override public void onReceive(final Context c, Intent i) {
        String why = i.getAction();
        if (Daily.ALARM.equals(why) || Intent.ACTION_TIME_CHANGED.equals(why) || Intent.ACTION_TIMEZONE_CHANGED.equals(why))
            Daily.prefs(c).edit().remove("due").apply();
        Daily.schedule(c);
        if (!Daily.ALARM.equals(i.getAction())) return; /* restart, update or clock change */
        final PendingResult result = goAsync();
        new Thread(new Runnable() {
            @Override public void run() {
                try { Daily.show(c.getApplicationContext()); } finally { result.finish(); }
            }
        }).start();
    }
}
