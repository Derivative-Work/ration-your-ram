#!/usr/bin/env python3
"""The ration books' stamp holes, for the renders: where each stamp tears out of the inside sheet.

    ~/Code/music-deslop/.venv/bin/python -I scripts/book_holes.py   (numpy, Pillow)

The stamps sit where video/src/props/Props.jsx lays them out (the inside sheet's right half: a 2-column grid at
(150, 110) in the half, stamps 620 x 470, gaps 110 and 92, a dotted perforation 18-32 px outside each). The tear runs
along the perforation's centre line, 25 px outside the stamp; each hole's edge wanders by up to 3 px, from a fixed
seed, like torn card. Checked against the printed sheets: each stamp's red border (or, for the black stamp, its ink)
must be where the layout says, or nothing is written.

Writes assets/render/textures/book_holes.png (white = hole; same size as the sheets) and book_holes.json (the stamp
rectangles in pixels and in 0-1 texture coordinates, y down), which the Blender kit reads.
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "assets/render/textures"
SHEETS = {"ration": REPO / "deliverables/props_2026-11-26/ration-book_2-inside.png",
          "hoard": REPO / "deliverables/props_hoard_2026-11-26/hoard-book_2-inside.png"}
W, H = 3300, 2550
HALF, LEFT, TOP, SW, SH, GX, GY, TEAR = 1650, 150, 110, 620, 470, 110, 92, 25
RED, INK = np.array([0xb3, 0x26, 0x1e]), np.array([0x1d, 0x1a, 0x14])


def rects(n=8):
    return [(HALF + LEFT + (k % 2) * (SW + GX), TOP + (k // 2) * (SH + GY), SW, SH) for k in range(n)]


def near(px, ref, tol=40):
    return np.abs(px.astype(int) - ref).max() <= tol


def main():
    out = {"size": [W, H], "tear_px": TEAR, "stamps": [], "checked": {}}
    for name, path in SHEETS.items():
        im = np.asarray(Image.open(path).convert("RGB"))
        assert im.shape[:2] == (H, W), (name, im.shape)
        ok = []
        for k, (x, y, w, h) in enumerate(rects()):
            border = im[y + h // 2, x + 30]          # the stamp's inner border, 26-34 px in
            body = im[y + 12, x + 12]
            slow = near(body, INK)
            ok.append(bool(slow or near(border, RED)))
        out["checked"][name] = {"sheet": str(path.relative_to(REPO)), "stamps_found": ok,
                                "black_stamps": [k for k, (x, y, w, h) in enumerate(rects()) if near(im[y + 12, x + 12], INK)]}
        if not all(ok):
            raise SystemExit(f"{name}: stamps not where the layout says: {ok}")
    rng = np.random.default_rng(970)
    mask = np.zeros((H, W), np.uint8)
    for k, (x, y, w, h) in enumerate(rects()):
        x0, y0, x1, y1 = x - TEAR, y - TEAR, x + w + TEAR, y + h + TEAR
        mask[y0:y1, x0:x1] = 255
        # a ragged edge: knock out or add small bites along all four sides
        for side in range(4):
            n = (x1 - x0) if side < 2 else (y1 - y0)
            wob = np.convolve(rng.normal(0, 1.6, n + 40), np.ones(9) / 9, "same")[20:20 + n]
            for i, d in enumerate(np.round(wob).astype(int)):
                if side == 0:
                    a, b = sorted((y0, y0 + d)); mask[a:b, x0 + i] = 0 if d > 0 else 255
                elif side == 1:
                    a, b = sorted((y1, y1 + d)); mask[a:b, x0 + i] = 255 if d > 0 else 0
                elif side == 2:
                    a, b = sorted((x0, x0 + d)); mask[y0 + i, a:b] = 0 if d > 0 else 255
                else:
                    a, b = sorted((x1, x1 + d)); mask[y0 + i, a:b] = 255 if d > 0 else 0
        out["stamps"].append({"k": k, "px": [x, y, w, h], "hole_px": [x0, y0, x1 - x0, y1 - y0],
                              "uv": [round(x0 / W, 6), round(y0 / H, 6), round(x1 / W, 6), round(y1 / H, 6)]})
    Image.fromarray(mask).filter(ImageFilter.GaussianBlur(0.8)).save(OUT / "book_holes.png")
    (OUT / "book_holes.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out["checked"]), "->", (OUT / "book_holes.png").relative_to(REPO))


if __name__ == "__main__":
    main()
