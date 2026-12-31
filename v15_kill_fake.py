#!/usr/bin/env python3
# v15_kill_fake.py - runs AFTER v12/v13/v14.
# 1) deletes the fake v12 page + strips its hook script from every asset
# 2) re-injects a real hook that NEVER falls through to a fake handler
# 3) exposes the bridge as TkReal AND AndroidHost.tkGenerate, retries 40x instead of bailing
# 4) re-attaches the bridge to WebViews for the whole app lifetime (not just 4.5s)
# 5) exits 1 if there are no real clones -> build can't silently ship fake again
import json, os, re, sys

def LOG(*a): print("[v15]", *a, flush=True)

V12_SCRIPT = re.compile(r'<script[^>]*id=["\']tkpro-inapp-hook["\'][^>]*>.*?</script>', re.I | re.S)
V13_SCRIPT = re.compile(r'<script[^>]*id=["\']tkv13["\'][^>]*>.*?</script>', re.I | re.S)

HOOK15 = r'''(function(){
 if(window.__tkReal15) return; window.__tkReal15 = 1;
 function bridge(){
   try{ if(window.TkReal) return window.TkReal; }catch(e){}
   try{ if(window.AndroidHost && window.AndroidHost.tkGenerate) return window.AndroidHost; }catch(e){}
   return null;
 }
 function call(){
   var b = bridge(); if(!b) return null;
   try{ return (b.generate || b.tkGenerate).call(b); }catch(e){ return JSON.stringify({ok:false,error:String(e)}); }
 }
 function toast(msg){
   var t = document.getElementById('tk15-toast');
   if(!t){ t = document.createElement('div'); t.id='tk15-toast';
     t.style.cssText='position:fixed;left:50%;bottom:90px;transform:translateX(-50%);z-index:2147483647;background:#16161f;color:#fff;border:1px solid #34343f;border-radius:999px;padding:10px 16px;font:700 13px -apple-system,system-ui,sans-serif;max-width:88vw;text-align:center';
     document.body.appendChild(t);
   }
   t.textContent = msg; clearTimeout(t.__h); t.__h = setTimeout(function(){ t.remove(); }, 3200);
 }
 window.__tkReal = window.__tkReal || function(res){
   try{
     var r = (typeof res === 'string') ? JSON.parse(res) : res;
     if(r && r.ok === false) toast('Real TikTok Pro: ' + (r.error || 'failed'));
     if(r && r.ok === true) toast('Real clone ' + r.pkg + ' launching');
   }catch(e){}
 };
 function match(t){
   var n = t, d = 0;
   while(n && n !== document.body && d++ < 8){
     var a = (n.getAttribute && (n.getAttribute('aria-label') || n.getAttribute('data-app') || n.getAttribute('data-id') || n.getAttribute('title') || n.getAttribute('data-action'))) || '';
     var txt = ((n.innerText || n.textContent || '').slice(0,120));
     var lab = a + ' ' + txt + ' ' + (n.id || '') + ' ' + (n.className && n.className.toString ? n.className.toString() : '');
     if(/tiktok|tkpro|trill|zhiliaoapp|pro/i.test(lab) && /generate|new user|launch|open|start|create|sign ?up/i.test(lab)) return n;
     if(/generate/i.test(lab) && /phone|account|instance|user/i.test(lab)) return n;
     n = n.parentElement;
   }
   return null;
 }
 function fire(){
   var tries = 0;
   (function attempt(){
     var s = call();
     if(s){ try{ window.__tkReal(s); }catch(e){} toast('Installing fresh real clone...'); return; }
     if(tries++ < 40) return setTimeout(attempt, 350);
     toast('Bridge not ready - reopen the app once (real clones are on disk)');
   })();
 }
 window.addEventListener('click', function(e){
   var t = e.target; if(!t || !t.closest) return;
   if(t.closest('#tkreal-card,#tkreal-iphone,#tkreal-fab,#tk15-toast')) return;
   if(!match(t)) return;
   e.preventDefault(); if(e.stopImmediatePropagation) e.stopImmediatePropagation(); e.stopPropagation();
   fire();
 }, true);
})();'''

