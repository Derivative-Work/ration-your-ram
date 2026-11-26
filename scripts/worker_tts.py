#!/usr/bin/env python3
"""Generate the announcer's voice-over lines with Qwen3-TTS on the new box. Run with its own venv, from its checkout:

    cd ~/Code/Qwen3-TTS && .venv/bin/python ~/Projects/ration-your-ram/scripts/worker_tts.py \
        --config ~/Projects/ration-your-ram/config/song.toml --section vo_intro --seeds 1,2,3,4 --out RUN_DIR

scripts/gen.py calls this (gen.py run new vo_intro|vo_tag --generator qwen3tts); it does the logging. The spoken parts
were taken out of the YuE2 song (user, 2026-11-25) so a voice model, or the user's own voice, can do them over YuE2's
intro fanfare and tag bed. Same contract as the other workers: result.json and take-<n>_seed-<seed>.wav.

Two modes, set by the section in config/song.toml:
  design  (vo_intro): Qwen3-TTS VoiceDesign speaks the line in a voice built from a written description. Take n uses
          description n of [generators.qwen3tts] voices (cycling), so a batch compares voices. No real person's voice.
  clone   (vo_tag):   Qwen3-TTS Base speaks the line in the voice of a reference clip, an earlier voice-over take,
          given with --ref-audio/--ref-text (one per take, in order), so the tag matches the intro's voice.
The text is the section's words with section tags dropped and placeholders filled (scripts/worker.py build_lyrics).
Each take's seed is set with torch.manual_seed before its call. Nothing is retried or worked around.
"""
import argparse
import json
import os
import platform
import socket
import subprocess
import sys
import time
import tomllib
import traceback
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from worker import banner, build_lyrics, now  # noqa: E402


def spoken_text(cfg, section):
    return " ".join(l.strip() for l in build_lyrics(cfg, section).splitlines()
                    if l.strip() and not l.strip().startswith("["))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--box", default="new", choices=["new"])
    ap.add_argument("--section", required=True)
    ap.add_argument("--seeds", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--ref-audio", action="append", default=[], help="clone mode: one reference clip per take")
    ap.add_argument("--ref-text", action="append", default=[], help="clone mode: the words of each reference clip")
    ap.add_argument("--ref-take", action="append", default=[], help="clone mode: each reference's take id (recorded)")
    ap.add_argument("--mode", choices=["design", "clone"], help="override the section's tts_mode (one of its tts_modes)")
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    result = {"status": "started", "generator": "qwen3tts", "box": args.box, "section": args.section,
              "started_at": now(), "pid": os.getpid()}
    res_path = os.path.join(args.out, "result.json")

    def save():
        with open(res_path, "w") as f:
            json.dump(result, f, indent=2, default=str)

    exit_code = 0
    try:
        with open(args.config, "rb") as f:
            cfg = tomllib.load(f)
        gen = cfg["generators"]["qwen3tts"]
        section = next(s for s in cfg["sections"] if s["id"] == args.section)
        mode = args.mode or section["tts_mode"]
        if mode not in section.get("tts_modes", [section["tts_mode"]]):
            raise ValueError(f"{args.section!r} does not allow tts mode {mode!r}")
        seeds = [int(s) for s in args.seeds.split(",")]
        text = spoken_text(cfg, section)
        voices = gen["voices"]
        plan = []
        for n, seed in enumerate(seeds, 1):
            item = {"n": n, "seed": seed, "text": text}
            if mode == "design":
                v = voices[(n - 1) % len(voices)]
                instruct = (v.get("timbre", v["instruct"]) + " " + section["delivery"]) if section.get("delivery") else v["instruct"]
                item.update(voice=v["id"], instruct=instruct)
            else:
                if len(args.ref_audio) < n:
                    raise ValueError("clone mode needs one --ref-audio per take")
                item.update(ref_audio=args.ref_audio[n - 1], ref_text=args.ref_text[n - 1],
                            ref_take=args.ref_take[n - 1] if len(args.ref_take) >= n else None)
            plan.append(item)
        model_key = "design" if mode == "design" else "clone"
        result.update(mode=mode, seeds=seeds, text=text, language=gen["language"], plan=plan,
                      model=gen[f"{model_key}_model"], model_revision=gen[f"{model_key}_revision"],
                      runtime={"dit_model": f"{gen[f'{model_key}_model'].split('/')[-1]} @ {gen[f'{model_key}_revision'][:7]}"},
                      beds=section.get("bed_seconds"))
        commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=Path.cwd(), capture_output=True, text=True).stdout.strip()
        result["versions"] = {"python": platform.python_version(), "hostname": socket.gethostname(),
                              "qwen_tts_code": str(Path.cwd()), "qwen_tts_commit": commit or None}
        banner(f"Qwen3-TTS  {mode}  section={args.section}  seeds={seeds}")
        print(f"model    {result['model']} @ {result['model_revision']}")
        print(f"text     {text}")
        for p in plan:
            print(f"take {p['n']}: " + (f"voice {p['voice']}: {p['instruct']}" if mode == "design" else f"voice of {p['ref_take'] or p['ref_audio']}"))
        save()
        if args.dry_run:
            result["status"] = "dry_run"
            save()
            return 0

        import numpy as np
        import soundfile as sf
        import torch
        from huggingface_hub import snapshot_download
        from qwen_tts import Qwen3TTSModel
        result["versions"].update(torch=torch.__version__, cuda=torch.version.cuda,
                                  gpu=torch.cuda.get_device_name(0) if torch.cuda.is_available() else None)
        t = time.time()
        path = snapshot_download(result["model"], revision=result["model_revision"], local_files_only=True)
        model = Qwen3TTSModel.from_pretrained(path, device_map="cuda:0", dtype=torch.bfloat16, attn_implementation="sdpa")
        result["load_s"] = round(time.time() - t, 2)
        save()

        result["generate_started_at"] = now()
        t_gen = time.time()
        takes = []
        for p in plan:
            banner(f"take {p['n']}/{len(plan)}  seed {p['seed']}")
            t = time.time()
            torch.manual_seed(p["seed"])
            if mode == "design":
                wavs, sr = model.generate_voice_design(text=p["text"], instruct=p["instruct"], language=gen["language"])
            else:
                wavs, sr = model.generate_voice_clone(text=p["text"], language=gen["language"],
                                                      ref_audio=p["ref_audio"], ref_text=p["ref_text"])
            wav = np.asarray(wavs[0], dtype=np.float32)
            name = f"take-{p['n']}_seed-{p['seed']}.wav"
            sf.write(Path(args.out) / name, wav, sr, subtype="PCM_24")
            take = {k: p[k] for k in ("n", "seed") } | {"file": name, "sample_rate": sr,
                    "audio_seconds": round(len(wav) / sr, 2), "e2e_s": round(time.time() - t, 2)}
            for k in ("voice", "ref_take"):
                if p.get(k):
                    take[k] = p[k]
            takes.append(take)
            result["takes"] = takes
            save()
            print(f"take {p['n']}: {take['audio_seconds']} s of speech in {take['e2e_s']} s", flush=True)
        result["generate_ended_at"] = now()
        result["generate_s"] = round(time.time() - t_gen, 2)
        result["max_memory_allocated_mib"] = round(torch.cuda.max_memory_allocated() / 2**20, 1)
        result["status"] = "ok"
        banner(f"done: {len(takes)} take(s) in {result['generate_s']} s")
    except Exception as e:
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
