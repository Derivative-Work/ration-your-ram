"""3D-printable filler for the S18 scrap bin (user: "Make me models of DDR3, 4, 5, and NVMe and 2.5" SSDs for me to 3D
print. I have gray, black, clear, white, and yellow filament, and can switch colors at layer boundaries.")

    blender -b --factory-startup --python scripts/props3d.py -- deliverables/props3d_2026-11-26

Each model prints flat, top face up, at 0.2 mm layers, in one piece, with no supports: nothing above the bed
faces down more steeply than 45 degrees except the tops of the SSD's M3 holes (checked on every build, models.json). Colour comes from filament changes at fixed
heights (models.json lists them), so every feature of one colour sits in its own band of heights:
  memory sticks  gray board 0-1.2 | yellow 1.2-1.4 (contacts) | black 1.4-2.2 (chips) | white 2.2-2.4 (label) | black text
  M.2 NVMe       black board 0-0.8 | yellow 0.8-1.0 (contacts) | black 1.0-1.8 (chips) | white 1.8-2.0 (label) | black text
  2.5" SSD       black or gray body 0-7.0 | white 7.0-7.2 (label) | black text 7.2-7.4  (no SATA connector)
The yellow band also takes the first layer of each chip (a hairline at its foot, like solder). Sizes are real outlines
(JEDEC DIMM 133.35 mm; M.2 2280; 2.5" 100 x 69.85 x 7 mm); pin counts, key-notch positions and chip layouts are close
approximations for looks, with contacts at a printable 1.27 mm (DIMMs) / 1.0 mm (M.2) pitch. Text is generic (the
memory generation, "NVMe", "SOLID STATE DRIVE"): no brands, no capacities.
Writes one binary STL per model (millimetres), models.json, and preview.png (Cycles on the CPU; the GPU is training).
"""
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy

OUT = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
OUT.mkdir(parents=True, exist_ok=True)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
COLOURS = {"gray": (0.16, 0.16, 0.16), "black": (0.025, 0.025, 0.025), "yellow": (0.85, 0.62, 0.05),
           "white": (0.85, 0.85, 0.82)}
EPS = 0.02   # parts sink this far into what they sit on, so the union is solid (well under one layer)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
font = bpy.data.fonts.load(FONT)


def ccw(pts):
    a = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))
    return pts if a > 0 else pts[::-1]


def prism(name, pts, z0, z1, coll):
    """A straight extrusion of a simple polygon (x, y in mm) from z0 to z1."""
    pts = ccw(pts)
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    vb = [bm.verts.new((x, y, z0)) for x, y in pts]
    vt = [bm.verts.new((x, y, z1)) for x, y in pts]
    bm.faces.new(list(reversed(vb)))
    bm.faces.new(vt)
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm.faces.new((vb[i], vb[j], vt[j], vt[i]))
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob


def box(name, x0, y0, z0, x1, y1, z1, coll):
    return prism(name, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1, coll)


def cylinder(name, cx, cy, cz, r, length, axis, coll, n=32):
    """A cylinder along x, y or z, centred at (cx, cy, cz)."""
    pts = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    ob = prism(name, pts, -length / 2, length / 2, coll)
    ob.rotation_euler = {"x": (0, math.pi / 2, 0), "y": (math.pi / 2, 0, 0), "z": (0, 0, 0)}[axis]
    ob.location = (cx, cy, cz)
    return ob


