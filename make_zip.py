# v5_cloud.py  —  run AFTER your make_zip step:  python3 v5_cloud.py
# writes the iPhone Cloud dashboard + per-phone TikTok Pro NEW USER into ./QuestiPhone
import os

ROOT = "QuestiPhone"
F = {}

F["app/build.gradle"] = r'''plugins { id 'com.android.application' }

android {
    namespace 'com.carter.questiphone'
    compileSdk 34
    defaultConfig {
        applicationId "com.carter.questiphone"
        minSdk 24
        targetSdk 29
        versionCode 5
        versionName "5.0"
    }
    compileOptions {
        sourceCompatibility JavaVersion.VERSION_1_8
        targetCompatibility JavaVersion.VERSION_1_8
    }
    buildTypes {
        debug { minifyEnabled false }
        release { minifyEnabled false }
    }
}
'''

F["app/src/main/AndroidManifest.xml"] = r'''<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android">

    <uses-permission android:name="android.permission.INTERNET" />
    <uses-permission android:name="android.permission.REQUEST_INSTALL_PACKAGES" />
    <uses-permission android:name="android.permission.POST_NOTIFICATIONS" />

    <uses-feature android:name="android.hardware.touchscreen" android:required="false" />

    <application
        android:label="@string/app_name"
        android:icon="@drawable/ic_launcher"
        android:hardwareAccelerated="true"
        android:theme="@android:style/Theme.Material.NoActionBar">

        <activity
            android:name=".FarmActivity"
            android:exported="true"
            android:configChanges="orientation|screenSize|keyboardHidden"
            android:windowSoftInputMode="adjustResize">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>

        <activity
            android:name=".MainActivity"
            android:exported="true"
            android:configChanges="orientation|screenSize|keyboardHidden"
            android:launchMode="singleTop">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.HOME" />
                <category android:name="android.intent.category.DEFAULT" />
            </intent-filter>
        </activity>

        <activity
            android:name=".SafariActivity"
            android:exported="false"
            android:configChanges="orientation|screenSize|keyboardHidden"
            android:windowSoftInputMode="adjustResize" />

        <activity
            android:name=".FilesActivity"
            android:exported="false"
            android:configChanges="orientation|screenSize|keyboardHidden" />

        <activity
            android:name=".TikTokProActivity"
            android:exported="false"
            android:configChanges="orientation|screenSize|keyboardHidden"
            android:windowSoftInputMode="adjustResize" />

        <provider
            android:name=".FilesProvider"
            android:authorities="com.carter.questiphone.files"
            android:exported="false"
            android:grantUriPermissions="true" />
    </application>
</manifest>
'''

F["app/src/main/java/com/carter/questiphone/Farm.java"] = r'''package com.carter.questiphone;

import android.content.Context;
import android.content.SharedPreferences;

/** Farm = the Server Profile: referral / mode / region / how many iPhone clouds (1..7) are open. */
public class Farm {

    public static final int MAX_PHONES = 7;
    public static final String MODE_NEW = "new", MODE_EXIST = "existing", MODE_MIXED = "mixed";
    public static final String PREFS = "tt_farm";

    public static final String[] REGION_CODES = {"US", "CA", "UK", "AU", "DE", "FR", "BR", "JP", "MX", "IN"};
    public static final String[] REGION_NAMES = {"United States", "Canada", "United Kingdom", "Australia",
            "Germany", "France", "Brazil", "Japan", "Mexico", "India"};
    public static final String[] REGION_LANG = {"en", "en", "en", "en", "de", "fr", "pt", "ja", "es", "en"};

    public String referral = "";
    public String mode = MODE_NEW;
    public String region = "US";
    public int phones = 2;

    public static Farm load(Context c) {
        SharedPreferences sp = c.getSharedPreferences(PREFS, 0);
        Farm f = new Farm();
        f.referral = sp.getString("referral", "");
        f.mode = sp.getString("mode", MODE_NEW);
        f.region = sp.getString("region", "US");
        f.phones = Math.max(1, Math.min(MAX_PHONES, sp.getInt("phones", 2)));
        return f;
    }

    public void save(Context c) {
        phones = Math.max(1, Math.min(MAX_PHONES, phones));
        c.getSharedPreferences(PREFS, 0).edit()
                .putString("referral", referral == null ? "" : referral.trim())
                .putString("mode", mode)
                .putString("region", region)
                .putInt("phones", phones)
                .apply();
    }

    public static boolean closed(Context c, int n) {
        return c.getSharedPreferences(PREFS, 0).getBoolean("closed_" + n, false);
    }

    public static void setClosed(Context c, int n, boolean v) {
        c.getSharedPreferences(PREFS, 0).edit().putBoolean("closed_" + n, v).apply();
    }

    public String modeLabel() {
        if (MODE_EXIST.equals(mode)) return "EXISTING USERS";
        if (MODE_MIXED.equals(mode)) return "MIXED";
        return "NEW USER BOT";
    }

    /** NEW USER BOT: every phone rolls a fresh identity. MIXED: odd phones new, even phones existing. */
    public boolean newUserOnLaunch(int phone) {
        if (MODE_EXIST.equals(mode)) return false;
        if (MODE_MIXED.equals(mode)) return phone % 2 == 1;
        return true;
    }

    public static int regionIndex(String code) {
        for (int i = 0; i < REGION_CODES.length; i++) if (REGION_CODES[i].equalsIgnoreCase(code)) return i;
        return 0;
    }

    public String lang() {
        return REGION_LANG[regionIndex(region)];
    }

    /** Reads an invite code from a 9-digit code OR a referral link (digits or last path segment). */
    public static String code(String raw) {
        if (raw == null) return "";
        String t = raw.trim();
        if (t.isEmpty()) return "";
        if (t.matches("\\d{9}")) return t;
        String digits = t.replaceAll("[^0-9]", "");
        if (digits.length() == 9) return digits;
        String s = t;
        int q = s.indexOf('?');
        if (q >= 0) s = s.substring(0, q);
        int h = s.indexOf('#');
        if (h >= 0) s = s.substring(0, h);
        while (s.endsWith("/")) s = s.substring(0, s.length() - 1);
        int slash = s.lastIndexOf('/');
        if (slash >= 0 && slash < s.length() - 1) {
            String last = s.substring(slash + 1);
            if (last.matches("[A-Za-z0-9_-]{4,24}")) return last;
        }
        return "";
    }

    public static String signupUrl(Farm f, int phone) {
        String base = "https://www.tiktok.com/signup/phone-or-email/email?lang=" + f.lang();
        String c = code(f.referral);
        if (!c.isEmpty()) base += "&invite_code=" + c;
        return base + "&phone=" + phone + "&r=" + System.currentTimeMillis();
    }

    public static boolean isLink(String raw) {
        if (raw == null) return false;
        String t = raw.trim().toLowerCase();
        return t.startsWith("http://") || t.startsWith("https://") || t.startsWith("pro.tiktok.com")
                || t.startsWith("www.tiktok.com") || t.startsWith("tiktok.com");
    }

    /** Per-phone iPhone user agent so each cloud looks like its own device to the web flow. */
    public static String ua(int phone) {
        int m = 1 + ((Math.max(1, phone) - 1) % 5);
        return "Mozilla/5.0 (iPhone; CPU iPhone OS 18_" + m + " like Mac OS X) AppleWebKit/605.1.15 "
                + "(KHTML, like Gecko) Version/18." + m + " Mobile/15E148 Safari/604.1";
    }

    public static String iosVer(int phone) {
        return "18." + (1 + ((Math.max(1, phone) - 1) % 5));
    }
}
'''

