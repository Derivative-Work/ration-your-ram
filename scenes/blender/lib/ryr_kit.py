"""Ration Your RAM's render kit: the rendered shots' sets, props, lights and cameras (user, Nov 26: "Let's do some of
these are as renders and/or Remotion to speed this up").

Everything is procedural and deterministic (no unseeded random calls), so a rebuild gives the same frames. Printed
things carry the same artwork as the printables: Remotion renders it (video/src/props/Props.jsx, the Prop* and Tex*
compositions) and the kit maps it onto paper, card and boxes. Numbers on them come from facts.json through that
artwork, never from here. The probes are the series' probe, built by Sandbox Rhapsody's kit unchanged
(scenes/blender/vendor/README.md); the LED colours are Sandbox Rhapsody's amber and Not Yet's standby green.

Units are metres; the picture is 16:9, 1920 x 1080 at the timeline's 24 fps (was the 4:3 frame, 1440 x 1080, until Nov 27). Shots live in
scenes/blender/shots/ and render with

    blender -b --factory-startup --python scenes/blender/shots/<shot>.py -- [--frames 1,40] [--samples 64]

through scripts/logged.py (the GPU is logged like any other run). Frames go to renders/<SHOT>/<YYYYmmdd-HHMMSS>/.
"""
import datetime as dt
import hashlib
import json
import math
import subprocess
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

REPO = Path(__file__).resolve().parents[3]
TEX = REPO / "assets/render/textures"
PROPS = REPO / "deliverables/props_2026-11-26"
HOARD = REPO / "deliverables/props_hoard_2026-11-26"
VENDOR = REPO / "scenes/blender/vendor"
sys.path.insert(0, str(VENDOR / "sandbox_rhapsody/scenes/blender/lib"))
import sr_kit as K  # noqa: E402  the probe chassis, unchanged

K.LOOK["palette"]["standby"] = json.loads((VENDOR / "not_yet/config/look.json").read_text())["palette"]["standby"]
TL = json.loads((REPO / "video/src/data/timeline.json").read_text())
FPS = TL["fps"]
HOLES = json.loads((TEX / "book_holes.json").read_text())

# Paper sizes: the ration books are Letter landscape folded in half (5.5 x 8.5 in leaves).
IN = 0.0254
LEAF_W, LEAF_H = 5.5 * IN, 8.5 * IN
CARD = 0.0004          # card stock, one leaf


# ---------------------------------------------------------------- arguments, timing

def args():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = {"frames": None, "samples": 64, "size": (1920, 1080)}
    i = 0
    while i < len(a):
        if a[i] == "--frames":
            out["frames"] = [int(x) for x in a[i + 1].split(",")]
            i += 2
        elif a[i] == "--samples":
            out["samples"] = int(a[i + 1])
            i += 2
        elif a[i] == "--size":
            w, h = a[i + 1].split("x")
            out["size"] = (int(w), int(h))
            i += 2
        else:
            raise SystemExit(f"unknown argument {a[i]}")
    return out


def shot(sid):
    return next(s for s in TL["shots"] if s["id"] == sid)


def window(wid):
    """An insert window cut into a shot (timeline insert_windows, e.g. S02 in S16): its parent shot and the window."""
    for s in TL["shots"]:
        for w in s.get("insert_windows", []):
            if w["id"] == wid:
                return s, w
    raise KeyError(wid)


def timing(sid):
    try:
        s = shot(sid)
        return {k: s[k] for k in ("start", "end", "from_frame", "to_frame")}
    except StopIteration:
        # A shot that plays under another (S01 under S03's countdown): the other shot's span.
        under = next((s for s in TL["shots"] if (s.get("underlay") or {}).get("id") == sid), None)
        if under:
            return {"under": under["id"], **{k: under[k] for k in ("start", "end", "from_frame", "to_frame")}}
        s, w = window(sid)
        return {"insert_in": s["id"], "from": w["from"], "frames": w["frames"],
                "start": round(s["start"] + w["from"] / FPS, 3), "end": round(s["start"] + (w["from"] + w["frames"]) / FPS, 3)}


def frames_of(sid):
    t = timing(sid)
    return t["frames"] if "frames" in t else t["to_frame"] - t["from_frame"]


def _words():
    d = json.loads((REPO / "timing" / Path(TL["mix"]).parent.name / "whisper_Sung.json").read_text())
    return [w for s in d["segments"] for w in s["words"]]


