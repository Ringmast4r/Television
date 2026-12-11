"""Shoot the README pictures from the three running systems.

Nothing here is a mock-up: every picture is the real page or the real screen,
loaded from the machine that serves it. Hosts are passed on the command line,
so no address lives in this file.

    python tools/shoot.py --station http://ENGINE_HOST:8410/ --wheel 1016 --frames 36 \
                          --iptv    http://IPTV_HOST/ \
                          --crt     http://PI_HOST:4242/ \
                          --crt-ssh pi@PI_HOST

Needs: Python 3.11+, `pip install playwright pillow`, Google Chrome installed
(Playwright drives the installed Chrome, headless), and for --crt-ssh an SSH key
on the Pi plus ffmpeg there.

What it deliberately does not do:
  * It never asks the station for a channel. Channel requests are held in the
    browser, so no transcode starts and no film frame sits behind the guide.
  * It holds every request to the IPTV relay (/proxy), so no third-party
    broadcast is fetched or pictured.
  * It presses nothing on the CRT's web remote, and the frame it grabs from the
    Pi is whatever the tube is already showing. Tune the TV to the guide first.
  * It does not publish where the station lives: the small web address inside
    the station art is blanked in the tube picture.

Then run tools/build_media.py to make the hero picture.
"""
import argparse
import pathlib
import subprocess
import time

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
W, H = 1280, 720
# The station art in the guide header carries the station's web address in small print.
# This repo does not say where the station lives, so that one line is blanked.
SITE_LINE = (243, 178, 287, 186)      # in the 640x480 picture
PANEL_PIXEL = (265, 176)              # an empty spot on the same panel, for the fill colour


def release(held):
    for route in held:
        try:
            route.abort()
        except Exception:
            pass


def station(page, url, frames, wheel):
    """Ringmast4r TV on channel 1: the guide the page draws itself."""
    held = []
    page.route("**/iptv/channel/**", lambda route: held.append(route))
    page.goto(url, wait_until="domcontentloaded")
    page.wait_for_timeout(3000)          # channel list
    page.locator(".ch").first.click()    # row 1 = TV Guide
    page.wait_for_timeout(5000)          # XMLTV listings
    if wheel:
        page.mouse.move(W * 0.6, H * 0.6)
        page.mouse.wheel(0, wheel)
        page.wait_for_timeout(600)
    page.screenshot(path=str(OUT / "station-guide.png"))
    if frames:
        page.wait_for_timeout(2600)      # the guide's own auto-scroll resumes
        shots = []
        for i in range(frames):
            p = OUT / f"_g{i:03d}.png"
            page.screenshot(path=str(p))
            shots.append(p)
            page.wait_for_timeout(330)
        imgs = [Image.open(p).convert("RGB").resize((960, 540), Image.LANCZOS) for p in shots]
        imgs[0].save(OUT / "station-guide.webp", save_all=True, append_images=imgs[1:],
                     duration=330, loop=0, quality=72, method=6)
        for p in shots:
            p.unlink()
    release(held)


def iptv(page, url):
    """Local IPTV: the channel list and filters, in its 'tuning in' state."""
    held = []
    page.route("**/proxy**", lambda route: held.append(route))
    page.goto(url, wait_until="domcontentloaded")
    page.wait_for_timeout(7000)          # 15k rows render in chunks
    page.screenshot(path=str(OUT / "local-iptv.png"))
    release(held)


def crt_remote(page, url):
    """The CRT station's web remote, served by the Pi. Read only: nothing is pressed."""
    page.set_viewport_size({"width": 420, "height": 736})
    page.goto(url.rstrip("/") + "/static/remote.html", wait_until="domcontentloaded")
    page.wait_for_timeout(3000)
    page.screenshot(path=str(OUT / "crt-remote.png"))


def crt_frame(target):
    """One frame of the Pi's composite picture: exactly what the tube is showing."""
    tmp = "/tmp/tv-readme-frame.png"
    grab = (f"DISPLAY=:0 ffmpeg -loglevel error -f x11grab -video_size 720x480 "
            f"-i :0 -frames:v 1 -y {tmp}")
    raw = OUT / "_crt-720x480.png"
    subprocess.run(["ssh", "-o", "BatchMode=yes", target, grab], check=True)
    subprocess.run(["scp", "-q", "-o", "BatchMode=yes", f"{target}:{tmp}", str(raw)], check=True)
    subprocess.run(["ssh", "-o", "BatchMode=yes", target, f"rm -f {tmp}"], check=True)
    # NTSC 720x480 has non-square pixels; a tube shows it 4:3.
    frame = Image.open(raw).convert("RGB").resize((640, 480), Image.LANCZOS)
    ImageDraw.Draw(frame).rectangle(SITE_LINE, fill=frame.getpixel(PANEL_PIXEL))
    frame.save(OUT / "crt-screen.png", optimize=True)
    raw.unlink()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--station", help="Ringmast4r TV player, e.g. http://ENGINE_HOST:8410/")
    ap.add_argument("--iptv", help="Local IPTV player, e.g. http://IPTV_HOST/")
    ap.add_argument("--crt", help="FieldStation42 web server on the Pi, e.g. http://PI_HOST:4242/")
    ap.add_argument("--crt-ssh", help="user@host of the Pi, to grab one frame of the tube picture")
    ap.add_argument("--frames", type=int, default=0, help="guide animation frames (0 = still only)")
    ap.add_argument("--wheel", type=int, default=0, help="scroll the station guide this many pixels first")
    a = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    if a.station or a.iptv or a.crt:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(channel="chrome", headless=True)
            ctx = browser.new_context(viewport={"width": W, "height": H}, device_scale_factor=1)
            if a.station:
                station(ctx.new_page(), a.station, a.frames, a.wheel)
            if a.iptv:
                iptv(ctx.new_page(), a.iptv)
            if a.crt:
                crt_remote(ctx.new_page(), a.crt)
            try:
                ctx.unroute_all(behavior="ignoreErrors")
            except Exception:
                pass
            browser.close()
    if a.crt_ssh:
        crt_frame(a.crt_ssh)
    print("done", time.strftime("%H:%M:%S"))


if __name__ == "__main__":
    main()
