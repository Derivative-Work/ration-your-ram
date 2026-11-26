#!/usr/bin/env python3
"""A listening preview of the song with Verse 4A cut and a new tag voice-over, built from the user's rough-mix stems.
A preview only: the user cuts the real master in their own mix. Chooses nothing: one file per take of the tag run.
CPU only.

    ~/Code/music-deslop/.venv/bin/python -I scripts/preview_act3_cut.py runs/new/vo_tag/<run>

The rough mix is its three stems summed at one fixed gain (fitted here on untouched audio; production log 99). The
cut removes bars 109-141 (33 bars, scripts/act3_cut_check.py): output(t) = stem(t) before a stem's switch point,
stem(t + 33 bars) after it. Each stem switches where it is silent on both sides, so no fade is needed:
Instrumental and Spoken inside the band's half-bar stop before each chorus, Sung after "place" ends and before
Verse 4A's pickup "The" (so the pickup goes with the verse). The old tag voice-over is removed from the Spoken stem
and each new take is laid in unedited (24 -> 48 kHz), at 0 dB like the old one, its speech starting where the old
tag's did. The user had placed the old take's phrases by hand; that spacing is not reproduced.

Writes audio/preview/<YYYYmmdd-HHMMSS>-act3-cut/preview_take-<n>.flac (48 kHz, 24-bit) and preview.json.
"""
import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

REPO = Path(__file__).resolve().parent.parent
MIX = REPO / "audio/mix/rough_2026-11-25"
BAR = 60 / 102 * 2 * (203.36 / 205.88)   # as build_timeline.py
SHIFT = 33 * BAR                          # bars 109-141; the onsets either side line up at 0 ms (production log 99)
SWITCH = {"Instrumental": 125.30, "Spoken": 125.30, "Sung": 126.45}   # input seconds, before the cut
OLD_TAG = {"take": "new/vo_tag/20261125-212907/take-4_seed-1805541714.wav", "speech_onset_s": 185.129,
           "from_s": 184.0}   # where the user's Spoken stem has it (the take at +184.629 s, 0.00 dB)
SILENT_DBFS = -60.0


def dbfs(x):
    return float(10 * np.log10(np.mean(x**2) + 1e-30))


def speech_bounds(x, sr, thr=-50.0, hop=0.01):
    n = int(hop * sr)
    e = np.array([dbfs(x[k:k + n]) for k in range(0, len(x) - n, n)])
    on = np.where(e > thr)[0]
    return on[0] * hop, (on[-1] + 1) * hop


def main():
    run = REPO / sys.argv[1]
    takes = json.loads((run / "run.json").read_text())["takes"]
    sr = sf.info(MIX / "ration-your-ram.wav").samplerate
    st = {n: sf.read(MIX / f"stems/{n}.aif", dtype="float64", always_2d=True)[0] for n in SWITCH}
    L = max(len(x) for x in st.values())
    st = {n: np.pad(x, ((0, L - len(x)), (0, 0))) for n, x in st.items()}
    st["Spoken"] = np.repeat(st["Spoken"][:, :1], 2, axis=1)
    mix = sf.read(MIX / "ration-your-ram.wav", dtype="float64", always_2d=True)[0][:L]
    total = st["Instrumental"] + st["Sung"] + st["Spoken"]
    a, b = int(30 * sr), int(120 * sr)
    gain = float(np.dot(total[a:b].ravel(), mix[a:b].ravel()) / np.dot(total[a:b].ravel(), total[a:b].ravel()))
    resid = dbfs(mix[a:b] - gain * total[a:b]) - dbfs(mix[a:b])
    if resid > -60:
        raise SystemExit(f"the mix isn't its stems at one gain here (residual {resid:.1f} dB); not building")
    d = int(round(SHIFT * sr))
    checks = {}
    for n, t in SWITCH.items():
        i = int(t * sr)
        before, after = dbfs(st[n][i - int(0.02 * sr):i + int(0.02 * sr)]), dbfs(st[n][i + d - int(0.02 * sr):i + d + int(0.02 * sr)])
        checks[n] = {"switch_in_s": t, "resume_in_s": round(t + SHIFT, 3), "dbfs_at_switch": round(before, 1),
                     "dbfs_at_resume": round(after, 1)}
        if max(before, after) > SILENT_DBFS:
            raise SystemExit(f"{n} isn't silent at its switch point ({before:.1f} / {after:.1f} dBFS)")
    cut = {}
    for n, x in st.items():
        i = int(SWITCH[n] * sr)
        cut[n] = np.concatenate([x[:i], x[i + d:]])
    k = int(OLD_TAG["from_s"] * sr) - d   # the old tag voice-over out (the intro's stays)
    cut["Spoken"][k:] = 0.0
    onset_out = OLD_TAG["speech_onset_s"] - SHIFT
    out_dir = REPO / "audio/preview" / (time.strftime("%Y%m%d-%H%M%S") + "-act3-cut")
    out_dir.mkdir(parents=True)
    meta = {"method": __doc__.split("\n\n")[0] + " " + __doc__.split("\n\n")[2], "stems": MIX.relative_to(REPO).as_posix(),
            "stem_gain": round(gain, 6), "stem_gain_db": round(20 * np.log10(gain), 3), "fit_residual_db": round(resid, 1),
            "cut": {"bars": [109, 141], "shift_s": round(SHIFT, 4)}, "switch": checks,
            "tag_speech_onset_out_s": round(onset_out, 3), "bed_end_out_s": round(203.36 - SHIFT, 3), "previews": []}
    for t in takes:
        v, vsr = sf.read(run / t["file"], dtype="float64")
        v = v.mean(1) if v.ndim > 1 else v
        v = signal.resample_poly(v, sr, vsr)
        on, off = speech_bounds(v, sr)
        start = int(round((onset_out - on) * sr))
        n_out = max(len(cut["Instrumental"]), start + len(v) + int(0.5 * sr))
        y = {n: np.pad(x, ((0, n_out - len(x)), (0, 0))) for n, x in cut.items()}
        y["Spoken"][start:start + len(v)] += v[:, None]
        out = gain * (y["Instrumental"] + y["Sung"] + y["Spoken"])
        last = np.where(np.abs(out).max(1) > 10 ** (-90 / 20))[0][-1]
        out = out[: last + int(0.5 * sr)]
        f = out_dir / f"preview_take-{t['n']}.flac"
        sf.write(f, out, sr, subtype="PCM_24")
        meta["previews"].append({"file": f.name, "tag_take": f"{run.relative_to(REPO / 'runs').as_posix()}/{t['file']}",
                                 "speech_s": [round(onset_out, 2), round(onset_out - on + off, 2)],
                                 "speech_past_bed_end_s": round(max(0.0, onset_out - on + off - (203.36 - SHIFT)), 2),
                                 "seconds": round(len(out) / sr, 2), "peak_dbfs": round(20 * np.log10(np.abs(out).max()), 2),
                                 "sha256": hashlib.sha256(f.read_bytes()).hexdigest()})
    # the untouched part before the cut is the user's mix, sample for sample
    i = int(min(SWITCH.values()) * sr)
    first = sf.read(out_dir / meta["previews"][0]["file"], dtype="float64", always_2d=True)[0][:i]
    meta["before_cut_vs_mix_db"] = round(dbfs(first - mix[:i]) - dbfs(mix[:i]), 1)
    (out_dir / "preview.json").write_text(json.dumps(meta, indent=1))
    print(json.dumps(meta, indent=1))
    print(f"-> {out_dir.relative_to(REPO)}")


if __name__ == "__main__":
    main()
