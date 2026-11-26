#!/bin/bash
# M8ym's training data (user: "Try option 2": retrain differently, not longer; production log 93), with music-deslop's
# own tools on its local branch ryr-yue2. Touches the GPU, so run it through scripts/logged.py:
#
#   python3 scripts/logged.py --box new --label m8ym-data -- 'bash ~/Projects/ration-your-ram/scripts/m8ym_data.sh'
#
#  1. prepared_ace: ACE-Step-decoder round trips and latent-blur decodes of prepared_yue2's train segments (the clean
#     audio is shared through a symlink).
#  2. prepared_mix: prepared_yue2's rows (symlinks), then a generalisation pool for them (DAC / MP3 / AAC / Opus, and
#     VAE-then-codec chains through YuE2's decodes), then a copy of every train segment with its ACE-Step decodes.
# Every step resumes where it stopped; nothing existing is overwritten.
set -euo pipefail
cd ~/Code/music-deslop
export POSTFILTER_DATA=/home/antiai-aiclub/Code/music-deslop-data HF_HUB_OFFLINE=1
D=$POSTFILTER_DATA
PY=.venv/bin/python
if [ ! -e "$D/prepared_ace/manifest.jsonl" ]; then
  mkdir -p "$D/prepared_ace"
  ln -s ../prepared_yue2/train "$D/prepared_ace/train"
  grep '"split": "train"' "$D/prepared_yue2/manifest.jsonl" > "$D/prepared_ace/manifest.jsonl"
fi
echo "== ACE-Step round trips"; $PY -m postfilter.data.roundtrip --config postfilter/configs/data_ace.yaml
echo "== ACE-Step latent-blur decodes"; $PY -m postfilter.data.latent_blur --config postfilter/configs/data_ace.yaml --splits train --batch 16
[ -e "$D/prepared_mix/manifest.jsonl" ] || $PY -m postfilter.data.mix_roots base --a "$D/prepared_yue2" --out "$D/prepared_mix"
echo "== generalisation pool"; $PY -m postfilter.data.pool --config postfilter/configs/data_mix.yaml
grep -q -- '-ace"' "$D/prepared_mix/manifest.jsonl" || $PY -m postfilter.data.mix_roots add --b "$D/prepared_ace" --suffix=-ace --out "$D/prepared_mix"
echo "EXIT ok"
