#!/usr/bin/env python3
"""iphone_bridge.py - real iPhone mirror + real taps/typing + mail.tm new-user for QuestiPhone.
PC:  pip install pymobiledevice3        (USB mirror frames)
     + WebDriverAgent on the phone or `iproxy 8100 8100` (taps + typing)
     python3 iphone_bridge.py --port 8765 --wda http://127.0.0.1:8100
Then in QuestiPhone: tap the "iPhone" chip -> http://<pc-lan-ip>:8765
"""
import argparse, json, os, random, re, socket, subprocess, threading, time, urllib.parse, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ARGS = None
CACHE = {"t": 0.0, "b": b"", "ct": "image/png", "src": ""}
LOCK = threading.Lock()
WDA_SID = None
USERS = {}

def run(cmd, timeout=25):
    try:
        p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout)
        return p.returncode, p.stdout
    except Exception as e:
        return 1, str(e).encode()

def httpj(method, url, body=None, timeout=20):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method,
                                 headers={"Content-Type": "application/json", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        raw = r.read()
    try: return json.loads(raw.decode())
    except Exception: return {"raw": raw[:200].decode(errors="ignore")}

def wda_base():
    return ARGS.wda.rstrip("/") if ARGS and ARGS.wda else ""

def grab_wda():
    b = wda_base()
    if not b: return None
    try:
        with urllib.request.urlopen(b + "/screenshot", timeout=12) as r:
            bts = r.read()
        if len(bts) > 1000: return bts, "image/png", "wda"
    except Exception: pass
    return None

def grab_dvt():
    out = "/tmp/iphone_frame.png"
    try: os.remove(out)
    except Exception: pass
    rc, so = run(["pymobiledevice3", "developer", "dvt", "screenshot", out], timeout=25)
    if os.path.isfile(out) and os.path.getsize(out) > 1000:
        b = open(out, "rb").read()
        ct = "image/png" if b[:4] == b"\x89PNG" else "image/jpeg"
        return b, ct, "dvt"
    return None

def grab():
    now = time.time()
    with LOCK:
        if now - CACHE["t"] < 0.25 and CACHE["b"]: return CACHE
    g = grab_wda() or grab_dvt()
    if g:
        b, ct, src = g
        with LOCK:
            CACHE.update({"t": time.time(), "b": b, "ct": ct, "src": src})
    return CACHE

def wda_session():
    global WDA_SID
    if WDA_SID: return WDA_SID
    b = wda_base()
    if not b: return None
    bid = (ARGS.bundle if ARGS and ARGS.bundle else "") or "com.apple.springboard"
    try:
        r = httpj("POST", b + "/session", {"capabilities": {"alwaysMatch": {"bundleId": bid, "shouldWaitForQuiescence": False}}})
        sid = r.get("sessionId") or ((r.get("value") or {}).get("sessionId") if isinstance(r.get("value"), dict) else None)
        WDA_SID = sid
    except Exception as e:
        print("[wda] session error:", e)
    return WDA_SID

def tap(x, y):
    b = wda_base()
    if not b: return {"ok": False, "error": "no WDA: start WebDriverAgent and pass --wda http://127.0.0.1:8100"}
    sid = wda_session()
    if not sid: return {"ok": False, "error": "WDA session failed - is WebDriverAgent running on :8100?"}
    try:
        httpj("POST", b + "/session/" + sid + "/wda/tap/0", {"x": float(x), "y": float(y)})
        return {"ok": True}
    except Exception as e:
        return {"ok": False, "error": str(e)}

def send_text(t):
    b = wda_base()
    if not b: return {"ok": False, "error": "no WDA"}
    sid = wda_session()
    if not sid: return {"ok": False, "error": "WDA session failed"}
    try:
        httpj("POST", b + "/session/" + sid + "/wda/keys", {"value": list(t)})
        return {"ok": True}
    except Exception as e:
        return {"ok": False, "error": str(e)}

def mt(method, path, token=None, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request("https://api.mail.tm" + path, method=method, data=data,
                                 headers={"Accept": "application/json"})
    if token: req.add_header("Authorization", "Bearer " + token)
    if body is not None: req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode() or "{}")

def new_user():
    try:
        doms = mt("GET", "/domains")
        dom = (doms.get("hydra:member") or [{"domain": "mail.tm"}])[0]["domain"]
    except Exception:
        dom = "mail.tm"
    adj = "nova luna kiko zane milo echo riri trey nyx jax coco ash rio kai pixel mimi vivi enzo solly".split()
    noun = "clips wave reels mood trend spark beat glow loops flick rush pulse hive lore bites vyn pro".split()
    u = random.choice(adj) + random.choice(noun) + str(random.randint(10, 99))
    addr = u + "@" + dom
    mp = "Vyn" + str(random.randint(100000, 999999)) + "!"
    pw = "Vyn" + str(random.randint(100000, 999999)) + "!"
    bd = "%d-%02d-%02d" % (random.randint(2001, 2005), random.randint(1, 12), random.randint(1, 27))
    try: mt("POST", "/accounts", body={"address": addr, "password": mp})
    except Exception as e: print("[mail] create:", e)
    USERS[addr] = mp
    return {"ok": True, "username": u, "handle": "@" + u, "email": addr, "mailPassword": mp, "password": pw, "birthday": bd}

def get_code(addr, mp):
    try:
        tok = mt("POST", "/token", body={"address": addr, "password": mp}).get("token")
        if not tok: return {"ok": False, "error": "token"}
        msgs = mt("GET", "/messages?page=1", token=tok).get("hydra:member") or []
        for m in reversed(msgs):
            blob = json.dumps(m).lower()
            if not any(k in blob for k in ("tiktok", "musical", "bytedance", "code")): continue
            full = mt("GET", "/messages/" + m["id"], token=tok)
            txt = (full.get("text") or "") + " " + (full.get("html") or "")
            mm = re.search(r"\b(\d{6})\b", txt)
            if mm: return {"ok": True, "code": mm.group(1)}
        return {"ok": False, "error": "no code yet", "count": len(msgs)}
    except Exception as e:
        return {"ok": False, "error": str(e)}

PAGE = r"""<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Real iPhone - TikTok Pro Vyn</title>
<style>body{margin:0;background:#0b0b10;color:#eee;font:13px -apple-system,system-ui,sans-serif}
.bar{display:flex;gap:6px;padding:8px;background:#14141c}
.bar input{flex:1;min-width:0;background:#1c1c26;border:1px solid #2c2c38;color:#fff;border-radius:9px;padding:8px}
.bar button{background:#25f4ee;color:#000;border:0;border-radius:9px;padding:8px 12px;font-weight:800}
#wrap{max-width:420px;margin:0 auto}#shot{width:100%;display:block;background:#000}
.creds{padding:10px;background:#12121a;border-top:1px solid #22222e;line-height:1.55;font-family:ui-monospace,Menlo,monospace;font-size:12px;white-space:pre-wrap;margin-top:8px}</style>
<div class=bar><button onclick=newUser()>New user</button><button onclick=getCode()>Get code</button><button onclick=refresh()>Reload</button></div>
<div id=wrap><img id=shot src="/frame?ts=0"></div>
<div class=bar><input id=txt placeholder="type into iPhone: @email  @pw  or any text"><button onclick=send()>Type</button></div>
<div class=creds id=creds>Tap the mirror = real tap on the real iPhone. "New user" = fresh mail.tm inbox + password + handle.</div>
<script>
function refresh(){ document.getElementById('shot').src = '/frame?ts=' + Date.now(); }
setInterval(refresh, 500);
document.getElementById('shot').addEventListener('click', function(e){
  var r = this.getBoundingClientRect();
  var x = (e.clientX - r.left) / r.width * this.naturalWidth;
  var y = (e.clientY - r.top) / r.height * this.naturalHeight;
  fetch('/tap?x=' + Math.round(x) + '&y=' + Math.round(y)).then(function(r){return r.json()}).then(function(j){ if(!j.ok) show(j.error || 'tap failed'); });
});
function show(t){ document.getElementById('creds').textContent = t; }
function newUser(){ fetch('/newuser').then(function(r){return r.json()}).then(function(u){
  window.CUR = u;
  show('email: ' + u.email + '\nmail pw: ' + u.mailPassword + '\npassword: ' + u.password + '\nhandle: ' + u.handle + '\nbirthday: ' + u.birthday);
}); }
function getCode(){ if(!window.CUR){ show('tap New user first'); return; }
  fetch('/code?email=' + encodeURIComponent(window.CUR.email) + '&pw=' + encodeURIComponent(window.CUR.mailPassword))
   .then(function(r){return r.json()}).then(function(c){ show(c.ok ? ('TikTok code: ' + c.code) : ('no code yet (' + (c.error || '') + ')')); }); }
function send(){
  var t = document.getElementById('txt').value.trim(); if(!t) return;
  if(window.CUR && t === '@email') t = window.CUR.email;
  if(window.CUR && t === '@pw') t = window.CUR.password;
  fetch('/type?text=' + encodeURIComponent(t)).then(function(r){return r.json()}).then(function(j){ if(!j.ok) show(j.error || 'type failed'); });
}
</script>"""

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def send(self, code, body, ct="application/json"):
        if isinstance(body, str):
            body = body.encode()
        elif not isinstance(body, bytes):
            body = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", ct)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def do_GET(self):
        u = urllib.parse.urlparse(self.path); q = urllib.parse.parse_qs(u.query); p = u.path
        if p in ("/", "/status"):
            grab()
            return self.send(200, {"ok": True, "source": CACHE.get("src", ""), "wda": bool(wda_base()), "bytes": len(CACHE.get("b", b""))})
        if p == "/mirror": return self.send(200, PAGE, "text/html; charset=utf-8")
        if p == "/frame":
            fr = grab()
            if fr.get("b"): return self.send(200, fr["b"], fr.get("ct", "image/png"))
            return self.send(500, "no frame yet - start pymobiledevice3 (USB screenshot) or WDA", "text/plain")
        if p == "/tap": return self.send(200, tap(q.get("x", ["0"])[0], q.get("y", ["0"])[0]))
        if p == "/type": return self.send(200, send_text(q.get("text", [""])[0]))
        if p == "/newuser": return self.send(200, new_user())
        if p == "/code": return self.send(200, get_code(q.get("email", [""])[0], q.get("pw", [""])[0]))
        return self.send(404, {"ok": False})

def lan_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]; s.close(); return ip
    except Exception: return "127.0.0.1"

def main():
    global ARGS
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--wda", default=os.environ.get("WDA_URL", ""), help="WebDriverAgent url e.g. http://127.0.0.1:8100")
    ap.add_argument("--bundle", default="", help="bundle id WDA attaches to (default springboard)")
    ARGS = ap.parse_args()
    print("iphone_bridge -> http://%s:%d/mirror   (wda=%s)" % (lan_ip(), ARGS.port, ARGS.wda or "off"))
    ThreadingHTTPServer(("0.0.0.0", ARGS.port), H).serve_forever()

if __name__ == "__main__":
    main()
