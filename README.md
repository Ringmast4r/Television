<div align="center">

<img width="100%" alt="TELEVISION" src="https://capsule-render.vercel.app/api?type=waving&color=0:000000,100:C34BAB&height=220&section=header&text=TELEVISION&fontSize=64&fontColor=ffffff&animation=twinkling&fontAlignY=35&desc=Three%20ways%20to%20make%20your%20own%20TV%20%7C%20IPTV%20%7C%20Your%20own%20station%20%7C%20A%20real%20CRT&descSize=17&descAlignY=58"/>

`Web` [`HLS`](https://github.com/video-dev/hls.js) [`IPTV`](https://github.com/iptv-org/iptv) [`ErsatzTV`](https://ersatztv.org/) [`FieldStation42`](https://github.com/shane-mason/FieldStation42) [`Raspberry Pi`](https://www.raspberrypi.com/) `CRT` - Three ways to make your own television, each one built and running: every public channel in one player, your own 24/7 station, and that station on a real tube TV.

[![Typing SVG](https://readme-typing-svg.herokuapp.com?font=Fira+Code&weight=600&size=21&pause=1000&color=C34BAB&center=true&vCenter=true&multiline=true&repeat=true&width=950&height=100&lines=Three+ways+to+make+your+own+television.;Watch+everything+%C2%B7+Run+a+station+%C2%B7+Light+up+a+tube.;Every+picture+here+is+the+real+thing%2C+running.)](https://git.io/typing-svg)

<img width="100%" alt="The three builds side by side: the Local IPTV player, the Ringmast4r TV guide, and the guide channel on a tube TV" src="assets/hero.webp"/>

<br>

[![Ways](https://img.shields.io/badge/Ways_to_make_TV-3-C34BAB?style=for-the-badge&logo=readme&logoColor=white)](#three-ways)
[![Local IPTV](https://img.shields.io/badge/1_Local_IPTV-15%2C357_channels-000000?style=for-the-badge&logo=html5&logoColor=white)](1-local-iptv/README.md)
[![Your own station](https://img.shields.io/badge/2_Your_own_station-24%2F7-C34BAB?style=for-the-badge&logo=docker&logoColor=white)](2-your-own-station/README.md)
[![A real CRT](https://img.shields.io/badge/3_A_real_CRT-Raspberry_Pi_3B-000000?style=for-the-badge&logo=raspberrypi&logoColor=white)](3-crt-field-station/README.md)
[![License](https://img.shields.io/badge/License-MIT-C34BAB?style=for-the-badge&logo=opensourceinitiative&logoColor=white)](LICENSE)

[![Stars](https://img.shields.io/github/stars/Ringmast4r/Television?style=flat-square&color=C34BAB)](https://github.com/Ringmast4r/Television/stargazers)
[![Forks](https://img.shields.io/github/forks/Ringmast4r/Television?style=flat-square&color=C34BAB)](https://github.com/Ringmast4r/Television/network/members)
[![Repo Size](https://img.shields.io/github/repo-size/Ringmast4r/Television?style=flat-square&color=C34BAB)](https://github.com/Ringmast4r/Television)
[![Last Commit](https://img.shields.io/github/last-commit/Ringmast4r/Television?style=flat-square&color=C34BAB)](https://github.com/Ringmast4r/Television/commits/main)

<img src="assets/logo.png" alt="Ringmast4r" width="130">

</div>

---

<a id="what-is-this"></a>
## `> what_is_this`

```bash
you@github:~$ cat television.txt

  PURPOSE:   Three working ways to make your own TV, easiest first
  WAY 1:     Local IPTV          every public live channel in one browser player
  WAY 2:     Ringmast4r TV       your own films and shows as a 24/7 cable station
  WAY 3:     CRT Field Station   that station on a real tube TV, with a remote
  BUILT ON:  iptv-org, hls.js, ErsatzTV, FieldStation42, nginx, Python, a Raspberry Pi 3B
  STATUS:    [ ALL THREE RUNNING ]
```

> We built all three at home. This repo is the map: what each one is, what it needs, how the
> three connect, and where the full build for each lives.

Pick one, or stack them. Way 1 stands alone. Way 2 stands alone. Way 3 sits on top of way 2.

<a id="three-ways"></a>
## `> three_ways`

| | 1. Local IPTV | 2. Ringmast4r TV | 3. CRT TV Field Station |
|:--|:--|:--|:--|
| **What it is** | A web player for public live channels | Your own cable station | Your station on a tube TV |
| **What plays** | 15,357 public streams indexed by [iptv-org](https://github.com/iptv-org/iptv) | Your own films and shows, cut into themed channels | The same channels as way 2 |
| **Where you watch** | Any browser on your network | Any browser | One television, in the room |
| **Schedule** | None. It is live broadcast | Built for you, pinned to the wall clock | Same schedule as way 2 |
| **Guide** | Search, category and country filters | NOW and NEXT for every channel, drawn in the browser | A Prevue-style scrolling guide on channel 1 |
| **Changing channel** | Click, or arrow keys | Click, arrows, number keys | An infrared remote, or a web remote |
| **Hardware** | Anything that runs Python and nginx | A PC or server. A GPU helps a lot | Raspberry Pi 3B, an AV cable, a CRT. [Which Pi, which cable](#hardware) |
| **Heavy lifting** | None. It relays and never re-encodes | Live transcoding (ErsatzTV and ffmpeg) | The station makes a 480p copy. The Pi only plays |
| **Works alone** | Yes | Yes | No. It needs way 2 |
| **Difficulty** | Low | Medium | High |
| **Full build** | [`1-local-iptv/`](1-local-iptv/README.md) in this repo | [Ringmast4r/Ringmast4r-TV](https://github.com/Ringmast4r/Ringmast4r-TV) | [Ringmast4r-TV/crt](https://github.com/Ringmast4r/Ringmast4r-TV/tree/main/crt) |

<a id="way-1"></a>
## `> way_1 --watch-everything`

<img src="assets/local-iptv.png" alt="Local IPTV: channel list with search and filters on the left, the player tuning in on the right" width="100%">

**Local IPTV.** One web page that lists every playable stream in the iptv-org index and plays
them in the browser. It tunes itself when you open it, like a TV that was left on.

- **15,357 channels** in our running build: iptv-org's curated playlist plus every extra stream in
  their API. The same scripts gave 19,416 on a fresh pull on Nov 20, 2026. The index moves daily.
- **No transcoding.** A small Python relay passes each stream through with the headers a browser
  needs. The browser does the decoding, so a tiny container or a spare Pi is enough.
- **Dead channels skip themselves.** If the first one does not play, it tries the next, up to 30 times.
- **Built from four scripts**, all standard-library Python. Nothing to install with pip.

The code and the full guide are in this repo: **[`1-local-iptv/`](1-local-iptv/README.md)**

<a id="way-2"></a>
## `> way_2 --run-your-own-station`

<img src="assets/station-guide.webp" alt="Ringmast4r TV on channel 1: the guide scrolling through what is on now and next on every channel" width="100%">

**Ringmast4r TV.** Your own media library as a cable station: themed channels that run around the
clock, and a guide on channel 1. You join every film part-way through, like real cable. There is no
pause and no on-demand. The picture above is the real guide, recorded while it scrolled.

- **Channels come from tags.** Tag a film "horror" and it joins the Horror channel's rotation.
- **Schedules cost nothing until someone tunes in.** Video is only transcoded while it is watched.
- **One command up.** ErsatzTV and an nginx player page in Docker Compose.
- **A graphics card matters.** With NVENC, 720p live transcoding is easy. Without one, cap it at 480p.
  GeForce drivers allow only about 8 encodes at once for the whole machine; the station repo shows how to lift that.

Full build, player and docs: **[Ringmast4r/Ringmast4r-TV](https://github.com/Ringmast4r/Ringmast4r-TV)**
&nbsp;·&nbsp; Short version: [`2-your-own-station/`](2-your-own-station/README.md)

<a id="way-3"></a>
## `> way_3 --put-it-on-a-real-tube-tv`

<table>
<tr>
<td width="62%"><img src="assets/crt-screen.png" alt="The guide channel exactly as the Raspberry Pi sends it to the tube TV: station art, a time bar, and rows of what is on" width="100%"></td>
<td width="38%"><img src="assets/crt-remote.png" alt="The web remote served by the Pi: number pad, volume, channel up and down, and what is playing" width="100%"></td>
</tr>
<tr>
<td align="center"><sub>The picture the Pi sends down the composite cable. One frame, grabbed from the Pi.</sub></td>
<td align="center"><sub>The web remote the Pi serves.</sub></td>
</tr>
</table>

**CRT TV Field Station.** A Raspberry Pi 3B plays the station from way 2 out of its composite jack
into a tube TV. An infrared remote flips channels. Channel 1 is a scrolling guide.

- **The Pi only plays.** The station's graphics card makes a light 720x480 copy of whichever channel
  the Pi is on, so a 1 GB Pi 3B keeps up.
- **Built on [FieldStation42](https://github.com/shane-mason/FieldStation42)**, with a patch that
  puts the station's real listings on the guide.
- **Channel up and down take about a second.** The relay keeps the channels just above and below the
  one you are on running. A jump across the dial starts an encode and takes 4 to 7 seconds.
- **The picture comes out of the "headphone" jack**, and on our cable it is on the red plug. Both
  facts cost people an evening. See [hardware](#hardware).

Full build, patch and configs: **[Ringmast4r-TV/crt](https://github.com/Ringmast4r/Ringmast4r-TV/tree/main/crt)**
&nbsp;·&nbsp; Short version: [`3-crt-field-station/`](3-crt-field-station/README.md)

<a id="hardware"></a>
## `> hardware --which-pi-and-which-cable`

**What each way runs on**

| Way | What we run it on | What it needs |
|:--|:--|:--|
| 1. Local IPTV | A Debian 12 container with 2 cores and 1 GB of RAM | Anything that runs Python 3 and nginx. No graphics card |
| 2. Ringmast4r TV | A Linux PC with an NVIDIA RTX 3070 | A PC or server with Docker. An NVIDIA card if you want 720p or better |
| 3. CRT TV Field Station | A Raspberry Pi 3 Model B with 1 GB of RAM | A Pi that can send composite video, the right cable, and a tube TV |

Ways 1 and 2 are ordinary computers. Way 3 is where people get stuck, so the rest of this section is about it.

### The part nobody tells you

**The "headphone" jack on a Raspberry Pi 3 is also a video output.** It has four contacts, not
three. Three carry stereo sound, like any headphone jack. The fourth carries composite video: the
same analog signal a VCR sends down a yellow cable. One cable runs from that jack to the yellow,
white and red sockets on a tube TV. No HDMI. No converter box.

<img src="assets/av-jack.png" alt="The Raspberry Pi's 4-contact AV plug: tip is left audio, ring 1 is right audio, ring 2 is ground, sleeve is video. A plain aux plug has only three contacts and carries no picture. On our camcorder cable the picture comes out of the red plug." width="100%">

### Why we use a Raspberry Pi 3

- **Picture and sound leave by one jack.** One cable, no soldering, nothing between the Pi and the TV.
- **It sends a real TV signal.** Ours reports `720x480i` at 59.94 Hz. That is NTSC, the signal a
  North American tube TV was built for. For a PAL set, add `vc4.tv_norm=PAL` to `cmdline.txt`.
- **It takes one line of setup.** `dtoverlay=vc4-kms-v3d,composite=1` in `config.txt`.
- **It decodes the stream in hardware.** The Pi 3 has a hardware H.264 decoder. On our 480p stream,
  mpv used 45 to 56 percent of the processor (measured June 2026).
- **It only has to play.** The station does the heavy work, so 1 GB of RAM is enough.
- **Its limits shaped the build.** It has no hardware decoder for HEVC, and 1080p stutters on it.
  That is why the station sends it 480p H.264 and nothing bigger.

### Which Raspberry Pi works

We have run this on one board: a **Raspberry Pi 3 Model B**. The rest of this table comes from
[Raspberry Pi's documentation for composite video](https://www.raspberrypi.com/documentation/computers/config_txt.html#composite-video-mode),
not from our own testing.

| Board | Where the composite video is | Sound | What it takes |
|:--|:--|:--|:--|
| **Pi 3 Model B** | 3.5 mm AV jack | Same jack | One cable. **This is what we run** |
| Pi 3 B+, 3 A+, 2 B, 1 B+, 1 A+ | 3.5 mm AV jack | Same jack | One cable |
| Pi 4 Model B | 3.5 mm AV jack, **off until you turn it on** | Same jack | `enable_tvout=1` in `config.txt`. That turns HDMI off |
| Pi 5 | Solder pads (J7) next to the HDMI sockets. **No jack** | None on the board | Solder a header, set `enable_tvout=1`, and get sound another way |
| Pi Zero, Zero W | An unpopulated `TV` header. No jack | None on the board | Solder a header, set `enable_tvout=1`, and get sound another way |
| Pi Zero 2 W | Test pads on the underside. No jack | None on the board | Solder to the pads, set `enable_tvout=1`, and get sound another way |
| Pi 1 Model A and B (the 2012 boards) | A yellow RCA jack | A separate 3.5 mm jack | Two plain cables |
| Pi 400, Pi 500 | **None** | None | It cannot be done without an HDMI converter |

- **Easiest:** a Pi 3 B, 3 B+ or 3 A+. Plug in the cable and go. The 3 A+ has half the memory
  (512 MB). We have not tried it.
- **A Pi 4 works** with one extra line, but you give up HDMI while composite is on.
- **A Pi 5 or a Zero is the hard way.** You solder for the picture and find another path for the sound.
- **Our build uses the 64-bit system**, which needs a Pi 3 or newer, or a Zero 2 W. Older boards
  would need the 32-bit system. We have not tried that either.

### The cable

- **A plain aux cable gives sound and no picture.** It has three contacts. The picture is on the fourth.
- **Buy a 3.5 mm 4-pole to 3 RCA cable.** They are sold as "camcorder" or "Raspberry Pi AV" cables.
- **The Pi's wiring, tip to base:** left audio, right audio, ground, video.
- **Do not trust the colours on the plugs.** Makers wire the four contacts in different orders. On
  our camcorder cable the picture comes out of the **red** plug. Red goes into the TV's yellow Video
  socket. Yellow and white carry the sound.
- **Blank screen? Move the plugs before you blame the Pi.** Try each of the three plugs in the TV's
  yellow socket.
- **Some cables can never work.** The Pi needs ground on the second ring. A cable with ground on the
  sleeve crosses the picture with ground and gives no usable picture.

### The rest of the kit

| Part | What we use | Why it matters |
|:--|:--|:--|
| Tube TV | Any set with a yellow Video In | Set it to the Video input, not S-Video and not the antenna tuner |
| Power supply | 5 V, 2.5 A is what the Pi 3 asks for | On our 2 A supply the Pi logs under-voltage (`vcgencmd get_throttled` returned `0x70000`). It still plays, because the stream is light, but the Pi has been slowing itself down |
| Infrared receiver | Flirc USB | It learns any remote and shows up as a keyboard. An Inteset IReTV did not work for us: it only understands its own remote codes |
| microSD card | 16 GB | The films stay on the station. The card holds the system and a few films kept on the Pi |
| Wi-Fi (optional) | Built-in, or a USB adapter | Set the Wi-Fi country first, or both radios stay blocked |

The display traps (a composite output that reports "disconnected", an old touchscreen that steals
the picture, overscan) are in the full build:
[Ringmast4r-TV/crt](https://github.com/Ringmast4r/Ringmast4r-TV/tree/main/crt#gotchas).

<a id="how-they-fit"></a>
## `> how_they_fit`

```mermaid
flowchart LR
  subgraph W1["1 - Local IPTV"]
    A["iptv-org playlist and API"] --> B["build scripts"] --> C["player page"]
    D["public stream hosts"] --> E["proxy.py relay"] --> C
  end
  subgraph W2["2 - Ringmast4r TV"]
    F["your media library"] --> G["ErsatzTV engine"] --> H["nginx player page"]
  end
  subgraph W3["3 - CRT TV Field Station"]
    I["480p relay"] --> K["Raspberry Pi 3B: FieldStation42 and mpv"]
    J["guide digest"] --> K
    K --> L["tube TV"]
  end
  G --> I
  G --> J
```

- **Ways 1 and 2 never touch.** One relays other people's live streams. The other broadcasts your own files.
- **Way 3 hangs off way 2.** Turn the station off and the tube goes dark, apart from any channels you
  keep on the Pi's own card.
- **The station never slows down for the tube.** The Pi gets its own 480p copy, so the web player
  keeps its full picture.

<a id="which-one"></a>
## `> which_one`

- **You want something to watch tonight.** Way 1. No library needed.
- **You have a drive full of films and miss channel surfing.** Way 2.
- **You have a tube TV in the garage.** Way 2 first, then way 3.
- **You want all of it.** That is what we run. Ways 1 and 2 sit on different machines on purpose:
  way 1 needs no graphics card, so it lives on the small always-on box.

<a id="tech-stack"></a>
## `> tech_stack --full`

What each piece does, and how the pieces connect. Versions are the ones we run unless marked.

| Layer | 1. Local IPTV | 2. Ringmast4r TV | 3. CRT TV Field Station |
|:--|:--|:--|:--|
| **Screen** | One static page: channel list, filters, `<video>` | One static page: channel list, player, guide | A tube TV on the Pi's composite output, NTSC 720x480 interlaced |
| **Playback** | [hls.js](https://github.com/video-dev/hls.js) 1.6.16, saved next to the page | hls.js | [mpv](https://mpv.io/) under a minimal X session, hardware H.264 decode |
| **Server** | nginx serving static files | nginx (`nginx:alpine`) serving the page and proxying the engine | FieldStation42's own web server on the Pi, port 4242 |
| **Engine** | `proxy.py`: a Python standard-library relay on port 8888 | [ErsatzTV](https://ersatztv.org/) on port 8409. It builds schedules and runs ffmpeg | [FieldStation42](https://github.com/shane-mason/FieldStation42) at commit `7b465a5`, plus our patch |
| **Video work** | None. Streams pass through as they are | Live transcode to HLS, 1280x720 on our station, NVENC on an NVIDIA card | A second relay on the station scales one channel to 720x480 H.264 at 2.8 Mbit/s |
| **Data in** | iptv-org `index.m3u`, `streams.json`, `channels.json`, `logos.json` | Your media folders and `.nfo` tags | The station's HLS channels and a small JSON guide digest |
| **State** | None on the server. The channel data is written into the page at build time | ErsatzTV's own database, in a Docker volume | Channel configs and built schedules on the Pi's SD card |
| **Languages** | Python 3 (standard library only), HTML, CSS, JavaScript | HTML, CSS, JavaScript, SQL for channel recipes | Python, shell |
| **Runs on** | Debian 12 in a small container: 2 cores, 1 GB RAM | Docker Compose on a Linux box with an NVIDIA card | Raspberry Pi OS Lite (Bookworm, 64-bit) on a Pi 3B |
| **Process control** | systemd unit `iptv-proxy` | Docker restart policy | Console auto-login, `.bash_profile`, `startx`, and cron to extend schedules |
| **Sign-in** | None. Keep it on your network | None. Gate it at your tunnel if you expose it | None. Local network only |
| **Remote control** | Keyboard and mouse | Keyboard and mouse | A Flirc USB receiver with any infrared remote, or the web remote |

**How a channel reaches the screen**

1. **Local IPTV.** The build scripts turn iptv-org's playlist and API into one page with the channel
   list inside it. You click a channel. The page asks its own server for `/proxy?u=<stream>`. The
   relay fetches the stream, rewrites the playlist so every segment also comes back through the
   relay, and adds the header that lets a browser play it.
2. **Ringmast4r TV.** ErsatzTV scans your folders and builds a schedule for each channel. Nothing is
   encoded yet. When a browser asks for a channel, ErsatzTV starts ffmpeg at the right second of
   the right film and serves HLS. nginx rewrites the addresses in the playlist so the same page
   works on your network and through a tunnel.
3. **CRT TV Field Station.** The Pi asks the 480p relay for a channel. The relay pulls that channel
   from the engine, scales it down on the graphics card, and serves HLS. mpv plays it to the
   composite output. A second small service turns the engine's programme guide into a few hundred
   kilobytes of JSON, because parsing the full guide on the Pi froze it for 20 seconds.

**Built and checked with**

- Way 1: `update.sh` or `update.ps1` downloads the data and runs the three build scripts in the one
  order that works. The relay's address guard was tested against loopback, private, link-local and
  `file:` addresses (all refused) and against a public playlist (served).
- Way 2 and way 3: see the checks in [Ringmast4r-TV](https://github.com/Ringmast4r/Ringmast4r-TV).
- Not pinned: the ErsatzTV image tag is `latest`, and `update` pulls the newest hls.js 1.x.
- The pictures on this page come from the running systems. See [`tools/`](tools/).

<a id="repo-layout"></a>
## `> repo_layout`

| Path | What |
|:--|:--|
| [`1-local-iptv/`](1-local-iptv/README.md) | The whole Local IPTV build: four Python scripts, the relay, nginx and systemd files, update scripts, the guide |
| [`2-your-own-station/`](2-your-own-station/README.md) | The short version of the station build, and the link to the full one |
| [`3-crt-field-station/`](3-crt-field-station/README.md) | The short version of the tube TV build, and the link to the full one |
| `assets/` | Every picture on this page |
| [`tools/`](tools/) | `shoot.py` takes the screenshots from the running systems. `build_media.py` makes the 3D hero from `hero.html` and the jack diagram from `av-jack.html`. `check_readme.py` checks pictures, links and badges before a push |
| `LICENSE` | MIT |

<a id="fair-warning"></a>
## `> fair_warning`

- **Way 1 plays other people's streams.** iptv-org indexes streams that are publicly reachable. That
  is not the same as licensed for you to re-serve. Watch at home. Do not put the player on the open
  internet.
- **The relay fetches what it is asked to fetch.** Ours refuses private and loopback addresses, so a
  visitor cannot use it to read pages on your network. Keep that guard on.
- **Way 2 has no sign-in.** If you expose it, anyone with the address can watch. Only serve what you
  have the right to share.
- **Channels die.** Public streams come and go daily. Rebuild way 1's list when it starts to look thin.

<a id="related-projects"></a>
## `> related_projects`

| Repo | What |
|:--|:--|
| [Ringmast4r/Ringmast4r-TV](https://github.com/Ringmast4r/Ringmast4r-TV) | The station (way 2) and its tube TV front end (way 3) |
| [iptv-org/iptv](https://github.com/iptv-org/iptv) | The public index of live streams that way 1 is built from |
| [ErsatzTV/ErsatzTV](https://github.com/ErsatzTV/ErsatzTV) | The engine behind way 2 |
| [shane-mason/FieldStation42](https://github.com/shane-mason/FieldStation42) | The broadcast simulator behind way 3 |
| [video-dev/hls.js](https://github.com/video-dev/hls.js) | Plays HLS in the browser for ways 1 and 2 |

**Maintained by** [@Ringmast4r](https://github.com/Ringmast4r) &nbsp;·&nbsp; MIT licensed. Build your own.

---

<div align="center">

<img width="100%" alt="TELEVISION footer" src="https://capsule-render.vercel.app/api?type=waving&color=0:C34BAB,100:000000&height=120&section=footer&text=WATCH%20%C2%B7%20BROADCAST%20%C2%B7%20GLOW&fontSize=18&fontColor=ffffff&fontAlignY=65"/>

</div>
