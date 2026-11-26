#!/usr/bin/env python3
"""V shots: LTX-2.3 image-to-video clips from the user's picked keyframes (Effective Immediately's scripts/clips.py,
read, not changed; production log 72).

Graph: ComfyUI's video_ltx2_3_i2v template in API form (comfy/api/, copied from Effective Immediately; Comfy Org's
comfyui-workflow-templates, MIT). Sets the keyframe (node 269), prompt (320:319, enhancer 320:328 off), negative prompt
(320:313), size (320:312, 320:299), fps (320:300), seconds (320:301) and both noise seeds (320:276, 320:277 = seed + 1).
The template's audio branch runs but its audio is discarded. Outputs assets/gen/clips/<shot>/<shot>_s<seed>.mp4, one row
per take in shots/prompts.md. Existing takes are skipped, so the same command resumes a stopped batch. A clip whose
keyframe the user hasn't picked (config/picks.json) is skipped. The user picks the clip; nothing here picks.
Usage (inside scripts/comfy_batch.sh, itself inside scripts/logged.py):
    .venv/bin/python -I scripts/clips.py [S06 S07 ...] [--seeds 1201,1202]
"""
import argparse
import copy
import datetime
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
import comfy_client as cc  # noqa: E402

CFG = json.loads((REPO / "config/clips.json").read_text())
PICKS = json.loads((REPO / "config/picks.json").read_text()).get("stills", {})
BASE = json.loads((REPO / "comfy/api/video_ltx2_3_i2v.api.json").read_text())
OUT, PROMPTS, LOG = REPO / "assets/gen/clips", REPO / "shots/prompts", REPO / "shots/prompts.md"


def prompt_for(spec):
    return spec["motion"] + ". " + CFG["style_template"].format(camera=spec["camera"], text=spec["text"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("clips", nargs="*")
    ap.add_argument("--seeds")
    a = ap.parse_args()
    clips = a.clips or list(CFG["clips"])
    seeds = [int(s) for s in a.seeds.split(",")] if a.seeds else CFG["seeds"]
    if "## Clips: LTX-2.3" not in LOG.read_text():
        with open(LOG, "a") as f:
            f.write("\n## Clips: LTX-2.3\n\nComfyUI template `video_ltx2_3_i2v` (`ltx-2.3-22b-dev-fp8` + distilled LoRA, "
                    "Gemma 3 12B fp4 encoder, x2 spatial upscaler), prompt enhancer off, negatives from "
                    "`config/clips.json`. Prompts verbatim in `shots/prompts/<shot>_clip.txt`.\n\n"
                    "| Shot | Keyframe | Seed | Output | Seconds | When |\n| --- | --- | --- | --- | --- | --- |\n")
    for clip in clips:
        spec = CFG["clips"][clip]
        kf = spec["keyframe"]
        if kf not in PICKS:
            print(f"{clip}: keyframe {kf} not picked yet, skipping", flush=True)
            continue
        src = REPO / f"assets/gen/stills/{kf}/{PICKS[kf]}.png"
        name = cc.upload_image(src)
        prompt = prompt_for(spec)
        text = prompt + "\nNegative: " + CFG["negative"] + "\n"
        pf = PROMPTS / f"{clip}_clip.txt"
        if pf.exists() and pf.read_text() != text:   # a changed prompt: keep the old one (CLAUDE.md: superseded -> archive/)
            old = REPO / "archive/prompts" / f"{clip}_clip_{datetime.datetime.now():%Y%m%d-%H%M%S}.txt"
            old.parent.mkdir(parents=True, exist_ok=True)
            pf.rename(old)
            print(f"{clip}: previous prompt kept in {old.relative_to(REPO)}", flush=True)
        pf.write_text(text)
        for seed in seeds:
            dest = OUT / clip / f"{clip}_s{seed}.mp4"
            if dest.exists():
                continue
            g = copy.deepcopy(BASE)
            g["269"]["inputs"]["image"] = name
            g["320:319"]["inputs"]["value"] = prompt
            g["320:328"]["inputs"]["value"] = False
            g["320:313"]["inputs"]["text"] = CFG["negative"]
            g["320:312"]["inputs"]["value"], g["320:299"]["inputs"]["value"] = CFG["size"]
            g["320:300"]["inputs"]["value"] = CFG["fps"]
            g["320:301"]["inputs"]["value"] = spec["seconds"]
            g["320:276"]["inputs"]["noise_seed"] = seed
            g["320:277"]["inputs"]["noise_seed"] = seed + 1
            g["75"]["inputs"]["filename_prefix"] = f"ryr/{dest.stem}"
            outputs, secs = cc.run(g)
            vid = next(v for k, vs in outputs["75"].items() if k in ("images", "videos", "gifs") for v in vs)
            cc.download(vid, dest)
            when = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
            with open(LOG, "a") as f:
                f.write(f"| {clip} | `{src.relative_to(REPO)}` | {seed} | `{dest.relative_to(REPO)}` | {secs:.1f} | {when} |\n")
            print(f"{clip} seed {seed}: {dest.relative_to(REPO)} ({secs:.1f} s)", flush=True)


if __name__ == "__main__":
    main()