F["app/src/main/java/com/carter/questiphone/Persona.java"] = r'''package com.carter.questiphone;

import android.content.Context;
import android.content.SharedPreferences;

import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;
import java.util.Random;

/** A brand-new TikTok identity per run - stored per iPhone cloud (Phone 1..7), never repeated. */
public class Persona {

    private static final String[] W1 = {"nova", "kiko", "luna", "milo", "zara", "juno", "echo", "vibe",
            "kaya", "onyx", "tomo", "riva", "dezy", "pixa", "mira", "yuki"};
    private static final String[] W2 = {"wave", "core", "snap", "lark", "mint", "flux", "glow", "beam",
            "drift", "haze", "fern", "byte", "pop", "rush", "zen", "spark"};
    private static final String PW = "ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789!@#$%&*";
    private static final String USED = "tt_used";

    public String handle, email, password, birthdayRaw, birthdayPretty, region;
    public int index, phone = 1;
    public boolean used;

    public static String prefs(int phone) {
        return "tt_pro_" + Math.max(1, Math.min(Farm.MAX_PHONES, phone));
    }

    public static Persona current(Context c, int phone) {
        SharedPreferences sp = c.getSharedPreferences(prefs(phone), 0);
        if (!sp.contains("handle")) return next(c, phone);
        Persona p = new Persona();
        p.phone = phone;
        p.handle = sp.getString("handle", "");
        p.email = sp.getString("email", "");
        p.password = sp.getString("password", "");
        p.birthdayRaw = sp.getString("bday", "1998-04-17");
        p.birthdayPretty = pretty(p.birthdayRaw);
        p.index = sp.getInt("index", 1);
        p.region = sp.getString("region", Farm.load(c).region);
        p.used = sp.getBoolean("used", false);
        return p;
    }

    public static Persona next(Context c, int phone) {
        SharedPreferences sp = c.getSharedPreferences(prefs(phone), 0);
        Random r = new Random(System.nanoTime() ^ System.currentTimeMillis() ^ (phone * 7919L));
        int idx = sp.getInt("index", 0) + 1;
        String base = sp.getString("base_local", "carter");
        String domain = sp.getString("base_domain", "gmail.com");
        String prev = sp.getString("handle", "");
        Farm f = Farm.load(c);

        Persona p = new Persona();
        p.phone = phone;
        p.index = idx;
        p.region = f.region;
        String h;
        int guard = 0;
        do {
            h = W1[r.nextInt(W1.length)] + W2[r.nextInt(W2.length)] + (10 + r.nextInt(90));
        } while (guard++ < 60 && (h.equals(prev) || taken(c, h)));
        p.handle = h;
        p.email = base + "." + h + "@" + domain;
        p.password = mkPass(r);
        int year = 1997 + r.nextInt(8);
        int month = 1 + r.nextInt(12);
        int day = 1 + r.nextInt(28);
        p.birthdayRaw = String.format(Locale.US, "%04d-%02d-%02d", year, month, day);
        p.birthdayPretty = pretty(p.birthdayRaw);
        p.used = false;
        remember(c, h);
        save(c, p);
        return p;
    }

    public static void save(Context c, Persona p) {
        c.getSharedPreferences(prefs(p.phone), 0).edit()
                .putString("handle", p.handle)
                .putString("email", p.email)
                .putString("password", p.password)
                .putString("bday", p.birthdayRaw)
                .putString("region", p.region)
                .putInt("index", p.index)
                .putBoolean("used", p.used)
                .apply();
    }

    public static void markUsed(Context c, Persona p) {
        p.used = true;
        c.getSharedPreferences(prefs(p.phone), 0).edit().putBoolean("used", true).apply();
    }

    /** Stores the real inbox as a base: "me@gmail.com" -> aliases become me.<handle>@gmail.com */
    public static void setBase(Context c, int phone, String email) {
        String t = email == null ? "" : email.trim();
        if (t.isEmpty()) return;
        int at = t.indexOf('@');
        String local = at > 0 ? t.substring(0, at) : t;
        String dom = (at > 0 && at < t.length() - 1) ? t.substring(at + 1) : "gmail.com";
        c.getSharedPreferences(prefs(phone), 0).edit()
                .putString("base_local", local)
                .putString("base_domain", dom)
                .apply();
    }

    private static boolean taken(Context c, String h) {
        String all = c.getSharedPreferences(USED, 0).getString("h", "");
        return ("," + all + ",").contains("," + h + ",");
    }

    private static void remember(Context c, String h) {
        SharedPreferences sp = c.getSharedPreferences(USED, 0);
        String all = sp.getString("h", "");
        all = (all == null || all.isEmpty()) ? h : all + "," + h;
        String[] parts = all.split(",");
        if (parts.length > 240) {
            StringBuilder sb = new StringBuilder();
            for (int i = parts.length - 240; i < parts.length; i++) {
                if (i > parts.length - 240) sb.append(',');
                sb.append(parts[i]);
            }
            all = sb.toString();
        }
        sp.edit().putString("h", all).apply();
    }

    private static String pretty(String raw) {
        try {
            Date d = new SimpleDateFormat("yyyy-MM-dd", Locale.US).parse(raw);
            return new SimpleDateFormat("MMM d, yyyy", Locale.US).format(d);
        } catch (Exception e) {
            return raw;
        }
    }

    private static String mkPass(Random r) {
        StringBuilder sb = new StringBuilder("Tt7!");
        while (sb.length() < 16) sb.append(PW.charAt(r.nextInt(PW.length())));
        char[] a = sb.toString().toCharArray();
        for (int i = a.length - 1; i > 0; i--) {
            int j = r.nextInt(i + 1);
            char t = a[i];
            a[i] = a[j];
            a[j] = t;
        }
        return new String(a);
    }
}
'''

