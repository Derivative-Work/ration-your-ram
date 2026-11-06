#!/usr/bin/env python3
"""Generate one section with ACE-Step on this machine. Run with ACE-Step's own venv, from its checkout:

    cd ~/Code/ACE-Step-1.5 && .venv/bin/python ~/Projects/ration-your-ram/scripts/worker.py \
        --config ~/Projects/ration-your-ram/config/song.toml --box new --section verse1 \
        --seeds 1,2,3,4 --out /path/to/run_folder

scripts/gen.py calls this on both boxes. Don't run it by hand for real takes: gen.py also does the logging.

Runtime settings (offload, quantization, LM, backend) are not chosen here. They are resolved the way ACE-Step's
own launcher (acestep/acestep_v15_pipeline.py) resolves them for the detected GPU, so each box runs what a
normal user of that card gets out of the box. They're printed and saved in result.json. The exceptions are
user-approved and recorded: [box_runtime.<box>] and --runtime-override replace resolved settings, and
[box_env.<box>] sets environment variables before ACE-Step is imported.

Nothing is retried, caught and worked around, or lowered. If ACE-Step fails, the real error is printed,
recorded in result.json, and the process exits non-zero.

Writes into --out: result.json (always, also on failure), take-<n>_seed-<seed>.<fmt>, raw/ (ACE-Step's own output names).
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import platform
import re
import shutil
import socket
import subprocess
import sys
import time
import tomllib
import traceback

PLACEHOLDER = re.compile(r"\[([A-Z]+)\]")


def now():
    return dt.datetime.now().astimezone().isoformat(timespec="milliseconds")


def banner(msg):
    print(f"\n=== {now()}  {msg}", flush=True)


def caption_for(cfg, section):
    """The section's style prompt: a named one from [captions] (caption = "sung"), else the top-level caption."""
    name = section.get("caption")
    return cfg["captions"][name] if name else cfg["caption"]


def build_lyrics(cfg, section):
    """Tag + lyrics with placeholders filled from [placeholders]. Raises if any placeholder is unfilled.

    A section with `combines` (e.g. verse1_chorus) is its parts' tag + lyrics in order, separated by a blank line.
    """
    if section.get("combines"):
        parts = [next(s for s in cfg["sections"] if s["id"] == p) for p in section["combines"]]
        return "\n\n".join(build_lyrics(cfg, p) for p in parts)
    text = section["lyrics"].strip()
    fills = cfg.get("placeholders", {})
    counters = {}

    def sub(m):
        name = m.group(1)
        entry = fills.get(name)
        if isinstance(entry, list):
            i = counters.get(name, 0)
            counters[name] = i + 1
            entry = entry[i] if i < len(entry) else None
        if not entry or not str(entry.get("value", "")).strip():
            raise ValueError(f"placeholder [{name}] in section {section['id']!r} has no value in [placeholders]")
        return str(entry["value"])

    text = PLACEHOLDER.sub(sub, text)
    return f"{section['tag']}\n{text}"


def resolve_runtime(box_model, lm_model):
    """Mirror acestep_v15_pipeline.main()'s defaults for this GPU (no CLI overrides)."""
    import torch
    from acestep.gpu_config import (VRAM_AUTO_OFFLOAD_THRESHOLD_GB, get_gpu_config, is_mps_platform,
                                    set_global_gpu_config)

    gpu = get_gpu_config()
    set_global_gpu_config(gpu)
    mem = gpu.gpu_memory_gb
    is_mac = is_mps_platform()
    offload = (not is_mac) and 0 < mem < VRAM_AUTO_OFFLOAD_THRESHOLD_GB
    offload_dit = gpu.offload_dit_to_cpu_default if not is_mac else False
    quant = None
    if gpu.quantization_default and not is_mac:
        quant = "int8_weight_only"
        if torch.cuda.is_available() and torch.cuda.get_device_capability(0)[0] < 7:
            quant = "w8a8_dynamic"
    init_llm = bool(gpu.init_lm_default)
    if init_llm and "4B" in lm_model and 0 < mem <= 24:
        offload = True
    compile_model = os.environ.get("ACESTEP_COMPILE_MODEL", "").strip().lower() in {"1", "true", "yes", "y", "on"}
    return {
        "gpu_tier": gpu.tier,
        "gpu_memory_gb": round(mem, 2),
        "dit_model": box_model,
        "init_llm": init_llm,
        "lm_model": lm_model if init_llm else None,
        "lm_backend": gpu.recommended_backend if init_llm else None,
        "offload_to_cpu": offload,
        "offload_dit_to_cpu": offload_dit,
        "quantization": quant,
        "compile_model": compile_model,
        "max_batch": gpu.max_batch_size_with_lm if init_llm else gpu.max_batch_size_without_lm,
        "max_duration_s": gpu.max_duration_with_lm if init_llm else gpu.max_duration_without_lm,
    }


