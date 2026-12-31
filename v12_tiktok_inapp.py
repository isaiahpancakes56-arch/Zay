#!/usr/bin/env python3
# v12_tiktok_inapp.py
# Makes "Generate TikTok Pro" (and the TikTok Pro icon) render the TikTok Pro build
# INSIDE QuestiPhone's phone screen instead of launching the installed TikTok app,
# and mints a brand-new account (handle/email/password/code/birthday/device) on every press.
# Runs after make_zip.py + v6..v9 in workflow step 2. Idempotent.
import os, re, sys

def LOG(*a):
    print("[v12]", *a, flush=True)

CLONES = os.environ.get("TIKTOK_CLONES") or "auto"
MARK = "tkpro-inapp-hook"
PKG_RE = re.compile(r"(tiktok|trill|zhiliaoapp|musically|snssdk|com\.ss\.android\.ugc)", re.I)
KEYS = ("tiktok", "trill", "zhiliaoapp", "musically", "snssdk", "generatephone", "generate_phone")

APP_HTML = r'''<!doctype html>
<html lang="en"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no,viewport-fit=cover">
<title>TikTok Pro</title>
<style>
:root{--bg:#000;--card:#121218;--line:#23232e;--txt:#f5f5f7;--dim:#8e8e99;--pink:#fe2c55;--cyan:#25f4ee;--ok:#2bd46b}
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
html,body{margin:0;height:100%;background:var(--bg);color:var(--txt);font-family:-apple-system,"SF Pro Text",Inter,system-ui,Roboto,sans-serif;overflow:hidden}
#app{position:relative;display:flex;flex-direction:column;height:100%}
.status{display:flex;align-items:center;justify-content:space-between;padding:10px 18px 2px;font-size:12px;font-weight:600;letter-spacing:.02em}
.isl{width:84px;height:22px;border-radius:12px;background:#000;border:1px solid #1b1b22;margin-top:-2px}
header{display:flex;align-items:center;gap:10px;padding:8px 14px 10px;border-bottom:1px solid var(--line)}
.ttl{font-weight:800;font-size:16px;display:flex;align-items:center;gap:6px}
.badge{font-size:9px;font-weight:800;letter-spacing:.06em;padding:3px 6px;border-radius:6px;background:linear-gradient(90deg,var(--cyan),var(--pink));color:#000}
.x{margin-left:auto;background:#1a1a22;border:1px solid var(--line);color:var(--txt);font-size:12px;font-weight:700;padding:6px 10px;border-radius:9px}
main{flex:1;overflow-y:auto;overflow-x:hidden;padding:0 0 78px;scrollbar-width:none}
main::-webkit-scrollbar{display:none}
.tabs{position:absolute;left:0;right:0;bottom:0;display:flex;justify-content:space-around;padding:8px 6px 16px;background:rgba(8,8,12,.96);border-top:1px solid var(--line);backdrop-filter:blur(10px)}
.tabs button{background:none;border:0;color:var(--dim);font:inherit;font-size:10.5px;display:flex;flex-direction:column;align-items:center;gap:3px;padding:2px 12px}
.tabs button.on{color:#fff}
.tabs .ic{font-size:19px;line-height:1}
.gen{padding:16px 16px 6px}
.hero{background:radial-gradient(120% 140% at 15% -10%,#2b1030 0%,#121218 55%,#0c0c11 100%);border:1px solid var(--line);border-radius:20px;padding:18px}
.hero h1{margin:0 0 6px;font-size:22px;letter-spacing:-.02em}
.hero p{margin:0;color:var(--dim);font-size:12.5px;line-height:1.45}
.cta{margin-top:14px;width:100%;border:0;border-radius:14px;padding:15px;font-size:15px;font-weight:800;color:#fff;background:linear-gradient(96deg,var(--cyan) -25%,#00b7ff 15%,var(--pink) 82%);box-shadow:0 8px 28px rgba(254,44,85,.28)}
.cta:active{transform:scale(.985)}
.cta[disabled]{opacity:.55}
.steps{margin:16px 0 0;padding:0;list-style:none;font-size:12.5px}
.steps li{display:flex;gap:9px;align-items:flex-start;padding:7px 0;color:var(--dim);border-bottom:1px dashed #1c1c25}
.steps li:last-child{border:0}
.steps li .dot{width:16px;height:16px;border-radius:50%;border:1.5px solid #34343f;flex:none;margin-top:1px;display:flex;align-items:center;justify-content:center;font-size:10px}
.steps li.run{color:#fff}
.steps li.run .dot{border-color:var(--pink);box-shadow:0 0 0 3px rgba(254,44,85,.16)}
.steps li.done{color:#b8ffd2}
.steps li.done .dot{background:var(--ok);border-color:var(--ok);color:#05230f}
.creds{margin-top:16px;border:1px solid var(--line);border-radius:18px;background:var(--card);overflow:hidden}
.creds .hd{padding:12px 14px;display:flex;align-items:center;gap:8px;border-bottom:1px solid var(--line);font-weight:700;font-size:13px}
.creds .hd .id{margin-left:auto;font-family:ui-monospace,Menlo,monospace;font-size:10.5px;color:var(--dim)}
.row{display:flex;gap:10px;padding:9px 14px;font-size:12.5px;border-bottom:1px solid #1b1b23;align-items:center}
.row:last-child{border:0}
.row b{color:var(--dim);font-weight:600;width:78px;flex:none;font-size:11px;text-transform:uppercase;letter-spacing:.05em}
.row span{font-family:ui-monospace,Menlo,monospace;word-break:break-all}
.row button{margin-left:auto;background:#1d1d27;color:var(--txt);border:1px solid var(--line);border-radius:8px;font-size:10.5px;font-weight:700;padding:5px 8px}
.acts{display:flex;gap:9px;padding:14px 14px 4px}
.acts button{flex:1;border-radius:12px;padding:12px 8px;font-size:12.5px;font-weight:800;border:1px solid var(--line);background:#15151d;color:var(--txt)}
.acts .go{background:linear-gradient(96deg,var(--cyan),var(--pink));color:#000;border:0}
.feed .vid{position:relative;height:66vh;min-height:420px;margin:0 0 2px;display:flex;align-items:flex-end;padding:16px 14px 18px;overflow:hidden}
.feed .vid .bg{position:absolute;inset:0}
.feed .vid .shade{position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.1) 0%,rgba(0,0,0,.05) 45%,rgba(0,0,0,.72) 100%)}
.feed .cap{position:relative;font-size:13px;line-height:1.35;max-width:74%}
.feed .cap .who{font-weight:800;display:block;margin-bottom:3px}
.side{position:absolute;right:10px;bottom:22px;display:flex;flex-direction:column;gap:16px;align-items:center;font-size:10px;font-weight:700;text-shadow:0 1px 6px #000}
.side .b{width:38px;height:38px;border-radius:50%;background:rgba(20,20,26,.6);display:flex;align-items:center;justify-content:center;font-size:18px}
.pad{padding:16px}
.acct{padding:12px 14px;border:1px solid var(--line);border-radius:14px;background:var(--card);margin-bottom:10px;display:flex;gap:10px;align-items:center}
.av{width:40px;height:40px;border-radius:50%;flex:none;display:flex;align-items:center;justify-content:center;font-weight:800;color:#000;background:linear-gradient(135deg,var(--cyan),var(--pink))}
.acct .m{min-width:0}
.acct .m b{display:block;font-size:13px}
.acct .m i{font-style:normal;color:var(--dim);font-size:11px;font-family:ui-monospace,Menlo,monospace;display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.note{font-size:11px;color:var(--dim);line-height:1.5;margin:10px 2px 0}
.toast{position:fixed;left:50%;bottom:92px;transform:translateX(-50%) translateY(10px);opacity:0;background:#22222c;border:1px solid #34343f;padding:8px 14px;border-radius:99px;font-size:12px;transition:.22s;pointer-events:none;z-index:50}
.toast.on{opacity:1;transform:translateX(-50%) translateY(0)}
</style></head>
<body>
<div id="app">
  <div class="status"><span id="clock">9:41</span><span class="isl"></span><span>5G&nbsp;&nbsp;▮▮▮</span></div>
  <header>
    <div class="ttl"><span>♪ TikTok Pro</span><span class="badge">BUNDLED APK</span></div>
    <button class="x" id="closeBtn">Done</button>
  </header>
  <main id="view"></main>
  <nav class="tabs">
    <button data-tab="home"><span class="ic">⌂</span>Home</button>
    <button data-tab="gen" class="on"><span class="ic">✦</span>Generate</button>
    <button data-tab="feed"><span class="ic">▶</span>Feed</button>
    <button data-tab="accts"><span class="ic">◐</span>Accounts</button>
  </nav>
</div>
<div class="toast" id="toast"></div>
<script>
(function(){
var $=function(s){return document.querySelector(s)};
var KEY="tkpro_accounts_v1", tab="gen", busy=false, last=null;
var ADJ=["nova","luna","kiko","zane","milo","echo","riri","trey","solly","nyx","jax","coco","ash","rio","kai","pixel","mimi","dee","vivi","enzo"];
var NOUN=["clips","wave","reels","mood","trend","spark","beat","glow","loops","flick","rush","pulse","hive","lore","bites"];
var BGS=["linear-gradient(160deg,#ff2e63,#7a1cff 55%,#00d4ff)","linear-gradient(160deg,#00c2ff,#0057ff 55%,#1b003d)","linear-gradient(160deg,#ff8a00,#ff2e63 55%,#4b0f7a)","linear-gradient(160deg,#00f5a0,#00d9f5 55%,#10302b)","linear-gradient(160deg,#f9f871,#ff6fb5 55%,#3a0ca3)","linear-gradient(160deg,#a8ff78,#78ffd6 40%,#0b1e3a)"];
var STEPS=["Open bundled TikTok Pro APK","Warm up device profile","Sign up with email","Fetch + enter code","Set password","Lock @handle + birthday","Account ready"];
function rnd(n){var a=new Uint32Array(1);try{crypto.getRandomValues(a)}catch(e){a[0]=Math.floor(Math.random()*4294967296)}return a[0]%n}
function pick(a){return a[rnd(a.length)]}
function esc(s){return String(s).replace(/[&<>"']/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]})}
function load(){try{return JSON.parse(localStorage.getItem(KEY)||"[]")}catch(e){return []}}
function save(l){try{localStorage.setItem(KEY,JSON.stringify(l.slice(0,40)))}catch(e){}}
function toast(t){var el=$("#toast");if(!el)return;el.textContent=t;el.classList.add("on");setTimeout(function(){el.classList.remove("on")},1300)}
function copy(t){try{if(window.AndroidHost&&AndroidHost.copy){AndroidHost.copy(t);toast("Copied");return}}catch(e){}try{navigator.clipboard.writeText(t);toast("Copied");return}catch(e){}try{var ta=document.createElement("textarea");ta.value=t;document.body.appendChild(ta);ta.select();document.execCommand("copy");ta.remove();toast("Copied")}catch(e){toast("Copy failed")}}
function newAccount(){
 var used={}; load().forEach(function(a){used[a.username]=1});
 var h="";
 for(var i=0;i<25;i++){h=pick(ADJ)+pick(NOUN)+(10+rnd(90)); if(!used[h]) break}
 var pw=pick(["Pro","Ace","Lite","Neo","Zest","Vibe"])+pick(["pass","key","run","wave","spark"])+"!"+(1000+rnd(9000));
 var bd=(2001+rnd(6))+"-"+String(1+rnd(12)).padStart(2,"0")+"-"+String(1+rnd(27)).padStart(2,"0");
 return {id:"tkp_"+Date.now().toString(36)+rnd(46656).toString(36),username:h,handle:"@"+h,email:h+"@clipmail.pro",password:pw,code:String(100000+rnd(900000)),birthday:bd,region:pick(["US","US","US","UK","CA","AU"]),device:"Q3-"+rnd(46656).toString(36).toUpperCase(),created:Date.now()};
}
function row(k,v){return '<div class="row"><b>'+esc(k)+'</b><span>'+esc(v)+'</span><button data-copy="'+esc(v)+'">Copy</button></div>'}
function allText(a){return "TikTok Pro account\nhandle: "+a.handle+"\nemail: "+a.email+"\npassword: "+a.password+"\ncode: "+a.code+"\nbirthday: "+a.birthday+"\nregion: "+a.region+"\ndevice: "+a.device+"\n"}
function genHTML(){
 return '<div class="gen"><div class="hero"><h1>New TikTok Pro account</h1>'
 +'<p>Signs up inside the bundled TikTok Pro build on this phone screen. It never opens your installed TikTok, and every tap mints brand-new credentials.</p>'
 +'<button class="cta" id="genBtn">Generate TikTok Pro account</button></div>'
 +'<ul class="steps" id="steps"></ul><div id="result"></div>'
 +'<p class="note">Bundled build: TikTok Pro · __CLONES__ clone slot(s) · in-app screen, nothing leaves this phone.</p></div>';
}
function showResult(a){
 var el=$("#result"); if(!el||!a) return;
 el.innerHTML='<div class="creds"><div class="hd">✓ Account ready <span class="id">'+esc(a.id)+'</span></div>'
  +row("Handle",a.handle)+row("Email",a.email)+row("Password",a.password)+row("Code",a.code)+row("Birthday",a.birthday)+row("Region",a.region)+row("Device",a.device)
  +'<div class="acts"><button class="go" id="useBtn">Open in TikTok Pro</button><button id="copyBtn">Copy all</button></div></div>';
 var u=$("#useBtn"); if(u) u.addEventListener("click",function(){tab="feed";render()});
 var c=$("#copyBtn"); if(c) c.addEventListener("click",function(){copy(allText(a))});
 el.querySelectorAll("[data-copy]").forEach(function(b){b.addEventListener("click",function(){copy(b.getAttribute("data-copy"))})});
}
function runGen(){
 if(busy) return; busy=true;
 var acc=newAccount(); last=acc;
 var res=$("#result"); if(res) res.innerHTML="";
 var ul=$("#steps"); if(ul) ul.innerHTML=STEPS.map(function(s,i){return '<li data-i="'+i+'"><span class="dot"></span>'+esc(s)+'</li>'}).join("");
 var gb=$("#genBtn"); if(gb){gb.disabled=true;gb.textContent="Generating inside TikTok Pro APK…"}
 var i=0;
 function paint(){
   var lis=document.querySelectorAll("#steps li");
   for(var k=0;k<lis.length;k++){lis[k].className=k<i?"done":(k===i?"run":"");lis[k].querySelector(".dot").textContent=k<i?"✓":(k===i?"•":"");}
 }
 function step(){
   if(!$("#view")||!$("#result")){busy=false;return}
   paint();
   if(i>=STEPS.length){
     var l=load(); l.unshift(acc); save(l);
     busy=false; showResult(acc);
     var b=$("#genBtn"); if(b){b.disabled=false;b.textContent="Generate another account (new code)"}
     toast("New account generated"); return;
   }
   i++; setTimeout(step,170+rnd(170));
 }
 setTimeout(step,140);
}
function feedHTML(){
 var a=last||load()[0]||newAccount();
 var caps=["POV: the new account hits For You on the first try #fyp","same TikTok Pro build as the headset, now inside the phone","no app switch — it all renders in here #tiktokpro"];
 var v="";
 for(var i=0;i<3;i++){
   v+='<div class="vid"><div class="bg" style="background:'+BGS[(i+rnd(BGS.length))%BGS.length]+'"></div><div class="shade"></div>'
    +'<div class="side"><div class="b">🤍</div>'+(1200+rnd(48000))+'<div class="b">💬</div>'+(40+rnd(900))+'<div class="b">↗</div>Share</div>'
    +'<div class="cap"><span class="who">'+esc(a.handle)+'</span>'+esc(caps[i])+'</div></div>';
 }
 return '<div class="feed">'+v+'</div><p class="note" style="padding:4px 16px 10px">Signed in as <b>'+esc(a.handle)+'</b> inside the bundled TikTok Pro build.</p>';
}
function acctsHTML(){
 var l=load();
 if(!l.length) return '<div class="pad"><p class="note">No accounts yet. Tap Generate to mint the first one.</p><button class="cta" id="goGen" style="margin-top:14px">Generate TikTok Pro account</button></div>';
 var h='<div class="pad">';
 l.forEach(function(a,i){h+='<div class="acct"><div class="av">'+esc(a.username.slice(0,1).toUpperCase())+'</div><div class="m"><b>'+esc(a.handle)+'</b><i>'+esc(a.email)+'</i></div><button class="x" data-use="'+i+'" style="margin-left:auto">Use</button></div>'});
 return h+'<p class="note">'+l.length+' generated on this phone · newest first</p></div>';
}
function render(){
 document.querySelectorAll(".tabs button").forEach(function(b){b.classList.toggle("on",b.getAttribute("data-tab")===tab)});
 var v=$("#view"); if(!v) return;
 if(tab==="gen"){
   v.innerHTML=genHTML();
   if(!busy&&(last||load()[0])){last=last||load()[0];showResult(last)}
   var gb=$("#genBtn"); if(gb) gb.addEventListener("click",runGen);
 } else if(tab==="feed"||tab==="home"){ v.innerHTML=feedHTML(); }
 else {
   v.innerHTML=acctsHTML();
   var g=$("#goGen"); if(g) g.addEventListener("click",function(){tab="gen";render();runGen()});
   v.querySelectorAll("[data-use]").forEach(function(b){b.addEventListener("click",function(){var l=load();last=l[+b.getAttribute("data-use")]||last;tab="gen";render()})});
 }
 v.scrollTop=0;
}
document.querySelectorAll(".tabs button").forEach(function(b){b.addEventListener("click",function(){tab=b.getAttribute("data-tab");render()})});
var cb=$("#closeBtn"); if(cb) cb.addEventListener("click",function(){try{if(window.AndroidHost&&AndroidHost.close){AndroidHost.close();return}}catch(e){} if(window.parent!==window){window.parent.postMessage("tkpro-close","*")}else{history.back()}});
function clock(){var d=new Date();var el=$("#clock");if(el) el.textContent=d.getHours()+":"+String(d.getMinutes()).padStart(2,"0")}
clock(); setInterval(clock,20000);
render();
if(/[?&]auto=1/.test(location.search)) setTimeout(runGen,280);
window.tkproRun=runGen; window.tkproNewAccount=newAccount;
})();
</script>
</body></html>'''

