"""S30, "I keep it hush-hush" (114.64-116.66 s): outside at night, the new box's RGB glowing through a blackout curtain as an
air-raid warden's flashlight sweeps the wall (user, Nov 27: "S30: this is turning out too dark to shoot well; render
something here too now that you have the case model").

A brick wall and a sash window, its panes taped against blast in X's. Behind the glass, a blackout curtain; behind
that, the new box (ryr_box.pc_case) on a desk, its memory's RGB lighting the room round the colour wheel. The glow leaks round
the curtain's edges and shows through a gap in it. A warden's flashlight comes along the wall from the street, its beam
visible in the night haze; as it nears, the gap is pulled shut, and the beam passes over a dark window. The warden stays
out of frame. Colour (the bridge is in Technicolor).

    blender -b --factory-startup --python scenes/blender/shots/s30.py -- [--frames 0,24,48] [--samples 64]
"""
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import ryr_kit as R  # noqa: E402
import ryr_band as B  # noqa: E402
import ryr_box as X  # noqa: E402

SID = "S30"
a = R.args()
R.reset()
N = R.frames_of(SID)
s = R.setup(N, a)
n = N

# ---------------------------------------------------------------- night
R.world("#0e1830", 0.30)
moon = bpy.data.lights.new("moon", "SUN")
moon.energy, moon.color, moon.angle = 0.7, R.lin("#9fb6e8")[:3], 0.02
mo = bpy.data.objects.new("moon", moon)
R.link(mo)
mo.rotation_euler = (math.radians(55), 0, math.radians(-30))

# ---------------------------------------------------------------- the wall and the window (wall face at y 0, out to -Y)
WX0, WX1, WZ0, WZ1 = -0.45, 0.45, 0.95, 2.25            # the window opening
T = 0.25                                                 # wall thickness
brick = R.principled("brick", "#7a3524", 0.85)
bn = brick.node_tree
bt = bn.nodes.new("ShaderNodeTexBrick")
bt.inputs["Scale"].default_value = 1.0
bt.inputs["Brick Width"].default_value = 0.215
bt.inputs["Row Height"].default_value = 0.075
bt.inputs["Mortar Size"].default_value = 0.010
bt.inputs["Color1"].default_value = R.lin("#7d3626")
bt.inputs["Color2"].default_value = R.lin("#5c271b")
bt.inputs["Mortar"].default_value = R.lin("#8c8578")
# world position, so the four pieces of wall round the window share one continuous bond (user, Nov 27: "check the brick
# texture, it's not aligned below the window": each piece had started its own pattern from its own origin)
geo = bn.nodes.new("ShaderNodeNewGeometry")
mp = bn.nodes.new("ShaderNodeMapping")
mp.inputs["Rotation"].default_value = (math.pi / 2, 0, 0)      # the brick pattern on the XZ face
bn.links.new(geo.outputs["Position"], mp.inputs["Vector"])
bn.links.new(mp.outputs["Vector"], bt.inputs["Vector"])
bn.links.new(bt.outputs["Color"], bn.nodes["Principled BSDF"].inputs["Base Color"])
for nm, (x0, x1, z0, z1) in {"wall.l": (-3.0, WX0, 0.0, 3.6), "wall.r": (WX1, 3.0, 0.0, 3.6),
                             "wall.b": (WX0, WX1, 0.0, WZ0), "wall.t": (WX0, WX1, WZ1, 3.6)}.items():
    R.box(nm, (x1 - x0, T, z1 - z0), ((x0 + x1) / 2, T / 2, (z0 + z1) / 2), brick)
R.plane("pavement", -4, -6, 4, 0.0, R.principled("pavement", "#2c2b2a", 0.8), z=0.0)
R.box("sill", (1.06, 0.12, 0.06), (0, -0.04, WZ0 - 0.03), R.principled("stone", "#8f897c", 0.7), bevel=0.006)
R.box("pipe", (0.08, 0.08, 3.6), (-1.6, -0.06, 1.8), R.principled("pipe", "#1f2224", 0.4, 0.6))
paint = R.principled("paint", "#d9d2c2", 0.45)
fw = 0.06
yw = 0.06                                                # the window frame's plane, set into the wall
for nm, (cx, cz, w, h) in {"frame.l": (WX0 + fw / 2, (WZ0 + WZ1) / 2, fw, WZ1 - WZ0),
                           "frame.r": (WX1 - fw / 2, (WZ0 + WZ1) / 2, fw, WZ1 - WZ0),
                           "frame.b": (0, WZ0 + fw / 2, WX1 - WX0, fw), "frame.t": (0, WZ1 - fw / 2, WX1 - WX0, fw),
                           "frame.mullion": (0, (WZ0 + WZ1) / 2, 0.045, WZ1 - WZ0),
                           "frame.transom": (0, (WZ0 + WZ1) / 2, WX1 - WX0, 0.06)}.items():
    R.box(nm, (w, 0.07, h), (cx, yw, cz), paint, bevel=0.004)
