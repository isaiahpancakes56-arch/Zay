# v7_fix.py - run AFTER make_zip.py (v5) and v6_qr.py
# CI step: "2d v7 code inbox + QR + reset + app-first"  ->  python3 v7_fix.py
#
# Fixed in this revision:
#   - patch() is idempotent: skips anything already applied (safe to re-run after a partial run)
#   - patch() has fallback "need" markers so a v7.3-variant file does not kill the run
#   - Inbox.java reads INBOX + Spam + All Mail and returns the NEWEST TikTok code
#   - Gmail app password no longer goes into cloud backups (android:allowBackup="false")
#   - add_deps() checks the exact dependency coordinate, not the substring "android-mail"
#   - launchTikTokPro() is debounced so bind()+newIdentity() cannot double-launch the app
#   - ClipboardManager fully qualified in dialogs (no missing-import compile risk)
#   - "none found" messages now say Inbox + Spam
import os

ROOT = "QuestiPhone"
J = "app/src/main/java/com/carter/questiphone/"


def w(rel, txt):
    p = os.path.join(ROOT, *rel.split("/"))
    d = os.path.dirname(p)
    if d and not os.path.isdir(d):
        os.makedirs(d)
    open(p, "w", encoding="utf-8", newline="\n").write(txt)


def patch(rel, old, new, need=None):
    """Idempotent patch: returns early when `new` is already in the file.
    If the exact `old` anchor is gone but all `need` markers exist, the file
    already carries an equivalent variant (e.g. v7.3), so skip instead of dying."""
    p = os.path.join(ROOT, *rel.split("/"))
    if not os.path.isfile(p):
        raise SystemExit("v7: missing " + p + " (run make_zip + v6_qr first)")
    s = open(p, encoding="utf-8").read()
    if new in s:
        return
    if old in s:
        open(p, "w", encoding="utf-8", newline="\n").write(s.replace(old, new, 1))
        return
    if need and all(t in s for t in need):
        return
    raise SystemExit("v7: anchor not found in " + rel + ": " + old[:70].replace("\n", " "))


