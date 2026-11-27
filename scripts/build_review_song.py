#!/usr/bin/env python3
"""S27d's review page: the YuE2 song section of the real take-review page, captured read-only by
scripts/review_capture.mjs (user, Nov 27: "S27d: script something using the actual review page (read-only)").

    python3 scripts/build_review_song.py assets/gen/review/<YYYYmmdd-HHMMSS>

Hard-links the section's screenshot to video/public/gen/review_song.png and writes video/src/data/review_song.json: the
page's size, the approved score card that was rendered (the last approved one: version A's edit of score 1) and the
chosen take, as the capture measured them. Nothing is chosen here: both come from the page's own state.
"""
import json
import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
cap = REPO / sys.argv[1]
info = json.loads((cap / "capture.json").read_text())
sec = info["sections"]["song"]
approved = [c for c in sec["scores"] if c["approved"]]
chosen = [t for t in sec["takes"] if t["chosen"]]
assert approved and len(chosen) == 1, "expected an approved score and one chosen take"
png = REPO / "video/public/gen/review_song.png"
if png.exists():
    png.unlink()
os.link(cap / "song.png", png)
from PIL import Image  # noqa: E402
w, h = Image.open(png).size
out = {"capture": str(cap.relative_to(REPO)), "url": info["url"], "captured_at": info["captured_at"], "width": w,
       "height": h, "approved": {k: approved[-1][k] for k in ("x", "y", "w", "h")},
       "chosen": {"id": chosen[0]["id"], **{k: chosen[0][k] for k in ("x", "y", "w", "h")}}}
(REPO / "video/src/data/review_song.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
