#!/usr/bin/env python3
"""M2: the round-trip check on YuE2's decoder (brief, Milestones: "log-spectral distance and onset error against clean
audio, plus a listen"), to inform the user's choice of Act 3's branch (A: the restoration model mends YuE2's output;
B: the 970 reads the score).

Clean audio: the ten 30 s Slakh2100 test excerpts music-deslop's M0 diagnostic left in
~/Code/music-deslop-data/m0_out/audio/ (CC BY 4.0, 48 kHz stereo), beside their ACE-Step 1.5 VAE round-trips and MP3
encodes, so YuE2 is measured on the same audio, with the same metric code, as the decoder the restoration model was
trained for. Read only; nothing in ~/Code/music-deslop or its data is changed.

A VAE round trip (encode the clean audio, decode the posterior mean) is the decoder's best case: YuE2's songs are
decoded from latents its language model writes, not from an encoding of real audio.

Two steps, two environments:
  1. roundtrip (YuE's venv, GPU; inside scripts/logged.py):
       ~/Code/YuE/.venv/bin/python -I scripts/m2_roundtrip.py roundtrip --out analysis/m2/<stamp>
  2. metrics (music-deslop's venv, CPU; its postfilter/eval/metrics.py, imported read-only):
       ~/Code/music-deslop/.venv/bin/python -I scripts/m2_roundtrip.py metrics --out analysis/m2/<stamp>
Writes <out>/<track>_yue2.wav (gitignored), roundtrip.json, results.json, listen.flac and listen.txt.

  3. postfilter (the existing restoration model, music-deslop M6f, unmodified code on its current branch, run from its own
     venv; user: "Do A, and let's try the existing model"), inside scripts/logged.py:
       python3 scripts/m2_roundtrip.py postfilter --out analysis/m2/<stamp>
     runs it on YuE2's and ACE-Step's round trips (<track>_yue2_m6f.wav, <track>_acestep_m6f.wav) and on the raw take 4
     (take4_m6f.wav); then `metrics` again scores them too, and writes listen_m6f.flac.
"""
import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import soundfile as sf

REPO = Path(__file__).resolve().parent.parent
DESLOP = Path.home() / "Code/music-deslop"
M6F = Path.home() / "Code/music-deslop-data/release/m6f_10k.safetensors"
TAKE4 = REPO / "runs/new/song/20261125-144622-render/take-4_seed-1073551200.flac"
CLEAN = Path.home() / "Code/music-deslop-data/m0_out/audio"
VAE = Path.home() / ".cache/huggingface/hub/models--m-a-p--YuE2-Vae/snapshots/152733a19ad43aa67e367f9b5503ef8075bb5126"
SR = 48000
MAX_LAG = 2000


def lag_of(ref, est, max_lag=MAX_LAG):
    """Samples such that est[t + lag] ~ ref[t] (FFT cross-correlation of the mono sums), as music-deslop's roundtrip."""
    a, b = ref.mean(0), est.mean(0)
    n = max(len(a), len(b))
    nfft = 1 << (2 * n - 1).bit_length()
    xc = np.fft.irfft(np.fft.rfft(b, nfft) * np.conj(np.fft.rfft(a, nfft)), nfft)
    window = np.concatenate([xc[-max_lag:], xc[:max_lag + 1]])
    return int(np.argmax(window) - max_lag)


def aligned(ref, est):
    lag = lag_of(ref, est)
    if lag >= 0:
        est = est[:, lag:]
    else:
        ref = ref[:, -lag:]
    n = min(ref.shape[1], est.shape[1])
    return ref[:, :n], est[:, :n], lag


def tracks():
    return sorted(p.name.replace("_clean.wav", "") for p in CLEAN.glob("*_clean.wav"))


