#!/usr/bin/env python3
# v8_codes.py - fresh inbox + TikTok code reader + 18+ DOB + auto-jump to code tab
# Run AFTER v7_fix.py (add "python3 v8_codes.py" to the Build APK workflow).
import os, re, glob

JS = r'''
(function(){
  if (window.SBCodes) return;
  var CFG = {
    formspree: "",                    // optional: "https://formspree.io/f/xxxx" -> codes also emailed to your Gmail
    dob: {y:"1995", m:"06", d:"15"},   // over-18 DOB
    pollMs: 3000,
    tries: 60
  };
  var API = "https://api.guerrillamail.com/ajax.php";
  var S = null;
  try { S = JSON.parse(localStorage.getItem("sbcodes") || "null"); } catch(e){}
  function save(){ try{ localStorage.setItem("sbcodes", JSON.stringify(S)); }catch(e){} }
  function qs(o){ var p = new URLSearchParams(); Object.keys(o).forEach(function(k){ if(o[k]!=null) p.set(k,o[k]); }); return p.toString(); }

  function api(o){
    var url = API + "?" + qs(Object.assign({lang:"en", ip:"127.0.0.1", agent:navigator.userAgent||"Mozilla/5.0"}, o));
    var tries = [url,
      "https://api.allorigins.win/raw?url=" + encodeURIComponent(url),
      "https://corsproxy.io/?url=" + encodeURIComponent(url)];
    var i = 0, last = null;
    function step(){
      if (i >= tries.length) return Promise.reject(last || new Error("offline"));
      return fetch(tries[i++], {cache:"no-store"}).then(function(r){
        if (!r.ok) throw new Error("HTTP " + r.status);
        return r.text();
      }).then(function(t){
        var a = t.indexOf("{"), b = t.lastIndexOf("}");
        if (a < 0 || b < 0) throw new Error("bad reply");
        return JSON.parse(t.slice(a, b+1));
      }).catch(function(e){ last = e; return step(); });
    }
    return step();
  }

  function newInbox(){
    var u = "tt" + Math.random().toString(36).slice(2,9) + Date.now().toString(36).slice(-3);
    return api({f:"get_email_address", email_user:u}).then(function(j){
      if (!j.email_addr) throw new Error("no inbox from mail server");
      S = {addr:j.email_addr, sid:j.sid_token, seen:{}, code:"", code9:"", link:"", sent:false};
      save(); return S;
    });
  }

  function extract(html, subj){
    var t0 = (subj||"") + " " + String(html||"");
    var link = (t0.match(/https?:\/\/[^\s"'<>)]*tiktok[^\s"'<>)]*/i) || [""])[0];
    var text = t0.replace(/<style[\s\S]*?<\/style>/gi," ").replace(/<script[\s\S]*?<\/script>/gi," ")
      .replace(/<[^>]+>/g," ").replace(/&nbsp;|&#160;/g," ")
      .replace(/&#(\d+);/g, function(m,n){ return String.fromCharCode(+n); })
      .replace(/&amp;/g,"&").replace(/\s+/g," ");
    var nums = text.match(/\d{6,9}/g) || [];
    var low = text.toLowerCase();
    var ps = [low.indexOf("code"), low.indexOf("verif"), low.indexOf("pin")].filter(function(x){ return x>=0; });
    var p = ps.length ? Math.min.apply(null, ps) : 999999;
    function near(arr){
      if (!arr.length) return "";
      var best = arr[0], bd = 1e9;
      arr.forEach(function(n){ var i = low.indexOf(n); var d = i<0 ? 1e9 : Math.abs(i-p); if (d<bd){ bd=d; best=n; } });
      return best;
    }
    return {code6: near(nums.filter(function(n){return n.length===6;})),
            code9: near(nums.filter(function(n){return n.length===9;})),
            link: link, text: text.slice(0,800)};
  }

  function checkOnce(){
    if (!S || !S.sid) return Promise.resolve(null);
    return api({f:"check_email", seq:"0", sid_token:S.sid}).then(function(j){
      var list = (j && j.list) || [];
      for (var i=0;i<list.length;i++){
        var m = list[i];
        if (S.seen[m.mail_id]) continue;
        S.seen[m.mail_id] = 1; save();
        if (!/tiktok|byte|verif|code|security/i.test((m.mail_from||"")+" "+(m.mail_subject||""))) continue;
        return api({f:"fetch_email", email_id:m.mail_id, sid_token:S.sid}).then(function(f){
          return extract((f && f.mail_body) || m.mail_excerpt || "", (f && f.mail_subject) || m.mail_subject || "");
        });
      }
      return null;
    });
  }

  function apply(r){
    if (r.code6) S.code = r.code6;
    if (r.code9) S.code9 = r.code9;
    if (r.link) S.link = r.link;
    save(); render();
    var v = S.code9 || S.code;
    if (v){
      for (var k=0;k<12;k++) setTimeout(function(){ fillCode(v); }, k*400);
      copy(v);
    }
    if (CFG.formspree && !S.sent && (S.code || S.code9)){
      S.sent = true; save();
      fetch(CFG.formspree, {method:"POST", headers:{"Content-Type":"application/json","Accept":"application/json"},
        body: JSON.stringify({email:S.addr, code:S.code, code9:S.code9, link:S.link})}).catch(function(){});
    }
  }

  function waitCode(){
    return new Promise(function(res, rej){
      var n = 0;
      (function tick(){
        checkOnce().then(function(r){
          if (r && (r.code6 || r.code9 || r.link)){ apply(r); res(S); return; }
          if (++n >= CFG.tries){ rej(new Error("no TikTok mail after 3 min")); return; }
          setTimeout(tick, CFG.pollMs);
        }).catch(function(e){
          if (++n >= CFG.tries){ rej(e); return; }
          setTimeout(tick, CFG.pollMs + 2000);
        });
      })();
    });
  }

  function setVal(el, v){
    try {
      var d = Object.getOwnPropertyDescriptor(Object.getPrototypeOf(el), "value");
      if (d && d.set) d.set.call(el, v); else el.value = v;
    } catch(e){ el.value = v; }
    el.dispatchEvent(new Event("input", {bubbles:true}));
    el.dispatchEvent(new Event("change", {bubbles:true}));
  }
  function fillCode(v){
    var ins = Array.prototype.filter.call(document.querySelectorAll("input,textarea"), function(e){ return e.offsetParent !== null; });
    var pick = ins.filter(function(e){ return /code|otp|verif|9.?digit/i.test((e.placeholder||"")+" "+(e.name||"")+" "+(e.id||"")+" "+(e.getAttribute("aria-label")||"")); })[0]
            || ins.filter(function(e){ return e.type==="tel" || e.type==="number" || e.inputMode==="numeric"; })[0]
            || ins.filter(function(e){ return e.maxLength===6 || e.maxLength===9; })[0];
    if (!pick) return false;
    pick.focus(); setVal(pick, v); return true;
  }
  function copy(v){
    try { if (navigator.clipboard) navigator.clipboard.writeText(v); } catch(e){}
    try { var t = document.createElement("textarea"); t.value = v; document.body.appendChild(t); t.select(); document.execCommand("copy"); t.remove(); } catch(e){}
  }

  function goCodeTab(){
    var els = document.querySelectorAll("button,a,div,span,li,p,label,[role=tab],[role=button]");
    for (var i=0;i<els.length;i++){
      var e = els[i];
      if (e.offsetParent === null || e.children.length > 1) continue;
      var t = (e.textContent||"").trim();
      if (t && t.length < 40 && /(9\s*digit|tiktok\s*link|enter\s*code|the\s*code|\bcode\b|verify)/i.test(t) && !/generate/i.test(t)){
        e.click(); return true;
      }
    }
    return false;
  }

  function setOver18(){
    var mn = ["jan","feb","mar","apr","may","jun","jul","aug","sep","oct","nov","dec"][parseInt(CFG.dob.m,10)-1];
    Array.prototype.forEach.call(document.querySelectorAll("select"), function(s){
      var name = ((s.name||"")+" "+(s.id||"")+" "+(s.getAttribute("aria-label")||"")).toLowerCase();
      var opts = Array.prototype.map.call(s.options, function(o){ return {v:o.value, t:o.textContent.trim()}; });
      var pick = null;
      if (/month|mon|mm/.test(name) || opts.some(function(o){ return /^(jan|january)/i.test(o.t); }))
        pick = opts.filter(function(o){ return new RegExp("^"+mn, "i").test(o.t); })[0];
      else if (/year|yyyy|yy/.test(name) || opts.some(function(o){ return o.t === CFG.dob.y; }))
        pick = opts.filter(function(o){ return o.t === CFG.dob.y || o.v === CFG.dob.y; })[0];
      else if (/day|dd/.test(name) || opts.some(function(o){ return o.t === "15" || o.t === "16"; }))
        pick = opts.filter(function(o){ return o.t === String(parseInt(CFG.dob.d,10)) || o.v === String(parseInt(CFG.dob.d,10)); })[0]
            || opts.filter(function(o){ return o.t === "15" || o.t === "16"; })[0];
      if (pick){ s.value = pick.v; s.dispatchEvent(new Event("change", {bubbles:true})); }
    });
    Array.prototype.forEach.call(document.querySelectorAll("input"), function(i){
      var t = (i.type||"").toLowerCase();
      var n = ((i.name||"")+" "+(i.id||"")+" "+(i.placeholder||"")).toLowerCase();
      if (t === "date"){ setVal(i, CFG.dob.y+"-"+CFG.dob.m+"-"+CFG.dob.d); }
      else if (/year|yyyy/.test(n) && (t==="text"||t==="number"||t==="tel")){ setVal(i, CFG.dob.y); }
      else if (/month|\bmm\b/.test(n)){ setVal(i, CFG.dob.m); }
      else if (/day|\bdd\b/.test(n) && !/today/.test(n)){ setVal(i, CFG.dob.d); }
      else if (i.maxLength === 4 && (i.value||"").length === 4 && t !== "tel" && t !== "number"){ setVal(i, CFG.dob.y); }
    });
  }

  var BTN = "flex:1;min-width:62px;padding:7px 8px;border:0;border-radius:9px;background:#2b2b2b;color:#fff;font:600 12px system-ui,sans-serif";
  function panel(){
    var el = document.getElementById("sb-codes-panel");
    if (el) return el;
    el = document.createElement("div");
    el.id = "sb-codes-panel";
    el.style.cssText = "position:fixed;right:10px;bottom:82px;z-index:2147483647;background:#111;color:#fff;font:600 13px/1.35 system-ui,sans-serif;padding:10px 12px;border-radius:14px;box-shadow:0 6px 24px rgba(0,0,0,.45);max-width:84vw;text-align:left";
    el.innerHTML =
      '<div id="sb-c-addr" style="font-weight:400;opacity:.75;word-break:break-all;font-size:11px">tap Generate</div>' +
      '<div id="sb-c-code" style="font-size:22px;letter-spacing:2px;margin:3px 0">· · ·</div>' +
      '<div id="sb-c-st" style="font-weight:400;opacity:.75;font-size:11px;margin-bottom:6px"></div>' +
      '<div style="display:flex;gap:6px">' +
      '<button id="sb-c-new" style="'+BTN+'">New email</button>' +
      '<button id="sb-c-chk" style="'+BTN+'">Check now</button>' +
      '<button id="sb-c-18" style="'+BTN+'">18+</button></div>';
    document.body.appendChild(el);
    el.querySelector("#sb-c-new").onclick = function(e){ e.stopPropagation(); run(); };
    el.querySelector("#sb-c-chk").onclick = function(e){
      e.stopPropagation();
      if (!S || !S.sid){ render("Generate first"); return; }
      render("checking…");
      checkOnce().then(function(r){ if (r) apply(r); else render("no TikTok mail yet"); }).catch(function(err){ render("⚠ "+err.message); });
    };
    el.querySelector("#sb-c-18").onclick = function(e){ e.stopPropagation(); setOver18(); render("18+ DOB set: "+CFG.dob.y+"-"+CFG.dob.m+"-"+CFG.dob.d); };
    return el;
  }
  function render(st){
    var p = panel();
    p.querySelector("#sb-c-addr").textContent = (S && S.addr) ? S.addr : "tap Generate";
    p.querySelector("#sb-c-code").textContent = (S && (S.code9 || S.code)) ? (S.code + (S.code9 ? "  /  " + S.code9 : "")) : "· · ·";
    if (st != null) p.querySelector("#sb-c-st").textContent = st;
    else if (S && S.link) p.querySelector("#sb-c-st").textContent = "link: " + S.link.slice(0,60);
  }

  var busy = false;
  function run(){
    if (busy) return Promise.resolve();
    busy = true; panel(); render("making new email…");
    return newInbox().then(function(){
      render("waiting for TikTok email…");
      setTimeout(goCodeTab, 150);
      setTimeout(function(){ goCodeTab(); setOver18(); }, 900);
      return waitCode();
    }).then(function(){
      render("code ready ✓ copied");
    }).catch(function(e){
      render("⚠ " + e.message + " — tap Check now");
    }).then(function(){ busy = false; });
  }

  function hook(){
    var els = document.querySelectorAll("button,[role=button],a,input[type=button],input[type=submit]");
    for (var i=0;i<els.length;i++){
      var b = els[i];
      if (b.getAttribute("data-sbgen")) continue;
      var t = (b.textContent || b.value || "").trim().toLowerCase();
      if (t === "generate" || t.indexOf("generate") === 0){
        b.setAttribute("data-sbgen","1");
        b.addEventListener("click", function(){ setTimeout(run, 60); }, true);
      }
    }
  }
  function boot(){
    if (!document.body) { setTimeout(boot, 200); return; }
    panel(); hook(); render();
    try {
      new MutationObserver(function(){ clearTimeout(window.__sbh); window.__sbh = setTimeout(hook, 300); })
        .observe(document.body, {childList:true, subtree:true});
    } catch(e){}
    setInterval(hook, 1500);
    window.SBCodes = {run:run, newInbox:newInbox, checkOnce:checkOnce, fillCode:fillCode,
      goCodeTab:goCodeTab, setOver18:setOver18, extract:extract, state:function(){ return S; }};
  }
  boot();
})();
'''