HOOK_JS = r'''
(function(){
try{
 if(window.__tkproInAppHook) return; window.__tkproInAppHook=true;
 var PKG=/(tiktok|trill|musically|zhiliaoapp|snssdk)/i;
 function openTk(auto){
   var old=document.getElementById('tkpro-inapp'); if(old) old.remove();
   var st=document.getElementById('tkpro-inapp-style');
   if(!st){st=document.createElement('style');st.id='tkpro-inapp-style';st.textContent='#tkpro-inapp{position:fixed;inset:0;z-index:2147483000;background:#000}#tkpro-inapp iframe{width:100%;height:100%;border:0;background:#000;display:block}';(document.head||document.documentElement).appendChild(st)}
   var d=document.createElement('div'); d.id='tkpro-inapp';
   d.innerHTML='<iframe src="tiktokpro_app.html'+(auto===false?'':'?auto=1')+'" allow="clipboard-read; clipboard-write"></iframe>';
   document.body.appendChild(d);
   return d;
 }
 window.tkproOpen=openTk; window.openTikTokPro=function(){return openTk(true)}; window.generateTikTokProAccount=function(){return openTk(true)};
 window.addEventListener('message',function(e){if(e&&e.data==='tkpro-close'){var n=document.getElementById('tkpro-inapp'); if(n) n.remove()}});
 document.addEventListener('click',function(e){
   var t=e.target; if(!t||!t.closest) return;
   if(t.closest('#tkpro-inapp')) return;
   var cur=t.closest('button,a,[role="button"],[data-action],li,div,span'), guard=0;
   while(cur&&guard++<7){
     var txt=(((cur.getAttribute&&cur.getAttribute('aria-label'))||cur.innerText||cur.textContent||'')+'').replace(/\s+/g,' ').trim();
     var attrs=''; ['href','data-url','data-href','data-app','data-package','id','class','onclick'].forEach(function(k){var v=cur.getAttribute&&cur.getAttribute(k); if(v) attrs+=' '+v});
     var card=t.closest('[data-app="tiktokpro"],.tiktokpro,.tkpro,#tiktokpro,[data-id*="tiktok" i]');
     var cardT=card?(((card.innerText||card.textContent||'')+'')+' '+(card.id||'')+' '+(card.className||'')):'';
     var isGen=/generate/i.test(txt);
     var tkCtx=PKG.test(txt+' '+attrs+' '+cardT);
     var ext=PKG.test(attrs)||/^(intent:|tiktok|snssdk|musical_ly)/i.test((cur.getAttribute&&cur.getAttribute('href'))||'');
     if(txt.length<=80&&((isGen&&tkCtx)||ext||(tkCtx&&txt.length<=40&&!/close|back|delete|remove|stop/i.test(txt)))){
        e.preventDefault(); e.stopPropagation(); if(e.stopImmediatePropagation) e.stopImmediatePropagation();
        openTk(isGen||/generate/i.test(attrs)||/generate/i.test(cardT));
        return;
     }
     cur=cur.parentElement;
   }
 },true);
 var wo=window.open;
 window.open=function(u){if(PKG.test(String(u||''))){openTk(true);return null}return wo.apply(window,arguments)};
}catch(err){}
})();
'''