def roundtrip(out):
    import torch
    sys.path.insert(0, str(Path.home() / "Code/YuE/src"))
    from yue2.modeling_vae import YuE2VAE
    t0 = time.time()
    vae = YuE2VAE.from_pretrained(str(VAE), decoder_only=False, device="cuda")
    print(f"YuE2 VAE (m-a-p/YuE2-Vae @ 152733a1, encoder + decoder) loaded in {time.time() - t0:.1f} s", flush=True)
    rows = []
    for t in tracks():
        x, sr = sf.read(CLEAN / f"{t}_clean.wav", dtype="float32", always_2d=True)
        assert sr == SR and x.shape[1] == 2, (t, sr, x.shape)
        x = x.T
        n = (x.shape[1] // vae.config.downsampling_ratio) * vae.config.downsampling_ratio
        t1 = time.time()
        z = vae.encode(torch.from_numpy(x[None, :, :n]).cuda())
        y = vae.decode(z)[0].float().cpu().numpy()
        torch.cuda.synchronize()
        secs = time.time() - t1
        sf.write(out / f"{t}_yue2.wav", y.T, SR, subtype="FLOAT")
        rows.append({"track": t, "clean_samples": int(x.shape[1]), "encoded_samples": int(n), "latent_frames": int(z.shape[-1]),
                     "decoded_samples": int(y.shape[1]), "seconds": round(secs, 3),
                     "peak": round(float(np.abs(y).max()), 4)})
        print(f"{t}: {n / SR:.2f} s -> {z.shape[-1]} frames -> {y.shape[1] / SR:.2f} s in {secs:.2f} s", flush=True)
    (out / "roundtrip.json").write_text(json.dumps({"vae": "m-a-p/YuE2-Vae", "revision": VAE.name, "posterior": "mean",
                                                    "clean": str(CLEAN), "tracks": rows}, indent=1))


def postfilter(out):
    """The existing model, release chain defaults, --source other (YuE2 isn't a named source; all use strength 1.0 and
    the null latent embedding)."""
    import subprocess
    jobs = [(out / f"{t}_yue2.wav", out / f"{t}_yue2_m6f.wav") for t in tracks()]
    jobs += [(CLEAN / f"{t}_vae_mean.wav", out / f"{t}_acestep_m6f.wav") for t in tracks()]
    jobs += [(TAKE4, out / "take4_m6f.wav")]
    rows = []
    for src, dst in jobs:
        if dst.exists():
            continue
        t0 = time.time()
        subprocess.run([str(DESLOP / ".venv/bin/python"), "-m", "postfilter.infer", "--in", str(src), "--out", str(dst),
                        "--ckpt", str(M6F), "--source", "other"], cwd=DESLOP, check=True)
        rows.append({"in": str(src), "out": str(dst.relative_to(REPO)), "seconds": round(time.time() - t0, 2)})
        print(f"{dst.name}: {rows[-1]['seconds']} s", flush=True)
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=DESLOP, capture_output=True, text=True).stdout.strip()
    branch = subprocess.run(["git", "branch", "--show-current"], cwd=DESLOP, capture_output=True, text=True).stdout.strip()
    (out / "postfilter.json").write_text(json.dumps({"model": str(M6F), "music_deslop": f"{branch} @ {commit}",
                                                     "args": "--source other (release chain defaults)", "runs": rows}, indent=1))


