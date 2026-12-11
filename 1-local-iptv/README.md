# Way 1: Local IPTV

Every public live channel in one browser player, on your own network.

<img src="../assets/local-iptv.png" alt="Local IPTV: channel list with search and filters on the left, the player tuning in on the right" width="100%">

A single web page lists every playable stream in the [iptv-org](https://github.com/iptv-org/iptv)
index and plays it in the browser. It tunes itself on load, like a TV that was left on. There is no
transcoding, no Docker and no database: a static page, nginx, and one small Python relay.

This folder is the whole build. It is the setup we run, with our addresses taken out.

<a id="the-numbers"></a>
## `> the_numbers`

| | Our running build (data from July 2026) | Fresh build on Nov 20, 2026 |
|:--|--:|--:|
| Channels in the player | 15,357 | 19,416 |
| From the curated playlist (`index.m3u`) | 12,033 | 11,567 |
| Tagged geo-blocked | 774 | 563 |
| Tagged not 24/7 | 1,689 | 1,320 |

The number moves because iptv-org's index moves every day. It is not 80,000: iptv-org lists about
39,664 channel *names*, but only the ones with a stream attached can be watched.

<a id="how-it-works"></a>
## `> how_it_works`

```
iptv-org (GitHub)               your PC                         your server
-----------------               -------                         -----------
index.m3u  (curated)            build_guide.py  -> guide
api/streams.json    ==download=> build_data.py   -> channels.json
api/channels.json               build_player.py -> index.html  ==copy==>  nginx :80
api/logos.json                                                           proxy.py :8888
```

- **`build_data.py`** merges the curated playlist with the full stream API into `channels.json`.
  Adult channels are skipped.
- **`build_player.py`** writes `index.html`: a searchable channel list plus an hls.js player. The
  channel data is written into the page, so the page is self-contained.
- **`proxy.py`** relays each stream from your server and adds the header a browser needs. Browsers
  refuse to play most third-party streams directly. The relay also rewrites each playlist so every
  segment comes back through it too.
- **The browser does the decoding.** Nothing is re-encoded, so there is no work for a graphics card.

<a id="what-you-need"></a>
## `> what_you_need`

| Part | Notes |
|:--|:--|
| A PC to build on | Python 3.11 or newer. Standard library only, nothing to `pip install`. |
| A server on your network | Anything with nginx and Python 3. Ours is a Debian 12 container with 2 cores and 1 GB of RAM. A spare Raspberry Pi works. |
| A browser | Chrome, Edge, Firefox or Safari. |

<a id="build-it"></a>
## `> build_it`

**1. Build the page** (on your PC, in this folder):

```bash
./update.sh                                             # Linux, macOS, Git Bash
powershell -ExecutionPolicy Bypass -File update.ps1     # Windows
```

That downloads the playlist, the API files and hls.js, then runs the three build scripts in order.
You get `index.html` (the player), `guide.html` (a flat list), `channels.json` and `CHANNELS.md`.

**2. Set up the server** (Debian or Ubuntu, as root):

```bash
apt-get update && apt-get install -y nginx python3
mkdir -p /var/www/local-iptv /opt/iptv-proxy
```

**3. Copy the files over** (from your PC; replace `SERVER`):

```bash
scp index.html guide.html hls.min.js index.m3u root@SERVER:/var/www/local-iptv/
scp proxy.py                                    root@SERVER:/opt/iptv-proxy/
scp nginx/local-iptv.conf                       root@SERVER:/etc/nginx/sites-available/default
scp systemd/iptv-proxy.service                  root@SERVER:/etc/systemd/system/
```

**4. Start it** (on the server):

```bash
systemctl daemon-reload
systemctl enable --now iptv-proxy
nginx -t && systemctl reload nginx
```

**5. Watch.** Open `http://SERVER/` from any device on your network.

**Check the relay** (should print `200`, and the body should start with `#EXTM3U`):

```bash
curl -s -o /dev/null -w '%{http_code}\n' \
  "http://SERVER/proxy?u=https%3A%2F%2Fiptv-org.github.io%2Fiptv%2Fcategories%2Fweather.m3u"
```

**A friendly name (optional).** Give the server the hostname `iptv`, then
`apt-get install -y avahi-daemon`. It answers at `http://iptv.local` on your network with no router
or DNS changes.

**Keeping it fresh.** Streams die every day. Run the update script again, then repeat step 3 for the
four web files. A list left alone for months turns into a wall of dead channels.

<a id="the-player"></a>
## `> the_player`

- **It autoplays, muted.** On load it tunes the first channel in the current filter. Every browser
  blocks sound until you interact with the page, so a "SOUND OFF - CLICK FOR SOUND" button shows.
  One click anywhere turns sound on for the rest of the visit.
- **Dead channels skip themselves.** If a channel does not play, it tries the next, up to 30 times.
- **Click** a channel to watch it. **Arrow up and down** change channel.
- **Search and filters** sit at the top of the list: category, country, hide geo-blocked, 24/7 only.
- **COPY** on each row copies the stream address. **COPY FOR VLC** is for streams a browser cannot
  decode. VLC does not need the relay.
- **On a phone** the list is a drawer behind the CHANNELS button.

<a id="files"></a>
## `> files`

| File | What it is |
|:--|:--|
| `build_guide.py` | Parses `index.m3u`. Writes the flat guide and holds the helpers the other two scripts reuse. |
| `build_data.py` | Merges `index.m3u`, `streams.json`, `channels_api.json` and `logos.json` into `channels.json` and `CHANNELS.md`. |
| `build_player.py` | Builds `index.html` (the player) from `channels.json`. |
| `proxy.py` | The relay. Runs as the systemd service `iptv-proxy` on `127.0.0.1:8888`. |
| `update.sh`, `update.ps1` | Download the data and run the three build scripts in the right order. |
| `nginx/local-iptv.conf` | The nginx site: static files plus `/proxy` handed to the relay. |
| `systemd/iptv-proxy.service` | Keeps the relay running. |

Not in the repo, because the update script makes them: `index.m3u`, `streams.json`,
`channels_api.json`, `logos.json`, `hls.min.js`, `channels.json`, `index.html`, `guide.html`,
`CHANNELS.md`.

**Channel record** (`channels.json`):

| Key | Meaning |
|:--|:--|
| `n` | name |
| `g` | categories (list) |
| `c` | country code |
| `r` | resolution |
| `f` | flags (`Geo-blocked`, `Not 24/7`) |
| `l` | logo address |
| `u` | stream address |
| `i` | channel id |
| `ua`, `rf` | optional `User-Agent` and `Referer` the stream's host demands |

<a id="gotchas"></a>
## `> gotchas`

1. **Run the three build scripts in order.** `build_guide.py` writes the flat guide *as*
   `index.html`. `build_player.py` moves it aside to `guide.html` and then writes the real player.
   Stop after `build_guide.py` and you ship the flat list as your player. The update scripts have
   the order built in.
2. **Do not rename the guide's title without updating the player build.** `build_player.py` only
   moves `index.html` aside when it contains the text `- Channel Guide`.
3. **A big share will not play for you.** Geo-blocked channels refuse visitors from other countries,
   and the relay does not get round that: it uses your own connection. They are hidden by default.
   Filtering to your own country gives the best hit rate.
4. **A failed channel is usually a dead address, not your server.** The relay passes on the real
   status. `404` or `410` means the stream is gone. `403` means the host refused you. `502` means
   the relay could not reach the host at all.
5. **Some hosts demand headers.** iptv-org publishes a `User-Agent` or `Referer` for some streams
   (889 in our build). The player passes them to the relay. For the rest, the relay sends the
   stream's own site as the `Referer`, which rescues many.
6. **Ad-session addresses never last.** Streams that go through an ad server carry a short-lived
   token. They cannot work from a saved list.
7. **Odd formats fail in the browser and play in VLC.** That is the stream, not the server. Use
   COPY FOR VLC.
8. **Logos are other sites' images.** The player hides the ones that fail to load. Expect gaps.
9. **There is no programme guide.** iptv-org's guide data is a separate, partial project
   ([iptv-org/epg](https://github.com/iptv-org/epg)).
10. **Want a smaller, saner list?** iptv-org publishes split playlists by country, category and
    language, for example `https://iptv-org.github.io/iptv/countries/us.m3u`.

<a id="keep-it-at-home"></a>
## `> keep_it_at_home`

- **The streams belong to other people.** iptv-org indexes streams that are publicly reachable.
  That is not the same as licensed for you to re-serve. Watching at home is one thing. Putting the
  player on the open internet is a different exposure.
- **The relay is guarded, and should stay that way.** A relay fetches whatever address it is given.
  `proxy.py` refuses any host that resolves to a private, loopback or link-local address, on the
  first request and on every redirect. Without that, anyone who could reach `/proxy` could read
  pages on your network through it. Set `IPTV_PROXY_ALLOW_PRIVATE=1` only if you relay streams that
  live on your own network.
- **The relay does not check upstream certificates.** Expired certificates are common on these
  hosts and would otherwise turn into errors. It carries public video, nothing private.

Back to the map: [Television](../README.md)