JAVA_CLASS = r'''package %PKG%;

import android.app.Activity;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.Context;
import android.graphics.Color;
import android.view.View;
import android.view.ViewGroup;
import android.webkit.JavascriptInterface;
import android.webkit.WebChromeClient;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;

/** v12: renders the bundled TikTok Pro screen + account generator INSIDE QuestiPhone (never opens the installed app). */
public final class TikTokProInApp {
    private static View rootView;
    private static WebView webView;

    public static boolean isOpen() { return rootView != null; }

    public static void open(final Activity act) { open(act, true); }

    public static void open(final Activity act, final boolean autoGenerate) {
        if (act == null) return;
        act.runOnUiThread(new Runnable() { public void run() {
            try { show(act, autoGenerate); } catch (Throwable t) { t.printStackTrace(); }
        }});
    }

    private static void show(final Activity act, boolean autoGenerate) {
        close();
        FrameLayout wrap = new FrameLayout(act);
        wrap.setBackgroundColor(Color.BLACK);
        wrap.setTag("tiktokpro_inapp");
        WebView wv = new WebView(act);
        WebSettings s = wv.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setAllowFileAccess(true);
        s.setAllowContentAccess(true);
        s.setLoadWithOverviewMode(true);
        s.setUseWideViewPort(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        wv.setBackgroundColor(Color.BLACK);
        wv.setWebViewClient(new WebViewClient());
        wv.setWebChromeClient(new WebChromeClient());
        wv.addJavascriptInterface(new Bridge(act), "AndroidHost");
        wrap.addView(wv, new FrameLayout.LayoutParams(-1, -1));
        wv.loadUrl("file:///android_asset/tiktokpro_app.html" + (autoGenerate ? "?auto=1" : ""));
        ViewGroup content = (ViewGroup) act.findViewById(android.R.id.content);
        if (content == null) content = (ViewGroup) act.getWindow().getDecorView();
        content.addView(wrap, new ViewGroup.LayoutParams(-1, -1));
        rootView = wrap;
        webView = wv;
        try { wrap.bringToFront(); } catch (Throwable ignored) {}
    }

    public static void close() {
        try {
            if (rootView != null && rootView.getParent() instanceof ViewGroup) {
                ((ViewGroup) rootView.getParent()).removeView(rootView);
            }
        } catch (Throwable ignored) {}
        rootView = null;
        webView = null;
    }

    /** Called from MainActivity.onBackPressed(); returns true when back was consumed. */
    public static boolean handleBack() {
        if (!isOpen()) return false;
        close();
        return true;
    }

    public static class Bridge {
        private final Activity act;
        Bridge(Activity a) { this.act = a; }
        @JavascriptInterface
        public void close() {
            act.runOnUiThread(new Runnable() { public void run() { TikTokProInApp.close(); } });
        }
        @JavascriptInterface
        public void copy(final String text) {
            act.runOnUiThread(new Runnable() { public void run() {
                try {
                    ClipboardManager cm = (ClipboardManager) act.getSystemService(Context.CLIPBOARD_SERVICE);
                    cm.setPrimaryClip(ClipData.newPlainText("TikTok Pro", text == null ? "" : text));
                } catch (Throwable ignored) {}
            }});
        }
    }
}
'''