F["app/src/main/java/com/carter/questiphone/MiniPhoneView.java"] = r'''package com.carter.questiphone;

import android.content.Context;
import android.graphics.*;
import android.view.View;

/** A live-drawn mini iPhone for the cloud list: titanium body, screen, Dynamic Island, wallpaper, apps, dock. */
public class MiniPhoneView extends View {

    private final Paint p = new Paint(Paint.ANTI_ALIAS_FLAG);
    private int phone = 1;

    private static final int[] GLYPHS = {PhoneUi.CAMERA, PhoneUi.PHOTOS, PhoneUi.MUSIC, PhoneUi.MAPS,
            PhoneUi.WEATHER, PhoneUi.NOTES, PhoneUi.CLOCK, PhoneUi.CALC, PhoneUi.TT, PhoneUi.NEWUSER,
            PhoneUi.STORE, PhoneUi.SETTINGS};
    private static final int[][] TINT = {
            {0xFFE9EBEF, 0xFFA9AFB8}, {0xFFFFFFFF, 0xFFE7E8EF}, {0xFFFF5A73, 0xFFF72B4E},
            {0xFFD6ECBF, 0xFFA9D696}, {0xFF3C8BF2, 0xFF66B6FF}, {0xFFFFFFFF, 0xFFEDEDF2},
            {0xFF232327, 0xFF0A0A0C}, {0xFF2A2A2D, 0xFF111113}, {0xFF0B0B0F, 0xFF20202A},
            {0xFFFF8A3D, 0xFFE8235E}, {0xFF2BB8FF, 0xFF0A6BFF}, {0xFFD6D9E0, 0xFF9AA1AE}};
    private static final int[] DGLYPH = {PhoneUi.PHONE, PhoneUi.MSG, PhoneUi.SAFARI, PhoneUi.TT};
    private static final int[][] DTINT = {
            {0xFF6CF06C, 0xFF16C93B}, {0xFF6BF07A, 0xFF0FD23F},
            {0xFFFFFFFF, 0xFFE6E9F0}, {0xFF0B0B0F, 0xFF20202A}};

    public MiniPhoneView(Context c) {
        super(c);
    }

    public void setPhone(int n) {
        phone = n;
        invalidate();
    }

    @Override
    protected void onDraw(Canvas cv) {
        int w = getWidth(), h = getHeight();
        if (w <= 0 || h <= 0) return;
        float d = getResources().getDisplayMetrics().density;
        float rad = w * 0.24f;

        Path body = PhoneUi.roundPath(0, 0, w, h, rad);
        p.setShader(new LinearGradient(0, 0, w, h,
                new int[]{0xFF6A6D76, 0xFF1D1E23, 0xFF3D4049, 0xFF14151A},
                new float[]{0f, 0.35f, 0.7f, 1f}, Shader.TileMode.CLAMP));
        cv.drawPath(body, p);
        p.setShader(null);

        float bez = Math.max(2f, w * 0.05f);
        Path scr = PhoneUi.roundPath(bez, bez, w - bez, h - bez, rad - bez * 0.7f);
        cv.save();
        cv.clipPath(scr);

        drawWallpaper(cv, w, h);
        drawIsland(cv, w);
        drawGrid(cv, w, h);
        drawDock(cv, w, h, bez);

        p.setShader(new LinearGradient(0, 0, w, h * 0.45f, 0x2EFFFFFF, 0x00FFFFFF, Shader.TileMode.CLAMP));
        cv.drawRect(0, 0, w, h * 0.45f, p);
        p.setShader(null);
        cv.restore();

        // side button
        p.setColor(0xFF2B2D34);
        cv.drawRoundRect(new RectF(w - 1.4f * d, h * 0.24f, w + 0.8f * d, h * 0.38f), d, d, p);

        // screen glass edge
        p.setStyle(Paint.Style.STROKE);
        p.setStrokeWidth(Math.max(1f, w * 0.012f));
        p.setColor(0x44FFFFFF);
        cv.drawPath(scr, p);
        p.setStyle(Paint.Style.FILL);
        p.setColor(0x33FFFFFF);
        cv.drawPath(body, p);
    }

    private void drawWallpaper(Canvas cv, int w, int h) {
        int[][] pal = {
                {0xFF120E36, 0xFF2C1B68, 0xFF4E2180, 0xFF1A1030, 0xAA8B5CFF},
                {0xFF071B3A, 0xFF11458C, 0xFF0A4A92, 0xFF04101F, 0xAA5FA8FF},
                {0xFF3A0B24, 0xFF8C1B52, 0xFF5E1040, 0xFF1A0610, 0xAAFF5FA2},
                {0xFF062B26, 0xFF0F7A63, 0xFF0A5647, 0xFF03130F, 0xAA3CE0B0},
                {0xFF2A1B06, 0xFF8A5A12, 0xFF5A3A0C, 0xFF120B02, 0xAAFFC24A},
                {0xFF1B0F33, 0xFF5B2CD6, 0xFF3A1F8E, 0xFF0B0718, 0xAA9B6BFF},
                {0xFF0B2A33, 0xFF12778C, 0xFF0C5566, 0xFF03161C, 0xAA4AE0F0}
        };
        int[] k = pal[(Math.max(1, phone) - 1) % 7];
        p.setShader(new LinearGradient(0, 0, w * 0.4f, h,
                new int[]{k[0], k[1], k[2], k[3]},
                new float[]{0f, 0.38f, 0.68f, 1f}, Shader.TileMode.CLAMP));
        cv.drawRect(0, 0, w, h, p);
        p.setShader(new RadialGradient(w * 0.82f, h * 0.15f, w * 0.95f,
                k[4], k[4] & 0x00FFFFFF, Shader.TileMode.CLAMP));
        cv.drawRect(0, 0, w, h, p);
        p.setShader(new RadialGradient(w * 0.1f, h * 0.72f, w * 0.85f,
                0x66FFFFFF, 0x00FFFFFF, Shader.TileMode.CLAMP));
        cv.drawRect(0, 0, w, h, p);
        p.setShader(null);
    }

    private void drawIsland(Canvas cv, int w) {
        float iw = w * 0.34f, ih = Math.max(4f, w * 0.094f);
        float l = (w - iw) / 2f, t = w * 0.07f;
        p.setColor(0xFF000000);
        cv.drawPath(PhoneUi.roundPath(l, t, l + iw, t + ih, ih / 2f), p);
        p.setColor(0xFF121A2C);
        cv.drawCircle(l + iw * 0.82f, t + ih / 2f, ih * 0.24f, p);

        p.setColor(0xFFFFFFFF);
        p.setTypeface(Typeface.create("sans-serif-medium", Typeface.BOLD));
        p.setTextSize(w * 0.10f);
        p.setTextAlign(Paint.Align.LEFT);
        cv.drawText("9:41", w * 0.075f, t + ih * 0.9f, p);

        float bw = w * 0.13f, bh = w * 0.06f;
        float bx = w - w * 0.075f - bw, by = t + ih * 0.5f - bh * 0.5f;
        p.setStyle(Paint.Style.STROKE);
        p.setStrokeWidth(Math.max(1f, w * 0.009f));
        p.setColor(0xCCFFFFFF);
        cv.drawRoundRect(new RectF(bx, by, bx + bw, by + bh), bh * 0.35f, bh * 0.35f, p);
        p.setStyle(Paint.Style.FILL);
        p.setColor(0xFFFFFFFF);
        cv.drawRoundRect(new RectF(bx + bw * 0.12f, by + bh * 0.18f, bx + bw * 0.78f, by + bh * 0.84f),
                bh * 0.2f, bh * 0.2f, p);
    }

    private void drawGrid(Canvas cv, int w, int h) {
        int cols = 4, rows = 3;
        float padX = w * 0.095f, top = h * 0.205f;
        float cell = (w - padX * 2) / cols;
        float s = cell * 0.80f;
        float gapY = h * 0.145f;
        for (int i = 0; i < cols * rows; i++) {
            int cx = i % cols, ry = i / cols;
            float x = padX + cx * cell + (cell - s) / 2f;
            float y = top + ry * gapY;
            drawIcon(cv, x, y, s, GLYPHS[i], TINT[i][0], TINT[i][1], i == 8 ? "PRO" : null);
        }
    }

    private void drawDock(Canvas cv, int w, int h, float bez) {
        float dl = w * 0.075f, dr = w - w * 0.075f, db = h - h * 0.05f, dh = h * 0.155f;
        p.setShader(null);
        p.setColor(0x3DFFFFFF);
        cv.drawPath(PhoneUi.roundPath(dl, db - dh, dr, db, dh * 0.34f), p);

        float s = dh * 0.64f;
        float cell = (dr - dl - w * 0.06f) / 4f;
        for (int i = 0; i < 4; i++) {
            float x = dl + w * 0.03f + i * cell + (cell - s) / 2f;
            float y = db - dh + (dh - s) / 2f;
            drawIcon(cv, x, y, s, DGLYPH[i], DTINT[i][0], DTINT[i][1], null);
        }

        p.setColor(0xCCFFFFFF);
        float hw = w * 0.34f, hh = Math.max(2f, h * 0.007f);
        cv.drawRoundRect(new RectF((w - hw) / 2f, h - bez - hh * 3.4f, (w + hw) / 2f, h - bez - hh * 1.4f),
                hh, hh, p);
    }

    private void drawIcon(Canvas cv, float x, float y, float s, int glyph, int c1, int c2, String badge) {
        Path sq = PhoneUi.squircle(x, y, x + s, y + s);
        Paint g = new Paint(Paint.ANTI_ALIAS_FLAG);
        g.setShader(new LinearGradient(x, y, x + s, y + s, c1, c2, Shader.TileMode.CLAMP));
        cv.drawPath(sq, g);
        g.setShader(null);
        cv.save();
        cv.clipPath(sq);
        if (glyph != 0) PhoneUi.glyph(cv, glyph, x, y, s);
        g.setShader(new LinearGradient(x, y, x, y + s * 0.5f, 0x33FFFFFF, 0x00FFFFFF, Shader.TileMode.CLAMP));
        cv.drawRect(x, y, x + s, y + s * 0.5f, g);
        cv.restore();

        if (badge != null && badge.length() > 0) {
            float bw = s * 0.56f, bh = s * 0.26f;
            float bl = x + s - bw - s * 0.06f, bt = y + s - bh - s * 0.06f;
            Paint bt2 = new Paint(Paint.ANTI_ALIAS_FLAG);
            bt2.setColor(0xFFFFC83D);
            cv.drawPath(PhoneUi.roundPath(bl, bt, bl + bw, bt + bh, bh / 2f), bt2);
            bt2.setColor(0xFF17171B);
            bt2.setTypeface(Typeface.create("sans-serif-black", Typeface.BOLD));
            bt2.setTextAlign(Paint.Align.CENTER);
            bt2.setTextSize(bh * 0.70f);
            Paint.FontMetrics fm = bt2.getFontMetrics();
            cv.drawText(badge, bl + bw / 2f, bt + bh / 2f - (fm.ascent + fm.descent) / 2f, bt2);
        }
    }
}
'''

