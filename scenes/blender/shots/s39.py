"""S39, "And my machine is helping too" (137.86-146.40 s): a household gathered round the new box instead of the coal
stove beside it, warming their hands at it, silhouetted against its RGB (user, Nov 27: "Make a render for S39 too. Put
the PC next to a coal stove, with the PC visibly on and the stove visibly off. Find a suitable group of people from the
Ever Present/All Systems Operational kit and show them silhouetted, with the PC's RGB being the primary source of light
(it's okay if it has to be unrealistically bright)").

A dim room at night. A pot-belly coal stove stands cold, its door ajar on grey ash, no glow, its pipe up into the wall,
a coal scuttle beside it. Next to it, on a crate at stove height, the new box (ryr_box.pc_case): fans turning, its
memory's RGB going round the colour wheel on the song's clock (ryr_box.rgb_hues), and lighting the room far brighter
than a real one would. Four people from the figure library (ryr_people: 44, 1, 7 and 4, two men and two women, 1.50-1.69 m) stand round it, not the stove, hands held out to it. The camera is behind them, so they are silhouettes
against the glow, and it eases in. Colour (the final stretch is in Technicolor).

    blender -b --factory-startup --python scenes/blender/shots/s39.py -- [--frames 0,100,204] [--samples 64]
"""
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import ryr_kit as R  # noqa: E402
import ryr_band as B  # noqa: E402
import ryr_box as X  # noqa: E402
import ryr_people as P  # noqa: E402

SID = "S39"
a = R.args()
R.reset()
N = R.frames_of(SID)
s = R.setup(N, a)
T0 = R.timing(SID)["start"]
n = N

# ---------------------------------------------------------------- the room
R.world("#05070c", 0.05)
moon = bpy.data.lights.new("moon", "SUN")
moon.energy, moon.color = 0.10, R.lin("#8ea4d6")[:3]
mo = bpy.data.objects.new("moon", moon)
R.link(mo)
mo.rotation_euler = (math.radians(62), 0, math.radians(-55))
R.plane("floor", -3, -4, 3, 1.0, R.wood("floor", "#4a3020", "#2a1a10", 3.0, 0.85, 0.0), z=0.0)
wall = R.plaster("wall", "#4b4338")
R.mesh("wall.back", [(-3, 0.70, 0), (3, 0.70, 0), (3, 0.70, 2.8), (-3, 0.70, 2.8)], [(0, 1, 2, 3)], wall)
R.mesh("wall.left", [(-1.9, -4, 0), (-1.9, 0.70, 0), (-1.9, 0.70, 2.8), (-1.9, -4, 2.8)], [(0, 1, 2, 3)], wall)
R.box("skirting", (6, 0.02, 0.12), (0, 0.69, 0.06), R.principled("skirt", "#2a2018", 0.6))

# ---------------------------------------------------------------- the stove: cast iron, cold


def lathe_z(name, prof, mat, loc, segs=48):
    """Revolve [(z, r)] about Z."""
    verts, faces = [], []
    for z, r in prof:
        for j in range(segs):
            t = 2 * math.pi * j / segs
            verts.append((r * math.cos(t), r * math.sin(t), z))
    for i in range(len(prof) - 1):
        for j in range(segs):
            a_, b_ = i * segs + j, i * segs + (j + 1) % segs
            faces.append((a_, b_, b_ + segs, a_ + segs))
    o = R.mesh(name, verts, faces, mat, loc=loc)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


iron = R.principled("iron", "#23221f", 0.55, 0.55)
SX, SY = -0.98, 0.10
lathe_z("stove.body", [(0.13, 0.0), (0.13, 0.17), (0.20, 0.21), (0.32, 0.255), (0.44, 0.262), (0.56, 0.24),
                       (0.66, 0.20), (0.72, 0.19), (0.74, 0.21), (0.78, 0.21), (0.80, 0.17), (0.86, 0.10),
                       (0.88, 0.065), (0.88, 0.0)], iron, (SX, SY, 0))
