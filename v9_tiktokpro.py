#!/usr/bin/env python3
"""v9_tiktokpro.py - run after v8_codes.py, before the Gradle build.
Makes TikTok Pro clones (new-user APKs), bundles them, rewrites every tiktok URL
so 'Generate new user' opens the clone APP instead of the website."""
import glob, json, os, re, shutil, struct, subprocess, sys, zipfile
from pathlib import Path

ROOT = Path("QuestiPhone")
SRC  = ROOT / "app" / "src" / "main"
JDIR = SRC / "java"
PKGD = JDIR / "com" / "carter" / "questiphone"
TKD  = SRC / "assets" / "tk"
WORK = Path("tk_build")
NCLONES = max(1, min(9, int(os.environ.get("TIKTOK_CLONES", "3") or "3")))
APK_URL = (os.environ.get("TIKTOK_APK_URL") or "").strip()

def sh(cmd):
    print("+", " ".join(str(x) for x in cmd))
    subprocess.run([str(x) for x in cmd], check=True)

def which(name):
    p = shutil.which(name)
    if p: return p
    roots = [os.environ.get("ANDROID_HOME", ""), os.environ.get("ANDROID_SDK_ROOT", ""),
             "/usr/local/lib/android/sdk"]
    for r in roots:
        if not r: continue
        for pat in ("/build-tools/*/" + name, "/cmdline-tools/*/bin/" + name):
            g = sorted(glob.glob(r + pat))
            if g: return g[-1]
    return name

def axml_package(data):
    if len(data) < 8 or struct.unpack_from("<H", data, 0)[0] != 0x0003: return None
    pos = struct.unpack_from("<H", data, 2)[0]; strings = []
    while pos + 8 <= len(data):
        t, _hs, sz = struct.unpack_from("<HHI", data, pos)
        if sz <= 0: break
        if t == 0x0001:
            cnt, _sc, flags, sstart, _st = struct.unpack_from("<IIIII", data, pos + 8)
            offs = struct.unpack_from("<" + "I" * cnt, data, pos + 28)
            base = pos + sstart; utf8 = bool(flags & 0x100)
            for o in offs:
                p = base + o
                if utf8:
                    n = data[p]; p += 1
                    if n & 0x80: n = ((n & 0x7F) << 8) | data[p]; p += 1
                    m = data[p]; p += 1
                    if m & 0x80: m = ((m & 0x7F) << 8) | data[p]; p += 1
                    strings.append(data[p:p + m].decode("utf-8", "replace"))
                else:
                    n = struct.unpack_from("<H", data, p)[0]; p += 2
                    if n & 0x8000:
                        n = ((n & 0x7FFF) << 16) | struct.unpack_from("<H", data, p)[0]; p += 2
                    strings.append(data[p:p + 2 * n].decode("utf-16le", "replace"))
        elif t == 0x0102:
            name_idx = struct.unpack_from("<I", data, pos + 20)[0]
            if name_idx < len(strings) and strings[name_idx] == "manifest":
                astart, asize, acount = struct.unpack_from("<HHH", data, pos + 24)
                ap = pos + 16 + astart
                for i in range(acount):
                    q = ap + i * asize
                    aname, raw = struct.unpack_from("<II", data, q + 4)
                    if aname < len(strings) and strings[aname] == "package":
                        if raw != 0xFFFFFFFF and raw < len(strings): return strings[raw]
                        dtype = data[q + 15]; dval = struct.unpack_from("<I", data, q + 16)[0]
                        if dtype == 0x03 and dval < len(strings): return strings[dval]
        pos += sz
    return None

def read_package(apk):
    a2 = which("aapt2")
    try:
        o = subprocess.run([a2, "dump", "packagename", str(apk)], capture_output=True, text=True)
        if o.returncode == 0 and o.stdout.strip(): return o.stdout.strip().split()[0]
    except Exception: pass
    try:
        a1 = which("aapt")
        o = subprocess.run([a1, "dump", "badging", str(apk)], capture_output=True, text=True)
        m = re.search(r"package: name='([^']+)'", o.stdout or "")
        if m: return m.group(1)
    except Exception: pass
    with zipfile.ZipFile(apk) as z:
        return axml_package(z.read("AndroidManifest.xml"))


