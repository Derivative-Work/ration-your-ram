#!/usr/bin/env python3
"""The Shorts: config/shorts.json against the timeline -> video/src/data/shorts.json and each Short's audio.

    .venv/bin/python -I scripts/build_short.py

For each output frame a Short shows one master frame (its segments, in order), framed by the shot (or insert window) that
master frame falls in. Captions keep their master timing, mapped into the Short. The audio is the timeline's mix, cut at
the same frames, with a short equal-power crossfade at any splice and fades at the ends (production log 162; two Shorts
since 166).
"""
import json
from pathlib import Path

import numpy as np
import soundfile as sf

REPO = Path(__file__).resolve().parent.parent
XFADE_S = 0.010    # at a splice
FADE_IN_S = 0.005  # at the start (no click)
FADE_OUT_S = 0.060  # at the end, which can fall on the next section's downbeat


def build(sh, cfg, tl, x, sr):
    fps, shots = tl["fps"], tl["shots"]

    def where(mf):   # the shot (and insert window) a master frame falls in
        for s in shots:
            if s["from_frame"] <= mf < s["to_frame"]:
                for w in s.get("insert_windows", []):
                    if s["from_frame"] + w["from"] <= mf < s["from_frame"] + w["from"] + w["frames"]:
                        return s, w["id"]
                return s, s["id"]
        raise SystemExit(f"master frame {mf} is in no shot")

    segs, out = [], 0
    for g in sh["segments"]:
        n = g["to_frame"] - g["from_frame"]
        segs.append({"out": out, "from_frame": g["from_frame"], "frames": n})
        out += n
    total = out

    # framing changes, as runs of output frames
    framing, last = [], None
    for g in segs:
        for i in range(g["frames"]):
            mf = g["from_frame"] + i
            s, key = where(mf)
            if key not in cfg["framing"]:
                raise SystemExit(f"config/shorts.json: no framing for {key} (master frame {mf})")
            fr = cfg["framing"][key]
            stamp = "R" in s["source"] and key == s["id"]   # the render stamp, not over a G insert
            head = fr.get("head")
            if head and key == s["id"] and mf - s["from_frame"] < head["frames"]:   # the shot's first frames, framed apart
                fr, key, stamp = head, key + ".head", head.get("stamp", stamp)
            cur = (key, stamp)
            if cur != last:
                framing.append({"out": g["out"] + i, "key": key, "stamp": stamp,
                                **{k: v for k, v in fr.items() if k not in ("why", "head", "frames", "stamp")}})
                last = cur

    # captions: the sung lines, clipped to each segment, in output frames
    caps = []
    for c in tl["captions"]:
        if c.get("stem") == "Spoken":
            continue
        a, b = c["start"] * fps, c["end"] * fps
        for g in segs:
            lo, hi = max(a, g["from_frame"]), min(b, g["from_frame"] + g["frames"])
            if hi - lo >= 1:
                caps.append({"from": round(g["out"] + lo - g["from_frame"]), "to": round(g["out"] + hi - g["from_frame"]),
                             "text": c["text"]})

    # audio: the mix, cut at the segments' frames, crossfaded at any splice
    spf = sr / fps
    xf = int(XFADE_S * sr)
    pieces = []
    for g in segs:
        a, b = round(g["from_frame"] * spf), round((g["from_frame"] + g["frames"]) * spf)
        pieces.append(x[max(0, a - xf // 2):min(len(x), b + xf // 2)].copy())
    y = pieces[0]
    for p in pieces[1:]:
        t = np.linspace(0, np.pi / 2, xf, dtype=np.float32)[:, None]
        y = np.concatenate([y[:-xf], y[-xf:] * np.cos(t) + p[:xf] * np.sin(t), p[xf:]])
    y = y[xf // 2: xf // 2 + round(total * spf)]
    fi, fo = int(FADE_IN_S * sr), int(FADE_OUT_S * sr)
    y[:fi] *= np.linspace(0, 1, fi, dtype=np.float32)[:, None]
    y[-fo:] *= np.linspace(1, 0, fo, dtype=np.float32)[:, None]
    audio_rel = f"audio/short_{sh['id']}.wav"
    sf.write(REPO / "video/public" / audio_rel, y, sr, subtype="PCM_24")
    return {"id": sh["id"], "what": sh["what"], "frames": total, "seconds": round(total / fps, 3), "segments": segs,
            "framing": framing, "captions": caps, "audio": audio_rel}


def main():
    cfg = json.loads((REPO / "config/shorts.json").read_text())
    tl = json.loads((REPO / "video/src/data/timeline.json").read_text())
    x, sr = sf.read(REPO / tl["mix"], always_2d=True, dtype="float32")
    shorts = [build(sh, cfg, tl, x, sr) for sh in cfg["shorts"]]
    data = {"_doc": "Built by scripts/build_short.py from config/shorts.json and timeline.json (production log 162, 166).",
            "fps": tl["fps"], "width": 1080, "height": 1920, "mix": tl["mix"], "frame": cfg["frame"],
            "caption_style": cfg["captions"], "stamp": cfg["stamp"], "shorts": shorts}
    (REPO / "video/src/data/shorts.json").write_text(json.dumps(data, indent=1, ensure_ascii=False))
    for s in shorts:
        print(f"{s['id']}: {s['frames']} frames ({s['seconds']:.2f} s), {len(s['captions'])} captions, audio {s['audio']}")
        for fr in s["framing"]:
            print(f"  out {fr['out']:5d}  {fr['key']:8s} {fr['mode']:4s} stamp={fr['stamp']}")


if __name__ == "__main__":
    main()
