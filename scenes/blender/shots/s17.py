"""S17, "My CPU's twelve winters old, it's never asked for more" (58.16-65.88 s): the old box's set showing its power-on
screen, the camera pushing in on the firmware's date (user, Nov 27: "S17: let's do a render for this one too as the CPU
cooler is not dusty (I had dusted it before starting this song...) and I don't have a good setup to capture of the BIOS
screen. Check kepler directly for something compelling").

kepler's own readings (scripts/kepler_facts.py → video/src/data/kepler.json): its firmware, version P3.10, has been
dated 06/17/2016 ever since, and its CPU is the i7-5820K the song calls twelve winters old. The screen is typed from
them in Remotion (Props.jsx PostScreen → assets/render/textures/post-screen.png): a depiction, not a capture.

The set is the old box's, after the cabinet still its screens use elsewhere (S10, S18b: monitor_cabinet_s1103, the
user's pick): a wooden 1940s cabinet, a rounded bulging screen behind a black bezel, a cloth grille and two knobs. Its
screen has the old box's wear: scanlines, a rolling hum bar, flicker and faint snow. The camera holds on the set, then
pushes in until the date fills the frame above the caption. Black-and-white comes from the animatic's grade.

    blender -b --factory-startup --python scenes/blender/shots/s17.py -- [--frames 0,90,184] [--samples 64]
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

SID = "S17"
a = R.args()
R.reset()
N = R.frames_of(SID)
s = R.setup(N, a)
n = N

# ---------------------------------------------------------------- the room
R.world("#14110d", 0.15)
R.plane("table", -1.0, -0.8, 1.0, 0.6, R.wood("table", "#5e3f28", "#36241a", 4.0, 0.45, 0.2), z=0.0)
R.mesh("wall", [(-2, 0.45, 0), (2, 0.45, 0), (2, 0.45, 1.5), (-2, 0.45, 1.5)], [(0, 1, 2, 3)], R.plaster("wall", "#6e6455"))

# ---------------------------------------------------------------- the set (local front to -Y, standing on z 0)
W, H, D = 0.46, 0.50, 0.40
yf = -D / 2
wood = R.wood("cab", "#6a3a1e", "#331a0c", 10.0, 0.35, 0.55)
R.box("cab.body", (W, D, H), (0, 0, H / 2 + 0.018), wood, bevel=0.02)
R.box("cab.plinth", (W + 0.02, D + 0.02, 0.022), (0, 0, 0.011), wood, bevel=0.004)


def rrect(cx, cz, w, h, r, k=8):
    """A rounded rectangle's outline in the XZ plane (x, z), corners of radius r, k points a corner."""
    pts = []
    for (sx, sz, a0) in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        ccx, ccz = cx + sx * (w / 2 - r), cz + sz * (h / 2 - r)
        for i in range(k + 1):
            t = math.radians(a0 + 90 * i / k)
            pts.append((ccx + r * math.cos(t), ccz + r * math.sin(t)))
    return pts


# The bezel: a black ring round the screen (outer and inner rounded rectangles, the gap between filled).
zc, SW, SH = 0.330, 0.352, 0.270                       # the screen's centre height and size (4:3)
outer, inner = rrect(0, zc, 0.405, 0.318, 0.045), rrect(0, zc, SW + 0.004, SH + 0.004, 0.034)
cu = bpy.data.curves.new("bezel", "CURVE")
cu.dimensions, cu.fill_mode, cu.extrude, cu.bevel_depth = "2D", "BOTH", 0.006, 0.004
for ring in (outer, inner):
    sp = cu.splines.new("POLY")
    sp.points.add(len(ring) - 1)
    for i, (x, z) in enumerate(ring):
        sp.points[i].co = (x, z, 0, 1)
    sp.use_cyclic_u = True
bez = bpy.data.objects.new("bezel", cu)
R.link(bez)
bez.data.materials.append(R.principled("bezel", "#0e0d0c", 0.35, coat=0.4))
bez.location, bez.rotation_euler = (0, yf - 0.004, 0), (math.pi / 2, 0, 0)

# The screen: a bulging rounded rectangle, UVs over the texture, emissive with the old box's wear.
GX, GZ = 48, 37
verts, faces, uvs = [], [], []
for j in range(GZ + 1):
    for i in range(GX + 1):
        u, v = i / GX, j / GZ
        x, z = (u - 0.5) * SW, (v - 0.5) * SH
        bulge = 0.022 * (1 - (2 * u - 1) ** 2) * (1 - (2 * v - 1) ** 2)
        verts.append((x, yf - 0.002 - bulge, zc + z))
        uvs.append((u, v))
for j in range(GZ):
    for i in range(GX):
        q = j * (GX + 1) + i
        faces.append((q, q + 1, q + GX + 2, q + GX + 1))
scr = R.mesh("screen", verts, faces, None, uvs)
for p in scr.data.polygons:
    p.use_smooth = True