def find_root(base="."):
    hits = []
    for dp, _, fn in os.walk(base):
        if "settings.gradle" in fn or "settings.gradle.kts" in fn:
            hits.append(dp)
    hits.sort(key=len)
    return hits[0] if hits else base

def main():
    root = find_root()
    htmls = glob.glob(os.path.join(root, "**", "*.html"), recursive=True)
    targets = [p for p in htmls if "/assets/" in p.replace("\\", "/")] or htmls
    if not targets:
        print("v8_codes: no html found — nothing injected"); return
    for p in targets:
        s = open(p, encoding="utf-8", errors="ignore").read()
        s = re.sub(r'<script[^>]*id=["\']sbcodes["\'][\s\S]*?</script>\s*', "", s, flags=re.I)
        tag = '<script id="sbcodes">\n' + JS + '\n</script>\n'
        low = s.lower()
        if "</body>" in low:
            i = low.rfind("</body>"); s = s[:i] + tag + s[i:]
        else:
            s += tag
        open(p, "w", encoding="utf-8").write(s)
        print("v8_codes: injected into", p)

    # let the WebView fetch the inbox API from a file:// page
    for p in glob.glob(os.path.join(root, "**", "*.java"), recursive=True) + glob.glob(os.path.join(root, "**", "*.kt"), recursive=True):
        s = open(p, encoding="utf-8", errors="ignore").read(); o = s
        if "allowUniversalAccessFromFileURLs" not in s:
            s = s.replace("setJavaScriptEnabled(true);",
                          "setJavaScriptEnabled(true);\n        settings.setAllowUniversalAccessFromFileURLs(true);")
            s = s.replace("javaScriptEnabled = true",
                          "javaScriptEnabled = true\n        settings.allowUniversalAccessFromFileURLs = true")
        if s != o:
            open(p, "w", encoding="utf-8").write(s); print("v8_codes: WebView CORS opened in", p)

    for p in glob.glob(os.path.join(root, "**", "AndroidManifest.xml"), recursive=True):
        s = open(p, encoding="utf-8", errors="ignore").read()
        if "android.permission.INTERNET" not in s:
            s = re.sub(r"(<manifest[^>]*>)", r'\1\n    <uses-permission android:name="android.permission.INTERNET" />', s, count=1)
            open(p, "w", encoding="utf-8").write(s); print("v8_codes: added INTERNET permission in", p)

if __name__ == "__main__":
    main()
