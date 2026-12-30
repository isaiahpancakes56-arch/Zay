# v6_qr.py - run AFTER make_zip.py (v5): adds a camera QR scanner + TikTok code reader to ./QuestiPhone
# CI step: "2c v6 QR scanner + TikTok code reader" -> python3 v6_qr.py
import os

ROOT = "QuestiPhone"
J = "app/src/main/java/com/carter/questiphone/"


def w(rel, txt):
    p = os.path.join(ROOT, *rel.split("/"))
    d = os.path.dirname(p)
    if d and not os.path.isdir(d):
        os.makedirs(d)
    open(p, "w", encoding="utf-8", newline="\n").write(txt)


def patch(rel, old, new):
    p = os.path.join(ROOT, *rel.split("/"))
    if not os.path.isfile(p):
        raise SystemExit("v6: missing " + p + " (run your make_zip step first)")
    s = open(p, encoding="utf-8").read()
    if old not in s:
        raise SystemExit("v6: anchor not found in " + rel + ": " + old[:60].replace("\n", " "))
    open(p, "w", encoding="utf-8", newline="\n").write(s.replace(old, new, 1))


def add_zxing():
    p = os.path.join(ROOT, "app", "build.gradle")
    s = open(p, encoding="utf-8").read()
    if "zxing" in s:
        return
    if not s.endswith("\n"):
        s += "\n"
    s += "\ndependencies {\n    implementation 'com.google.zxing:core:3.5.2'\n}\n"
    open(p, "w", encoding="utf-8", newline="\n").write(s)


