#!/usr/bin/env python3
# v13_real_tiktok.py - REAL TikTok Pro inside QuestiPhone
#  * uses the real APK: TIKTOK_APK_URL (secret) | any *.apk in repo | tk_real/base.apk
#  * apktool-clones it N times with NEW package ids (com.tkpro.vyn1..N) + "TikTok Pro N" label
#  * writes clones to assets/tkpro/clones/ + clones.json
#  * injects Java: TikTokProHost (install via PackageInstaller, launch, floating back pill)
#    TkMail (mail.tm inbox + code fetch), TkAccessibilityService (autofills signup)
#  * injects JS: hijacks Generate/Launch buttons -> real clone, shows creds card, iPhone tile
import hashlib, json, os, re, shutil, subprocess, sys, time, urllib.request, zipfile

ROOT = os.getcwd()
WORK = os.path.join(ROOT, "tk_real")
UA = "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Mobile Safari/537.36"

def LOG(*a): print("[v13]", *a, flush=True)

def sh(cmd, cwd=None, timeout=3600, tail=18):
    LOG("$", " ".join(cmd) if isinstance(cmd, list) else cmd)
    try:
        p = subprocess.run(cmd, cwd=cwd, timeout=timeout, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    except Exception as e:
        LOG("  exec failed:", e); return 1, str(e)
    out = p.stdout or ""
    for ln in out.strip().splitlines()[-tail:]:
        print("    " + ln, flush=True)
    return p.returncode, out

def download(url, dest, hops=0):
    u = url.strip()
    if "drive.google.com" in u and "/d/" in u and "export=" not in u:
        m = re.search(r"/d/([A-Za-z0-9_-]+)", u)
        if m: u = "https://drive.google.com/uc?export=download&id=" + m.group(1)
    req = urllib.request.Request(u, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=240) as r:
        data = r.read()
    if data[:2] != b"PK" and "drive.google.com" in u and hops < 3:
        m = re.search(rb"confirm=([0-9A-Za-z_-]+)", data[:60000])
        if m:
            return download(u + ("&" if "?" in u else "?") + "confirm=" + m.group(1).decode(), dest, hops + 1)
    with open(dest, "wb") as f: f.write(data)
    return dest

def is_apk(p):
    try:
        if not (p and os.path.isfile(p) and p.lower().endswith(".apk")): return False
        if os.path.getsize(p) < 200000: return False
        if not zipfile.is_zipfile(p): return False
        with zipfile.ZipFile(p) as z:
            n = z.namelist()
            return "AndroidManifest.xml" in n and any(x.endswith(".dex") for x in n)
    except Exception:
        return False

def find_base_apk():
    ep = os.environ.get("TIKTOK_APK_PATH", "").strip()
    if ep and is_apk(ep): return ep
    os.makedirs(WORK, exist_ok=True)
    cached = os.path.join(WORK, "base.apk")
    if is_apk(cached): return cached
    url = os.environ.get("TIKTOK_APK_URL", "").strip()
    if url:
        tmp = cached + ".part"
        LOG("downloading TIKTOK_APK_URL ...")
        try:
            download(url, tmp)
            if is_apk(tmp):
                os.replace(tmp, cached); return cached
            LOG("TIKTOK_APK_URL did not give a valid APK (size=%s)" % (os.path.getsize(tmp) if os.path.exists(tmp) else 0))
        except Exception as e:
            LOG("download failed:", e)
    best = None
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in (".git", "build", ".gradle", ".idea", "tk_real")]
        for f in fn:
            if not f.lower().endswith(".apk"): continue
            p = os.path.join(dp, f)
            if os.sep + os.path.join("src", "main", "assets") in p: continue
            if is_apk(p):
                hit = any(k in f.lower() for k in ("tiktok", "musically", "trill", "tkpro"))
                key = (1 if hit else 0, os.path.getsize(p))
                if best is None or key > best[0]: best = (key, p)
    return best[1] if best else None

def sdk_dir():
    for k in ("ANDROID_HOME", "ANDROID_SDK_ROOT"):
        v = os.environ.get(k)
        if v and os.path.isdir(v): return v
    for p in (os.path.expanduser("~/Android/Sdk"), "/usr/local/lib/android/sdk", "/opt/android-sdk"):
        if os.path.isdir(p): return p
    return None

def find_tool(name):
    w = shutil.which(name)
    if w: return w
    sdk = sdk_dir()
    if sdk:
        bt = os.path.join(sdk, "build-tools")
        if os.path.isdir(bt):
            for v in sorted(os.listdir(bt), reverse=True):
                c = os.path.join(bt, v, name)
                if os.path.isfile(c):
                    try: os.chmod(c, 0o755)
                    except Exception: pass
                    return c
    return None

def ensure_apktool():
    t = find_tool("apktool")
    if t: return t
    os.makedirs(WORK, exist_ok=True)
    jar = os.path.join(WORK, "apktool.jar")
    if not os.path.isfile(jar) or os.path.getsize(jar) < 1000000:
        for url in ("https://github.com/iBotPeaches/Apktool/releases/download/v2.9.3/apktool_2.9.3.jar",
                    "https://github.com/iBotPeaches/Apktool/releases/download/v2.10.0/apktool_2.10.0.jar"):
            try:
                LOG("fetching", url)
                download(url, jar)
                if os.path.getsize(jar) > 1000000: break
            except Exception as e:
                LOG("apktool fetch failed:", e)
    if os.path.isfile(jar) and os.path.getsize(jar) > 1000000:
        wrap = os.path.join(WORK, "apktool")
        with open(wrap, "w") as f:
            f.write('#!/bin/sh\nexec java -jar "%s" "$@"\n' % jar)
        os.chmod(wrap, 0o755)
        return wrap
    sh(["bash", "-lc", "command -v sudo >/dev/null && (sudo apt-get update -qq && sudo apt-get install -y -qq apktool) || true"])
    return find_tool("apktool")

def ensure_keystore():
    ks = os.path.join(WORK, "tkpro.jks")
    if os.path.isfile(ks): return ks
    os.makedirs(WORK, exist_ok=True)
    sh(["keytool", "-genkeypair", "-keystore", ks, "-storepass", "android", "-keypass", "android",
        "-alias", "tk", "-keyalg", "RSA", "-keysize", "2048", "-validity", "20000",
        "-dname", "CN=TikTok Pro Vyn, O=TKPro, C=US"])
    return ks if os.path.isfile(ks) else None

def apk_package(aapt, path):
    if not aapt: return None
    rc, out = sh([aapt, "dump", "badging", path], tail=400)
    m = re.search(r"package:\s*name='([\w\.]+)'", out)
    return m.group(1) if m else None

