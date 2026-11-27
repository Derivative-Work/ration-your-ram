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
from mathutils import Matrix, Vector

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


def _roll(rig, bone, axis, ang):
    """Turn a bone about an axis through its head (armature space), as figlib's aim() moves bones."""
    pb = rig.pose.bones[P + bone]
    bpy.context.view_layer.update()
    m = pb.matrix.copy()
    head = m.translation.copy()
    pb.matrix = Matrix.Translation(head) @ Matrix.Rotation(ang, 4, Vector(axis)) @ Matrix.Translation(-head) @ m
    bpy.context.view_layer.update()


def shoulder_z(who):
    """Height of person `who`'s shoulder joint above the floor (from the library's rest pose)."""
    rig = next(o for o in _STAND[who].objects if o.type == "ARMATURE")
    return (rig.matrix_world @ rig.data.bones[P + "LeftArm"].head_local).z


def warm_to(rig, targets, splay=0.15):
    """Warming the hands at a point: each palm held over its own target (figure space), palm down and turned a little
    in (the thumb side raised, so the thumbs don't reach for each other), the fingers pointing ahead and a little out so a person's two hands never meet. The arm is solved as
    two bones to the wrist, the elbow bent down and out (All Systems Operational's perf.Body.two_bone, through figlib's
    aim()); the forearm turns the palm down (pronation), the hand following. The head bows toward the hands.
    S39 (user, Nov 27: "check the family, particularly for intersecting hands and height differences")."""
    bpy.context.view_layer.update()
    for side, T in targets.items():
        s = 1 if side == "Left" else -1
        arm, fore, hand = (rig.pose.bones[P + f"{side}{b}"] for b in ("Arm", "ForeArm", "Hand"))
        hd = Vector((s * splay, -1.0, -0.08)).normalized()            # fingers ahead, a little out and down
        W = Vector(T) - hd * 0.5 * hand.length                         # palm centre on T: the wrist behind it
        S = arm.head.copy()
        L1, L2 = arm.length, fore.length
        d = W - S
        dl = min(max(d.length, abs(L1 - L2) + 1e-3), L1 + L2 - 1e-3)
        u = d.normalized()
        a_ = (L1 * L1 - L2 * L2 + dl * dl) / (2 * dl)
        h = math.sqrt(max(L1 * L1 - a_ * a_, 0.0))
        pole = Vector((s * 0.6, 0.25, -1.0))                            # elbow out to the side, a little back, down
        nrm = (pole - u * pole.dot(u)).normalized()
        E = S + u * a_ + nrm * h
        F.aim(rig, f"{side}Arm", E - S)
        F.aim(rig, f"{side}ForeArm", S + u * dl - E)
        F.aim(rig, f"{side}Hand", hd)
        # palm down: the knuckles' line (index to little finger) across the hand, the thumb side toward the middle and
        # raised about 35 degrees. Turned on the forearm's axis (the hand re-aimed after) a few times to settle.
        want = Vector((-s, 0.0, 0.7)).normalized()
        for _ in range(4):
            bpy.context.view_layer.update()
            k = rig.pose.bones[P + f"{side}HandIndex1"].head - rig.pose.bones[P + f"{side}HandPinky1"].head
            ax = (fore.tail - fore.head).normalized()
            kp, wp = (k - ax * k.dot(ax)), (want - ax * want.dot(ax))
            if kp.length < 1e-6 or wp.length < 1e-6:
                break
            kp.normalize(); wp.normalize()
            ang = math.atan2(ax.dot(kp.cross(wp)), kp.dot(wp))
            if abs(ang) < math.radians(1):
                break
            _roll(rig, f"{side}ForeArm", ax, ang)
            F.aim(rig, f"{side}Hand", hd)
        # the library's thumbs stand out wide (their tips met between a person's hands): laid along the hand, about
        # 20 degrees in and a little down, the end joint curled a touch
        th = (hd + Vector((-s * 0.50, 0.0, -0.25))).normalized()
        F.aim(rig, f"{side}HandThumb1", th)
        F.aim(rig, f"{side}HandThumb2", th)
        F.aim(rig, f"{side}HandThumb3", (th + Vector((0, 0, -0.3))).normalized())
    mid = sum((Vector(t) for t in targets.values()), Vector()) / len(targets)
    head = rig.pose.bones[P + "Head"].head
    F.aim(rig, "Head", ((mid - head).normalized() + Vector((0, 0, 1.6))).normalized())


POSES = {"warm": _pose_warm}


def variant(who, pose, u=0.5, targets=None):
    """A local collection "pv_<who>_<pose>": library person `who` re-posed (All Systems Operational's poses.variant).
    With `targets` ({"Left": xyz, "Right": xyz} in figure space) the pose is warm_to() those points."""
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
    if targets:
        warm_to(rig, targets)
    else:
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