# round the screen's corners off under the bezel: a mask in the shader (outside the rounded rect: black)
m = bpy.data.materials.new("screen")
m.use_nodes = True
nt = m.node_tree
nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputMaterial")
bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
bsdf.inputs["Base Color"].default_value = (0.004, 0.004, 0.004, 1)
bsdf.inputs["Roughness"].default_value = 0.25
bsdf.inputs["Coat Weight"].default_value = 1.0
bsdf.inputs["Coat Roughness"].default_value = 0.06
bsdf.inputs["Emission Color"].default_value = (1, 1, 1, 1)
uv = nt.nodes.new("ShaderNodeUVMap")
tex = nt.nodes.new("ShaderNodeTexImage")
tex.image = bpy.data.images.load(str(R.TEX / "post-screen.png"))
tex.extension = "CLIP"
nt.links.new(uv.outputs["UV"], tex.inputs["Vector"])
sep = nt.nodes.new("ShaderNodeSeparateXYZ")
nt.links.new(uv.outputs["UV"], sep.inputs["Vector"])


def math_node(op, a_=None, b_=None, v1=None, v2=None, clamp=False):
    nd = nt.nodes.new("ShaderNodeMath")
    nd.operation = op
    nd.use_clamp = clamp
    for k, src, val in ((0, a_, v1), (1, b_, v2)):
        if src is not None:
            nt.links.new(src, nd.inputs[k])
        elif val is not None:
            nd.inputs[k].default_value = val
    return nd


# scanlines: 300 across the screen's height
scan = math_node("SINE", math_node("MULTIPLY", sep.outputs["Y"], v2=300 * 2 * math.pi).outputs[0])
scan = math_node("MULTIPLY_ADD", scan.outputs[0], v1=None, v2=0.12)
scan.inputs[2].default_value = 0.86                                   # 0.74..0.98
# the hum bar: a soft dark band rolling up the screen; its phase is keyed below
phase = nt.nodes.new("ShaderNodeValue")
phase.name = "hum_phase"
band = math_node("FRACT", math_node("ADD", sep.outputs["Y"], phase.outputs[0]).outputs[0])
band = math_node("SINE", math_node("MULTIPLY", band.outputs[0], v2=math.pi).outputs[0])
band = math_node("POWER", band.outputs[0], v2=6.0)
hum = math_node("SUBTRACT", v1=1.0, b_=math_node("MULTIPLY", band.outputs[0], v2=0.28).outputs[0])
# snow: fine noise, its pattern stepped every frame
nz = nt.nodes.new("ShaderNodeTexNoise")
nz.noise_dimensions = "4D"
nz.inputs["Scale"].default_value = 900.0
nz.inputs["Detail"].default_value = 0.0
snow_w = nt.nodes.new("ShaderNodeValue")
snow_w.name = "snow_w"
nt.links.new(uv.outputs["UV"], nz.inputs["Vector"])
nt.links.new(snow_w.outputs[0], nz.inputs["W"])
snow = math_node("MULTIPLY", nz.outputs["Fac"], v2=0.012)    # a trace: 0.10 washed the screen grey
# vignette toward the corners
cx_ = math_node("SUBTRACT", sep.outputs["X"], v2=0.5)
cy_ = math_node("SUBTRACT", sep.outputs["Y"], v2=0.5)
rr = math_node("ADD", math_node("MULTIPLY", cx_.outputs[0], cx_.outputs[0]).outputs[0],
               math_node("MULTIPLY", cy_.outputs[0], cy_.outputs[0]).outputs[0])
vig = math_node("SUBTRACT", v1=1.0, b_=math_node("MULTIPLY", rr.outputs[0], v2=1.5).outputs[0], clamp=True)
# glow: the text, a little bloom from a blurred copy is the compositor's; here the picture x scanlines x hum x vignette
lum = math_node("MULTIPLY", scan.outputs[0], hum.outputs[0])
lum = math_node("MULTIPLY", lum.outputs[0], vig.outputs[0])
mix = nt.nodes.new("ShaderNodeMix")
mix.data_type = "RGBA"
mix.blend_type = "MULTIPLY"
mix.inputs["Factor"].default_value = 1.0
nt.links.new(tex.outputs["Color"], mix.inputs[6])
comb = nt.nodes.new("ShaderNodeCombineColor")
for k in range(3):
    nt.links.new(lum.outputs[0], comb.inputs[k])
nt.links.new(comb.outputs[0], mix.inputs[7])
add = nt.nodes.new("ShaderNodeMix")
add.data_type = "RGBA"
add.blend_type = "ADD"
add.inputs["Factor"].default_value = 1.0
nt.links.new(mix.outputs[2], add.inputs[6])
snc = nt.nodes.new("ShaderNodeCombineColor")
for k in range(3):
    nt.links.new(snow.outputs[0], snc.inputs[k])
