#!/usr/bin/env python3
"""Generate one section with YuE2 on the new box. Run with YuE2's own venv, from its checkout:

    cd ~/Code/YuE && .venv/bin/python ~/Projects/ration-your-ram/scripts/worker_yue2.py \
        --config ~/Projects/ration-your-ram/config/song.toml --section song_take --seeds 1,2 --out /path/to/run_folder

scripts/gen.py calls this (gen.py run new <section> --generator yue2); don't run it by hand for real takes, since gen.py
does the logging. Same contract as scripts/worker.py: result.json (always, also on failure) and
take-<n>_seed-<seed>.flac in --out, plus YuE2's own artifacts for each take in take-<n>_seed-<seed>/ (score.abc,
plan.json, request.json, result.json, config.json, semantic tokens, latent.npy, audio.flac).

What YuE2 is asked for comes from config/song.toml, nothing chosen here:
- style: [generators.yue2] style, a template filled with the section's caption ([captions]) and the new box's
  bpm / keyscale ([settings] + [box_settings.new]). YuE2 has no bpm or key field; its docs put tempo in `style`.
- lyrics: the section's tag + lyrics (scripts/worker.py build_lyrics), with stage directions after " — " cut from
  section tags ("[Verse 2 — the old card]" -> "[Verse 2]"), since YuE2 reads tags as section names.
- cot: [generators.yue2] cot ("full": YuE2 writes a melody-and-chord score, then sings it). Model and decoder
  revisions are pinned there and loaded offline.
One pipeline call per seed, in order (YuE2 makes one candidate per call). YuE2 has no duration, reference-audio or
repaint input: a section's `duration` is not used, and that is recorded.

Nothing is retried, caught and worked around, or lowered. If YuE2 fails, the error is recorded in result.json and
the process exits non-zero.
"""
import argparse
import json
import os
import platform
import re
import socket
import subprocess
import sys
import time
import tomllib
import traceback
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from worker import banner, build_lyrics, caption_for, now  # noqa: E402  (stdlib-only part of the ACE-Step worker)

STAGE_DIRECTION = re.compile(r"^\[([^\]\n]*?)\s+—\s+[^\]\n]*\]\s*$")
REQUEST_PARAMS = {"cot": str, "cfg_scale": float}   # SongRequest fields a user-approved --param may set


def yue2_lyrics(text):
    """Section tags without the stage directions after ' — '; every other line exactly as written."""
    return "\n".join(STAGE_DIRECTION.sub(r"[\1]", line) for line in text.splitlines())


def style_for(cfg, section):
    gen = cfg["generators"]["yue2"]
    settings = dict(cfg["settings"]) | dict(cfg.get("box_settings", {}).get("new", {}))
    return gen["style"].format(caption=caption_for(cfg, section), bpm=settings["bpm"],
                               keyscale=settings["keyscale"], timesignature=settings["timesignature"])