def versions():
    import torch
    out = {"python": platform.python_version(), "torch": torch.__version__, "cuda": torch.version.cuda,
           "hostname": socket.gethostname()}
    if torch.cuda.is_available():
        out["gpu"] = torch.cuda.get_device_name(0)
        out["capability"] = ".".join(map(str, torch.cuda.get_device_capability(0)))
    try:
        out["acestep_commit"] = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True,
                                               check=True).stdout.strip()
        diff = subprocess.run(["git", "diff", "HEAD"], capture_output=True, check=True).stdout
        out["acestep_local_diff_sha256"] = hashlib.sha256(diff).hexdigest() if diff else None
        out["acestep_local_diff_files"] = subprocess.run(["git", "diff", "--name-only", "HEAD"], capture_output=True,
                                                         text=True, check=True).stdout.split()
    except Exception:
        out["acestep_commit"] = None
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", required=True)
    ap.add_argument("--box", required=True, choices=["old", "new"])
    ap.add_argument("--section", required=True)
    ap.add_argument("--seeds", required=True, help="comma-separated; one take per seed")
    ap.add_argument("--out", required=True)
    ap.add_argument("--dry-run", action="store_true", help="resolve and print everything, load no models")
    ap.add_argument("--src-audio", help="repaint: source take")
    ap.add_argument("--reference-audio", help="ACE-Step reference_audio (style guide): the previous section's chosen take")
    ap.add_argument("--repaint-start", type=float)
    ap.add_argument("--repaint-end", type=float)
    ap.add_argument("--runtime-override", action="append", default=[], metavar="KEY=VALUE",
                    help="replace one resolved runtime setting (user-approved only; recorded in result.json)")
    ap.add_argument("--param", action="append", default=[], metavar="KEY=VALUE",
                    help="set one ACE-Step GenerationParams field, e.g. lm_temperature=0.6 (user-approved only; "
                         "recorded in result.json)")
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    result = {"status": "started", "box": args.box, "section": args.section, "started_at": now(),
              "pid": os.getpid()}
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
        seeds = [int(s) for s in args.seeds.split(",")]
        lyrics = build_lyrics(cfg, section)
        settings = dict(cfg["settings"]) | dict(cfg.get("box_settings", {}).get(args.box, {}))
        result.update(seeds=seeds, caption=caption_for(cfg, section), lyrics=lyrics, settings=settings)

        box_env = {k: str(v) for k, v in cfg.get("box_env", {}).get(args.box, {}).items()}
        if box_env:
            os.environ.update(box_env)
            result["box_env"] = box_env
        # Importing the launcher module applies the same environment setup as the launcher (.env, audio backend).
        import acestep.acestep_v15_pipeline  # noqa: F401
        runtime = resolve_runtime(cfg["models"][args.box], cfg["models"]["lm"])
        overrides = dict(cfg.get("box_runtime", {}).get(args.box, {}))
        for k in overrides:
            if k not in runtime:
                raise ValueError(f"unknown runtime setting {k!r} in [box_runtime.{args.box}]")
        for kv in args.runtime_override:
            k, _, v = kv.partition("=")
            if k not in runtime:
                raise ValueError(f"unknown runtime setting {k!r}")
            overrides[k] = {"true": True, "false": False, "none": None}.get(v.lower(), v)
        if overrides:
            result["runtime_resolved_by_acestep"] = dict(runtime)
            result["runtime_overrides"] = overrides
            runtime.update(overrides)
        result["runtime"] = runtime
        result["versions"] = versions()
        save()

        banner(f"{args.box.upper()} BOX  {result['versions'].get('gpu')}  section={args.section}  seeds={seeds}")
        print(f"config   {args.config}")
        for k, v in runtime.items():
            print(f"{k:18} {v}")
        print(f"caption  {caption_for(cfg, section)}")
        print("lyrics\n  " + lyrics.replace("\n", "\n  "), flush=True)

        if args.dry_run:
            result["status"] = "dry_run"
            return

        from acestep.handler import AceStepHandler
        from acestep.inference import GenerationConfig, GenerationParams, generate_music
        from acestep.llm_inference import LLMHandler

        project_root = os.getcwd()
        dit, llm = AceStepHandler(), LLMHandler()
        banner(f"loading DiT {runtime['dit_model']}")
        t = time.monotonic()
        flash = dit.is_flash_attention_available("auto")
        status, ok = dit.initialize_service(
            project_root=project_root, config_path=runtime["dit_model"], device="auto",
            use_flash_attention=flash, compile_model=runtime["compile_model"],
            offload_to_cpu=runtime["offload_to_cpu"], offload_dit_to_cpu=runtime["offload_dit_to_cpu"],
            quantization=runtime["quantization"])
        result["dit_load_s"] = round(time.monotonic() - t, 2)
        result["dit_init_status"] = status
        runtime["use_flash_attention"] = flash
        print(status, flush=True)
        if not ok:
            raise RuntimeError(f"DiT initialization failed: {status}")

        if runtime["init_llm"]:
            banner(f"loading LM {runtime['lm_model']} ({runtime['lm_backend']})")
            t = time.monotonic()
            lm_status, lm_ok = llm.initialize(
                checkpoint_dir=os.path.join(project_root, "checkpoints"), lm_model_path=runtime["lm_model"],
                backend=runtime["lm_backend"], device="auto", offload_to_cpu=runtime["offload_to_cpu"], dtype=None)
            result["lm_load_s"] = round(time.monotonic() - t, 2)
            result["lm_init_status"] = lm_status
            print(lm_status, flush=True)
            if not lm_ok:
                raise RuntimeError(f"LM initialization failed: {lm_status}")
        save()

        params = dict(caption=caption_for(cfg, section), lyrics=lyrics, thinking=runtime["init_llm"],
                      duration=float(section.get("duration", -1)), **settings)
        params.pop("audio_format")
        if args.reference_audio:
            params["reference_audio"] = args.reference_audio
        if args.src_audio:
            params.update(task_type="repaint", src_audio=args.src_audio, repainting_start=args.repaint_start,
                          repainting_end=args.repaint_end, chunk_mask_mode="explicit")
        if args.param:
            import dataclasses
            fields = {f.name: f for f in dataclasses.fields(GenerationParams)}
            set_ = {}
            for kv in args.param:
                k, _, v = kv.partition("=")
                if k not in fields:
                    raise ValueError(f"unknown GenerationParams field {k!r}")
                lv = v.lower()
                if lv in ("true", "false"):
                    val = lv == "true"
                else:
                    try:
                        val = int(v)
                    except ValueError:
                        try:
                            val = float(v)
                        except ValueError:
                            val = v
                set_[k] = val
            result["param_overrides"] = set_
            params.update(set_)
            print(f"params   {set_}", flush=True)
        result["generation_params_set"] = {k: v for k, v in params.items() if k not in ("lyrics", "caption")}
        gp = GenerationParams(**params)
        gc = GenerationConfig(batch_size=len(seeds), use_random_seed=False, seeds=seeds,
                              audio_format=settings["audio_format"])
        result["generation_params"] = params

        banner(f"generating {len(seeds)} take(s)")
        result["generate_started_at"] = now()
        t = time.monotonic()
        raw_dir = os.path.join(args.out, "raw")
        res = generate_music(dit, llm, gp, gc, save_dir=raw_dir)
        result["generate_s"] = round(time.monotonic() - t, 2)
        result["generate_ended_at"] = now()
        result["ace_status"] = res.status_message
        result["time_costs"] = (res.extra_outputs or {}).get("time_costs")
        if not res.success:
            raise RuntimeError(f"generate_music failed: {res.error}")

        takes = []
        for i, a in enumerate(res.audios, 1):
            seed = a.get("params", {}).get("seed")
            src = a.get("path")
            entry = {"n": i, "seed": seed, "key": a.get("key"), "sample_rate": a.get("sample_rate")}
            if src and os.path.exists(src):
                name = f"take-{i}_seed-{seed}{os.path.splitext(src)[1]}"
                shutil.copy2(src, os.path.join(args.out, name))
                entry["file"] = name
            takes.append(entry)
        result["takes"] = takes
        result["status"] = "ok"
        banner(f"done: {len(takes)} take(s) in {result['generate_s']} s")
    except KeyboardInterrupt:
        result["status"] = "interrupted"
        exit_code = 130
        raise
    except BaseException as e:
        result["status"] = "failed"
        result["error"] = f"{type(e).__name__}: {e}"
        result["traceback"] = traceback.format_exc()
        traceback.print_exc()
        exit_code = 1
    finally:
        result["ended_at"] = now()
        try:
            import torch
            if torch.cuda.is_available():
                result["max_memory_allocated_mib"] = round(torch.cuda.max_memory_allocated() / 2**20, 1)
                result["max_memory_reserved_mib"] = round(torch.cuda.max_memory_reserved() / 2**20, 1)
        except Exception:
            pass
        save()
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
