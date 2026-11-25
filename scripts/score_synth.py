#!/usr/bin/env python3
"""Plain-synth preview of a YuE2 score: what the written score sounds like, with no model involved.

    cd ~/Code/YuE && .venv/bin/python ~/Projects/ration-your-ram/scripts/score_synth.py SCORE.abc OUT.flac

The brief's score stage plays each score "on a plain synth" so a score can be judged before any audio is rendered
from it (and Act 3 branch B has the 970 play the approved score the same way). The score is read with YuE2's own
parser (skills/yue2-music/scripts/abc_tools.py in the YuE checkout), so pitches follow YuE2's dialect, including
its accidental rule (an accidental carries to the same letter in every octave for the rest of the bar).

Sound, all additive synthesis at 48 kHz: the Vocal line as a sine with two soft harmonics; the Ins line as a softer
triangle-like tone; each chord symbol as a quiet sustained triad/seventh pad around middle C plus its root (or slash
bass) an octave or two down. Peak-normalized to -1 dBFS. Prints a JSON summary. CPU only; needs numpy and soundfile.
"""
import argparse
import importlib.util
import json
import os
import re
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np
import soundfile as sf

SR = 48000
ABC_TOOLS = Path(os.path.expanduser("~/Code/YuE/skills/yue2-music/scripts/abc_tools.py"))
NATURAL = dict(zip("CDEFGAB", (0, 2, 4, 5, 7, 9, 11)))
ACC = {"": 0, "#": 1, "##": 2, "b": -1, "bb": -2}
QUALITY = {"": (0, 4, 7), "m": (0, 3, 7), "dim": (0, 3, 6), "aug": (0, 4, 8), "7": (0, 4, 7, 10),
           "maj7": (0, 4, 7, 11), "m7": (0, 3, 7, 10), "dim7": (0, 3, 6, 9), "m7b5": (0, 3, 6, 10),
           "sus4": (0, 5, 7), "sus2": (0, 2, 7), "6": (0, 4, 7, 9), "m6": (0, 3, 7, 9), "7sus4": (0, 5, 7, 10),
           "m(maj7)": (0, 3, 7, 11)}
CHORD = re.compile(r"^([A-G])(bb|##|b|#)?(.*?)(?:/([A-G])(bb|##|b|#)?)?$")


def load_abc_tools(path=ABC_TOOLS):
    spec = importlib.util.spec_from_file_location("yue2_abc_tools", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def chord_pitches(symbol):
    """(pad MIDI pitches, bass MIDI pitch) for one YuE2 chord symbol; ValueError if unsupported."""
    m = CHORD.match(symbol)
    if not m or m.group(3) not in QUALITY:
        raise ValueError(f"unsupported chord symbol {symbol!r}")
    root = (NATURAL[m.group(1)] + ACC[m.group(2) or ""]) % 12
    pad = []
    for iv in QUALITY[m.group(3)]:
        p = 55 + ((root + iv - 55) % 12)   # voiced between G3 and F#4
        pad.append(p)
    bass_pc = (NATURAL[m.group(4)] + ACC[m.group(5) or ""]) % 12 if m.group(4) else root
    bass = 36 + ((bass_pc - 36) % 12)       # C2 to B2
    return sorted(pad), bass


def hz(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


def tone(midi, seconds, kind, amp, attack=0.01, release=0.08):
    n = max(1, int(round(seconds * SR)))
    t = np.arange(n) / SR
    f = hz(midi)
    if kind == "vocal":
        w = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t) + 0.12 * np.sin(6 * np.pi * f * t)
    elif kind == "ins":
        w = sum(((-1) ** k) * np.sin(2 * np.pi * f * (2 * k + 1) * t) / (2 * k + 1) ** 2 for k in range(4))
    else:  # pad / bass: plain sine
        w = np.sin(2 * np.pi * f * t)
    env = np.ones(n)
    a, r = min(n, int(attack * SR)), min(n, int(release * SR))
    if a:
        env[:a] = np.linspace(0, 1, a)
    if r:
        env[-r:] *= np.linspace(1, 0, r)
    return amp * w * env


def render(score, tail_s=1.0):
    spq = 60.0 / score.bpm
    end_q = max(v.time for v in score.voices.values())
    out = np.zeros(int((float(end_q) * spq + tail_s) * SR) + 1)

    def add(start_q, sig):
        i = int(round(float(start_q) * spq * SR))
        j = min(len(out), i + len(sig))
        out[i:j] += sig[: j - i]

    for name, kind, amp in (("Vocal", "vocal", 0.22), ("Ins", "ins", 0.12)):
        for onset, pitch, dur in score.voices[name].notes:
            add(onset, tone(pitch, float(dur) * spq, kind, amp))
    chords = sorted(score.voices["Vocal"].chords, key=lambda c: c[0])
    for i, (onset, sym) in enumerate(chords):
        nxt = chords[i + 1][0] if i + 1 < len(chords) else end_q
        dur = float(nxt - onset) * spq
        if dur <= 0:
            continue
        pad, bass = chord_pitches(sym)
        for p in pad:
            add(onset, tone(p, dur, "pad", 0.045, attack=0.05, release=0.15))
        add(onset, tone(bass, dur, "pad", 0.10, attack=0.02, release=0.1))
    peak = float(np.abs(out).max()) or 1.0
    return (out / peak * 10 ** (-1 / 20)).astype(np.float32)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("score")
    ap.add_argument("out")
    args = ap.parse_args()
    if Path(args.out).exists():
        raise SystemExit(f"{args.out} exists; previews are never overwritten")
    tools = load_abc_tools()
    score = tools.parse_abc(Path(args.score).read_text(encoding="utf-8"))
    audio = render(score)
    sf.write(args.out, audio, SR, subtype="PCM_16")
    print(json.dumps({"preview": args.out, "seconds": round(len(audio) / SR, 2), "bpm": score.bpm,
                      "vocal_notes": len(score.voices["Vocal"].notes), "ins_notes": len(score.voices["Ins"].notes),
                      "chords": len(score.voices["Vocal"].chords)}))


if __name__ == "__main__":
    main()
