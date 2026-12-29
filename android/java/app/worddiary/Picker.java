package app.worddiary;

import java.io.ByteArrayInputStream;
import java.net.URLEncoder;
import java.text.SimpleDateFormat;
import java.util.*;
import javax.xml.parsers.DocumentBuilderFactory;
import org.json.*;
import org.w3c.dom.*;

/* Plain Java (no Android classes) so that it can be tested on a computer. */
class Picker {
    interface Fetch { String get(String url); }
    static class Article { String url, title; boolean seen; Article(String u, String t, boolean s) { url = u; title = t; seen = s; } }

    /* The word with a meaning that was shown longest ago; never-shown words first. */
    static JSONObject pick(JSONArray words, JSONObject shown) {
        JSONObject best = null;
        for (int i = 0; i < words.length(); i++) {
            JSONObject w = words.optJSONObject(i);
            if (w == null || w.optString("meaning").trim().length() == 0) continue;
            if (best == null) { best = w; continue; }
            long a = shown.optLong(w.optString("id")), b = shown.optLong(best.optString("id"));
            if (a < b || (a == b && w.optLong("created") < best.optLong("created"))) best = w;
        }
        return best;
    }

    /* A new article (not saved in the app, not sent before), else a saved one, else null. */
    static Article article(JSONObject w, JSONArray sent, Fetch net) {
        Set<String> old = new HashSet<String>();
        JSONArray refs = w.optJSONArray("refs");
        if (refs != null) for (int i = 0; i < refs.length(); i++) old.add(refs.optJSONObject(i).optString("url"));
        for (int i = 0; i < sent.length(); i++) old.add(sent.optString(i));
        boolean bn = "bn".equals(w.optString("lang"));
        String word = w.optString("word"), q;
        try { q = URLEncoder.encode("\"" + word + "\"", "UTF-8"); } catch (Exception e) { return saved(refs); }
        Article a = news(net.get("https://news.google.com/rss/search?q=" + q + (bn ? "&hl=bn&gl=BD&ceid=BD:bn" : "&hl=en-IN&gl=IN&ceid=IN:en")), word, old);
        if (a == null) a = wiki(net.get("https://" + (bn ? "bn" : "en") + ".wikipedia.org/w/api.php?action=query&list=search&format=json&srlimit=10&srsearch=" + q), bn, old);
        return a != null ? a : saved(refs);
    }

    static Article saved(JSONArray refs) {
        JSONObject r = refs == null ? null : refs.optJSONObject(0);
        return r == null ? null : new Article(r.optString("url"), r.optString("title"), true);
    }

    static Article news(String xml, String word, Set<String> old) {
        if (xml == null) return null;
        try {
            Document d = DocumentBuilderFactory.newInstance().newDocumentBuilder().parse(new ByteArrayInputStream(xml.getBytes("UTF-8")));
            NodeList items = d.getElementsByTagName("item");
            SimpleDateFormat f = new SimpleDateFormat("EEE, dd MMM yyyy HH:mm:ss zzz", Locale.US);
            Article best = null;
            long newest = -1;
            for (int i = 0; i < items.getLength(); i++) {
                Element e = (Element) items.item(i);
                String title = text(e, "title"), url = text(e, "link");
                if (!url.startsWith("https://") || old.contains(url) || !title.toLowerCase().contains(word.toLowerCase())) continue;
                long when = 0;
                try { when = f.parse(text(e, "pubDate")).getTime(); } catch (Exception ignored) { }
                if (when > newest) { newest = when; best = new Article(url, title, false); }
            }
            return best;
        } catch (Exception e) { return null; }
    }

    static String text(Element e, String tag) {
        Node n = e.getElementsByTagName(tag).item(0);
        return n == null ? "" : n.getTextContent().trim();
    }

    static Article wiki(String json, boolean bn, Set<String> old) {
        if (json == null) return null;
        try {
            JSONArray hits = new JSONObject(json).getJSONObject("query").getJSONArray("search");
            for (int i = 0; i < hits.length(); i++) {
                JSONObject h = hits.getJSONObject(i);
                String url = "https://" + (bn ? "bn" : "en") + ".wikipedia.org/?curid=" + h.getLong("pageid");
                if (!old.contains(url)) return new Article(url, "Wikipedia: " + h.getString("title"), false);
            }
        } catch (Exception ignored) { }
        return null;
    }
}