def clone_one(apktool, base, slot, ks, zipalign, apksigner):
    work = os.path.join(WORK, "work", "c%d" % slot)
    shutil.rmtree(work, ignore_errors=True)
    os.makedirs(work, exist_ok=True)
    dec = os.path.join(work, "dec")
    rc, _ = sh([apktool, "d", "-f", "-s", base, "-o", dec])
    if rc != 0 or not os.path.isdir(dec): raise RuntimeError("apktool d failed rc=%d" % rc)
    mf = os.path.join(dec, "AndroidManifest.xml")
    t = open(mf, encoding="utf-8", errors="ignore").read()
    m = re.search(r'package\s*=\s*"([\w\.]+)"', t)
    if not m: raise RuntimeError("manifest has no package attr")
    old = m.group(1); new = "com.tkpro.vyn%d" % slot
    t = re.sub(r'(android:name\s*=\s*")\.', lambda mm: mm.group(1) + old + ".", t)
    t = t.replace(old, new)
    open(mf, "w", encoding="utf-8").write(t)
    sp = os.path.join(dec, "res", "values", "strings.xml")
    if os.path.isfile(sp):
        s = open(sp, encoding="utf-8", errors="ignore").read()
        s2 = re.sub(r'(<string\s+name="app_name"[^>]*>)[^<]*(</string>)',
                    lambda mm: mm.group(1) + ("TikTok Pro %d" % slot) + mm.group(2), s, count=1)
        if s2 != s: open(sp, "w", encoding="utf-8").write(s2)
    for dp, dn, fn in os.walk(os.path.join(dec, "res")):
        for f in fn:
            if not f.endswith(".xml"): continue
            p = os.path.join(dp, f)
            try: s = open(p, encoding="utf-8", errors="ignore").read()
            except Exception: continue
            if old in s: open(p, "w", encoding="utf-8").write(s.replace(old, new))
    raw = os.path.join(work, "raw.apk")
    rc, _ = sh([apktool, "b", dec, "-o", raw])
    if rc != 0 or not os.path.isfile(raw): raise RuntimeError("apktool b failed rc=%d" % rc)
    src = raw
    if zipalign:
        al = os.path.join(work, "aligned.apk")
        rc, _ = sh([zipalign, "-f", "4", raw, al])
        if rc == 0 and os.path.isfile(al): src = al
    signed = os.path.join(work, "signed.apk")
    rc, _ = sh([apksigner, "sign", "--ks", ks, "--ks-pass", "pass:android", "--key-pass", "pass:android",
                "--v1-signing-enabled", "true", "--v2-signing-enabled", "true", "--v3-signing-enabled", "true",
                "--out", signed, src])
    if rc != 0 or not os.path.isfile(signed): raise RuntimeError("apksigner failed rc=%d" % rc)
    return new, signed

def find_project():
    here = os.getcwd()
    for c in (os.path.join(here, "QuestiPhone"), here):
        if os.path.isdir(os.path.join(c, "app")): return c
    for dp, dn, fn in os.walk(here):
        dn[:] = [d for d in dn if d not in (".git", "build", ".gradle")]
        if "AndroidManifest.xml" in fn and os.sep + "src" + os.sep + "main" in dp:
            return os.path.abspath(os.path.join(dp, "..", "..", ".."))
    return None

def detect_pkg(proj):
    for dp, dn, fn in os.walk(proj):
        dn[:] = [d for d in dn if d not in (".git", "build", ".gradle")]
        for f in fn:
            if f in ("MainActivity.java", "MainActivity.kt"):
                t = open(os.path.join(dp, f), encoding="utf-8", errors="ignore").read(8000)
                m = re.search(r"^\s*package\s+([\w\.]+)", t, re.M)
                if m: return m.group(1)
    for pat in (os.path.join(proj, "app", "build.gradle"), os.path.join(proj, "app", "build.gradle.kts")):
        if os.path.isfile(pat):
            t = open(pat, encoding="utf-8", errors="ignore").read()
            m = re.search(r'namespace\s*=?\s*["\']([\w\.]+)["\']', t)
            if m: return m.group(1)
    for dp, dn, fn in os.walk(proj):
        if "AndroidManifest.xml" in fn:
            t = open(os.path.join(dp, "AndroidManifest.xml"), encoding="utf-8", errors="ignore").read()
            m = re.search(r'package\s*=\s*"([\w\.]+)"', t)
            if m: return m.group(1)
    return None

def assets_dirs(proj):
    out = [os.path.join(proj, "app", "src", "main", "assets")]
    for dp, dn, fn in os.walk(proj):
        dn[:] = [d for d in dn if d not in (".git", "build", ".gradle", ".idea")]
        if os.path.basename(dp) == "assets" and dp not in out: out.append(dp)
    return out

def main_dir(proj):
    for dp, dn, fn in os.walk(proj):
        dn[:] = [d for d in dn if d not in (".git", "build", ".gradle")]
        if os.path.basename(dp) == "main" and "AndroidManifest.xml" in fn: return dp
    return None

def patch_manifest(proj, pkg):
    md = main_dir(proj)
    if not md: LOG("WARN no manifest dir"); return
    p = os.path.join(md, "AndroidManifest.xml")
    t = open(p, encoding="utf-8", errors="ignore").read()
    orig = t
    for perm in ("android.permission.INTERNET", "android.permission.REQUEST_INSTALL_PACKAGES",
                 "android.permission.SYSTEM_ALERT_WINDOW", "android.permission.WAKE_LOCK"):
        if perm not in t:
            t = re.sub(r"(<application\b)", lambda m, q=perm: '<uses-permission android:name="%s"/>\n    ' % q + m.group(1), t, count=1)
    if "TkAccessibilityService" not in t:
        svc = ('\n        <!-- tkpro13 real new-user autofill -->\n'
               '        <service android:name="%s.TkAccessibilityService"\n'
               '            android:permission="android.permission.BIND_ACCESSIBILITY_SERVICE"\n'
               '            android:exported="true">\n'
               '            <intent-filter><action android:name="android.accessibilityservice.AccessibilityService"/></intent-filter>\n'
               '            <meta-data android:name="android.accessibilityservice" android:resource="@xml/tkpro_accessibility"/>\n'
               '        </service>\n    ') % pkg
        t = t.replace("</application>", svc + "</application>", 1)
    if t != orig:
        open(p, "w", encoding="utf-8").write(t); LOG("patched manifest")