F["app/src/main/java/com/carter/questiphone/FarmActivity.java"] = r'''package com.carter.questiphone;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.Intent;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.Bundle;
import android.text.InputType;
import android.text.TextUtils;
import android.util.TypedValue;
import android.view.Gravity;
import android.view.View;
import android.view.WindowManager;
import android.view.inputmethod.InputMethodManager;
import android.widget.EditText;
import android.widget.HorizontalScrollView;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;

/** iPhone Cloud: Server Profile (referral / mode / region / phones) + Phone 1..7, each a real iPhone shell. */
public class FarmActivity extends Activity {

    Farm farm;
    int pick = 2;
    LinearLayout list;
    TextView sub, statusChip, regionBtn, countTxt;
    TextView segNew, segExist, segMixed;
    EditText refEt;

    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        getWindow().setFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN, WindowManager.LayoutParams.FLAG_FULLSCREEN);
        getWindow().setSoftInputMode(WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE);
        getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_FULLSCREEN
                | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY);
        farm = Farm.load(this);
        pick = farm.phones;
        setContentView(build());
        refEt.setText(farm.referral);
        paintMode();
        paintRegion();
        paintPick();
        refresh();
    }

    @Override
    protected void onResume() {
        super.onResume();
        if (farm != null && list != null) refresh();
    }

    private float dp(float v) { return v * getResources().getDisplayMetrics().density; }
    private int dpi(float v) { return Math.round(dp(v)); }
    private void toast(String s) { Toast.makeText(this, s, Toast.LENGTH_SHORT).show(); }

    private GradientDrawable bg(int color, float rad) {
        GradientDrawable g = new GradientDrawable();
        g.setColor(color);
        g.setCornerRadius(dp(rad));
        return g;
    }

    private GradientDrawable bgStroke(int color, float rad, int stroke, int strokeColor) {
        GradientDrawable g = bg(color, rad);
        g.setStroke(Math.max(1, dpi(stroke)), strokeColor);
        return g;
    }

    private TextView pill(String text, int bgc, int fg, float sp, View.OnClickListener l) {
        TextView t = new TextView(this);
        t.setText(text);
        t.setTextColor(fg);
        t.setTextSize(TypedValue.COMPLEX_UNIT_DIP, sp);
        t.setTypeface(Typeface.create("sans-serif-medium", Typeface.BOLD));
        t.setGravity(Gravity.CENTER);
        t.setBackground(bg(bgc, 14));
        t.setPadding(dpi(10), 0, dpi(10), 0);
        t.setClickable(true);
        if (l != null) t.setOnClickListener(l);
        return t;
    }

    private TextView label(String s) {
        TextView t = new TextView(this);
        t.setText(s);
        t.setTextColor(0x9FB0D8FF);
        t.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 9.5f);
        t.setTypeface(Typeface.create("sans-serif-medium", Typeface.BOLD));
        t.setLetterSpacing(0.12f);
        t.setPadding(dpi(2), dpi(9), 0, dpi(4));
        return t;
    }

    private View build() {
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setBackgroundColor(0xFF06070C);
        root.setPadding(dpi(14), dpi(10), dpi(14), 0);

        LinearLayout head = new LinearLayout(this);
        head.setGravity(Gravity.CENTER_VERTICAL);
        LinearLayout hcol = new LinearLayout(this);
        hcol.setOrientation(LinearLayout.VERTICAL);
        TextView title = new TextView(this);
        title.setText("iPhone Cloud");
        title.setTextColor(0xFFFFFFFF);
        title.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 22);
        title.setTypeface(Typeface.create("sans-serif", Typeface.BOLD));
        hcol.addView(title);
        sub = new TextView(this);
        sub.setTextColor(0x99FFFFFF);
        sub.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 11);
        hcol.addView(sub);
        head.addView(hcol, new LinearLayout.LayoutParams(0, -2, 1f));

        TextView plus = pill("+ CREATE", 0xFF1E7BFF, 0xFFFFFFFF, 11, v -> addPhone());
        head.addView(plus, new LinearLayout.LayoutParams(-2, dpi(34)));
        root.addView(head);

        ScrollView sv = new ScrollView(this);
        sv.setVerticalScrollBarEnabled(false);
        sv.setFillViewport(true);
        LinearLayout body = new LinearLayout(this);
        body.setOrientation(LinearLayout.VERTICAL);
        body.setPadding(0, dpi(12), 0, dpi(24));
        sv.addView(body, new LinearLayout.LayoutParams(-1, -2));
        root.addView(sv, new LinearLayout.LayoutParams(-1, 0, 1f));

        // ---------------- SERVER PROFILE ----------------
        LinearLayout card = new LinearLayout(this);
        card.setOrientation(LinearLayout.VERTICAL);
        card.setBackground(bgStroke(0xFF0E1220, 22, 1, 0x22FFFFFF));
        card.setPadding(dpi(14), dpi(12), dpi(14), dpi(14));
        body.addView(card, new LinearLayout.LayoutParams(-1, -2));

        LinearLayout crow = new LinearLayout(this);
        crow.setGravity(Gravity.CENTER_VERTICAL);
        TextView sp = new TextView(this);
        sp.setText("SERVER PROFILE");
        sp.setTextColor(0xFF6FA9FF);
        sp.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 11);
        sp.setTypeface(Typeface.create("sans-serif-medium", Typeface.BOLD));
        sp.setLetterSpacing(0.16f);
        crow.addView(sp, new LinearLayout.LayoutParams(0, -2, 1f));
        statusChip = pill("\u25CF READY", 0x1FFFFFFF, 0xFF7CFFA6, 9.5f, null);
        crow.addView(statusChip, new LinearLayout.LayoutParams(-2, dpi(24)));
        card.addView(crow);

        TextView help = new TextView(this);
        help.setText("paste a referral link or a 9-digit invite code \u2014 either one, not both");
        help.setTextColor(0x88FFFFFF);
        help.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 11);
        help.setTypeface(Typeface.create("monospace", Typeface.NORMAL));
        help.setPadding(0, dpi(6), 0, 0);
        card.addView(help);

        card.addView(label("REFERRAL LINK OR INVITE CODE"));
        refEt = new EditText(this);
        refEt.setSingleLine(true);
        refEt.setHint("pro.tiktok.com/t/...   OR   9-digit code");
        refEt.setTextColor(0xFFFFFFFF);
        refEt.setHintTextColor(0x55FFFFFF);
        refEt.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
        refEt.setTypeface(Typeface.create("monospace", Typeface.NORMAL));
        refEt.setBackground(bgStroke(0xFF151A28, 12, 1, 0x33FFFFFF));
        refEt.setPadding(dpi(12), dpi(10), dpi(12), dpi(10));
        refEt.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_VARIATION_URI);
        card.addView(refEt, new LinearLayout.LayoutParams(-1, -2));

        card.addView(label("MODE"));
        LinearLayout seg = new LinearLayout(this);
        seg.setBackground(bg(0xFF141826, 14));
        seg.setPadding(dpi(3), dpi(3), dpi(3), dpi(3));
        segNew = pill("NEW USER BOT", 0, 0xCCFFFFFF, 10, v -> setMode(Farm.MODE_NEW));
        segExist = pill("EXISTING USERS", 0, 0xCCFFFFFF, 10, v -> setMode(Farm.MODE_EXIST));
        segMixed = pill("MIXED", 0, 0xCCFFFFFF, 10, v -> setMode(Farm.MODE_MIXED));
        seg.addView(segNew, new LinearLayout.LayoutParams(0, dpi(36), 1f));
        seg.addView(segExist, new LinearLayout.LayoutParams(0, dpi(36), 1f));
        seg.addView(segMixed, new LinearLayout.LayoutParams(0, dpi(36), 1f));
        card.addView(seg, new LinearLayout.LayoutParams(-1, -2));

        LinearLayout row = new LinearLayout(this);
        row.setOrientation(LinearLayout.HORIZONTAL);

        LinearLayout rl = new LinearLayout(this);
        rl.setOrientation(LinearLayout.VERTICAL);
        rl.addView(label("REGION"));
        regionBtn = new TextView(this);
        rl.addView(regionBtn, new LinearLayout.LayoutParams(-1, dpi(40)));
        row.addView(rl, new LinearLayout.LayoutParams(0, -2, 1f));

        LinearLayout pl = new LinearLayout(this);
        pl.setOrientation(LinearLayout.VERTICAL);
        pl.addView(label("PHONES  (MAX 7)"));
        LinearLayout step = new LinearLayout(this);
        step.setGravity(Gravity.CENTER_VERTICAL);
        TextView minus = pill("\u2212", 0xFF1E7BFF, 0xFFFFFFFF, 14, v -> bump(-1));
        step.addView(minus, new LinearLayout.LayoutParams(dpi(40), dpi(40)));
        countTxt = new TextView(this);
        countTxt.setTextColor(0xFFFFFFFF);
        countTxt.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 17);
        countTxt.setTypeface(Typeface.create("monospace", Typeface.BOLD));
        countTxt.setGravity(Gravity.CENTER);
        countTxt.setBackground(bgStroke(0xFF151A28, 12, 1, 0x33FFFFFF));
        LinearLayout.LayoutParams clp = new LinearLayout.LayoutParams(0, dpi(40), 1f);
        clp.leftMargin = dpi(6);
        clp.rightMargin = dpi(6);
        step.addView(countTxt, clp);
        TextView more = pill("+", 0xFF1E7BFF, 0xFFFFFFFF, 14, v -> bump(1));
        step.addView(more, new LinearLayout.LayoutParams(dpi(40), dpi(40)));
        pl.addView(step, new LinearLayout.LayoutParams(-1, -2));

        LinearLayout.LayoutParams plp = new LinearLayout.LayoutParams(0, -2, 1f);
        plp.leftMargin = dpi(10);
        row.addView(pl, plp);
        card.addView(row, new LinearLayout.LayoutParams(-1, -2));

        TextView gen = new TextView(this);
        gen.setText("\u25B6  GENERATE PHONES");
        gen.setTextColor(0xFFFFFFFF);
        gen.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14);
        gen.setTypeface(Typeface.create("sans-serif-medium", Typeface.BOLD));
        gen.setLetterSpacing(0.08f);
        gen.setGravity(Gravity.CENTER);
        GradientDrawable gb = new GradientDrawable(GradientDrawable.Orientation.LEFT_RIGHT,
                new int[]{0xFF2E8BFF, 0xFF0A5BD6});
        gb.setCornerRadius(dp(14));
        gen.setBackground(gb);
        gen.setClickable(true);
        gen.setOnClickListener(v -> generate());
        LinearLayout.LayoutParams glp = new LinearLayout.LayoutParams(-1, dpi(52));
        glp.topMargin = dpi(14);
        card.addView(gen, glp);

        // ---------------- INSTANCES ----------------
        TextView sec = new TextView(this);
        sec.setText("INSTANCES \u00B7 IPHONE CLOUDS (1\u20137)");
        sec.setTextColor(0x9FB0D8FF);
        sec.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 10);
        sec.setTypeface(Typeface.create("sans-serif-medium", Typeface.BOLD));
        sec.setLetterSpacing(0.14f);
        sec.setPadding(dpi(2), dpi(16), 0, dpi(8));
        body.addView(sec);

        list = new LinearLayout(this);
        list.setOrientation(LinearLayout.VERTICAL);
        body.addView(list, new LinearLayout.LayoutParams(-1, -2));

        return root;
    }

    private void paintMode() {
        paintSeg(segNew, Farm.MODE_NEW.equals(farm.mode));
        paintSeg(segExist, Farm.MODE_EXIST.equals(farm.mode));
        paintSeg(segMixed, Farm.MODE_MIXED.equals(farm.mode));
    }

    private void paintSeg(TextView t, boolean on) {
        t.setBackground(bg(on ? 0xFF1E7BFF : 0x00000000, 11));
        t.setTextColor(on ? 0xFFFFFFFF : 0xB3FFFFFF);
    }

    private void paintRegion() {
        regionBtn.setText(farm.region + "      \u25BE");
        regionBtn.setTextColor(0xFFFFFFFF);
        regionBtn.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 15);
        regionBtn.setTypeface(Typeface.create("monospace", Typeface.BOLD));
        regionBtn.setGravity(Gravity.CENTER_VERTICAL);
        regionBtn.setPadding(dpi(12), 0, dpi(12), 0);
        regionBtn.setBackground(bgStroke(0xFF151A28, 12, 1, 0x33FFFFFF));
        regionBtn.setClickable(true);
        regionBtn.setOnClickListener(v -> pickRegion());
    }

    private void paintPick() {
        countTxt.setText(String.valueOf(pick));
    }

    private void setMode(String m) {
        farm.mode = m;
        farm.save(this);
        paintMode();
        refresh();
    }

    private void bump(int d) {
        pick = Math.max(1, Math.min(Farm.MAX_PHONES, pick + d));
        if (d > 0 && pick == Farm.MAX_PHONES) toast("7 iPhone clouds is the max");
        paintPick();
    }

    private void addPhone() {
        if (farm.phones >= Farm.MAX_PHONES) {
            toast("7 iPhone clouds is the max");
            return;
        }
        farm.phones++;
        pick = farm.phones;
        farm.save(this);
        paintPick();
        refresh();
        toast("Phone " + farm.phones + " created");
    }

    private void pickRegion() {
        String[] items = new String[Farm.REGION_CODES.length];
        for (int i = 0; i < items.length; i++)
            items[i] = Farm.REGION_CODES[i] + "  \u2014  " + Farm.REGION_NAMES[i];
        new AlertDialog.Builder(this)
                .setTitle("Region")
                .setItems(items, (d, which) -> {
                    farm.region = Farm.REGION_CODES[which];
                    farm.save(this);
                    paintRegion();
                    refresh();
                    toast("Region " + farm.region + " \u00B7 signup lang=" + farm.lang());
                })
                .show();
    }

    private void hideKb() {
        try {
            InputMethodManager imm = (InputMethodManager) getSystemService(INPUT_METHOD_SERVICE);
            if (imm != null) imm.hideSoftInputFromWindow(refEt.getWindowToken(), 0);
        } catch (Exception ignored) {}
    }

    private void generate() {
        farm.referral = refEt.getText().toString().trim();
        farm.phones = pick;
        farm.save(this);
        String c = Farm.code(farm.referral);
        for (int i = 1; i <= farm.phones; i++) {
            Farm.setClosed(this, i, false);
            if (farm.newUserOnLaunch(i)) Persona.next(this, i);
            else Persona.current(this, i);
        }
        String msg = "Generated " + farm.phones + " iPhone cloud" + (farm.phones == 1 ? "" : "s");
        msg += c.isEmpty() ? " \u00B7 no invite code in the box" : " \u00B7 invite " + c;
        toast(msg);
        hideKb();
        refresh();
    }

    private void refresh() {
        int closedN = 0;
        for (int i = 1; i <= farm.phones; i++) if (Farm.closed(this, i)) closedN++;
        sub.setText((farm.phones - closedN) + " of " + Farm.MAX_PHONES + " online  \u00B7  "
                + farm.modeLabel() + "  \u00B7  " + farm.region);
        String c = Farm.code(farm.referral);
        statusChip.setText(c.isEmpty() ? "\u25CF READY" : "\u25CF INVITE " + c);
        if (list == null) return;
        list.removeAllViews();
        for (int i = 1; i <= farm.phones; i++) list.addView(phoneCard(i));
    }

    private View phoneCard(final int n) {
        boolean closed = Farm.closed(this, n);
        final Persona p = Persona.current(this, n);

        LinearLayout card = new LinearLayout(this);
        card.setGravity(Gravity.CENTER_VERTICAL);
        card.setBackground(bgStroke(0xFF0E1220, 20, 1, 0x1FFFFFFF));
        card.setPadding(dpi(10), dpi(10), dpi(12), dpi(10));
        card.setAlpha(closed ? 0.55f : 1f);
        LinearLayout.LayoutParams clp = new LinearLayout.LayoutParams(-1, -2);
        clp.bottomMargin = dpi(10);
        card.setLayoutParams(clp);

        MiniPhoneView mini = new MiniPhoneView(this);
        mini.setPhone(n);
        mini.setClickable(true);
        mini.setOnClickListener(v -> openPhone(n));
        card.addView(mini, new LinearLayout.LayoutParams(dpi(86), dpi(182)));

        LinearLayout col = new LinearLayout(this);
        col.setOrientation(LinearLayout.VERTICAL);
        LinearLayout.LayoutParams lp2 = new LinearLayout.LayoutParams(0, -2, 1f);
        lp2.leftMargin = dpi(12);

        LinearLayout top = new LinearLayout(this);
        top.setGravity(Gravity.CENTER_VERTICAL);
        TextView name = new TextView(this);
        name.setText("Phone " + n);
        name.setTextColor(0xFFFFFFFF);
        name.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 17);
        name.setTypeface(Typeface.create("sans-serif", Typeface.BOLD));
        top.addView(name, new LinearLayout.LayoutParams(0, -2, 1f));

        String st = closed ? "CLOSED" : (p.used ? "RUNNING" : "READY");
        int stc = closed ? 0x99FFFFFF : (p.used ? 0xFF7CFFA6 : 0xFFFFD36E);
        TextView chip = pill("\u25CF " + st, 0x1AFFFFFF, stc, 9, null);
        top.addView(chip, new LinearLayout.LayoutParams(-2, dpi(24)));
        col.addView(top);

        TextView meta = new TextView(this);
        meta.setText("iPhone 16 Pro \u00B7 iOS " + Farm.iosVer(n) + " \u00B7 " + farm.region + " \u00B7 "
                + (farm.newUserOnLaunch(n) ? "NEW USER BOT" : "EXISTING USER"));
        meta.setTextColor(0x88FFFFFF);
        meta.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 10);
        meta.setSingleLine(true);
        meta.setEllipsize(TextUtils.TruncateAt.END);
        meta.setPadding(0, dpi(4), 0, 0);
        col.addView(meta);

        TextView id = new TextView(this);
        id.setText("@" + p.handle + "  #" + p.index);
        id.setTextColor(0xFF9BE7FF);
        id.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12);
        id.setTypeface(Typeface.create("monospace", Typeface.NORMAL));
        id.setSingleLine(true);
        id.setEllipsize(TextUtils.TruncateAt.END);
        id.setPadding(0, dpi(2), 0, dpi(8));
        col.addView(id);

        HorizontalScrollView hs = new HorizontalScrollView(this);
        hs.setHorizontalScrollBarEnabled(false);
        LinearLayout btns = new LinearLayout(this);
        TextView open = pill("OPEN", 0xFF1E7BFF, 0xFFFFFFFF, 10, v -> openPhone(n));
        btns.addView(open, new LinearLayout.LayoutParams(-2, dpi(34)));
        TextView run = pill("TIKTOK PRO", 0xFF19D95A, 0xFF05230F, 10, v -> runTikTok(n));
        LinearLayout.LayoutParams rlp = new LinearLayout.LayoutParams(-2, dpi(34));
        rlp.leftMargin = dpi(6);
        btns.addView(run, rlp);
        TextView close = pill(closed ? "REOPEN" : "CLOSE", 0xFF232838, 0xFFFFFFFF, 10, v -> {
            Farm.setClosed(this, n, !Farm.closed(this, n));
            refresh();
        });
        LinearLayout.LayoutParams xlp = new LinearLayout.LayoutParams(-2, dpi(34));
        xlp.leftMargin = dpi(6);
        btns.addView(close, xlp);
        hs.addView(btns);
        col.addView(hs, new LinearLayout.LayoutParams(-1, -2));

        card.addView(col, lp2);
        return card;
    }

    private void openPhone(int n) {
        Intent i = new Intent(this, MainActivity.class);
        i.putExtra("phone", n);
        startActivity(i);
    }

    private void runTikTok(int n) {
        if (Farm.closed(this, n)) Farm.setClosed(this, n, false);
        Intent i = new Intent(this, TikTokProActivity.class);
        i.putExtra("phone", n);
        startActivity(i);
    }
}
'''

