#!/usr/bin/env bash
# update.sh - download the iptv-org data and rebuild the Local IPTV player.
# Run:  ./update.sh            (or: PYTHON=python3.13 ./update.sh)
# Then copy index.html, guide.html, hls.min.js and index.m3u to your web root.
set -euo pipefail
cd "$(dirname "$0")"
PY="${PYTHON:-python3}"

fetch() { echo "downloading $1 ..."; curl -fsSL -o "$1" "$2"; }
fetch index.m3u         https://iptv-org.github.io/iptv/index.m3u
fetch streams.json      https://iptv-org.github.io/api/streams.json
fetch channels_api.json https://iptv-org.github.io/api/channels.json
fetch logos.json        https://iptv-org.github.io/api/logos.json
fetch hls.min.js        https://cdn.jsdelivr.net/npm/hls.js@1/dist/hls.min.js

# ORDER MATTERS. Do not reorder these three:
#   build_guide.py  -> writes the flat guide AS index.html, plus a CHANNELS.md that counts
#                      only the curated playlist
#   build_data.py   -> writes channels.json (the full set) and OVERWRITES CHANNELS.md with
#                      the real counts
#   build_player.py -> moves that flat index.html aside to guide.html, then writes the PLAYER
#                      as index.html from channels.json
# Run them out of order and you either ship the flat guide as the player, or the counts
# quietly drop back to the curated subset.
echo "build_guide.py (flat guide -> index.html) ..."
"$PY" build_guide.py
echo "build_data.py (channels.json + CHANNELS.md) ..."
"$PY" build_data.py
echo "build_player.py (index.html player) ..."
"$PY" build_player.py

echo "Done. Copy index.html, guide.html, hls.min.js and index.m3u to your web root."
