#!/bin/bash
# The retrained restoration model (M8y, step 15,000) and the song in music-deslop's audition tool, for the user's
# own blind A/B (production log 83). Only music-deslop's own commands (postfilter.eval.e2e, local branch ryr-yue2),
# with the release chain's settings: the same as its M6f release sweeps
# m6f_step0010000_t0_lp18_dp_cut1.5_sm0.333x5[_fb]. Touches the GPU, so run it through scripts/logged.py:
#
#   python3 scripts/logged.py --box new --label audition-sweeps -- 'bash scripts/audition_sweeps.sh'
#
# The two song tracks (take 4 and the user's rough mix of 2026-11-25) were added first with `e2e import`.
# Existing sweeps are never written to: M6f gets a new sweep (_ryr) for the song's two tracks only.
set -euo pipefail
cd ~/Code/music-deslop
E=".venv/bin/python -m postfilter.eval.e2e"
D=../music-deslop-data/e2e_eval
SONG="ration-your-ram-take-4 ration-your-ram-rough-mix"
OPT="--batch 4 --in-lowpass 18000 --model-opt energy_match=up noise_scale=0.0"
CHAIN="--max-cut 1.5 --smooth-oct 0.333 --smooth-frames 5"

# M8y over every active track: music-deslop's 13 and the song's 2.
$E sweep --ckpt $D/ckpts/m8y_step0015000.pt --name m8y_step0015000_t0_lp18 $OPT
# M6f, the released model, over the song's 2 (its sweeps of the other 13 already exist).
$E sweep --ckpt $D/ckpts/m6f_step0010000.pt --name m6f_step0010000_t0_lp18_ryr --only $SONG $OPT
for s in m8y_step0015000_t0_lp18 m6f_step0010000_t0_lp18_ryr; do
  $E depump $s $CHAIN --fallback 0.25 0.4   # the release chain
  $E depump $s $CHAIN                       # the same with the fallback off
done
echo "EXIT ok"