F["app/src/main/java/com/carter/questiphone/TikTokProActivity.java"] = r'''package com.carter.questiphone;

import android.app.Activity;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.Intent;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.net.Uri;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.provider.Settings;
import android.text.TextUtils;
import android.util.TypedValue;
import android.view.Gravity;
import android.view.View;
import android.view.WindowManager;
import android.webkit.CookieManager;
import android.webkit.WebChromeClient;
import android.webkit.WebSettings;
import android.webkit.WebStorage;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.webkit.WebViewDatabase;
import android.widget.HorizontalScrollView;
import android.widget.LinearLayout;
import android.widget.ProgressBar;
import android.widget.TextView;

/**
 * TikTok Pro on one iPhone cloud: NEW USER launch -> fresh Persona for that phone -> wipe web data
 * -> iPhone Safari signup with the farm's invite + per-phone UA -> autofill.
 */
public class TikTokProActivity extends Activity {

    static final String[] TT_PKGS = {"com.zhiliaoapp.musically", "com.ss.android.ugc.trill", "com.zhiliaoapp.musically.go"};

    final Handler h = new Handler(Looper.getMainLooper());
    int phone = 1;
    Farm farm;
    Persona p;
    boolean fresh;
    WebView web;
    TextView vHandle, vEmail, vPass, vBirth, vInvite, vChip, vStatus, vTitle;
    ProgressBar prog;

    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        getWindow().setFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN, WindowManager.LayoutParams.FLAG_FULLSCREEN);
        getWindow().setSoftInputMode(WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE);
        getWindow().getDecorView().setSystemUiVisibility(
                View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY);
        Intent it = getIntent();
        phone = Math.max(1, Math.min(Farm.MAX_PHONES, it == null ? 1 : it.getIntExtra("phone", 1)));
        farm = Farm.load(this);
        fresh = (it != null && it.getBooleanExtra("fresh", false)) || farm.newUserOnLaunch(phone);
        p = fresh ? Persona.next(this, phone) : Persona.current(this, phone);
        setContentView(build());
        bind();
        clearWeb();
        load(startUrl());
        vStatus.setText((fresh ? "New user #" : "User #") + p.index + " \u00B7 Phone " + phone
                + " \u00B7 cookies wiped \u00B7 @" + p.handle);
    }

    @Override
    protected void onDestroy() {
        h.removeCallbacksAndMessages(null);
        if (web != null) {
            web.stopLoading();
            web.destroy();
        }
        super.onDestroy();
    }

    @Override
    public void onBackPressed() {
        if (web != null && web.canGoBack()) web.goBack();
        else finish();
    }

    // ---------- UI ----------
    private float dp(float v) { return v * getResources().getDisplayMetrics().density; }
    private int dpi(float v) { return Math.round(dp(v)); }
    private LinearLayout.LayoutParams lp(int w, int h2) { return new LinearLayout.LayoutParams(w, h2); }
    private void toast(String s) { android.widget.Toast.makeText(this, s, android.widget.Toast.LENGTH_SHORT).show(); }

    private TextView pill(String text, int bg, int fg, float size) {
        TextView t = new TextView(this);
        t.setText(text);
        t.setTextColor(fg);
        t.setTextSize(TypedValue.COMPLEX_UNIT_PX, dp(size));
        t.setTypeface(Typeface.create("sans-serif-medium", Typeface.NORMAL));
        t.setGravity(Gravity.CENTER);
        GradientDrawable g = new GradientDrawable();
        g.setColor(bg);
        g.setCornerRadius(dp(18));
        t.setBackground(g);
        t.setPadding(dpi(10), dpi(4), dpi(10), dpi(4));
        t.setClickable(true);
        return t;
    }

    private TextView btn(String text, int bg, int fg, View.OnClickListener l) {
        TextView t = pill(text, bg, fg, 12);
        t.setPadding(dpi(12), dpi(7), dpi(12), dpi(7));
        t.setOnClickListener(l);
        LinearLayout.LayoutParams p2 = new LinearLayout.LayoutParams(-2, -2);
        p2.rightMargin = dpi(6);
        t.setLayoutParams(p2);
        return t;
    }

    private TextView row(LinearLayout card, String label, View.OnClickListener copy) {
        LinearLayout r = new LinearLayout(this);
        r.setGravity(Gravity.CENTER_VERTICAL);
        TextView k = new TextView(this);
        k.setText(label);
        k.setTextColor(0x88FFFFFF);
        k.setTextSize(TypedValue.COMPLEX_UNIT_PX, dp(9.5f));
        k.setTypeface(Typeface.create("sans-serif-medium", Typeface.BOLD));
        k.setLetterSpacing(0.10f);
        r.addView(k, lp(dpi(52), -2));
        TextView val = new TextView(this);
        val.setTextColor(0xFFFFFFFF);
        val.setTextSize(TypedValue.COMPLEX_UNIT_PX, dp(14));
        val.setSingleLine(true);
        val.setEllipsize(TextUtils.TruncateAt.MIDDLE);
        LinearLayout.LayoutParams vlp = lp(0, -2);
        vlp.weight = 1;
        r.addView(val, vlp);
        if (copy != null) {
            TextView c = pill("Copy", 0x1FFFFFFF, 0xCCFFFFFF, 10);
            c.setOnClickListener(copy);
            LinearLayout.LayoutParams clp = lp(-2, dpi(26));
            clp.leftMargin = dpi(6);
            r.addView(c, clp);
        }
        card.addView(r, lp(-1, dpi(36)));
        return val;
    }

    private View build() {
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setBackgroundColor(0xFF07070B);
        root.setPadding(dpi(14), dpi(10), dpi(14), 0);

        LinearLayout bar = new LinearLayout(this);
        bar.setGravity(Gravity.CENTER_VERTICAL);
        TextView back = pill("\u2039", 0x22FFFFFF, 0xFFFFFFFF, 17);
        back.setOnClickListener(v -> {
            if (web != null && web.canGoBack()) web.goBack();
            else finish();
        });
        bar.addView(back, lp(dpi(40), dpi(34)));
        vTitle = new TextView(this);
        vTitle.setText("TikTok Pro \u00B7 Phone " + phone);
        vTitle.setTextColor(0xFFFFFFFF);
        vTitle.setTextSize(TypedValue.COMPLEX_UNIT_PX, dp(17));
        vTitle.setTypeface(Typeface.create("sans-serif", Typeface.BOLD));
        LinearLayout.LayoutParams tlp = lp(0, -2);
        tlp.weight = 1;
        tlp.leftMargin = dpi(10);
        bar.addView(vTitle, tlp);
        vChip = pill("NEW USER", 0xFFFFD36E, 0xFF16161A, 10);
        vChip.setTypeface(Typeface.create("sans-serif", Typeface.BOLD));
        vChip.setOnClickListener(v -> newIdentity());
        bar.addView(vChip, lp(-2, dpi(30)));
        root.addView(bar);

        LinearLayout card = new LinearLayout(this);
        card.setOrientation(LinearLayout.VERTICAL);
        GradientDrawable cb = new GradientDrawable();
        cb.setColor(0xFF14141A);
        cb.setCornerRadius(dp(18));
        card.setBackground(cb);
        card.setPadding(dpi(12), dpi(6), dpi(12), dpi(6));
        LinearLayout.LayoutParams clp = lp(-1, -2);
        clp.topMargin = dpi(8);
        root.addView(card, clp);

        vHandle = row(card, "HANDLE", v -> copy("@" + p.handle, "Handle copied"));
        vEmail = row(card, "EMAIL", v -> copy(p.email, "Email copied"));
        vEmail.setOnLongClickListener(v -> { editBase(); return true; });
        vPass = row(card, "PASS", v -> copy(p.password, "Password copied"));
        vBirth = row(card, "BORN", null);
        vInvite = row(card, "INVITE", v -> copy(inviteText(), "Invite copied"));

        HorizontalScrollView hs = new HorizontalScrollView(this);
        hs.setHorizontalScrollBarEnabled(false);
        LinearLayout btns = new LinearLayout(this);
        btns.setPadding(0, dpi(8), 0, dpi(4));
        btns.addView(btn("Autofill", 0xFF19D95A, 0xFF05230F, v -> autofill(true)));
        btns.addView(btn("New user", 0xFF26262F, 0xFFFFFFFF, v -> newIdentity()));
        btns.addView(btn("Signup", 0xFF26262F, 0xFFFFFFFF, v -> load(Farm.signupUrl(farm, phone))));
        btns.addView(btn("Copy all", 0xFF26262F, 0xFFFFFFFF, v -> copyAll()));
        btns.addView(btn("Reset app", 0xFF26262F, 0xFFFFFFFF, v -> resetTikTokApp()));
        btns.addView(btn("TikTok app", 0xFF26262F, 0xFFFFFFFF, v -> openTikTok()));
        btns.addView(btn("Cloud", 0xFF1E7BFF, 0xFFFFFFFF, v -> startActivity(new Intent(this, FarmActivity.class))));
        hs.addView(btns);
        root.addView(hs, lp(-1, -2));

        vStatus = new TextView(this);
        vStatus.setTextColor(0x99FFFFFF);
        vStatus.setTextSize(TypedValue.COMPLEX_UNIT_PX, dp(11));
        vStatus.setSingleLine(true);
        vStatus.setEllipsize(TextUtils.TruncateAt.END);
        root.addView(vStatus, lp(-1, -2));

        prog = new ProgressBar(this, null, android.R.attr.progressBarStyleHorizontal);
        prog.setMax(100);
        LinearLayout.LayoutParams plp = lp(-1, dpi(3));
        plp.topMargin = dpi(4);
        root.addView(prog, plp);

        web = new WebView(this);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setDatabaseEnabled(true);
        s.setUserAgentString(Farm.ua(phone));
        s.setJavaScriptCanOpenWindowsAutomatically(true);
        s.setSupportMultipleWindows(false);
        s.setLoadWithOverviewMode(true);
        s.setUseWideViewPort(true);
        s.setMediaPlaybackRequiresUserGesture(true);
        s.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        CookieManager cm = CookieManager.getInstance();
        cm.setAcceptCookie(true);
        cm.setAcceptThirdPartyCookies(web, true);
        web.setBackgroundColor(0xFF0B0B10);
        web.setWebChromeClient(new WebChromeClient() {
            @Override public void onProgressChanged(WebView v, int np) {
                prog.setProgress(np);
                prog.setVisibility(np >= 100 ? View.GONE : View.VISIBLE);
            }
        });
        web.setWebViewClient(new WebViewClient() {
            @Override public void onPageFinished(WebView v, String url) {
                autofill(false);
                h.postDelayed(() -> autofill(false), 1400);
                h.postDelayed(() -> autofill(false), 3200);
            }
        });
        LinearLayout.LayoutParams wlp = new LinearLayout.LayoutParams(-1, 0, 1f);
        wlp.topMargin = dpi(6);
        root.addView(web, wlp);
        return root;
    }

    private String inviteText() {
        String c = Farm.code(farm.referral);
        if (!c.isEmpty()) return c;
        String r = farm.referral == null ? "" : farm.referral.trim();
        return r.isEmpty() ? "\u2014" : r;
    }

    private String startUrl() {
        String ref = farm.referral == null ? "" : farm.referral.trim();
        if (Farm.isLink(ref)) return ref.contains("://") ? ref : "https://" + ref;
        return Farm.signupUrl(farm, phone);
    }

    private void bind() {
        vHandle.setText("@" + p.handle);
        vEmail.setText(p.email);
        vPass.setText(p.password);
        vBirth.setText(p.birthdayPretty + " \u00B7 " + p.region);
        vInvite.setText(inviteText());
        vChip.setText((fresh ? "NEW USER #" : "USER #") + p.index + "  \u21bb");
    }

    // ---------- flow ----------
    private void load(String url) {
        if (web == null) return;
        prog.setVisibility(View.VISIBLE);
        prog.setProgress(0);
        web.loadUrl(url);
    }

    private void newIdentity() {
        fresh = true;
        p = Persona.next(this, phone);
        bind();
        clearWeb();
        load(Farm.signupUrl(farm, phone));
        vStatus.setText("New user #" + p.index + " on Phone " + phone + " \u2014 @" + p.handle + ", web data wiped");
    }

    private void clearWeb() {
        try {
            CookieManager cm = CookieManager.getInstance();
            cm.removeAllCookies(null);
            cm.flush();
            WebStorage.getInstance().deleteAllData();
            WebViewDatabase.getInstance(this).clearFormData();
            WebViewDatabase.getInstance(this).clearHttpAuthUsernamePassword();
        } catch (Throwable ignored) {}
        try {
            if (web != null) {
                web.clearCache(true);
                web.clearHistory();
                web.clearFormData();
            }
        } catch (Throwable ignored) {}
    }

    private void editBase() {
        final android.widget.EditText et = new android.widget.EditText(this);
        et.setText(p.email);
        et.setSingleLine(true);
        new android.app.AlertDialog.Builder(this)
                .setTitle("Your inbox (dot-trick base)")
                .setMessage("Aliases become <you>.<handle>@<domain>. Gmail ignores the dots, so every "
                        + "\"new user\" code lands in your one inbox. Saved per phone.")
                .setView(et)
                .setPositiveButton("Save", (d, w) -> {
                    Persona.setBase(this, phone, et.getText().toString());
                    p = Persona.next(this, phone);
                    bind();
                    clearWeb();
                    load(Farm.signupUrl(farm, phone));
                    vStatus.setText("Base updated \u2014 @" + p.handle + " \u2192 " + p.email);
                })
                .setNegativeButton("Cancel", null)
                .show();
    }

    private void autofill(boolean manual) {
        if (web == null) return;
        web.evaluateJavascript(fillJs(p.email, p.password), val -> {
            int n = 0;
            try {
                n = Integer.parseInt(val == null ? "0" : val.replace("\"", "").trim());
            } catch (Exception ignored) {}
            if (n >= 2) {
                vStatus.setText("\u2713 Email + password filled \u2014 tap Next, then read the code in " + p.email);
                if (!p.used) Persona.markUsed(this, p);
            } else if (n == 1) {
                vStatus.setText("Email filled \u2014 password box not on screen, tap Autofill again");
            } else if (manual) {
                vStatus.setText("No sign-up form yet \u2014 reach the email form, then tap Autofill");
            }
        });
    }

    private static String q(String s) {
        return "'" + s.replace("\\", "\\\\").replace("'", "\\'") + "'";
    }

    static String fillJs(String email, String pass) {
        return "(function(){var E=" + q(email) + ",P=" + q(pass) + ";"
                + "function vis(e){return !!e&&e.getClientRects().length>0&&e.offsetParent!==null;}"
                + "function set(e,v){if(!e)return false;try{var d=Object.getOwnPropertyDescriptor(Object.getPrototypeOf(e),'value');"
                + "if(d&&d.set){d.set.call(e,v);}else{e.value=v;}}catch(x){e.value=v;}"
                + "try{e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}));"
                + "e.dispatchEvent(new Event('blur',{bubbles:true}));}catch(x){}return true;}"
                + "function hint(i){return ((i.type||'')+' '+(i.name||'')+' '+(i.id||'')+' '+(i.placeholder||'')"
                + "+' '+(i.getAttribute('aria-label')||'')+' '+(i.autocomplete||'')).toLowerCase();}"
                + "var ins=[].slice.call(document.querySelectorAll('input')).filter(vis);"
                + "var e=ins.filter(function(i){return i.type!=='password'&&i.type!=='hidden'&&/mail/.test(hint(i));})[0];"
                + "if(!e){e=ins.filter(function(i){return i.type==='email'||i.type==='text'||i.type==='tel';})[0];}"
                + "var pw=ins.filter(function(i){return i.type==='password';})[0];"
                + "return (set(e,E)?1:0)+(set(pw,P)?1:0);})()";
    }

    private void resetTikTokApp() {
        for (String pk : TT_PKGS) {
            Intent i = new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.parse("package:" + pk));
            if (i.resolveActivity(getPackageManager()) != null) {
                try {
                    startActivity(i);
                    toast("TikTok \u2192 Storage \u2192 Clear storage, then log in as @" + p.handle);
                    return;
                } catch (Exception ignored) {}
            }
        }
        toast("TikTok app not installed here \u2014 the web flow is your new-user path");
    }

    private void openTikTok() {
        for (String pk : TT_PKGS) {
            Intent i = getPackageManager().getLaunchIntentForPackage(pk);
            if (i != null) {
                try { startActivity(i); return; } catch (Exception ignored) {}
            }
        }
        load("https://www.tiktok.com/foryou");
        toast("App not installed \u2014 opening tiktok.com");
    }

    private void copy(String s, String msg) {
        try {
            ClipboardManager cm = (ClipboardManager) getSystemService(CLIPBOARD_SERVICE);
            cm.setPrimaryClip(ClipData.newPlainText("tiktok", s == null ? "" : s));
            toast(msg);
        } catch (Exception e) { toast("Copy failed"); }
    }

    private void copyAll() {
        copy("phone: Phone " + phone + "\nhandle: @" + p.handle + "\nemail: " + p.email
                + "\npassword: " + p.password + "\nbirthday: " + p.birthdayPretty
                + "\nregion: " + p.region + "\ninvite: " + inviteText(), "Identity card copied");
    }
}
'''