def checkpoints(out, ckpts, take4=False):
    """Retrained checkpoints (user: "Yes, retrain"; music-deslop branch ryr-yue2, M8y): each <tag>=<path.pt> runs the
    release chain (--source other) on YuE2's ten round trips (<track>_yue2_<tag>.wav; with --take4, take 4 too), then
    all are scored against the clean audio beside YuE2's round trip and M6f's output -> results_checkpoints.json."""
    import subprocess
    sys.path.insert(0, str(DESLOP))
    from postfilter.eval.metrics import paired_metrics
    runs = []
    for spec in ckpts:
        tag, path = spec.split("=", 1)
        jobs = [(out / f"{t}_yue2.wav", out / f"{t}_yue2_{tag}.wav") for t in tracks()]
        if take4:
            jobs.append((TAKE4, out / f"take4_{tag}.wav"))
        for src, dst in jobs:
            if dst.exists():
                continue
            t0 = time.time()
            subprocess.run([str(DESLOP / ".venv/bin/python"), "-m", "postfilter.infer", "--in", str(src), "--out", str(dst),
                            "--ckpt", path, "--source", "other"], cwd=DESLOP, check=True)
            runs.append({"tag": tag, "ckpt": path, "out": str(dst.relative_to(REPO)), "seconds": round(time.time() - t0, 2)})
            print(f"{dst.name}: {runs[-1]['seconds']} s", flush=True)
    prev = json.loads((out / "results_checkpoints.json").read_text()) if (out / "results_checkpoints.json").exists() else {}
    # Every checkpoint scored so far stays in the summary (its outputs are on disk), then the new ones.
    tags = list(dict.fromkeys(["m6f"] + list(prev.get("ckpts", {})) + [s.split("=", 1)[0] for s in ckpts]))
    per = []
    for t in tracks():
        ref = sf.read(CLEAN / f"{t}_clean.wav", dtype="float32", always_2d=True)[0].T
        row = {"track": t}
        for c, f in [("yue2_vae", out / f"{t}_yue2.wav")] + [(f"yue2_vae_{g}", out / f"{t}_yue2_{g}.wav") for g in tags]:
            r, e, lag = aligned(ref, sf.read(f, dtype="float32", always_2d=True)[0].T)
            row[c] = {"lag_samples": lag, **{k: round(v, 4) for k, v in paired_metrics(r, e).items()}}
        per.append(row)
    keys = [k for k in per[0]["yue2_vae"] if k != "lag_samples"]
    summary = {c: {k: round(float(np.mean([r[c][k] for r in per])), 4) for k in keys} for c in per[0] if c != "track"}
    (out / "results_checkpoints.json").write_text(json.dumps({
        "metric_code": "~/Code/music-deslop postfilter/eval/metrics.py paired_metrics (read only)",
        "ckpts": {**prev.get("ckpts", {}), **{s.split("=", 1)[0]: s.split("=", 1)[1] for s in ckpts}},
        "runs": prev.get("runs", []) + runs, "summary": summary, "tracks": per}, indent=1))
    for c, s in summary.items():
        print(f"{c:22} lsd {s['lsd']:.4f}  mrstft {s['mrstft']:.4f}  onset {s['onset_err']:.4f}  hi {s['hi_energy_db']:+.3f} dB")