def cue(sid, phrase, after_s=None, end=False):
    """The shot-local frame where `phrase` is sung (its first word's start, or with end=True its last word's end),
    from the timing map's transcript; the first match at or after `after_s` (default: the shot's start)."""
    s = shot(sid)
    ws, want = _words(), [x.lower().strip(".,!?") for x in phrase.split()]
    t0 = s["start"] if after_s is None else after_s
    for i in range(len(ws) - len(want) + 1):
        if ws[i]["start"] + 1e-6 < t0:
            continue
        if [w["w"].lower().strip(".,!?") for w in ws[i:i + len(want)]] == want:
            t = ws[i + len(want) - 1]["end"] if end else ws[i]["start"]
            return round((t - s["start"]) * FPS)
    raise KeyError(f"{phrase!r} not sung in {sid}")


# ---------------------------------------------------------------- colour and materials

def lin(hexstr, a=1.0):
    return K.lin(hexstr, a)


def principled(name, color, rough=0.5, metal=0.0, spec=0.5, coat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(color) if isinstance(color, str) else color
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = spec
    b.inputs["Coat Weight"].default_value = coat
    return m


def _img(path, colorspace="sRGB"):
    im = bpy.data.images.load(str(path), check_existing=True)
    im.colorspace_settings.name = colorspace
    return im


def _tex(nt, path, vector=None, colorspace="sRGB", extension="CLIP"):
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = _img(path, colorspace)
    t.interpolation = "Cubic"
    t.extension = extension
    if vector is not None:
        nt.links.new(vector, t.inputs["Vector"])
    return t


def sheet(name, top, bottom=None, holes=None, keep="paper", rough=0.72):
    """Printed card, two-sided: `top` on the face the mesh's normal points from, `bottom` on the back, read at
    (1 - u, v): a folded sheet's two sides mirror each other across the fold. `holes` (a mask in `top`'s coordinates,
    white = hole) cuts torn-out stamps away: keep="paper" keeps the sheet and drops the holes, keep="stamp" keeps only
    the hole (a torn-out stamp, mapped onto the same sheet)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.25
    uv = nt.nodes.new("ShaderNodeUVMap")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    t_top = _tex(nt, top, uv.outputs["UV"])
    color = t_top.outputs["Color"]
    if bottom is not None:
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(uv.outputs["UV"], sep.inputs[0])
        inv = nt.nodes.new("ShaderNodeMath")
        inv.operation = "SUBTRACT"
        inv.inputs[0].default_value = 1.0
        nt.links.new(sep.outputs["X"], inv.inputs[1])
        comb = nt.nodes.new("ShaderNodeCombineXYZ")
        nt.links.new(inv.outputs[0], comb.inputs["X"])
        nt.links.new(sep.outputs["Y"], comb.inputs["Y"])
        t_bot = _tex(nt, bottom, comb.outputs[0])
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        nt.links.new(geo.outputs["Backfacing"], mix.inputs["Factor"])
        nt.links.new(t_top.outputs["Color"], mix.inputs[6])
        nt.links.new(t_bot.outputs["Color"], mix.inputs[7])
        color = mix.outputs[2]
    nt.links.new(color, b.inputs["Base Color"])
    if holes is not None:
        t_h = _tex(nt, holes, uv.outputs["UV"], colorspace="Non-Color")
        a = t_h.outputs["Color"]
        if keep == "paper":
            inv2 = nt.nodes.new("ShaderNodeMath")
            inv2.operation = "SUBTRACT"
            inv2.inputs[0].default_value = 1.0
            nt.links.new(a, inv2.inputs[1])
            a = inv2.outputs[0]
        nt.links.new(a, b.inputs["Alpha"])
        m.surface_render_method = "DITHERED"
        m.use_transparent_shadow = True
    return m


def image_mat(name, path, rough=0.6, coat=0.0):
    m = principled(name, "#ffffff", rough, coat=coat)
    nt = m.node_tree
    uv = nt.nodes.new("ShaderNodeUVMap")
    t = _tex(nt, path, uv.outputs["UV"])
    nt.links.new(t.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
    return m


def wood(name, light="#9a6b43", dark="#5c3a22", scale=6.0, rough=0.45, coat=0.25):
    """Varnished wood: fine grain streaks along X (noise stretched across the grain), with slow figure on top."""
    m = principled(name, light, rough, coat=coat)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale * 0.6, scale * 22.0, scale * 22.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    grain = nt.nodes.new("ShaderNodeTexNoise")
    grain.inputs["Scale"].default_value = 1.0
    grain.inputs["Detail"].default_value = 9.0
    grain.inputs["Roughness"].default_value = 0.62
    grain.inputs["Distortion"].default_value = 0.4
    nt.links.new(mp.outputs[0], grain.inputs["Vector"])
    figure = nt.nodes.new("ShaderNodeTexNoise")
    figure.inputs["Scale"].default_value = scale * 0.8
    figure.inputs["Detail"].default_value = 2.0
    nt.links.new(tc.outputs["Object"], figure.inputs["Vector"])
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "FLOAT"
    mx.inputs["Factor"].default_value = 0.3
    nt.links.new(grain.outputs["Fac"], mx.inputs[2])
    nt.links.new(figure.outputs["Fac"], mx.inputs[3])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[1].position = 0.65
    ramp.color_ramp.elements[0].color = lin(dark)
    ramp.color_ramp.elements[1].color = lin(light)
    nt.links.new(mx.outputs[0], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.04
    nt.links.new(grain.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def cork(name="cork"):
    m = principled(name, "#a27a4c", 0.9, spec=0.2)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 520.0
    n1.inputs["Detail"].default_value = 6.0
    v = nt.nodes.new("ShaderNodeTexVoronoi")
    v.inputs["Scale"].default_value = 420.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.40
    ramp.color_ramp.elements[1].position = 0.62
    ramp.color_ramp.elements[0].color = lin("#4f331b")
    ramp.color_ramp.elements[1].color = lin("#c39a66")
    mx = nt.nodes.new("ShaderNodeMath")
    mx.operation = "MULTIPLY"
    nt.links.new(n1.outputs["Fac"], mx.inputs[0])
    nt.links.new(v.outputs["Distance"], mx.inputs[1])
    nt.links.new(n1.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.7
    nt.links.new(mx.outputs[0], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def plaster(name="wall", color="#d9cdb4"):
    m = principled(name, color, 0.95, spec=0.1)
    nt = m.node_tree
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 40.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.05
    nt.links.new(n.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], nt.nodes["Principled BSDF"].inputs["Normal"])
    return m


# ---------------------------------------------------------------- geometry

def link(o, coll=None):
    (coll or bpy.context.scene.collection).objects.link(o)
    return o


def mesh(name, verts, faces, mat=None, uvs=None, parent=None, loc=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    if uvs is not None:
        layer = me.uv_layers.new(name="UVMap")
        for poly in me.polygons:
            for li in poly.loop_indices:
                layer.data[li].uv = uvs[me.loops[li].vertex_index]
    me.update()
    o = bpy.data.objects.new(name, me)
    link(o)
    o.location = loc
    if mat:
        o.data.materials.append(mat)
    if parent:
        o.parent = parent
    return o


def plane(name, x0, y0, x1, y1, mat=None, uv=(0, 0, 1, 1), z=0.0, parent=None, cuts=0):
    """A flat rectangle at height z, UVs spanning `uv` = (u0, v0, u1, v1) in Blender's convention (v up).
    `cuts` subdivides it (for bending)."""
    n = cuts + 1
    verts, uvs, faces = [], [], []
    for j in range(n + 1):
        for i in range(n + 1):
            fx, fy = i / n, j / n
            verts.append((x0 + (x1 - x0) * fx, y0 + (y1 - y0) * fy, z))
            uvs.append((uv[0] + (uv[2] - uv[0]) * fx, uv[1] + (uv[3] - uv[1]) * fy))
    for j in range(n):
        for i in range(n):
            a = j * (n + 1) + i
            faces.append((a, a + 1, a + n + 2, a + n + 1))
    return mesh(name, verts, faces, mat, uvs, parent)


def box(name, size, loc=(0, 0, 0), mat=None, parent=None, bevel=0.0, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if mat:
        o.data.materials.append(mat)
    if parent:
        o.parent = parent
    if bevel:
        md = o.modifiers.new("bevel", "BEVEL")
        md.width = bevel
        md.segments = 2
    return o


def cylinder(name, r, depth, loc=(0, 0, 0), mat=None, parent=None, rot=(0, 0, 0), verts=48):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc, rotation=rot, vertices=verts)
    o = bpy.context.active_object
    o.name = name
    if mat:
        o.data.materials.append(mat)
    if parent:
        o.parent = parent
    return o


def empty(name, loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    e.location = loc
    e.rotation_euler = rot
    link(e)
    if parent:
        e.parent = parent
    return e


def textured_box(name, dims, faces, loc=(0, 0, 0), rot=(0, 0, 0), parent=None):
    """A box whose six faces each carry their own material: faces = {"+x": mat, "-x": ..., "+y", "-y", "+z", "-z"},
    each image upright as seen from outside with +z up (top and bottom: read with -y at the bottom). A face given as
    (mat, r) turns its image r quarter turns."""
    w, d, h = (x / 2 for x in dims)
    V, F, U, M = [], [], [], []
    quads = {  # corners counter-clockwise seen from outside, starting bottom-left of the image
        "-y": [(-w, -d, -h), (w, -d, -h), (w, -d, h), (-w, -d, h)],
        "+y": [(w, d, -h), (-w, d, -h), (-w, d, h), (w, d, h)],
        "+x": [(w, -d, -h), (w, d, -h), (w, d, h), (w, -d, h)],
        "-x": [(-w, d, -h), (-w, -d, -h), (-w, -d, h), (-w, d, h)],
        "+z": [(-w, -d, h), (w, -d, h), (w, d, h), (-w, d, h)],
        "-z": [(-w, d, -h), (w, d, -h), (w, -d, -h), (-w, -d, -h)],
    }
    mats = []
    me = bpy.data.meshes.new(name)
    for k, q in quads.items():
        base = len(V)
        V += q
        F.append((base, base + 1, base + 2, base + 3))
        mats.append(faces[k] if isinstance(faces[k], tuple) else (faces[k], 0))
    me.from_pydata(V, [], F)
    layer = me.uv_layers.new(name="UVMap")
    corner = [(0, 0), (1, 0), (1, 1), (0, 1)]
    for p, (_, r) in zip(me.polygons, mats):
        for n, li in enumerate(p.loop_indices):
            layer.data[li].uv = corner[(n + r) % 4]
    mats = [m for m, _ in mats]
    uniq = []
    for m in mats:
        if m not in uniq:
            uniq.append(m)
            me.materials.append(m)
    for p, m in zip(me.polygons, mats):
        p.material_index = uniq.index(m)
    me.update()
    o = bpy.data.objects.new(name, me)
    link(o)
    o.location, o.rotation_euler = loc, rot
    if parent:
        o.parent = parent
    md = o.modifiers.new("bevel", "BEVEL")
    md.width = 0.0015
    md.segments = 2
    md.harden_normals = True
    return o


def key(o, path, frame, value, index=-1, interp="BEZIER"):
    """Set o.<path> (or one channel of it) to `value` and key it at `frame`. `path` may reach into the object, e.g.
    'modifiers["curl"].angle' or 'data.lens' (keyed on the object's data)."""
    if path.startswith("data."):
        return key(o.data, path[5:], frame, value, index, interp)
    owner, attr = (o.path_resolve(path.rsplit(".", 1)[0]), path.rsplit(".", 1)[1]) if "." in path else (o, path)
    if index >= 0:
        getattr(owner, attr)[index] = value
    else:
        setattr(owner, attr, value)
    o.keyframe_insert(path, index=index, frame=frame)
    for fc in _all_fcurves(o):
        if fc.data_path == path and (index < 0 or fc.array_index == index):
            for kp in fc.keyframe_points:
                if abs(kp.co.x - frame) < 0.5:
                    kp.interpolation = interp


def _fcurves(ad):
    """Blender 5's layered actions: the f-curves of this datablock's slot."""
    out = []
    for layer in ad.action.layers:
        for strip in layer.strips:
            cb = strip.channelbag(ad.action_slot)
            if cb:
                out += list(cb.fcurves)
    return out


def keyprop(o, name, frame, value, interp="BEZIER"):
    o[name] = value
    o.keyframe_insert(f'["{name}"]', frame=frame)
    for fc in _all_fcurves(o):
        if fc.data_path == f'["{name}"]':
            for kp in fc.keyframe_points:
                if abs(kp.co.x - frame) < 0.5:
                    kp.interpolation = interp


def _all_fcurves(o):
    ad = o.animation_data
    if not ad or not ad.action:
        return []
    return list(ad.action.fcurves) if hasattr(ad.action, "fcurves") else _fcurves(ad)


# ---------------------------------------------------------------- the ration books

def booklet(name, outside, inside, loc=(0, 0, 0), rot_z=0.0, holes=True, stamps=(), parent=None):
    """A ration book: one outside and one inside sheet, Letter landscape, folded in half (as the printables).
    Spine along +y at x=0; the back leaf lies at z=0 over x 0..LEAF_W, stamps up; the front cover hangs on
    `<name>.hinge` (rotation y: 0 closed, -pi open flat to the left). With `holes`, the stamps tear out of the
    stamp page: every stamp's hole is cut, and the stamps in `stamps` (0-7, the printables' order) are their own
    objects on `<name>.stamp<k>.hinge` (rotation x below 0 peels a stamp up from its lower edge). Returns a dict."""
    root = empty(name, loc, parent, (0, 0, rot_z))
    back_mat = sheet(f"{name}.back", inside, outside, TEX / "book_holes.png" if holes else None, "paper")
    back = plane(f"{name}.back", 0, 0, LEAF_W, LEAF_H, back_mat, (0.5, 0, 1, 1), 0.0, root)
    hinge = empty(f"{name}.hinge", (0, 0, CARD * 2), root)
    front = plane(f"{name}.front", 0, 0, LEAF_W, LEAF_H, sheet(f"{name}.front", outside, inside), (0.5, 0, 1, 1), 0.0, hinge)
    # The inside sheet's fold: a sliver of spine so the closed book has an edge.
    spine = plane(f"{name}.spine", -CARD, 0, 0, LEAF_H, principled(f"{name}.spine", "#e9dcc0", 0.8), z=0.0, parent=root)
    spine.rotation_euler = (0, -math.pi / 2, 0)
    out = {"root": root, "hinge": hinge, "back": back, "front": front, "stamps": {}}
    if holes:
        stamp_mat = sheet(f"{name}.stamp", inside, outside, TEX / "book_holes.png", "stamp")
        W, H = HOLES["size"]
        for s in HOLES["stamps"]:
            if s["k"] not in stamps:
                continue
            x0, y0, w, h = s["hole_px"]
            pad = 6
            u0, u1 = (x0 - pad) / W, (x0 + w + pad) / W
            v0, v1 = 1 - (y0 + h + pad) / H, 1 - (y0 - pad) / H
            X0, X1 = (u0 - 0.5) * 2 * LEAF_W, (u1 - 0.5) * 2 * LEAF_W
            Y0, Y1 = v0 * LEAF_H, v1 * LEAF_H
            sh = empty(f"{name}.stamp{s['k']}.hinge", ((X0 + X1) / 2, Y1, 0.00005), root)
            st = plane(f"{name}.stamp{s['k']}", X0 - (X0 + X1) / 2, Y0 - Y1, X1 - (X0 + X1) / 2, 0, stamp_mat,
                       (u0, v0, u1, v1), 0.0, sh, cuts=10)
            bend = st.modifiers.new("curl", "SIMPLE_DEFORM")
            bend.deform_method = "BEND"
            bend.deform_axis = "X"
            bend.angle = 0.0
            bend.origin = sh
            out["stamps"][s["k"]] = {"hinge": sh, "stamp": st, "curl": bend}
    return out


# ---------------------------------------------------------------- memory, the bin

DIMM = {  # from scripts/props3d.py (the printable models): real outlines, key notch from the left end, chip size, mm
    "ddr3": dict(L=133.35, H=30.0, key=54.675, chip=(10.0, 11.0), bow=0.0, pcb="#1d4f2c"),
    "ddr4": dict(L=133.35, H=31.25, key=66.0, chip=(7.5, 11.0), bow=0.45, pcb="#1f5a32"),
    "ddr5": dict(L=133.35, H=31.25, key=61.6, chip=(8.0, 11.5), bow=0.0, pcb="#1b3f2a"),
}
_MATS = {}


def _m(key_, fn):
    if key_ not in _MATS:
        _MATS[key_] = fn()
    return _MATS[key_]


def dimm(name, gen="ddr4", loc=(0, 0, 0), rot=(0, 0, 0), parent=None):
    """A memory stick for rendering (the printable models' outline, real materials): green board in the plane
    x-z (length along x, contacts at z=0, chips on both faces), gold contacts at JEDEC's 0.85 mm pitch, black chips,
    the label from TexDimmLabel. Origin at the board's centre. Returns the root empty."""
    p = DIMM[gen]
    mm = 0.001
    L, H, T = p["L"] * mm, p["H"] * mm, 1.2 * mm
    root = empty(name, loc, parent, rot)
    pcb = _m(f"pcb_{gen}", lambda: principled(f"pcb_{gen}", p["pcb"], 0.35, coat=0.6))
    gold = _m("gold", lambda: principled("gold", "#d9a441", 0.25, metal=1.0))
    chip = _m("chip", lambda: principled("chip", "#151515", 0.55))
    # board outline with the key notch, extruded along y
    kw, kd, ch = 2.0 * mm, 4.2 * mm, 2.2 * mm
    k0, k1 = p["key"] * mm - kw / 2, p["key"] * mm + kw / 2
    out = [(ch, 0), (k0, 0), (k0, kd), (k1, kd), (k1, 0), (L - ch, 0), (L, ch), (L, H), (0, H), (0, ch)]
    board = mesh(f"{name}.pcb", [(x - L / 2, 0, z - H / 2) for x, z in out], [tuple(range(len(out)))], parent=root)
    sol = board.modifiers.new("thickness", "SOLIDIFY")
    sol.thickness = T
    sol.offset = 0.0
    board.data.materials.append(pcb)
    for side in (-1, 1):
        # contacts: two arrays either side of the key
        for x0, x1 in ((ch + 1.5 * mm, k0 - 0.6 * mm), (k1 + 0.6 * mm, L - ch - 1.5 * mm)):
            n = int((x1 - x0) / (0.85 * mm))
            pad = box(f"{name}.pads{side}{x0:.3f}", (0.55 * mm, 0.05 * mm, 3.6 * mm),
                      (x0 - L / 2 + 0.3 * mm, side * (T / 2 + 0.02 * mm), 0.6 * mm + 1.8 * mm - H / 2), gold, root)
            arr = pad.modifiers.new("pins", "ARRAY")
            arr.count = n
            arr.use_relative_offset = False
            arr.use_constant_offset = True
            arr.constant_offset_displace = (0.85 * mm, 0, 0)
        cw, chh = p["chip"][0] * mm, p["chip"][1] * mm
        for i in range(8):
            cx = (i - 3.5) * 15.0 * mm
            box(f"{name}.chip{side}{i}", (cw, 1.0 * mm, chh), (cx, side * (T / 2 + 0.5 * mm), 10.0 * mm + chh / 2 - H / 2), chip, root,
                bevel=0.2 * mm)
    lab = _m(f"label_{gen}", lambda: image_mat(f"label_{gen}", TEX / f"dimm-label_{gen}.png", 0.5))
    lw, lh = 34.0 * mm, 34.0 * mm * 330 / 1100
    lab_o = plane(f"{name}.label", -lw / 2, -lh / 2, lw / 2, lh / 2, lab, parent=root)
    lab_o.rotation_euler = (math.pi / 2, 0, 0)
    lab_o.location = (-15 * mm, -(T / 2 + 1.05 * mm), 10.0 * mm + 5.5 * mm - H / 2)
    return root


def crate(name="bin", loc=(0, 0, 0), rot_z=0.0, w=0.40, d=0.30, h=0.30, parent=None):
    """S18's scrap-drive bin: a slatted wooden crate, open on top, the printed label (scrap-bin-label.png) tacked
    on its front (-y). Origin at the floor, centre. Returns (root, label object)."""
    root = empty(name, loc, parent, (0, 0, rot_z))
    wd = _m("crate_wood", lambda: wood("crate_wood", "#b08a5c", "#6e4f30", 9.0, 0.7, 0.0))
    dark = _m("crate_inside", lambda: principled("crate_inside", "#2a211a", 0.9))
    t, slat_h, gap = 0.016, 0.07, 0.012
    n = int(h // (slat_h + gap))
    for i in range(n):
        z = 0.02 + i * (slat_h + gap) + slat_h / 2
        box(f"{name}.front{i}", (w, t, slat_h), (0, -d / 2 + t / 2, z), wd, root, 0.002)
        box(f"{name}.back{i}", (w, t, slat_h), (0, d / 2 - t / 2, z), wd, root, 0.002)
        # the side slats run along y: built along x and turned, so the grain runs down their length
        box(f"{name}.left{i}", (d - 2 * t, t, slat_h), (-w / 2 + t / 2, 0, z), wd, root, 0.002, rot=(0, 0, math.pi / 2))
        box(f"{name}.right{i}", (d - 2 * t, t, slat_h), (w / 2 - t / 2, 0, z), wd, root, 0.002, rot=(0, 0, math.pi / 2))
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f"{name}.post{sx}{sy}", (0.03, 0.03, h), (sx * (w / 2 - 0.015), sy * (d / 2 - 0.015) - sy * 0.002, h / 2), wd, root, 0.003)
    box(f"{name}.floor", (w - 2 * t, d - 2 * t, 0.012), (0, 0, 0.026), dark, root)
    lw = min(w - 0.06, 0.2794 * 0.95)
    lh = lw * 2550 / 3300
    lab = plane(f"{name}.label", -lw / 2, -lh / 2, lw / 2, lh / 2,
                _m("bin_label", lambda: image_mat("bin_label", PROPS / "scrap-bin-label.png", 0.75)), parent=root)
    lab.rotation_euler = (math.pi / 2, 0, 0)
    lab.location = (0, -d / 2 - 0.0012, 0.02 + (n * (slat_h + gap)) / 2)
    return root, lab


def scrap_fill(root, w, d, z, seed=4):
    """Scrap already in the bin: old sticks lying at angles (deterministic), so the bin isn't empty.
    Superseded by scrap_heap (user, Nov 26: "bin of RAM: the false floor is visible"); kept for the first renders."""
    import random
    rng = random.Random(seed)
    for i in range(9):
        gen = ["ddr3", "ddr3", "ddr5"][i % 3]
        x = (rng.random() - 0.5) * (w - 0.16)
        y = (rng.random() - 0.5) * (d - 0.1)
        dimm(f"{root.name}.scrap{i}", gen, (x, y, z + 0.006 * i), (math.pi / 2 + rng.uniform(-0.15, 0.15), 0, rng.uniform(0, math.pi)), root)


def scrap_heap(root, w, d, heap, seed=4, layers=3, grid=(4, 4)):
    """The scrap in the bin, piled to `heap` (m above the crate's floor): a dark core (unseen) under `layers` layers of
    old sticks, each layer a jittered grid of sticks at any angle, packed so nothing under them shows (user, Nov 26:
    "bin of RAM: the false floor is visible"). Deterministic. Returns the pile's top, for things that land on it."""
    import random
    rng = random.Random(seed)
    box(f"{root.name}.core", (w, d, heap - 0.03), (0, 0, 0.03 + (heap - 0.03) / 2),
        _m("heap_core", lambda: principled("heap_core", "#120f0c", 0.9)), root)
    L, Hs = DIMM["ddr3"]["L"] * 0.001, DIMM["ddr3"]["H"] * 0.001
    nx, ny = grid
    i, top = 0, heap
    for layer in range(layers):
        for gx in range(nx):
            for gy in range(ny):
                yaw = rng.uniform(0, math.pi)
                ex = L / 2 * abs(math.cos(yaw)) + Hs / 2 * abs(math.sin(yaw))
                ey = L / 2 * abs(math.sin(yaw)) + Hs / 2 * abs(math.cos(yaw))
                x = ((gx + 0.5 + rng.uniform(-0.45, 0.45)) / nx - 0.5) * w
                y = ((gy + 0.5 + rng.uniform(-0.45, 0.45)) / ny - 0.5) * d
                x = max(-w / 2 + ex, min(w / 2 - ex, x))
                y = max(-d / 2 + ey, min(d / 2 - ey, y))
                z = heap + 0.003 + layer * 0.0042 + (gx * ny + gy) * 0.0003
                gen = ["ddr3", "ddr3", "ddr5"][i % 3]
                dimm(f"{root.name}.scrap{i}", gen, (x, y, z),
                     (math.pi / 2 + rng.uniform(-0.12, 0.12), rng.uniform(-0.05, 0.05), yaw), root)
                top = max(top, z + 0.0016 + L / 2 * 0.05)
                i += 1
    return top


# ---------------------------------------------------------------- probes

def probe(name, led_role, loc=(0, 0, 0), scale=1.0):
    """The series' probe (Sandbox Rhapsody's sr_kit.probe, unchanged): a polished sphere, one lens, one LED, two
    thin arms. led_role "amber" is Sandbox Rhapsody's, "standby" Not Yet's crib probe's."""
    return K.probe(name, loc, led_role, 1.0, scale)


# ---------------------------------------------------------------- lights, camera, world, render

def world(color="#2a241d", strength=1.0):
    w = bpy.data.worlds.new("world")
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = lin(color)
    bg.inputs["Strength"].default_value = strength
    bpy.context.scene.world = w
    return w


def area(name, loc, target, power, size, color="#fff1dc", shape="RECTANGLE", size_y=None):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy = power
    ld.color = lin(color)[:3]
    ld.shape = shape
    ld.size = size
    if size_y:
        ld.size_y = size_y
    o = bpy.data.objects.new(name, ld)
    link(o)
    o.location = loc
    aim(o, target)
    return o


def aim(o, target):
    d = Vector(target) - Vector(o.location)
    o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def camera(name, loc, target, lens=50.0, fstop=None, focus=None):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_width = 36.0
    # 16:9 without pillarboxing (user, Nov 27: "Let's drop the letterboxing"; production log 144): the sensor is fitted
    # to the height, 27 mm, which was the 4:3 frame's (36 x 1080/1440), so every shot keeps its vertical framing and
    # its lens, and gains width at the sides.
    cd.sensor_fit = "VERTICAL"
    cd.sensor_height = 27.0
    o = bpy.data.objects.new(name, cd)
    link(o)
    o.location = loc
    tgt = empty(f"{name}.target", target)
    c = o.constraints.new("TRACK_TO")
    c.target = tgt
    c.track_axis = "TRACK_NEGATIVE_Z"
    c.up_axis = "UP_Y"
    if fstop:
        cd.dof.use_dof = True
        cd.dof.aperture_fstop = fstop
        cd.dof.focus_object = focus or tgt
    bpy.context.scene.camera = o
    return o, tgt


def table(name="table", size=(3.0, 2.0), z=0.0, mat=None):
    return plane(name, -size[0] / 2, -size[1] / 2, size[0] / 2, size[1] / 2, mat or wood("table_wood"), z=z)


def setup(frames, a):
    s = bpy.context.scene
    s.render.engine = "BLENDER_EEVEE"
    s.render.resolution_x, s.render.resolution_y = a["size"]
    s.render.resolution_percentage = 100
    s.render.fps = FPS
    s.frame_start, s.frame_end = 0, frames - 1
    ee = s.eevee
    ee.taa_render_samples = a["samples"]
    ee.use_raytracing = True
    ee.ray_tracing_options.resolution_scale = "1"
    ee.use_shadows = True
    ee.shadow_pool_size = "1024"
    ee.fast_gi_method = "GLOBAL_ILLUMINATION"
    s.render.use_motion_blur = True
    s.render.motion_blur_shutter = 0.5
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGB"
    s.render.image_settings.color_depth = "8"
    return s


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _MATS.clear()


def _sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def render(sid, a, note=""):
    """Render the shot (every frame, or a's --frames) to renders/<sid>/<YYYYmmdd-HHMMSS>[-stills]/, with
    render.json and the scene's .blend."""
    s = bpy.context.scene
    K.rebind_drivers()
    K.refresh()
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S") + ("-stills" if a["frames"] else "")
    out = REPO / "renders" / sid / stamp
    (out / "frames").mkdir(parents=True)
    images = sorted({str(Path(bpy.path.abspath(i.filepath)).resolve()) for i in bpy.data.images if i.filepath})
    rev = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    meta = {"shot": sid, "note": note, "frames": a["frames"] or [s.frame_start, s.frame_end],
            "frame_count": s.frame_end - s.frame_start + 1, "fps": FPS,
            "timeline": timing(sid),
            "size": list(a["size"]), "engine": s.render.engine, "samples": a["samples"],
            "view": [s.view_settings.view_transform, s.view_settings.look], "blender": bpy.app.version_string,
            "git": rev, "script": sys.argv[sys.argv.index("--python") + 1] if "--python" in sys.argv else None,
            "textures": {str(Path(p).relative_to(REPO)): _sha(p) for p in images if Path(p).is_relative_to(REPO)},
            "started_at": dt.datetime.now().isoformat(timespec="seconds")}
    bpy.ops.wm.save_as_mainfile(filepath=str(out / "scene.blend"), relative_remap=True)
    if a["frames"]:
        for f in a["frames"]:
            s.frame_set(f)
            s.render.filepath = str(out / "frames" / f"{f:04d}.png")
            bpy.ops.render.render(write_still=True)
    else:
        s.render.filepath = str(out / "frames") + "/"
        bpy.ops.render.render(animation=True)
    meta["ended_at"] = dt.datetime.now().isoformat(timespec="seconds")
    (out / "render.json").write_text(json.dumps(meta, indent=1))
    print("RENDERED", out.relative_to(REPO))
    return out
