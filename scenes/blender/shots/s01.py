"""S01, under S03's countdown (0-4.24 s): a band of the series' probes plays the fanfare in front of the posters (user,
Nov 27: "For the intro scene (at the countdown), use the techniques from Sandbox and All Systems Operational to
animate a "band" of probes with the posters behind them").

A wooden bandstand against a plaster wall dressed with the three posters (deliverables/props_2026-11-26, as printed):
"Loose tabs sink ships", "Ration your RAM" and "Your memory is needed at the front". On it, four probes, each playing
its own part from the music map (scripts/music_map.py; scenes/blender/lib/ryr_band.py says what each technique is and
where it comes from):
  - drums (right): the kick, the snare figure and the cymbal, sticks struck onto the heads on each hit's frame;
  - upright bass (left): the left hand stopping each note on the neck, the right hand plucking on the onset, the
    plucked string ringing;
  - trombone and trumpet (centre, turned outwards so the countdown's centre stays clear): horns lowered while the
    drums play alone, raised for the brass's entrance at 1.86 s, pistons and slide following the brass line, the
    probes' "sing" (lift, lens up, halo) breathing with the brass.
Each player's light comes up as the part comes in; the camera eases in and bumps on the main kicks.

    blender -b --factory-startup --python scenes/blender/shots/s01.py -- [--frames 0,40,80] [--samples 64]
"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import ryr_kit as R  # noqa: E402
import ryr_band as B  # noqa: E402

SID = "S01"
a = R.args()
R.reset()
N = R.frames_of(SID)
s = R.setup(N, a)

# ---------------------------------------------------------------- the set, the band, the light (ryr_band)
B.bandstand()
band = B.band(N, raise_s=(1.05, 1.55), drums_from_start=True)
B.stage_lights(band, N)

# ---------------------------------------------------------------- camera: eases in; bumps on the main kicks
n = N
cam, tgt = R.camera("cam", (0.0, -0.60, 0.150), (0.0, 0.06, 0.168), 40, fstop=11)
bump = B.kick_bumps(band, n)
u = np.array([0.5 - 0.5 * math.cos(math.pi * f / (n - 1)) for f in range(n)])
B.key_array(cam, "location", 0.0 * u, index=0)
B.key_array(cam, "location", -0.60 + 0.07 * u, index=1)
B.key_array(cam, "location", 0.150 - 0.006 * u + 0.0012 * bump, index=2)
B.key_array(tgt, "location", 0.168 - 0.006 * u, index=2)

# ---------------------------------------------------------------- arms
B.solve(band, n)
R.render(SID, a, "a probe band (drums, upright bass, trombone, trumpet) plays the fanfare before the three posters")