glass = X._glass("windowglass", "#0d1218", 0.10, spec=0.6)
R.box("glass", (WX1 - WX0, 0.006, WZ1 - WZ0), (0, yw + 0.02, (WZ0 + WZ1) / 2), glass)
tape = R.principled("tape", "#e8dfc6", 0.8)
for i, (px, pz) in enumerate([(sx, sz) for sx in (-1, 1) for sz in (-1, 1)]):
    cx = px * (WX1 - WX0 - fw) / 4 + px * 0.006
    cz = (WZ0 + WZ1) / 2 + pz * (WZ1 - WZ0 - fw) / 4
    pw, ph = (WX1 - WX0) / 2 - fw, (WZ1 - WZ0) / 2 - fw
    ang = math.atan2(ph, pw)
    ln = math.hypot(pw, ph)
    for k, sgn in enumerate((1, -1)):
        R.box(f"tape{i}{k}", (ln, 0.002, 0.03), (cx, yw + 0.016, cz), tape).rotation_euler = (0, sgn * ang, 0)

# ---------------------------------------------------------------- inside: the curtain, the box, the glow
ROOM = 1.6
R.box("floor.in", (3.0, ROOM, 0.02), (0, T + ROOM / 2, 0.0), R.principled("floorin", "#1a1410", 0.8))
R.box("wall.back", (3.0, 0.05, 3.0), (0, T + ROOM, 1.5), R.principled("wallin", "#3a3340", 0.9))
DESK = 0.98                                             # the desk's top, so the box stands in the window's lower panes
R.box("desk", (1.1, 0.6, 0.04), (0.10, T + 0.75, DESK - 0.02), R.wood("desk", "#5a3a24", "#33210f", 5.0, 0.5, 0.2))
for sx in (-1, 1):
    for sy in (-1, 1):
        R.box(f"desk.leg{sx}{sy}", (0.04, 0.04, DESK - 0.04), (0.10 + sx * 0.5, T + 0.75 + sy * 0.26, (DESK - 0.04) / 2),
              R.principled("legs", "#2b1c10", 0.6))
box = X.pc_case("box", (0.05, T + 0.80, DESK), math.radians(90))     # its glass side to the window
bpy.context.view_layer.update()
power = np.ones(n)
for rot in box["fans"]:
    X.spin(rot, 0.40 * power)
for rot in box["gpu_fans"]:
    X.spin(rot, 0.36 * power)
# the memory's RGB: its default rainbow cycle on the song's clock, carrying on from S28 (ryr_box.rgb_hues)
hue = X.rgb_hues(n, R.timing(SID)["start"])
X.key_rgb(box, hue, 6.0 * power, 3.5 * power)
B.key_array(box["inner"], "energy", 1.0 * power)
# the room's RGB wash, the box's light thrown on the walls and curtain (same hue as the memory)
wash = bpy.data.lights.new("rgbwash", "AREA")
wash.shape, wash.size, wash.size_y = "RECTANGLE", 0.6, 0.6
wo = bpy.data.objects.new("rgbwash", wash)
R.link(wo)
wo.location = (0.05, T + 0.62, 1.15)
R.aim(wo, (0.0, T + 0.10, 1.5))
for f in range(n):
    c = X.hue_rgb(hue[f])
    wash.color = c
    wash.keyframe_insert("color", frame=f)
    wash.energy = 220.0
    wash.keyframe_insert("energy", frame=f)

# the blackout curtain: two heavy panels hung inside the glass, folded; a gap between them that is pulled shut
CY = T + 0.10
cloth = R.principled("blackout", "#14161f", 0.95)


def curtain(name, x0, x1):
    """A folded panel from x0 to x1 (pleats along x), hanging from the rail above the window to below the sill."""
    nx, nz = 60, 8
    z0, z1 = WZ0 - 0.12, WZ1 - 0.05                       # short of the top, so the glow leaks along it too
    verts, faces = [], []
    for j in range(nz + 1):
        for i in range(nx + 1):
            u = i / nx
            x = x0 + (x1 - x0) * u
            verts.append((x - (x0 + x1) / 2, 0.018 * math.sin(u * math.pi * 11), z0 + (z1 - z0) * j / nz))
    for j in range(nz):
        for i in range(nx):
            q = j * (nx + 1) + i
            faces.append((q, q + 1, q + nx + 2, q + nx + 1))
    o = R.mesh(name, verts, faces, cloth, loc=((x0 + x1) / 2, CY, 0))
    for p in o.data.polygons:
        p.use_smooth = True
    return o