def cone(name, cx, cy, z0, r, h, coll, n=32):
    """A cone, base radius r at z0, apex h above: the top of a hole drilled up from the bed, with no flat ceiling."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    base = [bm.verts.new((cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n), z0))
            for i in range(n)]
    apex = bm.verts.new((cx, cy, z0 + h))
    bm.faces.new(list(reversed(base)))
    for i in range(n):
        bm.faces.new((base[i], base[(i + 1) % n], apex))
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob


def text(name, s, size, x, y, z0, z1, coll, rot=0.0):
    """Raised text from z0 to z1, centred on (x, y), as a mesh."""
    cu = bpy.data.curves.new(name + "_curve", "FONT")
    cu.body, cu.font, cu.size = s, font, size
    cu.align_x, cu.align_y = "CENTER", "CENTER"
    cu.extrude = (z1 - z0) / 2
    tmp = bpy.data.objects.new(name + "_tmp", cu)
    coll.objects.link(tmp)
    tmp.location, tmp.rotation_euler = (x, y, (z0 + z1) / 2), (0, 0, rot)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    me.transform(tmp.matrix_world)
    coll.objects.unlink(tmp)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob


class Model:
    """A model's parts by colour (for the preview) and its solid union (for the STL)."""

    def __init__(self, name):
        self.name = name
        self.coll = bpy.data.collections.new(name)
        scene.collection.children.link(self.coll)
        self.parts = []   # (object, colour)
        self.cut = bpy.data.collections.new(name + "_cut")   # subtracted from the base

    def add(self, ob, colour):
        self.parts.append((ob, colour))
        return ob

    def solid(self):
        """The base minus the cutters, plus every other part: one manifold mesh, in mm."""
        base = self.parts[0][0]
        others = bpy.data.collections.new(self.name + "_others")
        for ob, _ in self.parts[1:]:
            others.objects.link(ob)
        dup = base.copy()
        dup.data = base.data.copy()
        self.coll.objects.link(dup)
        if self.cut.objects:
            m = dup.modifiers.new("cut", "BOOLEAN")
            m.operation, m.operand_type, m.collection, m.solver = "DIFFERENCE", "COLLECTION", self.cut, "EXACT"
        m = dup.modifiers.new("join", "BOOLEAN")
        m.operation, m.operand_type, m.collection, m.solver = "UNION", "COLLECTION", others, "EXACT"
        bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(dup.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        self.coll.objects.unlink(dup)
        return me


def write_stl(me, path):
    """Binary STL of a mesh, coordinates in mm."""
    import struct
    me.calc_loop_triangles()
    tris = me.loop_triangles
    with open(path, "wb") as f:
        f.write(b"Ration Your RAM prop (scripts/props3d.py), mm".ljust(80, b" "))
        f.write(struct.pack("<I", len(tris)))
        for t in tris:
            f.write(struct.pack("<3f", *t.normal))
            for vi in t.vertices:
                f.write(struct.pack("<3f", *me.vertices[vi].co))
            f.write(b"\0\0")
    return len(tris)


def overhangs(me, limit_deg=45.0):
    """Faces above the bed that face down more steeply than `limit_deg` from vertical: what would need support."""
    out = []
    for p in me.polygons:
        z = min(me.vertices[v].co.z for v in p.vertices)
        # (faces under 0.01 mm2 are boolean slivers on seams, e.g. where a hole meets its cone: nothing to print)
        if z > 0.05 and p.area > 0.01 and p.normal.z < -math.cos(math.radians(limit_deg)):
            out.append((round(z, 2), p.area, tuple(round(c, 1) for c in p.center)))
    return {"faces": len(out), "area_mm2": round(sum(a for _, a, _ in out), 1),
            "z_mm": sorted({z for z, _, _ in out}), "where": sorted({c for _, _, c in out})[:12]}


def check(me):
    bm = bmesh.new()
    bm.from_mesh(me)
    bad = sum(1 for e in bm.edges if not e.is_manifold)
    lo = [min(v.co[i] for v in bm.verts) for i in range(3)]
    hi = [max(v.co[i] for v in bm.verts) for i in range(3)]
    bm.free()
    return {"non_manifold_edges": bad, "size_mm": [round(h - l, 2) for l, h in zip(lo, hi)], "min_z": round(lo[2], 3)}


# ---------------------------------------------------------------------------------------------------- memory sticks
DIMM = {
    # length, height, key-notch centre from the left (pin 1) end, chips (w, h, count), bottom edge bow, notes
    "ddr3": dict(L=133.35, H=30.0, key=54.675, chip=(10.0, 11.0), bow=0.0, chamfer=1.0, latch_y=17.3),
    "ddr4": dict(L=133.35, H=31.25, key=66.0, chip=(7.5, 11.0), bow=0.45, chamfer=2.2, latch_y=17.3),
    "ddr5": dict(L=133.35, H=31.25, key=61.6, chip=(8.0, 11.5), bow=0.0, chamfer=2.2, latch_y=17.3),
}
PCB, PAD, CHIP, LABEL, INK = 1.2, 1.4, 2.2, 2.4, 2.6


def dimm(gen):
    p = DIMM[gen]
    L, H, key = p["L"], p["H"], p["key"]
    m = Model(gen + "_dimm")
    kw, kd = 2.0, 4.2          # key notch width and depth
    lw, ld = 2.6, 3.0          # side latch notch: height and depth
    ch = p["chamfer"]
    # Outline: bottom edge (with the key notch and, on DDR4, a slight bow), chamfered bottom corners, latch notches.
    bottom = [(ch, 0.0)]
    for x in [i * L / 24 for i in range(1, 24)]:
        if x < key - kw / 2 or x > key + kw / 2:
            pass
    xs = sorted({ch, key - kw / 2, key + kw / 2, L - ch} | {L * i / 16 for i in range(1, 16)})
    for x in xs:
        if key - kw / 2 < x < key + kw / 2 or x < ch or x > L - ch:
            continue
        y = -p["bow"] * math.sin(math.pi * (x - ch) / (L - 2 * ch)) if p["bow"] else 0.0
        if abs(x - (key - kw / 2)) < 1e-6:
            bottom += [(x, y), (x, kd - kw / 2)]
            bottom += [(key + kw / 2 * math.cos(a), kd - kw / 2 + kw / 2 * math.sin(a))
                       for a in [math.pi * (1 - k / 8) for k in range(1, 8)]]
            continue
        if abs(x - (key + kw / 2)) < 1e-6:
            bottom += [(x, kd - kw / 2), (x, y)]
            continue
        bottom.append((x, y))
    right = [(L - ch, 0.0), (L, ch), (L, p["latch_y"] - lw / 2), (L - ld, p["latch_y"] - lw / 2),
             (L - ld, p["latch_y"] + lw / 2), (L, p["latch_y"] + lw / 2), (L, H)]
    left = [(0, H), (0, p["latch_y"] + lw / 2), (ld, p["latch_y"] + lw / 2), (ld, p["latch_y"] - lw / 2),
            (0, p["latch_y"] - lw / 2), (0, ch)]
    pts = []
    for q in bottom + right + left:
        if not pts or (abs(q[0] - pts[-1][0]) > 1e-6 or abs(q[1] - pts[-1][1]) > 1e-6):
            pts.append(q)
    m.add(prism("pcb", pts, 0.0, PCB, m.coll), "gray")
    # Contacts: 1.27 mm pitch, 0.75 mm pads, 0.8-4.2 mm up, clear of the key and the ends.
    x = 4.0
    while x + 0.75 < L - 4.0:
        if not (key - kw / 2 - 0.7 < x + 0.75 and x < key + kw / 2 + 0.7):
            m.add(box(f"pad{x:.2f}", x, 0.8, PCB - EPS, x + 0.75, 4.2, PAD, m.coll), "yellow")
        x += 1.27
    # Chips: eight across (DDR5: four each side of the power chip), with the small serial-presence chip.
    cw, chh = p["chip"]
    y0 = 9.5 if gen == "ddr3" else 10.0
    if gen == "ddr5":
        centres = [13.5 + i * 12.0 for i in range(4)] + [L - 13.5 - i * 12.0 for i in range(4)]
        m.add(box("pmic", L / 2 - 3.0, y0 + 2.5, PCB - EPS, L / 2 + 3.0, y0 + 8.5, CHIP - 0.3, m.coll), "black")
        m.add(box("spd", L / 2 - 1.6, y0 + 11.0, PCB - EPS, L / 2 + 1.6, y0 + 14.0, CHIP - 0.5, m.coll), "black")
    else:
        centres = [L / 2 + (i - 3.5) * (15.6 if gen == "ddr3" else 15.0) for i in range(8)]
        m.add(box("spd", L / 2 - 2.0, y0 + chh + 2.0, PCB - EPS, L / 2 + 2.0, y0 + chh + 5.0, CHIP - 0.4, m.coll), "black")
    for i, c in enumerate(sorted(centres)):
        m.add(box(f"chip{i}", c - cw / 2, y0, PCB - EPS, c + cw / 2, y0 + chh, CHIP, m.coll), "black")
    # The label: across two neighbouring chips (DDR5: the inner pair right of the power chip), with the generation in
    # black. It rests on a backing exactly its own size at chip height, so no part of it bridges a gap between chips.
    pair = (4, 5) if gen == "ddr5" else (3, 4)
    lx0, lx1 = sorted(centres)[pair[0]] - cw / 2, sorted(centres)[pair[1]] + cw / 2
    ly0, ly1 = y0 + 1.8, y0 + chh - 1.8
    m.add(box("label_backing", lx0, ly0, PCB - EPS, lx1, ly1, CHIP, m.coll), "black")
    m.add(box("label", lx0, ly0, CHIP - EPS, lx1, ly1, LABEL, m.coll), "white")
    m.add(text("gen", gen.upper(), 5.2, (lx0 + lx1) / 2, (ly0 + ly1) / 2, LABEL - EPS, INK, m.coll), "black")
    plan = [(0.0, "gray", "board"), (PCB, "yellow", "contacts (and each chip's first layer)"),
            (PAD, "black", "chips"), (CHIP, "white", "label"), (LABEL, "black", "label text")]
    return m, plan, {"length": L, "height": H, "key_notch_from_left": key}


# ----------------------------------------------------------------------------------------------------- M.2 NVMe 2280
def nvme():
    m = Model("nvme_m2_2280")
    W, Lg, T = 22.0, 80.0, 0.8
    kx, kw, kd = 16.75, 1.2, 4.6          # M key: notch centre from the left, width, depth (approximate)
    r = 1.75                               # the screw half-hole at the far end
    pts = [(0.5, 0), (kx - kw / 2, 0), (kx - kw / 2, kd - kw / 2)]
    pts += [(kx + kw / 2 * math.cos(a), kd - kw / 2 + kw / 2 * math.sin(a)) for a in [math.pi * (1 - k / 8) for k in range(1, 8)]]
    pts += [(kx + kw / 2, kd - kw / 2), (kx + kw / 2, 0), (W - 0.5, 0), (W, 0.5), (W, Lg - 0.5), (W - 0.5, Lg),
            (W / 2 + r, Lg)]
    pts += [(W / 2 + r * math.cos(a), Lg - r * math.sin(a)) for a in [math.pi * k / 12 for k in range(1, 12)]]
    pts += [(W / 2 - r, Lg), (0.5, Lg), (0, Lg - 0.5), (0, 0.5)]
    m.add(prism("pcb", pts, 0.0, T, m.coll), "black")
    x = 1.2
    while x + 0.6 < W - 1.2:
        if not (kx - kw / 2 - 0.5 < x + 0.6 and x < kx + kw / 2 + 0.5):
            m.add(box(f"pad{x:.2f}", x, 0.6, T - EPS, x + 0.6, 3.8, T + 0.2, m.coll), "yellow")
        x += 1.0
    top = T + 1.0
    m.add(box("controller", 5.5, 7.5, T - EPS, 16.5, 18.5, top, m.coll), "black")
    m.add(box("nand1", 3.0, 24.0, T - EPS, 19.0, 42.0, top, m.coll), "black")
    m.add(box("nand2", 3.0, 48.0, T - EPS, 19.0, 66.0, top, m.coll), "black")
    for i, (cx, cy) in enumerate([(4.0, 70.5), (7.0, 70.5), (15.0, 70.5), (18.0, 70.5), (3.5, 21.0), (18.5, 21.0)]):
        m.add(box(f"cap{i}", cx - 0.8, cy - 0.5, T - EPS, cx + 0.8, cy + 0.5, T + 0.6, m.coll), "black")
    # The sticker over both NAND chips rests on a backing its own size, so it bridges nothing.
    m.add(box("label_backing", 2.5, 23.0, T - EPS, 19.5, 67.0, top, m.coll), "black")
    m.add(box("label", 2.5, 23.0, top - EPS, 19.5, 67.0, top + 0.2, m.coll), "white")
    m.add(text("nvme", "NVMe", 6.5, W / 2, 45.0, top + 0.2 - EPS, top + 0.4, m.coll, rot=math.pi / 2), "black")
    plan = [(0.0, "black", "board"), (T, "yellow", "contacts (and each chip's first layer)"),
            (T + 0.2, "black", "chips"), (top, "white", "label"), (top + 0.2, "black", "label text")]
    return m, plan, {"width": W, "length": Lg, "m_key_from_left": kx}


# ------------------------------------------------------------------------------------------------------- 2.5" SSD
def ssd():
    m = Model("ssd_2_5in")
    W, Lg, Hh = 69.85, 100.0, 7.0
    m.add(box("body", 0, 0, 0, W, Lg, Hh, m.coll), "black")
    # No SATA connector (user: "get rid of the connector on the 2.5" SSD"): its recess needed support.
    cut = m.cut
    # Mounting holes: M3, two on each long side, four underneath (positions approximate).
    for y in (14.0, 90.6):
        cylinder(f"side_l{y}", 0.0, y, 3.0, 1.5, 8.0, "x", cut)
        cylinder(f"side_r{y}", W, y, 3.0, 1.5, 8.0, "x", cut)
    for x in (4.07, W - 4.07):
        for y in (14.0, 90.6):
            cylinder(f"bottom{x}{y}", x, y, 0.0, 1.5, 6.0, "z", cut)          # 3 mm deep
            cone(f"bottom_tip{x}{y}", x, y, 3.0, 1.5, 2.0, cut)                # 53 deg cone, no flat ceiling
    m.add(box("label", 6.0, 12.0, Hh - EPS, W - 6.0, 92.0, Hh + 0.2, m.coll), "white")
    m.add(text("t1", "SOLID STATE", 7.5, W / 2, 58.0, Hh + 0.2 - EPS, Hh + 0.4, m.coll), "black")
    m.add(text("t2", "DRIVE", 7.5, W / 2, 46.0, Hh + 0.2 - EPS, Hh + 0.4, m.coll), "black")
    plan = [(0.0, "black or gray", "body"), (Hh, "white", "label"), (Hh + 0.2, "black", "label text")]
    return m, plan, {"width": W, "length": Lg, "thickness": Hh}


# ----------------------------------------------------------------------------------------------------------- build
models = {}
built = []
for name, fn in [("ddr3_dimm", lambda: dimm("ddr3")), ("ddr4_dimm", lambda: dimm("ddr4")),
                 ("ddr5_dimm", lambda: dimm("ddr5")), ("nvme_m2_2280", nvme), ("ssd_2_5in", ssd)]:
    m, plan, dims = fn()
    me = m.solid()
    info = check(me)
    info["overhangs_over_45deg"] = overhangs(me)
    tris = write_stl(me, OUT / f"{name}.stl")
    top = round(max(v.co.z for v in me.vertices), 3)
    models[name] = {"stl": f"{name}.stl", "triangles": tris, **info, "top_z": top, "dims_mm": dims,
                    "colour_changes": [{"from_z_mm": round(z, 2), "colour": c, "what": w} for z, c, w in plan]}
    built.append((m, me, plan))
    oh = info["overhangs_over_45deg"]
    print(name, json.dumps(models[name]["size_mm"]), "non-manifold edges:", info["non_manifold_edges"],
          f"| overhangs: {oh['faces']} faces, {oh['area_mm2']} mm2, z {oh['z_mm']}", flush=True)
(OUT / "models.json").write_text(json.dumps({"layer_height_mm": 0.2, "units": "mm", "models": models}, indent=1))

# ---------------------------------------------------------------------------------------------------------- preview
# The exported solids themselves, coloured by height exactly as the filament changes will colour them.
def band_material(name, plan):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.5
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    rng = nt.nodes.new("ShaderNodeMapRange")
    rng.inputs["From Min"].default_value, rng.inputs["From Max"].default_value = 0.0, 10.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    els = ramp.color_ramp.elements
    while len(els) > 1:
        els.remove(els[-1])
    for i, (z, colour, _) in enumerate(plan):
        rgb = COLOURS["black" if colour.startswith("black") else colour]
        e = els[0] if i == 0 else els.new(min(0.999, (z + 0.001) / 10.0))
        if i == 0:
            e.position = 0.0
        e.color = (*rgb, 1)
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], rng.inputs["Value"])
    nt.links.new(rng.outputs["Result"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


layout = {"ddr3_dimm": (0, 0, 0), "ddr4_dimm": (0, 40, 0), "ddr5_dimm": (0, 80, 0), "nvme_m2_2280": (150, 0, 0),
          "ssd_2_5in": (185, 0, 0)}
for m, me, plan in built:
    for ob, _ in m.parts:
        ob.hide_render = True
    ob = bpy.data.objects.new(m.name + "_solid", me)
    scene.collection.objects.link(ob)
    me.materials.clear()   # the boolean leaves an empty slot that every face points at
    me.materials.append(band_material(m.name + "_bands", plan))
    ob.location = layout[m.name]
ground = box("ground", -60, -60, -0.01, 320, 190, 0.0, scene.collection)
gm = bpy.data.materials.new("ground")
gm.use_nodes = True
gm.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (0.72, 0.68, 0.6, 1)
ground.data.materials.append(gm)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
scene.collection.objects.link(cam)
cam.data.lens, cam.data.clip_end = 50, 5000
cam.location = (118, -175, 255)
cam.rotation_euler = (math.radians(41), 0, 0)
scene.camera = cam
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy = 3.5
sun.rotation_euler = (math.radians(40), math.radians(-25), math.radians(20))
scene.collection.objects.link(sun)
world = bpy.data.worlds.new("w")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.5, 0.5, 0.5, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
scene.world = world
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 64
scene.render.resolution_x, scene.render.resolution_y = 1800, 1100
scene.render.filepath = str(OUT / "preview.png")
bpy.ops.render.render(write_still=True)
print("preview", scene.render.filepath, flush=True)
# A close look at the near ends: the SSD's side holes and label, the M.2's contacts and key.
cam.data.lens = 60
cam.location = (196, -72, 46)
cam.rotation_euler = (math.radians(66), 0, math.radians(-8))
scene.render.resolution_x, scene.render.resolution_y = 1400, 900
scene.render.filepath = str(OUT / "preview_connectors.png")
bpy.ops.render.render(write_still=True)
print("preview", scene.render.filepath, flush=True)