def find_project():
    here = os.getcwd()
    for c in (os.path.join(here, "QuestiPhone"), here):
        if os.path.isdir(os.path.join(c, "app")): return c
    for dp, dn, fn in os.walk(here):
        dn[:] = [d for d in dn if d not in (".git", "build", ".gradle")]
        if "AndroidManifest.xml" in fn and os.sep + "src" + os.sep + "main" in dp:
            return os.path.abspath(os.path.join(dp, "..", "..", ".."))
    return None

def clean_web(proj):
    rm_s = rm_f = inj = 0
    snip = '<script id="tkv13">\n' + HOOK15 + '\n</script>\n'
    for dp, dn, fn in os.walk(proj):
        dn[:] = [d for d in dn if d not in (".git", "build", ".gradle")]
        for f in fn:
            p = os.path.join(dp, f); low = f.lower()
            if low == "tiktokpro_app.html":
                try: os.remove(p); rm_f += 1; LOG("deleted fake page", p)
                except Exception as e: LOG("warn delete", e)
                continue
            if not low.endswith((".html", ".htm", ".js")): continue
            if os.sep + "tkpro" + os.sep in p and low.endswith(".js"): continue
            try: t = open(p, encoding="utf-8", errors="ignore").read()
            except Exception: continue
            orig = t
            t = V12_SCRIPT.sub("", t)
            if t != orig: rm_s += 1
            if low.endswith((".html", ".htm")):
                t = V13_SCRIPT.sub("", t)
                if re.search(r"</head\s*>", t, re.I):
                    t = re.sub(r"(</head\s*>)", lambda m: snip + m.group(1), t, count=1, flags=re.I)
                elif re.search(r"</body\s*>", t, re.I):
                    t = re.sub(r"(</body\s*>)", lambda m: snip + m.group(1), t, count=1, flags=re.I)
                else:
                    t += "\n" + snip
                inj += 1
            if t != orig: open(p, "w", encoding="utf-8").write(t)
    LOG("web: fake_scripts_removed=%d fake_files_deleted=%d real_hook_injected=%d" % (rm_s, rm_f, inj))

def patch_java(proj):
    for dp, dn, fn in os.walk(proj):
        dn[:] = [d for d in dn if d not in (".git", "build", ".gradle")]
        for f in fn:
            if f != "TikTokProHost.java": continue
            p = os.path.join(dp, f)
            t = open(p, encoding="utf-8", errors="ignore").read()
            if "tkGenerate" not in t:
                t = t.replace('@JavascriptInterface public String generate() { return TikTokProHost.generate(); }',
                              '@JavascriptInterface public String generate() { return TikTokProHost.generate(); }\n'
                              '        @JavascriptInterface public String tkGenerate() { return TikTokProHost.generate(); }')
            if 'addJavascriptInterface(new Bridge(), "TkReal")' in t:
                t = t.replace('w.addJavascriptInterface(new Bridge(), "TkReal");',
                              'Bridge _b = new Bridge(); w.addJavascriptInterface(_b, "TkReal"); w.addJavascriptInterface(_b, "AndroidHost");')
            if "tk15-loop" not in t:
                t = re.sub(r'(h\.postDelayed\(new Runnable\(\) \{ public void run\(\) \{ attach\(a\); \} \}, 4500\);)',
                           lambda m: m.group(1) +
                           '\n        final Handler _lh = new Handler(Looper.getMainLooper());\n'
                           '        _lh.postDelayed(new Runnable() { public void run() { attach(a); _lh.postDelayed(this, 1500); } }, 1500); /* tk15-loop */',
                           t)
            open(p, "w", encoding="utf-8").write(t); LOG("patched", p)

def main():
    LOG("start")
    proj = find_project()
    if not proj: LOG("ERROR: no Android project (QuestiPhone) found"); return 1
    clean_web(proj); patch_java(proj)
    n = 0
    for dp, dn, fn in os.walk(proj):
        dn[:] = [d for d in dn if d not in (".git", "build", ".gradle")]
        if "clones.json" in fn:
            c = os.path.join(dp, "clones.json")
            try:
                a = json.load(open(c)); n += len(a)
                LOG("clones.json", c, "->", [x.get("pkg") for x in a])
            except Exception as e: LOG("bad clones.json", c, e)
    LOG("summary: real_clones=%d" % n)
    if n == 0:
        LOG("FATAL: no real clone APKs in assets - set TIKTOK_APK_URL to the Quest 2 TikTok Pro APK")
        return 1
    return 0

if __name__ == "__main__":
    sys.exit(main())