left = curtain("curtain.l", WX0 + 0.05, -0.09)          # short of the opening's edges, so the glow leaks round them
right = curtain("curtain.r", 0.09, WX1 + 0.17)          # bunched past the window's edge, so drawn across it still covers
gap0 = right.location.x
f_shut0, f_shut1 = 10, 22
B.write_keys(right, "location", [(0, gap0), (f_shut0, gap0), (f_shut1, gap0 - 0.175), (n - 1, gap0 - 0.175)], 0, "BEZIER")
B.write_keys(left, "location", [(0, left.location.x), (f_shut0, left.location.x), (f_shut1, left.location.x + 0.005),
                                (n - 1, left.location.x + 0.005)], 0, "BEZIER")
R.box("rail", (1.1, 0.03, 0.03), (0, CY - 0.02, WZ1 + 0.12), R.principled("rail", "#2a2016", 0.5))

# the spill through the gap: a purple light just behind the curtain, on the box's side
spill = bpy.data.lights.new("spill", "POINT")
spill.energy, spill.shadow_soft_size = 140.0, 0.1
sp = bpy.data.objects.new("spill", spill)
R.link(sp)
sp.location = (0.0, CY + 0.12, 1.25)
for f in range(n):                                     # the same colour as the memory
    spill.color = X.hue_rgb(hue[f])
    spill.keyframe_insert("color", frame=f)
# a cool fill from the street side, so the wall reads at night
R.area("streetfill", (1.6, -3.2, 2.8), (0.0, 0.0, 1.5), 90, 2.5, "#8fa6d8")

# ---------------------------------------------------------------- the warden's flashlight, from the street, along the wall
torch = bpy.data.lights.new("torch", "SPOT")
torch.energy, torch.spot_size, torch.spot_blend = 1100.0, math.radians(15), 0.5
torch.color = R.lin("#ffe2a8")[:3]
torch.shadow_soft_size = 0.02
to = bpy.data.objects.new("torch", torch)
R.link(to)
aimp = R.empty("torch.aim", (2.4, 0.0, 1.5))
c = to.constraints.new("TRACK_TO")
c.target, c.track_axis, c.up_axis = aimp, "TRACK_NEGATIVE_Z", "UP_Y"
B.write_keys(to, "location", [(0, 2.9), (n - 1, 1.5)], 0, "LINEAR")      # the warden walks along the street, out of frame
to.location = (2.9, -2.6, 1.45)
B.write_keys(to, "location", [(0, -2.6), (n - 1, -2.5)], 1, "LINEAR")
B.write_keys(to, "location", [(0, 1.45), (n - 1, 1.45)], 2, "LINEAR")
# the beam's spot on the wall: in from the right, over the window just after it's shut, on to the left
B.write_keys(aimp, "location", [(0, 2.3), (n - 1, -1.4)], 0, "LINEAR")
B.write_keys(aimp, "location", [(0, 1.30), (24, 1.55), (n - 1, 1.40)], 2, "BEZIER")
# night haze between the street and the wall, so the beam shows
haze = R.box("haze", (8.0, 3.2, 3.6), (0, -1.65, 1.8), None)
hm = bpy.data.materials.new("haze")
hm.use_nodes = True
hnt = hm.node_tree
hnt.nodes.clear()
vol = hnt.nodes.new("ShaderNodeVolumePrincipled")
vol.inputs["Density"].default_value = 0.09
vol.inputs["Color"].default_value = R.lin("#c9d3e6")
ho = hnt.nodes.new("ShaderNodeOutputMaterial")
hnt.links.new(vol.outputs[0], ho.inputs["Volume"])
haze.data.materials.append(hm)
s.eevee.volumetric_tile_size = "4"
s.eevee.volumetric_samples = 96
s.eevee.volumetric_end = 12.0

# ---------------------------------------------------------------- camera: from across the street, a little to the right
cam, tgt = R.camera("cam", (0.45, -2.55, 1.45), (0.0, 0.0, 1.55), 35, fstop=5.6)
cam.data.dof.focus_object = None
cam.data.dof.focus_distance = 2.6
B.key_array(cam, "location", [0.45 - 0.07 * f / (n - 1) for f in range(n)], index=0)
B.key_array(cam, "location", [-2.55 + 0.08 * f / (n - 1) for f in range(n)], index=1)

R.render(SID, a, "at night, the new box's RGB through a blackout curtain; the gap pulled shut as a warden's flashlight "
                 "sweeps the wall")