F["README.txt"] = r'''QuestiPhone v5 - iPhone Cloud (up to 7 iPhones) + TikTok Pro NEW USER
======================================================================

LAUNCHER  FarmActivity   iPhone Cloud dashboard (Server Profile + Phone 1..7)
  SERVER PROFILE   referral link OR 9-digit invite code / MODE (NEW USER BOT, EXISTING USERS, MIXED)
                   / REGION / PHONES stepper 1..7 (hard max 7) / GENERATE PHONES
  INSTANCES        Phone 1 ... Phone 7 - each card is a live-drawn iPhone + OPEN / TIKTOK PRO / CLOSE/c
  + CREATE         adds one more cloud until 7

MainActivity    the real iPhone shell for one cloud (home screen, dock, Safari, Files, island, phone N wallpaper)
                Phone Cloud icon on the home screen goes back to the dashboard
TikTokProActivity  runs on one phone: NEW USER launches roll a fresh identity for that phone (tt_pro_<n>),
                wipe cookies + web storage, load signup with invite code + per-phone iPhone UA, autofill
Persona         per-phone handle / gmail dot-alias / 16-char password / DOB, globally de-duplicated
Farm            server profile prefs (tt_farm) + invite parser + per-phone UA / iOS version
MiniPhoneView   the mini iPhone renderer used in the cloud list

BUILD
  python3 make_zip.py      (v4 zip, if you still use it)
  python3 v5_cloud.py      (this patch - writes the files above into ./QuestiPhone)
  cd QuestiPhone && gradle assembleDebug

NOTE: MODE NEW USER BOT = new identity every launch. MIXED = odd phones new, even phones existing.
      The invite code is passed as ?invite_code=... on the signup URL (best effort on TikTok's side).
'''