QR_JAVA = r'''package com.carter.questiphone;

import android.Manifest;
import android.app.Activity;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.graphics.ImageFormat;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.hardware.Camera;
import android.os.Bundle;
import android.os.Handler;
import android.os.HandlerThread;
import android.os.Looper;
import android.util.TypedValue;
import android.view.Gravity;
import android.view.SurfaceHolder;
import android.view.SurfaceView;
import android.view.View;
import android.view.WindowManager;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.TextView;

import com.google.zxing.BarcodeFormat;
import com.google.zxing.BinaryBitmap;
import com.google.zxing.DecodeHintType;
import com.google.zxing.MultiFormatReader;
import com.google.zxing.PlanarYUVLuminanceSource;
import com.google.zxing.Result;
import com.google.zxing.common.HybridBinarizer;

import java.util.ArrayList;
import java.util.EnumMap;
import java.util.List;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** v6 QR scanner + TikTok code reader: camera preview -> zxing -> @handle / profile url. */
public class QrScanActivity extends Activity implements SurfaceHolder.Callback, Camera.PreviewCallback {

    private static final Pattern TT_HANDLE = Pattern.compile("tiktok\\.com/@([A-Za-z0-9._]{1,24})");
    private static final Pattern ANY_AT = Pattern.compile("@([A-Za-z0-9._]{2,24})");
    private static final Pattern JUST_HANDLE = Pattern.compile("^@?([A-Za-z0-9._]{2,24})$");

    final Handler ui = new Handler(Looper.getMainLooper());
    final MultiFormatReader reader = new MultiFormatReader();
    Handler work;
    HandlerThread wt;

    SurfaceView sv;
    SurfaceHolder holder;
    Camera cam;
    boolean surfaceReady, decoding, found;
    int frameNo, pw = 640, ph = 480;
    String lastText = "";

    TextView hint, foundText;
    LinearLayout resultBar;

    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        getWindow().setFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN, WindowManager.LayoutParams.FLAG_FULLSCREEN);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        getWindow().getDecorView().setSystemUiVisibility(
                View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY);
        wt = new HandlerThread("qr-decode");
        wt.start();
        work = new Handler(wt.getLooper());
        setContentView(buildUi());
        if (!hasPerm()) requestPermissions(new String[]{Manifest.permission.CAMERA}, 7);
    }

    @Override
    public void onRequestPermissionsResult(int code, String[] perms, int[] res) {
        super.onRequestPermissionsResult(code, perms, res);
        if (code != 7) return;
        if (res != null && res.length > 0 && res[0] == PackageManager.PERMISSION_GRANTED) startCam();
        else hint.setText("Camera permission denied \u2014 allow it to scan QR codes");
    }

    @Override
    protected void onResume() {
        super.onResume();
        if (hasPerm()) startCam();
    }

    @Override
    protected void onPause() {
        stopCam();
        super.onPause();
    }

    @Override
    protected void onDestroy() {
        stopCam();
        if (wt != null) wt.quitSafely();
        super.onDestroy();
    }

    boolean hasPerm() {
        return checkSelfPermission(Manifest.permission.CAMERA) == PackageManager.PERMISSION_GRANTED;
    }

    // ---------- camera ----------
    private void startCam() {
        if (cam != null || !surfaceReady) return;
        try {
            int n = Camera.getNumberOfCameras();
            if (n <= 0) { hint.setText("No camera on this device"); return; }
            int pick = 0;
            for (int i = 0; i < n; i++) {
                Camera.CameraInfo ci = new Camera.CameraInfo();
                Camera.getCameraInfo(i, ci);
                if (ci.facing == Camera.CameraInfo.CAMERA_FACING_BACK) { pick = i; break; }
            }
            cam = Camera.open(pick);
            if (cam == null) { hint.setText("Camera busy \u2014 try again"); return; }
            Camera.Parameters p = cam.getParameters();
            Camera.Size best = null;
            for (Camera.Size s : p.getSupportedPreviewSizes()) {
                int area = s.width * s.height;
                if (area <= 1280 * 720 && (best == null || area > best.width * best.height)) best = s;
            }
            if (best != null) p.setPreviewSize(best.width, best.height);
            p.setPreviewFormat(ImageFormat.NV21);
            try {
                List<String> fm = p.getSupportedFocusModes();
                if (fm != null && fm.contains(Camera.Parameters.FOCUS_MODE_CONTINUOUS_PICTURE))
                    p.setFocusMode(Camera.Parameters.FOCUS_MODE_CONTINUOUS_PICTURE);
            } catch (Throwable ignored) {}
            cam.setParameters(p);
            try {
                Camera.Size ps = cam.getParameters().getPreviewSize();
                if (ps != null) { pw = ps.width; ph = ps.height; }
            } catch (Throwable ignored) {}
            try {
                Camera.CameraInfo ci = new Camera.CameraInfo();
                Camera.getCameraInfo(pick, ci);
                cam.setDisplayOrientation(ci.facing == Camera.CameraInfo.CAMERA_FACING_FRONT ? 270 : 90);
            } catch (Throwable ignored) {}
            cam.setPreviewDisplay(holder);
            cam.setPreviewCallback(this);
            cam.startPreview();
        } catch (Throwable t) {
            cam = null;
            hint.setText("Camera error: " + t.getClass().getSimpleName());
        }
    }

    private void stopCam() {
        if (cam != null) {
            try { cam.setPreviewCallback(null); } catch (Throwable ignored) {}
            try { cam.stopPreview(); } catch (Throwable ignored) {}
            try { cam.release(); } catch (Throwable ignored) {}
            cam = null;
        }
    }

    @Override
    public void surfaceCreated(SurfaceHolder h) {
        surfaceReady = true;
        if (hasPerm()) startCam();
    }

    @Override
    public void surfaceChanged(SurfaceHolder h, int fmt, int w, int hgt) {}

    @Override
    public void surfaceDestroyed(SurfaceHolder h) {
        surfaceReady = false;
        stopCam();
    }

    // ---------- decode ----------
    @Override
    public void onPreviewFrame(final byte[] data, Camera camera) {
        if (data == null || decoding || found) return;
        frameNo++;
        if ((frameNo & 1) == 1) return;
        decoding = true;
        final byte[] copy = data.clone();
        final int w = pw, h = ph;
        work.post(new Runnable() {
            @Override public void run() {
                final String text = decodeFrame(copy, w, h);
                ui.post(new Runnable() {
                    @Override public void run() {
                        decoding = false;
                        if (text != null) onFound(text);
                    }
                });
            }
        });
    }

    private String decodeFrame(byte[] data, int w, int h) {
        try {
            Map<DecodeHintType, Object> hints = new EnumMap<>(DecodeHintType.class);
            hints.put(DecodeHintType.TRY_HARDER, Boolean.TRUE);
            List<BarcodeFormat> fmts = new ArrayList<>();
            fmts.add(BarcodeFormat.QR_CODE);
            fmts.add(BarcodeFormat.DATA_MATRIX);
            fmts.add(BarcodeFormat.AZTEC);
            fmts.add(BarcodeFormat.CODE_128);
            fmts.add(BarcodeFormat.CODE_39);
            hints.put(DecodeHintType.POSSIBLE_FORMATS, fmts);
            reader.setHints(hints);
            Result r = reader.decodeWithState(bitmap(data, w, h));
            if (r != null) return r.getText();
        } catch (Throwable ignored) {}
        try {
            Result r = reader.decodeWithState(bitmap(rotate90(data, w, h), h, w));
            if (r != null) return r.getText();
        } catch (Throwable ignored) {}
        return null;
    }

    private static BinaryBitmap bitmap(byte[] data, int w, int h) {
        return new BinaryBitmap(new HybridBinarizer(new PlanarYUVLuminanceSource(data, w, h, 0, 0, w, h, false)));
    }

    private static byte[] rotate90(byte[] yuv, int w, int h) {
        byte[] out = new byte[w * h];
        for (int y = 0; y < h; y++) {
            int row = y * w;
            for (int x = 0; x < w; x++) out[x * h + (h - 1 - y)] = yuv[row + x];
        }
        return out;
    }

    private void onFound(String text) {
        found = true;
        lastText = text;
        if (cam != null) {
            try { cam.setPreviewCallback(null); } catch (Throwable ignored) {}
        }
        String hd = tiktokHandle(text);
        hint.setText(hd != null ? ("TikTok code \u2192 @" + hd) : "Code found");
        foundText.setText(text);
        resultBar.setVisibility(View.VISIBLE);
    }

    private void rescan() {
        resultBar.setVisibility(View.GONE);
        found = false;
        lastText = "";
        hint.setText("Point the camera at a TikTok QR code");
        if (cam != null && surfaceReady) {
            try { cam.setPreviewCallback(this); } catch (Throwable ignored) {}
        } else if (hasPerm()) startCam();
    }

    private void useResult() {
        String hd = tiktokHandle(lastText);
        Intent out = new Intent();
        out.putExtra("text", lastText);
        out.putExtra("handle", hd == null ? "" : hd);
        String u = openUrl(lastText, hd);
        out.putExtra("url", u == null ? "" : u);
        setResult(RESULT_OK, out);
        finish();
    }

    private void copyOut() {
        try {
            ClipboardManager cm = (ClipboardManager) getSystemService(CLIPBOARD_SERVICE);
            cm.setPrimaryClip(ClipData.newPlainText("qr", lastText == null ? "" : lastText));
            android.widget.Toast.makeText(this, "Code copied", android.widget.Toast.LENGTH_SHORT).show();
        } catch (Throwable ignored) {}
    }

    // ---------- TikTok code parsing ----------
    public static String tiktokHandle(String raw) {
        if (raw == null) return null;
        String s = raw.trim();
        if (s.isEmpty()) return null;
        Matcher m = TT_HANDLE.matcher(s);
        if (m.find()) return m.group(1);
        String low = s.toLowerCase();
        if (low.startsWith("http://") || low.startsWith("https://") || low.startsWith("tiktok:")) {
            m = ANY_AT.matcher(s);
            return m.find() ? m.group(1) : null;
        }
        m = JUST_HANDLE.matcher(s);
        if (m.matches()) return m.group(1);
        m = ANY_AT.matcher(s);
        return m.find() ? m.group(1) : null;
    }

    public static String openUrl(String raw, String handle) {
        if (handle != null && !handle.isEmpty()) return "https://www.tiktok.com/@" + handle;
        if (raw == null) return null;
        String s = raw.trim();
        if (s.startsWith("http://") || s.startsWith("https://")) return s;
        return null;
    }

    // ---------- UI ----------
    private float dp(float v) { return v * getResources().getDisplayMetrics().density; }
    private int dpi(float v) { return Math.round(dp(v)); }
    private LinearLayout.LayoutParams lp(int w, int h) { return new LinearLayout.LayoutParams(w, h); }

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
        t.setPadding(dpi(14), dpi(8), dpi(14), dpi(8));
        t.setOnClickListener(l);
        LinearLayout.LayoutParams p2 = new LinearLayout.LayoutParams(-2, -2);
        p2.rightMargin = dpi(6);
        p2.leftMargin = dpi(6);
        t.setLayoutParams(p2);
        return t;
    }

    private View buildUi() {
        FrameLayout root = new FrameLayout(this);
        root.setBackgroundColor(0xFF000000);

        sv = new SurfaceView(this);
        holder = sv.getHolder();
        holder.addCallback(this);
        root.addView(sv, new FrameLayout.LayoutParams(-1, -1));

        LinearLayout top = new LinearLayout(this);
        top.setGravity(Gravity.CENTER_VERTICAL);
        top.setPadding(dpi(12), dpi(10), dpi(12), dpi(10));
        top.setBackgroundColor(0x66000000);
        TextView back = pill("\u2039", 0x33FFFFFF, 0xFFFFFFFF, 18);
        back.setOnClickListener(v -> finish());
        top.addView(back, lp(dpi(40), dpi(34)));
        TextView title = new TextView(this);
        title.setText("QR Scan \u00b7 TikTok code reader");
        title.setTextColor(0xFFFFFFFF);
        title.setTextSize(TypedValue.COMPLEX_UNIT_PX, dp(16));
        title.setTypeface(Typeface.DEFAULT_BOLD);
        LinearLayout.LayoutParams tlp = lp(0, -2);
        tlp.weight = 1;
        tlp.leftMargin = dpi(10);
        top.addView(title, tlp);
        root.addView(top, new FrameLayout.LayoutParams(-1, -2, Gravity.TOP));

        LinearLayout bottom = new LinearLayout(this);
        bottom.setOrientation(LinearLayout.VERTICAL);
        bottom.setGravity(Gravity.CENTER_HORIZONTAL);
        bottom.setPadding(dpi(14), dpi(10), dpi(14), dpi(16));
        bottom.setBackgroundColor(0x99000000);

        hint = new TextView(this);
        hint.setText("Point the camera at a TikTok QR code");
        hint.setTextColor(0xE6FFFFFF);
        hint.setTextSize(TypedValue.COMPLEX_UNIT_PX, dp(13));
        hint.setGravity(Gravity.CENTER);
        bottom.addView(hint, lp(-1, -2));

        resultBar = new LinearLayout(this);
        resultBar.setOrientation(LinearLayout.VERTICAL);
        resultBar.setVisibility(View.GONE);

        foundText = new TextView(this);
        foundText.setTextColor(0xFF25F4EE);
        foundText.setTextSize(TypedValue.COMPLEX_UNIT_PX, dp(12));
        foundText.setPadding(0, dpi(8), 0, dpi(8));
        resultBar.addView(foundText, lp(-1, -2));

        LinearLayout btns = new LinearLayout(this);
        btns.setGravity(Gravity.CENTER);
        btns.addView(btn("Use this", 0xFF25F4EE, 0xFF05161A, v -> useResult()));
        btns.addView(btn("Copy", 0x33FFFFFF, 0xFFFFFFFF, v -> copyOut()));
        btns.addView(btn("Scan again", 0x33FFFFFF, 0xFFFFFFFF, v -> rescan()));
        resultBar.addView(btns, lp(-1, -2));
        bottom.addView(resultBar, lp(-1, -2));

        root.addView(bottom, new FrameLayout.LayoutParams(-1, -2, Gravity.BOTTOM));
        return root;
    }
}'''


