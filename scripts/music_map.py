#!/usr/bin/env python3
"""The music map for the S01 probe band: what each part plays under the countdown, as events and envelopes.

User, Nov 27: "For the intro scene (at the countdown), use the techniques from Sandbox and All Systems Operational to
animate a "band" of probes with the posters behind them". As in All Systems Operational (its scripts/music_map.py) the
players are driven by their own stems, and as in Sandbox Rhapsody (sr_anim.events / envelope) the events are plain
lists of {t, end, vel, pitch} and the envelopes are per frame, 0-1. The stems are Demucs' six-stem split of the user's
Instrumental stem (production log 118); under the countdown only the drums, the bass and "other" (the brass) play.

    .venv/bin/python -I scripts/music_map.py [--mix mix_2026-11-27] [--to 4.8]
    .venv/bin/python -I scripts/music_map.py --from 105.2 --to 110.4 --name music_map_S28.json   # S28's window

Writes timing/<mix>/music_map.json (or --name). Event times are song times; envelopes start at --from. CPU only; no
random process.
  kick, snare, cymbal  drum-stem onsets in three bands (under 120 Hz; 2-5 kHz; over 7 kHz), with each hit's level
  bass, brass          notes from pYIN on the bass and "other" stems (MIDI pitch, start, end), at least 70 ms long
  env                  per-frame RMS envelopes of the drums, bass and brass, 0-1 over the window (-50 to 0 dB re the
                       window's peak), smoothed over 3 frames
  beats                the countdown's beat grid (timeline S03: beat_s from the fanfare), counted from 0; for a window
                       later in the song, the same spacing anchored on the window's first strong drum hit
"""
import argparse
import hashlib
import json
from pathlib import Path

import librosa
import numpy as np
import soundfile as sf

REPO = Path(__file__).resolve().parents[1]
SR = 22050
HOP = 256


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def load(p, t0, t1):
    x, sr = sf.read(str(p), always_2d=True)
    return librosa.resample(x.mean(1)[int(t0 * sr):int(t1 * sr)], orig_sr=sr, target_sr=SR)


def band_hits(S, freqs, lo, hi, delta, floor_db):
    """Onsets in one band of a spectrogram, each with its level (dB re the band's loudest frame in the window)."""
    b = S[(freqs >= lo) & (freqs < hi)]
    env = librosa.onset.onset_strength(S=librosa.amplitude_to_db(b, ref=np.max), sr=SR, hop_length=HOP)
    on = librosa.onset.onset_detect(onset_envelope=env, sr=SR, hop_length=HOP, units="frames", delta=delta)
    lvl = 20 * np.log10(b.sum(0) + 1e-9)
    lvl -= lvl.max()
    out = []
    for f in on:
        db = float(lvl[f:f + 4].max())
        if db >= floor_db:
            out.append({"t": round(f * HOP / SR, 3), "db": round(db, 1), "vel": int(round(127 * (1 + db / 60)))})
    return out


def notes(y, fmin, fmax, min_len=0.07):
    f0, voiced, _ = librosa.pyin(y, fmin=fmin, fmax=fmax, sr=SR, hop_length=512, frame_length=2048)
    t = librosa.times_like(f0, sr=SR, hop_length=512)
    rms = librosa.feature.rms(y=y, hop_length=512)[0]
    out, cur = [], None
    for i, (ti, fi, v) in enumerate(zip(t, f0, voiced)):
        n = int(round(librosa.hz_to_midi(fi))) if v and not np.isnan(fi) else None
        if cur is None or n != cur["pitch"]:
            if cur is not None and cur["pitch"] is not None:
                cur["end"] = round(float(ti), 3)
                out.append(cur)
            cur = {"t": round(float(ti), 3), "pitch": n, "i0": i}
    out = [n for n in out if n["end"] - n["t"] >= min_len]
    peak = rms.max()
    for n in out:
        lv = 20 * np.log10(rms[n.pop("i0"):int(n["end"] * SR / 512) + 1].max() / peak + 1e-9)
        n.update(name=librosa.midi_to_note(n["pitch"], unicode=False), db=round(float(lv), 1),
                 vel=int(round(127 * (1 + max(-60.0, lv) / 60))))
    return out


