# Way 2: Run your own station

Your own films and shows as a 24/7 cable station.

<img src="../assets/station-guide.webp" alt="Ringmast4r TV on channel 1: the guide scrolling through what is on now and next on every channel" width="100%">

**The full build lives in its own repo: [Ringmast4r/Ringmast4r-TV](https://github.com/Ringmast4r/Ringmast4r-TV).**
This page is the short version, so you can decide whether it is the one you want.

<a id="what-it-is"></a>
## `> what_it_is`

[ErsatzTV](https://ersatztv.org/) turns a media library into channels with a real schedule. Each
channel runs around the clock whether anyone is watching or not, so you always join part-way
through, like cable. A web page plays it. Channel 1 is a guide that shows what is on now and next.

- **54 channels** on our station, from Movies and Horror to Westerns and a retro commercials channel.
- **Channels are tag queries.** Tag a film once and it joins every channel that matches.
- **Nothing is encoded until someone tunes in.** A channel nobody watches costs nothing.
- **No pause, no on-demand, no library browsing.** That is the point.

<a id="what-you-need"></a>
## `> what_you_need`

| Part | Notes |
|:--|:--|
| A Linux box with Docker | A PC or a server. |
| An NVIDIA card (optional, worth it) | With NVENC, 720p live transcoding is easy. On CPU alone, cap it at 480p and leave 4K files out. |
| A media library | Films and shows in folders. Tags in `.nfo` files if you want themed channels. |
| A fast enough disk | Read the one rule below if yours is NTFS over FUSE or a network mount. |

<a id="the-short-path"></a>
## `> the_short_path`

1. Install Docker, and the NVIDIA container toolkit if you have a card.
2. Clone [Ringmast4r-TV](https://github.com/Ringmast4r/Ringmast4r-TV) and point the media volume in
   `docker-compose.yml` at your library, read-only.
3. Put your server's address into `player/default.conf`. This is the step that makes playback work
   in a browser.
4. `docker compose up -d`
5. Open the engine at port 8409, add your library, let it scan, and build channels.
6. Watch at port 8410.

<a id="the-one-rule"></a>
## `> the_one_rule`

**Never scan the library and stream at the same time if your media sits on a slow filesystem.**
Both are heavy reads. On a single-threaded driver they starve each other and can take the whole
machine down. Scan with the player off, then stream.

<a id="where-next"></a>
## `> where_next`

| You want | Go to |
|:--|:--|
| The full walkthrough | [docs/SETUP.md](https://github.com/Ringmast4r/Ringmast4r-TV/blob/main/docs/SETUP.md) |
| Channel recipes | [docs/CHANNELS.md](https://github.com/Ringmast4r/Ringmast4r-TV/blob/main/docs/CHANNELS.md) |
| Every trap we hit | [docs/GOTCHAS.md](https://github.com/Ringmast4r/Ringmast4r-TV/blob/main/docs/GOTCHAS.md) |
| The commercials channel | [docs/COMMERCIALS.md](https://github.com/Ringmast4r/Ringmast4r-TV/blob/main/docs/COMMERCIALS.md) |
| The same channels on a tube TV | [Way 3](../3-crt-field-station/README.md) |

Back to the map: [Television](../README.md)
