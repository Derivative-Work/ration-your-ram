#!/usr/bin/env python3
"""The Short: config/short.json against the timeline -> video/src/data/short.json and its spliced audio.

    .venv/bin/python -I scripts/build_short.py

For each output frame the Short shows one master frame (the segments, in order), framed by the shot (or insert window)
that master frame falls in. Captions keep their master timing, mapped into the Short. The audio is the timeline's mix,
cut at the same frames, with a short equal-power crossfade at each splice (production log 162).
"""
import json
from pathlib import Path

import numpy as np
import soundfile as sf

REPO = Path(__file__).resolve().parent.parent
XFADE_S = 0.010   # at each splice
EDGE_S = 0.005    # fade in at the start, out at the end (no click)


def main():
    cfg = json.loads((REPO / "config/short.json").read_text())
    tl = json.loads((REPO / "video/src/data/timeline.json").read_text())
    fps = tl["fps"]
    shots = tl["shots"]

    def where(mf):   # the shot (and insert window) a master frame falls in
        for s in shots:
            if s["from_frame"] <= mf < s["to_frame"]:
                for w in s.get("insert_windows", []):
                    if s["from_frame"] + w["from"] <= mf < s["from_frame"] + w["from"] + w["frames"]:
                        return s, w["id"]
                return s, s["id"]
        raise SystemExit(f"master frame {mf} is in no shot")

    segs, out = [], 0
    for g in cfg["segments"]:
        n = g["to_frame"] - g["from_frame"]
        segs.append({"out": out, "from_frame": g["from_frame"], "frames": n, "what": g["what"]})
        out += n
    total = out

    # framing changes, as runs of output frames
    framing, last = [], None
    for g in segs:
        for i in range(g["frames"]):
            mf = g["from_frame"] + i
            s, key = where(mf)
            if key not in cfg["framing"]:
                raise SystemExit(f"config/short.json: no framing for {key} (master frame {mf})")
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
                caps.append({"from": round(g["out"] + lo - g["from_frame"]), "to": round(g["out"] + hi - g["from_frame"]), "text": c["text"]})

    # audio: the mix, cut at the segments' frames, crossfaded at each splice
    mix_path = REPO / tl["mix"]
    x, sr = sf.read(mix_path, always_2d=True, dtype="float32")
    spf = sr / fps
    xf, edge = int(XFADE_S * sr), int(EDGE_S * sr)
    pieces = []
    for g in segs:
        a, b = round(g["from_frame"] * spf), round((g["from_frame"] + g["frames"]) * spf)
        pieces.append(x[max(0, a - xf // 2):min(len(x), b + xf // 2)].copy())
    y = pieces[0]
    for p in pieces[1:]:
        t = np.linspace(0, np.pi / 2, xf, dtype=np.float32)[:, None]
        mixed = y[-xf:] * np.cos(t) + p[:xf] * np.sin(t)
        y = np.concatenate([y[:-xf], mixed, p[xf:]])
    y = y[xf // 2: xf // 2 + round(total * spf)]
    ramp = np.linspace(0, 1, edge, dtype=np.float32)[:, None]
    y[:edge] *= ramp
    y[-edge:] *= ramp[::-1]
    audio_rel = f"audio/{cfg['id']}.wav"
    sf.write(REPO / "video/public" / audio_rel, y, sr, subtype="PCM_24")

    data = {"_doc": "Built by scripts/build_short.py from config/short.json and timeline.json (production log 162).",
            "id": cfg["id"], "fps": fps, "width": 1080, "height": 1920, "frames": total, "seconds": round(total / fps, 3),
            "segments": segs, "framing": framing, "captions": caps, "audio": audio_rel, "mix": tl["mix"],
            "frame": cfg["frame"], "caption_style": cfg["captions"], "stamp": cfg["stamp"]}
    (REPO / "video/src/data/short.json").write_text(json.dumps(data, indent=1, ensure_ascii=False))
    print(f"{cfg['id']}: {total} frames ({total / fps:.2f} s), {len(framing)} framing runs, {len(caps)} captions; "
          f"audio {audio_rel} ({len(y) / sr:.3f} s)")
    for fr in framing:
        print(f"  out {fr['out']:5d}  {fr['key']:5s} {fr['mode']:4s} stamp={fr['stamp']}")


if __name__ == "__main__":
    main()
