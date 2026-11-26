#!/usr/bin/env python3
"""Where Verse 4A (Act 3, branch A) could be cut out of the user's rough mix, measured, not decided: the bar grid,
the chords either side from version A's score, each stem's level by bar at both joins, and the gaps in the tag's
voice-over around its branch-A line. For the production log; the cut, if any, is the user's, in their mix. CPU only.

    ~/Code/music-deslop/.venv/bin/python -I scripts/act3_cut_check.py

Writes analysis/act3_cut/<YYYYmmdd-HHMMSS>/cut.json and prints it.
"""
import json
import re
import time
from pathlib import Path

import numpy as np
import soundfile as sf

REPO = Path(__file__).resolve().parent.parent
MIX = REPO / "audio/mix/rough_2026-11-25"
SCORE = REPO / "runs/new/song/20261125-135443-edit/score-1_seed-435847401/score.abc"
BAR = 60 / 102 * 2 * (203.36 / 205.88)   # as build_timeline.py: a 2/4 bar at the take's measured average tempo
OFF = 0.046   # bar 0's downbeat in the mix: the beat grid fitted to the Instrumental stem's onsets (-0.535 s or
              # +0.046 s, one beat apart); +0.046 puts Verse 4A's sung pickup ("The") on bar 108's last sixteenth
FIRST, LAST = 109, 141   # Verse 4A's bars in version A's score (production log 55); the Final Chorus starts at 142


def score_chords():
    voice, bars = None, []
    for line in open(SCORE):
        if line.startswith("V:"):
            voice = line.split()[1]
        elif voice == "Vocal" and "|" in line and not line.startswith("%"):
            bars += [b for b in line.rstrip("\n").split("|") if b.strip()]
    return bars


def db(x):
    return round(float(10 * np.log10(np.mean(x**2) + 1e-20)), 1)


def main():
    st = {n: sf.read(MIX / p, dtype="float32", always_2d=True) for n, p in
          (("mix", "ration-your-ram.wav"), ("Instrumental", "stems/Instrumental.aif"), ("Sung", "stems/Sung.aif"),
           ("Spoken", "stems/Spoken.aif"))}
    sr = st["mix"][1]
    st = {n: x.mean(1) for n, (x, _) in st.items()}
    seg = lambda n, a, b: st[n][int(a * sr):int(b * sr)]
    bars = score_chords()
    t = lambda i: round(i * BAR + OFF, 3)
    joins = {}
    for name, rng in (("into Verse 4A", range(FIRST - 3, FIRST + 2)), ("into the Final Chorus", range(LAST - 2, LAST + 3))):
        joins[name] = [{"bar": i, "start_s": t(i), "chords": re.findall(r'"([^"]+)"', bars[i]), "vocal": bars[i],
                        **{n: db(seg(n, t(i), t(i + 1))) for n in ("Instrumental", "Sung", "mix")}} for i in rng]
    # the Spoken stem's quiet runs (20 ms windows under -60 dBFS) across the tag's first three lines
    w, a0, quiet = 0.02, 188.0, []
    for k in range(int(8.0 / w)):
        if db(seg("Spoken", a0 + k * w, a0 + (k + 1) * w)) < -60:
            s = round(a0 + k * w, 2)
            if quiet and s - quiet[-1][1] < w * 1.5:
                quiet[-1][1] = round(s + w, 2)
            else:
                quiet.append([s, round(s + w, 2)])
    out = {"method": __doc__.split("\n\n")[0], "bar_s": round(BAR, 5), "bar0_s": OFF,
           "cut": {"bars": [FIRST, LAST], "from_s": t(FIRST), "to_s": t(LAST + 1), "length_s": round((LAST - FIRST + 1) * BAR, 3),
                   "song_after_s": round(203.405 - (LAST - FIRST + 1) * BAR, 3)},
           "joins": joins, "tag_spoken_gaps_s": [q for q in quiet if q[1] - q[0] >= 0.06]}
    run = REPO / "analysis/act3_cut" / time.strftime("%Y%m%d-%H%M%S")
    run.mkdir(parents=True)
    (run / "cut.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    print(f"-> {run.relative_to(REPO)}/cut.json")


if __name__ == "__main__":
    main()