INBOX_JAVA = r'''package com.carter.questiphone;

import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.util.Properties;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

import javax.mail.Address;
import javax.mail.BodyPart;
import javax.mail.Folder;
import javax.mail.Message;
import javax.mail.Multipart;
import javax.mail.Part;
import javax.mail.Session;
import javax.mail.Store;

/** v7: reads the newest TikTok 6-digit code from Gmail - Inbox, Spam and All Mail (IMAP + 16-char app password). */
public class Inbox {

    static final Pattern NEAR = Pattern.compile("(?i)(?:code|verification|verify|passcode|login|secure)[^0-9]{0,70}([0-9]{6})(?![0-9])");
    static final Pattern BARE = Pattern.compile("(?<![0-9])([0-9]{6})(?![0-9])");

    /** folder name, how many newest messages to scan. Gmail spells Spam/All Mail differently per locale. */
    static final Object[][] BOXES = {
            {"INBOX", 30},
            {"[Gmail]/Spam", 30},
            {"[Google Mail]/Spam", 30},
            {"Spam", 30},
            {"[Gmail]/All Mail", 40},
            {"[Google Mail]/All Mail", 40},
    };

    public static String latestCode(String user, String pass) throws Exception {
        Properties props = new Properties();
        props.setProperty("mail.store.protocol", "imaps");
        props.setProperty("mail.imaps.ssl.enable", "true");
        props.setProperty("mail.imaps.connectiontimeout", "20000");
        props.setProperty("mail.imaps.timeout", "30000");
        Session ses = Session.getInstance(props);
        Store store = ses.getStore("imaps");
        String pw = pass == null ? "" : pass.replace(" ", "");
        store.connect("imap.gmail.com", 993, user, pw);
        try {
            String bestFrom = null;
            long bestFromT = Long.MIN_VALUE;
            String bestAny = null;
            long bestAnyT = Long.MIN_VALUE;
            for (Object[] b : BOXES) {
                String name = (String) b[0];
                int limit = ((Integer) b[1]).intValue();
                Folder f = null;
                try {
                    f = store.getFolder(name);
                    if (f == null || !f.exists()) continue;
                    f.open(Folder.READ_ONLY);
                    int total = f.getMessageCount();
                    if (total <= 0) continue;
                    int from = Math.max(1, total - limit + 1);
                    Message[] msgs = f.getMessages(from, total);
                    for (int i = msgs.length - 1; i >= 0; i--) {
                        Message m = msgs[i];
                        String from_;
                        try {
                            Address[] a = m.getFrom();
                            from_ = (a == null || a.length == 0) ? "" : String.valueOf(a[0]).toLowerCase();
                        } catch (Exception ex) { from_ = ""; }
                        String subj = safe(m.getSubject());
                        String body = text(m);
                        String all = subj + "\n" + body;
                        boolean ttFrom = from_.contains("tiktok") || from_.contains("musical.ly") || from_.contains("bytedance");
                        boolean ttAny = ttFrom || all.toLowerCase().contains("tiktok");
                        if (!ttAny) continue;
                        String code = codeIn(all);
                        if (code == null) continue;
                        long t = when(m);
                        if (ttFrom) {
                            if (t > bestFromT) { bestFromT = t; bestFrom = code; }
                        } else {
                            if (t > bestAnyT) { bestAnyT = t; bestAny = code; }
                        }
                    }
                } catch (Exception ignored) {
                } finally {
                    if (f != null) {
                        try { if (f.isOpen()) f.close(false); } catch (Exception ignored) {}
                    }
                }
            }
            if (bestFrom != null) return bestFrom;
            return bestAny;
        } finally {
            try { store.close(); } catch (Exception ignored) {}
        }
    }

    static long when(Message m) {
        try { if (m.getReceivedDate() != null) return m.getReceivedDate().getTime(); } catch (Exception ignored) {}
        try { if (m.getSentDate() != null) return m.getSentDate().getTime(); } catch (Exception ignored) {}
        return 0L;
    }

    static String codeIn(String text) {
        if (text == null) return null;
        Matcher m = NEAR.matcher(text);
        if (m.find()) return m.group(1);
        m = BARE.matcher(text);
        if (m.find()) return m.group(1);
        return null;
    }

    static String safe(String s) { return s == null ? "" : s; }

    static String text(Part p) {
        try {
            Object c = p.getContent();
            if (c instanceof String) return (String) c;
            if (c instanceof Multipart) {
                Multipart mp = (Multipart) c;
                StringBuilder sb = new StringBuilder();
                int n = Math.min(mp.getCount(), 8);
                for (int i = 0; i < n; i++) {
                    BodyPart bp = mp.getBodyPart(i);
                    String ct = safe(bp.getContentType()).toLowerCase();
                    if (ct.contains("text/") || ct.contains("multipart/")) sb.append(text(bp)).append('\n');
                }
                return sb.toString();
            }
            if (c instanceof InputStream) {
                String ct = safe(p.getContentType()).toLowerCase();
                if (!ct.contains("text/")) return "";
                InputStream in = (InputStream) c;
                ByteArrayOutputStream bo = new ByteArrayOutputStream();
                byte[] buf = new byte[4096];
                int n;
                while ((n = in.read(buf)) > 0) bo.write(buf, 0, n);
                return new String(bo.toByteArray(), "UTF-8");
            }
        } catch (Exception ignored) {}
        return "";
    }
}
'''