def score_fields(abc):
    """Header fields and chord symbols of a YuE2 score, as written (no interpretation)."""
    head = {}
    for line in abc.splitlines():
        m = re.match(r"^([KQML]):\s*(.*)$", line)
        if m and m.group(1) not in head:
            head[m.group(1)] = m.group(2).strip()
    chords = re.findall(r'"([^"\n]+)"', "\n".join(l for l in abc.splitlines() if not l.startswith("V:")))
    seen = []
    for c in chords:
        if c not in seen:
            seen.append(c)
    keys = sorted(set(re.findall(r"\[K:([^\]]+)\]", abc)) | ({head["K"]} if "K" in head else set()))
    return {"key": head.get("K"), "keys": keys, "tempo": head.get("Q"), "meter": head.get("M"),
            "chord_count": len(chords), "chords": seen}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--box", default="new", choices=["new"])
    ap.add_argument("--section", required=True)
    ap.add_argument("--seeds", required=True, help="comma-separated; one take per seed")
    ap.add_argument("--out", required=True)
    ap.add_argument("--dry-run", action="store_true", help="resolve and print everything, load no models")
    ap.add_argument("--param", action="append", default=[], metavar="KEY=VALUE",
                    help="set one YuE2 request field (cot, cfg_scale); user-approved only, recorded in result.json")
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    result = {"status": "started", "generator": "yue2", "box": args.box, "section": args.section,
              "started_at": now(), "pid": os.getpid()}
    res_path = os.path.join(args.out, "result.json")

    def save():
        with open(res_path, "w") as f:
            json.dump(result, f, indent=2, default=str)

    exit_code = 0
    try:
        with open(args.config, "rb") as f:
            cfg = tomllib.load(f)
        section = next((s for s in cfg["sections"] if s["id"] == args.section), None)
        if section is None:
            raise ValueError(f"no section {args.section!r} in {args.config}")
        gen = cfg["generators"]["yue2"]
        seeds = [int(s) for s in args.seeds.split(",")]
        source_lyrics = build_lyrics(cfg, section)
        lyrics = yue2_lyrics(source_lyrics)
        style = style_for(cfg, section)
        request = {"style": style, "lyrics": lyrics, "cot": gen.get("cot", "full")}
        if gen.get("cfg_scale") is not None:
            request["cfg_scale"] = float(gen["cfg_scale"])
        overrides = {}
        for kv in args.param:
            k, _, v = kv.partition("=")
            if k not in REQUEST_PARAMS:
                raise ValueError(f"--param {k!r}: YuE2 requests take only {sorted(REQUEST_PARAMS)}")
            overrides[k] = REQUEST_PARAMS[k](v)
        request.update(overrides)
        result.update(seeds=seeds, request=request, source_lyrics=source_lyrics, param_overrides=overrides or None,
                      model=gen["model"], model_revision=gen["model_revision"], vae=gen["vae"],
                      vae_revision=gen["vae_revision"],
                      not_used={"duration": section.get("duration"),
                                "why": "YuE2 has no duration, reference-audio or repaint input"},
                      runtime={"dit_model": f"{gen['model'].split('/')[-1]} @ {gen['model_revision'][:7]}"})
        code = Path.cwd()
        commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=code, capture_output=True, text=True).stdout.strip()
        result["versions"] = {"python": platform.python_version(), "hostname": socket.gethostname(),
                              "yue_code": str(code), "yue_commit": commit or None}

        banner(f"YuE2  section={args.section}  seeds={seeds}")
        print(f"config   {args.config}")
        print(f"model    {gen['model']} @ {gen['model_revision']}")
        print(f"decoder  {gen['vae']} @ {gen['vae_revision']}")
        print(f"cot      {request['cot']}" + (f"   cfg_scale {request['cfg_scale']}" if "cfg_scale" in request else ""))
        if overrides:
            print(f"params   {overrides}")
        print(f"style    {style}")
        print("lyrics\n  " + lyrics.replace("\n", "\n  "), flush=True)
        if section.get("duration"):
            print(f"note     section duration {section['duration']} s is not used: YuE2 has no duration input")
        save()

        if args.dry_run:
            result["status"] = "dry_run"
            save()
            return 0

        import torch
        import yue2
        from yue2 import YuE2Pipeline
        result["versions"].update(torch=torch.__version__, cuda=torch.version.cuda,
                                  yue2=getattr(yue2, "__version__", None),
                                  gpu=torch.cuda.get_device_name(0) if torch.cuda.is_available() else None)
        save()

        banner("loading YuE2 (offline, pinned revisions)")
        t = time.time()
        pipe = YuE2Pipeline.from_pretrained(gen["model"], revision=gen["model_revision"], vae=gen["vae"],
                                            vae_revision=gen["vae_revision"], device="cuda", local_files_only=True)
        result["load_s"] = round(time.time() - t, 2)
        result["load_timing"] = getattr(pipe, "load_timing", None)
        save()

        result["generate_started_at"] = now()
        t_gen = time.time()
        takes = []
        with pipe:
            for n, seed in enumerate(seeds, 1):
                stem = f"take-{n}_seed-{seed}"
                banner(f"take {n}/{len(seeds)}  seed {seed}")
                t = time.time()
                song = pipe(id=stem, seed=seed, **request)
                art = Path(args.out) / stem
                art.mkdir(exist_ok=False)
                receipt = song.save_artifacts(art)
                os.link(art / "audio.flac", Path(args.out) / f"{stem}.flac")
                yres = json.loads((art / "result.json").read_text())
                take = {"n": n, "seed": seed, "file": f"{stem}.flac", "artifacts": stem,
                        "status": yres.get("status"), "truncated": yres.get("truncated"),
                        "audio_seconds": round(yres.get("audio_seconds") or 0, 2), "sample_rate": yres.get("sample_rate"),
                        "e2e_s": round(time.time() - t, 2)}
                if (art / "score.abc").exists():
                    take["score"] = score_fields((art / "score.abc").read_text())
                takes.append(take)
                result["takes"] = takes
                save()
                print(f"take {n}: {take['audio_seconds']} s audio in {take['e2e_s']} s; truncated {take['truncated']}; "
                      f"score {take.get('score', {}).get('key')} {take.get('score', {}).get('tempo')}", flush=True)
        result["generate_ended_at"] = now()
        result["generate_s"] = round(time.time() - t_gen, 2)
        import torch as _t
        if _t.cuda.is_available():
            result["max_memory_allocated_mib"] = round(_t.cuda.max_memory_allocated() / 2**20, 1)
            result["max_memory_reserved_mib"] = round(_t.cuda.max_memory_reserved() / 2**20, 1)
        result["status"] = "ok"
        banner(f"done: {len(takes)} take(s) in {result['generate_s']} s")
    except Exception as e:  # recorded, not worked around
        result["status"] = "error"
        result["error"] = f"{type(e).__name__}: {e}"
        result["traceback"] = traceback.format_exc()
        print(result["traceback"], file=sys.stderr, flush=True)
        exit_code = 1
    finally:
        result["ended_at"] = now()
        save()
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