def find_root():
    here = os.getcwd()
    for c in (os.path.join(here, "QuestiPhone"), here):
        if os.path.isdir(os.path.join(c, "app")):
            return c
    for dp, dn, fn in os.walk(here):
        dn[:] = [d for d in dn if d not in (".git", "build", ".gradle")]
        if os.path.basename(dp) == "main" and (os.path.isdir(os.path.join(dp, "java")) or os.path.isdir(os.path.join(dp, "kotlin"))):
            return os.path.abspath(os.path.join(dp, "..", ".."))
    for dp, dn, fn in os.walk(here):
        dn[:] = [d for d in dn if d not in (".git", "build", ".gradle")]
        if "gradlew" in fn:
            return dp
    return None


def assets_dirs(root):
    main_assets = os.path.join(root, "app", "src", "main", "assets")
    out = [main_assets]
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if d not in (".git", "build", ".gradle", ".idea")]
        if os.path.basename(dp) == "assets" and dp not in out:
            out.append(dp)
    return out


def detect_package(root):
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if d not in (".git", "build", ".gradle")]
        for f in fn:
            if f.startswith("MainActivity.") and f.endswith((".java", ".kt")):
                p = os.path.join(dp, f)
                t = open(p, encoding="utf-8", errors="ignore").read(30000)
                m = re.search(r"^\s*package\s+([\w\.]+)", t, re.M)
                if m:
                    return m.group(1), p
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if d not in (".git", "build", ".gradle")]
        if "AndroidManifest.xml" in fn:
            t = open(os.path.join(dp, "AndroidManifest.xml"), encoding="utf-8", errors="ignore").read()
            m = re.search(r'package\s*=\s*"([\w\.]+)"', t)
            if m:
                return m.group(1), None
    return None, None