PATCHES = [
    # --- Persona.java
    ("app/src/main/java/com/carter/questiphone/Persona.java",
     r'''        String base = sp.getString("base_local", "carter");''',
     r'''        String base = sp.getString("base_local", "isaiahpancakes56");''',
     ["migrateBase"]),

    # --- Persona.java
    ("app/src/main/java/com/carter/questiphone/Persona.java",
     r'''    public static void setBase(Context c, int phone, String email) {
        String t = email == null ? "" : email.trim();
        if (t.isEmpty()) return;''',
     r'''    /** v7: every alias is isaiahpancakes56.<handle>@gmail.com - Gmail ignores the dots and delivers it to your one inbox. */
    public static final String INBOX = "isaiahpancakes56@gmail.com";
    public static final String INBOX_LOCAL = "isaiahpancakes56";

    /** Points every phone's aliases at the real Gmail inbox (runs once; your own custom base is kept). */
    public static void migrateBase(Context c, int phone) {
        SharedPreferences sp = c.getSharedPreferences(prefs(phone), 0);
        if (sp.getBoolean("base_custom", false)) return;
        if (!INBOX_LOCAL.equals(sp.getString("base_local", ""))
                || !"gmail.com".equals(sp.getString("base_domain", "gmail.com"))) {
            sp.edit().putString("base_local", INBOX_LOCAL).putString("base_domain", "gmail.com").apply();
        }
    }

    /** Rewrites a saved identity's email to the current base so the 6-digit code lands in isaiahpancakes56@gmail.com. */
    public static Persona fixEmail(Context c, int phone, Persona p) {
        SharedPreferences sp = c.getSharedPreferences(prefs(phone), 0);
        String base = sp.getString("base_local", INBOX_LOCAL);
        String dom = sp.getString("base_domain", "gmail.com");
        String want = base + "." + p.handle + "@" + dom;
        if (p.email == null || !p.email.equalsIgnoreCase(want)) {
            p.email = want;
            sp.edit().putString("email", want).apply();
        }
        return p;
    }

    /** Full reset for one phone: forget the saved identity + counter, so the next user is #1 again. */
    public static void reset(Context c, int phone) {
        c.getSharedPreferences(prefs(phone), 0).edit()
                .putInt("index", 0)
                .putBoolean("used", false)
                .remove("handle").remove("email").remove("password")
                .apply();
    }

    public static void setBase(Context c, int phone, String email) {
        String t = email == null ? "" : email.trim();
        if (t.isEmpty()) return;
        c.getSharedPreferences(prefs(phone), 0).edit().putBoolean("base_custom", true).apply();''',
     ["base_custom", "migrateBase"]),

    # --- TikTokProActivity.java
    ("app/src/main/java/com/carter/questiphone/TikTokProActivity.java",
     r'''    TextView vHandle, vEmail, vPass, vBirth, vInvite, vChip, vStatus, vTitle;''',
     r'''    TextView vHandle, vEmail, vPass, vBirth, vInvite, vChip, vStatus, vTitle, vCode;
    String lastCode = "";
    android.content.SharedPreferences inboxPrefs() { return getSharedPreferences("tt_inbox", 0); }''',
     ["vCode", "lastCode", "inboxPrefs()"]),

    # --- TikTokProActivity.java
    ("app/src/main/java/com/carter/questiphone/TikTokProActivity.java",
     r'''        farm = Farm.load(this);
        fresh = (it != null && it.getBooleanExtra("fresh", false)) || farm.newUserOnLaunch(phone);
        p = fresh ? Persona.next(this, phone) : Persona.current(this, phone);''',
     r'''        farm = Farm.load(this);
        Persona.migrateBase(this, phone);
        fresh = (it != null && it.getBooleanExtra("fresh", false)) || farm.newUserOnLaunch(phone);
        p = fresh ? Persona.next(this, phone) : Persona.current(this, phone);
        p = Persona.fixEmail(this, phone, p);''',
     ["Persona.migrateBase", "Persona.fixEmail"]),

    # --- TikTokProActivity.java
    ("app/src/main/java/com/carter/questiphone/TikTokProActivity.java",
     r'''        vStatus.setText((fresh ? "New user #" : "User #") + p.index + " \u00B7 Phone " + phone
                + " \u00B7 cookies wiped \u00B7 @" + p.handle);
    }''',
     r'''        vStatus.setText((fresh ? "New user #" : "User #") + p.index + " \u00B7 Phone " + phone
                + " \u00B7 cookies wiped \u00B7 @" + p.handle);
        if (fresh) {
            copy(p.email, "New user #" + p.index + " \u2014 email copied");
            h.postDelayed(() -> {
                if (launchTikTokPro())
                    vStatus.setText("New user #" + p.index + " \u2192 TikTok Pro app \u00B7 @" + p.handle);
            }, 700);
        }
    }''',
     ["if (fresh)"]),

    # --- TikTokProActivity.java
    ("app/src/main/java/com/carter/questiphone/TikTokProActivity.java",
     r'''        root.addView(hs, lp(-1, -2));''',
     r'''        root.addView(hs, lp(-1, -2));

        LinearLayout quick = new LinearLayout(this);
        quick.setGravity(Gravity.CENTER_VERTICAL);
        quick.setPadding(0, dpi(5), 0, 0);
        quick.addView(btn("Scan QR", 0xFF25F4EE, 0xFF05161A, v -> openScan()));
        quick.addView(btn("Get code", 0xFF19D95A, 0xFF05230F, v -> getCode()));
        quick.addView(btn("Code", 0xFF26262F, 0xFFFFFFFF, v -> codeDialog()));
        quick.addView(btn("Reset app", 0xFFFF5A73, 0xFF16161A, v -> resetTikTokApp()));
        root.addView(quick, lp(-1, -2));

        vCode = new TextView(this);
        vCode.setText("CODE \u2014 tap Get code (checks Inbox + Spam of " + Persona.INBOX + ")");
        vCode.setTextColor(0xFF25F4EE);
        vCode.setTextSize(TypedValue.COMPLEX_UNIT_PX, dp(16));
        vCode.setTypeface(Typeface.create("monospace", Typeface.BOLD));
        vCode.setSingleLine(true);
        vCode.setEllipsize(TextUtils.TruncateAt.END);
        vCode.setPadding(dpi(2), dpi(2), dpi(2), dpi(2));
        vCode.setOnClickListener(v -> { if (lastCode != null && !lastCode.isEmpty()) copy(lastCode, "Code copied"); else codeDialog(); });
        root.addView(vCode, lp(-1, -2));''',
     ["codeDialog()"]),

    # --- TikTokProActivity.java
    ("app/src/main/java/com/carter/questiphone/TikTokProActivity.java",
     r'''            } else if (manual) {
                vStatus.setText("No sign-up form yet \u2014 reach the email form, then tap Autofill");
            }
        });
    }''',
     r'''            } else if (manual) {
                vStatus.setText("No sign-up form yet \u2014 reach the email form, then tap Autofill");
            }
            if (lastCode != null && !lastCode.isEmpty()) fillCode(false);
        });
    }

    // ================= v7: Gmail 6-digit code -> screen + TikTok boxes =================
    private static final java.util.regex.Pattern SIX = java.util.regex.Pattern.compile("[0-9]{6}");

    static String codeJs(String code) {
        return "(function(C){var ins=[].slice.call(document.querySelectorAll('input')).filter(function(e){"
                + "return e.getClientRects().length>0&&e.offsetParent!==null&&e.type!=='hidden'&&e.type!=='password'&&e.type!=='email'&&!e.disabled&&!e.readOnly;});"
                + "function set(e,v){try{var d=Object.getOwnPropertyDescriptor(Object.getPrototypeOf(e),'value');if(d&&d.set){d.set.call(e,v);}else{e.value=v;}}catch(x){e.value=v;}"
                + "try{e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}));}catch(x){}return true;}"
                + "function hint(i){return ((i.name||'')+' '+(i.id||'')+' '+(i.placeholder||'')+' '+(i.getAttribute('aria-label')||'')+' '+(i.autocomplete||'')).toLowerCase();}"
                + "var one=ins.filter(function(i){return i.maxLength===1||(i.getAttribute('maxlength')||'')==='1';});"
                + "if(one.length>=4){for(var k=0;k<one.length&&k<C.length;k++){try{one[k].focus();}catch(x){}set(one[k],C.charAt(k));}return one.length;}"
                + "var h=ins.filter(function(i){return /code|otp|verif|pin|one-time/.test(hint(i));});"
                + "var t=h.filter(function(i){return i.type==='tel'||i.type==='number'||i.type==='text';})[0];"
                + "if(!t){t=ins.filter(function(i){return (i.type==='tel'||i.type==='number'||i.type==='text')&&(i.maxLength<0||i.maxLength>=4);})[0];}"
                + "if(!t){t=ins.filter(function(i){return !i.value;})[0];}"
                + "if(!t)return 0;try{t.focus();}catch(x){}set(t,C);return 1;})('" + code + "')";
    }

    private void fillCode(boolean announce) {
        if (web == null || lastCode == null || lastCode.isEmpty()) return;
        final String c = lastCode;
        web.evaluateJavascript(codeJs(c), val -> {
            int n = 0;
            try { n = Integer.parseInt(val == null ? "0" : val.replace("\"", "").trim()); } catch (Exception ignored) {}
            if (announce || n > 0)
                vCode.setText("CODE  " + c + (n > 0 ? "  \u2713 filled" : "  \u2014 tap the code boxes, then tap Code"));
        });
    }

    private void applyCode(String raw) {
        if (raw == null) return;
        java.util.regex.Matcher m = SIX.matcher(raw);
        if (!m.find()) { vStatus.setText("That is not a 6-digit code"); return; }
        lastCode = m.group(0);
        vCode.setText("CODE  " + lastCode + "  \u00B7  tap to copy");
        copy(lastCode, "Code " + lastCode + " copied");
        vStatus.setText("Code " + lastCode + " \u2014 filling into TikTok\u2026");
        fillCode(true);
        h.postDelayed(() -> fillCode(true), 900);
        h.postDelayed(() -> fillCode(true), 2400);
    }

    private void getCode() {
        final String user = inboxPrefs().getString("user", Persona.INBOX);
        final String pass = inboxPrefs().getString("pass", "");
        if (pass == null || pass.trim().isEmpty()) { passDialog(); return; }
        vStatus.setText("Checking Gmail Inbox + Spam\u2026");
        vCode.setText("CODE \u2014 checking Inbox + Spam\u2026");
        new Thread(() -> {
            String code = null; String err = null;
            try { code = Inbox.latestCode(user, pass); }
            catch (Throwable t) { err = t.getClass().getSimpleName() + ": " + t.getMessage(); }
            final String fc = code, fe = err;
            h.post(() -> {
                if (fc != null && !fc.isEmpty()) { applyCode(fc); return; }
                vCode.setText("CODE \u2014 none in Inbox/Spam yet");
                if (fe != null) vStatus.setText("Gmail: " + (fe.length() > 80 ? fe.substring(0, 80) : fe) + " \u2014 check Spam, or tap Code to type it");
                else vStatus.setText("No TikTok code in Inbox or Spam yet \u2014 open Gmail (check Spam), copy the 6 digits, tap Code");
            });
        }).start();
    }

    private void codeDialog() {
        final android.widget.EditText et = new android.widget.EditText(this);
        et.setSingleLine(true);
        et.setInputType(android.text.InputType.TYPE_CLASS_NUMBER);
        et.setText(lastCode == null ? "" : lastCode);
        et.setHint("6-digit code");
        try {
            android.content.ClipboardManager cm = (android.content.ClipboardManager) getSystemService(CLIPBOARD_SERVICE);
            if (et.getText().length() == 0 && cm != null && cm.hasPrimaryClip() && cm.getPrimaryClip() != null
                    && cm.getPrimaryClip().getItemCount() > 0) {
                CharSequence cs = cm.getPrimaryClip().getItemAt(0).coerceToText(this);
                java.util.regex.Matcher m = SIX.matcher(cs == null ? "" : cs.toString());
                if (m.find()) et.setText(m.group(0));
            }
        } catch (Throwable ignored) {}
        LinearLayout box = new LinearLayout(this);
        box.setOrientation(LinearLayout.VERTICAL);
        box.setPadding(dpi(20), dpi(8), dpi(20), 0);
        TextView tv = new TextView(this);
        tv.setText("Code sent to " + p.email + "\n\u2192 lands in " + Persona.INBOX + " (Inbox or Spam)");
        tv.setTextSize(TypedValue.COMPLEX_UNIT_PX, dp(12));
        tv.setTextColor(0xFF9BB4D6);
        box.addView(tv, lp(-1, -2));
        box.addView(et, lp(-1, -2));
        new android.app.AlertDialog.Builder(this)
                .setTitle("TikTok 6-digit code")
                .setView(box)
                .setPositiveButton("Fill", (d, w2) -> applyCode(et.getText().toString()))
                .setNeutralButton("Gmail login", (d, w2) -> passDialog())
                .setNegativeButton("Open Gmail", (d, w2) -> openGmail())
                .show();
    }

    private void passDialog() {
        LinearLayout box = new LinearLayout(this);
        box.setOrientation(LinearLayout.VERTICAL);
        box.setPadding(dpi(20), dpi(8), dpi(20), 0);
        TextView tv = new TextView(this);
        tv.setText("Auto-read the code from Gmail Inbox + Spam. Use a 16-character Google App Password (myaccount.google.com/apppasswords), not your normal password.");
        tv.setTextSize(TypedValue.COMPLEX_UNIT_PX, dp(11));
        tv.setTextColor(0xFF9BB4D6);
        box.addView(tv, lp(-1, -2));
        final android.widget.EditText u = new android.widget.EditText(this);
        u.setSingleLine(true);
        u.setText(inboxPrefs().getString("user", Persona.INBOX));
        u.setHint("gmail address");
        box.addView(u, lp(-1, -2));
        final android.widget.EditText pw = new android.widget.EditText(this);
        pw.setSingleLine(true);
        pw.setInputType(android.text.InputType.TYPE_CLASS_TEXT | android.text.InputType.TYPE_TEXT_VARIATION_PASSWORD);
        pw.setText(inboxPrefs().getString("pass", ""));
        pw.setHint("16-char app password");
        box.addView(pw, lp(-1, -2));
        new android.app.AlertDialog.Builder(this)
                .setTitle("Gmail inbox login")
                .setView(box)
                .setPositiveButton("Save + get code", (d, w2) -> {
                    inboxPrefs().edit().putString("user", u.getText().toString().trim())
                            .putString("pass", pw.getText().toString().trim()).apply();
                    getCode();
                })
                .setNegativeButton("Cancel", null)
                .show();
    }

    private void openGmail() {
        try {
            Intent gm = getPackageManager().getLaunchIntentForPackage("com.google.android.gm");
            if (gm != null) { gm.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK); startActivity(gm); return; }
        } catch (Throwable ignored) {}
        try {
            startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse("https://mail.google.com/mail/mu/?hl=en&q=tiktok")));
        } catch (Throwable t) { toast("Open Gmail and search tiktok"); }
    }''',
     ["fillCode("]),

    # --- TikTokProActivity.java
    ("app/src/main/java/com/carter/questiphone/TikTokProActivity.java",
     r'''    private void newIdentity() {
        fresh = true;
        p = Persona.next(this, phone);
        bind();
        clearWeb();
        load(Farm.signupUrl(farm, phone));
        vStatus.setText("New user #" + p.index + " on Phone " + phone + " \u2014 @" + p.handle + ", web data wiped");
    }''',
     r'''    private void newIdentity() {
        fresh = true;
        p = Persona.next(this, phone);
        bind();
        clearWeb();
        copy(p.email, "New user #" + p.index + " @" + p.handle + " \u2014 email copied");
        if (launchTikTokPro()) {
            vStatus.setText("New user #" + p.index + " on Phone " + phone + " \u2014 @" + p.handle + " \u2192 TikTok Pro app (email copied)");
        } else {
            load(Farm.signupUrl(farm, phone));
            vStatus.setText("New user #" + p.index + " on Phone " + phone + " \u2014 @" + p.handle + " (no TikTok app \u2192 web signup)");
        }
    }''',
     ["launchTikTokPro", "newIdentity"]),

    # --- TikTokProActivity.java
    ("app/src/main/java/com/carter/questiphone/TikTokProActivity.java",
     r'''    private void resetTikTokApp() {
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
    }''',
     r'''    private void resetTikTokApp() {
        new android.app.AlertDialog.Builder(this)
                .setTitle("Reset TikTok Pro \u00B7 Phone " + phone)
                .setMessage("Wipes cookies + web data, clears the saved code and rolls a brand-new user on Phone " + phone
                        + ".\n\nWas: @" + p.handle + " / " + p.email
                        + "\n\nDoes not touch the TikTok app's own storage. To fully reset the app itself: Android Settings \u2192 Apps \u2192 TikTok Pro \u2192 Storage \u2192 Clear storage.")
                .setPositiveButton("RESET", (d, w2) -> doResetTikTok())
                .setNegativeButton("Cancel", null)
                .show();
    }

    private void doResetTikTok() {
        clearWeb();
        try {
            CookieManager cm = CookieManager.getInstance();
            cm.removeAllCookies(null);
            cm.flush();
        } catch (Throwable ignored) {}
        try { if (web != null) web.loadUrl("about:blank"); } catch (Throwable ignored) {}
        Persona.reset(this, phone);
        lastCode = "";
        fresh = true;
        p = Persona.next(this, phone);
        bind();
        vCode.setText("CODE \u2014 tap Get code");
        copy(p.email, "New user #" + p.index + " @" + p.handle + " \u2014 email copied");
        load(Farm.signupUrl(farm, phone));
        vStatus.setText("TikTok Pro reset \u2014 Phone " + phone + " \u2192 user #" + p.index + " @" + p.handle + " \u2192 " + p.email);
        toast("TikTok Pro reset \u2713 user #" + p.index + " @" + p.handle);
    }''',
     ["doResetTikTok"]),

    # --- TikTokProActivity.java
    ("app/src/main/java/com/carter/questiphone/TikTokProActivity.java",
     r'''    private void openTikTok() {
        for (String pk : TT_PKGS) {
            Intent i = getPackageManager().getLaunchIntentForPackage(pk);
            if (i != null) {
                try { startActivity(i); return; } catch (Exception ignored) {}
            }
        }
        load("https://www.tiktok.com/foryou");
        toast("App not installed \u2014 opening tiktok.com");
    }''',
     r'''    /** v7: finds the installed TikTok Pro / TikTok app (label or package) - Pro wins over plain TikTok, web is last. */
    Intent findTikTokApp() {
        Intent best = null;
        int bestScore = -1;
        try {
            Intent q = new Intent(Intent.ACTION_MAIN);
            q.addCategory(Intent.CATEGORY_LAUNCHER);
            java.util.List<android.content.pm.ResolveInfo> all = getPackageManager().queryIntentActivities(q, 0);
            for (android.content.pm.ResolveInfo ri : all) {
                String pkg = ri.activityInfo.packageName.toLowerCase();
                String label = String.valueOf(ri.loadLabel(getPackageManager())).toLowerCase();
                boolean tt = pkg.contains("tiktok") || pkg.contains("musically") || pkg.contains("trill")
                        || pkg.contains("zhiliao") || label.contains("tiktok");
                if (!tt) continue;
                int score = 1;
                if (label.contains("pro")) score += 10;
                if (pkg.contains(".pro") || pkg.contains("trill")) score += 4;
                if (label.contains("lite") || pkg.contains(".lite")) score -= 4;
                if (score > bestScore) {
                    bestScore = score;
                    best = new Intent(Intent.ACTION_MAIN);
                    best.addCategory(Intent.CATEGORY_LAUNCHER);
                    best.setClassName(ri.activityInfo.packageName, ri.activityInfo.name);
                    best.setFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                }
            }
        } catch (Throwable ignored) {}
        return best;
    }

    private static long lastLaunchAt = 0L;

    private boolean launchTikTokPro() {
        long now = System.currentTimeMillis();
        if (now - lastLaunchAt < 1500L) return true;
        Intent i = findTikTokApp();
        if (i == null) return false;
        try { startActivity(i); lastLaunchAt = now; return true; } catch (Throwable t) { return false; }
    }

    private void openTikTok() {
        if (launchTikTokPro()) return;
        load("https://www.tiktok.com/foryou");
        toast("TikTok app not installed \u2014 opening tiktok.com");
    }''',
     ["findTikTokApp"]),

    # --- TikTokProActivity.java
    ("app/src/main/java/com/carter/questiphone/TikTokProActivity.java",
     r'''        copy(raw, "Code copied");
        if (url != null) {
            load(url);
            vStatus.setText(hd != null ? ("Code \u2192 @" + hd + " \u2192 profile") : ("Code \u2192 " + url));
        } else {
            vStatus.setText("Code: " + raw);
        }''',
     r'''        copy(raw, "Code copied");
        if (vCode != null) vCode.setText(hd != null ? ("QR \u2192 @" + hd + "  \u00B7 loading profile")
                : ("QR \u2192 " + (raw.length() > 30 ? raw.substring(0, 30) + "\u2026" : raw)));
        if (url != null) {
            load(url);
            vStatus.setText(hd != null ? ("QR code \u2192 @" + hd + " \u2192 TikTok profile") : ("QR code \u2192 " + url));
        } else {
            vStatus.setText("QR code: " + raw);
        }''',
     ["vCode.setText"]),

    # --- QrScanActivity.java
    ("app/src/main/java/com/carter/questiphone/QrScanActivity.java",
     r'''        try {
            Result r = reader.decodeWithState(bitmap(rotate90(data, w, h), h, w));
            if (r != null) return r.getText();
        } catch (Throwable ignored) {}
        return null;''',
     r'''        try {
            Result r = reader.decodeWithState(bitmap(rotate90(data, w, h), h, w));
            if (r != null) return r.getText();
        } catch (Throwable ignored) {}
        try {
            byte[] r180 = rotate90(rotate90(data, w, h), h, w);
            Result r = reader.decodeWithState(bitmap(r180, w, h));
            if (r != null) return r.getText();
        } catch (Throwable ignored) {}
        try {
            byte[] r270 = rotate90(rotate90(rotate90(data, w, h), h, w), w, h);
            Result r = reader.decodeWithState(bitmap(r270, h, w));
            if (r != null) return r.getText();
        } catch (Throwable ignored) {}
        return null;''',
     ["rotate90(rotate90"]),

    # --- QrScanActivity.java
    ("app/src/main/java/com/carter/questiphone/QrScanActivity.java",
     r'''        btns.addView(btn("Scan again", 0x33FFFFFF, 0xFFFFFFFF, v -> rescan()));''',
     r'''        btns.addView(btn("Type code", 0x33FFFFFF, 0xFFFFFFFF, v -> typeCode()));
        btns.addView(btn("Scan again", 0x33FFFFFF, 0xFFFFFFFF, v -> rescan()));''',
     ["typeCode()"]),

    # --- QrScanActivity.java
    ("app/src/main/java/com/carter/questiphone/QrScanActivity.java",
     r'''    private void rescan() {''',
     r'''    private void typeCode() {
        final android.widget.EditText et = new android.widget.EditText(this);
        et.setSingleLine(true);
        et.setHint("@handle, tiktok.com/@user, link, or 6-digit code");
        try {
            android.content.ClipboardManager cm = (android.content.ClipboardManager) getSystemService(CLIPBOARD_SERVICE);
            if (cm != null && cm.hasPrimaryClip() && cm.getPrimaryClip() != null && cm.getPrimaryClip().getItemCount() > 0) {
                CharSequence cs = cm.getPrimaryClip().getItemAt(0).coerceToText(this);
                if (cs != null) et.setText(cs.toString().trim());
            }
        } catch (Throwable ignored) {}
        new android.app.AlertDialog.Builder(this)
                .setTitle("Type / paste the code")
                .setView(et)
                .setPositiveButton("Use", (d, w2) -> {
                    String t = et.getText().toString().trim();
                    if (!t.isEmpty()) onFound(t);
                })
                .setNegativeButton("Cancel", null)
                .show();
    }

    private void rescan() {''',
     ["private void typeCode()"]),

    # --- MainActivity.java
    ("app/src/main/java/com/carter/questiphone/MainActivity.java",
     r'''        if ("newuser".equals(a.special)) {
            Persona np = Persona.next(this, phone);
            toast("New user @" + np.handle + " ready on Phone " + phone);
            Intent ti = new Intent(this, TikTokProActivity.class);
            ti.putExtra("phone", phone);
            ti.putExtra("fresh", true);
            startActivity(ti);
            return;
        }''',
     r'''        if ("newuser".equals(a.special)) {
            Intent ti = new Intent(this, TikTokProActivity.class);
            ti.putExtra("phone", phone);
            ti.putExtra("fresh", true);
            startActivity(ti);
            return;
        }''',
     ["ti.putExtra(\"fresh\", true)"]),
]