def w(rel, txt):
    p = os.path.join(ROOT, *rel.split("/"))
    d = os.path.dirname(p)
    if d and not os.path.isdir(d):
        os.makedirs(d)
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(txt if txt.endswith("\n") else txt + "\n")

def patch(rel, old, new):
    p = os.path.join(ROOT, *rel.split("/"))
    if not os.path.isfile(p):
        raise SystemExit("v5: missing " + p + " (run your make_zip step first)")
    s = open(p, encoding="utf-8").read()
    if old not in s:
        raise SystemExit("v5: anchor not found in " + rel + ": " + old[:60].replace("\n", " "))
    s = s.replace(old, new, 1)
    open(p, "w", encoding="utf-8", newline="\n").write(s)

def main():
    for rel, txt in F.items():
        w(rel, txt)

    J = "app/src/main/java/com/carter/questiphone/"

    # --- MainActivity: phone number, Phone N date, cloud icon, per-phone wallpaper, dock App Store ---
    patch(J + "MainActivity.java",
          "    float builtW = -1;",
          "    float builtW = -1;\n    int phone = 1;")

    patch(J + "MainActivity.java",
          "        pm = getPackageManager();\n        buildHomeModel();",
          "        phone = getIntent() == null ? 1\n"
          "                : Math.max(1, Math.min(Farm.MAX_PHONES, getIntent().getIntExtra(\"phone\", 1)));\n"
          "        pm = getPackageManager();\n        buildHomeModel();")

    patch(J + "MainActivity.java",
          "        home.add(e(\"Refresh\", 0xFF6E6BF5, 0xFF3A34C9, PhoneUi.REFRESH, null, null, \"refresh\"));",
          "        home.add(e(\"Refresh\", 0xFF6E6BF5, 0xFF3A34C9, PhoneUi.REFRESH, null, null, \"refresh\"));\n"
          "        home.add(e(\"Phone Cloud\", 0xFF2E8BFF, 0xFF0A5BD6, PhoneUi.REFRESH, null, null, \"farm\"));")

    patch(J + "MainActivity.java",
          "        screen.addView(new Wallpaper(this), new FrameLayout.LayoutParams(-1, -1));",
          "        screen.addView(new Wallpaper(this, phone), new FrameLayout.LayoutParams(-1, -1));")

    patch(J + "MainActivity.java",
          "        Wallpaper(Context c) { super(c); }",
          "        final int variant;\n\n        Wallpaper(Context c, int v) { super(c); variant = Math.max(0, v - 1) % 7; }")

    patch(J + "MainActivity.java",
          "            Paint p = new Paint();\n"
          "            p.setShader(new LinearGradient(0, 0, 0, h,\n"
          "                    new int[]{0xFF120E36, 0xFF2C1B68, 0xFF4E2180, 0xFF1A1030},\n"
          "                    new float[]{0f, 0.36f, 0.66f, 1f}, Shader.TileMode.CLAMP));\n"
          "            cv.drawRect(0, 0, w, h, p);\n"
          "            glow(cv, w * 0.84f, h * 0.15f, w * 0.90f, 0xAA8B5CFF);\n"
          "            glow(cv, w * 0.06f, h * 0.56f, w * 0.80f, 0x88FF6B4A);",
          "            int[][] pal = {\n"
          "                    {0xFF120E36, 0xFF2C1B68, 0xFF4E2180, 0xFF1A1030, 0xAA8B5CFF, 0x88FF6B4A},\n"
          "                    {0xFF071B3A, 0xFF11458C, 0xFF0A4A92, 0xFF04101F, 0xAA5FA8FF, 0x8865E0FF},\n"
          "                    {0xFF3A0B24, 0xFF8C1B52, 0xFF5E1040, 0xFF1A0610, 0xAAFF5FA2, 0x88FF9D5C},\n"
          "                    {0xFF062B26, 0xFF0F7A63, 0xFF0A5647, 0xFF03130F, 0xAA3CE0B0, 0x88B6FF6B},\n"
          "                    {0xFF2A1B06, 0xFF8A5A12, 0xFF5A3A0C, 0xFF120B02, 0xAAFFC24A, 0x88FF7A3D},\n"
          "                    {0xFF1B0F33, 0xFF5B2CD6, 0xFF3A1F8E, 0xFF0B0718, 0xAA9B6BFF, 0x88FF6BD6},\n"
          "                    {0xFF0B2A33, 0xFF12778C, 0xFF0C5566, 0xFF03161C, 0xAA4AE0F0, 0x885CF0A0}\n"
          "            };\n"
          "            int[] k = pal[variant];\n"
          "            Paint p = new Paint();\n"
          "            p.setShader(new LinearGradient(0, 0, 0, h,\n"
          "                    new int[]{k[0], k[1], k[2], k[3]},\n"
          "                    new float[]{0f, 0.36f, 0.66f, 1f}, Shader.TileMode.CLAMP));\n"
          "            cv.drawRect(0, 0, w, h, p);\n"
          "            glow(cv, w * 0.84f, h * 0.15f, w * 0.90f, k[4]);\n"
          "            glow(cv, w * 0.06f, h * 0.56f, w * 0.80f, k[5]);")

    patch(J + "MainActivity.java",
          "            date.setText(new SimpleDateFormat(\"EEE, MMM d\", Locale.getDefault()).format(new Date()));",
          "            date.setText(\"Phone \" + phone + \"  \\u00B7  \" "
          "+ new SimpleDateFormat(\"EEE, MMM d\", Locale.getDefault()).format(new Date()));")

    patch(J + "MainActivity.java",
          "        addDock(dock, safariEntry(), dIcon);\n        addDock(dock, home.get(0), dIcon);",
          "        addDock(dock, safariEntry(), dIcon);\n"
          "        addDock(dock, e(\"App Store\", 0xFF2BB8FF, 0xFF0A6BFF, PhoneUi.STORE, null, null, \"appstore\"), dIcon);\n"
          "        addDock(dock, home.get(0), dIcon);")

    patch(J + "MainActivity.java",
          "        if (\"tiktokpro\".equals(a.special)) {\n"
          "            startActivity(new Intent(this, TikTokProActivity.class));\n"
          "            return;\n"
          "        }\n"
          "        if (\"newuser\".equals(a.special)) {\n"
          "            Persona np = Persona.next(this);\n"
          "            toast(\"New user @\" + np.handle + \" ready\");\n"
          "            startActivity(new Intent(this, TikTokProActivity.class));\n"
          "            return;\n"
          "        }",
          "        if (\"tiktokpro\".equals(a.special)) {\n"
          "            Intent ti = new Intent(this, TikTokProActivity.class);\n"
          "            ti.putExtra(\"phone\", phone);\n"
          "            startActivity(ti);\n"
          "            return;\n"
          "        }\n"
          "        if (\"newuser\".equals(a.special)) {\n"
          "            Persona np = Persona.next(this, phone);\n"
          "            toast(\"New user @\" + np.handle + \" ready on Phone \" + phone);\n"
          "            Intent ti = new Intent(this, TikTokProActivity.class);\n"
          "            ti.putExtra(\"phone\", phone);\n"
          "            ti.putExtra(\"fresh\", true);\n"
          "            startActivity(ti);\n"
          "            return;\n"
          "        }\n"
          "        if (\"farm\".equals(a.special)) {\n"
          "            startActivity(new Intent(this, FarmActivity.class));\n"
          "            return;\n"
          "        }")

    patch(J + "MainActivity.java",
          "    @Override\n    public void onBackPressed() {\n        if (page != 0) { showPage(0); return; }",
          "    @Override\n"
          "    protected void onNewIntent(Intent it) {\n"
          "        super.onNewIntent(it);\n"
          "        if (it != null && it.hasExtra(\"phone\")) {\n"
          "            int np = Math.max(1, Math.min(Farm.MAX_PHONES, it.getIntExtra(\"phone\", phone)));\n"
          "            if (np != phone) {\n"
          "                phone = np;\n"
          "                builtW = -1;\n"
          "                if (screen != null) buildScreen();\n"
          "            }\n"
          "        }\n"
          "    }\n\n"
          "    @Override\n    public void onBackPressed() {\n        if (page != 0) { showPage(0); return; }")

    # --- SafariActivity: bake the old workflow seds (download shelf) ---
    patch(J + "SafariActivity.java",
          "            pending.put(id, name);",
          "            pending.put(id, name);\n"
          "            shelfFile = null;\n"
          "            shelfName.setText(\"Downloading \" + name + \"...\");\n"
          "            shelfGo.setText(\"WAIT\");\n"
          "            shelf.setVisibility(View.VISIBLE);")
    patch(J + "SafariActivity.java",
          "            else toast(\"Download failed\");",
          "            else { toast(\"Download failed\"); shelfName.setText(\"Download failed\"); shelfGo.setText(\"WAIT\"); shelf.setVisibility(View.VISIBLE); }")

    print("v5 OK -> ./QuestiPhone  (iPhone Cloud, FarmActivity launcher, Phone 1..7, TikTok Pro NEW USER)")

if __name__ == "__main__":
    main()
