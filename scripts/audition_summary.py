#!/usr/bin/env python3
"""Facts about the audition sweeps (scripts/audition_sweeps.sh), measured from their audio: for every track, how many
seconds each chain left untouched, how loud its change is, and how it moved the treble. For the production log only;
the judging is the user's, by ear, in music-deslop's audition tool. CPU only.

    ~/Code/music-deslop/.venv/bin/python -I scripts/audition_summary.py [--ckpt m8y2_step0035000 ...]

--ckpt adds a checkpoint swept by scripts/audition_sweeps_ckpt.sh (its release chain and its no-fallback chain).

Writes analysis/audition/<YYYYmmdd-HHMMSS>/summary.json and prints a table.
"""
import json
import time
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

REPO = Path(__file__).resolve().parent.parent
SWEEPS = Path.home() / "Code/music-deslop-data/e2e_eval/sweeps"
SONG = ["ration-your-ram-take-4", "ration-your-ram-rough-mix"]
CHAIN = "_dp_cut1.5_sm0.333x5"
# (label, sweep for music-deslop's tracks, sweep for the song's two). M6f's no-fallback sweep of music-deslop's own
# tracks has no audio left (deleted there on 2026-10-19), so that cell stays empty.
ROWS = [
    ("M6f release", f"m6f_step0010000_t0_lp18{CHAIN}_fb", f"m6f_step0010000_t0_lp18_ryr{CHAIN}_fb"),
    ("M8y release", f"m8y_step0015000_t0_lp18{CHAIN}_fb", f"m8y_step0015000_t0_lp18{CHAIN}_fb"),
    ("M6f no fallback", None, f"m6f_step0010000_t0_lp18_ryr{CHAIN}"),
    ("M8y no fallback", f"m8y_step0015000_t0_lp18{CHAIN}", f"m8y_step0015000_t0_lp18{CHAIN}"),
]
SR = 48000
UNTOUCHED_DBFS = -100.0   # a 1 s window whose change is below this is the input passed through


def hi_db(x):
    """Energy above 8 kHz, dB."""
    f, _, z = signal.stft(x.mean(0), SR, nperseg=2048, noverlap=1536)
    return 10 * np.log10(np.mean(np.abs(z[f >= 8000]) ** 2) + 1e-20)


def measure(sweep, track):
    d = SWEEPS / sweep / track
    if not (d / "diff_s1.00.flac").exists():
        return None
    x = sf.read(d / "input.flac", dtype="float64", always_2d=True)[0].T
    r = sf.read(d / "diff_s1.00.flac", dtype="float64", always_2d=True)[0].T[:, : x.shape[1]]
    n = r.shape[1] // SR
    win = 10 * np.log10(np.mean(r[:, : n * SR].reshape(2, n, SR) ** 2, axis=(0, 2)) + 1e-30)
    return {"untouched_s": int((win < UNTOUCHED_DBFS).sum()), "seconds": n,
            "change_db": round(float(10 * np.log10(np.mean(r**2) / np.mean(x**2))), 2),
            "hi_8k_db": round(float(hi_db(x + r) - hi_db(x)), 3)}


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--ckpt", action="append", default=[], help="<run>_step<N> swept by audition_sweeps_ckpt.sh")
    args = ap.parse_args()
    for c in args.ckpt:
        run, step = c.split("_step")
        label = f"{run.upper()} {int(step) // 1000}k"
        ROWS.append((f"{label} release", f"{c}_t0_lp18{CHAIN}_fb", f"{c}_t0_lp18{CHAIN}_fb"))
        ROWS.append((f"{label} no fallback", f"{c}_t0_lp18{CHAIN}", f"{c}_t0_lp18{CHAIN}"))
    tracks = sorted({p.name for p in (SWEEPS / ROWS[1][1]).iterdir() if p.is_dir()})
    out = {"method": f"per 1 s window, change (output - input, diff_s1.00.flac) below {UNTOUCHED_DBFS:g} dBFS = "
                     "untouched; change_db = change energy against the input's; hi_8k_db = output's energy above 8 kHz "
                     "against the input's", "sweeps": SWEEPS.as_posix(), "rows": {}}
    for label, own, song in ROWS:
        out["rows"][label] = {t: measure(song if t in SONG else own, t) if (song if t in SONG else own) else None
                              for t in tracks}
    run = REPO / "analysis/audition" / time.strftime("%Y%m%d-%H%M%S")
    run.mkdir(parents=True)
    (run / "summary.json").write_text(json.dumps(out, indent=1))
    for label, *_ in ROWS:
        print(f"== {label}  (untouched s / s, change dB, >8 kHz dB)")
        for t in tracks:
            m = out["rows"][label][t]
            if m:
                print(f"   {t:34s} {m['untouched_s']:>4d}/{m['seconds']:<4d}s {m['change_db']:6.1f} {m['hi_8k_db']:+6.2f}")
        own = [m for t, m in out["rows"][label].items() if m and t not in SONG]
        if own:
            u, n = sum(m["untouched_s"] for m in own), sum(m["seconds"] for m in own)
            print(f"   music-deslop's {len(own)} tracks: {u}/{n} s untouched ({100 * u / n:.1f}%)")
    print(f"-> {run.relative_to(REPO)}/summary.json")


if __name__ == "__main__":
    main()