def metrics(out):
    sys.path.insert(0, str(Path.home() / "Code/music-deslop"))
    from postfilter.eval.metrics import paired_metrics
    import librosa
    conds = {"yue2_vae": lambda t: out / f"{t}_yue2.wav",
             "acestep_vae": lambda t: CLEAN / f"{t}_vae_mean.wav",
             "mp3_128k": lambda t: CLEAN / f"{t}_mp3_128k.wav",
             "mp3_64k": lambda t: CLEAN / f"{t}_mp3_64k.wav"}
    m6f = (out / "postfilter.json").exists()   # step 3 ran: score the existing restoration model's outputs too,
    if m6f:                                     # into results_m6f.json / listen_m6f.flac (the first files stay)
        conds["yue2_vae_m6f"] = lambda t: out / f"{t}_yue2_m6f.wav"
        conds["acestep_vae_m6f"] = lambda t: out / f"{t}_acestep_m6f.wav"
    order = ((("clean", "clean"), ("yue2_vae", "YuE2 round trip"), ("yue2_vae_m6f", "YuE2 round trip + existing model"))
             if m6f else (("clean", "clean"), ("yue2_vae", "YuE2 round trip"), ("acestep_vae", "ACE-Step round trip")))
    per, listen, cues = [], [], []
    gap = np.zeros((2, int(0.4 * SR)), dtype=np.float32)
    for t in tracks():
        ref, _ = sf.read(CLEAN / f"{t}_clean.wav", dtype="float32", always_2d=True)
        ref = ref.T
        row = {"track": t}
        cut = {}
        for c, path in conds.items():
            est, sr = sf.read(path(t), dtype="float32", always_2d=True)
            assert sr == SR, (t, c, sr)
            r, e, lag = aligned(ref, est.T)
            row[c] = {"lag_samples": lag, **{k: round(v, 4) for k, v in paired_metrics(r, e).items()}}
            cut[c] = (r, e)
        per.append(row)
        # Listening excerpt: the 4 s of the clean track with the most onset strength (most percussive), then the same
        # 4 s from YuE2's and ACE-Step's round trips.
        r = cut["yue2_vae"][0]
        env = librosa.onset.onset_strength(y=r.mean(0), sr=SR, hop_length=240)
        w = int(4 * SR / 240)
        best = int(np.argmax(np.convolve(env, np.ones(w), "valid"))) * 240
        for c, label in order:
            seg = (cut["yue2_vae"][0] if c == "clean" else cut[c][1])[:, best:best + 4 * SR]
            cues.append(f"{sum(x.shape[1] for x in listen) / SR:7.1f} s  {t}  {label}  (from {best / SR:.1f} s)")
            listen += [seg, gap]
        print(t, {c: (row[c]["lsd"], row[c]["onset_err"]) for c in conds}, flush=True)
    keys = [k for k in per[0]["yue2_vae"] if k != "lag_samples"]
    summary = {c: {k: round(float(np.mean([r[c][k] for r in per])), 4) for k in keys} for c in conds}
    sfx = "_m6f" if m6f else ""
    if m6f:   # the raw take 4 against the existing model's output: the same three 10 s passages of each, alternating
        raw, _ = sf.read(TAKE4, dtype="float32", always_2d=True)
        fix, _ = sf.read(out / "take4_m6f.wav", dtype="float32", always_2d=True)
        raw, fix, _ = aligned(raw.T, fix.T)
        for start in (30, 95, 150):   # Verse 1, the bridge's run-up, the final chorus (seconds into the take)
            for label, x in (("take 4 raw", raw), ("take 4 + existing model", fix)):
                cues.append(f"{sum(y.shape[1] for y in listen) / SR:7.1f} s  {label}  (from {start} s)")
                listen += [x[:, start * SR:(start + 10) * SR], gap]
    sf.write(out / f"listen{sfx}.flac", np.concatenate(listen, axis=1).T, SR, subtype="PCM_24")
    head = (f"listen{sfx}.flac: for each track, 4 s of clean, then " +
            ("YuE2's round trip, then that through the existing restoration model (M6f); then the raw take 4 and the "
             "model's output, 10 s each from three places" if m6f else "YuE2's round trip, then ACE-Step's") + " (0.4 s gaps)")
    (out / f"listen{sfx}.txt").write_text(head + "\n\n" + "\n".join(cues) + "\n")
    (out / f"results{sfx}.json").write_text(json.dumps({
        "metric_code": "~/Code/music-deslop postfilter/eval/metrics.py paired_metrics (read only)",
        "note": "Lower is better for lsd, lsd_lo, lsd_hi, mrstft, onset_err; hi_energy_db is the 8 kHz+ energy against "
                "the clean audio (0 = same). Means over the ten tracks.",
        "summary": summary, "tracks": per}, indent=1))
    print(json.dumps(summary, indent=1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["roundtrip", "metrics", "postfilter", "checkpoints"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--ckpt", action="append", default=[], help="checkpoints step: <tag>=<path.pt>, repeatable")
    ap.add_argument("--take4", action="store_true", help="checkpoints step: also restore take 4 with each")
    a = ap.parse_args()
    out = REPO / a.out
    out.mkdir(parents=True, exist_ok=True)
    if a.step == "checkpoints":
        checkpoints(out, a.ckpt, a.take4)
    else:
        {"roundtrip": roundtrip, "metrics": metrics, "postfilter": postfilter}[a.step](out)


if __name__ == "__main__":
    main()