# ---------- 1. find base APK ----------
CANDS = [Path("tiktokpro/base.apk"), Path("base.apk")] \
    + sorted(Path("tiktokpro").glob("*.apk")) \
    + sorted(Path(".").glob("*.apk"))
base = None
for c in CANDS:
    if c.exists():
        base = c
        break
if base is None and APK_URL:
    base = Path("tiktokpro/base.apk")
    base.parent.mkdir(parents=True, exist_ok=True)
    sh(["curl", "-fL", APK_URL, "-o", str(base)])
if base is None:
    base_pkg = (os.environ.get("TIKTOK_PKG") or "com.zhiliaoapp.musically").strip()
    NCLONES = 0
    print("v9: NO APK -> no clones, redirecting to installed", base_pkg)
else:
    base_pkg = read_package(base)
    if not base_pkg:
        sys.exit("v9: could not read package name from " + str(base))
print("v9: base package =", base_pkg, "| clones =", NCLONES)

# ---------- 2. build clones ----------
WORK.mkdir(exist_ok=True); TKD.mkdir(parents=True, exist_ok=True)
clone_names = []
for i in range(1, NCLONES + 1):
    sfx = "x%02d" % i
    if len(base_pkg) < 8 or "." in base_pkg[-len(sfx):] or base_pkg[-len(sfx) - 1] == ".":
        sys.exit("v9: base package too short to rename safely: " + base_pkg)
    new_pkg = base_pkg[:-len(sfx)] + sfx
    clone_names.append(new_pkg)
    ks = WORK / ("ks%d.jks" % i)
    if not ks.exists():
        sh(["keytool", "-genkeypair", "-keystore", ks, "-storepass", "android", "-keypass", "android",
            "-alias", "k", "-keyalg", "RSA", "-keysize", "2048", "-validity", "10000",
            "-dname", "CN=tk%d" % i])
    tmp = WORK / ("c%d.zip" % i)
    olds = [base_pkg.encode(), base_pkg.encode("utf-16le")]
    news = [new_pkg.encode(), new_pkg.encode("utf-16le")]
    with zipfile.ZipFile(base) as zin, zipfile.ZipFile(tmp, "w") as zout:
        for info in zin.infolist():
            fn = info.filename
            if info.is_dir(): continue
            up = fn.upper()
            if up.startswith("META-INF/") and up.rsplit(".", 1)[-1] in ("RSA", "DSA", "EC", "SF", "MF"):
                continue
            data = zin.read(fn)
            if fn == "AndroidManifest.xml" or fn == "resources.arsc" or fn.endswith(".dex") or fn.startswith("assets/"):
                for o, n in zip(olds, news):
                    data = data.replace(o, n)
            ct = zipfile.ZIP_STORED if (fn == "resources.arsc" or fn.endswith(".so")) else info.compress_type
            ni = zipfile.ZipInfo(fn, date_time=info.date_time)
            ni.external_attr = info.external_attr
            zout.writestr(ni, data, compress_type=ct)
    ali = WORK / ("a%d.apk" % i)
    out = TKD / ("tk%d.apk" % i)
    sh([which("zipalign"), "-f", "-p", "4", tmp, ali])
    sh([which("apksigner"), "sign", "--ks", ks, "--ks-pass", "pass:android", "--key-pass", "pass:android",
        "--v1-signing-enabled", "true", "--v2-signing-enabled", "true", "--out", out, ali])
    print("v9: built", out, "as", new_pkg)

(TKD / "tk_config.json").write_text(json.dumps({"base": base_pkg, "clones": clone_names}))