def patch_res(proj):
    md = main_dir(proj)
    if not md: return
    rdir = os.path.join(md, "res"); xdir = os.path.join(rdir, "xml"); vdir = os.path.join(rdir, "values")
    os.makedirs(xdir, exist_ok=True); os.makedirs(vdir, exist_ok=True)
    with open(os.path.join(xdir, "tkpro_accessibility.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="utf-8"?>\n'
                '<accessibility-service xmlns:android="http://schemas.android.com/apk/res/android"\n'
                '    android:accessibilityEventTypes="typeWindowStateChanged|typeWindowContentChanged|typeViewFocused"\n'
                '    android:accessibilityFeedbackType="feedbackGeneric"\n'
                '    android:accessibilityFlags="flagReportViewIds|flagIncludeNotImportantViews"\n'
                '    android:canRetrieveWindowContent="true"\n'
                '    android:notificationTimeout="200"\n'
                '    android:description="@string/tkpro_a11y_desc" />\n')
    sp = os.path.join(vdir, "strings.xml")
    entry = '<string name="tkpro_a11y_desc">Fills your new TikTok Pro account into the real signup screen.</string>'
    if not os.path.isfile(sp):
        open(sp, "w", encoding="utf-8").write('<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    %s\n</resources>\n' % entry)
    else:
        s = open(sp, encoding="utf-8", errors="ignore").read()
        if "tkpro_a11y_desc" not in s and "</resources>" in s:
            open(sp, "w", encoding="utf-8").write(s.replace("</resources>", "    %s\n</resources>" % entry, 1))

def write_java(proj, pkg):
    md = main_dir(proj)
    if not md: return False
    src = os.path.join(md, "java")
    if not os.path.isdir(src): src = os.path.join(md, "kotlin")
    d = os.path.join(src, *pkg.split("."))
    os.makedirs(d, exist_ok=True)
    for name, body in (("TikTokProHost.java", HOST_JAVA), ("TkMail.java", MAIL_JAVA), ("TkAccessibilityService.java", A11Y_JAVA)):
        p = os.path.join(d, name)
        with open(p, "w", encoding="utf-8") as f: f.write(body.replace("%PKG%", pkg))
        LOG("wrote", p)
    return True

def patch_activity(proj):
    hit = 0
    for dp, dn, fn in os.walk(proj):
        dn[:] = [d for d in dn if d not in (".git", "build", ".gradle")]
        for f in fn:
            if f not in ("MainActivity.java", "MainActivity.kt"): continue
            p = os.path.join(dp, f)
            t = open(p, encoding="utf-8", errors="ignore").read()
            if "TikTokProHost.init" in t: continue
            if f.endswith(".kt"):
                t = re.sub(r"(override\s+fun\s+onCreate\s*\([^)]*\)\s*\{[^\n]*\n)", lambda m: m.group(1) + "        TikTokProHost.init(this)\n", t, count=1)
            else:
                t = re.sub(r"(super\.onCreate\s*\([^;]*;)", lambda m: m.group(1) + "\n        TikTokProHost.init(this); // v13", t, count=1)
                t = re.sub(r"(super\.onResume\s*\(\s*\)\s*;)", lambda m: m.group(1) + "\n        TikTokProHost.init(this); // v13", t, count=1)
                if "TikTokProHost.init" not in t:
                    t = re.sub(r"(setContentView\s*\([^;]*;)", lambda m: m.group(1) + "\n        TikTokProHost.init(this); // v13", t, count=1)
            if "TikTokProHost.init" in t:
                open(p, "w", encoding="utf-8").write(t); hit += 1; LOG("hooked", p)
    return hit

def patch_web(proj):
    snip = '<script id="tkv13">\n' + HOOK_JS + '\n</script>\n'
    n = 0
    for d in assets_dirs(proj):
        for dp, dn, fn in os.walk(d):
            for f in fn:
                if os.path.splitext(f)[1].lower() not in (".html", ".htm"): continue
                p = os.path.join(dp, f)
                try: t = open(p, encoding="utf-8", errors="ignore").read()
                except Exception: continue
                if "tkv13" in t or "__tkReal13" in t: continue
                if re.search(r"</head\s*>", t, re.I):
                    t = re.sub(r"(</head\s*>)", lambda m: snip + m.group(1), t, count=1, flags=re.I)
                elif re.search(r"</body\s*>", t, re.I):
                    t = re.sub(r"(</body\s*>)", lambda m: snip + m.group(1), t, count=1, flags=re.I)
                else:
                    t = t + "\n" + snip
                open(p, "w", encoding="utf-8").write(t); n += 1; LOG("web hooked", p)
    return n

HOST_JAVA = r'''package %PKG%;

import android.app.Activity;
import android.app.PendingIntent;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.PackageInstaller;
import android.graphics.Color;
import android.graphics.PixelFormat;
import android.graphics.drawable.GradientDrawable;
import android.net.Uri;
import android.os.Build;
import android.os.Handler;
import android.os.Looper;
import android.provider.Settings;
import android.util.Log;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.view.WindowManager;
import android.webkit.JavascriptInterface;
import android.webkit.WebView;
import android.widget.TextView;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.io.OutputStream;
import java.util.ArrayList;
import java.util.List;

public final class TikTokProHost {
    static final String TAG = "TkPro13";
    static final String PF = "tkpro13";
    static Activity act;
    static final List<String> LOGS = new ArrayList<String>();
    static final List<WebView> HOOKED = new ArrayList<WebView>();
    static View pillView;

    public static void log(String s) {
        try { Log.i(TAG, s); } catch (Throwable ignored) {}
        synchronized (LOGS) { LOGS.add(s); while (LOGS.size() > 150) LOGS.remove(0); }
    }

    public static void init(final Activity a) {
        if (a == null) return;
        act = a;
        attach(a);
        Handler h = new Handler(Looper.getMainLooper());
        h.postDelayed(new Runnable() { public void run() { attach(a); } }, 700);
        h.postDelayed(new Runnable() { public void run() { attach(a); } }, 2000);
        h.postDelayed(new Runnable() { public void run() { attach(a); } }, 4500);
    }

    static void attach(Activity a) {
        try {
            if (HOOKED.size() > 0) return;
            List<WebView> all = new ArrayList<WebView>();
            collect(a.getWindow().getDecorView(), all);
            for (int i = 0; i < all.size(); i++) {
                WebView w = all.get(i);
                w.getSettings().setJavaScriptEnabled(true);
                w.addJavascriptInterface(new Bridge(), "TkReal");
                HOOKED.add(w);
                log("bridge attached to WebView");
            }
        } catch (Throwable t) { log("attach " + t); }
    }

    static void collect(View v, List<WebView> out) {
        if (v == null) return;
        if (v instanceof WebView) { out.add((WebView) v); return; }
        if (v instanceof ViewGroup) {
            ViewGroup g = (ViewGroup) v;
            for (int i = 0; i < g.getChildCount(); i++) collect(g.getChildAt(i), out);
        }
    }

    static String readAsset(String path) {
        try {
            InputStream in = act.getAssets().open(path);
            ByteArrayOutputStream bo = new ByteArrayOutputStream();
            byte[] buf = new byte[8192]; int n;
            while ((n = in.read(buf)) > 0) bo.write(buf, 0, n);
            in.close();
            return new String(bo.toByteArray(), "UTF-8");
        } catch (Throwable t) { return null; }
    }

    static JSONArray clones() {
        JSONArray arr = new JSONArray();
        try {
            String s = readAsset("tkpro/clones/clones.json");
            if (s != null) arr = new JSONArray(s);
        } catch (Throwable t) { log("clones.json " + t); }
        return arr;
    }

    static SharedPreferences prefs() { return act.getSharedPreferences(PF, Context.MODE_PRIVATE); }

    static boolean installed(String pkg) {
        try { act.getPackageManager().getPackageInfo(pkg, 0); return true; } catch (Throwable t) { return false; }
    }

    static boolean install(String assetPath) {
        try {
            PackageInstaller pi = act.getPackageManager().getPackageInstaller();
            PackageInstaller.SessionParams sp = new PackageInstaller.SessionParams(PackageInstaller.SessionParams.MODE_FULL_INSTALL);
            int id = pi.createSession(sp);
            PackageInstaller.Session s = pi.openSession(id);
            InputStream in = act.getAssets().open(assetPath);
            OutputStream out = s.openWrite("base.apk", 0, -1);
            byte[] buf = new byte[65536]; int n;
            while ((n = in.read(buf)) > 0) out.write(buf, 0, n);
            out.flush(); out.close(); in.close();
            int flags = PendingIntent.FLAG_UPDATE_CURRENT;
            if (Build.VERSION.SDK_INT >= 31) flags |= PendingIntent.FLAG_MUTABLE;
            PendingIntent sen = PendingIntent.getBroadcast(act, (int)(System.currentTimeMillis() % 100000),
                    new Intent("tkpro.INSTALL").setPackage(act.getPackageName()), flags);
            s.commit(sen.getIntentSender());
            s.close();
            return true;
        } catch (Throwable t) { log("install " + t); return false; }
    }

    static void uninstall(String pkg) {
        try {
            PackageInstaller pi = act.getPackageManager().getPackageInstaller();
            int flags = PendingIntent.FLAG_UPDATE_CURRENT;
            if (Build.VERSION.SDK_INT >= 31) flags |= PendingIntent.FLAG_MUTABLE;
            PendingIntent sen = PendingIntent.getBroadcast(act, pkg.hashCode(),
                    new Intent("tkpro.UNINSTALL").setPackage(act.getPackageName()), flags);
            pi.uninstall(pkg, sen.getIntentSender());
        } catch (Throwable t) { log("uninstall " + t); }
    }

    static String launch(String pkg) {
        try {
            Intent i = act.getPackageManager().getLaunchIntentForPackage(pkg);
            if (i == null)
                i = new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER).setPackage(pkg);
            i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_RESET_TASK_IF_NEEDED);
            act.startActivity(i);
            return null;
        } catch (Throwable t) { return String.valueOf(t); }
    }

    static void pill(final Activity a) {
        try {
            if (pillView != null) { try { ((WindowManager) a.getSystemService(Context.WINDOW_SERVICE)).removeView(pillView); } catch (Throwable ignored) {} pillView = null; }
            if (Build.VERSION.SDK_INT >= 23 && !Settings.canDrawOverlays(a)) return;
            final WindowManager wm = (WindowManager) a.getSystemService(Context.WINDOW_SERVICE);
            TextView tv = new TextView(a);
            tv.setText("◀ Vyn");
            tv.setTextColor(Color.WHITE);
            tv.setTextSize(12);
            tv.setPadding(20, 12, 20, 12);
            GradientDrawable bg = new GradientDrawable();
            bg.setColor(0xCC111118);
            bg.setCornerRadius(999);
            tv.setBackgroundDrawable(bg);
            WindowManager.LayoutParams lp = new WindowManager.LayoutParams(
                    WindowManager.LayoutParams.WRAP_CONTENT, WindowManager.LayoutParams.WRAP_CONTENT,
                    Build.VERSION.SDK_INT >= 26 ? WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY : WindowManager.LayoutParams.TYPE_PHONE,
                    WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE | WindowManager.LayoutParams.FLAG_LAYOUT_IN_SCREEN,
                    PixelFormat.TRANSLUCENT);
            lp.gravity = Gravity.TOP | Gravity.START;
            lp.x = 14; lp.y = 64;
            tv.setOnClickListener(new View.OnClickListener() { public void onClick(View v) {
                try {
                    Intent i = a.getPackageManager().getLaunchIntentForPackage(a.getPackageName());
                    i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_REORDER_TO_FRONT);
                    a.startActivity(i);
                } catch (Throwable ignored) {}
            }});
            wm.addView(tv, lp);
            pillView = tv;
        } catch (Throwable t) { log("pill " + t); }
    }

    static void cb(final String json) {
        try {
            for (int i = 0; i < HOOKED.size(); i++) {
                HOOKED.get(i).evaluateJavascript("try{window.__tkReal&&window.__tkReal(" + json + ")}catch(e){}", null);
            }
        } catch (Throwable ignored) {}
    }

    public static String generate() {
        JSONObject r = new JSONObject();
        try {
            if (act == null) { r.put("ok", false); r.put("error", "no activity"); return r.toString(); }
            final JSONArray arr = clones();
            if (arr.length() == 0) {
                r.put("ok", false);
                r.put("error", "no real apk clone in assets/tkpro/clones - set TIKTOK_APK_URL, rebuild");
                return r.toString();
            }
            final SharedPreferences p = prefs();
            int ptr = p.getInt("ptr", 0);
            final int idx = ptr % arr.length();
            p.edit().putInt("ptr", ptr + 1).apply();
            final JSONObject c = arr.getJSONObject(idx);
            final String pkg = c.getString("pkg");
            final String apk = c.getString("apk");
            final int slot = c.optInt("slot", idx + 1);
            JSONObject acct = TkMail.newAccount(act);
            p.edit().putString("cur_account", acct.toString()).apply();
            r.put("ok", true); r.put("slot", slot); r.put("pkg", pkg); r.put("account", acct);
            log("generate slot=" + slot + " pkg=" + pkg + " email=" + acct.optString("email"));
            final Activity a = act;
            new Thread(new Runnable() { public void run() {
                String err = "";
                try {
                    if (installed(pkg)) {
                        log("reinstall " + pkg + " for fresh data (tap prompt if it shows)");
                        uninstall(pkg);
                        for (int i = 0; i < 40 && installed(pkg); i++) Thread.sleep(400);
                    }
                    if (!install(apk)) err = "install request failed";
                    else {
                        for (int i = 0; i < 240 && !installed(pkg); i++) Thread.sleep(500);
                        if (!installed(pkg)) err = "install timeout - approve the install prompt once";
                    }
                    if (err.length() == 0) {
                        Thread.sleep(700);
                        String le = launch(pkg);
                        if (le != null) err = "launch: " + le;
                    }
                } catch (Throwable t) { err = String.valueOf(t); }
                final String ferr = err;
                new Handler(Looper.getMainLooper()).post(new Runnable() { public void run() {
                    pill(a);
                    cb("{\"ok\":" + (ferr.length() == 0) + ",\"pkg\":\"" + pkg + "\",\"slot\":" + slot
                       + (ferr.length() == 0 ? "" : ",\"error\":\"" + ferr.replace('"', '\'') + "\"") + "}");
                }});
            }}).start();
            return r.toString();
        } catch (Throwable t) {
            try { r.put("ok", false); r.put("error", String.valueOf(t)); } catch (Throwable ignored) {}
            return r.toString();
        }
    }

    static boolean a11yEnabled() {
        try {
            String s = Settings.Secure.getString(act.getContentResolver(), Settings.Secure.ENABLED_ACCESSIBILITY_SERVICES);
            return s != null && s.contains("TkAccessibilityService");
        } catch (Throwable t) { return false; }
    }

    public static String status() {
        JSONObject o = new JSONObject();
        try {
            o.put("clones", clones());
            o.put("accessibility", a11yEnabled());
            o.put("overlay", Build.VERSION.SDK_INT < 23 || Settings.canDrawOverlays(act));
            o.put("sdk", Build.VERSION.SDK_INT);
            synchronized (LOGS) { o.put("log", new JSONArray(LOGS)); }
            o.put("accounts", new JSONArray(prefs().getString("accounts", "[]")));
        } catch (Throwable t) {}
        return o.toString();
    }

    public static class Bridge {
        @JavascriptInterface public String generate() { return TikTokProHost.generate(); }
        @JavascriptInterface public String status() { return TikTokProHost.status(); }
        @JavascriptInterface public String logText() { synchronized (LOGS) { return LOGS.toString(); } }
        @JavascriptInterface public String accounts() { return prefs().getString("accounts", "[]"); }
        @JavascriptInterface public void openAccessibility() {
            try {
                Intent i = new Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS);
                i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                act.startActivity(i);
            } catch (Throwable t) { log("a11y settings " + t); }
        }
        @JavascriptInterface public void openInstallPerm() {
            try {
                if (Build.VERSION.SDK_INT >= 26) {
                    Intent i = new Intent(Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES, Uri.parse("package:" + act.getPackageName()));
                    i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                    act.startActivity(i);
                }
            } catch (Throwable t) { log("install perm " + t); }
        }
        @JavascriptInterface public void openOverlayPerm() {
            try {
                if (Build.VERSION.SDK_INT >= 23) {
                    Intent i = new Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION, Uri.parse("package:" + act.getPackageName()));
                    i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                    act.startActivity(i);
                }
            } catch (Throwable t) { log("overlay perm " + t); }
        }
    }
}
'''

MAIL_JAVA = r'''package %PKG%;

import android.content.Context;
import android.content.SharedPreferences;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.BufferedReader;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.util.Random;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

final class TkMail {
    static final String API = "https://api.mail.tm";
    static final String[] ADJ = {"nova","luna","kiko","zane","milo","echo","riri","trey","nyx","jax","coco","ash","rio","kai","pixel","mimi","vivi","enzo","solly"};
    static final String[] NOUN = {"clips","wave","reels","mood","trend","spark","beat","glow","loops","flick","rush","pulse","hive","lore","bites","vyn","pro"};

    static String http(String method, String path, String token, String body) throws Exception {
        URL u = new URL(API + path);
        HttpURLConnection c = (HttpURLConnection) u.openConnection();
        c.setRequestMethod(method);
        c.setConnectTimeout(20000);
        c.setReadTimeout(30000);
        c.setRequestProperty("Accept", "application/json");
        if (token != null) c.setRequestProperty("Authorization", "Bearer " + token);
        if (body != null) {
            c.setRequestProperty("Content-Type", "application/json");
            c.setDoOutput(true);
            OutputStream o = c.getOutputStream();
            o.write(body.getBytes("UTF-8"));
            o.close();
        }
        InputStream in = c.getResponseCode() >= 400 ? c.getErrorStream() : c.getInputStream();
        if (in == null) return "";
        BufferedReader br = new BufferedReader(new InputStreamReader(in, "UTF-8"));
        StringBuilder sb = new StringBuilder();
        String ln;
        while ((ln = br.readLine()) != null) sb.append(ln);
        br.close();
        return sb.toString();
    }

    static String pad(int n) { return n < 10 ? "0" + n : "" + n; }

    static JSONObject newAccount(Context ctx) {
        JSONObject o = new JSONObject();
        try {
            Random r = new Random();
            String domain = "mail.tm";
            try {
                JSONObject d = new JSONObject(http("GET", "/domains", null, null));
                JSONArray arr = d.optJSONArray("hydra:member");
                if (arr != null && arr.length() > 0) {
                    String dd = arr.getJSONObject(0).optString("domain", "");
                    if (dd.length() > 0) domain = dd;
                }
            } catch (Throwable ignored) {}
            String user = ADJ[r.nextInt(ADJ.length)] + NOUN[r.nextInt(NOUN.length)] + (10 + r.nextInt(90));
            String email = user + "@" + domain;
            String mailPass = "Vyn" + (100000 + r.nextInt(900000)) + "!";
            String pw = "Vyn" + (100000 + r.nextInt(900000)) + "!";
            String bd = (2001 + r.nextInt(5)) + "-" + pad(1 + r.nextInt(12)) + "-" + pad(1 + r.nextInt(27));
            try {
                http("POST", "/accounts", null, new JSONObject().put("address", email).put("password", mailPass).toString());
            } catch (Throwable ignored) {}
            o.put("id", "tkp_" + Long.toString(System.currentTimeMillis(), 36));
            o.put("username", user);
            o.put("handle", "@" + user);
            o.put("email", email);
            o.put("mailPassword", mailPass);
            o.put("password", pw);
            o.put("birthday", bd);
            o.put("region", "US");
            o.put("createdAt", System.currentTimeMillis());
            save(ctx, o);
        } catch (Throwable t) {
            try { o.put("error", String.valueOf(t)); } catch (Throwable ignored) {}
        }
        return o;
    }

    static void save(Context ctx, JSONObject o) {
        try {
            SharedPreferences p = ctx.getSharedPreferences("tkpro13", Context.MODE_PRIVATE);
            JSONArray arr = new JSONArray(p.getString("accounts", "[]"));
            arr.put(o);
            while (arr.length() > 30) arr.remove(0);
            p.edit().putString("accounts", arr.toString()).apply();
        } catch (Throwable ignored) {}
    }

    static String fetchCode(String email, String mailPass, long sinceMs) {
        try {
            JSONObject t = new JSONObject(http("POST", "/token", null,
                    new JSONObject().put("address", email).put("password", mailPass).toString()));
            String token = t.optString("token", null);
            if (token == null) return null;
            JSONObject m = new JSONObject(http("GET", "/messages?page=1", token, null));
            JSONArray arr = m.optJSONArray("hydra:member");
            if (arr == null) return null;
            for (int i = arr.length() - 1; i >= 0; i--) {
                JSONObject msg = arr.getJSONObject(i);
                String id = msg.optString("id");
                JSONObject from = msg.optJSONObject("from");
                String fa = from != null ? from.optString("address", "") : "";
                String subj = msg.optString("subject", "");
                String low = (fa + " " + subj).toLowerCase();
                if (!(low.contains("tiktok") || low.contains("musical") || low.contains("bytedance") || low.contains("code"))) continue;
                JSONObject full = new JSONObject(http("GET", "/messages/" + id, token, null));
                String txt = full.optString("text", "") + " " + full.optString("html", "");
                Matcher mm = Pattern.compile("\\b(\\d{6})\\b").matcher(txt);
                if (mm.find()) return mm.group(1);
            }
        } catch (Throwable ignored) {}
        return null;
    }
}
'''

A11Y_JAVA = r'''package %PKG%;

import android.accessibilityservice.AccessibilityService;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.SharedPreferences;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.view.accessibility.AccessibilityEvent;
import android.view.accessibility.AccessibilityNodeInfo;

import org.json.JSONObject;

import java.util.ArrayList;
import java.util.List;

public final class TkAccessibilityService extends AccessibilityService {
    static String acctId = "";
    static boolean didEmail = false, didCode = false, didPass = false, didUser = false;
    static long lastAct = 0, codeTried = 0;

    public void onServiceConnected() { super.onServiceConnected(); TikTokProHost.log("a11y connected"); }
    public void onInterrupt() {}

    public void onAccessibilityEvent(AccessibilityEvent e) {
        try {
            if (e == null) return;
            long now = System.currentTimeMillis();
            if (now - lastAct < 600) return;
            SharedPreferences p = getSharedPreferences("tkpro13", MODE_PRIVATE);
            String s = p.getString("cur_account", null);
            if (s == null) return;
            JSONObject acct = new JSONObject(s);
            String id = acct.optString("id", "");
            if (!id.equals(acctId)) { acctId = id; didEmail = didCode = didPass = didUser = false; }
            AccessibilityNodeInfo root = getRootInActiveWindow();
            if (root == null) return;
            List<AccessibilityNodeInfo> nodes = new ArrayList<AccessibilityNodeInfo>();
            scan(root, nodes, 0);
            step(nodes, acct);
        } catch (Throwable t) { TikTokProHost.log("a11y " + t); }
    }

    void scan(AccessibilityNodeInfo n, List<AccessibilityNodeInfo> out, int d) {
        if (n == null || d > 60) return;
        out.add(n);
        for (int i = 0; i < n.getChildCount(); i++) scan(n.getChild(i), out, d + 1);
    }

    String label(AccessibilityNodeInfo n) {
        CharSequence t = n.getText(), cd = n.getContentDescription(), id = n.getViewIdResourceName();
        CharSequence h = null;
        if (Build.VERSION.SDK_INT >= 26) h = n.getHintText();
        return ((t == null ? "" : t) + " " + (cd == null ? "" : cd) + " " + (h == null ? "" : h) + " " + (id == null ? "" : id)).trim();
    }

    boolean isEdit(AccessibilityNodeInfo n) {
        CharSequence c = n.getClassName();
        return c != null && c.toString().contains("EditText");
    }

    boolean clickNode(AccessibilityNodeInfo n) {
        AccessibilityNodeInfo c = n;
        int g = 0;
        while (c != null && !c.isClickable() && g++ < 6) c = c.getParent();
        if (c == null) return false;
        lastAct = System.currentTimeMillis();
        boolean ok = c.performAction(AccessibilityNodeInfo.ACTION_CLICK);
        if (ok) TikTokProHost.log("a11y click " + label(n));
        return ok;
    }

    void fill(AccessibilityNodeInfo n, String v) {
        try {
            Bundle b = new Bundle();
            b.putCharSequence(AccessibilityNodeInfo.ACTION_ARGUMENT_SET_TEXT_CHARSEQUENCE, v);
            lastAct = System.currentTimeMillis();
            if (n.performAction(AccessibilityNodeInfo.ACTION_SET_TEXT, b)) {
                TikTokProHost.log("a11y filled " + (v.length() > 4 ? v.substring(0, 4) + "..." : v));
                return;
            }
            n.performAction(AccessibilityNodeInfo.ACTION_FOCUS);
            ClipboardManager cm = (ClipboardManager) getSystemService(CLIPBOARD_SERVICE);
            cm.setPrimaryClip(ClipData.newPlainText("tk", v));
            n.performAction(AccessibilityNodeInfo.ACTION_PASTE);
        } catch (Throwable t) { TikTokProHost.log("a11y fill " + t); }
    }

    void step(List<AccessibilityNodeInfo> nodes, JSONObject acct) {
        String email = acct.optString("email", "");
        if (email.length() == 0) return;
        String pw = acct.optString("password", "");
        String user = acct.optString("username", "");
        for (int i = 0; i < nodes.size(); i++) {
            final AccessibilityNodeInfo n = nodes.get(i);
            String lb = label(n).toLowerCase();
            if (lb.length() == 0) continue;
            if (isEdit(n)) {
                if (!didEmail && (lb.contains("email") || lb.contains("phone") || lb.contains("username or"))) {
                    fill(n, email); didEmail = true; return;
                }
                if (!didCode && (lb.contains("code") || lb.contains("verification") || lb.contains("6-digit"))) {
                    if (System.currentTimeMillis() - codeTried < 8000) return;
                    codeTried = System.currentTimeMillis();
                    final String em = email, mp = acct.optString("mailPassword", "");
                    new Thread(new Runnable() { public void run() {
                        final String code = TkMail.fetchCode(em, mp, 0);
                        if (code != null) {
                            TikTokProHost.log("a11y code " + code);
                            didCode = true;
                            new Handler(Looper.getMainLooper()).post(new Runnable() { public void run() { fill(n, code); } });
                        } else {
                            TikTokProHost.log("a11y waiting for code mail");
                        }
                    }}).start();
                    return;
                }
                if (!didPass && lb.contains("password")) { fill(n, pw); didPass = true; return; }
                if (!didUser && (lb.contains("nickname") || lb.contains("username") || lb.contains("name"))) {
                    fill(n, user); didUser = true; return;
                }
            }
            String trimmed = lb.trim();
            if (trimmed.equals("sign up") || trimmed.equals("signup") || trimmed.equals("create account")) { clickNode(n); return; }
            if (lb.contains("use email") || trimmed.equals("email") || lb.contains("continue with email") || lb.contains("sign up with email")) { clickNode(n); return; }
            if (trimmed.equals("next") || trimmed.equals("continue") || trimmed.equals("submit") || trimmed.equals("verify") || trimmed.equals("done")) { clickNode(n); return; }
        }
    }
}
'''

HOOK_JS = r'''(function(){
 if(window.__tkReal13) return; window.__tkReal13 = 1;
 function host(){ try{ if(window.TkReal) return window.TkReal; }catch(e){} try{ if(window.AndroidHost && window.AndroidHost.tkReal) return window.AndroidHost.tkReal; }catch(e){} return null; }
 function el(id){ return document.getElementById(id); }
 function toast(msg){ try{
   var t = el('tkreal-toast');
   if(!t){ t = document.createElement('div'); t.id = 'tkreal-toast';
     t.style.cssText = 'position:fixed;left:50%;bottom:86px;transform:translateX(-50%);z-index:2147483600;background:#181820;color:#fff;border:1px solid #34343f;border-radius:999px;padding:9px 16px;font:600 12.5px -apple-system,system-ui,sans-serif;max-width:86vw;text-align:center;box-shadow:0 8px 30px rgba(0,0,0,.5);opacity:0;transition:opacity .2s';
     document.body.appendChild(t);
   }
   t.textContent = msg; t.style.opacity = '1';
   clearTimeout(t.__h); t.__h = setTimeout(function(){ t.style.opacity = '0'; }, 2800);
 }catch(e){} }
 function copy(t){ try{ var ta = document.createElement('textarea'); ta.value = t; document.body.appendChild(ta); ta.select(); document.execCommand('copy'); ta.remove(); toast('Copied'); }catch(e){} }
 function row(k, v, mono){ if(!v) return ''; return '<div style="display:flex;gap:8px;padding:6px 0;border-top:1px solid #1c1c26;align-items:center"><span style="width:62px;color:#8a8a99;font-weight:700;font-size:10.5px;text-transform:uppercase;letter-spacing:.04em">' + k + '</span><span style="flex:1;font-family:ui-monospace,Menlo,monospace;word-break:break-all">' + v + '</span><button data-tkc="' + v + '" style="background:#1d1d27;color:#fff;border:1px solid #2f2f3b;border-radius:8px;font-size:10.5px;font-weight:700;padding:4px 7px">Copy</button></div>'; }
 function card(r){
   try{
     var a = r.account || {};
     var old = el('tkreal-card'); if(old) old.remove();
     var d = document.createElement('div'); d.id = 'tkreal-card';
     d.style.cssText = 'position:fixed;left:10px;right:10px;top:56px;z-index:2147483500;background:#121218;color:#f5f5f7;border:1px solid #2a2a36;border-radius:18px;padding:13px;font:13px -apple-system,system-ui,sans-serif;box-shadow:0 18px 60px rgba(0,0,0,.65)';
     var h = '<div style="display:flex;align-items:center;margin-bottom:6px"><b style="font-size:13.5px">Real TikTok Pro &middot; new user</b><button id="tkreal-x" style="margin-left:auto;background:#1e1e28;color:#fff;border:1px solid #2f2f3b;border-radius:9px;padding:5px 9px;font-weight:700">&#x2715;</button></div>';
     h += row('Email', a.email) + row('Mail pw', a.mailPassword) + row('Password', a.password) + row('Handle', a.handle) + row('Birthday', a.birthday) + row('Slot', String(r.slot || '')) + row('APK', r.pkg || '');
     h += '<div style="display:flex;gap:7px;margin-top:10px"><button id="tkreal-a11y" style="flex:1;background:#1d1d27;color:#fff;border:1px solid #2f2f3b;border-radius:11px;padding:10px 4px;font-weight:800;font-size:12px">Autofill setup</button><button id="tkreal-next" style="flex:1;background:linear-gradient(96deg,#25f4ee,#fe2c55);color:#000;border:0;border-radius:11px;padding:10px 4px;font-weight:800;font-size:12px">Next new user</button></div>';
     d.innerHTML = h;
     document.body.appendChild(d);
     var bs = d.querySelectorAll('[data-tkc]');
     for(var i = 0; i < bs.length; i++){ (function(b){ b.addEventListener('click', function(){ copy(b.getAttribute('data-tkc')); }); })(bs[i]); }
     el('tkreal-x').addEventListener('click', function(){ d.remove(); });
     el('tkreal-a11y').addEventListener('click', function(){ try{ host().openAccessibility(); }catch(e){} });
     el('tkreal-next').addEventListener('click', function(){ d.remove(); go(); });
   }catch(e){}
 }
 window.__tkReal = function(res){
   try{
     var r = (typeof res === 'string') ? JSON.parse(res) : res;
     if(!r) return;
     if(r.account) card(r);
     if(r.ok === false) toast('TikTok Pro: ' + (r.error || 'failed'));
     if(r.ok === true && r.pkg) toast('Real ' + r.pkg + ' launching');
   }catch(e){}
 };
 function go(){
   var h = host();
   if(!h){ toast('Real bridge missing - open inside the rebuilt QuestiPhone APK'); return; }
   try{ var s = h.generate(); if(s) window.__tkReal(s); }catch(e){ toast('TkReal: ' + e); }
 }
 function hit(t){
   var n = t, d = 0;
   while(n && n !== document.body && d++ < 7){
     var attr = (n.getAttribute && (n.getAttribute('aria-label') || n.getAttribute('data-app') || n.getAttribute('data-id') || n.getAttribute('title'))) || '';
     var txt = ((n.innerText || n.textContent || '').slice(0, 100));
     var lab = attr + ' ' + txt + ' ' + (n.id || '') + ' ' + (n.className && n.className.toString ? n.className.toString() : '');
     if(/tiktok|tkpro|trill|zhiliaoapp/i.test(lab) && /generate|launch|open|new user|start|sign ?up|create/i.test(lab)) return n;
     if(/generate/i.test(lab) && /phone|account|instance|user/i.test(lab)) return n;
     n = n.parentElement;
   }
   return null;
 }
 window.addEventListener('click', function(e){
   var t = e.target;
   if(!t || !t.closest) return;
   if(t.closest('#tkreal-card, #tkreal-iphone, #tkpro-inapp, #tkreal-fab')) return;
   var c = hit(t);
   if(!c) return;
   if(!host()) return;
   e.preventDefault(); e.stopPropagation();
   if(e.stopImmediatePropagation) e.stopImmediatePropagation();
   toast('Real TikTok Pro: installing fresh clone...');
   go();
 }, true);
 function iphoneOpen(){
   var old = el('tkreal-iphone');
   if(old){ old.remove(); return; }
   var url = '';
   try{ url = localStorage.getItem('tkreal_iphone') || ''; }catch(e){}
   var d = document.createElement('div'); d.id = 'tkreal-iphone';
   d.style.cssText = 'position:fixed;inset:0;z-index:2147483400;background:#000;display:flex;flex-direction:column;font:13px -apple-system,system-ui,sans-serif';
   d.innerHTML = '<div style="display:flex;gap:6px;padding:8px;background:#111118"><input id="tkreal-url" placeholder="http://192.168.x.x:8765" value="' + url + '" style="flex:1;min-width:0;background:#1b1b25;border:1px solid #2f2f3b;color:#fff;border-radius:9px;padding:8px;font:13px ui-monospace,Menlo,monospace"><button id="tkreal-go" style="background:#25f4ee;color:#000;border:0;border-radius:9px;padding:8px 12px;font-weight:800">Open</button><button id="tkreal-ix" style="background:#1b1b25;color:#fff;border:1px solid #2f2f3b;border-radius:9px;padding:8px 12px;font-weight:800">&#x2715;</button></div><div id="tkreal-body" style="flex:1;color:#8a8a99;padding:22px;text-align:center">Real iPhone: run iphone_bridge.py on the PC with the iPhone plugged in, then put that URL here.</div>';
   document.body.appendChild(d);
   el('tkreal-ix').addEventListener('click', function(){ d.remove(); });
   el('tkreal-go').addEventListener('click', function(){
     var u = el('tkreal-url').value.trim();
     if(!u) return;
     if(!/^https?:\/\//.test(u)) u = 'http://' + u;
     u = u.replace(/\/+$/, '');
     try{ localStorage.setItem('tkreal_iphone', u); }catch(e){}
     var src = /\/mirror$/.test(u) ? u : (u + '/mirror');
     el('tkreal-body').outerHTML = '<iframe src="' + src + '" style="flex:1;width:100%;border:0;background:#000"></iframe>';
   });
   if(url) setTimeout(function(){ try{ el('tkreal-go').click(); }catch(e){} }, 60);
 }
 function fab(){
   if(el('tkreal-fab')) return;
   var b = document.createElement('button'); b.id = 'tkreal-fab';
   b.textContent = 'iPhone';
   b.style.cssText = 'position:fixed;right:10px;bottom:96px;z-index:2147483300;background:#121218;color:#25f4ee;border:1px solid #2f2f3b;border-radius:999px;padding:8px 12px;font:800 11px -apple-system,system-ui,sans-serif';
   b.addEventListener('click', iphoneOpen);
   document.body.appendChild(b);
 }
 if(document.body) fab(); else window.addEventListener('DOMContentLoaded', fab);
})();'''

def main():
    LOG("start", ROOT)
    proj = find_project()
    if not proj: LOG("ERROR: no QuestiPhone android project found"); return 1
    pkg = detect_pkg(proj)
    LOG("project:", proj, "| package:", pkg)
    if not pkg: LOG("ERROR: could not detect java package"); return 1

    base = find_base_apk()
    want = 3
    try:
        v = (os.environ.get("TIKTOK_CLONES") or "").strip()
        if v and v.isdigit(): want = max(1, min(8, int(v)))
    except Exception: pass
    built = []
    if not base:
        LOG("WARN: no real TikTok APK found (set TIKTOK_APK_URL or commit TikTokPro.apk). Clones skipped.")
    else:
        LOG("base apk:", base, os.path.getsize(base), "bytes")
        key = hashlib.sha1(open(base, "rb").read()).hexdigest()
        meta_p = os.path.join(WORK, "clones_meta.json")
        try: meta = json.load(open(meta_p))
        except Exception: meta = {}
        apktool = ensure_apktool()
        ks = ensure_keystore()
        zipalign = find_tool("zipalign")
        apksigner = find_tool("apksigner")
        aapt = find_tool("aapt") or find_tool("aapt2")
        LOG("tools: apktool=%s zipalign=%s apksigner=%s clones=%d" % (bool(apktool), bool(zipalign), bool(apksigner), want))
        cdir = os.path.join(WORK, "clones"); os.makedirs(cdir, exist_ok=True)
        for slot in range(1, want + 1):
            dst = os.path.join(cdir, "clone_%d.apk" % slot)
            cached = meta.get(str(slot)) or {}
            if cached.get("base") == key and is_apk(dst):
                LOG("slot %d cached -> %s" % (slot, cached.get("pkg")))
                built.append({"slot": slot, "pkg": cached["pkg"], "label": "TikTok Pro %d" % slot, "src": dst})
                continue
            try:
                if not (apktool and ks and apksigner):
                    raise RuntimeError("missing tools (apktool/apksigner/keytool)")
                np, sp = clone_one(apktool, base, slot, ks, zipalign, apksigner)
                shutil.copyfile(sp, dst)
                meta[str(slot)] = {"base": key, "pkg": np}
                built.append({"slot": slot, "pkg": np, "label": "TikTok Pro %d" % slot, "src": dst})
                LOG("slot %d cloned -> %s" % (slot, np))
            except Exception as e:
                LOG("slot %d clone failed: %s" % (slot, e))
        if not built:
            op = apk_package(aapt, base)
            if op:
                dst = os.path.join(cdir, "clone_1.apk")
                shutil.copyfile(base, dst)
                built.append({"slot": 1, "pkg": op, "label": "TikTok Pro", "src": dst})
                LOG("fallback: base apk bundled as-is ->", op)
            else:
                LOG("ERROR: base apk package unknown too; clones skipped")
        try: json.dump(meta, open(meta_p, "w"), indent=1)
        except Exception: pass

    for d in assets_dirs(proj):
        cd = os.path.join(d, "tkpro", "clones")
        os.makedirs(cd, exist_ok=True)
        for b in built:
            shutil.copyfile(b["src"], os.path.join(cd, os.path.basename(b["src"])))
        m2 = [{"slot": b["slot"], "pkg": b["pkg"], "label": b["label"],
               "apk": "tkpro/clones/" + os.path.basename(b["src"]),
               "sha1": hashlib.sha1(open(b["src"], "rb").read()).hexdigest()} for b in built]
        with open(os.path.join(cd, "clones.json"), "w") as f: json.dump(m2, f, indent=1)
        js_p = os.path.join(d, "tkpro", "tkv13.js")
        os.makedirs(os.path.dirname(js_p), exist_ok=True)
        open(js_p, "w", encoding="utf-8").write(HOOK_JS)
        LOG("assets ->", cd, str(len(built)) + " clone(s)")

    patch_manifest(proj, pkg)
    patch_res(proj)
    write_java(proj, pkg)
    act_hit = patch_activity(proj)
    web_hit = patch_web(proj)
    LOG("summary: clones=%d activity_hooked=%d web_hooked=%d pkg=%s" % (len(built), act_hit, web_hit, pkg))
    if not built:
        LOG("NOTE: build still succeeds - add the real APK (TIKTOK_APK_URL) and re-run to get real clones")
    return 0

if __name__ == "__main__":
    sys.exit(main())