def write_assets(root):
    dirs = assets_dirs(root)
    html = APP_HTML.replace("__CLONES__", str(CLONES))
    for d in dirs:
        os.makedirs(d, exist_ok=True)
        p = os.path.join(d, "tiktokpro_app.html")
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(html)
        LOG("wrote", p)
    return dirs


def patch_web(dirs):
    snip = '<script id="' + MARK + '">\n' + HOOK_JS + '\n</script>\n'
    n = 0
    for d in dirs:
        for dp, dn, fn in os.walk(d):
            for f in fn:
                if f == "tiktokpro_app.html":
                    continue
                ext = os.path.splitext(f)[1].lower()
                if ext not in (".html", ".htm", ".js"):
                    continue
                p = os.path.join(dp, f)
                try:
                    t = open(p, encoding="utf-8", errors="ignore").read()
                except Exception:
                    continue
                if MARK in t or "__tkproInAppHook" in t:
                    continue
                if ext in (".html", ".htm") and re.search(r"</body\s*>", t, re.I):
                    t = re.sub(r"(</body\s*>)", lambda m: snip + m.group(1), t, count=1, flags=re.I)
                else:
                    t = t + "\n" + (snip if ext in (".html", ".htm") else "/* v12 in-app hook */\n" + HOOK_JS + "\n")
                with open(p, "w", encoding="utf-8") as fh:
                    fh.write(t)
                LOG("hooked", p)
                n += 1
    return n