# ---------- 3. TikTokPro.java ----------
TikTokPro = r'''package com.carter.questiphone;

import android.app.PendingIntent;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageInstaller;
import android.net.Uri;
import android.os.Build;
import android.webkit.WebView;
import org.json.JSONArray;
import org.json.JSONObject;
import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.io.OutputStream;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;

public class TikTokPro {
    static String base = "com.zhiliaoapp.musically";
    static JSONArray clones = new JSONArray();
    static boolean cfg = false;
    static int next = 0;

    public static Context app() {
        try {
            Class<?> at = Class.forName("android.app.ActivityThread");
            return (Context) at.getMethod("currentApplication").invoke(null);
        } catch (Throwable t) { return null; }
    }

    static void cfg(Context c) {
        if (cfg || c == null) return;
        cfg = true;
        try {
            InputStream is = c.getAssets().open("tk/tk_config.json");
            ByteArrayOutputStream bo = new ByteArrayOutputStream();
            byte[] b = new byte[8192]; int n;
            while ((n = is.read(b)) > 0) bo.write(b, 0, n);
            is.close();
            JSONObject o = new JSONObject(new String(bo.toByteArray(), "UTF-8"));
            base = o.optString("base", base);
            clones = o.optJSONArray("clones");
            if (clones == null) clones = new JSONArray();
        } catch (Throwable t) { }
    }

    static List<String> list(Context c) {
        cfg(c);
        List<String> l = new ArrayList<String>();
        for (int i = 0; i < clones.length(); i++) {
            String p = clones.optString(i, "");
            if (p.length() > 0) l.add(p);
        }
        if (l.isEmpty()) l.add(base);
        return l;
    }

    static boolean installed(Context c, String pkg) {
        if (c == null || pkg == null || pkg.length() == 0) return false;
        try { c.getPackageManager().getApplicationInfo(pkg, 0); return true; }
        catch (Throwable t) { return false; }
    }

    static String pick(Context c) {
        if (c == null) return null;
        List<String> all = list(c);
        int n = all.size();
        for (int k = 0; k < n; k++) {
            String p = all.get((next + k) % n);
            if (installed(c, p)) { next = (next + k + 1) % n; return p; }
        }
        installClone(c, 0);
        next = n > 0 ? 1 % n : 0;
        return all.get(0);
    }

    static String intentUrl(String url, String pkg) {
        String u = url == null ? "www.tiktok.com" : url.trim();
        int i = u.indexOf("://");
        if (i >= 0) u = u.substring(i + 3);
        if (u.equals("www.tiktok.com")) u = u + "/";
        return "intent://" + u + "#Intent;scheme=https;package=" + pkg + ";end";
    }

    public static String link(String url) {
        Context c = app();
        String p = pick(c);
        return p == null ? url : intentUrl(url, p);
    }

    public static Intent intent(String url) {
        Context c = app();
        String p = pick(c);
        if (p != null) {
            try {
                Intent i = Intent.parseUri(intentUrl(url, p), Intent.URI_INTENT_SCHEME);
                i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                return i;
            } catch (Throwable t) { }
        }
        Intent i = new Intent(Intent.ACTION_VIEW, Uri.parse(url));
        i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
        return i;
    }

    public static void open(String url) {
        Context c = app();
        if (c == null) return;
        try { c.startActivity(intent(url)); }
        catch (Throwable t) {
            try { c.startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(url)).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); }
            catch (Throwable e) { }
        }
    }

    public static void load(WebView w, String url) {
        if (w == null) return;
        if (url != null && url.contains("tiktok.com")) { open(url); return; }
        if (url != null && url.startsWith("intent:")) {
            try {
                Intent i = Intent.parseUri(url, Intent.URI_INTENT_SCHEME);
                i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                w.getContext().startActivity(i);
                return;
            } catch (Throwable t) { }
        }
        w.loadUrl(url);
    }

    public static void load(WebView w, String url, Map<String, String> h) { load(w, url); }

    public static void boot(final Context c) {
        cfg(c);
        new Thread(new Runnable() {
            public void run() {
                try {
                    List<String> all = list(c);
                    for (int i = 0; i < all.size(); i++)
                        if (!installed(c, all.get(i))) installClone(c, i);
                } catch (Throwable t) { }
            }
        }).start();
    }

    public static void installClone(Context c, int slot) {
        if (c == null) return;
        InputStream in = null; PackageInstaller.Session ses = null;
        try {
            PackageInstaller pi = c.getPackageManager().getPackageInstaller();
            PackageInstaller.SessionParams sp =
                new PackageInstaller.SessionParams(PackageInstaller.SessionParams.MODE_FULL_INSTALL);
            int id = pi.createSession(sp);
            ses = pi.openSession(id);
            in = c.getAssets().open("tk/tk" + (slot + 1) + ".apk");
            OutputStream out = ses.openWrite("base.apk", 0, -1);
            byte[] b = new byte[65536]; int n;
            while ((n = in.read(b)) > 0) out.write(b, 0, n);
            out.flush(); ses.fsync(out); out.close(); in.close();
            int fl = PendingIntent.FLAG_UPDATE_CURRENT;
            if (Build.VERSION.SDK_INT >= 31) fl |= PendingIntent.FLAG_MUTABLE;
            PendingIntent pend = PendingIntent.getBroadcast(c, id,
                new Intent("com.carter.questiphone.TK_INSTALLED").setPackage(c.getPackageName()), fl);
            ses.commit(pend.getIntentSender());
        } catch (Throwable t) {
            try { if (in != null) in.close(); } catch (Throwable e) { }
            try { if (ses != null) ses.abandon(); } catch (Throwable e) { }
        }
    }
}
'''
PKGD.mkdir(parents=True, exist_ok=True)
(PKGD / "TikTokPro.java").write_text(TikTokPro, encoding="utf-8")
print("v9: wrote TikTokPro.java")