def main():
    # 1) zxing core for decoding (pure Java, mavenCentral is already in settings.gradle)
    add_zxing()

    # 2) manifest: camera permission + register the scanner activity
    patch("app/src/main/AndroidManifest.xml",
          r'''    <uses-permission android:name="android.permission.POST_NOTIFICATIONS" />''',
          r'''    <uses-permission android:name="android.permission.POST_NOTIFICATIONS" />
    <uses-permission android:name="android.permission.CAMERA" />
    <uses-feature android:name="android.hardware.camera" android:required="false" />
    <uses-feature android:name="android.hardware.camera.autofocus" android:required="false" />''')

    patch("app/src/main/AndroidManifest.xml",
          r'''        <provider''',
          r'''        <activity
            android:name=".QrScanActivity"
            android:exported="false"
            android:configChanges="orientation|screenSize|keyboardHidden" />

        <provider''')

    # 3) the scanner activity itself
    w(J + "QrScanActivity.java", QR_JAVA)

    # 4) TikTok Pro: Scan QR button + result -> TikTok handle -> profile in the phone webview
    patch(J + "TikTokProActivity.java",
          r'''        btns.addView(btn("TikTok app", 0xFF26262F, 0xFFFFFFFF, v -> openTikTok()));''',
          r'''        btns.addView(btn("Scan QR", 0xFF25F4EE, 0xFF05161A, v -> openScan()));
        btns.addView(btn("TikTok app", 0xFF26262F, 0xFFFFFFFF, v -> openTikTok()));''')

    patch(J + "TikTokProActivity.java",
          r'''    private void copy(String s, String msg) {''',
          r'''    static final int REQ_SCAN = 1002;

    private void openScan() {
        startActivityForResult(new Intent(this, QrScanActivity.class), REQ_SCAN);
    }

    @Override
    protected void onActivityResult(int req, int res, Intent data) {
        super.onActivityResult(req, res, data);
        if (req != REQ_SCAN || res != RESULT_OK || data == null) return;
        String raw = data.getStringExtra("text");
        if (raw == null || raw.trim().isEmpty()) return;
        String hd = QrScanActivity.tiktokHandle(raw);
        String url = QrScanActivity.openUrl(raw, hd);
        copy(raw, "Code copied");
        if (url != null) {
            load(url);
            vStatus.setText(hd != null ? ("Code \u2192 @" + hd + " \u2192 profile") : ("Code \u2192 " + url));
        } else {
            vStatus.setText("Code: " + raw);
        }
    }

    private void copy(String s, String msg) {''')

    # 5) home screen tile + launch handler
    patch(J + "MainActivity.java",
          r'''        home.add(e("Phone Cloud", 0xFF2E8BFF, 0xFF0A5BD6, PhoneUi.REFRESH, null, null, "farm"));''',
          r'''        home.add(e("Phone Cloud", 0xFF2E8BFF, 0xFF0A5BD6, PhoneUi.REFRESH, null, null, "farm"));
        home.add(e("QR Scan", 0xFF25F4EE, 0xFF0F1116, PhoneUi.CAMERA, "SCAN", null, null, "qrscan"));''')

    patch(J + "MainActivity.java",
          r'''        if ("allapps".equals(a.special)) { showPage(1); return; }''',
          r'''        if ("qrscan".equals(a.special)) {
            startActivity(new Intent(this, QrScanActivity.class));
            return;
        }
        if ("allapps".equals(a.special)) { showPage(1); return; }''')

    print("v6 OK -> QR scanner (zxing core 3.5.2) + TikTok code reader (Scan QR on TikTok Pro + QR Scan home icon)")


if __name__ == "__main__":
    main()
