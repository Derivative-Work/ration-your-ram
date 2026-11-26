#!/usr/bin/env python3
"""S27a's picture and sound from a capture of the real review page (scripts/review_capture.mjs): Act 2a's sections
stacked in page order into one tall strip, cropped so it holds exactly the ACE-Step takes (the YuE2 batch that sits at
the bottom of "song take" belongs to Act 2b), plus every take's box, note and length, and a hard link to each take
for the snatches that play under the line. CPU only; nothing is chosen here: which take sounds at a moment is the one
centred on the monitor at that moment (video/src/scenes/Scenes3.jsx).

    ~/Code/music-deslop/.venv/bin/python -I scripts/build_review_strip.py assets/gen/review/<capture>

Writes video/public/gen/review_act2a.png, video/src/data/review_act2a.json, video/public/gen/act2a/*.flac (links).
"""
import json
import os
import sys
from pathlib import Path

import soundfile as sf
from PIL import Image

REPO = Path(__file__).resolve().parent.parent
SECTIONS = ["verse1", "verse1_chorus", "song_take"]


def act2a_runs():
    """Run folders of Act 2a: ACE-Step batches on the new box (as scripts/build_facts.py counts them)."""
    out = set()
    for rj in REPO.glob("runs/new/*/2026*/run.json"):
        if json.loads(rj.read_text()).get("generator", "acestep") == "acestep":
            out.add(str(rj.parent.relative_to(REPO / "runs")))
    return out


def main():
    cap = REPO / sys.argv[1]
    info = json.loads((cap / "capture.json").read_text())
    runs = act2a_runs()
    secs = sorted(SECTIONS, key=lambda s: info["sections"][s]["y"])   # page order
    strips, takes, y0 = [], [], 0
    for s in secs:
        sec = info["sections"][s]
        img = Image.open(cap / sec["png"]).convert("RGB")
        keep = [t for t in sec["takes"] if str(Path(t["id"]).parent) in runs]
        drop = [t for t in sec["takes"] if str(Path(t["id"]).parent) not in runs]
        h = img.height
        if drop:
            # Everything from the first non-Act-2a batch down is cut: its batch line sits just above its first card.
            assert min(t["y"] for t in drop) > max(t["y"] + t["h"] for t in keep), f"{s}: Act 2b takes are not last"
            h = int(min(t["y"] for t in drop) - 70)
        strips.append(img.crop((0, 0, img.width, h)))
        for t in keep:
            f = REPO / "runs" / t["id"]
            takes.append({**{k: t[k] for k in ("id", "note", "rejected", "chosen")}, "section": s,
                          "x": round(t["x"], 1), "y": round(t["y"] + y0, 1), "w": round(t["w"], 1),
                          "h": round(t["h"], 1), "duration_s": round(sf.info(f).duration, 3),
                          "src": f"gen/act2a/{t['id'].replace('/', '__')}"})
        y0 += h
    w = max(i.width for i in strips)
    out = Image.new("RGB", (w, y0), (251, 246, 232))
    y = 0
    for i in strips:
        out.paste(i, (0, y))
        y += i.height
    out.save(REPO / "video/public/gen/review_act2a.png", optimize=True)
    links = REPO / "video/public/gen/act2a"
    links.mkdir(parents=True, exist_ok=True)
    for t in takes:
        dst = REPO / "video/public" / t["src"]
        if not dst.exists():
            os.link(REPO / "runs" / t["id"], dst)
    data = {"capture": str(cap.relative_to(REPO)), "url": info["url"], "captured_at": info["captured_at"],
            "width": w, "height": y0, "takes": takes, "count": len(takes),
            "rejected_with_notes": sum(1 for t in takes if t["rejected"] and t["note"])}
    (REPO / "video/src/data/review_act2a.json").write_text(json.dumps(data, indent=1))
    print(f"review_act2a.png {w} x {y0}; {len(takes)} takes ({data['rejected_with_notes']} rejected with a note)")


if __name__ == "__main__":
    main()