lathe_z("stove.base", [(0.10, 0.0), (0.10, 0.23), (0.13, 0.23), (0.13, 0.0)], iron, (SX, SY, 0))
for k in range(3):
    t = 2 * math.pi * k / 3 + math.pi / 6
    B.tube(f"stove.leg{k}", [(SX + 0.18 * math.cos(t), SY + 0.18 * math.sin(t), 0.11),
                             (SX + 0.22 * math.cos(t), SY + 0.22 * math.sin(t), 0.05),
                             (SX + 0.25 * math.cos(t), SY + 0.25 * math.sin(t), 0.0)], 0.018, iron)
# the fire door, ajar on cold grey ash: no glow
dz = 0.30
R.box("stove.mouth", (0.16, 0.02, 0.14), (SX, SY - 0.245, dz), R.principled("mouth", "#060606", 0.9))
R.box("stove.ash", (0.15, 0.06, 0.04), (SX, SY - 0.22, dz - 0.05), R.principled("ash", "#8c8780", 0.95))
hinge = R.empty("stove.hinge", (SX - 0.09, SY - 0.262, dz))
door = R.box("stove.door", (0.18, 0.015, 0.16), (0.09, 0.0, 0.0), iron, hinge, bevel=0.004)
for k in range(4):
    R.box(f"stove.vent{k}", (0.02, 0.006, 0.08), (0.04 + k * 0.03, -0.01, 0.0), R.principled("vent", "#0a0a0a", 0.8), hinge)
hinge.rotation_euler = (0, 0, math.radians(-55))
# the pipe, up and into the wall
pipe = R.principled("pipe", "#1c1b19", 0.45, 0.6)
B.tube("stove.pipe", [(SX, SY, 0.86), (SX, SY, 1.85), (SX, SY + 0.05, 2.05), (SX, 0.70, 2.10)], 0.062, pipe, n=8)
B.cyl("stove.damper", 0.068, 0.025, (SX, SY, 1.20), iron)
# a coal scuttle with a few lumps in it
lathe_z("scuttle", [(0.0, 0.0), (0.0, 0.14), (0.26, 0.16), (0.27, 0.165), (0.27, 0.155), (0.02, 0.135), (0.02, 0.0)],
        R.principled("scuttle", "#2c2b29", 0.4, 0.7), (-1.45, -0.05, 0))
coal = R.principled("coal", "#0b0b0b", 0.25, 0.1)
rng = np.random.default_rng(39)
for k in range(9):
    r_ = 0.035 + 0.02 * rng.random()
    lump = R.K.mesh_obj(f"coal{k}", bpy.ops.mesh.primitive_ico_sphere_add, coal, None, subdivisions=1, radius=r_,
                     location=(-1.45 + (rng.random() - 0.5) * 0.18, -0.05 + (rng.random() - 0.5) * 0.18, 0.24 + 0.03 * rng.random()))
    lump.scale = (1.0, 0.8 + 0.3 * rng.random(), 0.7 + 0.3 * rng.random())

# ---------------------------------------------------------------- the new box, on a crate beside the stove, on
PX, PY = 0.30, 0.10
R.box("crate", (0.55, 0.42, 0.34), (PX, PY, 0.17), R.wood("crate", "#7a5a3a", "#4a3420", 7.0, 0.7, 0.0), bevel=0.006)
box = X.pc_case("box", (PX, PY, 0.34), math.radians(90))     # its glass side to the room
bpy.context.view_layer.update()
for rot in box["fans"]:
    X.spin(rot, np.full(n, 0.40))
for rot in box["gpu_fans"]:
    X.spin(rot, np.full(n, 0.36))
hue = X.rgb_hues(n, T0)
X.key_rgb(box, hue, np.full(n, 22.0), np.full(n, 45.0))      # bright inside, so the box reads as on
B.key_array(box["inner"], "energy", np.full(n, 18.0))
# The RGB as the room's light, far brighter than real (allowed): a broad panel at the glass side throwing the colour
# onto the people's fronts and the room, a second up the wall behind, and a third catching the stove's near side; all keyed
# round the wheel with the memory.
glows = []
for nm, loc, aim_at, w, size in (("rgb.front", (PX, PY - 0.20, 0.62), (PX, -1.5, 1.0), 260.0, 0.45),
                                 ("rgb.up", (PX, PY + 0.30, 0.95), (PX, 0.70, 2.4), 120.0, 0.5),
                                 ("rgb.side", (PX - 0.32, PY - 0.05, 0.62), (SX, SY - 0.1, 0.45), 70.0, 0.3)):
    ld = bpy.data.lights.new(nm, "AREA")
    ld.size = size
    ld.specular_factor = 0.0          # no bright shapes of the lights mirrored in the floor
    lo = bpy.data.objects.new(nm, ld)
    R.link(lo)
    lo.location = loc
    R.aim(lo, aim_at)
    for f in range(n):
        ld.color = X.hue_rgb(hue[f], 0.85)
        ld.keyframe_insert("color", frame=f)
    ld.energy = w
    glows.append(ld)