# ---------- 4. rewire tiktok URLs + loadUrl ----------
INTENT_RE = re.compile(r'new\s+Intent\s*\(\s*(?:Intent\.)?ACTION_VIEW\s*,\s*Uri\.parse\s*\(\s*"(https?://[^"]*tiktok\.com[^"]*)"\s*\)\s*\)')
URL_RE    = re.compile(r'"(https?://[^"]*tiktok\.com[^"]*)"')
LOAD_RE   = re.compile(r'(?<![\w.])(\w+(?:\.\w+)*)\.loadUrl\s*\(\s*')
patched = 0
for f in sorted(JDIR.rglob("*.java")):
    if f.name == "TikTokPro.java": continue
    s = f.read_text(encoding="utf-8"); o = s
    s, n1 = INTENT_RE.subn(lambda m: 'TikTokPro.intent("%s")' % m.group(1), s)
    s, n2 = URL_RE.subn(lambda m: 'TikTokPro.link("%s")' % m.group(1), s)
    s, n3 = LOAD_RE.subn(r'TikTokPro.load(\1, ', s)
    if s != o:
        f.write_text(s, encoding="utf-8"); patched += n1 + n2 + n3
        print("v9: rewired %s  (intents=%d urls=%d loadUrl=%d)" % (f, n1, n2, n3))
print("v9: total tiktok hooks =", patched)
if patched == 0:
    print("v9: WARNING - no tiktok.com URL found in java sources; check PhoneUi.java for how 'Generate new user' opens TikTok")

# ---------- 5. boot() in Activity.onCreate ----------
for f in sorted(JDIR.rglob("*.java")):
    if f.name == "TikTokPro.java": continue
    s = f.read_text(encoding="utf-8")
    if ("TikTokPro.boot" not in s) and (re.search(r'extends\s+\w*Activity', s) or f.name == "MainActivity.java"):
        s2 = re.sub(r'(super\.onCreate\s*\([^;]*\)\s*;)',
                    r'\1\n        com.carter.questiphone.TikTokPro.boot(this);', s, count=1)
        if s2 != s:
            f.write_text(s2, encoding="utf-8"); print("v9: boot() ->", f)

# ---------- 6. manifest permissions + queries ----------
mf = next(SRC.rglob("AndroidManifest.xml"))
m = mf.read_text(encoding="utf-8")
if "REQUEST_INSTALL_PACKAGES" not in m:
    pk = "".join('        <package android:name="%s"/>\n' % p for p in [base_pkg] + clone_names)
    block = ('    <uses-permission android:name="android.permission.REQUEST_INSTALL_PACKAGES"/>\n'
             '    <uses-permission android:name="android.permission.QUERY_ALL_PACKAGES"/>\n'
             '    <queries>\n' + pk +
             '        <intent><action android:name="android.intent.action.VIEW"/>'
             '<data android:scheme="https"/></intent>\n    </queries>\n\n    <application')
    m = m.replace("<application", block, 1)
    mf.write_text(m, encoding="utf-8"); print("v9: manifest patched")

shutil.rmtree(WORK, ignore_errors=True)
print("v9: DONE  clones:", ", ".join(clone_names))
