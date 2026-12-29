package app.worddiary;
import org.json.*;
public class PickerTest {
    static void check(boolean ok, String name) { System.out.println((ok ? "ok   " : "FAIL ") + name); if (!ok) System.exit(1); }
    public static void main(String[] args) throws Exception {
        JSONArray ws = new JSONArray("[{\"id\":\"a\",\"word\":\"serene\",\"meaning\":\"\",\"created\":1},{\"id\":\"b\",\"word\":\"lucid\",\"meaning\":\"clear\",\"lang\":\"en\",\"created\":2,\"refs\":[{\"url\":\"https://x/saved\",\"title\":\"Saved\"}]},{\"id\":\"c\",\"word\":\"নদী\",\"meaning\":\"m\",\"lang\":\"bn\",\"created\":3}]");
        check(Picker.pick(ws, new JSONObject()).getString("id").equals("b"), "skips words without meaning");
        check(Picker.pick(ws, new JSONObject().put("b", 5)).getString("id").equals("c"), "never-shown first");
        check(Picker.pick(ws, new JSONObject().put("b", 5).put("c", 9)).getString("id").equals("b"), "then oldest shown");
        final String rss = "<rss><channel>" + item("Lucid old", "https://x/old", "Mon, 01 Jun 2026 10:00:00 GMT") + item("A lucid new one", "https://x/new", "Tue, 01 Dec 2026 10:00:00 GMT")
            + item("Saved lucid", "https://x/saved", "Wed, 02 Dec 2026 10:00:00 GMT") + item("unrelated", "https://x/u", "Wed, 02 Dec 2026 10:00:00 GMT") + "</channel></rss>";
        Picker.Fetch net = new Picker.Fetch() { public String get(String u) { return u.contains("news.google") ? rss : "{\"query\":{\"search\":[{\"pageid\":7,\"title\":\"Lucid\"}]}}"; } };
        JSONObject w = ws.getJSONObject(1);
        check(Picker.article(w, new JSONArray(), net).url.equals("https://x/new"), "newest unsaved headline");
        check(Picker.article(w, new JSONArray().put("https://x/new"), net).url.equals("https://x/old"), "skips sent links");
        JSONArray all = new JSONArray().put("https://x/new").put("https://x/old");
        check(Picker.article(w, all, net).url.equals("https://en.wikipedia.org/?curid=7"), "then Wikipedia");
        Picker.Article s = Picker.article(w, all.put("https://en.wikipedia.org/?curid=7"), net);
        check(s.seen && s.url.equals("https://x/saved"), "falls back to saved, marked seen");
        Picker.Fetch off = new Picker.Fetch() { public String get(String u) { return null; } };
        check(Picker.article(w, new JSONArray(), off).seen && Picker.article(ws.getJSONObject(2), new JSONArray(), off) == null, "offline");
    }
    static String item(String t, String l, String d) { return "<item><title>" + t + "</title><link>" + l + "</link><pubDate>" + d + "</pubDate></item>"; }
}