# a faint cool light from a window off to the left, so the cold stove can be seen
R.area("window", (-2.2, -0.9, 1.6), (SX, SY, 0.5), 60, 0.8, "#9fb4e0")

# ---------------------------------------------------------------- the household, round the box, hands out to it
# two in front either side of it, the middle left open so the box glows between them; one side-on at the left, one
# further back at the right, where the camera can see past the front pair to them.
# Heights from the library's own measures (user, Nov 27: "check the family, particularly for intersecting hands and
# height differences"): 44 (a man in a suit, 1.69 m) in place of 6 (2.17 m, far taller than the rest), 4 (1.69 m),
# 1 (1.62 m), 7 (1.50 m), the shorter two in front. Each holds their hands out over their own side of the box, palms
# down and turned a little in, 20 cm apart and splayed, thumbs in, at a height set by their own shoulders: no one's hands meet
# their own or anyone else's (checked on the mesh, scenes/blender/tools/hands_check.py).
WHO = [(44, 176, 0.68, 0.30), (1, -120, 0.66, 0.28), (7, -60, 0.66, 0.28), (4, 10, 0.82, 0.34)]
# person, angle round the box (degrees), distance from it, how far ahead of their feet they hold their palms (m)
P.load([w[0] for w in WHO])
people = []
for who, ang, rad, reach in WHO:
    t = math.radians(ang)
    loc = Vector((PX + rad * math.cos(t), PY + rad * math.sin(t), 0.0))
    rot = math.atan2(PY - loc.y, PX - loc.x) + math.pi / 2           # as ryr_people.person() turns them
    inv = (Matrix.Translation(loc) @ Matrix.Rotation(rot, 4, "Z")).inverted()
    tang = Vector((-math.sin(t), math.cos(t), 0.0))
    hz = max(P.shoulder_z(who) - 0.29, 0.98)                          # a little above elbow height, over the box
    hc = Vector((PX + (rad - reach) * math.cos(t), PY + (rad - reach) * math.sin(t), hz))
    a_, b_ = inv @ (hc + tang * 0.10), inv @ (hc - tang * 0.10)
    tg = {"Left": a_, "Right": b_} if a_.x > b_.x else {"Left": b_, "Right": a_}   # the figure's left is its +X
    coll = P.variant(who, "warm", 0.5, targets=tg)
    people.append(P.person(f"person{who}", coll, tuple(loc), (PX, PY, 0.70)))
P.finish()
# a little life: each sways and breathes at their own pace (All Systems Operational's idle, small)
for k, e in enumerate(people):
    ph = 1.3 * k
    base = e.rotation_euler.z
    B.key_array(e, "rotation_euler", [base + 0.018 * math.sin(2 * math.pi * f / (110 + 17 * k) + ph) for f in range(n)], index=2)
    B.key_array(e, "location", [0.004 * math.sin(2 * math.pi * f / (88 + 9 * k) + ph) for f in range(n)], index=2)

# ---------------------------------------------------------------- camera: behind them, easing in
cam, tgt = R.camera("cam", (0.20, -3.90, 1.70), (0.05, 0.10, 0.80), 35, fstop=5.6)
cam.data.dof.focus_object = None
u_ = np.array([0.5 - 0.5 * math.cos(math.pi * f / (n - 1)) for f in range(n)])
B.key_array(cam, "location", 0.20 - 0.05 * u_, index=0)
B.key_array(cam, "location", -3.90 + 0.75 * u_, index=1)
B.key_array(cam, "location", 1.70 - 0.12 * u_, index=2)
B.key_array(cam.data, "dof.focus_distance", 3.6 - 0.75 * u_)

R.render(SID, a, "a household warms their hands at the new box beside a cold coal stove, silhouetted against its RGB")
