#!/usr/bin/env bash
set -euo pipefail

project_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$project_dir"

if command -v ffmpeg >/dev/null 2>&1; then
  ffmpeg -loglevel error -y -width 2400 -height 1500 \
    -i assets/images/emblem.svg -frames:v 1 -update 1 assets/images/emblem.png
  ffmpeg -loglevel error -y -width 1024 -height 1024 \
    -i assets/images/speaker.svg -frames:v 1 -update 1 assets/images/speaker.png
  ffmpeg -loglevel error -y -width 4000 -height 2250 \
    -i assets/images/SchlagDasBrautpaarLogo.svg -frames:v 1 -update 1 \
    assets/images/SchlagDasBrautpaarLogo.png
  ffmpeg -loglevel error -y -width 1280 -height 720 \
    -i assets/images/SchlagDasBrautpaarLogo.svg -frames:v 1 -update 1 \
    assets/images/Layout.PNG
fi

python3 tools/generate-slide-backgrounds.py
python3 tools/generate-obs-overlays.py
python3 tools/update-obs-layout.py
python3 tools/generate-audio.py
python3 tools/build-public-presentation.py
echo "Designassets, OBS-Overlays, Audio und PowerPoint-Vorlage wurden vollständig neu gebaut."
