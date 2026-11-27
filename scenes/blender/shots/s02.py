"""S02, the insert in S16 (brief: "the real GTX 970 settlement check pinned to the corkboard like a war bond, under
'Loose tabs sink ships'"), rendered (user, Nov 26: "make a mockup of the check, I can't find mine").

The check is a mockup (video/src/props/Props.jsx TexCheck: the settlement's $30 from config/claims.json, no date,
check number, bank or account numbers, an anonymous payee). It hangs from one red pin on a corkboard, under the S01
poster "Loose tabs sink ships" (deliverables/props_2026-11-26). The whole poster and the check stay in frame as the
camera eases in across the window (S16, "I learned to count my blocks" to the shot's end).

    blender -b --factory-startup --python scenes/blender/shots/s02.py -- [--frames 0,44] [--samples 64]
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import ryr_kit as R  # noqa: E402

SID = "S02"
a = R.args()
R.reset()
N = R.frames_of(SID)
s = R.setup(N, a)
R.world("#3a3128", 0.25)

up = (math.pi / 2, 0, 0)   # a plane in x-y stood up on the wall, facing -y
wall = R.plane("wall", -2, -1, 2, 1, R.plaster("wall", "#d3c6a8"), parent=None)
wall.rotation_euler = up
wall.location = (0, 0.0, 1.3)
frame_wood = R.wood("frame", "#6f4a2c", "#3f2816", 6.0, 0.5, 0.3)
BW, BH, Z = 0.90, 0.60, 1.30
R.box("cork", (BW, 0.012, BH), (0, -0.006, Z), R.cork())
for nm, size, loc in (("top", (BW + 0.06, 0.025, 0.03), (0, -0.0125, Z + BH / 2 + 0.015)),
                      ("bottom", (BW + 0.06, 0.025, 0.03), (0, -0.0125, Z - BH / 2 - 0.015)),
                      ("left", (0.03, 0.025, BH), (-BW / 2 - 0.015, -0.0125, Z)),
                      ("right", (0.03, 0.025, BH), (BW / 2 + 0.015, -0.0125, Z))):
    R.box(f"frame_{nm}", size, loc, frame_wood, bevel=0.003)

red = R.principled("pin_red", "#b3261e", 0.25, coat=0.8)
steel = R.principled("pin_steel", "#b8b8b8", 0.2, metal=1.0)


def pin(name, x, z, y=-0.0125):
    head = R.cylinder(f"{name}.head", 0.0045, 0.008, (x, y - 0.006, z), red, rot=up, verts=32)
    R.cylinder(f"{name}.flange", 0.0065, 0.0015, (x, y - 0.0015, z), red, rot=up, verts=32)
    R.cylinder(f"{name}.shaft", 0.0006, 0.004, (x, y, z), steel, rot=up, verts=12)
    return head


def paper(name, mat, w, h, cx, cz, rot_deg, bend=0.0, y=-0.0124):
    o = R.plane(name, -w / 2, -h / 2, w / 2, h / 2, mat, cuts=16)
    o.rotation_euler = (math.pi / 2, math.radians(rot_deg), 0)
    o.location = (cx, y, cz)
    if bend:
        md = o.modifiers.new("curl", "SIMPLE_DEFORM")
        md.deform_method = "BEND"
        md.deform_axis = "Y"
        md.angle = bend
    return o


IN = R.IN
poster = paper("poster", R.image_mat("poster", R.PROPS / "poster_loose-tabs-sink-ships.png", 0.8), 8.5 * IN, 11 * IN,
               -0.13, Z + 0.12, 1.5, 0.05)
pin("pin_p1", -0.13 - 0.095, Z + 0.12 + 0.125)
pin("pin_p2", -0.13 + 0.095, Z + 0.12 + 0.128)
cw, ch = 8.5 * IN, 3.5 * IN
check_z = Z - 0.075   # close under the poster, so both sit above the lyric captions (was Z - 0.115)
chk = paper("check", R.image_mat("check", R.TEX / "check.png", 0.7), cw, ch, -0.10, check_z, -2.5, 0.18, y=-0.0135)
pin("pin_c", -0.10 + 0.002, check_z + ch / 2 - 0.009, y=-0.0135)
# other notices on the board, plain card, so it reads as a working board (moved in from the edge, Nov 26, to sit in
# the wider frame)
paper("card1", R.principled("card1", "#e8dcc0", 0.85), 0.127, 0.076, 0.115, Z + 0.17, 4.0, 0.08)
pin("pin_k1", 0.115, Z + 0.17 + 0.03)
paper("card2", R.principled("card2", "#d8c39a", 0.85), 0.10, 0.15, 0.11, Z - 0.06, -3.0, 0.06)
pin("pin_k2", 0.11, Z - 0.06 + 0.065)

R.area("key", (0.55, -0.55, 1.75), (-0.1, 0, Z - 0.05), 45, 0.35)
R.area("fill", (-0.8, -0.9, 1.3), (-0.1, 0, Z), 10, 1.2, "#ffe3c4")
R.area("top", (-0.1, -0.3, 2.1), (-0.1, 0, Z), 12, 0.8, "#ffd9ae")

# The framing holds the whole poster, so "Loose tabs sink ships" reads, with the check under it (user, Nov 26:
# "reframe so that the text is visible"; it had pushed from the poster's lower half down to the check). The camera
# eases in a little across the window; poster and check stay in frame, focus on the check (they share the board).
# Both sit in the upper four fifths of the frame, clear of the animatic's lyric captions.
start_t, end_t = (-0.115, 0, Z + 0.02), (-0.112, -0.013, Z + 0.02)
cam, tgt = R.camera("cam", (-0.09, -1.06, Z + 0.06), start_t, 50, fstop=5.6)
cam.data.dof.focus_object = chk
R.key(cam, "location", 0, (-0.09, -1.06, Z + 0.06))
R.key(tgt, "location", 0, start_t)
R.key(cam, "location", N - 1, (-0.10, -0.96, Z + 0.045))
R.key(tgt, "location", N - 1, end_t)

R.render(SID, a, "the settlement check (a mockup) pinned under 'Loose tabs sink ships'")
