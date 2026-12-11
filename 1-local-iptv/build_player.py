# -*- coding: utf-8 -*-
"""
build_player.py  -  Turn channels.json into a standalone LOCAL IPTV web player.

Reads  : channels.json   (produced by build_guide.py)
Writes : index.html       (the watch page: searchable sidebar + embedded hls.js player)
         guide.html        (the old flat guide, kept for reference)

Serves a real TV experience: click a channel on the left, it plays on the right via
hls.js (vendored locally as hls.min.js). Geo-blocked / CORS-blocked / dead streams will
fail to play -- each row has a COPY button so you can paste into VLC, which ignores CORS.

Run: python build_player.py
"""
import json, os, html
from build_guide import CC  # reuse the country-code -> name map

HERE = os.path.dirname(os.path.abspath(__file__))

def main():
    with open(os.path.join(HERE, "channels.json"), encoding="utf-8") as f:
        chans = json.load(f)

    # build_guide.py writes the flat guide AS index.html; move it aside to guide.html before
    # this script overwrites index.html with the player. The sentinel must match the guide's
    # <title> and must never match the player's ("LOCAL IPTV"), or we would copy a player
    # over guide.html. Keep it in sync with write_html() in build_guide.py.
    old = os.path.join(HERE, "index.html")
    if os.path.exists(old):
        with open(old, encoding="utf-8") as f:
            cur = f.read()
        if "- Channel Guide" in cur:  # only move the guide, never a player
            with open(os.path.join(HERE, "guide.html"), "w", encoding="utf-8") as f:
                f.write(cur)

    import collections
    cat = collections.Counter(c for ch in chans for c in ch["g"])
    cnt = collections.Counter(ch["c"] for ch in chans if ch["c"])
    cats_sorted = [k for k, _ in cat.most_common()]
    ctry_sorted = sorted({ch["c"] for ch in chans if ch["c"]}, key=lambda c: (-cnt[c], c))

    cat_opts = "".join(f'<option value="{html.escape(c)}">{html.escape(c)} ({cat[c]:,})</option>'
                       for c in cats_sorted)
    ctry_opts = "".join(
        f'<option value="{c}">{html.escape(CC.get(c, c.upper()))} ({cnt[c]:,})</option>'
        for c in ctry_sorted)

    data = json.dumps(chans, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    cc_json = json.dumps(CC)

    tpl = TEMPLATE
    tpl = tpl.replace("__TOTAL__", f"{len(chans):,}")
    tpl = tpl.replace("__CAT_OPTS__", cat_opts)
    tpl = tpl.replace("__CTRY_OPTS__", ctry_opts)
    tpl = tpl.replace("__CC_JSON__", cc_json)
    tpl = tpl.replace("__DATA__", data)
    with open(os.path.join(HERE, "index.html"), "w", encoding="utf-8") as f:
        f.write(tpl)
    print(f"wrote index.html (player) with {len(chans):,} channels; guide.html kept")


TEMPLATE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>LOCAL IPTV</title>
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'><rect width='16' height='16' fill='%23050805'/><rect x='2' y='3' width='12' height='8' rx='1' fill='none' stroke='%237CFC00' stroke-width='1.2'/><line x1='6' y1='13' x2='10' y2='13' stroke='%237CFC00' stroke-width='1.2'/></svg>">
<link rel="apple-touch-icon" href="data:,">
<style>
  :root{--grn:#7CFC00;--grn2:#4caf50;--dim:#3a7a3a;--bg:#050805;--panel:#0a140a;--line:#1e3d1e}
  *{box-sizing:border-box}
  html,body{margin:0;height:100%;background:var(--bg);color:var(--grn);
    font-family:Consolas,'Courier New',monospace;line-height:1.4;overflow:hidden}
  .app{display:flex;height:100vh}
  /* ---- sidebar ---- */
  .side{width:360px;flex:none;display:flex;flex-direction:column;border-right:1px solid var(--line);background:#040704}
  .brand{padding:12px 14px;border-bottom:1px solid var(--line)}
  .brand h1{margin:0;font-size:18px;letter-spacing:4px;text-shadow:0 0 9px rgba(124,252,0,.5)}
  .brand p{margin:3px 0 0;font-size:11px;color:#6fae6f}
  .filters{padding:9px 12px;border-bottom:1px solid var(--line);display:flex;flex-direction:column;gap:7px}
  .filters input[type=text],.filters select{background:#0c1a0c;color:var(--grn);border:1px solid var(--line);
    border-radius:4px;padding:7px 8px;font-family:inherit;font-size:12px;width:100%}
  .frow{display:flex;gap:7px}.frow select{flex:1}
  .toggles{display:flex;gap:14px;font-size:11px;color:#9fdf9f}
  .toggles label{display:flex;align-items:center;gap:5px;cursor:pointer}
  #count{font-size:11px;color:#6fae6f;padding:5px 12px;border-bottom:1px solid #0f1f0f}
  .list{flex:1;overflow-y:auto}
  .ch{display:flex;align-items:center;gap:9px;padding:6px 10px;border-bottom:1px solid #0c180c;cursor:pointer}
  .ch:hover{background:#0a160a}
  .ch.on{background:#10260f;box-shadow:inset 3px 0 0 var(--grn)}
  .ch img{width:32px;height:24px;object-fit:contain;flex:none;background:#0c1a0c;border:1px solid #122312;border-radius:3px}
  .ch .nm{flex:1;min-width:0}
  .ch .t{font-size:13px;color:#dfffdf;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
  .ch .s{font-size:10px;color:#6fae6f;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
  .ch .cp{flex:none;background:#0c1a0c;color:var(--grn);border:1px solid var(--line);border-radius:3px;
    font-family:inherit;font-size:10px;padding:3px 6px;cursor:pointer;opacity:.7}
  .ch .cp:hover{opacity:1}
  .more{margin:10px;padding:8px;background:#0c1a0c;color:var(--grn);border:1px solid var(--line);
    border-radius:5px;font-family:inherit;font-size:12px;cursor:pointer;width:calc(100% - 20px)}
  .chip{display:inline-block;font-size:9px;padding:0 5px;border-radius:3px;margin-left:4px;
    background:#10260f;border:1px solid #2f6f2f;color:#bfffbf}
  .chip.geo{background:#2a0c0c;border-color:#7a2f2f;color:#ffb3b3}
  /* ---- main / player ---- */
  .main{flex:1;display:flex;flex-direction:column;min-width:0;background:#020402}
  .stage{flex:1;display:flex;align-items:center;justify-content:center;background:#000;position:relative}
  video{width:100%;height:100%;background:#000}
  .nostream{position:absolute;text-align:center;color:var(--dim);font-size:15px;padding:20px;pointer-events:none}
  .unmute{position:absolute;bottom:64px;left:50%;transform:translateX(-50%);z-index:30;display:none;
    background:var(--grn2);color:#04140a;font-family:inherit;font-weight:bold;font-size:13px;letter-spacing:1px;
    padding:10px 18px;border-radius:22px;border:none;cursor:pointer;box-shadow:0 3px 12px rgba(0,0,0,.5)}
  .now{padding:10px 16px;border-top:1px solid var(--line);display:flex;align-items:center;gap:12px;background:#040704}
  .now img{width:46px;height:34px;object-fit:contain;background:#0c1a0c;border:1px solid #122312;border-radius:4px;flex:none}
  .now .x{flex:1;min-width:0}
  .now .nt{font-size:16px;color:#dfffdf;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
  .now .ns{font-size:12px;color:#9fdf9f}
  .now .st{font-size:12px;font-weight:bold;white-space:nowrap}
  .st.live{color:var(--grn)} .st.load{color:#ffe9a3} .st.err{color:#ff8a8a} .st.idle{color:var(--dim)}
  .vlc{background:var(--grn2);color:#04140a;border:none;border-radius:3px;font-family:inherit;font-size:11px;
    font-weight:bold;padding:7px 11px;cursor:pointer;flex:none}
  /* mobile-only controls (hidden on desktop) */
  .hamb,.drawer-x{display:none}
  .hamb{background:var(--grn2);color:#04140a;border:none;border-radius:4px;font-family:inherit;font-weight:bold;
    font-size:13px;letter-spacing:1px;padding:9px 13px;cursor:pointer;flex:none;
    -webkit-tap-highlight-color:transparent;touch-action:manipulation}
  .drawer-x{width:42px;height:42px;flex:none;background:#0c1a0c;color:var(--grn);border:1px solid var(--line);
    border-radius:4px;font-size:24px;line-height:1;cursor:pointer;align-items:center;justify-content:center;
    -webkit-tap-highlight-color:transparent;touch-action:manipulation}
  .bd{display:none}
  /* ---- phones / narrow ---- */
  @media(max-width:820px){
    .app{flex-direction:column;height:100dvh}
    .side{position:fixed;top:0;left:0;bottom:0;height:100dvh;width:min(87vw,360px);z-index:9999;
      transform:translateX(-100%);transition:transform .3s cubic-bezier(.2,.7,.3,1);box-shadow:6px 0 24px rgba(0,0,0,.6)}
    .side.open{transform:translateX(0)}
    .bd{display:block;position:fixed;inset:0;background:rgba(0,0,0,.55);z-index:9998;opacity:0;
      pointer-events:none;transition:opacity .25s}
    .bd.open{opacity:1;pointer-events:auto}
    .main{flex:1;min-height:0;height:auto}
    .stage{flex:1;min-height:0}
    .hamb{display:block}
    .drawer-x{display:flex}
    .brand{display:flex;align-items:center;justify-content:space-between;gap:10px}
    .brand .bt{flex:1;min-width:0}
    .filters input[type=text],.filters select{font-size:16px}
    .ch{padding:11px 12px;min-height:56px}
    .ch img{width:40px;height:30px}
    .ch .t{font-size:15px}.ch .s{font-size:12px}
    .ch .cp{padding:7px 10px;font-size:11px}
    .now{flex-wrap:wrap;gap:9px}.now .nt{font-size:15px}.vlc{padding:9px 12px}
    body.drawer-open{overflow:hidden}
  }
</style>
</head>
<body>
<div class="app">
  <div class="bd" id="bd"></div>
  <div class="side">
    <div class="brand"><div class="bt"><h1>LOCAL&nbsp;IPTV</h1><p>__TOTAL__ public live channels &middot; click to watch</p></div><button class="drawer-x" id="drawerX" aria-label="Close channel list">&times;</button></div>
    <div class="filters">
      <input id="q" type="text" placeholder="search name / category / country...">
      <div class="frow">
        <select id="cat"><option value="">All categories</option>__CAT_OPTS__</select>
        <select id="ctry"><option value="">All countries</option>__CTRY_OPTS__</select>
      </div>
      <div class="toggles">
        <label><input id="hideGeo" type="checkbox" checked> hide geo-blocked</label>
        <label><input id="only247" type="checkbox"> 24/7 only</label>
      </div>
    </div>
    <div id="count"></div>
    <div class="list" id="list"></div>
  </div>
  <div class="main">
    <div class="stage">
      <video id="v" controls playsinline></video>
      <div class="nostream" id="nostream">finding a channel...</div>
      <button class="unmute" id="unmute">SOUND OFF - CLICK FOR SOUND</button>
    </div>
    <div class="now">
      <button class="hamb" id="hamb" aria-label="Open channel list">CHANNELS</button>
      <img id="nlogo" style="visibility:hidden">
      <div class="x"><div class="nt" id="ntitle">no channel</div><div class="ns" id="nsub"></div></div>
      <div class="st idle" id="nstat">IDLE</div>
      <button class="vlc" id="vlc" style="display:none">COPY FOR VLC</button>
    </div>
  </div>
</div>

<script src="hls.min.js"></script>
<script>
const CC=__CC_JSON__, DATA=__DATA__;
DATA.forEach((ch,i)=>ch._i=i);
let filtered=DATA, cur=null, hls=null, renderToken=0;
const v=document.getElementById('v'), list=document.getElementById('list'),
  countEl=document.getElementById('count'), nostream=document.getElementById('nostream'),
  nlogo=document.getElementById('nlogo'), ntitle=document.getElementById('ntitle'),
  nsub=document.getElementById('nsub'), nstat=document.getElementById('nstat'), vlcBtn=document.getElementById('vlc'),
  unmute=document.getElementById('unmute');
const q=document.getElementById('q'), catSel=document.getElementById('cat'), ctrySel=document.getElementById('ctry'),
  hideGeo=document.getElementById('hideGeo'), only247=document.getElementById('only247');

function esc(s){return (s||'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));}
function isGeo(ch){return ch.f.some(f=>/geo/i.test(f));}
function is247(ch){return !ch.f.some(f=>/not 24/i.test(f));}
function ccName(c){return c?(CC[c]||c.toUpperCase()):'';}

function chHTML(ch){
  const logo=ch.l?`<img loading="lazy" src="${esc(ch.l)}" onerror="this.style.visibility='hidden'">`:`<img style="visibility:hidden">`;
  const sub=[ccName(ch.c),ch.r,ch.g[0]].filter(Boolean).join(' / ');
  const geo=isGeo(ch)?`<span class="chip geo">GEO</span>`:'';
  return `<div class="ch" data-i="${ch._i}"><div></div>${logo}
    <div class="nm"><div class="t">${esc(ch.n)}${geo}</div><div class="s">${esc(sub)}</div></div>
    <button class="cp" data-u="${esc(ch.u)}" title="copy stream URL">COPY</button></div>`;
}

// render ALL filtered channels (no load-more button), in rAF chunks so a 15k list never freezes
function render(){
  const tok=++renderToken;
  list.scrollTop=0; list.innerHTML='';
  countEl.textContent=`${filtered.length.toLocaleString()} channel`+(filtered.length===1?'':'s');
  let i=0;
  (function chunk(){
    if(tok!==renderToken) return;            // a newer filter started; abandon this render
    let h='', end=Math.min(i+400,filtered.length);
    for(;i<end;i++) h+=chHTML(filtered[i]);
    const frag=document.createElement('div'); frag.innerHTML=h;
    while(frag.firstChild) list.appendChild(frag.firstChild);
    if(i<filtered.length) requestAnimationFrame(chunk);
  })();
}

function apply(){
  const term=q.value.trim().toLowerCase(),c=catSel.value,cy=ctrySel.value,hg=hideGeo.checked,o247=only247.checked;
  filtered=DATA.filter(ch=>{
    if(c&&!ch.g.includes(c))return false;
    if(cy&&ch.c!==cy)return false;
    if(hg&&isGeo(ch))return false;
    if(o247&&!is247(ch))return false;
    if(term){const hay=(ch.n+' '+ch.g.join(' ')+' '+ccName(ch.c)+' '+(ch.i||'')).toLowerCase(); if(!hay.includes(term))return false;}
    return true;
  });
  render();
}

function stat(cls,txt){nstat.className='st '+cls;nstat.textContent=txt;}

let autoTries=0;                       // bounded auto-skip past dead channels on landing
function play(ch, auto){
  cur=ch;
  closeDrawer();
  document.querySelectorAll('.ch.on').forEach(e=>e.classList.remove('on'));
  const row=list.querySelector(`.ch[data-i="${ch._i}"]`); if(row){row.classList.add('on');row.scrollIntoView({block:'nearest'});}
  nostream.style.display='none';
  ntitle.textContent=ch.n;
  nsub.textContent=[ccName(ch.c),ch.r,ch.g.join(', ')].filter(Boolean).join(' / ');
  if(ch.l){nlogo.src=ch.l;nlogo.style.visibility='visible';nlogo.onerror=()=>nlogo.style.visibility='hidden';}
  else nlogo.style.visibility='hidden';
  vlcBtn.style.display='block'; vlcBtn.dataset.u=ch.u;
  stat('load','TUNING IN...');
  if(auto){ v.muted=true; }                                  // autoplay only works muted
  else { v.muted=false; unmute.style.display='none'; }       // a click/keypress is a gesture -> sound on
  let src='/proxy?u='+encodeURIComponent(ch.u);              // relay via the proxy (CORS + headers)
  if(ch.ua) src+='&ua='+encodeURIComponent(ch.ua);
  if(ch.rf) src+='&ref='+encodeURIComponent(ch.rf);
  function dead(why){                                        // on fatal error: hop if auto-starting, else report
    if(auto&&autoTries<30){autoTries++;const i=filtered.indexOf(ch);if(i>=0&&i+1<filtered.length){play(filtered[i+1],true);return;}}
    stat('err',why);
  }
  if(hls){hls.destroy();hls=null;}
  if(window.Hls&&Hls.isSupported()){
    hls=new Hls({maxBufferLength:30,manifestLoadingTimeOut:10000,levelLoadingTimeOut:10000});
    hls.loadSource(src); hls.attachMedia(v);
    hls.on(Hls.Events.MANIFEST_PARSED,()=>{v.play().catch(()=>{}); stat('live','LIVE'); autoTries=0; if(v.muted)unmute.style.display='block';});
    hls.on(Hls.Events.ERROR,(e,d)=>{
      if(!d.fatal)return;
      let why='stream offline or blocked';
      if(d.type==='networkError'){
        if(/manifestLoad|levelLoad/i.test(d.details||'')) why='geo-blocked or offline - try COPY FOR VLC';
        else why='network error - try COPY FOR VLC';
      } else if(d.type==='mediaError'){ why='codec not playable in browser - try COPY FOR VLC'; }
      dead(why);
    });
  } else if(v.canPlayType('application/vnd.apple.mpegurl')){
    v.src=src; v.play().then(()=>{stat('live','LIVE'); if(v.muted)unmute.style.display='block';}).catch(()=>dead('blocked - try COPY FOR VLC'));
  } else { stat('err','no HLS support in this browser'); }
}

function copyURL(u,btn){
  const ok=()=>{const o=btn.textContent;btn.textContent='COPIED';setTimeout(()=>btn.textContent=o,900);};
  if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(u).then(ok).catch(()=>fallbackCopy(u,ok));}
  else fallbackCopy(u,ok);
}
function fallbackCopy(u,ok){
  const t=document.createElement('textarea');t.value=u;t.setAttribute('readonly','');
  t.style.position='fixed';t.style.top='-1000px';t.style.opacity='0';
  document.body.appendChild(t);t.focus();t.select();
  try{document.execCommand('copy');ok();}catch(e){}
  document.body.removeChild(t);
}

list.addEventListener('click',e=>{
  const cp=e.target.closest('.cp'); if(cp){e.stopPropagation();copyURL(cp.dataset.u,cp);return;}
  const row=e.target.closest('.ch'); if(row){play(DATA[+row.dataset.i]);}
});
vlcBtn.addEventListener('click',()=>copyURL(vlcBtn.dataset.u,vlcBtn));
let t;[q].forEach(el=>el.addEventListener('input',()=>{clearTimeout(t);t=setTimeout(apply,140);}));
[catSel,ctrySel,hideGeo,only247].forEach(el=>el.addEventListener('change',apply));
// channel up/down with arrow keys when not typing
document.addEventListener('keydown',e=>{
  if(/INPUT|SELECT|TEXTAREA/.test(document.activeElement.tagName))return;
  if(!cur)return;
  const i=filtered.indexOf(cur); if(i<0)return;
  if(e.key==='ArrowDown'&&i+1<filtered.length){e.preventDefault();play(filtered[i+1]);}
  if(e.key==='ArrowUp'&&i>0){e.preventDefault();play(filtered[i-1]);}
});
// ---- mobile drawer ----
const bd=document.getElementById('bd'),hamb=document.getElementById('hamb'),
  drawerX=document.getElementById('drawerX'),side=document.querySelector('.side');
function openDrawer(){side.classList.add('open');bd.classList.add('open');document.body.classList.add('drawer-open');}
function closeDrawer(){side.classList.remove('open');bd.classList.remove('open');document.body.classList.remove('drawer-open');}
hamb.addEventListener('click',openDrawer);
bd.addEventListener('click',closeDrawer);
drawerX.addEventListener('click',closeDrawer);
document.addEventListener('keydown',e=>{if(e.key==='Escape')closeDrawer();});
// unmute affordance (autoplay starts muted per browser policy)
unmute.addEventListener('click',()=>{v.muted=false;v.play().catch(()=>{});unmute.style.display='none';});
v.addEventListener('volumechange',()=>{if(!v.muted)unmute.style.display='none';});
// auto-tune like live TV: play the first channel on landing (muted), auto-skipping dead ones
function autoStart(){if(filtered.length)play(filtered[0],true);}
apply();
autoStart();
</script>
</body>
</html>"""


if __name__ == "__main__":
    main()
