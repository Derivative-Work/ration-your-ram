"""People from the Ever Present / All Systems Operational kit for S39 (user, Nov 27: "Find a suitable group of people
from the Ever Present/All Systems Operational kit and show them silhouetted").

The library is All Systems Operational's copy of Ever Present's figure library v6 (MakeHuman/MPFB people on a Mixamo
rig, adults 32-70 of mixed gender, build and height), copied unchanged into assets/vendor/aso/ with its textures
(scenes/blender/vendor/README.md). It is LINKED, as All Systems Operational does, so nothing from it is copied into a
saved scene. Poses: figlib.py (vendored unchanged) aims the bones; a pose the library lacks is a posed copy of a person's
"stand" collection, made as All Systems Operational's blender/poses.py variant() does (MIT, the user's).
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

import ryr_kit as R

sys.path.insert(0, str(R.VENDOR / "all_systems_operational/blender/ep"))
import figlib as F  # noqa: E402

LIB = R.REPO / "assets/vendor/aso/figures/figures.blend"
P = F.P
_STAND = {}
_HOLD = None


def load(who):
    """Link the library's standing collections for these people (indices 0-47)."""
    with bpy.data.libraries.load(str(LIB), link=True) as (src, dst):
        dst.collections = [c for c in src.collections if c.startswith("fig_") and c.endswith("_stand")
                           and int(c.split("_")[1]) in who]
    for c in dst.collections:
        _STAND[int(c.name.split("_")[1])] = c


def _pose_warm(rig, u):
    """Warming the hands at a stove: elbows bent and out a little, forearms forward and down, the hands held out over
    it, open; the head bowed toward it. (All Systems Operational's rule kept: no arm straight from shoulder to wrist
    pointing forward, which reads as a salute.)"""
    for s in (1, -1):
        F.arm(rig, s, (s * 0.30, -0.42, -0.86), (s * 0.06, -0.93, -0.36 + 0.08 * u), (s * 0.02, -0.85, -0.25))
    F.aim(rig, "Head", (0, -0.45, 0.89))


POSES = {"warm": _pose_warm}


def variant(who, pose, u=0.5):
    """A local collection "pv_<who>_<pose>": library person `who` re-posed (All Systems Operational's poses.variant)."""
    global _HOLD
    name = f"pv_{who:02d}_{pose}"
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    if _HOLD is None:
        _HOLD = bpy.data.collections.new("pose_variants")
        bpy.context.scene.collection.children.link(_HOLD)
    src = _STAND[who]
    coll = bpy.data.collections.new(name)
    _HOLD.children.link(coll)
    m = {o: o.copy() for o in src.objects}
    for o, c in m.items():
        coll.objects.link(c)
        if o.parent in m:
            c.parent = m[o.parent]
        for md in getattr(c, "modifiers", []):
            if md.type == "ARMATURE" and md.object in m:
                md.object = m[md.object]
    rig = next(c for c in m.values() if c.type == "ARMATURE")
    rig.name = f"{name}_rig"
    if rig.animation_data:
        rig.animation_data.action = None
    bpy.context.view_layer.update()
    POSES[pose](rig, u)
    bpy.context.view_layer.update()
    return coll


def person(name, coll, loc, face):
    """An instance of a posed collection at loc (on the floor), turned to face the point `face`. The library faces
    -Y."""
    e = bpy.data.objects.new(name, None)
    e.instance_type, e.instance_collection = "COLLECTION", coll
    d = Vector(face) - Vector(loc)
    e.location, e.rotation_euler = loc, (0, 0, math.atan2(d.y, d.x) + math.pi / 2)
    R.link(e)
    return e


def finish():
    """Exclude the posed copies from the view layer (they render only through their instances)."""
    if _HOLD is not None:
        lc = bpy.context.view_layer.layer_collection.children.get(_HOLD.name)
        if lc:
            lc.exclude = True