def add_deps():
    p = os.path.join(ROOT, "app", "build.gradle")
    if not os.path.isfile(p):
        raise SystemExit("v7: missing " + p + " (run make_zip + v6_qr first)")
    s = open(p, encoding="utf-8").read()
    if "com.sun.mail:android-mail" in s:
        return
    if not s.endswith("\n"):
        s += "\n"
    s += ("\ndependencies {\n"
          "    implementation 'com.sun.mail:android-mail:1.6.8'\n"
          "    implementation 'com.sun.mail:android-activation:1.6.8'\n"
          "}\n")
    open(p, "w", encoding="utf-8", newline="\n").write(s)


def harden_manifest():
    """Keep the Gmail app password out of cloud backups."""
    p = os.path.join(ROOT, "app", "src", "main", "AndroidManifest.xml")
    if not os.path.isfile(p):
        return
    s = open(p, encoding="utf-8").read()
    if 'android:allowBackup="false"' in s:
        return
    if 'android:allowBackup="true"' in s:
        s = s.replace('android:allowBackup="true"', 'android:allowBackup="false"', 1)
    elif "android:allowBackup" not in s and "<application" in s:
        s = s.replace("<application", '<application android:allowBackup="false"', 1)
    else:
        return
    open(p, "w", encoding="utf-8", newline="\n").write(s)


def main():
    add_deps()
    harden_manifest()
    w(J + "Inbox.java", INBOX_JAVA)
    for rel, old, new, need in PATCHES:
        patch(rel, old, new, need)
    print("v7 OK -> code inbox isaiahpancakes56@gmail.com (Inbox+Spam) + Get code/Code + QR 4-way + Type code + Reset app + TikTok Pro app first")


if __name__ == "__main__":
    main()
