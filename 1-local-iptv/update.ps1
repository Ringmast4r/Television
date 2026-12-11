# update.ps1 - download the iptv-org data and rebuild the Local IPTV player (Windows).
# Run:  powershell -ExecutionPolicy Bypass -File update.ps1
# Then copy index.html, guide.html, hls.min.js and index.m3u to your web root.
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$py   = if ($env:PYTHON) { $env:PYTHON } else { "python" }

$files = [ordered]@{
  "index.m3u"         = "https://iptv-org.github.io/iptv/index.m3u"
  "streams.json"      = "https://iptv-org.github.io/api/streams.json"
  "channels_api.json" = "https://iptv-org.github.io/api/channels.json"
  "logos.json"        = "https://iptv-org.github.io/api/logos.json"
  "hls.min.js"        = "https://cdn.jsdelivr.net/npm/hls.js@1/dist/hls.min.js"
}
foreach ($name in $files.Keys) {
  Write-Host "downloading $name ..." -ForegroundColor Green
  Invoke-WebRequest -Uri $files[$name] -OutFile (Join-Path $here $name) -UseBasicParsing
}

# ORDER MATTERS. Do not reorder these three:
#   build_guide.py  -> writes the flat guide AS index.html, plus a CHANNELS.md that counts
#                      only the curated playlist
#   build_data.py   -> writes channels.json (the full set) and OVERWRITES CHANNELS.md with
#                      the real counts
#   build_player.py -> moves that flat index.html aside to guide.html, then writes the PLAYER
#                      as index.html from channels.json
# Run them out of order and you either ship the flat guide as the player, or the counts
# quietly drop back to the curated subset.
Write-Host "build_guide.py (flat guide -> index.html) ..." -ForegroundColor Green
& $py (Join-Path $here "build_guide.py")
Write-Host "build_data.py (channels.json + CHANNELS.md) ..." -ForegroundColor Green
& $py (Join-Path $here "build_data.py")
Write-Host "build_player.py (index.html player) ..." -ForegroundColor Green
& $py (Join-Path $here "build_player.py")

Write-Host "Done. Copy index.html, guide.html, hls.min.js and index.m3u to your web root." -ForegroundColor Green
