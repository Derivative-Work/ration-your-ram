#!/usr/bin/env python3
"""Generate one section with YuE2 on the new box. Run with YuE2's own venv, from its checkout:

    cd ~/Code/YuE && .venv/bin/python ~/Projects/ration-your-ram/scripts/worker_yue2.py \
        --config ~/Projects/ration-your-ram/config/song.toml --section song_take --seeds 1,2 --out /path/to/run_folder

scripts/gen.py calls this; don't run it by hand, since gen.py does the logging. Two stages, as the brief has it
(score first, then audio; the user approves a score in between):
  --stage plan   (gen.py run new <section> --generator yue2): one score per seed, no audio. Each score's folder
                 score-<n>_seed-<seed>/ holds YuE2's saved plan (score.abc, plan.json, token ids) plus
                 score_inspect.json (YuE2's own parser: notes, chords, bars) and preview.flac, a plain-synth rendering
                 of the score (scripts/score_synth.py). result.json lists them under "scores".
  --stage audio  (gen.py render <request>): takes from one approved score (--score DIR), one per seed:
                 YuE2 is given the score (abc=, cot as the score was made) with the score's own style and lyrics,
                 so the composition is the approved one; take-<n>_seed-<seed>.flac plus YuE2's artifacts in
                 take-<n>_seed-<seed>/. result.json lists them under "takes", as scripts/worker.py does.
  --stage instrumental  (gen.py cover <section>): takes of an approved score played without a voice, by YuE2's own
                 instrumental recipe (its yue2-music skill, ~/Code/YuE/skills/yue2-music/instrumental at the pinned
                 checkout): the score's sung melody moved into its instrumental part (convert_score, vocal first where
                 they overlap, chords kept), lyrics only the score's section tags, and the recipe's style form
                 ("Instrumental, <the section's style>, no vocals, no singing, no choir, no spoken words."), checked by
                 the recipe's own validate_request. Same model and decoder revisions as the song, not the recipe's
                 pinned older ones. The converted score and the conversion's report are saved in the run folder.
                 User, Nov 27: "hm let's see what YuE2 can make of a piano cover" (production log 145).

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
    return section.get("style", gen["style"]).format(caption=caption_for(cfg, section), bpm=settings["bpm"],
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
    ap.add_argument("--stage", choices=["plan", "audio", "instrumental"], default="plan")
    ap.add_argument("--score", help="--stage audio/instrumental: the approved score's folder (score-<n>_seed-<seed>/)")
    args = ap.parse_args()
    if args.stage in ("audio", "instrumental") and not args.score:
        ap.error(f"--stage {args.stage} needs --score")

    os.makedirs(args.out, exist_ok=True)
    result = {"status": "started", "generator": "yue2", "stage": args.stage, "box": args.box, "section": args.section,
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
        if args.stage == "audio":
            # The approved score's own request (style, lyrics, cot) and its ABC: render that composition, even if
            # the config changed after the score was made. Its request.json is YuE2's; edits keep the parent's.
            sdir = Path(args.score)
            made = json.loads((sdir / "plan.json").read_text())["request"]
            request = {"style": made["style"], "lyrics": made["lyrics"], "cot": made["cot"],
                       "abc": (sdir / "score.abc").read_text(encoding="utf-8")}
            if made.get("cfg_scale") is not None:
                request["cfg_scale"] = made["cfg_scale"]
            request.update(overrides)
            style, lyrics = request["style"], request["lyrics"]
            result["src_score"] = str(sdir)
            result["src_score_request"] = made
        if args.stage == "instrumental":
            sys.path.insert(0, str(Path.cwd() / "skills/yue2-music/instrumental/scripts"))
            import instrumental as recipe                      # noqa: E402  (stdlib only until it generates)
            from instrumentalize import convert_score          # noqa: E402
            sdir = Path(args.score)
            made = json.loads((sdir / "plan.json").read_text())["request"]
            converted, check = convert_score((sdir / "score.abc").read_text(encoding="utf-8"), overlap="vocal",
                                             keep_chords=True)
            style = style_for(cfg, section).strip().rstrip(".,")
            if not re.match(r"^instrumental\b", style, re.I):
                style = "Instrumental, " + style
            for condition in ("no vocals", "no singing", "no choir", "no spoken words"):
                if condition not in style.lower():
                    style += ", " + condition
            style += "."
            score = recipe.parse_abc(converted)
            request = {"style": style, "lyrics": recipe.lyric_tags(converted), "abc": converted,
                       "cot": "full" if score.voices["Vocal"].chords else "melody"}
            recipe.validate_request({"id": "check", "seed": 1, **request})
            request.update(overrides)
            lyrics = request["lyrics"]
            (Path(args.out) / "instrumental_score.abc").write_text(converted, encoding="utf-8")
            (Path(args.out) / "conversion.json").write_text(json.dumps(check, indent=1, default=str))
            (Path(args.out) / "prompt.txt").write_text(recipe.prompt_text({**request}), encoding="utf-8")
            result["src_score"] = str(sdir)
            result["src_score_request"] = made
            result["recipe"] = {"skill": "skills/yue2-music/instrumental", "convert_score": {"overlap": "vocal", "keep_chords": True},
                                "affected_ins_notes": len(check.get("affected_ins_notes") or []),
                                "nominal_seconds": recipe.report(score).get("nominal_duration_seconds")}
        result.update(seeds=seeds, request={k: v for k, v in request.items() if k != "abc"},
                      source_lyrics=source_lyrics, param_overrides=overrides or None,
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
        print(f"stage    {args.stage}" + (f"   score {args.score}" if args.score else ""))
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
        if args.stage == "plan":
            with pipe:
                result["scores"] = make_scores(pipe, request, seeds, Path(args.out), save)
        if args.stage == "instrumental":
            result["abc_tokens"] = len(pipe.tokenizer.encode(request["abc"]))   # the recipe's budget is 4096
        if args.stage == "audio":
            ids = pipe.tokenizer.encode(request["abc"])
            src_ids = Path(args.score) / "abc_tokens.npy"
            if src_ids.exists():
                import numpy as np
                result["abc_ids_match_saved_plan"] = list(map(int, np.load(src_ids))) == list(map(int, ids))
        with (pipe if args.stage in ("audio", "instrumental") else _NoPipe()):
            for n, seed in (enumerate(seeds, 1) if args.stage in ("audio", "instrumental") else []):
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


class _NoPipe:
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def make_scores(pipe, request, seeds, out, save):
    """--stage plan: YuE2's score for each seed, saved with an inspection report and a plain-synth preview."""
    import subprocess as sp
    tools = Path(os.path.expanduser("~/Code/YuE/skills/yue2-music/scripts/abc_tools.py"))
    synth = Path(__file__).resolve().parent / "score_synth.py"
    scores = []
    for n, seed in enumerate(seeds, 1):
        stem = f"score-{n}_seed-{seed}"
        banner(f"score {n}/{len(seeds)}  seed {seed}")
        t = time.time()
        plan = pipe.plan(id=stem, seed=seed, **request)
        d = out / stem
        d.mkdir(exist_ok=False)
        plan.save(d)
        item = {"n": n, "seed": seed, "dir": stem, "plan_s": round(time.time() - t, 2),
                "truncated": bool(getattr(plan, "truncated", False)), "abc_tokens": len(plan.abc_ids or [])}
        if (d / "score.abc").exists():
            abc = (d / "score.abc").read_text(encoding="utf-8")
            item["score"] = score_fields(abc)
            ins = sp.run([sys.executable, "-I", str(tools), "inspect", str(d / "score.abc")], capture_output=True,
                         text=True)
            if ins.returncode == 0:
                (d / "score_inspect.json").write_text(ins.stdout)
                rep = json.loads(ins.stdout)
                item["nominal_seconds"] = round(rep.get("nominal_duration_seconds") or 0, 2)
                item["measures"] = rep["voices"]["Vocal"]["measures"]
            else:
                item["inspect_error"] = (ins.stderr or ins.stdout).strip()[-500:]
            syn = sp.run([sys.executable, "-I", str(synth), str(d / "score.abc"), str(d / "preview.flac")],
                         capture_output=True, text=True)
            if syn.returncode == 0:
                item["preview"] = f"{stem}/preview.flac"
                item["preview_info"] = json.loads(syn.stdout)
            else:
                item["preview_error"] = (syn.stderr or syn.stdout).strip()[-500:]
        scores.append(item)
        save()
        sc = item.get("score", {})
        print(f"score {n}: {item['abc_tokens']} tokens in {item['plan_s']} s; truncated {item['truncated']}; "
              f"K:{sc.get('key')} Q:{sc.get('tempo')} {sc.get('chord_count')} chords; "
              f"nominal {item.get('nominal_seconds')} s" + ("" if "preview" in item else "; no preview"), flush=True)
    return scores


if __name__ == "__main__":
    sys.exit(main())
