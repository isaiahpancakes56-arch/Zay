{
    "name": "TikTok Pro",
    "primaryColor": "#FF69B4",
    "rtl": false,
    "welcomeText": "Generate new users with ease",
    "screens": [
        {
            "id": "home",
            "title": "Dashboard"
        },
        {
            "id": "about",
            "title": "Features"
        }
    ],
    "items": [
        {
            "title": "User Profile",
            "subtitle": "Create realistic profiles"
        },
        {
            "title": "Content Generator",
            "subtitle": "Produce engaging videos and posts"
        }
    ]
}#!/usr/bin/env python3
# QuestiPhone v4 -> writes ./QuestiPhone/ and ./QuestiPhone-v4.zip   (run: python make_zip.py)
import os, zipfile

ROOT = "QuestiPhone"
OUT = "QuestiPhone-v4.zip"
F = {}

F["settings.gradle"] = r'''pluginManagement {
    repositories { google(); mavenCentral(); gradlePluginPortal() }
}
dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories { google(); mavenCentral() }
}
rootProject.name = "QuestiPhone"
include ':app'
'''

F["build.gradle"] = r'''plugins {
    id 'com.android.application' version '8.1.4' apply false
}
'''

F["gradle.properties"] = r'''org.gradle.jvmargs=-Xmx2048m -Dfile.encoding=UTF-8
android.useAndroidX=false
'''

F["app/build.gradle"] = r'''plugins { id 'com.android.application' }

android {
    namespace 'com.carter.questiphone'
    compileSdk 34
    defaultConfig {
        applicationId "com.carter.questiphone"
        minSdk 24
        targetSdk 29
        versionCode 4
        versionName "4.0"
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
            android:name=".MainActivity"
            android:exported="true"
            android:configChanges="orientation|screenSize|keyboardHidden"
            android:launchMode="singleTask">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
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

F["app/src/main/res/values/strings.xml"] = r'''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <string name="app_name">iPhone</string>
</resources>
'''

F["app/src/main/res/drawable/ic_launcher.xml"] = r'''<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp"
    android:height="108dp"
    android:viewportWidth="108"
    android:viewportHeight="108">
    <path android:fillColor="#2A1259"
        android:pathData="M22,4 L86,4 A18,18 0 0 1 104,22 L104,86 A18,18 0 0 1 86,104 L22,104 A18,18 0 0 1 4,86 L4,22 A18,18 0 0 1 22,4 Z" />
    <path android:fillColor="#5B2CD6"
        android:pathData="M22,4 L86,4 A18,18 0 0 1 104,22 L104,44 C70,62 38,62 4,44 L4,22 A18,18 0 0 1 22,4 Z" />
    <path android:fillColor="#0B0B14"
        android:pathData="M34,16 L74,16 A14,14 0 0 1 88,30 L88,78 A14,14 0 0 1 74,92 L34,92 A14,14 0 0 1 20,78 L20,30 A14,14 0 0 1 34,16 Z" />
    <path android:fillColor="#000000"
        android:pathData="M46,22 L62,22 A5,5 0 0 1 62,32 L46,32 A5,5 0 0 1 46,22 Z" />
    <path android:fillColor="#25F4EE"
        android:pathData="M42,54 A6,6 0 1 0 48,60 L48,42 L60,42 L60,48 L52,48 L52,66 A8,8 0 1 1 42,52 Z" />
</vector>
'''

F["README.txt"] = r'''QuestiPhone v4 — real iPhone shell for Meta Quest 2
====================================================

WHAT'S INSIDE
  MainActivity      home screen (icons, pages, search, dock) + HEAD-launcher support
  SafariActivity    real browser: URL bar, PC/desktop mode, 3 download paths (HTTP, blob:, data:)
  FilesActivity     Files app: list downloads, INSTALL apk / open any file, delete
  FilesProvider     content:// bridge so the Quest installer can read the APK
  Apk               install apk / open any file
  TikTokProActivity new-user signup run for TikTok (fresh cookies, iPhone UA, autofill)
  Persona           new identity each tap (handle, gmail dot-alias, strong password, DOB)

BUILD
  1) Unzip -> QuestiPhone-v4.zip -> folder "QuestiPhone"
  2) Android Studio: File > Open > QuestiPhone  (let it sync)
  3) Build > Build > Build APK(s)  ->  app/build/outputs/apk/debug/app-debug.apk

  If sync complains about AGP/Gradle on an older Android Studio:
    - open build.gradle and change 8.1.4 to the AGP version your Studio offers
    - or let Studio "use Gradle from: bundled" / create the wrapper

INSTALL ON QUEST 2
  1) Quest phone app: enable Developer Mode; in the headset: Settings > Developer > allow installs
  2) adb install -r app-debug.apk   (or drag the apk into SideQuest)
  3) In the headset the app is under Unknown Sources > iPhone
     (it can also be picked as the HOME app if you want full launcher replacement)

FIRST APK DOWNLOAD
  Safari > download an .apk > shelf shows INSTALL > Quest asks once to allow
  "install unknown apps" for iPhone > back > tap INSTALL again. After that it is one tap.

TARGET
  compileSdk 34, minSdk 24, targetSdk 29 (keeps legacy storage + full app visibility on Quest).
  No AndroidX, no third-party libraries.
'''

F["app/src/main/java/com/carter/questiphone/PhoneUi.java"] = r'''package com.carter.questiphone;

import android.content.Context;
import android.graphics.*;
import android.view.View;

/** Shared iPhone look helpers: squircle paths, dp, and all hand-drawn iOS-style glyphs. */
public class PhoneUi {

    public static final int PHONE = 1, MSG = 2, SAFARI = 3, CAMERA = 4, PHOTOS = 5, MUSIC = 6,
            TT = 7, STORE = 8, MAPS = 9, WEATHER = 10, NOTES = 11, CLOCK = 12, CALC = 13,
            FILES = 14, SETTINGS = 15, YT = 16, FOLDER = 17, NEWUSER = 18, REFRESH = 19;

    public static float dp(Context c, float v) {
        return v * c.getResources().getDisplayMetrics().density;
    }

    public static int dpi(Context c, float v) {
        return Math.round(dp(c, v));
    }

    /** Continuous-curvature rounded rect (the iPhone squircle). */
    public static Path roundPath(float l, float t, float r, float b, float rad) {
        float w = r - l, h = b - t;
        rad = Math.min(rad, Math.min(w, h) / 2f);
        float g = rad * 0.45f;
        Path p = new Path();
        p.moveTo(l + rad, t);
        p.lineTo(r - rad, t);
        p.cubicTo(r - g, t, r, t + g, r, t + rad);
        p.lineTo(r, b - rad);
        p.cubicTo(r, b - g, r - g, b, r - rad, b);
        p.lineTo(l + rad, b);
        p.cubicTo(l + g, b, l, b - g, l, b - rad);
        p.lineTo(l, t + rad);
        p.cubicTo(l, t + g, l + g, t, l + rad, t);
        p.close();
        return p;
    }

    /** App-icon squircle for a square box. */
    public static Path squircle(float l, float t, float r, float b) {
        float s = Math.min(r - l, b - t);
        return roundPath(l, t, r, b, s * 0.225f);
    }

    private static Paint fill(int c) {
        Paint p = new Paint(Paint.ANTI_ALIAS_FLAG);
        p.setStyle(Paint.Style.FILL);
        p.setColor(c);
        return p;
    }

    private static Paint line(int c, float w) {
        Paint p = fill(c);
        p.setStyle(Paint.Style.STROKE);
        p.setStrokeWidth(w);
        p.setStrokeCap(Paint.Cap.ROUND);
        p.setStrokeJoin(Paint.Join.ROUND);
        return p;
    }

    private static void rr(Canvas cv, Paint p, float l, float t, float r, float b, float rad) {
        cv.drawRoundRect(new RectF(l, t, r, b), rad, rad, p);
    }

