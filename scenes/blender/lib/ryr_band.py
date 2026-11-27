"""S01's probe band (user, Nov 27: "For the intro scene (at the countdown), use the techniques from Sandbox and All
Systems Operational to animate a "band" of probes with the posters behind them").

Four of the series' probes play the fanfare under the countdown: drums, upright bass, trumpet and trombone (the song's
"small swing band, brass fanfares"; the piano and guitar stems are silent there). Each plays its own part, read from
the music map (scripts/music_map.py → timing/<mix>/music_map.json: Demucs' split of the user's Instrumental stem).

Techniques, and where they come from:
  - Sandbox Rhapsody, scenes/blender/lib/sr_anim.py @ 9ff2b2a (MIT, the user's): "every contact lands on the frame
    nearest its event", and nothing is keyed by hand. write_keys, _merge and the rigs striker, key_press, bell and
    led_pulse are copied below with their timings; they aren't imported, because sr_anim reads that film's own config
    and timing map when it loads. The probes' "sing" (body lifts, lens tips up, iris and halo open) is its voice; here
    it is the horn players' breath, from the brass envelope.
  - All Systems Operational, blender/perf_band.py and perf.py @ cf59e82 (MIT, the user's): players driven by their
    own stem's music map; everyone bobs on the beat, scaled by their part's energy, with breathing, a slow weight
    shift and lean-ins with the envelope. Holds and grips: the hands are solved onto the instrument every frame with a
    two-bone IK (perf.Body.two_bone), so they stay on it as the body moves; and the camera bumps on the main kicks.

The probe is built by Sandbox Rhapsody's kit unchanged. For the band, the drivers from "arm_l"/"arm_r" to its shoulder
and elbow rotations are removed, and those rotations are keyed from the IK instead. Every instrument is in kit units
(the probe's radius is 0.034 m) and procedural. Numbers on screen: none.
"""
import json
import math
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

import ryr_kit as R

K = R.K
FPS = R.FPS
PR = K.PROBE_R
L1, L2 = PR * 1.1, PR * 0.95          # the kit's upper arm, and elbow to the middle of the pincer

# The map of mix_2026-11-27's Instrumental stem; mix_2026-11-27b (the harmonies retimed) has the same stems. S01's is
# music_map.json (0-4.8 s); other shots load their own window with use_map(). T0: the song time of the shot's frame 0.
MAP = json.loads((R.REPO / "timing/mix_2026-11-27/music_map.json").read_text())
T0 = 0.0
ENV_OFF = 0


def use_map(name, t0):
    """Play from timing/mix_2026-11-27/<name> in a shot whose first frame is song time t0."""
    global MAP, T0, ENV_OFF
    MAP = json.loads((R.REPO / "timing/mix_2026-11-27" / name).read_text())
    T0 = t0
    ENV_OFF = int(round((t0 - MAP["window_s"][0]) * FPS))


def frame(t):
    """The shot frame of song time t."""
    return int(round((t - T0) * FPS))


def events(part, min_db=-99.0, t1=None):
    return [e for e in MAP[part] if e["db"] >= min_db and (t1 is None or e["t"] <= t1)]


def env(part, n):
    e = np.zeros(n)
    v = np.array(MAP["env"][part])[ENV_OFF:ENV_OFF + n]
    e[:len(v)] = v
    return e


# ---------------------------------------------------------------- keys (Sandbox Rhapsody's sr_anim, copied)

def _fcurve(owner, path, index=0):
    if owner.animation_data is None:
        owner.animation_data_create()
    act = owner.animation_data.action
    if act is None:
        act = bpy.data.actions.new(f"{owner.name}.act")
        owner.animation_data.action = act
    return act.fcurve_ensure_for_datablock(owner, path, index=index)


def write_keys(owner, path, keys, index=0, interp="BEZIER"):
    """Replace the F-curve's keys with `keys`: [(frame, value[, interpolation])]."""
    fc = _fcurve(owner, path, index)
    fc.keyframe_points.clear()
    dedup = {}
    for k in sorted(keys, key=lambda k: k[0]):
        dedup[float(k[0])] = k
    keys = [dedup[f] for f in sorted(dedup)]
    fc.keyframe_points.add(len(keys))
    co = np.empty(2 * len(keys), dtype=np.float32)
    co[0::2] = [k[0] for k in keys]
    co[1::2] = [k[1] for k in keys]
    fc.keyframe_points.foreach_set("co", co)
    lookup = {"BEZIER", "LINEAR", "CONSTANT"}
    for kp, k in zip(fc.keyframe_points, keys):
        kp.interpolation = k[2] if len(k) > 2 and k[2] in lookup else interp
        kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
    fc.update()
    return fc


def _merge(per_event):
    """sr_anim._merge: when notes crowd, wind-ups shrink and settles are cut short, but every contact lands."""
    out, last_contact = [], -10 ** 9
    for keys in sorted(per_event, key=lambda ks: ks[0][0] if ks else 0):
        if not keys:
            continue
        keys = [k for k in keys if (len(k) > 3 and k[3]) or k[0] > last_contact]
        if not keys:
            continue
        start = keys[0][0]
        while out and out[-1][0] >= start and not (len(out[-1]) > 3 and out[-1][3]):
            out.pop()
        keys = [k for k in keys if not out or k[0] > out[-1][0]]
        out += keys
        for k in keys:
            if len(k) > 3 and k[3]:
                last_contact = k[0]
    return [k[:3] if len(k) > 3 else k for k in out]


