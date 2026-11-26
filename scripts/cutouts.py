#!/usr/bin/env python3
"""Cut a generated still out of its plain backdrop and find its blank screen, for compositing in Remotion.

    .venv/bin/python -I scripts/cutouts.py assets/gen/stills/monitor_cabinet/monitor_cabinet_s1101.png [...]

The method of Effective Immediately's scripts/cutouts.py (read, not changed): the still is generated on a plain light
grey backdrop, so the object is what differs from the backdrop's colour; GrabCut refines that edge; holes inside the
object are filled and only the largest region is kept. The screen, prompted "blank and evenly glowing pale white", is
the largest bright, unsaturated region inside the object. Writes, per still, into assets/gen/cutouts/<item>/:
  <stem>_cabinet.png   the object, RGBA, cropped to its bounds
  <stem>_screen.png    the screen's mask in the same crop (white = screen); <stem>_screen_alpha.png the same as alpha,
                       for CSS mask-image in Remotion
  <stem>.json          sizes, the screen's box, and the checks below
Never overwrites. Nothing is picked here; the user picks the still.
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from scipy import ndimage as ndi

REPO = Path(__file__).resolve().parent.parent


def largest(mask):
    lab, n = ndi.label(mask)
    if not n:
        raise SystemExit("empty mask")
    return lab == (np.argmax(ndi.sum(mask, lab, range(1, n + 1))) + 1)


def cut(path):
    im = cv2.imread(str(path), cv2.IMREAD_COLOR)
    H, W = im.shape[:2]
    lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(np.float32)
    # The backdrop darkens toward the floor, so model it row by row from the left and right edges (v1 used one colour
    # and kept patches of floor; archive/cutouts_v1).
    edges = np.concatenate([lab[:, :16], lab[:, -16:]], axis=1)
    rows = ndi.median_filter(np.median(edges, axis=1), size=(31, 1), mode="nearest")
    backdrop = np.median(rows, axis=0)
    dist = np.linalg.norm(lab - rows[:, None, :], axis=2)
    core = ndi.binary_fill_holes(ndi.binary_closing(largest(dist > 28), iterations=8))
    gc = np.full((H, W), cv2.GC_BGD, np.uint8)
    gc[ndi.binary_dilation(core, iterations=14)] = cv2.GC_PR_BGD
    gc[core] = cv2.GC_PR_FGD
    gc[ndi.binary_erosion(core, iterations=14)] = cv2.GC_FGD
    cv2.setRNGSeed(1101)
    cv2.grabCut(im, gc, None, np.zeros((1, 65)), np.zeros((1, 65)), 4, cv2.GC_INIT_WITH_MASK)
    m = (gc == cv2.GC_FGD) | (gc == cv2.GC_PR_FGD)
    # The soft floor shadow is darker backdrop: unsaturated and close to the backdrop's hue. Keep it out.
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    shadow = (hsv[..., 1] < 40) & (hsv[..., 2] > 70) & ~ndi.binary_erosion(core, iterations=24)
    m = ndi.binary_fill_holes(largest(ndi.binary_opening(m & ~shadow, iterations=2)))
    alpha = cv2.GaussianBlur((m * 255).astype(np.uint8), (0, 0), 1.0)
    # The screen: bright and unsaturated, inside the object, the largest such region.
    v, s = hsv[..., 2].astype(np.int16), hsv[..., 1].astype(np.int16)
    scr = largest(ndi.binary_opening((v > 185) & (s < 45) & ndi.binary_erosion(m, iterations=10), iterations=3))
    scr = ndi.binary_fill_holes(ndi.binary_closing(scr, iterations=6))
    ys, xs = np.nonzero(alpha > 8)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    rgba = np.dstack([im, alpha])[y0:y1, x0:x1]
    smask = cv2.GaussianBlur((scr * 255).astype(np.uint8), (0, 0), 1.5)[y0:y1, x0:x1]
    sy, sx = np.nonzero(scr[y0:y1, x0:x1])
    box = {"x": int(sx.min()), "y": int(sy.min()), "w": int(sx.max() - sx.min() + 1), "h": int(sy.max() - sy.min() + 1)}
    fill = float(scr.sum()) / (box["w"] * box["h"])
    return rgba, smask, {"source": str(Path(path).resolve().relative_to(REPO)), "width": int(x1 - x0),
                         "height": int(y1 - y0), "crop": [int(x0), int(y0), int(x1), int(y1)], "screen": box,
                         "screen_fill_of_box": round(fill, 3),
                         "object_fraction": round(float(m.sum()) / (H * W), 3),
                         "backdrop_lab": [round(float(c), 1) for c in backdrop]}


def screen_alpha(rgba, smask, grow=12):
    """The screen mask as alpha for CSS mask-image (which reads alpha), grown into the pale rim the first mask stops
    short of (up to `grow` px, bright pixels only, so it stops at the dark bezel)."""
    v = cv2.cvtColor(rgba[..., :3], cv2.COLOR_BGR2HSV)[..., 2]
    m = smask > 127
    for _ in range(grow):
        m = m | (ndi.binary_dilation(m) & (v > 130))
    a = cv2.GaussianBlur((m * 255).astype(np.uint8), (0, 0), 1.2)
    return np.dstack([np.full_like(a, 255)] * 3 + [a])


def main():
    for p in map(Path, sys.argv[1:]):
        item = p.parent.name
        out = REPO / "assets/gen/cutouts" / item
        out.mkdir(parents=True, exist_ok=True)
        stem = p.stem
        if (out / f"{stem}.json").exists():
            print(stem, "exists, skipped")
            continue
        rgba, smask, info = cut(p)
        cv2.imwrite(str(out / f"{stem}_cabinet.png"), rgba)
        cv2.imwrite(str(out / f"{stem}_screen.png"), smask)
        cv2.imwrite(str(out / f"{stem}_screen_alpha.png"), screen_alpha(rgba, smask))
        (out / f"{stem}.json").write_text(json.dumps(info, indent=1))
        print(stem, json.dumps({k: info[k] for k in ("width", "height", "screen", "screen_fill_of_box", "object_fraction")}))


if __name__ == "__main__":
    main()
