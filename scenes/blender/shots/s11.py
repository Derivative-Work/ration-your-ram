"""S11, the first chorus, "Ration your RAM, darling" (brief: "A printed ration book with stamps in gigabytes; one stamp
torn out"), rendered (user, Nov 26: "S11: render this one too").

The S11/S14 ration book (deliverables/props_2026-11-26) lies open on the same table as S14, full: rules on the left,
the stamp page on the right with all eight stamps (seven 512 MB, and the black one, the slow half-gig). The
newspaper from S10 covers the shot's first 2 s (Animatic.jsx PAPER_HOLD); after it clears, the camera eases in on the
stamp page, and on the second "ration your RAM" one stamp (2, the printables' order: second row, by the spine) peels up, curls, tears
free and lifts out of frame, leaving its hole. S14 picks up the same book with seven holes.

    blender -b --factory-startup --python scenes/blender/shots/s11.py -- [--frames 50,80,115] [--samples 64]
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import ryr_kit as R  # noqa: E402

SID = "S11"
TORN = 2                                               # mid-page, so the tear stays in frame
a = R.args()
R.reset()
N = R.frames_of(SID)
s = R.setup(N, a)
peel = R.cue(SID, "ration your am", after_s=32.0)      # the second "ration your RAM"
gone = R.cue(SID, "ration your am", after_s=32.0, end=True)
clear = 48                                             # the newspaper's hold (Animatic.jsx PAPER_HOLD)

R.world("#3a3128", 0.25)
R.table(mat=R.wood("table", "#8a5f3e", "#5e3d25", 3.0))   # S14's table
book = R.booklet("book", R.PROPS / "ration-book_1-outside.png", R.PROPS / "ration-book_2-inside.png",
                 loc=(0, 0, 0.0002), rot_z=math.radians(-4), holes=True, stamps=tuple(range(8)))
book["hinge"].rotation_euler = (0, -math.pi + 0.035, 0)    # open, the cover resting a hair above the table
h, curl = book["stamps"][TORN]["hinge"], book["stamps"][TORN]["stamp"]

# The tear, as S14's: the lower edge lifts and curls, catches, then the stamp tears free and lifts away up-frame.
# It has less time than S14's (the shot ends on "RAM"), so it leaves faster.
R.key(h, "rotation_euler", peel - 2, 0.0, 0)
R.key(curl, 'modifiers["curl"].angle', peel - 2, 0.0)
R.key(h, "rotation_euler", peel + 10, -0.55, 0)
R.key(curl, 'modifiers["curl"].angle', peel + 10, 0.9)
R.key(h, "rotation_euler", peel + 17, -0.75, 0)
R.key(curl, 'modifiers["curl"].angle', peel + 17, 1.1)
loc0 = tuple(h.location)
R.key(h, "location", peel + 17, loc0)
R.key(h, "rotation_euler", peel + 17, 0.0, 1)
R.key(h, "rotation_euler", peel + 17, 0.0, 2)
R.key(h, "location", gone + 2, (loc0[0] + 0.05, loc0[1] + 0.30, loc0[2] + 0.30))
R.key(h, "rotation_euler", gone + 2, -1.6, 0)
R.key(h, "rotation_euler", gone + 2, 0.5, 1)
R.key(h, "rotation_euler", gone + 2, 0.4, 2)

# S14's light.
R.area("key", (-0.6, -0.3, 0.9), (0.05, 0.1, 0), 38, 0.8)
R.area("fill", (0.7, -0.6, 0.5), (0.05, 0.1, 0), 8, 1.2, "#ffe3c4")
R.area("rim", (0.3, 0.9, 0.4), (0.05, 0.1, 0), 14, 0.6, "#ffd2a0")

# Camera: the whole open book as the paper clears, easing in on the stamp page by the tear, holding there.
cam, tgt = R.camera("cam", (0.0, -0.26, 0.44), (0.0, 0.105, 0.0), 50, fstop=5.6)
R.key(cam, "location", 0, (-0.005, -0.27, 0.46))
R.key(tgt, "location", 0, (0.0, 0.105, 0.0))
R.key(cam, "location", clear, (0.0, -0.26, 0.45))
R.key(tgt, "location", clear, (0.005, 0.105, 0.0))
R.key(cam, "location", peel, (0.055, -0.15, 0.32))
R.key(tgt, "location", peel, (0.065, 0.10, 0.0))
R.key(cam, "location", N - 1, (0.06, -0.14, 0.31))
R.key(tgt, "location", N - 1, (0.068, 0.105, 0.0))
cam.data.dof.focus_object = None
R.key(cam, "data.dof.focus_distance", 0, 0.55)
R.key(cam, "data.dof.focus_distance", clear, 0.54)
R.key(cam, "data.dof.focus_distance", peel, 0.37)
R.key(cam, "data.dof.focus_distance", N - 1, 0.35)

R.render(SID, a, "the ration book, full; one stamp torn out")
