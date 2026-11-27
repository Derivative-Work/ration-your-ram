"""S14, chorus end (brief: "The last stamp is torn out; the book is empty"), rendered (user, Nov 26).

The S11/S14 ration book (deliverables/props_2026-11-26) lies open on a table: rules on the left, the stamp page on the
right with seven stamps already gone and the black one, the slow half-gig, left. On the second "ration your RAM" it
peels up, curls, tears free and lifts out of frame; the camera settles on the empty book.

    blender -b --factory-startup --python scenes/blender/shots/s14.py -- [--frames 0,80] [--samples 64]
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import ryr_kit as R  # noqa: E402

SID = "S14"
a = R.args()
R.reset()
N = R.frames_of(SID)
s = R.setup(N, a)
peel = R.cue(SID, "ration your am", after_s=46.0)      # the second "ration your RAM"
gone = R.cue(SID, "ration your am", after_s=46.0, end=True)

R.world("#3a3128", 0.25)
R.table(mat=R.wood("table", "#8a5f3e", "#5e3d25", 3.0))
book = R.booklet("book", R.PROPS / "ration-book_1-outside.png", R.PROPS / "ration-book_2-inside.png",
                 loc=(0, 0, 0.0002), rot_z=math.radians(-4), holes=True, stamps=(7,))
book["hinge"].rotation_euler = (0, -math.pi + 0.035, 0)    # open, the cover resting a hair above the table
st = book["stamps"][7]
h, curl = st["hinge"], st["stamp"]

# The tear: the lower edge lifts and curls, catches, then the stamp tears free and lifts away up-frame.
R.key(h, "rotation_euler", peel - 2, 0.0, 0)
R.key(curl, 'modifiers["curl"].angle', peel - 2, 0.0)
R.key(h, "rotation_euler", peel + 12, -0.55, 0)
R.key(curl, 'modifiers["curl"].angle', peel + 12, 0.9)
R.key(h, "rotation_euler", peel + 20, -0.75, 0)
R.key(curl, 'modifiers["curl"].angle', peel + 20, 1.1)
loc0 = tuple(h.location)
R.key(h, "location", peel + 20, loc0)
R.key(h, "rotation_euler", peel + 20, 0.0, 1)
R.key(h, "rotation_euler", peel + 20, 0.0, 2)
R.key(h, "location", gone + 8, (loc0[0] + 0.05, loc0[1] + 0.32, loc0[2] + 0.30))
R.key(h, "rotation_euler", gone + 8, -1.6, 0)
R.key(h, "rotation_euler", gone + 8, 0.5, 1)
R.key(h, "rotation_euler", gone + 8, 0.4, 2)

# Light: a window key from upper left, a soft fill, a warm kicker from behind.
R.area("key", (-0.6, -0.3, 0.9), (0.05, 0.1, 0), 38, 0.8)
R.area("fill", (0.7, -0.6, 0.5), (0.05, 0.1, 0), 8, 1.2, "#ffe3c4")
R.area("rim", (0.3, 0.9, 0.4), (0.05, 0.1, 0), 14, 0.6, "#ffd2a0")

# Camera: the open book, pushing slowly in on the stamp page; it eases back a touch once the page is empty.
cam, tgt = R.camera("cam", (0.03, -0.20, 0.34), (0.03, 0.10, 0.0), 50, fstop=4.0)
R.key(cam, "location", 0, (0.02, -0.20, 0.36))
R.key(tgt, "location", 0, (0.02, 0.105, 0.0))
R.key(cam, "location", peel, (0.07, -0.13, 0.27))
R.key(tgt, "location", peel, (0.075, 0.095, 0.0))
R.key(cam, "location", N - 1, (0.05, -0.16, 0.31))
R.key(tgt, "location", N - 1, (0.045, 0.10, 0.0))
cam.data.dof.focus_object = None
cam.data.dof.focus_distance = 0.36
R.key(cam, "data.dof.focus_distance", 0, 0.40)
R.key(cam, "data.dof.focus_distance", peel, 0.30)
R.key(cam, "data.dof.focus_distance", N - 1, 0.34)

R.render(SID, a, "the last stamp torn out; the book empty")