def striker(evs, wind=14, settle=28):
    """sr_anim.striker: 0 rest, negative wound up (height by velocity), 1 contact on the onset frame."""
    per = []
    for e in evs:
        f0 = frame(e["t"])
        h = 0.5 + 0.5 * e["vel"] / 127
        per.append([(f0 - wind, 0.0), (f0 - wind // 3, -h, "LINEAR"), (f0, 1.0, "CONSTANT", True), (f0 + 2, 1.0),
                    (f0 + 8, -0.3 * h), (f0 + 16, 0.1 * h), (f0 + settle, 0.0)])
    return _merge(per)


def key_press(evs, depth=1.0, pre=4, release=12, min_hold=12):
    per = []
    for e in evs:
        f0, f1 = frame(e["t"]), max(frame(e["end"]), frame(e["t"]) + min_hold)
        per.append([(f0 - pre, 0.0), (f0, depth * (0.6 + 0.4 * e["vel"] / 127), "LINEAR", True), (f1, depth * 0.85),
                    (f1 + release, 0.0)])
    return _merge(per)


def bell(evs, min_len=45, cycles_per_s=2.0):
    per = []
    for e in evs:
        f0 = frame(e["t"])
        n = max(min_len, frame(e.get("end", e["t"] + 0.1)) - f0)
        amp = 0.7 + 0.3 * e["vel"] / 127
        ks = [(f0 + k, amp * math.exp(-3 * k / n) * math.sin(2 * math.pi * cycles_per_s * k / FPS), "LINEAR", k == 0)
              for k in range(0, n + 1, 2)]
        per.append(ks + [(f0 + n + 2, 0.0)])
    return _merge(per)


def led_pulse(evs, floor=0.04, min_tau=12):
    per = []
    for e in evs:
        f0 = frame(e["t"])
        n = max(1, frame(e.get("end", e["t"] + 0.1)) - f0)
        tau = max(min_tau, 0.4 * n)
        peak = 0.75 + 0.25 * e["vel"] / 127
        ks = [(f0 - 1, floor, "LINEAR")]
        ks += [(f0 + k, floor + (peak - floor) * math.exp(-k / tau), "LINEAR", k == 0)
               for k in (0, 1, 2, 4, 8, 12, 16, 24, 32, 48, 64) if k <= 4 * tau]
        per.append(ks + [(f0 + int(4 * tau) + 1, floor, "LINEAR")])
    return _merge(per)


def sample(keys, n):
    """A merged key list as a per-frame array (linear between keys; held outside), for curves that feed others."""
    if not keys:
        return np.zeros(n)
    f = np.array([k[0] for k in keys], float)
    v = np.array([k[1] for k in keys], float)
    return np.interp(np.arange(n), f, v)


def smooth_follow(target, attack=6, release=12):
    """sr_anim.sing_curve's follower: opens over `attack` frames, closes over `release`."""
    out, v = np.zeros(len(target)), 0.0
    for i, tg in enumerate(target):
        v += (tg - v) / (attack if tg > v else release)
        out[i] = v
    return out


def key_array(owner, path, arr, index=0, step=1):
    return write_keys(owner, path, [(i, float(arr[i])) for i in range(0, len(arr), step)] + [(len(arr) - 1, float(arr[-1]))],
                      index=index, interp="LINEAR")


# ---------------------------------------------------------------- geometry helpers

def _catmull(P, n):
    out = []
    P = [P[0]] + P + [P[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P[-2])
    return out


def tube(name, pts, radius, mat, parent=None, n=6):
    """A round tube through `pts` (Catmull-Rom smoothed), in the parent's space."""
    P = [Vector(p) for p in pts]
    P = _catmull(P, n) if len(P) > 2 else P
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = radius
    cu.bevel_resolution = 4
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY")
    sp.points.add(len(P) - 1)
    for i, p in enumerate(P):
        sp.points[i].co = (p.x, p.y, p.z, 1.0)
    o = bpy.data.objects.new(name, cu)
    R.link(o)
    o.data.materials.append(mat)
    o.parent = parent
    return o


def lathe(name, prof, mat, parent=None, loc=(0, 0, 0), segs=48):
    """Revolve `prof` [(d, radius)] about the local Y axis, d running along -Y (a bell or a mouthpiece facing -Y)."""
    verts, faces = [], []
    for d, rad in prof:
        for j in range(segs):
            a = 2 * math.pi * j / segs
            verts.append((rad * math.cos(a), -d, rad * math.sin(a)))
    for i in range(len(prof) - 1):
        for j in range(segs):
            a, b = i * segs + j, i * segs + (j + 1) % segs
            faces.append((a, b, b + segs, a + segs))
    o = R.mesh(name, verts, faces, mat, parent=parent, loc=loc)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def cyl(name, rad, depth, loc, mat, parent=None, rot=(0, 0, 0), verts=32):
    o = R.cylinder(name, rad, depth, loc, mat, parent, rot, verts)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def outline_solid(name, pts2d, depth, mat, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.002):
    """A flat closed outline (x, y) extruded `depth` both ways along local Z, with rounded edges."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "2D"
    cu.fill_mode = "BOTH"
    cu.extrude = depth / 2
    cu.bevel_depth = bevel
    cu.bevel_resolution = 3
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts2d) - 1)
    for i, (x, y) in enumerate(pts2d):
        sp.points[i].co = (x, y, 0, 1)
    sp.use_cyclic_u = True
    o = bpy.data.objects.new(name, cu)
    R.link(o)
    o.data.materials.append(mat)
    o.parent = parent
    o.location = loc
    o.rotation_euler = rot
    return o


# ---------------------------------------------------------------- materials

def brass(name="brass"):
    return K.mat_metal(name, "brass", 0.22)


def lacquer(name, color, rough=0.3):
    return R.principled(name, color, rough, coat=0.6)


# ---------------------------------------------------------------- the probe as a player

class Player:
    """One of the series' probes with its arms freed for the IK: grips per frame, keyed on shoulder and elbow."""

    def __init__(self, name, led_role, loc, rot_z=0.0, scale=1.0):
        self.top = R.probe(name, led_role, loc, scale)
        self.top.rotation_euler = (0, 0, rot_z)
        self.name = name
        self.root = bpy.data.objects[f"{name}.body"]
        self.base = Vector(loc)
        self.rot_z = rot_z
        self.sh = {s: bpy.data.objects[f"{name}.shoulder_{s}"] for s in "lr"}
        self.el = {s: bpy.data.objects[f"{name}.elbow_{s}"] for s in "lr"}
        for s in "lr":
            for i in (0, 1):
                self.sh[s].driver_remove("rotation_euler", i)
            self.el[s].driver_remove("rotation_euler", 0)
        self.targets = {}          # side -> callable(frame) -> world point, and the reach that side uses
        self.reach = {}
        self.report = {}

    def grip(self, side, fn, extra=0.0):
        """Hold side's pincer (or, with `extra`, the tip of something that length beyond it) on fn(frame)."""
        self.targets[side] = fn
        self.reach[side] = L2 + extra

    def solve(self, side, world):
        """sr_kit's arm in shoulder space: upper arm along -Z (L1) to the elbow, forearm along the elbow's -Z.
        Shoulder Euler XYZ = Ry(ry) Rx(rx); elbow Rx(ex), bending forward (negative, as the kit's own poses)."""
        l2 = self.reach[side]
        t = self.root.matrix_world.inverted() @ Vector(world) - self.sh[side].location
        tx, ty, tz = t
        qz = -math.hypot(tx, tz)
        ry = math.atan2(tx / qz, tz / qz) if qz < -1e-9 else 0.0
        d = math.hypot(ty, qz)
        lo, hi = abs(L1 - l2) + 1e-4, L1 + l2 - 1e-4
        over = max(0.0, d - hi)
        if d > hi or d < lo:
            s = (hi if d > hi else lo) / d
            ty, qz, d = ty * s, qz * s, (hi if d > hi else lo)
        ce = (d * d - L1 * L1 - l2 * l2) / (2 * L1 * l2)
        ex = -math.acos(max(-1.0, min(1.0, ce)))
        py, pz = l2 * math.sin(ex), -L1 - l2 * math.cos(ex)
        rx = math.atan2(qz, ty) - math.atan2(pz, py)
        return rx, ry, ex, over

    def key_arms(self, n):
        sc = bpy.context.scene
        ch = {s: ([], [], []) for s in self.targets}
        worst = {s: (0.0, 0) for s in self.targets}
        for f in range(n):
            sc.frame_set(f)
            for s, fn in self.targets.items():
                rx, ry, ex, over = self.solve(s, fn(f))
                ch[s][0].append((f, rx))
                ch[s][1].append((f, ry))
                ch[s][2].append((f, ex))
                worst[s] = max(worst[s], (over, f))
        for s, (a, b, c) in ch.items():
            write_keys(self.sh[s], "rotation_euler", a, 0, "LINEAR")
            write_keys(self.sh[s], "rotation_euler", b, 1, "LINEAR")
            write_keys(self.el[s], "rotation_euler", c, 0, "LINEAR")
        self.report = {s: (round(w * 1000, 1), wf) for s, (w, wf) in worst.items()}   # (mm short, at frame)
        return self.report

    def body(self, n, energy, beats, enter_f=0, bob=0.0022, extra_z=None, lean=0.10, sway_phase=0.0):
        """All Systems Operational's standing idle, for a hovering ball: a bob on the beat scaled by the part's energy
        (smaller before the player comes in), breathing, a slow weight shift (a roll at half the beat) and a lean-in
        with the envelope. Keys location and rotation on the probe's top empty."""
        z = np.zeros(n)
        roll = np.zeros(n)
        pitch = np.zeros(n)
        bs, anchor = beats["beat_s"], beats.get("anchor", 0.0)
        for f in range(n):
            t = f / FPS
            ph = (((T0 + t) - anchor) % bs) / bs
            a = bob * (0.35 + 0.65 * energy[f]) * (1.0 if f >= enter_f else 0.4)
            z[f] = -a * (0.5 + 0.5 * math.cos(2 * math.pi * ph))
            z[f] += 0.0006 * math.sin(2 * math.pi * 0.31 * t + sway_phase)          # breathing
            roll[f] = 0.035 * math.sin(math.pi * t / bs + sway_phase)                 # weight shift, half-time
            pitch[f] = lean * energy[f] if f >= enter_f else 0.0                      # leaning in
        if extra_z is not None:
            z += extra_z
        key_array(self.top, "location", self.base.z + z, index=2)
        key_array(self.top, "rotation_euler", pitch, index=0)     # positive: the lens tips down, into the part
        key_array(self.top, "rotation_euler", roll, index=1)


# ---------------------------------------------------------------- instruments

def trumpet(name, parent):
    """A trumpet sized to the probe, mouthpiece on the lens, bell to -Y. Returns its parts: the hold (rotate it to
    raise or lower the horn), the three piston buttons, and the grip points (empties) for each hand."""
    m = brass(f"{name}.brass")
    hold = R.empty(f"{name}.hold", (0, -PR * 0.98, PR * 0.05), parent)
    lathe(f"{name}.mouthpiece", [(0, 0.0034), (0.002, 0.0030), (0.004, 0.0016), (0.006, 0.0014)], m, hold)
    tube(f"{name}.leadpipe", [(0, -0.005, 0), (0, -0.014, 0)], 0.0015, m, hold)
    pistons = []
    for i, y in enumerate((-0.0155, -0.0205, -0.0255)):
        cyl(f"{name}.casing{i}", 0.0024, 0.017, (0, y, -0.0035), m, hold)
        stem = R.empty(f"{name}.piston{i}", (0, y, 0.0050), hold)
        cyl(f"{name}.rod{i}", 0.0008, 0.004, (0, 0, 0.0), m, stem)
        cyl(f"{name}.button{i}", 0.0021, 0.0012, (0, 0, 0.0022), K.mat_plastic(f"{name}.pearl", "paper", 0.25), stem)
        pistons.append(stem)
    tube(f"{name}.bellpipe", [(0, -0.027, 0), (0, -0.038, 0)], 0.0016, m, hold)
    lathe(f"{name}.bell", [(0.038, 0.0017), (0.046, 0.0024), (0.053, 0.0040), (0.058, 0.0065), (0.062, 0.0100),
                            (0.064, 0.0125), (0.0648, 0.0134)], m, hold)
    tube(f"{name}.loop", [(0, -0.027, -0.010), (0, -0.036, -0.010), (0, -0.040, -0.015), (0, -0.036, -0.020),
                          (0, -0.012, -0.020), (0, -0.008, -0.015), (0, -0.010, -0.006), (0, -0.012, -0.001)], 0.0014, m, hold)
    for i, y in enumerate((-0.0155, -0.0205, -0.0255)):
        tube(f"{name}.slide{i}", [(0, y, -0.012), (0.0045, y, -0.016), (0, y + 0.002, -0.019)], 0.0010, m, hold)
    grip_r = R.empty(f"{name}.grip_r", (0, -0.0205, 0.0072), hold)        # on the buttons
    grip_l = R.empty(f"{name}.grip_l", (-0.0035, -0.021, -0.0085), hold)  # round the casings
    return {"hold": hold, "pistons": pistons, "grip": {"r": grip_r, "l": grip_l}}


def trombone(name, parent):
    """A trombone sized to the probe: the slide forward from the lens, the bell beside it. "slide" moves the outer
    slide along -Y (and the hand on its brace with it)."""
    m = brass(f"{name}.brass")
    hold = R.empty(f"{name}.hold", (0, -PR * 0.98, PR * 0.05), parent)
    lathe(f"{name}.mouthpiece", [(0, 0.0036), (0.002, 0.0031), (0.004, 0.0016), (0.006, 0.0014)], m, hold)
    dz = -0.0085
    for k, z in enumerate((0.0, dz)):
        tube(f"{name}.inner{k}", [(0, -0.004, z), (0, -0.040, z)], 0.0011, m, hold)
    slide = R.empty(f"{name}.slide", (0, 0, 0), hold)
    for k, z in enumerate((0.0, dz)):
        tube(f"{name}.outer{k}", [(0, -0.016, z), (0, -0.056, z)], 0.0015, m, slide)
    tube(f"{name}.crook", [(0, -0.056, 0.0), (0, -0.0605, 0.0), (0, -0.0625, dz / 2), (0, -0.0605, dz), (0, -0.056, dz)],
         0.0015, m, slide, n=8)
    tube(f"{name}.brace", [(0, -0.020, 0.0), (0, -0.020, dz)], 0.0009, m, slide)
    bx = -0.013
    lathe(f"{name}.bell", [(0.012, 0.0018), (0.022, 0.0026), (0.030, 0.0045), (0.036, 0.0075), (0.040, 0.0110),
                            (0.0425, 0.0140), (0.0432, 0.0150)], m, hold, loc=(bx, 0, -0.001))
    tube(f"{name}.bellneck", [(bx, -0.012, -0.001), (bx, -0.004, -0.001), (bx * 0.6, 0.001, -0.002),
                              (bx * 0.2, -0.002, dz + 0.001), (0, -0.004, dz)], 0.0016, m, hold)
    tube(f"{name}.bellbrace", [(bx, -0.020, -0.001), (0, -0.020, dz)], 0.0008, m, hold)
    grip_r = R.empty(f"{name}.grip_r", (0.0012, -0.0215, dz / 2), slide)   # the slide brace
    grip_l = R.empty(f"{name}.grip_l", (bx * 0.55, -0.020, -0.003), hold)  # the bell brace
    return {"hold": hold, "slide": slide, "grip": {"r": grip_r, "l": grip_l}}


def upright_bass(name, loc, rot_z=0.0, tilt=-0.12, scale=1.0):
    """An upright bass (a little over three probes tall), front to -Y. Returns the root, the four strings (each an
    empty whose x wobbles when plucked) and the geometry the hands need, in the bass's own space."""
    root = R.empty(name, loc, rot=(tilt, 0, rot_z))
    root.scale = (scale,) * 3
    H, T = 0.112, 0.020
    zb = 0.016                                   # body bottom, above the endpin
    ctrl = [(0.0, 0.10), (0.03, 0.62), (0.10, 0.92), (0.22, 1.0), (0.36, 0.86), (0.48, 0.62), (0.56, 0.64),
            (0.68, 0.80), (0.78, 0.76), (0.88, 0.56), (0.96, 0.30), (1.0, 0.12)]
    zs = np.linspace(0, 1, 40)
    hw = np.interp(zs, [c[0] for c in ctrl], [c[1] for c in ctrl]) * 0.040
    pts = [(float(w), float(z * H)) for z, w in zip(zs, hw)] + [(float(-w), float(z * H)) for z, w in zip(zs[::-1], hw[::-1])]
    wood = R.wood(f"{name}.wood", "#6b3a1c", "#2f190b", 9.0, 0.35, 0.5)
    ebony = R.principled(f"{name}.ebony", "#151210", 0.35, coat=0.3)
    outline_solid(f"{name}.body", pts, T, wood, root, (0, 0, zb), (math.pi / 2, 0, 0), 0.003)
    yf = -T / 2                                  # the top's face
    cyl(f"{name}.endpin", 0.0012, zb, (0, 0, zb / 2), K.mat_chrome(f"{name}.pin"), root)
    ztop = zb + H
    R.box(f"{name}.neck", (0.010, 0.010, 0.072), (0, -0.009, ztop + 0.032), wood, root, bevel=0.002)
    R.box(f"{name}.board", (0.011, 0.004, 0.101), (0, yf - 0.006, ztop + 0.0155), ebony, root, bevel=0.0012)
    R.box(f"{name}.pegbox", (0.010, 0.010, 0.016), (0, -0.009, ztop + 0.074), wood, root, bevel=0.002)
    K.mesh_obj(f"{name}.scroll", bpy.ops.mesh.primitive_torus_add, wood, root, major_radius=0.0045,
               minor_radius=0.0022, location=(0, 0.002, ztop + 0.086), rotation=(0, math.pi / 2, 0))
    for i, z in enumerate((ztop + 0.068, ztop + 0.078)):
        for sx in (-1, 1):
            cyl(f"{name}.peg{i}{sx}", 0.0011, 0.007, (sx * 0.008, 0, z), ebony, root, rot=(0, math.pi / 2, 0), verts=12)
    zbr, znut = zb + H * 0.46, ztop + 0.066
    R.box(f"{name}.bridge", (0.020, 0.0125, 0.0022), (0, yf - 0.00625, zbr + 0.003), R.principled(f"{name}.maple", "#d8c49a", 0.6), root)
    R.box(f"{name}.tailpiece", (0.010, 0.003, 0.026), (0, yf - 0.003, zb + 0.020), ebony, root, bevel=0.001)
    for sx in (-1, 1):                           # f-holes
        R.box(f"{name}.f{sx}", (0.0018, 0.001, 0.022), (sx * 0.011, yf - 0.0003, zbr), ebony, root)
    strings = []
    xs = (-0.0036, -0.0012, 0.0012, 0.0036)      # E A D G
    sm = K.mat_chrome(f"{name}.string")
    for i, x in enumerate(xs):
        s = R.empty(f"{name}.string{i}", (x, 0, 0), root)
        tube(f"{name}.string{i}.tail", [(0, yf - 0.004, zb + 0.032), (0, yf - 0.0125, zbr + 0.006)], 0.00045, sm, s)
        tube(f"{name}.string{i}.speak", [(0, yf - 0.0125, zbr + 0.006), (0, yf - 0.0095, znut)], 0.00045 - i * 0.00006, sm, s)
        strings.append(s)
    return {"root": root, "strings": strings, "xs": xs, "yf": yf, "zbr": zbr + 0.006, "znut": znut,
            "y_board": yf - 0.0095, "z_board_end": ztop - 0.035}


def drum_kit(name, loc, scale=1.0):
    """Bass drum, snare on a stand and a ride cymbal on a stand, sized to the probe. Front to -Y."""
    root = R.empty(name, loc)
    root.scale = (scale,) * 3
    shell = lacquer(f"{name}.shell", "#b2271f")
    head = R.principled(f"{name}.head", "#f1e8d6", 0.7)
    chrome = K.mat_chrome(f"{name}.chrome")
    ink = R.principled(f"{name}.ink", "#1d1a15", 0.6)
    bd = R.empty(f"{name}.bd", (0, 0, 0.031), root)
    cyl(f"{name}.bd.shell", 0.030, 0.024, (0, 0, 0), shell, bd, rot=(math.pi / 2, 0, 0), verts=48)
    for sy in (-1, 1):
        cyl(f"{name}.bd.head{sy}", 0.0292, 0.0004, (0, sy * 0.0122, 0), head, bd, rot=(math.pi / 2, 0, 0), verts=48)
        K.mesh_obj(f"{name}.bd.hoop{sy}", bpy.ops.mesh.primitive_torus_add, ink, bd, major_radius=0.0298,
                   minor_radius=0.0012, location=(0, sy * 0.0122, 0), rotation=(math.pi / 2, 0, 0))
    K.mesh_obj(f"{name}.bd.ring", bpy.ops.mesh.primitive_torus_add, shell, bd, major_radius=0.016,
               minor_radius=0.0016, location=(0, -0.0127, 0), rotation=(math.pi / 2, 0, 0))
    for sx in (-1, 1):
        tube(f"{name}.bd.spur{sx}", [(sx * 0.024, -0.006, -0.015), (sx * 0.034, -0.012, -0.031)], 0.0009, chrome, bd)
    sn_at = Vector((-0.050, -0.004, 0.068))
    sn = R.empty(f"{name}.sn", sn_at, root, rot=(0.12, -0.10, 0))
    cyl(f"{name}.sn.shell", 0.018, 0.010, (0, 0, 0), K.mat_chrome(f"{name}.sn.chrome"), sn, verts=48)
    cyl(f"{name}.sn.head", 0.0176, 0.0004, (0, 0, 0.0051), head, sn, verts=48)
    K.mesh_obj(f"{name}.sn.hoop", bpy.ops.mesh.primitive_torus_add, chrome, sn, major_radius=0.0181,
               minor_radius=0.0009, location=(0, 0, 0.0052))
    tube(f"{name}.sn.stand", [(sn_at.x, sn_at.y, sn_at.z - 0.006), (sn_at.x, sn_at.y, 0.012)], 0.0010, chrome, root)
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.4
        tube(f"{name}.sn.leg{k}", [(sn_at.x, sn_at.y, 0.016), (sn_at.x + 0.016 * math.cos(a), sn_at.y + 0.016 * math.sin(a), 0.0)],
             0.0008, chrome, root)
    cy_at = Vector((0.038, 0.026, 0.120))
    cy = R.empty(f"{name}.cy", cy_at, root, rot=(0.20, 0.10, 0))
    lathe(f"{name}.cy.plate", [(0.0045, 0.0), (0.0045, 0.0035), (0.0032, 0.005), (0.0014, 0.014), (0.0, 0.026)],
          brass(f"{name}.cy.brass"), cy).rotation_euler = (-math.pi / 2, 0, 0)
    tube(f"{name}.cy.stand", [(cy_at.x, cy_at.y, cy_at.z - 0.004), (cy_at.x, cy_at.y, 0.012)], 0.0010, chrome, root)
    for k in range(3):
        a = 2 * math.pi * k / 3 + 1.0
        tube(f"{name}.cy.leg{k}", [(cy_at.x, cy_at.y, 0.016), (cy_at.x + 0.018 * math.cos(a), cy_at.y + 0.018 * math.sin(a), 0.0)],
             0.0008, chrome, root)
    return {"root": root, "bd": bd, "sn": sn, "cy": cy}


def stick(name, parent, length=0.040):
    """A drumstick held in the pincer as an extension of the forearm (child of the elbow, along its -Z)."""
    m = R.principled(f"{name}.wood", "#d9b98a", 0.55)
    o = cyl(name, 0.0011, length, (0, 0, -L2 - length / 2 + 0.004), m, parent, verts=12)
    K.mesh_obj(f"{name}.tip", bpy.ops.mesh.primitive_uv_sphere_add, m, parent, radius=0.0017, segments=12, ring_count=8,
               location=(0, 0, -L2 - length + 0.004))
    return o


# ---------------------------------------------------------------- fingerings (concert pitch, MIDI)

def trumpet_valves(p):
    """Bb trumpet: written = concert + 2; the standard fingerings from written F#3 to C6."""
    w = p + 2
    table = {54: "123", 55: "13", 56: "23", 57: "12", 58: "1", 59: "2", 60: "", 61: "123", 62: "13", 63: "23",
             64: "12", 65: "1", 66: "2", 67: "", 68: "23", 69: "12", 70: "1", 71: "2", 72: "", 73: "12", 74: "1",
             75: "2", 76: "", 77: "1", 78: "2", 79: "", 80: "23", 81: "12", 82: "1", 83: "2", 84: ""}
    while w < 54:
        w += 12
    while w > 84:
        w -= 12
    return table[w]


def trombone_position(p):
    """Tenor trombone: the open partials in 1st position; each position lowers a semitone (to 7th)."""
    for base in (34, 46, 53, 58, 62, 65, 68, 70, 72):
        if 0 <= base - p <= 6:
            return 1 + base - p
    return 1


def bass_stop(p):
    """Upright bass, strings E1 A1 D2 G2: the highest string the note is on, and the semitones up from its nut."""
    for i, o in reversed(list(enumerate((28, 33, 38, 43)))):
        if p >= o:
            return i, min(p - o, 7)
    return 0, 0


# ---------------------------------------------------------------- the bandstand and the band (S01, S28)

POSTER_W, POSTER_H = 8.5 * R.IN, 11 * R.IN
POSTERS = [("poster_loose-tabs-sink-ships.png", -0.238, 0.300, 0.020),
           ("poster_ration-your-ram.png", 0.000, 0.312, -0.010),
           ("poster_your-memory-is-needed.png", 0.238, 0.298, 0.015)]


def bandstand():
    """The wooden bandstand against a plaster wall, the three posters pinned up as printed."""
    R.world("#2b241d", 0.2)
    R.plane("floor", -1.2, -1.6, 1.8, 1.2, R.wood("floor", "#5a3d27", "#33231a", 4.0, 0.5, 0.1), z=-0.08)
    wall_m = R.plaster("wall", "#b5a68a")
    R.mesh("wall", [(-0.9, 0.30, -0.08), (1.6, 0.30, -0.08), (1.6, 0.30, 0.75), (-0.9, 0.30, 0.75)], [(0, 1, 2, 3)], wall_m)
    R.box("riser", (0.70, 0.34, 0.08), (0, 0.0, -0.04), R.wood("riser", "#7a5236", "#4e321f", 5.0, 0.6, 0.05), bevel=0.003)
    R.box("riser.trim", (0.70, 0.004, 0.012), (0, -0.171, -0.008), R.principled("trim_red", "#b2271f", 0.4, coat=0.4))
    R.box("riser.trim2", (0.70, 0.004, 0.006), (0, -0.171, -0.022), R.principled("trim_cream", "#efe4cc", 0.6))
    PW, PH = POSTER_W, POSTER_H
    pin = R.principled("pin_red", "#b2271f", 0.3, coat=0.8)
    for i, (png, cx, cz, tilt) in enumerate(POSTERS):
        v = [(-PW / 2, 0, -PH / 2), (PW / 2, 0, -PH / 2), (PW / 2, 0, PH / 2), (-PW / 2, 0, PH / 2)]
        o = R.mesh(f"poster{i}", v, [(0, 1, 2, 3)], R.image_mat(f"poster{i}", R.PROPS / png, 0.7),
                   uvs=[(0, 0), (1, 0), (1, 1), (0, 1)], loc=(cx, 0.2985, cz))
        o.rotation_euler = (0, tilt, 0)
        bpy.context.view_layer.update()
        for k, sx in enumerate((-1, 1)):
            p = o.matrix_world @ Vector((sx * (PW / 2 - 0.012), 0, PH / 2 - 0.012))
            K.mesh_obj(f"poster{i}.pin{k}", bpy.ops.mesh.primitive_uv_sphere_add, pin, None, radius=0.0035,
                       location=(p.x, 0.296, p.z))


def band(n, raise_s=None, drums_from_start=True):
    """The four players and their instruments, every part keyed from the music map except the arms (solve()).
    raise_s: (start, end) song times over which the horns come up from pointing at the stand (S01), or None for
    horns up throughout. drums_from_start: the drummer is "in" from frame 0 (S01, the drums open the song)."""
    F = frame
    BEATS = MAP["beats"]
    e_dr, e_bs, e_br = env("drums", n), env("bass", n), env("brass", n)
    kicks = events("kick", -12)
    snares = events("snare", -24)
    cymbals = events("cymbal", -15)
    bass_notes = events("bass", -12)
    brass_notes = events("brass", -15)
    enter_bass, enter_brass = F(bass_notes[0]["t"]), F(brass_notes[0]["t"])
    enter_dr = 0 if drums_from_start else F(min(e["t"] for e in kicks + snares))

    # Trumpet (the lead, Sandbox Rhapsody's amber) and trombone (Not Yet's green), turned outwards.
    tp = Player("tp", "amber", (0.058, -0.035, 0.112), rot_z=0.32)
    tb = Player("tb", "standby", (-0.060, -0.035, 0.112), rot_z=-0.32)
    horn = {"tp": trumpet("trumpet", tp.root), "tb": trombone("trombone", tb.root)}

    # The horns come up for the entrance: lowered (pointing at the stand) while the drums play alone.
    for h in horn.values():
        if raise_s:
            raise0, raise1 = F(raise_s[0]), F(raise_s[1])
            write_keys(h["hold"], "rotation_euler", [(0, 0.85), (raise0, 0.85), (raise1, 0.0), (n - 1, 0.0)], 0)
        else:
            write_keys(h["hold"], "rotation_euler", [(0, 0.0), (n - 1, 0.0)], 0)

    # Pistons: each valve pressed for the notes whose fingering uses it (sr_anim key_press, 2.5 mm).
    for k, st in enumerate(horn["tp"]["pistons"]):
        evs = [e for e in brass_notes if str(k + 1) in trumpet_valves(e["pitch"])]
        press = sample(key_press(evs, depth=0.0025, pre=3, release=6, min_hold=4), n)
        key_array(st, "location", 0.0050 - press, index=2)

    # Slide: to each note's position over the 4 frames before it, held (7 positions over 15 mm).
    keys = [(0, 0.0)]
    for e in brass_notes:
        y = -(trombone_position(e["pitch"]) - 1) * 0.0025
        keys += [(F(e["t"]) - 4, keys[-1][1]), (F(e["t"]), y)]
    write_keys(horn["tb"]["slide"], "location", keys, 1, "BEZIER")

    # Breath: the probes' "sing" from the brass envelope, from the entrance on.
    gate = np.array([1.0 if f >= enter_brass - 2 else 0.0 for f in range(n)])
    breath = smooth_follow(np.clip((e_br - 0.35) / 0.55, 0, 1) * gate)
    for p in (tp, tb):
        key_array(p.top, '["sing"]', 0.85 * breath)
        write_keys(p.top, '["led"]', led_pulse(brass_notes) or [(0, 0.04)], 0, "LINEAR")
        p.body(n, e_br, BEATS, enter_f=enter_brass, lean=0.0, sway_phase=0.0 if p is tp else 1.7)
        for side in "lr":
            g = horn[p.name]["grip"][side]
            p.grip(side, lambda f, g=g: g.matrix_world.translation.copy())

    # Upright bass, its player at its right hand side, turned to the neck.
    bass = upright_bass("bass", (-0.192, 0.030, 0.0), rot_z=0.30, scale=1.15)
    bpy.context.view_layer.update()
    bM0 = bass["root"].matrix_world.copy()
    bs_at = bM0 @ Vector((0.030, -0.013, 0.126))      # beside the strings, between the nut and the pluck
    bs = Player("bs", "amber", tuple(bs_at), rot_z=0.30 - 0.55, scale=1.0)
    write_keys(bs.top, '["led"]', led_pulse(bass_notes) or [(0, 0.04)], 0, "LINEAR")
    bs.body(n, e_bs, BEATS, enter_f=enter_bass, lean=0.06, sway_phase=0.9)

    stops = []                    # (frame, string, semitones) for each note
    for e in bass_notes:
        i, k = bass_stop(e["pitch"])
        stops.append((F(e["t"]), i, k, e))
    Ls = bass["znut"] - bass["zbr"]

    def neck_point(i, k):
        if k == 0:   # an open string: the hand off the board, by the nut
            return Vector((bass["xs"][i] - 0.002, bass["y_board"] - 0.006, bass["znut"] - 0.014))
        return Vector((bass["xs"][i], bass["y_board"] - 0.0012, bass["znut"] - Ls * (1 - 2 ** (-k / 12))))

    left_keys = []
    first = stops[0] if stops else None
    for f in range(n):
        cur = [st for st in stops if st[0] - 4 <= f]
        if not cur:
            p = neck_point(first[1], first[2]) if first else neck_point(3, 3)
        else:
            st = cur[-1]
            p0 = neck_point(cur[-2][1], cur[-2][2]) if len(cur) > 1 else neck_point(st[1], st[2])
            p1 = neck_point(st[1], st[2])
            u = min(1.0, (f - (st[0] - 4)) / 4)
            u = u * u * (3 - 2 * u)
            p = p0.lerp(p1, u)
        left_keys.append(p)
    pluck = sample(key_press([st[3] for st in stops], depth=1.0, pre=3, release=8, min_hold=2), n)
    plucked = []
    for f in range(n):
        st = next((x for x in reversed(stops) if x[0] - 3 <= f), stops[0] if stops else None)
        i = st[1] if st else 3
        x = bass["xs"][i] + 0.0045 - 0.009 * pluck[f]
        plucked.append(Vector((x, bass["y_board"] - 0.0015 - 0.002 * (1 - pluck[f]), bass["z_board_end"] + 0.012)))
    bs.grip("l", lambda f: bass["root"].matrix_world @ left_keys[f])
    bs.grip("r", lambda f: bass["root"].matrix_world @ plucked[f])
    for i, st_o in enumerate(bass["strings"]):
        ring = sample(bell([st[3] for st in stops if st[1] == i], min_len=30, cycles_per_s=9.0), n)
        key_array(st_o, "location", bass["xs"][i] + 0.0007 * ring, index=0)

    # Drums, the drummer behind the kit.
    kit = drum_kit("kit", (0.172, -0.010, 0.0), scale=1.3)
    bpy.context.view_layer.update()
    dr = Player("dr", "standby", (0.172, 0.070, 0.128), rot_z=0.0)
    hit_k = sample(_merge([[(F(e["t"]) - 1, 0.0, "LINEAR"), (F(e["t"]), 1.0, "LINEAR", True), (F(e["t"]) + 3, 0.5, "LINEAR"),
                            (F(e["t"]) + 9, 0.0, "LINEAR")] for e in kicks]), n)
    write_keys(dr.top, '["led"]', led_pulse(sorted(kicks + snares, key=lambda e: e["t"])) or [(0, 0.04)], 0, "LINEAR")
    dr.body(n, e_dr, BEATS, enter_f=enter_dr, lean=0.12, extra_z=-0.0015 * hit_k, sway_phase=2.4)
    for i in range(3):
        key_array(kit["bd"], "scale", 1.0 + 0.035 * hit_k, index=i)
    ring = sample(bell(cymbals, min_len=36, cycles_per_s=3.0), n)
    key_array(kit["cy"], "rotation_euler", 0.20 + 0.12 * ring, index=0)
    key_array(kit["cy"], "rotation_euler", 0.10 + 0.05 * ring, index=1)

    # Sticking: the cymbal is the right hand's, the snare the left's (the right can't reach the snare from where the
    # drummer sits; in S01 every snare hit fell by a cymbal hit and went to the left anyway).
    hands = {"l": [(e, "sn") for e in snares], "r": [(e, "cy") for e in cymbals]}
    S_LEN = 0.040
    for side, lst in hands.items():
        lst.sort(key=lambda x: x[0]["t"])
        val = sample(striker([x[0] for x in lst], wind=10, settle=16), n)
        stations = []
        for f in range(n):
            up = next((x for x in lst if F(x[0]["t"]) >= f and F(x[0]["t"]) - f <= 12), None)
            last = next((x for x in reversed(lst) if F(x[0]["t"]) <= f), None)
            stations.append((up or last or (lst[0] if lst else (None, "sn")))[1])   # before its first hit: that hit's
        sx = -1 if side == "l" else 1

        def contact(f, sx=sx, stations=stations):
            if stations[f] == "cy":
                return kit["cy"].matrix_world @ Vector((-0.010, 0.006, 0.0022))
            return kit["sn"].matrix_world @ Vector((sx * 0.006, 0.004, 0.0056))

        pos = []
        cur = None
        for f in range(n):
            c = contact(f)
            cur = c if cur is None else cur.lerp(c, 0.35)    # move between snare and cymbal over a few frames
            rest = cur + Vector((0, 0.010, 0.011))
            v = val[f]
            if v >= 0:
                pos.append(rest.lerp(cur, v))
            else:
                pos.append(rest + Vector((0, 0.006 * -v, 0.022 * -v)))
        dr.grip(side, lambda f, pos=pos: pos[f], extra=S_LEN - 0.004)
        stick(f"stick_{side}", dr.el[side], S_LEN)

    return {"players": {"tp": tp, "tb": tb, "bs": bs, "dr": dr}, "kit": kit, "bass": bass, "kicks": kicks,
            "enter": {"dr": enter_dr, "bs": enter_bass, "tp": enter_brass, "tb": enter_brass},
            "env": {"dr": e_dr, "bs": e_bs, "tp": e_br, "tb": e_br}}


def stage_lights(b, n, spot_w=9.0):
    """Key, fill, a wash on the posters, a rim spot, and a spot on each player that comes up as the part comes in."""
    R.area("key", (-0.55, -0.70, 0.75), (0.0, 0.05, 0.10), 16, 0.6)
    R.area("fill", (0.70, -0.60, 0.30), (0.0, 0.05, 0.10), 3, 1.0, "#ffe3c4")
    R.area("wash", (0.0, -0.25, 0.80), (0.0, 0.30, 0.30), 4, 0.5, "#fff1dc")
    rim = bpy.data.lights.new("rim", "SPOT")      # a spot, so none of it reaches the wall behind
    rim.energy, rim.spot_size, rim.spot_blend, rim.color = 5.0, 0.9, 0.5, R.lin("#ffd2a0")[:3]
    o = bpy.data.objects.new("rim", rim)
    R.link(o)
    o.location = (0.0, 0.22, 0.55)
    R.aim(o, (0.0, -0.03, 0.10))
    for nm in ("dr", "bs", "tp", "tb"):
        p, f_in, e = b["players"][nm], b["enter"][nm], b["env"][nm]
        ld = bpy.data.lights.new(f"spot_{nm}", "SPOT")
        ld.spot_size, ld.spot_blend = 0.45, 0.6
        ld.color = R.lin("#fff0d8")[:3]
        o = bpy.data.objects.new(f"spot_{nm}", ld)
        R.link(o)
        o.location = (p.base.x * 0.8, -0.40, 0.60)
        R.aim(o, tuple(p.base))
        lv = np.array([(0.30 if f < f_in - 3 else 0.30 + 0.70 * min(1.0, (f - f_in + 3) / 6)) for f in range(n)])
        key_array(ld, "energy", spot_w * lv * (0.9 + 0.2 * e), index=0, step=2)


def kick_bumps(b, n):
    """All Systems Operational's camera bump on each main kick (0-1, with a small rebound)."""
    F = frame
    main = [e for e in b["kicks"] if e["db"] >= -6]
    return sample(_merge([[(F(e["t"]) - 1, 0.0, "LINEAR"), (F(e["t"]) + 1, 1.0, "LINEAR", True), (F(e["t"]) + 4, -0.4),
                           (F(e["t"]) + 9, 0.0)] for e in main]), n)


def solve(b, n):
    """Key every player's arms from the IK, after everything they hold is keyed; print how far any hand fell short."""
    K.rebind_drivers()
    rep = {}
    for p in b["players"].values():
        rep[p.name] = p.key_arms(n)
    print("IK: worst overreach per arm, mm:", rep)
    return rep
