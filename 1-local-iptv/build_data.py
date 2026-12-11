# -*- coding: utf-8 -*-
"""
build_data.py  -  Build the COMPLETE iptv-org channel set into channels.json.

iptv-org's curated index.m3u has ~12,033 channels (one stream per channel, with nice
[Geo-blocked]/[Not 24/7] tags). Their FULL stream database (api/streams.json) has ~15,360
streams. This merges them:
  base   = index.m3u           (keeps the tags + tvg metadata)
  + extra = streams.json entries whose URL is not already in the base, with name/country/
            category/logo joined from api/channels.json + api/logos.json (NSFW skipped)

Result: every playable stream iptv-org publishes, ~15,360 channels.

Inputs (download first, see update.sh / update.ps1):
  index.m3u  streams.json  channels_api.json  logos.json
Outputs:
  channels.json  CHANNELS.md

Note: iptv-org's api/channels.json lists ~39,664 channel NAMES, but ~24,000 have no stream
(not watchable), which is why the playable total is ~15,360, not 80,000.

Run: python build_data.py
"""
import json, os, collections
from build_guide import parse, CC, stats, write_md

HERE = os.path.dirname(os.path.abspath(__file__))

def cap(s):
    return (s[:1].upper() + s[1:]) if s else s

def load(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return json.load(f)

def main():
    base = parse(os.path.join(HERE, "index.m3u"))          # 12,033 w/ tags
    seen = set(ch["u"] for ch in base)
    print(f"base (index.m3u): {len(base):,}")

    streams  = load("streams.json")
    channels = {c["id"]: c for c in load("channels_api.json")}
    logos = {}
    for lg in load("logos.json"):
        cid = lg.get("channel")
        if cid and lg.get("url") and cid not in logos:
            logos[cid] = lg["url"]

    # per-stream headers some CDNs (Akamai etc.) require; iptv-org ships these in streams.json
    hdr = {}
    for st in streams:
        u = st.get("url")
        if u and u not in hdr:
            hdr[u] = (st.get("user_agent") or "", st.get("referrer") or "")
    # attach to the curated base entries (index.m3u) where the url is known to streams.json
    for ch in base:
        ua, rf = hdr.get(ch["u"], ("", ""))
        if ua: ch["ua"] = ua
        if rf: ch["rf"] = rf

    added = skipped_nsfw = 0
    for st in streams:
        u = st.get("url")
        if not u or u in seen:
            continue
        cid = st.get("channel") or ""
        ch = channels.get(cid)
        if ch and ch.get("is_nsfw"):
            skipped_nsfw += 1
            continue
        name = (ch["name"] if ch else None) or st.get("title") or "(unnamed)"
        cats = [cap(x) for x in (ch.get("categories") if ch else [])] or ["Undefined"]
        cc   = (ch.get("country") or "").lower() if ch else ""
        rec = {
            "n": name, "g": cats, "c": cc,
            "r": st.get("quality") or "", "f": [],
            "l": logos.get(cid, ""), "u": u, "i": cid,
        }
        if st.get("user_agent"): rec["ua"] = st["user_agent"]
        if st.get("referrer"):   rec["rf"] = st["referrer"]
        base.append(rec)
        seen.add(u); added += 1

    with open(os.path.join(HERE, "channels.json"), "w", encoding="utf-8") as f:
        json.dump(base, f, ensure_ascii=False, separators=(",", ":"))
    cat, cnt, geo, n247 = stats(base)
    write_md(base, cat, cnt, geo, n247)
    print(f"added from streams.json: {added:,}  (nsfw skipped: {skipped_nsfw:,})")
    print(f"TOTAL channels.json    : {len(base):,}")
    print("wrote channels.json + CHANNELS.md")

if __name__ == "__main__":
    main()
