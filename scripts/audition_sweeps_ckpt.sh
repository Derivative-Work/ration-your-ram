#!/bin/bash
# More checkpoints in music-deslop's audition tool, exactly as scripts/audition_sweeps.sh did M8y 15k (production log
# 83): music-deslop's own e2e sweep and depump, with the release chain's settings, with and without the fallback,
# over every active track (music-deslop's 13 and the song's 2). Touches the GPU, so run it through scripts/logged.py:
#
#   python3 scripts/logged.py --box new --label audition-sweeps -- 'bash scripts/audition_sweeps_ckpt.sh m8y2 35000 40000'
#
# Each checkpoint is copied to e2e_eval/ckpts/<run>_step<N>.pt first (the sweeps' convention). Existing sweeps are
# never written to: every sweep here is new.
set -euo pipefail
RUN=$1; shift
cd ~/Code/music-deslop
E=".venv/bin/python -m postfilter.eval.e2e"
D=../music-deslop-data
OPT="--batch 4 --in-lowpass 18000 --model-opt energy_match=up noise_scale=0.0"
CHAIN="--max-cut 1.5 --smooth-oct 0.333 --smooth-frames 5"
for n in "$@"; do
  s=$(printf "%07d" "$n"); name=${RUN}_step$s
  [ -e "$D/e2e_eval/sweeps/${name}_t0_lp18" ] && { echo "sweep ${name}_t0_lp18 exists; not touching it" >&2; exit 1; }
  [ -e "$D/e2e_eval/ckpts/$name.pt" ] || cp "$D/runs/$RUN/ckpt/step_$s.pt" "$D/e2e_eval/ckpts/$name.pt"
  $E sweep --ckpt "$D/e2e_eval/ckpts/$name.pt" --name "${name}_t0_lp18" $OPT
  $E depump "${name}_t0_lp18" $CHAIN --fallback 0.25 0.4   # the release chain
  $E depump "${name}_t0_lp18" $CHAIN                       # the same with the fallback off
done
echo "EXIT ok"
