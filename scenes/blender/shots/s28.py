"""S28, "Full band arrives" (105.72-109.80 s): the new box beside the probe band, powering up as the band comes in, its
UPS showing the real load and the mains sag (user, Nov 27: "Also render S28. Show a depiction of the box next to the
band of probes, and use real power data from one of the runs").

The S01 bandstand and band (ryr_band), playing this window of the song from its own music map
(timing/mix_2026-11-27/music_map_S28.json): silent until the band's entrance at 106.08 s (a cymbal crash and the
snare), then the brass line, bass and drums to about 108.4 s, then the stop under "I've a cellar full of chips".
Beside the stand, on the floor at real size, the new box (ryr_box.pc_case) with its UPS in front. On the band's
entrance the box powers up: the cooler and rear fans spin up from idle, the graphics card's fans start, the memory's
RGB comes on. The UPS's LCD plays the UPS log of the run that made the song's take 4
(runs/new/song/20261125-144622-render/ups.csv, one reading a second), time-lapsed: LOAD in watts, four readings evenly
spaced from the run's first to its peak, with each reading's input voltage on a line below (not on the real display).
The camera starts wide on band and box and pushes in to the LCD.

    blender -b --factory-startup --python scenes/blender/shots/s28.py -- [--frames 0,40,90] [--samples 64]
"""
import csv
import datetime as dt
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

SID = "S28"
RUN = R.REPO / "runs/new/song/20261125-144622-render"
a = R.args()
R.reset()
N = R.frames_of(SID)
s = R.setup(N, a)
s.eevee.motion_blur_steps = 8     # the fans' rotation blurred along its arc, not strobing (user: "flicker inside the case")
s.eevee.motion_blur_max = 64
T0 = R.timing(SID)["start"]
B.use_map("music_map_S28.json", T0)
n = N

# ---------------------------------------------------------------- the band, as in S01
B.bandstand()
band = B.band(n, raise_s=None, drums_from_start=False)
B.stage_lights(band, n)
f_hit = band["enter"]["dr"]                         # the band's entrance: the box powers up with it

# ---------------------------------------------------------------- the new box and its UPS, on the floor beside the stand
box = X.pc_case("box", (0.660, 0.040, -0.080), math.radians(45))
u = X.ups("ups", (0.505, -0.300, -0.080), math.radians(-18))
bpy.context.view_layer.update()

power = np.array([0.0 if f < f_hit - 1 else min(1.0, (f - f_hit + 1) / 10) for f in range(n)])
power = power * power * (3 - 2 * power)
for rot in box["fans"]:
    X.spin(rot, 0.012 + 0.40 * power)                # the cooler and rear fans: idling, then flat out
for rot in box["gpu_fans"]:
    X.spin(rot, 0.36 * power)                        # the card's fans stop at idle and start with the load
hsv, em = box["rgb"]
nt = bpy.data.materials["box.rgb"].node_tree      # the memory's light bars: purple to blue, as in the video
B.key_array(nt, f'nodes["{hsv.name}"].inputs[0].default_value', [0.74 + 0.07 * math.sin(2 * math.pi * f / 40) for f in range(n)])
B.key_array(nt, f'nodes["{em.name}"].inputs[1].default_value', 0.2 + 5.0 * power)
box["glow"].color = R.lin("#7a5cff")[:3]
B.key_array(box["glow"], "energy", 0.05 + 3.2 * power)
B.key_array(box["inner"], "energy", 0.15 + 2.6 * power)
R.area("boxkey", (1.05, -0.65, 0.60), (0.66, 0.04, 0.15), 14, 0.6, "#fff1dc")
R.area("upskey", (0.25, -0.80, 0.40), (0.50, -0.35, 0.10), 4, 0.4, "#fff1dc")