    /** Draws a glyph in a 100x100 unit box placed at (x,y) with side s. */
    public static void glyph(Canvas cv, int type, float x, float y, float s) {
        cv.save();
        cv.translate(x, y);
        cv.scale(s / 100f, s / 100f);
        Paint W = fill(0xFFFFFFFF);
        switch (type) {

            case PHONE: {
                Paint st = line(0xFFFFFFFF, 16);
                Path path = new Path();
                path.moveTo(30, 27);
                path.quadTo(64, 31, 73, 71);
                cv.drawPath(path, st);
                cv.drawCircle(30, 27, 13, W);
                cv.drawCircle(73, 71, 13, W);
                break;
            }

            case MSG: {
                rr(cv, W, 14, 20, 86, 72, 22);
                Path tail = new Path();
                tail.moveTo(28, 64);
                tail.lineTo(25, 86);
                tail.lineTo(48, 70);
                tail.close();
                cv.drawPath(tail, W);
                Paint dot = fill(0xFF1FCB44);
                cv.drawCircle(34, 46, 5.5f, dot);
                cv.drawCircle(50, 46, 5.5f, dot);
                cv.drawCircle(66, 46, 5.5f, dot);
                break;
            }

            case SAFARI: {
                cv.drawCircle(50, 50, 36, fill(0xFF1C8BFF));
                cv.drawCircle(50, 50, 36, line(0xFFFFFFFF, 7));
                Paint tk = line(0x99FFFFFF, 2f);
                for (int i = 0; i < 8; i++) {
                    cv.save();
                    cv.rotate(i * 45, 50, 50);
                    cv.drawLine(50, 17, 50, 23, tk);
                    cv.restore();
                }
                cv.save();
                cv.rotate(45, 50, 50);
                Path red = new Path();
                red.moveTo(50, 22); red.lineTo(59, 50); red.lineTo(41, 50); red.close();
                cv.drawPath(red, fill(0xFFFF3B30));
                Path grey = new Path();
                grey.moveTo(50, 78); grey.lineTo(59, 50); grey.lineTo(41, 50); grey.close();
                cv.drawPath(grey, fill(0xFFE9E9EE));
                cv.restore();
                cv.drawCircle(50, 50, 3.5f, fill(0xFFFFFFFF));
                break;
            }

            case CAMERA: {
                Paint body = fill(0xFF2C2C2E);
                rr(cv, body, 33, 20, 57, 38, 7);
                rr(cv, body, 13, 30, 87, 78, 12);
                cv.drawCircle(50, 54, 19, fill(0xFF5A5A60));
                cv.drawCircle(50, 54, 13, fill(0xFF1B1B1D));
                cv.drawCircle(44, 48, 4, fill(0x55FFFFFF));
                cv.drawCircle(77, 40, 4, fill(0xFFFFD60A));
                break;
            }

            case PHOTOS: {
                int[] cols = {0xFFF7C600, 0xFFF59E1B, 0xFFEE4B4B, 0xFFE5487F,
                        0xFF9B51E0, 0xFF2F80ED, 0xFF27C1A9, 0xFF6FCF3B};
                for (int i = 0; i < 8; i++) {
                    cv.save();
                    cv.rotate(i * 45, 50, 50);
                    Paint pt = fill(cols[i]);
                    pt.setAlpha(225);
                    cv.drawOval(new RectF(40, 8, 60, 50), pt);
                    cv.restore();
                }
                cv.drawCircle(50, 50, 9, W);
                break;
            }

            case MUSIC: {
                cv.drawOval(new RectF(24, 62, 50, 88), W);
                rr(cv, W, 43, 26, 53, 76, 5);
                cv.drawOval(new RectF(60, 56, 86, 82), W);
                rr(cv, W, 79, 18, 89, 70, 5);
                Path beam = new Path();
                beam.moveTo(43, 22); beam.lineTo(89, 12); beam.lineTo(89, 30); beam.lineTo(43, 40);
                beam.close();
                cv.drawPath(beam, W);
                break;
            }

            case TT: {
                ttNote(cv, fill(0xFF25F4EE), -3.2f, -2.2f);
                ttNote(cv, fill(0xFFFE2C55), 3.2f, 2.2f);
                ttNote(cv, W, 0, 0);
                break;
            }

            case STORE: {
                Paint st = line(0xFFFFFFFF, 11);
                cv.drawLine(24, 76, 50, 30, st);
                cv.drawLine(76, 76, 50, 30, st);
                cv.drawLine(33, 60, 67, 60, st);
                break;
            }

            case MAPS: {
                cv.drawCircle(12, 90, 26, fill(0xFF6EC6F2));
                Path rd = new Path();
                rd.moveTo(-4, 80);
                rd.cubicTo(30, 66, 52, 40, 104, 18);
                cv.drawPath(rd, line(0xFFFFFFFF, 10));
                cv.drawPath(rd, line(0xFFFFD60A, 3));
                Paint pin = fill(0xFFFF3B30);
                cv.drawCircle(58, 42, 15, pin);
                Path pt = new Path();
                pt.moveTo(44, 50); pt.lineTo(50, 74); pt.lineTo(72, 50); pt.close();
                cv.drawPath(pt, pin);
                cv.drawCircle(58, 42, 6, W);
                break;
            }

            case WEATHER: {
                cv.drawCircle(62, 34, 16, fill(0xFFFFD60A));
                cv.drawCircle(38, 56, 15, W);
                cv.drawCircle(54, 48, 19, W);
                cv.drawCircle(68, 58, 13, W);
                rr(cv, W, 24, 56, 82, 70, 7);
                break;
            }

            case NOTES: {
                cv.drawRect(0, 0, 100, 30, fill(0xFFFFD60A));
                Paint ln = fill(0xFFD0D4DC);
                rr(cv, ln, 14, 44, 86, 48, 2);
                rr(cv, ln, 14, 58, 86, 62, 2);
                rr(cv, ln, 14, 72, 86, 76, 2);
                break;
            }

            case CLOCK: {
                cv.drawCircle(50, 50, 40, W);
                Paint tk = line(0xFF1C1C1E, 2.4f);
                for (int i = 0; i < 12; i++) {
                    cv.save();
                    cv.rotate(i * 30, 50, 50);
                    cv.drawLine(50, 16, 50, 23, tk);
                    cv.restore();
                }
                cv.save(); cv.rotate(304, 50, 50); cv.drawLine(50, 50, 50, 30, line(0xFF1C1C1E, 6)); cv.restore();
                cv.save(); cv.rotate(54, 50, 50); cv.drawLine(50, 50, 50, 20, line(0xFF1C1C1E, 4)); cv.restore();
                cv.save(); cv.rotate(222, 50, 50); cv.drawLine(50, 58, 50, 18, line(0xFFFF3B30, 2)); cv.restore();
                cv.drawCircle(50, 50, 4, fill(0xFF1C1C1E));
                break;
            }

            case CALC: {
                Paint g = fill(0xFF9A9AA0);
                Paint gd = fill(0xFF5C5C62);
                Paint o = fill(0xFFFF9F0A);
                for (int r = 0; r < 4; r++) {
                    for (int c = 0; c < 3; c++) {
                        float x = 12 + c * 20, y = 14 + r * 19;
                        rr(cv, r == 0 ? gd : g, x, y, x + 15, y + 14, 4);
                    }
                    rr(cv, o, 72, 14 + r * 19, 87, 28 + r * 19, 4);
                }
                break;
            }

            case FILES: {
                Paint tab = fill(0xFF4DA3FF);
                rr(cv, tab, 16, 24, 52, 44, 7);
                Paint body = fill(0xFF2F80ED);
                rr(cv, body, 16, 34, 84, 80, 8);
                break;
            }

            case SETTINGS: {
                Paint tooth = fill(0xFFE9ECF2);
                for (int i = 0; i < 8; i++) {
                    cv.save();
                    cv.rotate(i * 45, 50, 50);
                    rr(cv, tooth, 44, 5, 56, 22, 4);
                    cv.restore();
                }
                cv.drawCircle(50, 50, 32, tooth);
                cv.drawCircle(50, 50, 32, line(0xFFB4BAC6, 3));
                cv.drawCircle(50, 50, 26, line(0xFFC6CBD5, 4));
                cv.drawCircle(50, 50, 13, fill(0xFF6E7480));
                break;
            }

            case YT: {
                Paint red = fill(0xFFFF0033);
                rr(cv, red, 14, 28, 86, 72, 18);
                Path tri = new Path();
                tri.moveTo(42, 39); tri.lineTo(42, 61); tri.lineTo(64, 50); tri.close();
                cv.drawPath(tri, W);
                break;
            }

            case FOLDER: {
                int[] cs = {0xFFFF9F0A, 0xFF34C759, 0xFF0A84FF, 0xFFFF375F, 0xFFBF5AF2,
                        0xFFFFD60A, 0xFF64D2FF, 0xFF30D158, 0xFFFF453A};
                for (int i = 0; i < 9; i++) {
                    float x = 15 + (i % 3) * 24, y = 15 + (i / 3) * 24;
                    rr(cv, fill(cs[i]), x, y, x + 20, y + 20, 6);
                }
                break;
            }

            case NEWUSER: {
                cv.drawCircle(42, 32, 13, W);
                rr(cv, W, 22, 52, 62, 92, 20);
                rr(cv, W, 72, 18, 80, 50, 4);
                rr(cv, W, 58, 30, 94, 38, 4);
                break;
            }

            case REFRESH: {
                cv.drawArc(new RectF(24, 24, 76, 76), -70, 285, false, line(0xFFFFFFFF, 10));
                Path ar = new Path();
                ar.moveTo(70, 8); ar.lineTo(86, 32); ar.lineTo(58, 36); ar.close();
                cv.drawPath(ar, W);
                break;
            }
        }
        cv.restore();
    }

    private static void ttNote(Canvas cv, Paint p, float dx, float dy) {
        cv.save();
        cv.translate(dx, dy);
        Path u = new Path();
        u.setFillType(Path.FillType.WINDING);
        u.addCircle(36, 66, 17, Path.Direction.CW);
        u.addRoundRect(new RectF(45, 20, 61, 66), 6, 6, Path.Direction.CW);
        u.moveTo(60, 22);
        u.cubicTo(62, 40, 70, 48, 82, 50);
        u.lineTo(82, 66);
        u.cubicTo(64, 64, 56, 54, 56, 40);
        u.close();
        cv.drawPath(u, p);
        cv.restore();
    }
}
'''

F["app/src/main/java/com/carter/questiphone/IconView.java"] = r'''package com.carter.questiphone;

import android.content.Context;
import android.graphics.*;
import android.graphics.drawable.Drawable;
import android.view.View;

/** One iOS squircle icon: gradient fill, gloss, hand-drawn glyph or a real app icon, optional PRO badge. */
public class IconView extends View {

    private final Paint p = new Paint(Paint.ANTI_ALIAS_FLAG);
    private int c1 = 0xFF3A3A44, c2 = 0xFF1E1E26, glyph = 0;
    private String badge;
    private Drawable photo;

    public IconView(Context c) {
        super(c);
    }

    public void setup(int top, int bottom, int glyphType, String badgeText, Drawable realIcon) {
        c1 = top; c2 = bottom; glyph = glyphType; badge = badgeText; photo = realIcon;
        invalidate();
    }

    @Override
    protected void onDraw(Canvas cv) {
        int w = getWidth(), h = getHeight();
        if (w == 0 || h == 0) return;
        Path sp = PhoneUi.squircle(0, 0, w, h);

        p.setShader(new LinearGradient(0, 0, w, h, c1, c2, Shader.TileMode.CLAMP));
        p.setStyle(Paint.Style.FILL);
        cv.drawPath(sp, p);

        if (photo != null) {
            cv.save();
            cv.clipPath(sp);
            photo.setBounds(0, 0, w, h);
            photo.draw(cv);
            cv.restore();
        } else {
            cv.save();
            cv.clipPath(sp);
            p.setShader(new LinearGradient(0, 0, 0, h * 0.55f, 0x3DFFFFFF, 0x00FFFFFF, Shader.TileMode.CLAMP));
            cv.drawRect(0, 0, w, h * 0.55f, p);
            p.setShader(new LinearGradient(0, h * 0.6f, 0, h, 0x00000000, 0x2E000000, Shader.TileMode.CLAMP));
            cv.drawRect(0, h * 0.6f, w, h, p);
            cv.restore();
            if (glyph != 0) PhoneUi.glyph(cv, glyph, 0, 0, w);
        }

        p.setShader(null);
        p.setStyle(Paint.Style.STROKE);
        p.setStrokeWidth(Math.max(1f, w * 0.013f));
        p.setColor(0x33FFFFFF);
        cv.drawPath(sp, p);

        if (badge != null) drawBadge(cv, w, h);
    }