def envelope(y, fps, n):
    hop = SR / fps
    rms = np.array([np.sqrt(np.mean(y[int(i * hop):int((i + 1) * hop)] ** 2) + 1e-12) for i in range(n)])
    db = 20 * np.log10(rms / rms.max())
    e = np.clip((db + 50) / 50, 0, 1)
    e = np.convolve(np.pad(e, 1, mode="edge"), np.ones(3) / 3, mode="valid")
    return [round(float(v), 3) for v in e]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mix", default="mix_2026-11-27")
    ap.add_argument("--from", dest="t0", type=float, default=0.0, help="start of the window, s")
    ap.add_argument("--to", type=float, default=4.8, help="end of the window, s (S03 runs to 4.24 s)")
    ap.add_argument("--name", default="music_map.json")
    a = ap.parse_args()
    tl = json.loads((REPO / "video/src/data/timeline.json").read_text())
    fps = tl["fps"]
    s03 = next(s for s in tl["shots"] if s["id"] == "S03")
    stems = REPO / "audio/stems" / a.mix / "instrumental_htdemucs_6s"
    path = {k: stems / f"Instrumental_({k})_htdemucs_6s.flac" for k in ("Drums", "Bass", "Other")}
    y = {k: load(p, a.t0, a.to) for k, p in path.items()}

    S = np.abs(librosa.stft(y["Drums"], n_fft=2048, hop_length=HOP))
    freqs = librosa.fft_frequencies(sr=SR, n_fft=2048)
    n = int(round((a.to - a.t0) * fps))
    beat = s03["countdown"]["beat_s"]
    out = {
        "_doc": "scripts/music_map.py: the S01 probe band's events and envelopes (see the script's docstring).",
        "mix": a.mix, "fps": fps, "window_s": [a.t0, a.to],
        "stems": {k: {"file": str(p.relative_to(REPO)), "sha256": sha(p)} for k, p in path.items()},
        "kick": band_hits(S, freqs, 30, 120, 0.3, -12),
        "snare": band_hits(S, freqs, 2000, 5000, 0.3, -24),
        "cymbal": band_hits(S, freqs, 7000, 11000, 0.3, -15),
        "bass": notes(y["Bass"], 35, 300),
        "brass": notes(y["Other"], 150, 1400),
        "env": {k.lower() if k != "Other" else "brass": envelope(y[k], fps, n) for k in y},
        "beats": {"beat_s": beat, "t": [round(i * beat, 3) for i in range(int(a.to / beat) + 1)],
                  "source": "timeline S03 countdown.beat_s"},
    }
    if a.t0 > 0:
        def shift(evs):
            for e in evs:
                e["t"] = round(e["t"] + a.t0, 3)
                if "end" in e:
                    e["end"] = round(e["end"] + a.t0, 3)
            return evs
        for k in ("kick", "snare", "cymbal", "bass", "brass"):
            out[k] = shift(out[k])
        strong = sorted(e["t"] for e in out["kick"] + out["snare"] if e["db"] >= -6)
        anchor = strong[0] if strong else a.t0
        k0 = int(np.ceil((a.t0 - anchor) / beat))
        out["beats"] = {"beat_s": beat, "anchor": anchor,
                        "t": [round(anchor + k * beat, 3) for k in range(k0, int((a.to - anchor) / beat) + 1)],
                        "source": "timeline S03 countdown.beat_s, anchored on the window's first strong drum hit"}
    dst = REPO / "timing" / a.mix / a.name
    dst.parent.mkdir(exist_ok=True)
    dst.write_text(json.dumps(out, indent=1))
    for k in ("kick", "snare", "cymbal", "bass", "brass"):
        print(f"{k:7s}", " ".join(f"{e['t']:.2f}" + (f":{e['name']}" if "name" in e else "") + f"({e['db']:.0f})"
                                   for e in out[k]))
    print("wrote", dst.relative_to(REPO))


if __name__ == "__main__":
    main()
