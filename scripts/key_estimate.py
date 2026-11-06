#!/usr/bin/env python3
"""Estimate the musical key of takes: Krumhansl-Schmuckler profiles on a CQT chromagram (librosa), CPU only.

The whole take gets one key, plus one key per window (default 8 s, hop 4 s) so a key that drifts shows up.
Also reports the tuning offset in cents (librosa.estimate_tuning) since a take can sit between semitones,
and the correlation margin between the best and second-best key (small margin = ambiguous).
This is an estimate for the user, not a take choice. Writes RUN_DIR/key_<take stem>.json (never overwrites).

    .venv/bin/python -I scripts/key_estimate.py RUN_DIR [RUN_DIR ...] [--window 8] [--hop 4]
"""
import argparse
import json
from pathlib import Path

import librosa
import numpy as np

NOTES = ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]
# Krumhansl & Kessler (1982) probe-tone profiles.
MAJOR = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
MINOR = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])


def keys_for(chroma_vec):
    scores = []
    for i in range(12):
        for mode, prof in (("major", MAJOR), ("minor", MINOR)):
            scores.append((float(np.corrcoef(chroma_vec, np.roll(prof, i))[0, 1]), f"{NOTES[i]} {mode}"))
    scores.sort(reverse=True)
    return scores


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="+")
    ap.add_argument("--window", type=float, default=8.0)
    ap.add_argument("--hop", type=float, default=4.0)
    args = ap.parse_args()
    for rd in map(Path, args.runs):
        for f in sorted(rd.glob("take-*.flac")):
            out = rd / f"key_{f.stem}.json"
            if out.exists():
                res = json.loads(out.read_text())
            else:
                y, sr = librosa.load(f, sr=22050, mono=True)
                tuning = float(librosa.estimate_tuning(y=y, sr=sr))
                hop_len = 512
                chroma = librosa.feature.chroma_cqt(y=y, sr=sr, hop_length=hop_len, tuning=tuning)
                fps = sr / hop_len
                whole = keys_for(chroma.mean(axis=1))
                wins = []
                w, h = int(args.window * fps), int(args.hop * fps)
                for s in range(0, max(1, chroma.shape[1] - w + 1), h):
                    seg = chroma[:, s:s + w]
                    if seg.sum() == 0:
                        continue
                    k = keys_for(seg.mean(axis=1))
                    wins.append({"start": round(s / fps, 2), "end": round((s + seg.shape[1]) / fps, 2),
                                 "key": k[0][1], "r": round(k[0][0], 3), "margin": round(k[0][0] - k[1][0], 3)})
                res = {"take": f.name, "method": "Krumhansl-Kessler profiles on librosa chroma_cqt",
                       "librosa": librosa.__version__, "duration_s": round(len(y) / sr, 2),
                       "tuning_cents": round(tuning * 100, 1),
                       "key": whole[0][1], "r": round(whole[0][0], 3),
                       "runner_up": whole[1][1], "margin": round(whole[0][0] - whole[1][0], 3),
                       "window_s": args.window, "hop_s": args.hop, "windows": wins}
                out.write_text(json.dumps(res, indent=1))
            wk = [x["key"] for x in res["windows"]]
            share = max(wk.count(k) for k in set(wk)) / len(wk) if wk else 0
            print(f"{rd}  {res['take']}  {res['key']:9} r {res['r']:.2f} (next {res['runner_up']}, margin "
                  f"{res['margin']:.3f})  tuning {res['tuning_cents']:+.0f} c  windows: {' '.join(wk)}  "
                  f"same-key share {share:.0%}", flush=True)


if __name__ == "__main__":
    main()