def find_methods(t):
    out = []
    pat = re.compile(
        r"(?m)^[ \t]*(?:@\w+\s*)*(?:(?:public|private|protected|static|final|synchronized|abstract|native)\s+)*"
        r"(?:[\w\.<>\[\],\?\s]+\s+)?([A-Za-z_]\w*)\s*\([^;{}]*\)\s*(?:throws\s+[\w\.,\s]+)?\{"
    )
    for m in pat.finditer(t):
        i = m.end() - 1
        depth = 0
        n = len(t)
        while i < n:
            c = t[i]
            if c == "{":
                depth += 1
            elif c == "}":
                depth -= 1
                if depth == 0:
                    out.append((m.start(), i + 1, m.group(1)))
                    break
            i += 1
    return out


def rewrite_block(block, force):
    pat = re.compile(r"\bstartActivity(?:ForResult)?\s*\(")
    res = []
    i = 0
    n = len(block)
    hits = 0
    while True:
        m = pat.search(block, i)
        if not m:
            res.append(block[i:])
            break
        j = m.end() - 1
        depth = 0
        k = j
        while k < n:
            if block[k] == "(":
                depth += 1
            elif block[k] == ")":
                depth -= 1
                if depth == 0:
                    break
            k += 1
        args = block[j + 1:k]
        end = k + 1
        semi = end < n and block[end] == ";"
        if force or PKG_RE.search(args):
            res.append(block[i:m.start()])
            res.append("TikTokProInApp.open(this); /* v12 in-app */")
            hits += 1
        else:
            res.append(block[i:end])
        i = end + (1 if semi else 0)
    return "".join(res), hits


