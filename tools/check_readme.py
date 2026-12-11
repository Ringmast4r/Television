"""Pre-push check for the README files.

    python tools/check_readme.py            # local paths, div balance, remote image URLs
    python tools/check_readme.py --offline  # skip the remote URLs

Checks every Markdown file in the repo:
  * every local picture and local link target exists
  * <div> tags are balanced
  * every remote picture (banner, typing line, badges) answers 200
"""
import pathlib
import re
import sys
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
OFFLINE = "--offline" in sys.argv
bad = 0
remote = set()

for md in sorted(ROOT.rglob("*.md")):
    if ".git" in md.parts:
        continue
    text = md.read_text(encoding="utf-8")
    rel = md.relative_to(ROOT)
    opened, closed = len(re.findall(r"<div\b", text)), len(re.findall(r"</div>", text))
    if opened != closed:
        print(f"FAIL {rel}: {opened} <div> vs {closed} </div>")
        bad += 1
    targets = re.findall(r'src="([^"]+)"', text)
    targets += re.findall(r"!\[[^\]]*\]\(([^)\s]+)\)", text)
    links = re.findall(r"(?<!\!)\[[^\]]*\]\(([^)\s]+)\)", text)
    for t in targets:
        if t.startswith("http"):
            remote.add(t)
    for t in targets + links:
        if t.startswith(("http", "#", "mailto:")):
            continue
        path = (md.parent / t.split("#")[0]).resolve()
        if not path.exists():
            print(f"FAIL {rel}: missing local target {t}")
            bad += 1
    print(f"ok   {rel}: {len(targets)} pictures, {len(links)} links, divs {opened}/{closed}")

if not OFFLINE:
    for url in sorted(remote):
        req = urllib.request.Request(url, headers={"User-Agent": "readme-check"})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                code, kind = r.status, r.headers.get("Content-Type", "")
        except Exception as e:  # noqa: BLE001
            code, kind = getattr(e, "code", 0), str(e)
        flag = "ok  " if code == 200 else "FAIL"
        if code != 200:
            bad += 1
        print(f"{flag} {code} {kind.split(';')[0]:<16} {url[:96]}")

print("RESULT:", "clean" if not bad else f"{bad} problem(s)")
sys.exit(1 if bad else 0)
