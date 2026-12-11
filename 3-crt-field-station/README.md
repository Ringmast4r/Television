# Way 3: Put it on a real tube TV

The station from way 2, on a CRT in the room, with a remote in your hand.

<table>
<tr>
<td width="62%"><img src="../assets/crt-screen.png" alt="The guide channel exactly as the Raspberry Pi sends it to the tube TV: station art, a time bar, and rows of what is on" width="100%"></td>
<td width="38%"><img src="../assets/crt-remote.png" alt="The web remote served by the Pi: number pad, volume, channel up and down, and what is playing" width="100%"></td>
</tr>
<tr>
<td align="center"><sub>The picture the Pi sends down the composite cable. One frame, grabbed from the Pi.</sub></td>
<td align="center"><sub>The web remote the Pi serves.</sub></td>
</tr>
</table>

**The full build lives with the station: [Ringmast4r-TV/crt](https://github.com/Ringmast4r/Ringmast4r-TV/tree/main/crt).**
This page is the short version. You need [way 2](../2-your-own-station/README.md) running first.

<a id="what-it-is"></a>
## `> what_it_is`

A Raspberry Pi 3B runs [FieldStation42](https://github.com/shane-mason/FieldStation42), a broadcast
TV simulator, and plays out of its composite jack into a tube TV. Our patch makes it play the
station's channels and show the station's real listings on the guide.

- **55 channels on the dial:** a guide on channel 1, three film loops kept on the Pi's own card, and
  51 channels streamed from the station.
- **The Pi only plays.** The station makes a light 720x480 copy of whichever channel the Pi is on.
  A Pi 3B cannot play 1080p smoothly, and does not have to.
- **The web player is untouched.** The tube gets its own copy, so nothing is lowered for it.
- **Two remotes.** Any infrared remote through a Flirc USB receiver, or the web remote on port 4242.

<a id="how-it-fits"></a>
## `> how_it_fits`

```
media library --> ErsatzTV engine (:8409, full picture, feeds the web player)
                        |
                        +--> 480p relay (:8421)    scales one channel to 720x480 on the graphics card
                        |          |
                        +--> guide digest (:8420)  the programme guide as a small JSON file
                                   |
              Raspberry Pi 3B -----+   FieldStation42 and mpv under a tiny X session
                     |
               3.5 mm AV jack --> composite --> the TV's "Video" input
```

<a id="what-you-need"></a>
## `> what_you_need`

| Part | Notes |
|:--|:--|
| Raspberry Pi 3B | Raspberry Pi OS Lite, Bookworm, 64-bit. Other boards: see [which Pi works](../README.md#hardware). |
| 3.5 mm 4-pole to 3x RCA cable | A plain aux cable will not carry the picture. **On our camcorder cable the video comes out of the red plug.** Red goes into the TV's yellow jack. [The wiring](../README.md#hardware). |
| A tube TV with composite in | Set it to the Video input. |
| A Flirc USB receiver | Lets any infrared remote change channels. The TV's own remote does not control the Pi. |
| A 5 V, 2.5 A supply | A weaker one throttles the Pi. |
| The station from way 2 | With an NVIDIA card, for the 480p relay. |

<a id="the-short-path"></a>
## `> the_short_path`

1. Flash Raspberry Pi OS Lite and install mpv, ffmpeg, a minimal X server and the Python packages.
2. Turn on the composite output in `config.txt` and reboot.
3. Set the Pi to log in on the console and start X by itself.
4. Clone FieldStation42 at the pinned commit, apply the patch, and copy in the new files.
5. Copy the channel configs and point them at your station.
6. Install the two small relays on the station: the 480p relay and the guide digest.
7. Build the schedules, and add the cron line that keeps them from running dry.

Every file, command and placeholder for those steps is in
[Ringmast4r-TV/crt](https://github.com/Ringmast4r/Ringmast4r-TV/tree/main/crt).

<a id="what-to-expect"></a>
## `> what_to_expect`

- **Channel up and down take about a second.** The relay keeps the channels just above and below
  the one you are on running. A jump across the dial starts an encode and takes 4 to 7 seconds.
  The film loops on the Pi's own card change almost at once.
- **A blank tube with the Pi playing fine** almost always means the plugs are swapped. Video is red.
- **The picture will be cut off at the edges** until you tune the overscan margins by eye.
- **Wrong guide times** mean the Pi's time zone does not match the station's.

Back to the map: [Television](../README.md)
