"""Check a saved S39 scene's people on the mesh (user, Nov 27: "check the family, particularly for intersecting hands
and height differences"): everyone's height; how near each hand comes to the other hand, to anyone else, and to the
box. Run: blender -b <run>/scene.blend --python scenes/blender/tools/hands_check.py -- [frames, default 0,100,204]
Reads the scene only; saves nothing."""
import sys

import bpy
from mathutils import Vector
from mathutils.kdtree import KDTree

frames = [int(f) for f in (sys.argv[sys.argv.index("--") + 1].split(",") if "--" in sys.argv else "0,100,204".split(","))]
for lc in bpy.context.view_layer.layer_collection.children:          # the posed copies render through instances only
    if lc.name == "pose_variants":
        lc.exclude = False
HAND = ("Hand",)                                                      # every LeftHand*/RightHand* group: hand + fingers
people = [o for o in bpy.data.objects if o.name.startswith("person") and o.instance_collection]
# the body's MASK modifiers (helper geometry, skin under clothes) change its vertex count: turned off here so the
# evaluated vertices line up with their groups, and what they remove in the render is skipped by the same groups
for e in people:
    for o in e.instance_collection.objects:
        for md in getattr(o, "modifiers", []):
            if md.type == "MASK":
                md.show_viewport = False
box = bpy.data.objects["box"]


def verts(frame):
    bpy.context.scene.frame_set(frame)
    dg = bpy.context.evaluated_depsgraph_get()
    out = {}
    for e in people:
        allv, hands = [], {"Left": [], "Right": []}
        for o in e.instance_collection.objects:
            if o.type != "MESH":
                continue
            ev = o.evaluated_get(dg)
            me = ev.to_mesh()
            M = e.matrix_world @ o.matrix_world
            gname = {g.index: g.name for g in o.vertex_groups}
            same = len(me.vertices) == len(o.data.vertices)
            assert same, o.name
            masks = [(md.vertex_group, md.invert_vertex_group) for md in o.modifiers
                     if md.type == "MASK" and md.mode == "VERTEX_GROUP" and md.show_render]
            for v in me.vertices:
                gs = [(gname.get(g.group, ""), g.weight) for g in o.data.vertices[v.index].groups]
                ing = {n for n, w in gs if w > 0}
                if any((g in ing) == inv for g, inv in masks):             # what the render's masks remove
                    continue
                p = M @ v.co
                allv.append(p)
                bones = [(w, n) for n, w in gs if n.startswith("mixamorig:")]
                if bones:
                    n = max(bones)[1]                                     # the bone that moves it most
                    if "Hand" in n:
                        hands["Left" if "Left" in n else "Right"].append(p)
            ev.to_mesh_clear()
        out[e.name] = (allv, hands)
    return out


def tree(pts):
    t = KDTree(len(pts))
    for i, p in enumerate(pts):
        t.insert(p, i)
    t.balance()
    return t


for f in frames:
    V = verts(f)
    print(f"HC frame {f}")
    for nm, (allv, hands) in V.items():
        top = max(p.z for p in allv)
        hz = [round(sum(p.z for p in h) / len(h), 3) for h in hands.values() if h]
        gap = min(tree(hands["Left"]).find(p)[2] for p in hands["Right"])
        print(f"HC  {nm}: top {top:.3f} m; hands at {hz} m; own hands {gap * 100:.1f} cm apart")
    names = list(V)
    for a in names:
        others = [p for b in names if b != a for p in V[b][0]]
        t = tree(others)
        for side, h in V[a][1].items():
            d = min(t.find(p)[2] for p in h)
            print(f"HC  {a} {side} hand: {d * 100:.1f} cm from anyone else")
    inv = box.matrix_world.inverted()
    for nm, (_, hands) in V.items():
        for side, h in hands.items():
            q = [inv @ p for p in h]
            ins = sum(1 for v in q if abs(v.x) < 0.1175 and abs(v.y) < 0.235 and 0 < v.z < 0.48)
            low = min(p.z for p in h)
            print(f"HC  {nm} {side} hand: lowest {low:.3f} m (the box's top is {box.matrix_world.translation.z + 0.48:.3f}); {ins} vertices inside the case")
