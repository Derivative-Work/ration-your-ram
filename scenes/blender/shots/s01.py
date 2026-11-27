"""S01, under S03's countdown (0-4.24 s): a band of the series' probes plays the fanfare in front of the posters (user,
Nov 27: "For the intro scene (at the countdown), use the techniques from Sandbox and All Systems Operational to
animate a "band" of probes with the posters behind them").

A wooden bandstand against a plaster wall dressed with the three posters (deliverables/props_2026-11-26, as printed):
"Loose tabs sink ships", "Ration your RAM" and "Your memory is needed at the front". On it, four probes, each playing
its own part from the music map (scripts/music_map.py; scenes/blender/lib/ryr_band.py says what each technique is and
where it comes from):
  - drums (right): the kick, the snare figure and the cymbal, sticks struck onto the heads on each hit's frame;
  - upright bass (left): the left hand stopping each note on the neck, the right hand plucking on the onset, the
    plucked string ringing;
  - trombone and trumpet (centre, turned outwards so the countdown's centre stays clear): horns lowered while the
    drums play alone, raised for the brass's entrance at 1.86 s, pistons and slide following the brass line, the
    probes' "sing" (lift, lens up, halo) breathing with the brass.
Each player's light comes up as the part comes in; the camera eases in and bumps on the main kicks.

    blender -b --factory-startup --python scenes/blender/shots/s01.py -- [--frames 0,40,80] [--samples 64]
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

SID = "S01"
a = R.args()
R.reset()
N = R.frames_of(SID)
s = R.setup(N, a)
F = B.frame
BEATS = B.MAP["beats"]

# ---------------------------------------------------------------- the set
R.world("#2b241d", 0.2)
floor = R.plane("floor", -1.2, -1.2, 1.2, 1.2, R.wood("floor", "#5a3d27", "#33231a", 4.0, 0.5, 0.1), z=-0.08)
wall_m = R.plaster("wall", "#b5a68a")
R.mesh("wall", [(-0.9, 0.30, -0.08), (0.9, 0.30, -0.08), (0.9, 0.30, 0.75), (-0.9, 0.30, 0.75)], [(0, 1, 2, 3)], wall_m)
riser = R.box("riser", (0.70, 0.34, 0.08), (0, 0.0, -0.04), R.wood("riser", "#7a5236", "#4e321f", 5.0, 0.6, 0.05), bevel=0.003)
R.box("riser.trim", (0.70, 0.004, 0.012), (0, -0.171, -0.008), R.principled("trim_red", "#b2271f", 0.4, coat=0.4))
R.box("riser.trim2", (0.70, 0.004, 0.006), (0, -0.171, -0.022), R.principled("trim_cream", "#efe4cc", 0.6))

PW, PH = 8.5 * R.IN, 11 * R.IN
POSTERS = [("poster_loose-tabs-sink-ships.png", -0.238, 0.300, 0.020),
           ("poster_ration-your-ram.png", 0.000, 0.312, -0.010),
           ("poster_your-memory-is-needed.png", 0.238, 0.298, 0.015)]
pin = R.principled("pin_red", "#b2271f", 0.3, coat=0.8)
for i, (png, cx, cz, tilt) in enumerate(POSTERS):
    v = [(-PW / 2, 0, -PH / 2), (PW / 2, 0, -PH / 2), (PW / 2, 0, PH / 2), (-PW / 2, 0, PH / 2)]
    o = R.mesh(f"poster{i}", v, [(0, 1, 2, 3)], R.image_mat(f"poster{i}", R.PROPS / png, 0.7),
               uvs=[(0, 0), (1, 0), (1, 1), (0, 1)], loc=(cx, 0.2985, cz))
    o.rotation_euler = (0, tilt, 0)
    bpy.context.view_layer.update()
    for k, sx in enumerate((-1, 1)):
        p = o.matrix_world @ Vector((sx * (PW / 2 - 0.012), 0, PH / 2 - 0.012))
        R.K.mesh_obj(f"poster{i}.pin{k}", bpy.ops.mesh.primitive_uv_sphere_add, pin, None, radius=0.0035,
                     location=(p.x, 0.296, p.z))

# ---------------------------------------------------------------- the players
n = N
e_dr, e_bs, e_br = B.env("drums", n), B.env("bass", n), B.env("brass", n)
kicks = B.events("kick", -12)
snares = B.events("snare", -24)
cymbals = B.events("cymbal", -15)
bass_notes = B.events("bass", -12)
brass_notes = B.events("brass", -15)
enter_bass, enter_brass = F(bass_notes[0]["t"]), F(brass_notes[0]["t"])

# Trumpet (the lead, Sandbox Rhapsody's amber) and trombone (Not Yet's green), turned outwards.
tp = B.Player("tp", "amber", (0.058, -0.035, 0.112), rot_z=0.32)
tb = B.Player("tb", "standby", (-0.060, -0.035, 0.112), rot_z=-0.32)
horn = {"tp": B.trumpet("trumpet", tp.root), "tb": B.trombone("trombone", tb.root)}

# The horns come up for the entrance: lowered (pointing at the stand) while the drums play alone.
raise0, raise1 = F(1.05), F(1.55)
for h in horn.values():
    B.write_keys(h["hold"], "rotation_euler", [(0, 0.85), (raise0, 0.85), (raise1, 0.0), (n - 1, 0.0)], 0)

# Pistons: each valve pressed for the notes whose fingering uses it (sr_anim key_press, 2.5 mm).
for k, st in enumerate(horn["tp"]["pistons"]):
    evs = [e for e in brass_notes if str(k + 1) in B.trumpet_valves(e["pitch"])]
    press = B.sample(B.key_press(evs, depth=0.0025, pre=3, release=6, min_hold=4), n)
    B.key_array(st, "location", 0.0050 - press, index=2)

# Slide: to each note's position over the 4 frames before it, held (7 positions over 15 mm).
keys = [(0, 0.0)]
for e in brass_notes:
    y = -(B.trombone_position(e["pitch"]) - 1) * 0.0025
    keys += [(F(e["t"]) - 4, keys[-1][1]), (F(e["t"]), y)]
B.write_keys(horn["tb"]["slide"], "location", keys, 1, "BEZIER")

# Breath: the probes' "sing" from the brass envelope, from the entrance on.
gate = np.array([1.0 if f >= enter_brass - 2 else 0.0 for f in range(n)])
breath = B.smooth_follow(np.clip((e_br - 0.35) / 0.55, 0, 1) * gate)
for p in (tp, tb):
    B.key_array(p.top, '["sing"]', 0.85 * breath)
    B.write_keys(p.top, '["led"]', B.led_pulse(brass_notes) or [(0, 0.04)], 0, "LINEAR")
    p.body(n, e_br, BEATS, enter_f=enter_brass, lean=0.0, sway_phase=0.0 if p is tp else 1.7)
    for side in "lr":
        g = horn[p.name]["grip"][side]
        p.grip(side, lambda f, g=g: g.matrix_world.translation.copy())

# Upright bass, its player at its right hand side, turned to the neck.
bass = B.upright_bass("bass", (-0.192, 0.030, 0.0), rot_z=0.30, scale=1.15)
bpy.context.view_layer.update()
bM0 = bass["root"].matrix_world.copy()
bs_at = bM0 @ Vector((0.030, -0.013, 0.126))      # beside the strings, between the nut and the pluck
bs = B.Player("bs", "amber", tuple(bs_at), rot_z=0.30 - 0.55, scale=1.0)
B.write_keys(bs.top, '["led"]', B.led_pulse(bass_notes) or [(0, 0.04)], 0, "LINEAR")
bs.body(n, e_bs, BEATS, enter_f=enter_bass, lean=0.06, sway_phase=0.9)

stops = []                    # (frame, string, semitones) for each note
for e in bass_notes:
    i, k = B.bass_stop(e["pitch"])
    stops.append((F(e["t"]), i, k, e))
Ls = bass["znut"] - bass["zbr"]


def neck_point(i, k):
    if k == 0:   # an open string: the hand off the board, by the nut
        return Vector((bass["xs"][i] - 0.002, bass["y_board"] - 0.006, bass["znut"] - 0.014))
    return Vector((bass["xs"][i], bass["y_board"] - 0.0012, bass["znut"] - Ls * (1 - 2 ** (-k / 12))))


left_keys = []
first = stops[0] if stops else None
for f in range(n):
    nxt = next((st for st in stops if st[0] - 4 > f), None)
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
pluck = B.sample(B.key_press([st[3] for st in stops], depth=1.0, pre=3, release=8, min_hold=2), n)
plucked = []
for f in range(n):
    st = next((x for x in reversed(stops) if x[0] - 3 <= f), stops[0] if stops else None)
    i = st[1] if st else 3
    x = bass["xs"][i] + 0.0045 - 0.009 * pluck[f]
    plucked.append(Vector((x, bass["y_board"] - 0.0015 - 0.002 * (1 - pluck[f]), bass["z_board_end"] + 0.012)))
bs.grip("l", lambda f: bass["root"].matrix_world @ left_keys[f])
bs.grip("r", lambda f: bass["root"].matrix_world @ plucked[f])
for i, st_o in enumerate(bass["strings"]):
    ring = B.sample(B.bell([st[3] for st in stops if st[1] == i], min_len=30, cycles_per_s=9.0), n)
    B.key_array(st_o, "location", bass["xs"][i] + 0.0007 * ring, index=0)

# Drums, the drummer behind the kit.
kit = B.drum_kit("kit", (0.172, -0.010, 0.0), scale=1.3)
bpy.context.view_layer.update()
dr = B.Player("dr", "standby", (0.172, 0.070, 0.128), rot_z=0.0)
hit_k = B.sample(B._merge([[(F(e["t"]) - 1, 0.0, "LINEAR"), (F(e["t"]), 1.0, "LINEAR", True), (F(e["t"]) + 3, 0.5, "LINEAR"),
                             (F(e["t"]) + 9, 0.0, "LINEAR")] for e in kicks]), n)
B.write_keys(dr.top, '["led"]', B.led_pulse(sorted(kicks + snares, key=lambda e: e["t"])) or [(0, 0.04)], 0, "LINEAR")
dr.body(n, e_dr, BEATS, enter_f=0, lean=0.12, extra_z=-0.0015 * hit_k, sway_phase=2.4)
for i in range(3):
    B.key_array(kit["bd"], "scale", 1.0 + 0.035 * hit_k, index=i)
ring = B.sample(B.bell(cymbals, min_len=36, cycles_per_s=3.0), n)
B.key_array(kit["cy"], "rotation_euler", 0.20 + 0.12 * ring, index=0)
B.key_array(kit["cy"], "rotation_euler", 0.10 + 0.05 * ring, index=1)

# Sticking: the cymbal is the right hand's; the snare figure alternates, the left taking any snare hit that falls with
# a cymbal hit or just before one.
cyf = [F(e["t"]) for e in cymbals]
hands = {"l": [], "r": [(e, "cy") for e in cymbals]}
nxt = "l"
for e in snares:
    f0 = F(e["t"])
    busy_r = any(abs(f0 - c) <= 7 for c in cyf)
    side = "l" if busy_r else nxt
    hands[side].append((e, "sn"))
    nxt = "r" if side == "l" else "l"
S_LEN = 0.040
for side, lst in hands.items():
    lst.sort(key=lambda x: x[0]["t"])
    val = B.sample(B.striker([x[0] for x in lst], wind=10, settle=16), n)
    stations = []
    for f in range(n):
        up = next((x for x in lst if F(x[0]["t"]) >= f and F(x[0]["t"]) - f <= 12), None)
        last = next((x for x in reversed(lst) if F(x[0]["t"]) <= f), None)
        stations.append((up or last or (lst[0] if lst else (None, "sn")))[1])   # before its first hit: that hit's
    sx = -1 if side == "l" else 1

    def contact(f, side=side, sx=sx, stations=stations):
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
    B.stick(f"stick_{side}", dr.el[side], S_LEN)

# ---------------------------------------------------------------- light
R.area("key", (-0.55, -0.70, 0.75), (0.0, 0.05, 0.10), 16, 0.6)
R.area("fill", (0.70, -0.60, 0.30), (0.0, 0.05, 0.10), 3, 1.0, "#ffe3c4")
R.area("wash", (0.0, -0.25, 0.80), (0.0, 0.30, 0.30), 4, 0.5, "#fff1dc")
rim = bpy.data.lights.new("rim", "SPOT")      # a spot, so none of it reaches the wall behind
rim.energy, rim.spot_size, rim.spot_blend, rim.color = 5.0, 0.9, 0.5, R.lin("#ffd2a0")[:3]
o = bpy.data.objects.new("rim", rim)
R.link(o)
o.location = (0.0, 0.22, 0.55)
R.aim(o, (0.0, -0.03, 0.10))
spots = {"dr": (dr, 0, e_dr), "bs": (bs, enter_bass, e_bs), "tp": (tp, enter_brass, e_br), "tb": (tb, enter_brass, e_br)}
for nm, (p, f_in, e) in spots.items():
    ld = bpy.data.lights.new(f"spot_{nm}", "SPOT")
    ld.spot_size, ld.spot_blend = 0.45, 0.6
    ld.color = R.lin("#fff0d8")[:3]
    o = bpy.data.objects.new(f"spot_{nm}", ld)
    R.link(o)
    o.location = (p.base.x * 0.8, -0.40, 0.60)
    R.aim(o, tuple(p.base))
    lv = np.array([(0.30 if f < f_in - 3 else 0.30 + 0.70 * min(1.0, (f - f_in + 3) / 6)) for f in range(n)])
    B.key_array(ld, "energy", 9.0 * lv * (0.9 + 0.2 * e), index=0, step=2)

# ---------------------------------------------------------------- camera: eases in; bumps on the main kicks
cam, tgt = R.camera("cam", (0.0, -0.60, 0.150), (0.0, 0.06, 0.168), 40, fstop=11)
main = [e for e in kicks if e["db"] >= -6]
bump = B.sample(B._merge([[(F(e["t"]) - 1, 0.0, "LINEAR"), (F(e["t"]) + 1, 1.0, "LINEAR", True), (F(e["t"]) + 4, -0.4),
                            (F(e["t"]) + 9, 0.0)] for e in main]), n)
u = np.array([0.5 - 0.5 * math.cos(math.pi * f / (n - 1)) for f in range(n)])
B.key_array(cam, "location", 0.0 * u, index=0)
B.key_array(cam, "location", -0.60 + 0.07 * u, index=1)
B.key_array(cam, "location", 0.150 - 0.006 * u + 0.0012 * bump, index=2)
B.key_array(tgt, "location", 0.168 - 0.006 * u, index=2)

# ---------------------------------------------------------------- arms
R.K.rebind_drivers()
rep = {}
for p in (tp, tb, bs, dr):
    rep[p.name] = p.key_arms(n)
print("IK: worst overreach per arm, mm:", rep)
R.render(SID, a, "a probe band (drums, upright bass, trombone, trumpet) plays the fanfare before the three posters")
