"""S38, the final chorus (brief: "The hoarder's drawer"), rendered (user, Nov 26: "Let's do some of these are as renders").

On "Ration your RAM", S14's emptied ration book lies open on a desk; on the second "ration your RAM" the desk's
drawer slides open, packed with full ration books: the new box's 64 GB of RAM and 32 GB graphics card as 24 books the
size of the 970's (deliverables/props_hoard_2026-11-26, each cover numbered "BOOK n OF 24"). Under the insert on
"I've got plenty" (S38i, the 5090's memory bar, cut in by the animatic) the top book of one pile opens. On "but I'm
doing the best that I can" one stamp peels up, sags back, then tears free: reluctantly, with no hand. On "The server
needs it more than you" it flutters down into S18's scrap bin.

    blender -b --factory-startup --python scenes/blender/shots/s38.py -- [--frames 0,60,100,185,240] [--samples 64]
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import ryr_kit as R  # noqa: E402

SID = "S38"
a = R.args()
R.reset()
N = R.frames_of(SID)
s = R.setup(N, a)
c_again = R.cue(SID, "ration your am", after_s=128.7)          # the second "ration your RAM": the drawer opens
ins = next(w for w in R.shot(SID)["insert_windows"] if w["id"] == "S38i")
ins0, ins1 = ins["from"], ins["from"] + ins["frames"]            # hidden under the insert
c_can = R.cue(SID, "can", after_s=134.5)                       # "...the best that I can": the stamp tears free
c_server = R.cue(SID, "the server needs it")                    # the stamp falls
c_you = R.cue(SID, "more than you", end=True)                   # ... and lands

R.world("#3b2e22", 0.25)
R.table("floor", (5, 5), mat=R.wood("floor", "#6f4a30", "#3e2816", 2.0, 0.55, 0.1))
wall = R.plane("wall", -3, -1.5, 3, 1.5, R.plaster("wall", "#d6c19a"))
wall.rotation_euler = (math.pi / 2, 0, 0)
wall.location = (0, 0.75, 1.5)

# ---- the desk: top, legs, aprons, a drawer that slides out toward the camera (-y)
desk = R.wood("desk", "#6e4529", "#4a2d18", 2.0, 0.4, 0.35)
dark = R.principled("desk_inside", "#1e1610", 0.9)
TOP = 0.76
DY = 0.20                                    # desk centre (y)
FRONT = DY - 0.31                            # its front edge
R.box("desk_top", (1.2, 0.62, 0.03), (0, DY, TOP - 0.015), desk, bevel=0.004)
for sx in (-1, 1):
    for sy in (-1, 1):
        R.box(f"leg{sx}{sy}", (0.05, 0.05, TOP - 0.03), (sx * 0.57, DY + sy * 0.28, (TOP - 0.03) / 2), desk, bevel=0.003)
DW, DH = 0.62, 0.125                         # drawer front
DZ = TOP - 0.03 - DH / 2 - 0.001
for sx in (-1, 1):
    R.box(f"apron{sx}", (0.6 - DW / 2 - 0.02, 0.02, DH + 0.01), (sx * (DW / 2 + 0.01 + (0.6 - DW / 2 - 0.02) / 2), FRONT + 0.01, DZ), desk)
R.box("desk_cavity", (DW + 0.02, 0.6, 0.008), (0, DY, DZ - DH / 2 - 0.006), dark)
R.box("desk_back", (DW + 0.02, 0.02, DH + 0.02), (0, DY + 0.29, DZ), dark)

drawer = R.empty("drawer", (0, FRONT, 0))
IW, ID, IH = DW - 0.04, 0.46, DH - 0.02     # inside
R.box("drawer_front", (DW, 0.02, DH), (0, -0.01, DZ), desk, drawer, bevel=0.003)
R.box("drawer_bottom", (IW + 0.02, ID, 0.008), (0, ID / 2, DZ - DH / 2 + 0.008), dark, drawer)
for sx in (-1, 1):
    R.box(f"drawer_side{sx}", (ID, 0.01, IH), (sx * (IW / 2 + 0.005), ID / 2, DZ - 0.005), desk, drawer, rot=(0, 0, math.pi / 2))
R.box("drawer_back", (IW, 0.01, IH), (0, ID - 0.005, DZ - 0.005), desk, drawer)
brass = R.principled("brass", "#b8893c", 0.25, metal=1.0)
R.cylinder("knob", 0.013, 0.02, (0, -0.03, DZ), brass, drawer, rot=(math.pi / 2, 0, 0))
OPEN = -0.34
R.key(drawer, "location", 0, (0, FRONT, 0))
R.key(drawer, "location", c_again, (0, FRONT, 0))
R.key(drawer, "location", c_again + 20, (0, FRONT + OPEN, 0))

# ---- 24 books in the drawer: 4 across, 2 deep, 3 to a pile; book n's cover says "BOOK n OF 24"
FLOOR = DZ - DH / 2 + 0.0125
inside = R.HOARD / "hoard-book_2-inside.png"
offs = [(0.004, 0.006, -2.0), (-0.006, -0.003, 1.5), (0.002, -0.007, -0.8), (-0.003, 0.004, 2.4),
        (0.006, -0.002, -1.6), (-0.004, 0.005, 0.9), (0.003, 0.002, -2.6), (-0.005, -0.006, 1.2)]
LAYER = 0.0013
TORN_PILE, TORN_K = 3, 7                     # the front row's right pile; its top book loses stamp 7
torn = None
n = 0
for pile in range(8):
    col, row = pile % 4, pile // 4
    cx = -IW / 2 + R.LEAF_W / 2 + 0.008 + col * (R.LEAF_W + 0.0035)
    cy = 0.012 + R.LEAF_H / 2 + row * (R.LEAF_H + 0.006)
    for k in range(3):
        n += 1
        dx, dy, rz = offs[(pile * 3 + k) % 8]
        top = pile == TORN_PILE and k == 2
        b = R.booklet(f"book{n:02d}", R.HOARD / f"covers/hoard-book_1-outside_book-{n:02d}.png", inside,
                      loc=(cx - R.LEAF_W / 2 + dx, cy - R.LEAF_H / 2 + dy, FLOOR + k * LAYER), rot_z=math.radians(rz * 0.6),
                      holes=top, stamps=tuple(range(8)) if top else (), parent=drawer)
        if top:
            torn = b

# the torn book opens under the insert; its cover comes to rest on the next pile
h = torn["hinge"]
R.key(h, "rotation_euler", ins0 + 6, 0.0, 1)
R.key(h, "rotation_euler", ins0 + 40, -math.pi + 0.07, 1)
st = torn["stamps"][TORN_K]
sh, sp = st["hinge"], st["stamp"]
lift1, sag, lift2 = ins1 + 2, ins1 + 10, ins1 + 15


def peel(f, ang, curl, interp="BEZIER"):
    R.key(sh, "rotation_euler", f, ang, 0, interp)
    R.key(sp, 'modifiers["curl"].angle', f, curl, interp=interp)


peel(lift1, 0.0, 0.0)
peel(lift1 + 6, -0.42, 0.55)
peel(sag, -0.12, 0.2)                         # it sags back: reluctant
peel(lift2, -0.16, 0.25)
peel(c_can - 2, -0.95, 1.1)
loc0 = tuple(sh.location)
R.key(sh, "location", c_can - 2, loc0)
R.key(sh, "rotation_euler", c_can - 2, 0.0, 1)
R.key(sh, "location", c_server - 1, (loc0[0] + 0.06, loc0[1] + 0.10, loc0[2] + 0.30))
R.key(sh, "rotation_euler", c_server - 1, -1.8, 0)
R.key(sh, "rotation_euler", c_server - 1, 0.6, 1)
for o in (sp,):
    for prop in ("hide_render", "hide_viewport"):
        R.key(o, prop, 0, False, interp="CONSTANT")
        R.key(o, prop, c_server, True, interp="CONSTANT")

# ---- S14's emptied book on the desk, open
R.booklet("empty_book", R.PROPS / "ration-book_1-outside.png", R.PROPS / "ration-book_2-inside.png",
          loc=(-0.30, -0.06, TOP + 0.0003), rot_z=math.radians(6), holes=True, stamps=())["hinge"].rotation_euler = (0, -math.pi + 0.03, 0)

# ---- S18's bin on the floor to the right, and the stamp fluttering into it
BIN = (0.86, -0.30, 0.0)
crate, _ = R.crate("bin", BIN, math.radians(-8), 0.36, 0.26, 0.28)
HEAP = 0.19
R.box("heap", (0.32, 0.22, HEAP - 0.03), (0, 0, 0.03 + (HEAP - 0.03) / 2), R.principled("heap", "#2b2620", 0.85), crate)
R.scrap_fill(crate, 0.33, 0.22, HEAP + 0.004)
hs = R.HOLES["stamps"][TORN_K]
W_, H_ = R.HOLES["size"]
x0, y0, w, hh = hs["hole_px"]
u0, u1, v0, v1 = (x0 - 6) / W_, (x0 + w + 6) / W_, 1 - (y0 + hh + 6) / H_, 1 - (y0 - 6) / H_
sw, sht = (u1 - u0) * 2 * R.LEAF_W, (v1 - v0) * R.LEAF_H
fl = R.plane("stamp_falling", -sw / 2, -sht / 2, sw / 2, sht / 2, R.sheet("stamp_falling", inside, R.HOARD / "covers/hoard-book_1-outside_book-12.png",
             R.TEX / "book_holes.png", "stamp"), (u0, v0, u1, v1))
for prop in ("hide_render", "hide_viewport"):
    R.key(fl, prop, 0, True, interp="CONSTANT")
    R.key(fl, prop, c_server, False, interp="CONSTANT")
land = (BIN[0] + 0.01, BIN[1] + 0.01, HEAP + 0.062)   # on top of the scrap sticks
z_top = 0.70
fall = c_you - 6 - c_server                    # it settles a few frames before the shot ends
for i in range(0, fall + 1, 2):
    f = c_server + i
    p = i / fall
    z = z_top + (land[2] - z_top) * (p ** 0.9)
    sway = 0.045 * math.sin(p * math.pi * 3.2) * (1 - 0.7 * p)
    R.key(fl, "location", f, (land[0] + sway, land[1] + 0.02 * math.cos(p * math.pi * 3.2), z), interp="BEZIER")
    R.key(fl, "rotation_euler", f, (0.55 * math.sin(p * math.pi * 3.2 + 0.6) * (1 - p), 0.4 * math.cos(p * math.pi * 3.2) * (1 - p),
                                     0.8 * p + 0.3), interp="BEZIER")
R.key(fl, "location", c_server + fall + 3, (land[0], land[1], land[2] - 0.002))
R.key(fl, "rotation_euler", c_server + fall + 3, (0.03, -0.02, 1.15))

# ---- light: a warm window key from the left, the room's fill, a lamp-warm kicker
R.area("key", (-1.2, -0.9, 1.9), (0.1, -0.1, 0.7), 95, 1.2)
R.area("fill", (1.3, -1.4, 1.3), (0.2, -0.1, 0.6), 22, 1.8, "#ffe0bd")
R.area("kick", (0.4, 0.6, 1.5), (0.2, 0.0, 0.7), 30, 0.6, "#ffc98a")
R.area("bin_key", (0.5, -0.8, 1.1), BIN, 18, 0.6, "#fff0d8")

# ---- cameras, cut by markers: the desk to the drawer; the torn book; the bin
book_at = (-0.30 + 0.0, -0.06 + R.LEAF_H / 2, TOP)
drawer_open = (0.0, FRONT + OPEN + 0.24, DZ)
c1, t1 = R.camera("cam1", (-0.30, -0.42, 1.10), book_at, 40, fstop=4.0)
R.key(c1, "location", 0, (-0.32, -0.40, 1.08))
R.key(t1, "location", 0, book_at)
R.key(c1, "location", c_again - 6, (-0.25, -0.46, 1.10))
R.key(t1, "location", c_again - 6, (-0.25, -0.02, TOP))
R.key(c1, "location", c_again + 34, (0.05, -1.02, 1.22))
R.key(t1, "location", c_again + 34, drawer_open)
R.key(c1, "location", ins0, (0.06, -0.98, 1.20))

# the torn book's stamp page, in world space once the drawer is open (the book sits on pile 3, row 0)
tb = torn["root"]
s.frame_set(ins0)
import bpy  # noqa: E402
bpy.context.view_layer.update()
page = tb.matrix_world @ R.Vector((R.LEAF_W * 0.55, R.LEAF_H * 0.40, 0))
c2, t2 = R.camera("cam2", (page.x + 0.02, page.y - 0.13, page.z + 0.30), (page.x, page.y, page.z), 50, fstop=4.0)
R.key(c2, "location", ins1, (page.x + 0.025, page.y - 0.13, page.z + 0.30))
R.key(c2, "location", c_server, (page.x + 0.015, page.y - 0.11, page.z + 0.26))

c3, t3 = R.camera("cam3", (BIN[0] - 0.02, BIN[1] - 0.48, 0.80), (BIN[0], BIN[1] + 0.02, 0.18), 45, fstop=5.6)
# it tilts down with the stamp, from above the rim to the heap
R.key(c3, "location", c_server, (BIN[0] - 0.02, BIN[1] - 0.52, 0.78))
R.key(t3, "location", c_server, (BIN[0], BIN[1] + 0.02, 0.50))
R.key(t3, "location", c_server + fall, (BIN[0], BIN[1] + 0.02, 0.19))
R.key(c3, "location", N - 1, (BIN[0] - 0.01, BIN[1] - 0.44, 0.72))
c3.data.dof.focus_object = fl

for name, f, c in (("cam1", 0, c1), ("cam2", ins0, c2), ("cam3", c_server, c3)):
    m = s.timeline_markers.new(name, frame=f)
    m.camera = c
s.camera = c1

R.render(SID, a, "the hoarder's drawer: 24 full books, one stamp torn out reluctantly and dropped into the scrap bin")
