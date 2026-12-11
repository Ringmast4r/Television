#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
proxy.py  -  stdlib HLS CORS proxy for Local IPTV (runs as the systemd service iptv-proxy).

Relays third-party streams server-side and re-serves them with CORS '*', so hls.js (which is
blocked from fetching no-CORS streams directly) plays them. Rewrites m3u8 playlists so variant
and segment URLs come back through the proxy too.

Header passthrough: many CDNs (Akamai etc.) reject requests without a User-Agent / Referer.
  - ?ua=  overrides the User-Agent  (iptv-org ships per-stream user_agent in streams.json)
  - ?ref= overrides the Referer     (iptv-org ships per-stream referrer)
  - if no ref is given, we default Referer to the stream's own origin (helps header-gated CDNs).
ua/ref are propagated into every rewritten segment/variant URL so the whole chain carries them.

Does NOT bypass geo-blocking (the server shares your home IP) or session/token streams (e.g. Google
DAI ad streams) -- those still fail, now with the real upstream status code instead of a blanket
502, so it's debuggable.

Public addresses only: the relay fetches whatever URL it is handed, so by default it refuses
any host that resolves to a private, loopback, link-local or otherwise non-public address,
on the first request and on every redirect. Without that, anyone who can reach /proxy could
read pages on your LAN through it. Set IPTV_PROXY_ALLOW_PRIVATE=1 only if you relay streams
that live on your own network.

Endpoint:  GET /proxy?u=<url-encoded stream>[&ua=...][&ref=...]
Listens :  127.0.0.1:8888   (nginx reverse-proxies /proxy -> here)
No third-party deps.
"""
import ipaddress, os, re, socket, ssl, urllib.request, urllib.parse, urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

DEFAULT_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")
URI_RE = re.compile(r'URI="([^"]+)"')

# don't let a bad/expired upstream cert turn into a 502
CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE


ALLOW_PRIVATE = os.environ.get("IPTV_PROXY_ALLOW_PRIVATE") == "1"


def is_public_host(host):
    """True when every address the name resolves to is a public internet address."""
    try:
        infos = socket.getaddrinfo(host, None)
    except (socket.gaierror, UnicodeError):
        return False
    for info in infos:
        ip = ipaddress.ip_address(info[4][0].split("%")[0])
        if not ip.is_global or ip.is_multicast:
            return False
    return bool(infos)


def allowed(url):
    p = urllib.parse.urlparse(url)
    if p.scheme not in ("http", "https") or not p.hostname:
        return False
    return ALLOW_PRIVATE or is_public_host(p.hostname)


class GuardedRedirect(urllib.request.HTTPRedirectHandler):
    """Re-check every redirect hop, so a public URL cannot bounce the relay onto the LAN."""
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not allowed(newurl):
            raise urllib.error.HTTPError(newurl, 403, "blocked redirect", headers, fp)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


OPENER = urllib.request.build_opener(GuardedRedirect, urllib.request.HTTPSHandler(context=CTX))


def origin_of(u):
    p = urllib.parse.urlparse(u)
    return p.scheme + "://" + p.netloc


def fetch(url, rng, ua, ref):
    headers = {"User-Agent": ua or DEFAULT_UA, "Accept": "*/*"}
    headers["Referer"] = ref or (origin_of(url) + "/")
    req = urllib.request.Request(url, headers=headers)
    if rng:
        req.add_header("Range", rng)
    return OPENER.open(req, timeout=20)


def proxify(u, base, ua, ref):
    s = "/proxy?u=" + urllib.parse.quote(urllib.parse.urljoin(base, u), safe="")
    if ua:
        s += "&ua=" + urllib.parse.quote(ua, safe="")
    if ref:
        s += "&ref=" + urllib.parse.quote(ref, safe="")
    return s


class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "*")

    def _send(self, code, msg=b""):
        self.send_response(code)
        self._cors()
        self.send_header("Content-Length", str(len(msg)))
        self.end_headers()
        try:
            if msg:
                self.wfile.write(msg)
        except Exception:
            pass

    def do_OPTIONS(self):
        self.send_response(204)
        self._cors()
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_GET(self):
        p = urllib.parse.urlparse(self.path)
        if p.path != "/proxy":
            return self._send(404, b"not found")
        q = urllib.parse.parse_qs(p.query)
        url = (q.get("u") or [""])[0]
        ua = (q.get("ua") or [""])[0]
        ref = (q.get("ref") or [""])[0]
        if not url:
            return self._send(400, b"missing u")
        if not allowed(url):
            return self._send(403, b"blocked: not a public http(s) address")

        try:
            r = fetch(url, self.headers.get("Range"), ua, ref)
        except urllib.error.HTTPError as e:
            # relay the real upstream code (403/404/410...) so the console shows the true reason
            return self._send(e.code, ("upstream " + str(e.code)).encode())
        except Exception as e:
            return self._send(502, ("upstream: " + str(e)).encode())

        final = r.geturl()
        ctype = r.headers.get("Content-Type", "")
        body = r.read()
        looks_m3u = (url.split("?")[0].lower().endswith(".m3u8")
                     or "mpegurl" in ctype.lower()
                     or body[:7] == b"#EXTM3U")

        if looks_m3u:
            out = []
            for line in body.decode("utf-8", "replace").splitlines():
                s = line.strip()
                if not s:
                    out.append(line)
                elif s.startswith("#"):
                    if 'URI="' in s:
                        s = URI_RE.sub(lambda m: 'URI="' + proxify(m.group(1), final, ua, ref) + '"', s)
                    out.append(s)
                else:
                    out.append(proxify(s, final, ua, ref))
            data = ("\n".join(out) + "\n").encode()
            self.send_response(200)
            self._cors()
            self.send_header("Content-Type", "application/vnd.apple.mpegurl")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            try:
                self.wfile.write(data)
            except Exception:
                pass
            return

        # binary (segment / key / init) -> pass through with CORS
        self.send_response(r.getcode() or 200)
        self._cors()
        self.send_header("Content-Type", ctype or "application/octet-stream")
        cr = r.headers.get("Content-Range")
        if cr:
            self.send_header("Content-Range", cr)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        try:
            self.wfile.write(body)
        except Exception:
            pass

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8888), H).serve_forever()