nt.links.new(snc.outputs[0], add.inputs[7])
tint = nt.nodes.new("ShaderNodeMix")                 # the old phosphor's faint green-grey cast
tint.data_type = "RGBA"
tint.blend_type = "MULTIPLY"
tint.inputs["Factor"].default_value = 1.0
tint.inputs[7].default_value = (0.86, 1.0, 0.88, 1)
nt.links.new(add.outputs[2], tint.inputs[6])
nt.links.new(tint.outputs[2], bsdf.inputs["Emission Color"])
strength = nt.nodes.new("ShaderNodeValue")
strength.name = "flicker"
nt.links.new(strength.outputs[0], bsdf.inputs["Emission Strength"])
nt.links.new(bsdf.outputs[0], out.inputs[0])
scr.data.materials.append(m)

# the wear, keyed per frame: the hum bar rolls once every 70 frames (as Monitor.jsx's worn screen), flicker, snow
rng = np.random.default_rng(1703)                     # fixed seed: the same frames on every rebuild
B.key_array(nt, 'nodes["hum_phase"].outputs[0].default_value', [(f % 70) / 70 for f in range(n)])
B.key_array(nt, 'nodes["flicker"].outputs[0].default_value', 3.2 * (0.93 + 0.07 * rng.random(n)))
B.key_array(nt, 'nodes["snow_w"].outputs[0].default_value', [f * 1.37 for f in range(n)])

# the grille and the knobs
cloth = R.principled("cloth", "#b29a72", 0.9)
cn = cloth.node_tree
w1, w2 = cn.nodes.new("ShaderNodeTexWave"), cn.nodes.new("ShaderNodeTexWave")
for w_, dirn in ((w1, "X"), (w2, "Z")):
    w_.wave_type, w_.bands_direction = "BANDS", dirn
    w_.inputs["Scale"].default_value = 160.0
mulw = cn.nodes.new("ShaderNodeMath")
mulw.operation = "MULTIPLY"
cn.links.new(w1.outputs["Fac"], mulw.inputs[0])
cn.links.new(w2.outputs["Fac"], mulw.inputs[1])
rampc = cn.nodes.new("ShaderNodeValToRGB")
rampc.color_ramp.elements[0].color = R.lin("#5a4a34")
rampc.color_ramp.elements[1].color = R.lin("#c4ad86")
cn.links.new(mulw.outputs[0], rampc.inputs["Fac"])
cn.links.new(rampc.outputs["Color"], cn.nodes["Principled BSDF"].inputs["Base Color"])
R.box("grille.frame", (0.42, 0.006, 0.105), (0, yf - 0.002, 0.098), R.principled("grillframe", "#1b130c", 0.4, coat=0.3), bevel=0.004)
R.box("grille", (0.37, 0.006, 0.082), (0, yf - 0.004, 0.098), cloth)
knob = R.principled("knob", "#3a2414", 0.3, coat=0.7)
for sx in (-1, 1):
    k_ = B.cyl(f"knob{sx}", 0.022, 0.022, (sx * 0.150, yf - 0.014, 0.098), knob, rot=(math.pi / 2, 0, 0))
    B.cyl(f"knobcap{sx}", 0.015, 0.006, (sx * 0.150, yf - 0.026, 0.098), R.principled("knobcap", "#c9a56a", 0.3, 0.8),
          rot=(math.pi / 2, 0, 0))

# ---------------------------------------------------------------- light: a dim lamp from the left; the screen does the rest
R.area("lamp", (-0.9, -0.6, 0.9), (0, 0, 0.30), 9, 0.5, "#ffd9a8")
R.area("rim", (0.6, 0.35, 0.8), (0, 0, 0.30), 3, 0.4, "#ffe6c8")
s.eevee.use_shadows = True

# ---------------------------------------------------------------- camera: the whole set, then in on the date
cam, tgt = R.camera("cam", (0.0, -1.35, 0.32), (0.0, 0.0, 0.28), 50, fstop=8)
cam.data.dof.focus_object = None
date_at = Vector((-0.06, yf - 0.03, zc + SH / 2 - 0.055))      # the BIOS Date line on the screen
hold, push_end = 26, 150
c0, t0_ = Vector((0.0, -1.35, 0.32)), Vector((0.0, 0.0, 0.28))
c1 = date_at + Vector((0.01, -0.40, -0.015))
t1 = date_at + Vector((0.0, 0.0, -0.035))                          # the date in the upper middle, clear of the caption
cx, cy, cz, tx, ty, tz, fd = ([] for _ in range(7))
for f in range(n):
    w = min(1.0, max(0.0, (f - hold) / (push_end - hold)))
    w = w * w * (3 - 2 * w)
    c, t = c0.lerp(c1, w), t0_.lerp(t1, w)
    cx.append(c.x), cy.append(c.y), cz.append(c.z), tx.append(t.x), ty.append(t.y), tz.append(t.z)
    fd.append((c - Vector((c.x * 0 + t.x, yf - 0.01, t.z))).length)
for i, arr in enumerate((cx, cy, cz)):
    B.key_array(cam, "location", arr, index=i)
for i, arr in enumerate((tx, ty, tz)):
    B.key_array(tgt, "location", arr, index=i)
B.key_array(cam.data, "dof.focus_distance", fd)

R.render(SID, a, "the old box's set, its power-on screen typed from kepler's readings (firmware P3.10, 06/17/2016; "
                 "the i7-5820K), the camera pushing in on the date")
