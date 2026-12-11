# -*- coding: utf-8 -*-
"""
build_guide.py  -  Parse the iptv-org master playlist into a CRT-green channel guide.

Reads  : index.m3u   (the raw iptv-org/iptv master playlist)
Writes : channels.json  (compact structured data)
         index.html     (searchable/filterable CRT guide, JSON embedded inline)
         CHANNELS.md     (stats summary: totals, top categories, top countries)

Run    : python build_guide.py
No third-party deps -- pure stdlib, safe on any Python 3.
"""
import json, re, html, collections, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC  = os.path.join(HERE, "index.m3u")

# --- ISO 3166-1 alpha-2 -> country name (used to turn tvg-id ".xx" into a label) ---
CC = {
 "ad":"Andorra","ae":"UAE","af":"Afghanistan","ag":"Antigua","al":"Albania","am":"Armenia",
 "ao":"Angola","ar":"Argentina","at":"Austria","au":"Australia","aw":"Aruba","az":"Azerbaijan",
 "ba":"Bosnia","bb":"Barbados","bd":"Bangladesh","be":"Belgium","bf":"Burkina Faso","bg":"Bulgaria",
 "bh":"Bahrain","bi":"Burundi","bj":"Benin","bm":"Bermuda","bn":"Brunei","bo":"Bolivia","br":"Brazil",
 "bs":"Bahamas","bt":"Bhutan","bw":"Botswana","by":"Belarus","bz":"Belize","ca":"Canada","cd":"DR Congo",
 "cf":"C.African Rep.","cg":"Congo","ch":"Switzerland","ci":"Ivory Coast","cl":"Chile","cm":"Cameroon",
 "cn":"China","co":"Colombia","cr":"Costa Rica","cu":"Cuba","cv":"Cape Verde","cw":"Curacao","cy":"Cyprus",
 "cz":"Czechia","de":"Germany","dj":"Djibouti","dk":"Denmark","dm":"Dominica","do":"Dominican Rep.",
 "dz":"Algeria","ec":"Ecuador","ee":"Estonia","eg":"Egypt","er":"Eritrea","es":"Spain","et":"Ethiopia",
 "fi":"Finland","fj":"Fiji","fo":"Faroe Is.","fr":"France","ga":"Gabon","gb":"UK","ge":"Georgia",
 "gh":"Ghana","gi":"Gibraltar","gl":"Greenland","gm":"Gambia","gn":"Guinea","gp":"Guadeloupe",
 "gq":"Eq. Guinea","gr":"Greece","gt":"Guatemala","gu":"Guam","gw":"Guinea-Bissau","gy":"Guyana",
 "hk":"Hong Kong","hn":"Honduras","hr":"Croatia","ht":"Haiti","hu":"Hungary","id":"Indonesia",
 "ie":"Ireland","il":"Israel","im":"Isle of Man","in":"India","iq":"Iraq","ir":"Iran","is":"Iceland",
 "it":"Italy","jm":"Jamaica","jo":"Jordan","jp":"Japan","ke":"Kenya","kg":"Kyrgyzstan","kh":"Cambodia",
 "ki":"Kiribati","km":"Comoros","kn":"St Kitts","kp":"North Korea","kr":"South Korea","kw":"Kuwait",
 "ky":"Cayman Is.","kz":"Kazakhstan","la":"Laos","lb":"Lebanon","lc":"St Lucia","li":"Liechtenstein",
 "lk":"Sri Lanka","lr":"Liberia","ls":"Lesotho","lt":"Lithuania","lu":"Luxembourg","lv":"Latvia",
 "ly":"Libya","ma":"Morocco","mc":"Monaco","md":"Moldova","me":"Montenegro","mg":"Madagascar",
 "mk":"N.Macedonia","ml":"Mali","mm":"Myanmar","mn":"Mongolia","mo":"Macau","mq":"Martinique",
 "mr":"Mauritania","mt":"Malta","mu":"Mauritius","mv":"Maldives","mw":"Malawi","mx":"Mexico",
 "my":"Malaysia","mz":"Mozambique","na":"Namibia","nc":"New Caledonia","ne":"Niger","ng":"Nigeria",
 "ni":"Nicaragua","nl":"Netherlands","no":"Norway","np":"Nepal","nz":"New Zealand","om":"Oman",
 "pa":"Panama","pe":"Peru","pf":"Fr.Polynesia","pg":"Papua N.G.","ph":"Philippines","pk":"Pakistan",
 "pl":"Poland","pr":"Puerto Rico","ps":"Palestine","pt":"Portugal","py":"Paraguay","qa":"Qatar",
 "re":"Reunion","ro":"Romania","rs":"Serbia","ru":"Russia","rw":"Rwanda","sa":"Saudi Arabia",
 "sb":"Solomon Is.","sc":"Seychelles","sd":"Sudan","se":"Sweden","sg":"Singapore","si":"Slovenia",
 "sk":"Slovakia","sl":"Sierra Leone","sm":"San Marino","sn":"Senegal","so":"Somalia","sr":"Suriname",
 "ss":"South Sudan","sv":"El Salvador","sx":"Sint Maarten","sy":"Syria","sz":"Eswatini","td":"Chad",
 "tg":"Togo","th":"Thailand","tj":"Tajikistan","tl":"Timor-Leste","tm":"Turkmenistan","tn":"Tunisia",
 "to":"Tonga","tr":"Turkey","tt":"Trinidad","tw":"Taiwan","tz":"Tanzania","ua":"Ukraine","ug":"Uganda",
 "uk":"UK","us":"USA","uy":"Uruguay","uz":"Uzbekistan","va":"Vatican","vc":"St Vincent","ve":"Venezuela",
 "vg":"Br.Virgin Is.","vi":"US Virgin Is.","vn":"Vietnam","vu":"Vanuatu","ws":"Samoa","ye":"Yemen",
 "za":"South Africa","zm":"Zambia","zw":"Zimbabwe","xk":"Kosovo",
}