    private void drawBadge(Canvas cv, int w, int h) {
        float bw = w * 0.46f, bh = Math.max(h * 0.15f, w * 0.15f);
        float l = w - bw - w * 0.07f, t = h - bh - h * 0.07f;
        Paint g = new Paint(Paint.ANTI_ALIAS_FLAG);
        g.setShader(new LinearGradient(l, t, l + bw, t + bh,
                new int[]{0xFFFFE082, 0xFFFFA726}, null, Shader.TileMode.CLAMP));
        cv.drawPath(PhoneUi.roundPath(l, t, l + bw, t + bh, bh / 2f), g);

        Paint tx = new Paint(Paint.ANTI_ALIAS_FLAG);
        tx.setColor(0xFF17171B);
        tx.setTypeface(Typeface.create("sans-serif-black", Typeface.BOLD));
        tx.setFakeBoldText(true);
        tx.setTextAlign(Paint.Align.CENTER);
        tx.setTextSize(bh * 0.66f);
        Paint.FontMetrics fm = tx.getFontMetrics();
        cv.drawText(badge, l + bw / 2f, t + bh / 2f - (fm.ascent + fm.descent) / 2f, tx);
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

/** Generates and stores a brand-new TikTok identity (handle, Gmail dot-alias, strong password, DOB). */
public class Persona {

    private static final String PREFS = "tt_pro";
    private static final String[] W1 = {"nova", "kiko", "luna", "milo", "zara", "juno", "echo", "vibe",
            "kaya", "onyx", "tomo", "riva", "dezy", "pixa", "mira", "yuki"};
    private static final String[] W2 = {"wave", "core", "snap", "lark", "mint", "flux", "glow", "beam",
            "drift", "haze", "fern", "byte", "pop", "rush", "zen", "spark"};
    private static final String PW = "ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789!@#$%&*";

    public String handle, email, password, birthdayRaw, birthdayPretty;
    public int index;

    public static Persona current(Context c) {
        SharedPreferences sp = c.getSharedPreferences(PREFS, 0);
        if (!sp.contains("handle")) return next(c);
        Persona p = new Persona();
        p.handle = sp.getString("handle", "");
        p.email = sp.getString("email", "");
        p.password = sp.getString("password", "");
        p.birthdayRaw = sp.getString("bday", "1998-04-17");
        p.birthdayPretty = pretty(p.birthdayRaw);
        p.index = sp.getInt("index", 1);
        return p;
    }

    public static Persona next(Context c) {
        SharedPreferences sp = c.getSharedPreferences(PREFS, 0);
        Random r = new Random(System.nanoTime() ^ System.currentTimeMillis());
        int idx = sp.getInt("index", 0) + 1;
        String base = sp.getString("base_local", "carter");
        String domain = sp.getString("base_domain", "gmail.com");
        String prev = sp.getString("handle", "");

        Persona p = new Persona();
        p.index = idx;
        String h;
        do {
            h = W1[r.nextInt(W1.length)] + W2[r.nextInt(W2.length)] + (10 + r.nextInt(90));
        } while (h.equals(prev));
        p.handle = h;
        p.email = base + "." + h + "@" + domain;
        p.password = mkPass(r);
        int year = 1997 + r.nextInt(8);
        int month = 1 + r.nextInt(12);
        int day = 1 + r.nextInt(28);
        p.birthdayRaw = String.format(Locale.US, "%04d-%02d-%02d", year, month, day);
        p.birthdayPretty = pretty(p.birthdayRaw);

        sp.edit()
                .putString("handle", p.handle)
                .putString("email", p.email)
                .putString("password", p.password)
                .putString("bday", p.birthdayRaw)
                .putInt("index", idx)
                .apply();
        return p;
    }

    /** Stores the real inbox as a base: "me@gmail.com" -> aliases become me.<handle>@gmail.com */
    public static void setBase(Context c, String email) {
        String t = email == null ? "" : email.trim();
        if (t.isEmpty()) return;
        int at = t.indexOf('@');
        String local = at > 0 ? t.substring(0, at) : t;
        String dom = (at > 0 && at < t.length() - 1) ? t.substring(at + 1) : "gmail.com";
        c.getSharedPreferences(PREFS, 0).edit()
                .putString("base_local", local)
                .putString("base_domain", dom)
                .apply();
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

F["app/src/main/java/com/carter/questiphone/FilesProvider.java"] = r'''package com.carter.questiphone;

import android.content.ContentProvider;
import android.content.ContentValues;
import android.content.Context;
import android.database.Cursor;
import android.database.MatrixCursor;
import android.net.Uri;
import android.os.ParcelFileDescriptor;
import android.provider.OpenableColumns;
import android.webkit.MimeTypeMap;

import java.io.File;
import java.io.FileNotFoundException;

public class FilesProvider extends ContentProvider {

    public static final String AUTH = "com.carter.questiphone.files";

    public static File dir(Context c) {
        File d = new File(c.getExternalFilesDir(null), "iPhone");
        if (!d.exists()) d.mkdirs();
        return d;
    }

    public static Uri uriFor(File f) {
        return new Uri.Builder().scheme("content").authority(AUTH)
                .appendPath("f").appendPath(f.getName()).build();
    }

    @Override public boolean onCreate() { return true; }

    private File resolve(Uri u) {
        String n = u.getLastPathSegment();
        if (n == null || n.isEmpty() || n.contains("/") || n.contains("\\") || n.startsWith(".")) return null;
        File f = new File(dir(getContext()), n);
        return f.exists() ? f : null;
    }

    @Override
    public ParcelFileDescriptor openFile(Uri u, String mode) throws FileNotFoundException {
        File f = resolve(u);
        if (f == null) throw new FileNotFoundException("missing " + u);
        return ParcelFileDescriptor.open(f, ParcelFileDescriptor.MODE_READ_ONLY);
    }

    @Override
    public String getType(Uri u) {
        String n = u.getLastPathSegment();
        if (n == null) return "application/octet-stream";
        if (n.toLowerCase().endsWith(".apk")) return "application/vnd.android.package-archive";
        String ext = MimeTypeMap.getFileExtensionFromUrl(n);
        String t = ext == null ? null : MimeTypeMap.getSingleton().getMimeTypeFromExtension(ext.toLowerCase());
        return t == null ? "application/octet-stream" : t;
    }

    @Override
    public Cursor query(Uri u, String[] proj, String sel, String[] args, String sort) {
        File f = resolve(u);
        if (f == null) return null;
        MatrixCursor mc = new MatrixCursor(new String[]{OpenableColumns.DISPLAY_NAME, OpenableColumns.SIZE});
        mc.addRow(new Object[]{f.getName(), f.length()});
        return mc;
    }

    @Override public Uri insert(Uri u, ContentValues v) { return null; }
    @Override public int delete(Uri u, String s, String[] a) { return 0; }
    @Override public int update(Uri u, ContentValues v, String s, String[] a) { return 0; }
}
'''

F["app/src/main/java/com/carter/questiphone/Apk.java"] = r'''package com.carter.questiphone;

import android.content.Context;
import android.content.Intent;
import android.net.Uri;
import android.os.Build;
import android.provider.Settings;
import android.webkit.MimeTypeMap;
import android.widget.Toast;

import java.io.File;
import java.util.Locale;

public class Apk {

    public static String mime(File f) {
        String n = f.getName().toLowerCase(Locale.US);
        if (n.endsWith(".apk")) return "application/vnd.android.package-archive";
        String ext = MimeTypeMap.getFileExtensionFromUrl(n);
        String t = ext == null ? null : MimeTypeMap.getSingleton().getMimeTypeFromExtension(ext);
        if (t == null && n.endsWith(".zip")) t = "application/zip";
        return t == null ? "*/*" : t;
    }

    public static void open(Context c, File f) {
        if (f.getName().toLowerCase(Locale.US).endsWith(".apk")) { install(c, f); return; }
        Intent i = new Intent(Intent.ACTION_VIEW);
        i.setDataAndType(FilesProvider.uriFor(f), mime(f));
        i.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION | Intent.FLAG_ACTIVITY_NEW_TASK);
        try { c.startActivity(i); }
        catch (Exception e) { Toast.makeText(c, "No app on this headset can open " + f.getName(), Toast.LENGTH_SHORT).show(); }
    }

    public static void install(Context c, File f) {
        if (Build.VERSION.SDK_INT >= 26 && !c.getPackageManager().canRequestPackageInstalls()) {
            try {
                Intent s = new Intent(Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES,
                        Uri.parse("package:" + c.getPackageName()));
                s.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                c.startActivity(s);
                Toast.makeText(c, "Turn ON \u201cAllow from this source\u201d, go back, then tap INSTALL again",
                        Toast.LENGTH_LONG).show();
            } catch (Exception ex) {
                Toast.makeText(c, "Allow installs for iPhone in system Settings", Toast.LENGTH_LONG).show();
            }
            return;
        }
        Intent i = new Intent(Intent.ACTION_VIEW);
        i.setDataAndType(FilesProvider.uriFor(f), "application/vnd.android.package-archive");
        i.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION | Intent.FLAG_ACTIVITY_NEW_TASK);
        try { c.startActivity(i); }
        catch (Exception e) { Toast.makeText(c, "Installer: " + e.getMessage(), Toast.LENGTH_SHORT).show(); }
    }
}
'''

F["app/src/main/java/com/carter/questiphone/FilesActivity.java"] = r'''package com.carter.questiphone;

import android.app.Activity;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.Bundle;
import android.text.format.Formatter;
import android.util.TypedValue;
import android.view.Gravity;
import android.view.View;
import android.view.WindowManager;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;

import java.io.File;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Locale;

public class FilesActivity extends Activity {

    LinearLayout list;
    TextView title;

    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        getWindow().setFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN, WindowManager.LayoutParams.FLAG_FULLSCREEN);
        getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_FULLSCREEN
                | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY);

        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setBackgroundColor(0xFF0A0A10);
        root.setPadding(dpi(14), dpi(12), dpi(14), 0);

        LinearLayout bar = new LinearLayout(this);
        bar.setGravity(Gravity.CENTER_VERTICAL);
        TextView back = chip("\u2039", 0x22FFFFFF, 0xFFFFFFFF, 20);
        back.setOnClickListener(v -> finish());
        bar.addView(back, new LinearLayout.LayoutParams(dpi(40), dpi(38)));
        title = new TextView(this);
        title.setTextColor(0xFFFFFFFF);
        title.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 20);
        title.setTypeface(Typeface.create("sans-serif", Typeface.BOLD));
        LinearLayout.LayoutParams tlp = new LinearLayout.LayoutParams(0, -2, 1f);
        tlp.leftMargin = dpi(10);
        bar.addView(title, tlp);
        TextView refresh = chip("\u21bb", 0x22FFFFFF, 0xFFFFFFFF, 18);
        refresh.setOnClickListener(v -> fill());
        bar.addView(refresh, new LinearLayout.LayoutParams(dpi(40), dpi(38)));
        root.addView(bar);

        TextView hint = new TextView(this);
        hint.setText("Everything you downloaded lives here. Tap an APK to install it.");
        hint.setTextColor(0x88FFFFFF);
        hint.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 12);
        hint.setPadding(0, dpi(8), 0, dpi(8));
        root.addView(hint);

        ScrollView sv = new ScrollView(this);
        sv.setVerticalScrollBarEnabled(false);
        list = new LinearLayout(this);
        list.setOrientation(LinearLayout.VERTICAL);
        sv.addView(list);
        root.addView(sv, new LinearLayout.LayoutParams(-1, 0, 1f));

        setContentView(root);
        fill();
    }

    private float dp(float v) { return v * getResources().getDisplayMetrics().density; }
    private int dpi(float v) { return Math.round(dp(v)); }

    private GradientDrawable bg(int color, float rad) {
        GradientDrawable g = new GradientDrawable();
        g.setColor(color);
        g.setCornerRadius(dp(rad));
        return g;
    }

    private TextView chip(String text, int bgc, int fg, float sp) {
        TextView t = new TextView(this);
        t.setText(text);
        t.setTextColor(fg);
        t.setTextSize(TypedValue.COMPLEX_UNIT_DIP, sp);
        t.setGravity(Gravity.CENTER);
        t.setBackground(bg(bgc, 18));
        t.setClickable(true);
        return t;
    }

    private void fill() {
        list.removeAllViews();
        File d = FilesProvider.dir(this);
        File[] fs = d.listFiles();
        ArrayList<File> files = new ArrayList<>();
        if (fs != null) for (File f : fs) if (f.isFile() && !f.getName().endsWith(".part")) files.add(f);
        Collections.sort(files, (a, b2) -> Long.compare(b2.lastModified(), a.lastModified()));
        title.setText("Files \u00b7 " + files.size());

        if (files.isEmpty()) {
            TextView none = new TextView(this);
            none.setText("No downloads yet.\nOpen Safari, download anything, and it shows up here.");
            none.setTextColor(0x88FFFFFF);
            none.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14);
            none.setGravity(Gravity.CENTER);
            none.setPadding(0, dpi(30), 0, 0);
            list.addView(none);
            return;
        }

        for (final File f : files) {
            LinearLayout row = new LinearLayout(this);
            row.setGravity(Gravity.CENTER_VERTICAL);
            row.setBackground(bg(0xFF15151C, 16));
            row.setPadding(dpi(12), dpi(10), dpi(10), dpi(10));
            LinearLayout.LayoutParams rlp = new LinearLayout.LayoutParams(-1, -2);
            rlp.bottomMargin = dpi(8);
            row.setLayoutParams(rlp);

            String ln = f.getName().toLowerCase(Locale.US);
            boolean apk = ln.endsWith(".apk");
            boolean img = ln.matches(".*\\.(png|jpg|jpeg|webp|gif|bmp)$");
            TextView ico = chip(apk ? "APK" : img ? "IMG" : "FILE",
                    apk ? 0xFF19D95A : 0xFF2C2C38, apk ? 0xFF05230F : 0xFFFFFFFF, 11);
            row.addView(ico, new LinearLayout.LayoutParams(dpi(46), dpi(46)));

            LinearLayout col = new LinearLayout(this);
            col.setOrientation(LinearLayout.VERTICAL);
            TextView name = new TextView(this);
            name.setText(f.getName());
            name.setTextColor(0xFFFFFFFF);
            name.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14);
            name.setSingleLine(true);
            name.setEllipsize(android.text.TextUtils.TruncateAt.MIDDLE);
            col.addView(name);
            TextView meta = new TextView(this);
            meta.setText(Formatter.formatShortFileSize(this, f.length()));
            meta.setTextColor(0x88FFFFFF);
            meta.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 11);
            col.addView(meta);
            LinearLayout.LayoutParams clp = new LinearLayout.LayoutParams(0, -2, 1f);
            clp.leftMargin = dpi(10);
            row.addView(col, clp);

            TextView go = chip(apk ? "INSTALL" : "OPEN", apk ? 0xFF19D95A : 0xFF27364D, apk ? 0xFF05230F : 0xFF54A4FF, 11);
            go.setOnClickListener(v -> Apk.open(this, f));
            LinearLayout.LayoutParams glp = new LinearLayout.LayoutParams(-2, dpi(34));
            glp.leftMargin = dpi(6);
            row.addView(go, glp);

            TextView del = chip("\u2715", 0xFF2C2C38, 0xFFFF6B6B, 13);
            del.setOnClickListener(v -> {
                if (f.delete()) { Toast.makeText(this, "Deleted", Toast.LENGTH_SHORT).show(); fill(); }
                else Toast.makeText(this, "Delete failed", Toast.LENGTH_SHORT).show();
            });
            LinearLayout.LayoutParams dlp = new LinearLayout.LayoutParams(dpi(34), dpi(34));
            dlp.leftMargin = dpi(6);
            row.addView(del, dlp);

            list.addView(row);
        }
    }
}
'''

F["app/src/main/java/com/carter/questiphone/SafariActivity.java"] = r'''package com.carter.questiphone;

import android.app.Activity;
import android.app.DownloadManager;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.net.Uri;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.text.InputType;
import android.text.TextUtils;
import android.util.Base64;
import android.util.TypedValue;
import android.view.Gravity;
import android.view.View;
import android.view.WindowManager;
import android.view.inputmethod.EditorInfo;
import android.view.inputmethod.InputMethodManager;
import android.webkit.CookieManager;
import android.webkit.JavascriptInterface;
import android.webkit.WebChromeClient;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ProgressBar;
import android.widget.TextView;
import android.widget.Toast;

import java.io.File;
import java.io.FileOutputStream;
import java.io.OutputStream;
import java.util.HashMap;
import java.util.Locale;
import java.util.Map;
import java.util.regex.Pattern;

public class SafariActivity extends Activity {

    public static final String APK_STORE = "https://m.apkpure.com/";
    static final String UA_PHONE = "Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 "
            + "(KHTML, like Gecko) Version/18.1 Mobile/15E148 Safari/604.1";
    static final String UA_DESK = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
            + "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36";

    final Handler h = new Handler(Looper.getMainLooper());
    final Map<Long, String> pending = new HashMap<>();
    WebView web;
    EditText urlBar;
    ProgressBar prog;
    TextView deskBtn, shelfName, shelfGo;
    LinearLayout shelf;
    File shelfFile;
    boolean desktop = false, recv = false;

    final BroadcastReceiver dlDone = new BroadcastReceiver() {
        @Override public void onReceive(Context c, Intent i) {
            long id = i.getLongExtra(DownloadManager.EXTRA_DOWNLOAD_ID, -1);
            String name = pending.remove(id);
            if (name == null) return;
            File f = new File(FilesProvider.dir(SafariActivity.this), name);
            if (!f.exists()) f = newest(name);
            if (f != null && f.exists()) onSaved(f);
            else toast("Download failed");
        }
    };

    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        getWindow().setFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN, WindowManager.LayoutParams.FLAG_FULLSCREEN);
        getWindow().setSoftInputMode(WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE);
        getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_FULLSCREEN
                | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY);
        setContentView(buildUi());

        try {
            registerReceiver(dlDone, new IntentFilter(DownloadManager.ACTION_DOWNLOAD_COMPLETE));
            recv = true;
        } catch (Exception ignored) {}

        String start = getIntent() == null ? null : getIntent().getStringExtra("url");
        if (start != null && start.length() > 0) load(normalize(start));
        else showHome();
    }

    @Override protected void onDestroy() {
        if (recv) { try { unregisterReceiver(dlDone); } catch (Exception ignored) {} }
        if (web != null) { web.stopLoading(); web.destroy(); }
        h.removeCallbacksAndMessages(null);
        super.onDestroy();
    }

    @Override public void onBackPressed() {
        if (web != null && web.canGoBack()) web.goBack(); else super.onBackPressed();
    }

    // ---------- helpers ----------
    private float dp(float v) { return v * getResources().getDisplayMetrics().density; }
    private int dpi(float v) { return Math.round(dp(v)); }
    private void toast(String s) { Toast.makeText(this, s, Toast.LENGTH_SHORT).show(); }

    private GradientDrawable bg(int color, float rad) {
        GradientDrawable g = new GradientDrawable();
        g.setColor(color);
        g.setCornerRadius(dp(rad));
        return g;
    }

    private LinearLayout.LayoutParams lps(int w, int h2, int leftMargin) {
        LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(w, h2);
        p.leftMargin = leftMargin;
        return p;
    }

    private TextView chip(String text, int bgc, int fg, float sp, View.OnClickListener l) {
        TextView t = new TextView(this);
        t.setText(text);
        t.setTextColor(fg);
        t.setTextSize(TypedValue.COMPLEX_UNIT_DIP, sp);
        t.setTypeface(Typeface.create("sans-serif-medium", Typeface.BOLD));
        t.setGravity(Gravity.CENTER);
        t.setBackground(bg(bgc, 18));
        t.setPadding(dpi(10), 0, dpi(10), 0);
        t.setClickable(true);
        if (l != null) t.setOnClickListener(l);
        return t;
    }

    private void hideKb() {
        try {
            InputMethodManager imm = (InputMethodManager) getSystemService(INPUT_METHOD_SERVICE);
            if (imm != null) imm.hideSoftInputFromWindow(urlBar.getWindowToken(), 0);
        } catch (Exception ignored) {}
    }

    // ---------- UI ----------
    private View buildUi() {
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setBackgroundColor(0xFF0A0A10);
        root.setPadding(dpi(10), dpi(8), dpi(10), dpi(8));

        LinearLayout top = new LinearLayout(this);
        top.setGravity(Gravity.CENTER_VERTICAL);

        TextView back = chip("\u2039", 0x22FFFFFF, 0xFFFFFFFF, 20, v -> {
            if (web != null && web.canGoBack()) web.goBack(); else finish();
        });
        top.addView(back, lps(dpi(38), dpi(38), 0));

        TextView fwd = chip("\u203a", 0x22FFFFFF, 0xFFFFFFFF, 20, v -> {
            if (web != null && web.canGoForward()) web.goForward();
        });
        top.addView(fwd, lps(dpi(38), dpi(38), dpi(4)));

        urlBar = new EditText(this);
        urlBar.setSingleLine(true);
        urlBar.setTextColor(0xFFFFFFFF);
        urlBar.setHintTextColor(0x77FFFFFF);
        urlBar.setHint("Search or URL");
        urlBar.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 14);
        urlBar.setBackground(bg(0xFF1B1B25, 16));
        urlBar.setPadding(dpi(12), 0, dpi(12), 0);
        urlBar.setImeOptions(EditorInfo.IME_ACTION_GO);
        urlBar.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_VARIATION_URI);
        urlBar.setOnEditorActionListener((v, actionId, ev) -> {
            load(normalize(urlBar.getText().toString()));
            urlBar.clearFocus();
            hideKb();
            return true;
        });
        LinearLayout.LayoutParams ulp = new LinearLayout.LayoutParams(0, dpi(40), 1f);
        ulp.leftMargin = dpi(4);
        top.addView(urlBar, ulp);

        TextView go = chip("GO", 0xFF0A84FF, 0xFFFFFFFF, 12, v -> {
            load(normalize(urlBar.getText().toString()));
            hideKb();
        });
        top.addView(go, lps(-2, dpi(38), dpi(4)));

        deskBtn = chip("PC", 0x22FFFFFF, 0xFFFFFFFF, 12, v -> toggleDesktop());
        top.addView(deskBtn, lps(-2, dpi(38), dpi(4)));

        TextView filesBtn = chip("Files", 0x22FFFFFF, 0xFFFFFFFF, 12,
                v -> startActivity(new Intent(this, FilesActivity.class)));
        top.addView(filesBtn, lps(-2, dpi(38), dpi(4)));

        root.addView(top);

        prog = new ProgressBar(this, null, android.R.attr.progressBarStyleHorizontal);
        prog.setMax(100);
        LinearLayout.LayoutParams plp = new LinearLayout.LayoutParams(-1, dpi(3));
        plp.topMargin = dpi(4);
        root.addView(prog, plp);

        web = new WebView(this);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setDatabaseEnabled(true);
        s.setAllowFileAccess(true);
        s.setAllowContentAccess(true);
        s.setLoadWithOverviewMode(true);
        s.setUseWideViewPort(true);
        s.setSupportZoom(true);
        s.setBuiltInZoomControls(true);
        s.setDisplayZoomControls(false);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setJavaScriptCanOpenWindowsAutomatically(true);
        s.setUserAgentString(UA_PHONE);
        s.setMixedContentMode(WebSettings.MIXED_CONTENT_COMPATIBILITY_MODE);
        CookieManager cm = CookieManager.getInstance();
        cm.setAcceptCookie(true);
        cm.setAcceptThirdPartyCookies(web, true);

        web.setBackgroundColor(0xFF0A0A10);
        web.addJavascriptInterface(new Bridge(), "IPhone");
        web.setWebChromeClient(new WebChromeClient() {
            @Override public void onProgressChanged(WebView v, int np) {
                prog.setProgress(np);
                prog.setVisibility(np >= 100 ? View.GONE : View.VISIBLE);
            }
        });
        web.setWebViewClient(new WebViewClient() {
            @Override public void onPageFinished(WebView v, String url) {
                if (url != null && !url.startsWith("https://iphone.home")) urlBar.setText(url);
                v.evaluateJavascript(HOOK, null);
            }
        });
        web.setDownloadListener((url, ua, cd, mime, len) -> {
            if (url == null || url.startsWith("blob:") || url.startsWith("data:")) return;
            enqueue(url, nameFrom(url, cd, mime));
        });

        LinearLayout.LayoutParams wlp = new LinearLayout.LayoutParams(-1, 0, 1f);
        wlp.topMargin = dpi(4);
        root.addView(web, wlp);

        // download shelf
        shelf = new LinearLayout(this);
        shelf.setGravity(Gravity.CENTER_VERTICAL);
        shelf.setBackground(bg(0xFF16161F, 16));
        shelf.setPadding(dpi(12), dpi(6), dpi(8), dpi(6));
        shelf.setVisibility(View.GONE);
        shelfName = new TextView(this);
        shelfName.setTextColor(0xFFFFFFFF);
        shelfName.setTextSize(TypedValue.COMPLEX_UNIT_DIP, 13);
        shelfName.setSingleLine(true);
        shelfName.setEllipsize(TextUtils.TruncateAt.MIDDLE);
        shelf.addView(shelfName, new LinearLayout.LayoutParams(0, -2, 1f));
        shelfGo = chip("OPEN", 0xFF19D95A, 0xFF05230F, 11, v -> {
            if (shelfFile != null && shelfFile.exists()) Apk.open(this, shelfFile);
        });
        shelf.addView(shelfGo, lps(-2, dpi(34), dpi(6)));
        TextView sx = chip("\u2715", 0xFF2C2C38, 0xFFFFFFFF, 12, v -> shelf.setVisibility(View.GONE));
        shelf.addView(sx, lps(dpi(34), dpi(34), dpi(4)));
        LinearLayout.LayoutParams slp = new LinearLayout.LayoutParams(-1, -2);
        slp.topMargin = dpi(6);
        root.addView(shelf, slp);

        return root;
    }

    // ---------- navigation ----------
    private void showHome() {
        web.loadDataWithBaseURL("https://iphone.home/", HOME_HTML, "text/html", "utf-8", null);
    }

    private void load(String u) {
        prog.setVisibility(View.VISIBLE);
        prog.setProgress(5);
        web.loadUrl(u);
    }

    private String normalize(String raw) {
        String t = raw == null ? "" : raw.trim();
        if (t.isEmpty()) return "https://www.google.com/";
        if (t.startsWith("https://iphone.home")) return t;
        if (t.contains("://")) return t;
        try {
            if (Pattern.matches("[a-zA-Z0-9-]+(\\.[a-zA-Z0-9-]+)+(:\\d+)?(/.*)?", t) || t.startsWith("localhost"))
                return "https://" + t;
            return "https://www.google.com/search?q=" + Uri.encode(t);
        } catch (Exception e) { return "https://www.google.com/search?q=" + t; }
    }

    private void toggleDesktop() {
        desktop = !desktop;
        web.getSettings().setUserAgentString(desktop ? UA_DESK : UA_PHONE);
        deskBtn.setText(desktop ? "PC \u2713" : "PC");
        deskBtn.setTextColor(desktop ? 0xFF05230F : 0xFFFFFFFF);
        deskBtn.setBackground(bg(desktop ? 0xFF19D95A : 0x22FFFFFF, 18));
        web.reload();
        toast(desktop ? "Desktop site on \u2014 pinch to zoom" : "Mobile site on");
    }

    // ---------- downloads ----------
    static String safeName(String n) {
        n = n == null ? "" : n.trim();
        int q = n.indexOf('?'); if (q >= 0) n = n.substring(0, q);
        int hh = n.indexOf('#'); if (hh >= 0) n = n.substring(0, hh);
        n = n.replaceAll("[\\\\/:*?\"<>|\\s]+", "_");
        if (n.isEmpty()) n = "download.bin";
        if (n.length() > 80) n = n.substring(n.length() - 80);
        return n;
    }

    private String uniqueName(String n) {
        File d = FilesProvider.dir(this);
        if (!new File(d, n).exists()) return n;
        int dot = n.lastIndexOf('.');
        String base = dot > 0 ? n.substring(0, dot) : n;
        String ext = dot > 0 ? n.substring(dot) : "";
        for (int i = 2; i < 500; i++) {
            String c = base + "-" + i + ext;
            if (!new File(d, c).exists()) return c;
        }
        return base + "-" + System.currentTimeMillis() + ext;
    }

    private String nameFrom(String url, String cd, String mime) {
        String n = null;
        if (cd != null) {
            for (String p : cd.split(";")) {
                p = p.trim();
                if (p.toLowerCase(Locale.US).startsWith("filename=")) {
                    n = p.substring(9).trim().replace("\"", "");
                }
            }
        }
        if (n == null || n.isEmpty()) {
            try {
                String path = Uri.parse(url).getLastPathSegment();
                if (path != null) n = Uri.decode(path);
            } catch (Exception ignored) {}
        }
        n = safeName(n);
        if (!n.contains(".") && mime != null) {
            if (mime.contains("android.package")) n += ".apk";
            else if (mime.contains("zip")) n += ".zip";
        }
        return uniqueName(n);
    }

    private void enqueue(String url, String name) {
        try {
            DownloadManager dm = (DownloadManager) getSystemService(DOWNLOAD_SERVICE);
            if (dm == null) throw new Exception("no download manager");
            DownloadManager.Request rq = new DownloadManager.Request(Uri.parse(url));
            rq.setTitle(name);
            rq.setDescription("iPhone download");
            rq.setNotificationVisibility(DownloadManager.Request.VISIBILITY_VISIBLE_NOTIFY_COMPLETED);
            rq.setDestinationInExternalFilesDir(this, null, "iPhone/" + name);
            try {
                String ck = CookieManager.getInstance().getCookie(url);
                if (ck != null && ck.length() > 0) rq.addRequestHeader("Cookie", ck);
            } catch (Exception ignored) {}
            rq.addRequestHeader("User-Agent", desktop ? UA_DESK : UA_PHONE);
            long id = dm.enqueue(rq);
            pending.put(id, name);
            toast("Downloading " + name + " \u2026");
        } catch (Exception e) {
            toast("Download failed: " + e.getMessage());
        }
    }

    private File newest(String name) {
        File[] fs = FilesProvider.dir(this).listFiles();
        if (fs == null) return null;
        File best = null;
        for (File f : fs) {
            if (!f.getName().startsWith(name) || f.getName().endsWith(".part")) continue;
            if (best == null || f.lastModified() > best.lastModified()) best = f;
        }
        return best;
    }

    private void onSaved(File f) {
        if (f == null || !f.exists()) return;
        shelfFile = f;
        boolean apk = f.getName().toLowerCase(Locale.US).endsWith(".apk");
        shelfName.setText(f.getName());
        shelfGo.setText(apk ? "INSTALL" : "OPEN");
        shelf.setVisibility(View.VISIBLE);
        if (apk) {
            toast("Downloaded \u2014 opening installer");
            Apk.install(this, f);
        } else {
            toast("Saved to Files");
        }
    }

    // JS -> Android bridge (called on WebView's JavaBridge thread)
    class Bridge {
        OutputStream out;
        File part;
        String finalName;

        @JavascriptInterface public void toast(String msg) { h.post(() -> SafariActivity.this.toast(msg)); }

        @JavascriptInterface public void url(String href, String name) {
            h.post(() -> {
                if (href != null && (href.startsWith("http://") || href.startsWith("https://")))
                    enqueue(href, uniqueName(safeName(name)));
            });
        }

        @JavascriptInterface public void begin(String name, String mime) {
            try {
                finalName = uniqueName(safeName(name));
                part = new File(FilesProvider.dir(SafariActivity.this), finalName + ".part");
                out = new FileOutputStream(part);
            } catch (Exception e) { out = null; part = null; }
        }

        @JavascriptInterface public void chunk(String b64) {
            try { if (out != null && b64 != null) out.write(Base64.decode(b64, Base64.DEFAULT)); }
            catch (Exception ignored) {}
        }

        @JavascriptInterface public void end() {
            try { if (out != null) { out.flush(); out.close(); } } catch (Exception ignored) {}
            out = null;
            final File src = part;
            final File dst = src == null ? null : new File(FilesProvider.dir(SafariActivity.this), finalName);
            part = null;
            h.post(() -> {
                if (src != null && dst != null && src.exists()) {
                    if (dst.exists()) dst.delete();
                    if (src.renameTo(dst)) onSaved(dst); else onSaved(src);
                }
            });
        }
    }

    // ---------- injected page hook (blob:/data: downloads + download links) ----------
    static final String HOOK =
            "(function(){if(window.__ipHook)return;window.__ipHook=1;"
            + "function nm(a,href){"
            + "var d=a&&a.getAttribute&&a.getAttribute('download');if(d)return d;"
            + "try{var u=new URL(href,location.href);var p=decodeURIComponent(u.pathname.split('/').pop()||'');if(p)return p;}catch(e){}"
            + "return 'download.bin';}"
            + "function grab(href,name){"
            + "try{IPhone.toast('Fetching '+name+'\\u2026');}catch(e){}"
            + "fetch(href,{credentials:'include'}).then(function(r){return r.blob();}).then(function(b){"
            + "var fr=new FileReader();"
            + "fr.onload=function(){"
            + "var s=String(fr.result);var i=s.indexOf(',');var b64=i>=0?s.substring(i+1):s;"
            + "var N=393216;IPhone.begin(name,b.mime||'');"
            + "for(var p=0;p<b64.length;p+=N){IPhone.chunk(b64.substring(p,p+N));}"
            + "IPhone.end();"
            + "};"
            + "fr.onerror=function(){IPhone.toast('Could not read file');};"
            + "fr.readAsDataURL(b);"
            + "}).catch(function(e){IPhone.toast('Fetch failed: '+e);});"
            + "}"
            + "var RX=/\\.(apk|apks|xapk|zip|rar|7z|obb|iso|exe|msi|dmg|ipa|pdf|mp3|wav|mp4|mkv|docx?|xlsx?|pptx?|epub|torrent|json|csv|txt)([?#]|$)/i;"
            + "document.addEventListener('click',function(ev){"
            + "var t=ev.target;var a=t&&t.closest?t.closest('a'):null;if(!a)return;"
            + "var href=a.href||'';"
            + "if(href.indexOf('blob:')===0||href.indexOf('data:')===0){ev.preventDefault();ev.stopPropagation();grab(href,nm(a,href));return;}"
            + "if(/^https?:/i.test(href)&&(a.hasAttribute('download')||RX.test(href))){ev.preventDefault();ev.stopPropagation();IPhone.url(href,nm(a,href));}"
            + "},true);"
            + "})();";

    // ---------- Safari start page ----------
    static String tile(String label, String letter, String color, String url) {
        return "<a class=t href='" + url + "'><div class=i style='background:" + color + "'>"
                + letter + "</div>" + label + "</a>";
    }

    static final String HOME_HTML =
            "<!doctype html><html><head><meta name='viewport' content='width=device-width,initial-scale=1'>"
            + "<style>*{box-sizing:border-box}body{margin:0;background:linear-gradient(180deg,#0b1026,#1c1050 45%,#09090f);color:#fff;font-family:-apple-system,Roboto,sans-serif}"
            + ".h{padding:22px 18px 4px}.h h1{margin:0;font-size:26px}.sub{color:#b9b6d8;font-size:13px;margin-top:6px}"
            + "form{padding:12px 18px 4px;display:flex;gap:8px}input{flex:1;padding:12px 14px;border-radius:12px;border:0;background:#ffffff22;color:#fff;font-size:15px;outline:none}"
            + "button{padding:12px 16px;border-radius:12px;border:0;background:#0a84ff;color:#fff;font-weight:700}"
            + ".sec{padding:16px 18px 2px;color:#b9b6d8;font-size:11px;letter-spacing:.12em;font-weight:700;text-transform:uppercase}"
            + ".grid{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;padding:10px 18px 8px}"
            + "a.t{display:block;text-decoration:none;color:#fff;text-align:center;font-size:11px;line-height:1.25}"
            + ".i{height:62px;border-radius:16px;display:flex;align-items:center;justify-content:center;font-size:24px;font-weight:800;margin-bottom:6px;box-shadow:0 6px 16px rgba(0,0,0,.35)}"
            + ".foot{padding:18px;color:#8f8cb0;font-size:12px;line-height:1.5}</style></head><body>"
            + "<div class=h><h1>Safari</h1><div class=sub>Downloads &amp; APKs land in Files \u2014 install straight from the shelf under the page.</div></div>"
            + "<form onsubmit='location.href=\"https://www.google.com/search?q=\"+encodeURIComponent(this.q.value);return false'>"
            + "<input name=q placeholder='Search the web'><button>Go</button></form>"
            + "<div class=sec>Web</div><div class=grid>"
            + tile("Google", "G", "#4285f4", "https://www.google.com/")
            + tile("YouTube", "\u25b6", "#ff0033", "https://www.youtube.com/")
            + tile("Discord", "D", "#5865f2", "https://discord.com/app")
            + tile("Reddit", "r/", "#ff4500", "https://www.reddit.com/")
            + tile("X", "X", "#111111", "https://x.com/")
            + tile("TikTok", "\u266a", "#161823", "https://www.tiktok.com/")
            + tile("Twitch", "T", "#9146ff", "https://www.twitch.tv/")
            + tile("Instagram", "IG", "#e1306c", "https://www.instagram.com/")
            + "</div><div class=sec>PC &amp; cloud</div><div class=grid>"
            + tile("Photopea", "P", "#18a497", "https://www.photopea.com/")
            + tile("Figma", "F", "#a259ff", "https://www.figma.com/")
            + tile("Drive", "\u25b2", "#0f9d58", "https://drive.google.com/")
            + tile("Dropbox", "DB", "#0061ff", "https://www.dropbox.com/")
            + tile("Office", "O", "#d83b01", "https://www.office.com/")
            + tile("Excalidraw", "E", "#6965db", "https://excalidraw.com/")
            + tile("Pixlr", "Px", "#0c8aff", "https://pixlr.com/editor/")
            + tile("Archive", "IA", "#333333", "https://archive.org/")
            + "</div><div class=sec>APKs &amp; games</div><div class=grid>"
            + tile("APKPure", "AP", "#19d95a", "https://m.apkpure.com/")
            + tile("APKMirror", "AM", "#3ddc84", "https://www.apkmirror.com/")
            + tile("APKCombo", "AC", "#ff6d00", "https://apkcombo.com/")
            + tile("Uptodown", "UP", "#0b84ff", "https://uptodown.com/android")
            + tile("F-Droid", "FD", "#1976d2", "https://f-droid.org/")
            + tile("GitHub", "GH", "#24292f", "https://github.com/")
            + tile("itch.io", "it", "#fa5c5c", "https://itch.io/")
            + tile("SideQuest", "SQ", "#7b61ff", "https://sidequestvr.com/")
            + "</div><div class=foot>Tip: tap <b>PC</b> in the top bar for desktop versions of sites. "
            + "The first APK install asks \u201cAllow installs from this source?\u201d once \u2014 after that INSTALL goes straight to the installer.</div>"
            + "</body></html>";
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
 * New-user registration run for TikTok Pro:
 * generate identity -> wipe web data (fresh device) -> load iPhone-Safari signup -> autofill email + password.
 */
public class TikTokProActivity extends Activity {

    static final String SIGNUP = "https://www.tiktok.com/signup/phone-or-email/email?lang=en";
    static final String UA = "Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 "
            + "(KHTML, like Gecko) Version/18.1 Mobile/15E148 Safari/604.1";
    static final String[] TT_PKGS = {"com.zhiliaoapp.musically", "com.ss.android.ugc.trill", "com.zhiliaoapp.musically.go"};

    final Handler h = new Handler(Looper.getMainLooper());
    Persona p;
    WebView web;
    TextView vHandle, vEmail, vPass, vBirth, vChip, vStatus;
    ProgressBar prog;

    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        getWindow().setFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN, WindowManager.LayoutParams.FLAG_FULLSCREEN);
        getWindow().setSoftInputMode(WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE);
        getWindow().getDecorView().setSystemUiVisibility(
                View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY);
        p = Persona.current(this);
        setContentView(build());
        bind();
        clearWeb();
        load(SIGNUP);
        vStatus.setText("Fresh session \u2014 cookies wiped, signing up as @" + p.handle);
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
        TextView title = new TextView(this);
        title.setText("TikTok Pro");
        title.setTextColor(0xFFFFFFFF);
        title.setTextSize(TypedValue.COMPLEX_UNIT_PX, dp(18));
        title.setTypeface(Typeface.create("sans-serif", Typeface.BOLD));
        LinearLayout.LayoutParams tlp = lp(0, -2);
        tlp.weight = 1;
        tlp.leftMargin = dpi(10);
        bar.addView(title, tlp);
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

        HorizontalScrollView hs = new HorizontalScrollView(this);
        hs.setHorizontalScrollBarEnabled(false);
        LinearLayout btns = new LinearLayout(this);
        btns.setPadding(0, dpi(8), 0, dpi(4));
        btns.addView(btn("Autofill", 0xFF19D95A, 0xFF05230F, v -> autofill(true)));
        btns.addView(btn("New user", 0xFF26262F, 0xFFFFFFFF, v -> newIdentity()));
        btns.addView(btn("Copy all", 0xFF26262F, 0xFFFFFFFF, v -> copyAll()));
        btns.addView(btn("Reset app", 0xFF26262F, 0xFFFFFFFF, v -> resetTikTokApp()));
        btns.addView(btn("TikTok app", 0xFF26262F, 0xFFFFFFFF, v -> openTikTok()));
        btns.addView(btn("tiktok.com", 0xFF26262F, 0xFFFFFFFF, v -> load("https://www.tiktok.com/foryou")));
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
        s.setUserAgentString(UA);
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

    private void bind() {
        vHandle.setText("@" + p.handle);
        vEmail.setText(p.email);
        vPass.setText(p.password);
        vBirth.setText(p.birthdayPretty);
        vChip.setText("NEW USER #" + p.index + "  \u21bb");
    }

    // ---------- flow ----------
    private void load(String url) {
        if (web == null) return;
        prog.setVisibility(View.VISIBLE);
        prog.setProgress(0);
        web.loadUrl(url);
    }

    private void newIdentity() {
        p = Persona.next(this);
        bind();
        clearWeb();
        load(SIGNUP + "&r=" + System.currentTimeMillis());
        vStatus.setText("Registration #" + p.index + " \u2014 new user @" + p.handle + ", web data wiped");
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
                        + "\"new user\" code lands in your one inbox.")
                .setView(et)
                .setPositiveButton("Save", (d, w) -> {
                    Persona.setBase(this, et.getText().toString());
                    p = Persona.next(this);
                    bind();
                    clearWeb();
                    load(SIGNUP + "&r=" + System.currentTimeMillis());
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
            if (n >= 2) vStatus.setText("\u2713 Email + password filled \u2014 tap Next, then read the code in " + p.email);
            else if (n == 1) vStatus.setText("Email filled \u2014 password box not on screen, tap Autofill again");
            else if (manual) vStatus.setText("No sign-up form yet \u2014 reach the email form, then tap Autofill");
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
            cm.setPrimaryClip(ClipData.newPlainText("tiktok", s));
            toast(msg);
        } catch (Exception e) { toast("Copy failed"); }
    }

    private void copyAll() {
        copy("handle: @" + p.handle + "\nemail: " + p.email + "\npassword: " + p.password
                + "\nbirthday: " + p.birthdayPretty, "Identity card copied");
    }
}
'''

F["app/src/main/java/com/carter/questiphone/MainActivity.java"] = r'''package com.carter.questiphone;

import android.app.Activity;
import android.app.Dialog;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.content.pm.PackageManager;
import android.content.pm.ResolveInfo;
import android.graphics.*;
import android.graphics.drawable.Drawable;
import android.graphics.drawable.GradientDrawable;
import android.os.BatteryManager;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.provider.Settings;
import android.text.Editable;
import android.text.TextUtils;
import android.text.TextWatcher;
import android.util.TypedValue;
import android.view.GestureDetector;
import android.view.Gravity;
import android.view.MotionEvent;
import android.view.View;
import android.view.Window;
import android.view.WindowManager;
import android.view.animation.AnimationUtils;
import android.widget.*;

import java.text.SimpleDateFormat;
import java.util.*;

public class MainActivity extends Activity {

    static class AppEntry {
        String label; int c1, c2; int glyph; String badge; String[] pkgs; String special; Drawable icon;
    }

    PhoneFrame frame;
    FrameLayout screen;
    ViewFlipper flip;
    View dotA, dotB;
    PackageManager pm;
    final ArrayList<ResolveInfo> installed = new ArrayList<>();
    final ArrayList<AppEntry> home = new ArrayList<>();
    float u = 1f;
    boolean land = false;
    int pw, ph, page = 0;
    float builtW = -1;

    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        getWindow().setFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN, WindowManager.LayoutParams.FLAG_FULLSCREEN);
        getWindow().getDecorView().setSystemUiVisibility(
                View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
                        | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_LAYOUT_STABLE);
        pm = getPackageManager();
        buildHomeModel();
        loadInstalled();
        frame = new PhoneFrame(this);
        frame.setListener((w, h) -> onPhone(w, h));
        setContentView(frame);
    }

    private AppEntry e(String label, int c1, int c2, int glyph, String badge, String[] pkgs, String special) {
        AppEntry a = new AppEntry();
        a.label = label; a.c1 = c1; a.c2 = c2; a.glyph = glyph;
        a.badge = badge; a.pkgs = pkgs; a.special = special;
        return a;
    }

    private void buildHomeModel() {
        home.clear();
        home.add(e("TikTok Pro", 0xFF0B0B0F, 0xFF20202A, PhoneUi.TT, "PRO",
                new String[]{"com.zhiliaoapp.musically", "com.ss.android.ugc.trill", "com.zhiliaoapp.musically.go"}, "tiktokpro"));
        home.add(e("New User", 0xFFFF8A3D, 0xFFE8235E, PhoneUi.NEWUSER, null, null, "newuser"));
        home.add(e("Camera", 0xFFE9EBEF, 0xFFA9AFB8, PhoneUi.CAMERA, null,
                new String[]{"com.oculus.camera", "com.android.camera2", "com.android.camera"}, null));
        home.add(e("Photos", 0xFFFFFFFF, 0xFFE7E8EF, PhoneUi.PHOTOS, null,
                new String[]{"com.oculus.gallery", "com.android.gallery3d", "com.google.android.apps.photos"}, null));
        home.add(e("Music", 0xFFFF5A73, 0xFFF72B4E, PhoneUi.MUSIC, null,
                new String[]{"com.spotify.music", "com.oculus.music", "com.android.music"}, null));
        home.add(e("Maps", 0xFFD6ECBF, 0xFFA9D696, PhoneUi.MAPS, null,
                new String[]{"com.google.android.apps.maps", "com.oculus.maps"}, null));
        home.add(e("Weather", 0xFF3C8BF2, 0xFF66B6FF, PhoneUi.WEATHER, null,
                new String[]{"com.oculus.weather"}, null));
        home.add(e("Notes", 0xFFFFFFFF, 0xFFEDEDF2, PhoneUi.NOTES, null,
                new String[]{"com.oculus.notes", "com.android.notes"}, null));
        home.add(e("Clock", 0xFF232327, 0xFF0A0A0C, PhoneUi.CLOCK, null,
                new String[]{"com.android.deskclock"}, null));
        home.add(e("Calculator", 0xFF2A2A2D, 0xFF111113, PhoneUi.CALC, null,
                new String[]{"com.android.calculator2"}, null));
        home.add(e("Files", 0xFFFFFFFF, 0xFFE9EBF1, PhoneUi.FILES, null, null, "files"));
        home.add(e("Settings", 0xFFD6D9E0, 0xFF9AA1AE, PhoneUi.SETTINGS, null,
                new String[]{"com.android.settings"}, "settings"));
        home.add(e("App Store", 0xFF2BB8FF, 0xFF0A6BFF, PhoneUi.STORE, null, null, "appstore"));
        home.add(e("YouTube", 0xFFFFFFFF, 0xFFF0F0F5, PhoneUi.YT, null,
                new String[]{"com.oculus.youtube", "com.google.android.youtube"}, null));
        home.add(e("All Apps", 0xFFBFD4FF, 0xFF7F9EFF, PhoneUi.FOLDER, null, null, "allapps"));
        home.add(e("Refresh", 0xFF6E6BF5, 0xFF3A34C9, PhoneUi.REFRESH, null, null, "refresh"));
    }

    private AppEntry phoneEntry() {
        return e("Phone", 0xFF6CF06C, 0xFF16C93B, PhoneUi.PHONE, null,
                new String[]{"com.android.dialer", "com.android.contacts"}, null);
    }

    private AppEntry msgEntry() {
        return e("Messages", 0xFF6BF07A, 0xFF0FD23F, PhoneUi.MSG, null,
                new String[]{"com.android.mms", "com.google.android.apps.messaging"}, null);
    }

    private AppEntry safariEntry() {
        return e("Safari", 0xFFFFFFFF, 0xFFE6E9F0, PhoneUi.SAFARI, null, null, "safari");
    }

    private void loadInstalled() {
        installed.clear();
        Set<String> seen = new HashSet<>();
        Intent it = new Intent(Intent.ACTION_MAIN);
        it.addCategory(Intent.CATEGORY_LAUNCHER);
        List<ResolveInfo> list = pm.queryIntentActivities(it, 0);
        Collections.sort(list, (a, b) ->
                a.loadLabel(pm).toString().compareToIgnoreCase(b.loadLabel(pm).toString()));
        for (ResolveInfo ri : list) {
            String pkg = ri.activityInfo.packageName;
            if (pkg.equals(getPackageName())) continue;
            if (seen.add(pkg)) installed.add(ri);
        }
    }

    // ---------- sizing ----------
    private void onPhone(int w, int h) {
        if (screen != null && Math.abs(w - builtW) < 6) return;
        builtW = w; pw = w; ph = h;
        buildScreen();
    }

    float dp(float v) { return v * getResources().getDisplayMetrics().density; }
    int dpi(float v) { return Math.round(dp(v)); }
    void toast(String s) { Toast.makeText(this, s, Toast.LENGTH_SHORT).show(); }

    private void buildScreen() {
        land = pw > ph;
        page = 0;
        float density = getResources().getDisplayMetrics().density;
        u = land ? Math.max(0.85f, ph / (360f * density)) : Math.max(0.85f, pw / (390f * density));

        frame.removeAllViews();
        screen = new Screen(this);
        screen.addView(new Wallpaper(this), new FrameLayout.LayoutParams(-1, -1));

        LinearLayout col = new LinearLayout(this);
        col.setOrientation(LinearLayout.VERTICAL);
        col.setGravity(Gravity.CENTER_HORIZONTAL);

        col.addView(new StatusBar(this), new LinearLayout.LayoutParams(-1, dpi(land ? 44 : 56)));

        if (!land) {
            TextView date = new TextView(this);
            date.setText(new SimpleDateFormat("EEE, MMM d", Locale.getDefault()).format(new Date()));
            date.setTextColor(0xCCFFFFFF);
            date.setTextSize(TypedValue.COMPLEX_UNIT_PX, dp(13) * u);
            date.setTypeface(Typeface.create("sans-serif-medium", Typeface.NORMAL));
            date.setPadding(dpi(26), 0, 0, dpi(4));
            date.setShadowLayer(4f, 0, 1, 0x99000000);
            col.addView(date, new LinearLayout.LayoutParams(-1, -2));
        }

        flip = new ViewFlipper(this);
        flip.setInAnimation(AnimationUtils.loadAnimation(this, android.R.anim.fade_in));
        flip.setOutAnimation(AnimationUtils.loadAnimation(this, android.R.anim.fade_out));

        float pad = pw * 0.05f;
        int cols = land ? 6 : 4;
        float colW = (pw - pad * 2) / cols;
        float iconPx = Math.min(colW * 0.68f, dp(land ? 50 : 64) * u);

        ScrollView s1 = pageScroller();
        GridLayout g1 = newGrid(cols, pad);
        for (AppEntry a : home) addTile(g1, a, iconPx, colW);
        s1.addView(g1, new FrameLayout.LayoutParams(-1, -2));
        flip.addView(s1);

        ScrollView s2 = pageScroller();
        GridLayout g2 = newGrid(cols, pad);
        fillInstalledGrid(g2, iconPx, colW);
        s2.addView(g2, new FrameLayout.LayoutParams(-1, -2));
        flip.addView(s2);

        col.addView(flip, new LinearLayout.LayoutParams(-1, 0, 1f));

        LinearLayout dots = new LinearLayout(this);
        dots.setGravity(Gravity.CENTER);
        dotA = new View(this);
        dotB = new View(this);
        int ds = dpi(7);
        LinearLayout.LayoutParams dlp = new LinearLayout.LayoutParams(ds, ds);
        dlp.setMargins(dpi(4), 0, dpi(4), dpi(4));
        dots.addView(dotA, dlp);
        dots.addView(dotB, new LinearLayout.LayoutParams(dlp));
        dotA.setOnClickListener(v -> showPage(0));
        dotB.setOnClickListener(v -> showPage(1));
        col.addView(dots, new LinearLayout.LayoutParams(-1, -2));

        if (!land) {
            PillView pill = new PillView(this);
            pill.setOnClickListener(v -> openSearch());
            LinearLayout.LayoutParams plp = new LinearLayout.LayoutParams(
                    Math.round(dp(150) * u), Math.round(dp(36) * u));
            plp.bottomMargin = dpi(8);
            col.addView(pill, plp);
        }

        LinearLayout dock = new LinearLayout(this);
        dock.setGravity(Gravity.CENTER);
        GradientDrawable db = new GradientDrawable();
        db.setColor(0x33FFFFFF);
        db.setCornerRadius(dp(land ? 26 : 30) * u);
        db.setStroke(Math.max(1, dpi(1)), 0x26FFFFFF);
        dock.setBackground(db);
        int dPad = dpi(8);
        dock.setPadding(dPad, 0, dPad, 0);
        float dIcon = dp(land ? 44 : 56) * u;
        addDock(dock, phoneEntry(), dIcon);
        addDock(dock, msgEntry(), dIcon);
        addDock(dock, safariEntry(), dIcon);
        addDock(dock, home.get(0), dIcon);
        LinearLayout.LayoutParams dkl = new LinearLayout.LayoutParams(-1, Math.round(dp(land ? 64 : 88) * u));
        int side = Math.round(Math.max(pad, dp(18) * u));
        dkl.leftMargin = side;
        dkl.rightMargin = side;
        dkl.bottomMargin = dpi(land ? 6 : 10);
        col.addView(dock, dkl);

        View bar = new View(this);
        GradientDrawable hb = new GradientDrawable();
        hb.setColor(0x80FFFFFF);
        hb.setCornerRadius(dp(3));
        bar.setBackground(hb);
        LinearLayout.LayoutParams blp = new LinearLayout.LayoutParams(
                Math.round(dp(140) * u), Math.max(3, dpi(5)));
        blp.bottomMargin = dpi(7);
        col.addView(bar, blp);

        screen.addView(col, new FrameLayout.LayoutParams(-1, -1));
        frame.addView(screen, new FrameLayout.LayoutParams(-1, -1));
        updateDots();
    }

    private GridLayout newGrid(int cols, float pad) {
        GridLayout g = new GridLayout(this);
        g.setColumnCount(cols);
        g.setAlignmentMode(GridLayout.ALIGN_BOUNDS);
        g.setUseDefaultMargins(false);
        g.setPadding((int) pad, dpi(6), (int) pad, (int) pad);
        return g;
    }

    private ScrollView pageScroller() {
        ScrollView s = new ScrollView(this);
        s.setVerticalScrollBarEnabled(false);
        s.setFillViewport(true);
        s.setClipToPadding(false);
        s.setOverScrollMode(View.OVER_SCROLL_NEVER);
        return s;
    }

    private Drawable ripple() {
        TypedValue tv = new TypedValue();
        getTheme().resolveAttribute(android.R.attr.selectableItemBackgroundBorderless, tv, true);
        if (tv.resourceId != 0) return getDrawable(tv.resourceId);
        return null;
    }

    private void press(View item, View target) {
        item.setOnTouchListener((v, ev) -> {
            int act = ev.getActionMasked();
            if (act == MotionEvent.ACTION_DOWN) {
                target.animate().scaleX(0.86f).scaleY(0.86f).setDuration(90).start();
            } else if (act == MotionEvent.ACTION_UP || act == MotionEvent.ACTION_CANCEL) {
                target.animate().scaleX(1f).scaleY(1f).setDuration(150).start();
            }
            return false;
        });
    }

    private void addTile(GridLayout g, AppEntry a, float iconPx, float colW) {
        LinearLayout item = new LinearLayout(this);
        item.setOrientation(LinearLayout.VERTICAL);
        item.setGravity(Gravity.CENTER_HORIZONTAL);
        item.setPadding(dpi(2), dpi(8), dpi(2), dpi(8));
        item.setBackground(ripple());

        IconView icon = new IconView(this);
        icon.setup(a.c1, a.c2, a.glyph, a.badge, a.icon);
        item.addView(icon, new LinearLayout.LayoutParams((int) iconPx, (int) iconPx));

        TextView tv = new TextView(this);
        tv.setText(a.label);
        tv.setTextColor(0xFFFFFFFF);
        tv.setTextSize(TypedValue.COMPLEX_UNIT_PX, Math.max(dp(10) * u, iconPx * 0.20f));
        tv.setTypeface(Typeface.create("sans-serif", Typeface.NORMAL));
        tv.setGravity(Gravity.CENTER);
        tv.setSingleLine(true);
        tv.setEllipsize(TextUtils.TruncateAt.END);
        tv.setMaxWidth((int) colW);
        tv.setShadowLayer(4f, 0, dp(1), 0xB3000000);
        LinearLayout.LayoutParams tlp = new LinearLayout.LayoutParams(-2, -2);
        tlp.topMargin = dpi(6);
        item.addView(tv, tlp);

        item.setClickable(true);
        item.setOnClickListener(v -> open(a));
        press(item, icon);

        GridLayout.LayoutParams lp = new GridLayout.LayoutParams();
        lp.width = 0;
        lp.height = -2;
        lp.columnSpec = GridLayout.spec(GridLayout.UNDEFINED, 1f);
        lp.setGravity(Gravity.CENTER_HORIZONTAL);
        g.addView(item, lp);
    }

    private void addDock(LinearLayout dock, AppEntry a, float iconPx) {
        IconView icon = new IconView(this);
        icon.setup(a.c1, a.c2, a.glyph, a.badge, a.icon);
        LinearLayout item = new LinearLayout(this);
        item.setGravity(Gravity.CENTER);
        item.addView(icon, new LinearLayout.LayoutParams((int) iconPx, (int) iconPx));
        item.setClickable(true);
        item.setBackground(ripple());
        item.setOnClickListener(v -> open(a));
        press(item, icon);
        dock.addView(item, new LinearLayout.LayoutParams(0, -1, 1f));
    }

    private void fillInstalledGrid(GridLayout g, float iconPx, float colW) {
        for (ResolveInfo ri : installed) {
            AppEntry a = new AppEntry();
            a.label = ri.loadLabel(pm).toString();
            a.c1 = 0xFF3A3A44;
            a.c2 = 0xFF1E1E26;
            a.icon = ri.loadIcon(pm);
            a.pkgs = new String[]{ri.activityInfo.packageName};
            addTile(g, a, iconPx, colW);
        }
    }

    private void open(AppEntry a) {
        if ("safari".equals(a.special) || "appstore".equals(a.special)) {
            Intent i = new Intent(this, SafariActivity.class);
            if ("appstore".equals(a.special)) i.putExtra("url", SafariActivity.APK_STORE);
            startActivity(i);
            return;
        }
        if ("files".equals(a.special)) {
            startActivity(new Intent(this, FilesActivity.class));
            return;
        }
        if ("tiktokpro".equals(a.special)) {
            startActivity(new Intent(this, TikTokProActivity.class));
            return;
        }
        if ("newuser".equals(a.special)) {
            Persona np = Persona.next(this);
            toast("New user @" + np.handle + " ready");
            startActivity(new Intent(this, TikTokProActivity.class));
            return;
        }
        if ("allapps".equals(a.special)) { showPage(1); return; }
        if ("refresh".equals(a.special)) { loadInstalled(); buildScreen(); toast("Apps refreshed"); return; }
        if ("settings".equals(a.special)) {
            if (!launchPkgs(a)) {
                try { startActivity(new Intent(Settings.ACTION_SETTINGS)); }
                catch (Exception ex) { toast("Settings not available"); }
            }
            return;
        }
        if (!launchPkgs(a)) toast(a.label + " isn't installed on this headset");
    }

    private boolean launchPkgs(AppEntry a) {
        if (a.pkgs == null) return false;
        for (String pk : a.pkgs) {
            Intent i = pm.getLaunchIntentForPackage(pk);
            if (i != null) {
                try { startActivity(i); return true; } catch (Exception ignored) {}
            }
        }
        return false;
    }

    private void showPage(int p) {
        if (flip == null) return;
        p = Math.max(0, Math.min(1, p));
        if (p == page) return;
        page = p;
        flip.setDisplayedChild(p);
        updateDots();
    }

    private void updateDots() {
        if (dotA == null) return;
        GradientDrawable a = new GradientDrawable();
        a.setShape(GradientDrawable.OVAL);
        a.setColor(page == 0 ? 0xFFFFFFFF : 0x59FFFFFF);
        dotA.setBackground(a);
        GradientDrawable b = new GradientDrawable();
        b.setShape(GradientDrawable.OVAL);
        b.setColor(page == 1 ? 0xFFFFFFFF : 0x59FFFFFF);
        dotB.setBackground(b);
    }

    @Override
    public void onBackPressed() {
        if (page != 0) { showPage(0); return; }
        super.onBackPressed();
    }

    // ---------- search ----------
    private void openSearch() {
        final Dialog d = new Dialog(this);
        LinearLayout box = new LinearLayout(this);
        box.setOrientation(LinearLayout.VERTICAL);
        int pad = dpi(14);
        box.setPadding(pad, pad, pad, pad);
        GradientDrawable bg = new GradientDrawable();
        bg.setColor(0xF2181820);
        bg.setCornerRadius(dp(24));
        box.setBackground(bg);

        EditText et = new EditText(this);
        et.setHint("Search");
        et.setSingleLine(true);
        et.setTextColor(0xFFFFFFFF);
        et.setHintTextColor(0x77FFFFFF);
        et.setTextSize(TypedValue.COMPLEX_UNIT_PX, dp(16));
        GradientDrawable eb = new GradientDrawable();
        eb.setColor(0x22FFFFFF);
        eb.setCornerRadius(dp(18));
        et.setBackground(eb);
        et.setPadding(dpi(14), dpi(8), dpi(14), dpi(8));
        box.addView(et, new LinearLayout.LayoutParams(-1, dpi(44)));

        ScrollView sv = new ScrollView(this);
        LinearLayout list = new LinearLayout(this);
        list.setOrientation(LinearLayout.VERTICAL);
        sv.addView(list);
        LinearLayout.LayoutParams slp = new LinearLayout.LayoutParams(-1, 0, 1f);
        slp.topMargin = dpi(10);
        box.addView(sv, slp);

        Runnable filter = () -> {
            list.removeAllViews();
            String q = et.getText().toString().trim().toLowerCase(Locale.getDefault());
            int n = 0;
            for (ResolveInfo ri : installed) {
                String name = ri.loadLabel(pm).toString();
                if (!q.isEmpty() && !name.toLowerCase(Locale.getDefault()).contains(q)) continue;
                LinearLayout row = new LinearLayout(this);
                row.setGravity(Gravity.CENTER_VERTICAL);
                row.setPadding(dpi(4), dpi(6), dpi(4), dpi(6));
                row.setBackground(ripple());
                IconView ic = new IconView(this);
                ic.setup(0xFF3A3A44, 0xFF1E1E26, 0, null, ri.loadIcon(pm));
                row.addView(ic, new LinearLayout.LayoutParams(dpi(38), dpi(38)));
                TextView tv = new TextView(this);
                tv.setText(name);
                tv.setTextColor(0xFFFFFFFF);
                tv.setTextSize(TypedValue.COMPLEX_UNIT_PX, dp(15));
                LinearLayout.LayoutParams tlp = new LinearLayout.LayoutParams(0, -2, 1f);
                tlp.leftMargin = dpi(12);
                row.addView(tv, tlp);
                final String pkg = ri.activityInfo.packageName;
                row.setOnClickListener(v -> {
                    Intent i = pm.getLaunchIntentForPackage(pkg);
                    d.dismiss();
                    if (i != null) {
                        try { startActivity(i); } catch (Exception ex) { toast("Could not open " + pkg); }
                    }
                });
                list.addView(row, new LinearLayout.LayoutParams(-1, -2));
                if (++n >= 40) break;
            }
            if (n == 0) {
                TextView none = new TextView(this);
                none.setText("No apps found");
                none.setTextColor(0x88FFFFFF);
                none.setPadding(dpi(6), dpi(10), dpi(6), dpi(10));
                list.addView(none);
            }
        };
        et.addTextChangedListener(new TextWatcher() {
            public void beforeTextChanged(CharSequence s, int a, int b, int c) {}
            public void onTextChanged(CharSequence s, int a, int b, int c) { filter.run(); }
            public void afterTextChanged(Editable s) {}
        });
        filter.run();

        d.setContentView(box);
        d.show();
        Window w = d.getWindow();
        if (w != null) w.setLayout(Math.round(pw * 0.86f), Math.round(ph * 0.80f));
        et.requestFocus();
    }

    // ---------- views ----------
    static class PhoneFrame extends FrameLayout {
        interface Listener { void onPhone(int w, int h); }

        private Listener listener;
        private float px, py, pw, ph, bez;
        private int lastW = -1, lastH = -1;
        private final Paint bezel = new Paint(Paint.ANTI_ALIAS_FLAG);
        private final Paint edge = new Paint(Paint.ANTI_ALIAS_FLAG);

        PhoneFrame(Context c) {
            super(c);
            setWillNotDraw(false);
            bezel.setColor(0xFF06060A);
            edge.setStyle(Paint.Style.STROKE);
        }

        void setListener(Listener l) { listener = l; }

        @Override
        protected void onDraw(Canvas cv) {
            int w = getWidth(), h = getHeight();
            Paint p = new Paint();
            p.setShader(new LinearGradient(0, 0, 0, h, 0xFF1B1D2E, 0xFF05050A, Shader.TileMode.CLAMP));
            cv.drawRect(0, 0, w, h, p);
        }

        @Override
        protected void onMeasure(int wSpec, int hSpec) {
            int W = MeasureSpec.getSize(wSpec), H = MeasureSpec.getSize(hSpec);
            setMeasuredDimension(W, H);
            bez = 7f * getResources().getDisplayMetrics().density;
            float mx = W * 0.03f, my = H * 0.03f;
            px = mx + bez;
            py = my + bez;
            pw = W - 2 * (mx + bez);
            ph = H - 2 * (my + bez);
            int cs = MeasureSpec.makeMeasureSpec(Math.max(1, (int) pw), MeasureSpec.EXACTLY);
            int hs = MeasureSpec.makeMeasureSpec(Math.max(1, (int) ph), MeasureSpec.EXACTLY);
            for (int i = 0; i < getChildCount(); i++) getChildAt(i).measure(cs, hs);
            if ((int) pw != lastW || (int) ph != lastH) {
                lastW = (int) pw;
                lastH = (int) ph;
                post(() -> { if (listener != null) listener.onPhone(lastW, lastH); });
            }
        }

        @Override
        protected void onLayout(boolean changed, int l, int t, int r, int b) {
            for (int i = 0; i < getChildCount(); i++)
                getChildAt(i).layout((int) px, (int) py, (int) (px + pw), (int) (py + ph));
        }

        @Override
        protected void dispatchDraw(Canvas cv) {
            if (pw <= 0) { super.dispatchDraw(cv); return; }
            float rad = Math.min(pw, ph) * 0.15f;
            Path outer = PhoneUi.roundPath(px - bez, py - bez, px + pw + bez, py + ph + bez, rad + bez * 0.55f);
            cv.drawPath(outer, bezel);
            edge.setStrokeWidth(Math.max(1f, bez * 0.16f));
            edge.setColor(0x40FFFFFF);
            cv.drawPath(outer, edge);
            Path inner = PhoneUi.roundPath(px, py, px + pw, py + ph, rad);
            cv.save();
            cv.clipPath(inner);
            super.dispatchDraw(cv);
            cv.restore();
            edge.setColor(0x22FFFFFF);
            cv.drawPath(inner, edge);
        }
    }

    class Screen extends FrameLayout {
        final GestureDetector gd;

        Screen(Context c) {
            super(c);
            gd = new GestureDetector(c, new GestureDetector.SimpleOnGestureListener() {
                @Override public boolean onDown(MotionEvent e) { return true; }

                @Override
                public boolean onFling(MotionEvent a, MotionEvent b, float vx, float vy) {
                    if (a == null || b == null) return false;
                    float dx = b.getX() - a.getX(), dy = b.getY() - a.getY();
                    if (Math.abs(dx) > dp(48) && Math.abs(dx) > Math.abs(dy) * 1.4f) {
                        showPage(page + (dx < 0 ? 1 : -1));
                        return true;
                    }
                    return false;
                }
            });
        }

        @Override
        public boolean onInterceptTouchEvent(MotionEvent ev) {
            gd.onTouchEvent(ev);
            return false;
        }
    }

    class Wallpaper extends View {
        Wallpaper(Context c) { super(c); }

        @Override
        protected void onDraw(Canvas cv) {
            int w = getWidth(), h = getHeight();
            Paint p = new Paint();
            p.setShader(new LinearGradient(0, 0, 0, h,
                    new int[]{0xFF120E36, 0xFF2C1B68, 0xFF4E2180, 0xFF1A1030},
                    new float[]{0f, 0.36f, 0.66f, 1f}, Shader.TileMode.CLAMP));
            cv.drawRect(0, 0, w, h, p);
            glow(cv, w * 0.84f, h * 0.15f, w * 0.90f, 0xAA8B5CFF);
            glow(cv, w * 0.06f, h * 0.56f, w * 0.80f, 0x88FF6B4A);
            glow(cv, w * 0.55f, h * 1.04f, w * 0.75f, 0x6612B8D8);
            glow(cv, w * 0.30f, h * 0.28f, w * 0.45f, 0x22FFFFFF);
        }

        private void glow(Canvas cv, float x, float y, float r, int col) {
            Paint p = new Paint();
            p.setShader(new RadialGradient(x, y, r, col, col & 0x00FFFFFF, Shader.TileMode.CLAMP));
            cv.drawRect(0, 0, getWidth(), getHeight(), p);
        }
    }

    class StatusBar extends View {
        final Paint p = new Paint(Paint.ANTI_ALIAS_FLAG);
        final SimpleDateFormat fmt = new SimpleDateFormat("H:mm", Locale.getDefault());
        final Handler hh = new Handler(Looper.getMainLooper());
        int level = 82;
        final Runnable tick = new Runnable() {
            @Override public void run() { invalidate(); hh.postDelayed(this, 20000); }
        };

        StatusBar(Context c) { super(c); }

        @Override
        protected void onAttachedToWindow() {
            super.onAttachedToWindow();
            try {
                Intent i = registerReceiver(null, new IntentFilter(Intent.ACTION_BATTERY_CHANGED));
                if (i != null) {
                    int lv = i.getIntExtra(BatteryManager.EXTRA_LEVEL, -1);
                    int sc = i.getIntExtra(BatteryManager.EXTRA_SCALE, 100);
                    if (lv >= 0 && sc > 0) level = Math.round(lv * 100f / sc);
                }
            } catch (Exception ignored) {}
            hh.post(tick);
        }

        @Override
        protected void onDetachedFromWindow() {
            super.onDetachedFromWindow();
            hh.removeCallbacks(tick);
        }

        @Override
        protected void onDraw(Canvas cv) {
            int w = getWidth(), h = getHeight();
            float islH = dp(33) * u;
            float islW = Math.min(w * 0.32f, dp(124) * u);
            float islTop = Math.max(dp(4) * u, (h - islH) * 0.42f);
            float cy = islTop + islH / 2f;

            p.setStyle(Paint.Style.FILL);
            p.setShader(null);
            p.setColor(0xFF000000);
            cv.drawPath(PhoneUi.roundPath((w - islW) / 2f, islTop, (w + islW) / 2f, islTop + islH, islH / 2f), p);
            p.setColor(0xFF0E1320);
            cv.drawCircle((w + islW) / 2f - islW * 0.24f, cy, islH * 0.24f, p);
            p.setColor(0x332E4E8C);
            cv.drawCircle((w + islW) / 2f - islW * 0.24f, cy, islH * 0.11f, p);

            p.setColor(0xFFFFFFFF);
            p.setTypeface(Typeface.create("sans-serif-medium", Typeface.BOLD));
            p.setTextSize(dp(15) * u);
            p.setTextAlign(Paint.Align.LEFT);
            Paint.FontMetrics fm = p.getFontMetrics();
            cv.drawText(fmt.format(new Date()), w * 0.085f, cy - (fm.ascent + fm.descent) / 2f, p);

            float bw = dp(25) * u, bh = dp(12) * u;
            float bx = w - w * 0.07f - bw, by = cy - bh / 2f;
            p.setStyle(Paint.Style.STROKE);
            p.setStrokeWidth(dp(1.1f) * u);
            p.setColor(0x99FFFFFF);
            cv.drawRoundRect(new RectF(bx, by, bx + bw, by + bh), bh * 0.36f, bh * 0.36f, p);
            p.setStyle(Paint.Style.FILL);
            cv.drawRoundRect(new RectF(bx + bw + dp(1.4f) * u, by + bh * 0.30f,
                    bx + bw + dp(3.4f) * u, by + bh * 0.70f), 2, 2, p);
            p.setColor(0xFFFFFFFF);
            float inset = dp(2f) * u;
            float lvl = Math.max(0.1f, Math.min(1f, level / 100f));
            cv.drawRoundRect(new RectF(bx + inset, by + inset,
                    bx + inset + (bw - 2 * inset) * lvl, by + bh - inset), bh * 0.22f, bh * 0.22f, p);

            float wx = bx - dp(21) * u, wy = by + bh * 0.72f;
            p.setStyle(Paint.Style.STROKE);
            p.setStrokeWidth(dp(1.7f) * u);
            p.setStrokeCap(Paint.Cap.ROUND);
            for (int k = 0; k < 3; k++) {
                float r = dp(4.4f + k * 3.8f) * u;
                cv.drawArc(new RectF(wx - r, wy - r, wx + r, wy + r), -135, 90, false, p);
            }
            p.setStyle(Paint.Style.FILL);
            cv.drawCircle(wx, wy, dp(1.7f) * u, p);

            float sx = wx - dp(20) * u, base = by + bh;
            for (int k = 0; k < 4; k++) {
                float bhh = dp(4 + k * 2.3f) * u;
                float barW = dp(3f) * u;
                float x = sx + k * dp(4.7f) * u;
                cv.drawRoundRect(new RectF(x, base - bhh, x + barW, base), dp(1.2f), dp(1.2f), p);
            }
        }
    }

    class PillView extends View {
        PillView(Context c) {
            super(c);
            setClickable(true);
        }

        @Override
        protected void onDraw(Canvas cv) {
            int w = getWidth(), h = getHeight();
            Path rp = PhoneUi.roundPath(0, 0, w, h, h / 2f);
            Paint p = new Paint(Paint.ANTI_ALIAS_FLAG);
            p.setColor(0x30FFFFFF);
            cv.drawPath(rp, p);
            p.setStyle(Paint.Style.STROKE);
            p.setStrokeWidth(dp(1));
            p.setColor(0x2EFFFFFF);
            cv.drawPath(rp, p);

            Paint m = new Paint(Paint.ANTI_ALIAS_FLAG);
            m.setStyle(Paint.Style.STROKE);
            m.setStrokeWidth(dp(1.4f) * u);
            m.setColor(0xCCFFFFFF);
            m.setStrokeCap(Paint.Cap.ROUND);
            float r = h * 0.17f;
            float tx = dp(13) * u;
            Paint t = new Paint(Paint.ANTI_ALIAS_FLAG);
            t.setColor(0xCCFFFFFF);
            t.setTextSize(tx);
            float tw = t.measureText("Search");
            float total = r * 2.6f + dp(6) * u + tw;
            float startX = (w - total) / 2f;
            float cx = startX + r, cy = h / 2f - r * 0.15f;
            cv.drawCircle(cx, cy, r, m);
            cv.drawLine(cx + r * 0.75f, cy + r * 0.75f, cx + r * 1.5f, cy + r * 1.5f, m);
            Paint.FontMetrics fm = t.getFontMetrics();
            cv.drawText("Search", cx + r * 2.1f, h / 2f - (fm.ascent + fm.descent) / 2f, t);
        }
    }
}
'''


def main():
    for rel, txt in F.items():
        p = os.path.join(ROOT, *rel.split("/"))
        d = os.path.dirname(p)
        if d and not os.path.isdir(d):
            os.makedirs(d)
        with open(p, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(txt if txt.endswith("\n") else txt + "\n")
    z = zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED)
    for rel in F:
        z.write(os.path.join(ROOT, *rel.split("/")), ROOT + "/" + rel)
    z.close()
    print("")
    print("  Wrote %d files  ->  ./%s/" % (len(F), ROOT))
    print("  Zip ->  %s  (%d KB)" % (os.path.abspath(OUT), round(os.path.getsize(OUT) / 1024.0)))
    print("")
    print("  Next: Android Studio > File > Open > %s   ->  Build > Build APK(s)" % ROOT)


if __name__ == "__main__":
    main()