# ---------------------------------------------------------------- the LCD: the run's UPS log, time-lapsed
rows = [r for r in csv.DictReader(open(RUN / "ups.csv")) if r["power_w"] and r["line_v"]]
t_of = lambda r: dt.datetime.fromisoformat(r["timestamp"]).timestamp()  # noqa: E731
t_first = t_of(rows[0])
samples = [(t_of(r) - t_first, float(r["power_w"]), float(r["line_v"]), float(r["load_pct"])) for r in rows]
i_peak = int(np.argmax([x[1] for x in samples]))
i_low = int(np.argmin([x[2] for x in samples]))
t_peak, t_low = samples[i_peak][0], samples[i_low][0]
# The LCD (user, Nov 27: "now there's too much going on in the UPS display ... just show the power increase", then
# "deviate from the UPS' actual display and put the voltage below the power"): the run's first reading until the band
# comes in, then four readings evenly spaced through the run up to its peak (every 29 s of it), each held STEP
# frames, the peak held to the end; the load on the top line, the input voltage of the same reading below it. Before:
# a new reading every 8 frames, the load then the voltage in turn (and every other frame before that).
STEP = 16
A0 = f_hit
A1 = A0 + 3 * STEP


def at(t):
    return max((x for x in samples if x[0] <= t + 1e-6), key=lambda x: x[0])


readings = []
for f in range(n):
    fq = A0 + max(0, f - A0) // STEP * STEP
    x = samples[0] if f < A0 else at(t_peak * min(1.0, (fq - A0) / (A1 - A0)))
    readings.append((x[1], x[2], x[3]))
X.key_lcd(u, readings)
print("LCD:", {"run": str(RUN.relative_to(R.REPO)), "samples": len(samples), "first": samples[0][1:3],
               "peak": (samples[i_peak][1], round(t_peak, 1)), "low_v": (samples[i_low][2], round(t_low, 1)),
               "load_speedup": round(t_peak / ((A1 - A0) / R.FPS), 1),
               "shown": [(i, r[0], r[1]) for i, r in enumerate(readings) if i == 0 or readings[i - 1][:2] != r[:2]]})

# ---------------------------------------------------------------- camera: wide on band and box, then in to the LCD
lcd = u["lcd"].matrix_world.translation.copy()
glass = (box["root"].matrix_world @ Vector((-0.12, 0.0, 0.30)))
cam, tgt = R.camera("cam", (0.30, -1.10, 0.220), (0.30, 0.05, 0.150), 32, fstop=8)
cam.data.dof.focus_object = None
cam.data.clip_start, cam.data.clip_end = 0.05, 10.0
p0c, p0t = Vector((0.30, -1.10, 0.220)), Vector((0.30, 0.05, 0.150))
p1c = lcd + Vector((-0.045, -0.33, 0.030))
p1t = lcd.lerp(glass, 0.40)
bump = B.kick_bumps(band, n)
band_c = Vector((0.0, 0.0, 0.11))
cx, cy, cz, tx, ty, tz, fd = ([] for _ in range(7))
for f in range(n):
    w = min(1.0, max(0.0, (f - 26) / (64 - 26)))
    w = w * w * (3 - 2 * w)
    c = p0c.lerp(p1c, w) + Vector((0, 0.035 * min(f, 26) / 26 * (1 - w), 0.0012 * bump[f]))
    t = p0t.lerp(p1t, w)
    cx.append(c.x), cy.append(c.y), cz.append(c.z), tx.append(t.x), ty.append(t.y), tz.append(t.z)
    fd.append((c - band_c.lerp(lcd, w)).length)
for i, arr in enumerate((cx, cy, cz)):
    B.key_array(cam, "location", arr, index=i)
for i, arr in enumerate((tx, ty, tz)):
    B.key_array(tgt, "location", arr, index=i)
B.key_array(cam.data, "dof.focus_distance", fd)

# ---------------------------------------------------------------- arms
B.solve(band, n)
R.render(SID, a, "the new box beside the probe band powers up as the band comes in; its UPS shows take 4's run, "
                 "load to the peak, then the mains sag")