RES_RE   = re.compile(r"\((\d+[pi])\)")
FLAG_RE  = re.compile(r"\[([^\]]+)\]")
TVGID_RE = re.compile(r'tvg-id="([^"]*)"')
LOGO_RE  = re.compile(r'tvg-logo="([^"]*)"')
GROUP_RE = re.compile(r'group-title="([^"]*)"')
NAME_RE  = re.compile(r'#EXTINF:[^,]*,(.*)$')


def parse(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        lines = [ln.rstrip("\n") for ln in f]
    chans, ext = [], None
    for ln in lines:
        if ln.startswith("#EXTINF"):
            ext = ln
        elif ext and ln and not ln.startswith("#"):
            url = ln.strip()
            tvgid = (TVGID_RE.search(ext) or [None, ""])[1]
            logo  = (LOGO_RE.search(ext)  or [None, ""])[1]
            group = (GROUP_RE.search(ext) or [None, ""])[1]
            nm    = (NAME_RE.search(ext)  or [None, ""])[1].strip()

            res = RES_RE.search(nm)
            res = res.group(1) if res else ""
            flags = FLAG_RE.findall(nm)            # e.g. Geo-blocked, Not 24/7
            clean = RES_RE.sub("", nm)
            clean = FLAG_RE.sub("", clean).strip(" - ")

            cats = [g.strip() for g in group.split(";") if g.strip()] or ["Undefined"]

            cc = ""
            if tvgid:
                m = re.search(r"\.([a-zA-Z]{2})(?:@|$)", tvgid)
                if m:
                    cc = m.group(1).lower()

            chans.append({
                "n": clean or nm or "(unnamed)",
                "g": cats,
                "c": cc,
                "r": res,
                "f": flags,
                "l": logo,
                "u": url,
                "i": tvgid,
            })
            ext = None
    return chans


def stats(chans):
    cat = collections.Counter(c for ch in chans for c in ch["g"])
    cnt = collections.Counter(ch["c"] for ch in chans if ch["c"])
    geo = sum(1 for ch in chans if any("geo" in f.lower() for f in ch["f"]))
    n247 = sum(1 for ch in chans if any("not 24" in f.lower() for f in ch["f"]))
    return cat, cnt, geo, n247


def write_md(chans, cat, cnt, geo, n247):
    L = []
    L.append("# Local IPTV - Channel Guide (iptv-org master playlist)\n")
    L.append(f"Source: `https://iptv-org.github.io/iptv/index.m3u`  ->  `index.m3u`  ->  `index.html`\n")
    L.append(f"- **Total channels:** {len(chans):,}")
    L.append(f"- **Distinct categories:** {len(cat)}")
    L.append(f"- **Distinct countries:** {len(cnt)}")
    L.append(f"- **Tagged [Geo-blocked]:** {geo:,}  (likely won't play from a US IP)")
    L.append(f"- **Tagged [Not 24/7]:** {n247:,}  (intermittent)")
    L.append("\n## Channels by category (top 40)\n")
    L.append("| # | Category | Channels |")
    L.append("|--:|----------|---------:|")
    for i,(k,v) in enumerate(cat.most_common(40),1):
        L.append(f"| {i} | {k} | {v:,} |")
    L.append("\n## Channels by country (top 40)\n")
    L.append("| # | Country | Code | Channels |")
    L.append("|--:|---------|:----:|---------:|")
    for i,(k,v) in enumerate(cnt.most_common(40),1):
        L.append(f"| {i} | {CC.get(k,k.upper())} | {k.upper()} | {v:,} |")
    L.append("\n> Open `index.html` in any browser to search/filter all "
             f"{len(chans):,} channels. Each row has a COPY button for the stream URL "
             "(paste into VLC, or feed the whole `index.m3u` to an IPTV app / Threadfin).")
    with open(os.path.join(HERE,"CHANNELS.md"),"w",encoding="utf-8") as f:
        f.write("\n".join(L)+"\n")


def write_html(chans, cat, cnt, geo, n247):
    cats_sorted = [k for k,_ in cat.most_common()]
    ctry_sorted = sorted({ch["c"] for ch in chans if ch["c"]},
                         key=lambda c: (-cnt[c], c))
    cc_json = json.dumps(CC)
    data = json.dumps(chans, ensure_ascii=False, separators=(",",":"))
    data = data.replace("<", "\\u003c")  # keep </script> from closing the tag
    cat_opts = "".join(f'<option value="{html.escape(c)}">{html.escape(c)} '
                       f'({cat[c]:,})</option>' for c in cats_sorted)
    ctry_opts = "".join(
        f'<option value="{c}">{html.escape(CC.get(c,c.upper()))} ({cnt[c]:,})</option>'
        for c in ctry_sorted)

    tpl = HTML_TEMPLATE
    tpl = tpl.replace("__TOTAL__", f"{len(chans):,}")
    tpl = tpl.replace("__NCAT__",  f"{len(cat)}")
    tpl = tpl.replace("__NCTRY__", f"{len(cnt)}")
    tpl = tpl.replace("__GEO__",   f"{geo:,}")
    tpl = tpl.replace("__N247__",  f"{n247:,}")
    tpl = tpl.replace("__CAT_OPTS__", cat_opts)
    tpl = tpl.replace("__CTRY_OPTS__", ctry_opts)
    tpl = tpl.replace("__CC_JSON__", cc_json)
    tpl = tpl.replace("__DATA__", data)
    with open(os.path.join(HERE,"index.html"),"w",encoding="utf-8") as f:
        f.write(tpl)


HTML_TEMPLATE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>LOCAL // IPTV - Channel Guide</title>
<style>
  :root{--grn:#7CFC00;--grn2:#4caf50;--dim:#3a7a3a;--bg:#050805;--panel:#0a140a;--line:#1e3d1e}
  *{box-sizing:border-box}
  html,body{margin:0;background:var(--bg);color:var(--grn);
    font-family:Consolas,'Courier New',monospace;line-height:1.4}
  body::before{content:"";position:fixed;inset:0;pointer-events:none;z-index:99;
    background:repeating-linear-gradient(to bottom,rgba(0,0,0,0) 0,rgba(0,0,0,0) 2px,rgba(0,0,0,.16) 3px)}
  header{text-align:center;border-bottom:1px solid var(--line);padding:18px 14px 14px}
  h1{font-size:24px;letter-spacing:5px;margin:4px 0;text-shadow:0 0 10px rgba(124,252,0,.5)}
  header p{color:#9fdf9f;margin:3px 0;font-size:13px;letter-spacing:1px}
  .stats{display:flex;gap:18px;flex-wrap:wrap;justify-content:center;margin-top:10px;
    font-size:12px;color:#9fdf9f}
  .stats b{color:var(--grn)}
  .bar{position:sticky;top:0;z-index:50;background:#040704;border-bottom:1px solid var(--line);
    padding:10px 14px;display:flex;gap:10px;flex-wrap:wrap;align-items:center}
  .bar input[type=text],.bar select{background:#0c1a0c;color:var(--grn);border:1px solid var(--line);
    border-radius:4px;padding:7px 9px;font-family:inherit;font-size:13px}
  .bar input[type=text]{flex:1;min-width:200px}
  .bar label{font-size:12px;color:#9fdf9f;display:flex;align-items:center;gap:6px;cursor:pointer}
  #count{font-size:12px;color:#9fdf9f;margin-left:auto;white-space:nowrap}
  .wrap{padding:6px 10px 60px}
  .row{display:flex;align-items:center;gap:10px;padding:6px 8px;border-bottom:1px solid #0f1f0f}
  .row:hover{background:#0a160a}
  .logo{width:34px;height:26px;object-fit:contain;flex:none;background:#0c1a0c;border:1px solid #122312;border-radius:3px}
  .nm{flex:1;min-width:0}
  .nm .t{color:#dfffdf;font-size:14px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
  .nm .s{font-size:11px;color:#6fae6f;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
  .chip{display:inline-block;font-size:10px;padding:1px 6px;border-radius:3px;margin-right:4px;
    background:#0c1a0c;border:1px solid var(--line);color:#bfe8bf}
  .chip.cc{background:#10260f;border-color:#2f6f2f;color:#bfffbf}
  .chip.res{background:#0c1a0c;color:#9fdf9f}
  .chip.geo{background:#2a0c0c;border-color:#7a2f2f;color:#ffb3b3}
  .chip.n247{background:#2a230c;border-color:#7a6f2f;color:#ffe9a3}
  .meta{flex:none;text-align:right;min-width:150px}
  .act{flex:none;display:flex;gap:6px}
  .btn{background:var(--grn2);color:#04140a;border:none;border-radius:3px;padding:5px 9px;
    font-family:inherit;font-size:11px;font-weight:bold;cursor:pointer;text-decoration:none}
  .btn.alt{background:#0c1a0c;color:var(--grn);border:1px solid var(--line)}
  .btn:active{transform:translateY(1px)}
  .more{display:block;margin:18px auto;background:#0c1a0c;color:var(--grn);border:1px solid var(--line);
    padding:9px 22px;border-radius:5px;font-family:inherit;font-size:13px;cursor:pointer}
  .empty{text-align:center;color:var(--dim);padding:40px;font-size:14px}
  footer{text-align:center;color:var(--dim);font-size:12px;padding:18px;border-top:1px solid var(--line)}
  @media(max-width:760px){.meta{display:none}.nm .s{display:none}}
</style>
</head>
<body>
<header>
  <h1>LOCAL&nbsp;//&nbsp;IPTV</h1>
  <p>the public iptv-org master playlist, fully searchable</p>
  <div class="stats">
    <span><b>__TOTAL__</b> channels</span>
    <span><b>__NCAT__</b> categories</span>
    <span><b>__NCTRY__</b> countries</span>
    <span><b>__GEO__</b> geo-blocked</span>
    <span><b>__N247__</b> not 24/7</span>
  </div>
</header>

<div class="bar">
  <input id="q" type="text" placeholder="search channel name, category, country, tvg-id...">
  <select id="cat"><option value="">All categories</option>__CAT_OPTS__</select>
  <select id="ctry"><option value="">All countries</option>__CTRY_OPTS__</select>
  <label><input id="hideGeo" type="checkbox"> hide geo-blocked</label>
  <label><input id="only247" type="checkbox"> 24/7 only</label>
  <span id="count"></span>
</div>

<div class="wrap"><div id="list"></div>
  <button id="more" class="more" style="display:none">load more</button>
  <div id="empty" class="empty" style="display:none">no channels match those filters</div>
</div>

<footer>LOCAL // IPTV &middot; data: iptv-org (public domain list of public streams) &middot;
  COPY a URL into VLC, or load <code>index.m3u</code> into Kodi or a smart-TV IPTV app</footer>

<script>
const CC = __CC_JSON__;
const DATA = __DATA__;
const PAGE = 300;
let filtered = DATA, shown = 0;
const list=document.getElementById('list'), moreBtn=document.getElementById('more'),
      emptyEl=document.getElementById('empty'), countEl=document.getElementById('count');
const q=document.getElementById('q'), catSel=document.getElementById('cat'),
      ctrySel=document.getElementById('ctry'), hideGeo=document.getElementById('hideGeo'),
      only247=document.getElementById('only247');

function esc(s){return (s||'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));}
function isGeo(ch){return ch.f.some(f=>/geo/i.test(f));}
function is247(ch){return !ch.f.some(f=>/not 24/i.test(f));}

function rowHTML(ch){
  const cats = ch.g.map(g=>`<span class="chip">${esc(g)}</span>`).join('');
  const cc = ch.c?`<span class="chip cc">${esc(CC[ch.c]||ch.c.toUpperCase())}</span>`:'';
  const res = ch.r?`<span class="chip res">${esc(ch.r)}</span>`:'';
  const geo = isGeo(ch)?`<span class="chip geo">GEO</span>`:'';
  const n247 = !is247(ch)?`<span class="chip n247">NOT 24/7</span>`:'';
  const logo = ch.l?`<img class="logo" loading="lazy" src="${esc(ch.l)}" onerror="this.style.visibility='hidden'">`
                   :`<span class="logo"></span>`;
  return `<div class="row">${logo}
    <div class="nm"><div class="t">${esc(ch.n)}</div><div class="s">${esc(ch.i||'')}</div></div>
    <div class="meta">${cc}${res}${geo}${n247}</div>
    <div class="nm" style="flex:.9">${cats}</div>
    <div class="act">
      <button class="btn" data-u="${esc(ch.u)}">COPY</button>
      <a class="btn alt" href="${esc(ch.u)}" target="_blank" rel="noopener">PLAY</a>
    </div></div>`;
}

function render(reset){
  if(reset){list.innerHTML='';shown=0;}
  const slice = filtered.slice(shown, shown+PAGE);
  const frag = document.createElement('div');
  frag.innerHTML = slice.map(rowHTML).join('');
  while(frag.firstChild) list.appendChild(frag.firstChild);
  shown += slice.length;
  moreBtn.style.display = shown<filtered.length ? 'block':'none';
  moreBtn.textContent = `load more  (${(filtered.length-shown).toLocaleString()} left)`;
  emptyEl.style.display = filtered.length? 'none':'block';
  countEl.textContent = `${filtered.length.toLocaleString()} match`+(filtered.length===1?'':'es');
}

function apply(){
  const term=q.value.trim().toLowerCase(), c=catSel.value, cy=ctrySel.value,
        hg=hideGeo.checked, o247=only247.checked;
  filtered = DATA.filter(ch=>{
    if(c && !ch.g.includes(c)) return false;
    if(cy && ch.c!==cy) return false;
    if(hg && isGeo(ch)) return false;
    if(o247 && !is247(ch)) return false;
    if(term){
      const hay=(ch.n+' '+ch.g.join(' ')+' '+(ch.i||'')+' '+(CC[ch.c]||ch.c)).toLowerCase();
      if(!hay.includes(term)) return false;
    }
    return true;
  });
  render(true);
}

list.addEventListener('click',e=>{
  const b=e.target.closest('button.btn'); if(!b||!b.dataset.u) return;
  navigator.clipboard.writeText(b.dataset.u).then(()=>{
    const o=b.textContent; b.textContent='COPIED'; setTimeout(()=>b.textContent=o,900);
  });
});
moreBtn.addEventListener('click',()=>render(false));
let t; [q].forEach(el=>el.addEventListener('input',()=>{clearTimeout(t);t=setTimeout(apply,140);}));
[catSel,ctrySel,hideGeo,only247].forEach(el=>el.addEventListener('change',apply));
render(true);
</script>
</body>
</html>"""


def main():
    if not os.path.exists(SRC):
        sys.exit("index.m3u not found - download it first:\n"
                 "  curl -sL -o index.m3u https://iptv-org.github.io/iptv/index.m3u")
    chans = parse(SRC)
    cat, cnt, geo, n247 = stats(chans)
    # NOTE: channels.json is owned by build_data.py (the full 15k merge). This script only
    # produces the flat guide (index.html -> renamed to guide.html by build_player.py).
    write_md(chans, cat, cnt, geo, n247)
    write_html(chans, cat, cnt, geo, n247)
    print(f"parsed {len(chans):,} channels")
    print(f"  categories : {len(cat)}")
    print(f"  countries  : {len(cnt)}")
    print(f"  geo-blocked: {geo:,}")
    print(f"  not 24/7   : {n247:,}")
    print("wrote CHANNELS.md + index.html (flat guide; channels.json is owned by build_data.py)")


if __name__ == "__main__":
    main()
