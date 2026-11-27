"""S18, "like it's 1944" (brief: the scrap-drive bin marked "For the data centers": DDR4 sticks go in, and are
snatched straight back out: DDR4 isn't scrap this year), rendered (user, Nov 26: "instead of a hand snatching the
stick, make it the probes from Sandbox and Not Yet; make prop models that suit rendering rather than printing").

Two DDR4 sticks drop into the crate (its label is the S18 printable, deliverables/props_2026-11-26). Two probes swoop
in, Sandbox Rhapsody's (amber LED) and Not Yet's (standby green), each grabs a stick, rises over the rim, looks at us,
and zips off with it. The sticks and the scrap already in the bin are render models (ryr_kit.dimm: the printable
models' outlines with real board, gold and chip materials, JEDEC contact pitch).

    blender -b --factory-startup --python scenes/blender/shots/s18.py -- [--frames 0,24,36] [--samples 64]
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import ryr_kit as R  # noqa: E402

SID = "S18"
a = R.args()
R.reset()
N = R.frames_of(SID)
s = R.setup(N, a)
R.world("#3a3128", 0.3)

R.table("floor", (4, 4), mat=R.wood("floor", "#7d573a", "#4a301c", 2.0, 0.55, 0.1))
wall = R.plane("wall", -2, -1, 2, 1, R.plaster("wall", "#cfc2a3"))
wall.rotation_euler = (math.pi / 2, 0, 0)
wall.location = (0, 0.55, 1.0)

W, D, H = 0.36, 0.26, 0.28
crate, label = R.crate("bin", (0, 0, 0), 0.0, W, D, H)
HEAP = 0.19
R.box("heap", (W - 0.04, D - 0.04, HEAP - 0.03), (0, 0, 0.03 + (HEAP - 0.03) / 2), R.principled("heap", "#2b2620", 0.85), crate)
R.scrap_fill(crate, W - 0.03, D - 0.04, HEAP + 0.004)

# The two DDR4 sticks: each falls in (free fall from above the frame), lands flat on the heap, and is swapped at the
# grab for its twin in the probe's hold.
G = 9.81
FALL = 9                                   # frames to land
LAND = [(-0.075, -0.035, HEAP + 0.022), (0.07, 0.02, HEAP + 0.026)]
SPIN = [0.5, -0.35]
HOLD = (0.0, 0.0, -0.052)                  # a held stick, below the probe's sphere between its pincers
GRAB = 19


def vis(o, frame, shown):
    for prop in ("hide_render", "hide_viewport"):
        R.key(o, prop, frame, not shown, interp="CONSTANT")
    for c in o.children_recursive:
        for prop in ("hide_render", "hide_viewport"):
            R.key(c, prop, frame, not shown, interp="CONSTANT")


falling = []
for i, (x, y, z) in enumerate(LAND):
    st = R.dimm(f"ddr4_{i}", "ddr4", (x, y, z), (math.pi / 2, 0, SPIN[i]))
    drop = 0.5 * G * (FALL / R.FPS) ** 2
    for f in range(0, FALL + 1):
        t = (FALL - f) / R.FPS
        R.key(st, "location", f, (x - 0.02 * (FALL - f) / FALL * (1 if i else -1), y, z + 0.5 * G * t * t), interp="LINEAR")
        R.key(st, "rotation_euler", f, (math.pi / 2 + 0.9 * (FALL - f) / FALL, 0.4 * (FALL - f) / FALL * (1 if i else -1), SPIN[i]),
              interp="LINEAR")
    R.key(st, "location", FALL + 2, (x, y, z + 0.008))
    R.key(st, "location", FALL + 4, (x, y, z))
    vis(st, 0, True)
    vis(st, GRAB, False)
    falling.append(st)

probes = []
for i, (role, side) in enumerate((("amber", -1), ("standby", 1))):
    p = R.probe(f"probe_{role}", role)
    held = R.dimm(f"held_{i}", "ddr4", HOLD, (math.pi / 2, 0, 0), parent=p)
    vis(held, 0, False)
    vis(held, GRAB, True)
    x, y, z = LAND[i]
    at = (x, y, z - HOLD[2])
    path = [(0, (side * 0.75, 0.15, 0.95)), (9, (side * 0.6, 0.12, 0.85)), (GRAB - 2, (x, y, at[2] + 0.02)), (GRAB, at),
            (GRAB + 2, at), (27, (x * 0.8, y - 0.03, 0.40)), (31, (x * 0.8, y - 0.035, 0.405)),
            (N - 1, (side * 0.95, -0.15, 0.62))]
    for f, loc in path:
        R.key(p, "location", f, loc)
    # the body's heading: spun round to the bin on the way in, facing us at the top, banking out
    R.key(p, "rotation_euler", 0, (0.0, side * 0.5, SPIN[i] + side * 0.6))
    R.key(p, "rotation_euler", GRAB - 2, (0.0, 0.0, SPIN[i]))
    R.key(p, "rotation_euler", GRAB + 2, (0.0, 0.0, SPIN[i]))
    R.key(p, "rotation_euler", 27, (-0.1, 0.0, side * -0.15))
    R.key(p, "rotation_euler", 31, (-0.12, 0.0, side * -0.2))
    R.key(p, "rotation_euler", N - 1, (0.0, side * -0.7, side * -0.6))
    for arm in ("arm_l", "arm_r"):
        R.keyprop(p, arm, 0, 0.3)
        R.keyprop(p, arm, GRAB - 3, 1.0)
        R.keyprop(p, arm, GRAB + 1, 0.35)
    R.keyprop(p, "led", 0, 1.0)
    R.keyprop(p, "led", 27, 1.0)
    R.keyprop(p, "led", 29, 0.25)    # a blink at us
    R.keyprop(p, "led", 31, 1.0)
    probes.append(p)

R.area("key", (-0.6, -0.6, 1.1), (0, 0, 0.2), 70, 0.8)
R.area("fill", (0.8, -0.7, 0.6), (0, 0, 0.2), 14, 1.2, "#ffe3c4")
R.area("rim", (0.3, 0.6, 0.9), (0, 0, 0.3), 40, 0.6, "#ffd2a0")
R.area("chrome_card", (0.0, -1.2, 0.9), (0, 0, 0.3), 10, 1.5, "#fff6e8")   # something bright for the chrome to reflect

cam, tgt = R.camera("cam", (0.04, -0.66, 0.56), (0.0, 0.0, 0.23), 50, fstop=5.6)
cam.data.dof.focus_object = None
cam.data.dof.focus_distance = 0.72
R.key(cam, "location", 0, (0.05, -0.68, 0.58))
R.key(cam, "location", N - 1, (0.03, -0.62, 0.55))

R.render(SID, a, "DDR4 into the scrap bin, and the two probes snatch it straight back out")
