"""Render the README hero and the AV jack diagram.

    python tools/build_media.py            # hero.webp (animated loop), hero.png, av-jack.png
    python tools/build_media.py --still    # hero: one frame only, for a quick look
    python tools/build_media.py --jack     # only the AV jack diagram

tools/hero.html sets the three real screens up in 3D (CSS transforms). This
script steps it through one seamless loop in headless Chrome and writes an
animated WebP. Run tools/shoot.py first so the screenshots exist.

tools/av-jack.html is a drawing of the Raspberry Pi's 4-pole AV plug: which
contact carries what, and which RCA plug the picture comes out of on our cable.

Needs: Python 3.11+, `pip install playwright pillow`, Google Chrome installed.
"""
import argparse
import io
import pathlib

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
FRAMES = 48          # one loop
FRAME_MS = 80        # 48 x 80 ms = 3.84 s


def hero(browser, still):
    for need in ("local-iptv.png", "station-guide.png", "crt-screen.png"):
        if not (ASSETS / need).exists():
            raise SystemExit(f"missing assets/{need}: run tools/shoot.py first")
    page = browser.new_page(viewport={"width": 1200, "height": 600}, device_scale_factor=1)
    page.goto((ROOT / "tools" / "hero.html").as_uri())
    page.wait_for_function("window.ready === true")
    frames = []
    for i in range(1 if still else FRAMES):
        page.evaluate("t => window.setT(t)", i / FRAMES)
        frames.append(Image.open(io.BytesIO(page.screenshot())).convert("RGB"))
    page.close()
    frames[0].save(ASSETS / "hero.png", optimize=True)
    if not still:
        frames[0].save(ASSETS / "hero.webp", save_all=True, append_images=frames[1:],
                       duration=FRAME_MS, loop=0, quality=80, method=6)
    print("hero frames:", len(frames))


def jack(browser):
    page = browser.new_page(viewport={"width": 1200, "height": 470}, device_scale_factor=2)
    page.goto((ROOT / "tools" / "av-jack.html").as_uri())
    page.wait_for_function("window.ready === true")
    Image.open(io.BytesIO(page.screenshot())).convert("RGB").save(ASSETS / "av-jack.png", optimize=True)
    page.close()
    print("av-jack.png written")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--still", action="store_true", help="hero: one frame only")
    ap.add_argument("--jack", action="store_true", help="only the AV jack diagram")
    a = ap.parse_args()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome", headless=True)
        if not a.jack:
            hero(browser, a.still)
        if a.jack or not a.still:
            jack(browser)
        browser.close()


if __name__ == "__main__":
    main()
