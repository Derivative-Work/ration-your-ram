#!/usr/bin/env bash
# Encode a rendered shot's frames (renders/<SHOT>/<run>/frames/NNNN.png, scenes/blender) to <run>/<SHOT>.mp4 at the
# timeline's 24 fps, near-lossless H.264, and hard-link it to video/public/renders/<SHOT>.mp4 for the animatic.
# CPU only (libx264).   Usage: scripts/encode_render.sh renders/S14/20261126-192251
set -euo pipefail
cd "$(dirname "$0")/.."
run=${1%/}; shot=$(basename "$(dirname "$run")")
n=$(ls "$run/frames" | wc -l)
ffmpeg -loglevel error -y -framerate 24 -i "$run/frames/%04d.png" -c:v libx264 -preset slow -crf 12 -pix_fmt yuv420p \
  -movflags +faststart "$run/$shot.mp4"
mkdir -p video/public/renders
ln -f "$run/$shot.mp4" "video/public/renders/$shot.mp4"
echo "$shot: $n frames -> $run/$shot.mp4 ($(du -h "$run/$shot.mp4" | cut -f1)), linked to video/public/renders/$shot.mp4"
