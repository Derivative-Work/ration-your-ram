"""S15, "My card was sold with four whole gigs" (brief: "Close on the GTX 970 retail box and its '4GB' label"),
rendered (user, Nov 26: "I don't have the box anymore, this will have to be mocked up").

The box is a mockup (video/src/props/Props.jsx TexBox*: the model's name and its memory as facts.json has it, no
maker's name or trade dress), standing on a shelf. The camera starts on the whole box, focused on "GTX 970", and
pushes in to the "4GB" sticker, pulling focus onto it, by "four whole gigs"; it drifts on through "a promise on the box".

    blender -b --factory-startup --python scenes/blender/shots/s15.py -- [--frames 0,40,124] [--samples 64]
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import ryr_kit as R  # noqa: E402

SID = "S15"
a = R.args()
R.reset()
N = R.frames_of(SID)
s = R.setup(N, a)
four = R.cue(SID, "four whole gigs")
box_w = R.cue(SID, "box")

R.world("#3a3128", 0.25)
R.table("shelf", (2.0, 1.2), mat=R.wood("shelf", "#7a5236", "#4f321e", 3.0))
wall = R.plane("wall", -1.0, -0.05, 1.0, 0.05, R.plaster("wall", "#cdbf9f"))
wall.rotation_euler = (math.pi / 2, 0, 0)
wall.location = (0, 0.35, 0.05)
wall.scale = (1, 10, 1)

W, D, H = 0.29, 0.06, 0.21
front = R.image_mat("box_front", R.TEX / "gpu-box_front.png", 0.32, coat=0.5)
side = R.image_mat("box_side", R.TEX / "gpu-box_side.png", 0.32, coat=0.5)
end = R.image_mat("box_end", R.TEX / "gpu-box_end.png", 0.32, coat=0.5)
box = R.textured_box("box", (W, D, H), {"-y": front, "+y": front, "+z": side, "-z": side, "+x": (end, 1), "-x": (end, 1)},
                     loc=(0, 0.05, H / 2), rot=(0, 0, math.radians(-22)))
# a second box behind, turned away, so the shelf reads as a shelf
R.textured_box("box2", (W, D, H), {"-y": side, "+y": front, "+z": side, "-z": side, "+x": (end, 1), "-x": (end, 1)},
               loc=(0.30, 0.20, H / 2), rot=(0, 0, math.radians(8)))

R.area("key", (-0.7, -0.5, 0.6), (0, 0.05, 0.1), 55, 0.7)
R.area("fill", (0.6, -0.7, 0.3), (0, 0.05, 0.1), 10, 1.2, "#ffe3c4")
R.area("rim", (0.4, 0.6, 0.5), (0, 0.05, 0.1), 30, 0.4, "#ffd2a0")
R.area("glint", (0.1, -0.6, 0.45), (0, 0.05, 0.1), 12, 0.15)

# The sticker's centre on the box front (TexBoxFront: 640 px circle at (1500 + 320, 1620 + 320) of 3425 x 2480).
u, v = (1820 / 3425 - 0.5) * W, (0.5 - 1940 / 2480) * H
rot = math.radians(-22)
sticker = (u * math.cos(rot), 0.05 - D / 2 * math.cos(rot) + u * math.sin(rot) - 0.0, H / 2 + v)
title = ((-0.08) * math.cos(rot), 0.05 - D / 2 + (-0.08) * math.sin(rot), H / 2 + 0.03)

# f/22, so the box reads sharp across the push (user, Nov 26: "use a higher f stop so more is in focus"; was f/2.8)
cam, tgt = R.camera("cam", (0.02, -0.62, 0.20), title, 50, fstop=22.0)
cam.data.dof.focus_object = None
R.key(cam, "location", 0, (0.0, -0.62, 0.21))
R.key(tgt, "location", 0, title)
R.key(cam, "data.dof.focus_distance", 0, 0.63)
R.key(cam, "location", four + 4, (sticker[0] + 0.03, sticker[1] - 0.24, sticker[2] + 0.035))
R.key(tgt, "location", four + 4, sticker)
R.key(cam, "data.dof.focus_distance", four + 4, 0.245)
R.key(cam, "location", N - 1, (sticker[0] + 0.05, sticker[1] - 0.21, sticker[2] + 0.03))
R.key(tgt, "location", N - 1, (sticker[0] + 0.004, sticker[1], sticker[2] + 0.004))
R.key(cam, "data.dof.focus_distance", N - 1, 0.215)

R.render(SID, a, "the GTX 970 box (a mockup) and its 4GB label")
