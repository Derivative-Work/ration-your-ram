#!/usr/bin/env bash
# Old-box intro bring-up: lengthen the intro until Whisper hears the line.
# User, 2026-11-05: "try iterating until you can actually hear it with whisper or similar".
# For each duration, up to 4 runs (random seeds) through gen.py; stop at the first take with span WER <= 0.10.
# Each duration change is committed and pulled on kepler (gen.py checks song.toml's hash there).
set -euo pipefail
cd "$(dirname "$0")/.."
QUOTE="try iterating until you can actually hear it with whisper or similar"
TRAILER=$'\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01U1tVYn2Z7wTcFCzMBZznj1'
for dur in ${DURATIONS:-20 30 45 60}; do
  sed -i -E "/^lyrics = \"\"\"Attention, home builders!/{n;s/^duration = [0-9]+ /duration = $dur /}" config/song.toml
  grep -n '^duration' config/song.toml | head -1
  git add config/song.toml
  git commit -qm "Intro duration $dur s (Whisper iteration)$TRAILER" && git push -q
  ssh kepler 'cd ~/Projects/ration-your-ram && git pull -q'
  for i in 1 2 3 4; do
    echo "=== duration $dur s, run $i/4"
    scripts/gen.py --runs-dir runs_bringup run old intro --env ACESTEP_FP32_LYRIC_ENCODER=1 \
      --user-approved "$QUOTE (intro $dur s, run $i/4; patches 01-04, fp32 lyric encoder)" 2>&1 | tail -5
    rd=$(ls -d runs_bringup/old/intro/2026* | tail -1)
    .venv/bin/python -I scripts/intelligibility.py "$rd" 2>&1 | grep -v -i warning | tee "$rd/../.last_score"
    span=$(python3 -c "import json,glob;print(min(json.load(open(f))['span_wer'] for f in glob.glob('$rd/whisper_*.json')))")
    if python3 -c "import sys;sys.exit(0 if $span <= 0.10 else 1)"; then
      echo "PASS $rd span $span"; rm -f "$rd/../.last_score"; exit 0
    fi
  done
done
rm -f runs_bringup/old/intro/.last_score
echo "NO PASS"
