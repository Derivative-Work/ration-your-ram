#!/usr/bin/env python3
"""Package the accepted audio for mixing on another machine (user, 2026-11-25).

    python3 scripts/package_mix.py --stems audio/stems/song/<render>_take-<n>/<model>/ --out deliverables/<name>

Reads the chosen takes from takes.json (song, vo_intro, vo_tag; it never chooses anything), plus the stems the user
accepted. Writes, never overwriting:
  mix/        everything as 48 kHz 24-bit WAV, sample-aligned from 0 s: the full song (reference), its vocal and
              instrumental stems, and the two voice-overs (resampled from Qwen3-TTS's 24 kHz with soxr)
  originals/  the voice-overs exactly as generated (24 kHz); the song and stems' originals are FLAC on the box
              (their sha256 is in manifest.json)
  score/      the approved YuE2 score the song was rendered from (score.abc) and YuE2's inspection of it
  licenses/   the license texts that apply (YuE2's two copies, Qwen3-TTS, audio-separator)
  README.md, manifest.json (sources, run ids, seeds, models, sha256 of every file)
README.md is written by hand afterwards and the folder zipped next to it. Only ffmpeg is used on audio (format conversion, and resampling for the voice-overs).
"""
import argparse
import hashlib
import json
import shutil
import subprocess
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
RUNS = REPO / "runs"


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def probe(p):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=sample_rate,channels:format=duration",
                          "-of", "json", str(p)], capture_output=True, text=True, check=True).stdout
    j = json.loads(out)
    s = j["streams"][0]
    return {"sample_rate": int(s["sample_rate"]), "channels": int(s["channels"]),
            "seconds": round(float(j["format"]["duration"]), 3)}


def to_wav(src, dst, resample=False):
    args = ["ffmpeg", "-nostdin", "-v", "error", "-n", "-i", str(src)]
    if resample:
        args += ["-af", "aresample=resampler=soxr:precision=28", "-ar", "48000"]
    args += ["-c:a", "pcm_s24le", str(dst)]
    subprocess.run(args, check=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stems", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    out = REPO / args.out
    if out.exists():
        raise SystemExit(f"{out} exists; packages are never overwritten")
    takes = json.loads((REPO / "takes.json").read_text())["sections"]
    chosen = {s: takes.get(s, {}).get("chosen") for s in ("song", "vo_intro", "vo_tag")}
    missing = [s for s, c in chosen.items() if not c]
    if missing:
        raise SystemExit(f"no chosen take for {missing} in takes.json")
    song_run = json.loads((RUNS / chosen["song"]).parent.joinpath("run.json").read_text())
    stems_dir = REPO / args.stems
    if stems_dir.parent.name != f"{song_run['run_id'].split('/')[-1]}_take-{Path(chosen['song']).name.split('_')[0].split('-')[1]}":
        raise SystemExit(f"{stems_dir} is not the stems of the chosen song take {chosen['song']}")
    vocals = next(stems_dir.glob("*(vocals)*"))
    other = next(stems_dir.glob("*(other)*"))

    for d in ("mix", "originals", "score", "licenses"):
        (out / d).mkdir(parents=True)
    items = []

    def add(kind, src, dst, resample=False, copy=False, **meta):
        dst = out / dst
        if copy:
            shutil.copy2(src, dst)
        else:
            to_wav(src, dst, resample)
        rec = {"file": str(dst.relative_to(out)), "kind": kind, "source": str(Path(src).resolve().relative_to(REPO)),
               "source_sha256": sha(src), "sha256": sha(dst)} | meta
        if dst.suffix in (".wav", ".flac"):
            rec["audio"] = probe(dst)
            rec["source_audio"] = probe(src)
        items.append(rec)

    add("song, full mix (reference)", RUNS / chosen["song"], "mix/01_song_full-mix.wav", take=chosen["song"])
    add("song, vocal stem", vocals, "mix/02_song_vocals.wav", separation="vocals_mel_band_roformer.ckpt via audio-separator 0.48.0")
    add("song, instrumental stem", other, "mix/03_song_instrumental.wav", separation="vocals_mel_band_roformer.ckpt via audio-separator 0.48.0")
    add("intro voice-over (resampled 24 -> 48 kHz)", RUNS / chosen["vo_intro"], "mix/04_vo_intro.wav", resample=True, take=chosen["vo_intro"])
    add("tag voice-over (resampled 24 -> 48 kHz)", RUNS / chosen["vo_tag"], "mix/05_vo_tag.wav", resample=True, take=chosen["vo_tag"])
    add("intro voice-over as generated", RUNS / chosen["vo_intro"], "originals/vo_intro_as-generated.wav", copy=True, take=chosen["vo_intro"])
    add("tag voice-over as generated", RUNS / chosen["vo_tag"], "originals/vo_tag_as-generated.wav", copy=True, take=chosen["vo_tag"])
    score = RUNS / song_run["src_score"]
    add("approved YuE2 score (ABC)", score / "score.abc", "score/score.abc", copy=True, score=song_run["src_score"])
    add("YuE2's inspection of the score (notes, chords, bars)", score / "score_inspect.json", "score/score_inspect.json", copy=True)
    lic = [(RUNS / "licenses/YuE2-weights-LICENSE_hf-YuE2-3B-8f24312f.txt", "licenses/YuE2-weights-LICENSE.txt"),
           (RUNS / "licenses/YuE2-MODEL_LICENSE_github-1116bea.txt", "licenses/YuE2-MODEL_LICENSE_with-creator-permission.txt"),
           (RUNS / "licenses/README.md", "licenses/YuE2-licenses-README.md"),
           (Path.home() / "Code/Qwen3-TTS/LICENSE", "licenses/Qwen3-TTS-LICENSE_Apache-2.0.txt")]
    sep = next((Path.home() / "Code/audio-separator/.venv/lib").glob("python*/site-packages/audio_separator-*.dist-info/licenses/LICENSE"), None) \
        or next((Path.home() / "Code/audio-separator/.venv/lib").glob("python*/site-packages/audio_separator-*.dist-info/LICENSE*"), None)
    if sep:
        lic.append((sep, "licenses/audio-separator-LICENSE_MIT.txt"))
    for src, dst in lic:
        shutil.copy2(src, out / dst)
        items.append({"file": dst, "kind": "license", "sha256": sha(out / dst)})

    vo_runs = {k: json.loads((RUNS / chosen[k]).parent.joinpath("run.json").read_text()) for k in ("vo_intro", "vo_tag")}
    manifest = {"made_by": "scripts/package_mix.py", "chosen": chosen, "song_run": song_run["run_id"],
                "song_seed": int(Path(chosen["song"]).stem.split("seed-")[1]), "score": song_run["src_score"],
                "vo_runs": {k: v["run_id"] for k, v in vo_runs.items()}, "files": items}
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2))
    print(json.dumps({"out": str(out.relative_to(REPO)), "files": [(i["file"], i.get("audio")) for i in items]}, indent=1))


if __name__ == "__main__":
    main()