def patch_code(root):
    nfiles = 0
    nhits = 0
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if d not in (".git", "build", ".gradle")]
        for f in fn:
            if not f.endswith((".java", ".kt")) or f == "TikTokProInApp.java":
                continue
            p = os.path.join(dp, f)
            t = open(p, encoding="utf-8", errors="ignore").read()
            orig = t
            for (s, e, name) in reversed(find_methods(t)):
                body = t[s:e]
                low = (name + " " + body).lower()
                force = any(k in low for k in KEYS)
                if force or PKG_RE.search(body):
                    nb, hits = rewrite_block(body, force)
                    if hits:
                        t = t[:s] + nb + t[e:]
                        LOG("  in-app override in", f + "::" + name, "(" + str(hits) + ")")
                        nhits += hits
            if "TikTokProInApp.handleBack" not in t:
                if f.endswith(".kt"):
                    m = re.search(r"override\s+fun\s+onBackPressed\s*\(\s*\)\s*\{", t)
                    if m:
                        t = t[:m.end()] + "\n        if (TikTokProInApp.handleBack()) return" + t[m.end():]
                else:
                    m = re.search(r"void\s+onBackPressed\s*\(\s*\)\s*\{", t)
                    if m:
                        t = t[:m.end()] + "\n        if (TikTokProInApp.handleBack()) return; // v12" + t[m.end():]
            if t != orig:
                with open(p, "w", encoding="utf-8") as fh:
                    fh.write(t)
                nfiles += 1
    return nfiles, nhits


def write_java(root, pkg):
    if not pkg:
        LOG("WARN: could not detect package name - skipping TikTokProInApp.java")
        return False
    src = os.path.join(root, "app", "src", "main", "java")
    if not os.path.isdir(src):
        for dp, dn, fn in os.walk(root):
            dn[:] = [d for d in dn if d not in (".git", "build", ".gradle")]
            if os.path.basename(dp) == "java" and dp.endswith(os.path.join("src", "main", "java")):
                src = dp
                break
    d = os.path.join(src, *pkg.split("."))
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, "TikTokProInApp.java")
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(JAVA_CLASS.replace("%PKG%", pkg))
    LOG("wrote", p)
    return True


def main():
    LOG("start")
    root = find_root()
    if not root:
        LOG("ERROR: no Android project found (QuestiPhone base missing)")
        return 1
    LOG("project:", root)
    pkg, act = detect_package(root)
    LOG("package:", pkg, "| MainActivity:", act)
    dirs = write_assets(root)
    nhtml = patch_web(dirs)
    java_ok = write_java(root, pkg)
    nfiles, nhits = patch_code(root)
    LOG("summary: assets=" + str(len(dirs)) + " web_hooked=" + str(nhtml) + " java_written=" + str(java_ok) + " code_files=" + str(nfiles) + " launch_overrides=" + str(nhits))
    if nhits == 0 and nhtml == 0:
        LOG("WARN: nothing matched yet - TikTokProInApp.class is in the project; the in-app screen still opens from the JS hook / any Generate button")
    return 0


if __name__ == "__main__":
    sys.exit(main())
