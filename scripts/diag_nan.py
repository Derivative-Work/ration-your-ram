#!/usr/bin/env python3
"""Bring-up diagnostic: find the first module whose output goes non-finite during one generation.

Run inside the ACE-Step venv with cwd = ACE-Step root, through scripts/logged.py (it touches the GPU):
    scripts/logged.py --box old --label diag-nan -- 'cd ~/Code/ACE-Step-1.5 && .venv/bin/python \
        ~/Projects/ration-your-ram/scripts/diag_nan.py --config ~/Projects/ration-your-ram/config/song.toml \
        --section intro --box old'
Same runtime settings as scripts/worker.py (ACE-Step's own resolution for this GPU, plus --runtime-override).
Not a take: the audio is thrown away. Prints the first non-finite modules per model, in call order.
"""
import argparse
import os
import sys
import tomllib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from worker import build_lyrics, caption_for, resolve_runtime  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--section", required=True)
    ap.add_argument("--box", default="old")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--runtime-override", action="append", default=[])
    ap.add_argument("--limit", type=int, default=12)
    args = ap.parse_args()
    with open(args.config, "rb") as f:
        cfg = tomllib.load(f)
    section = next(s for s in cfg["sections"] if s["id"] == args.section)
    lyrics = build_lyrics(cfg, section)
    settings = dict(cfg["settings"]) | dict(cfg.get("box_settings", {}).get(args.box, {}))

    import acestep.acestep_v15_pipeline  # noqa: F401
    import torch
    from acestep.handler import AceStepHandler
    from acestep.inference import GenerationConfig, GenerationParams, generate_music

    rt = resolve_runtime(cfg["models"][args.box], cfg["models"]["lm"])
    for kv in args.runtime_override:
        k, _, v = kv.partition("=")
        rt[k] = {"true": True, "false": False, "none": None}.get(v.lower(), v)
    print("runtime", rt, flush=True)
    dit = AceStepHandler()
    status, ok = dit.initialize_service(
        project_root=os.getcwd(), config_path=rt["dit_model"], device="auto", use_flash_attention=False,
        compile_model=False, offload_to_cpu=rt["offload_to_cpu"], offload_dit_to_cpu=rt["offload_dit_to_cpu"],
        quantization=rt["quantization"])
    print(status, flush=True)
    if not ok:
        sys.exit(1)

    found = []
    calls = {"n": 0}

    def finite(x):
        if torch.is_tensor(x) and x.is_floating_point():
            return bool(torch.isfinite(x).all())
        if isinstance(x, (tuple, list)):
            return all(finite(y) for y in x)
        if hasattr(x, "to_tuple"):
            return all(finite(y) for y in x.to_tuple())
        return True

    def absmax(x):
        if torch.is_tensor(x) and x.is_floating_point():
            v = x[torch.isfinite(x)]
            return float(v.abs().max()) if v.numel() else float("nan")
        if isinstance(x, (tuple, list)) and x:
            return absmax(x[0])
        return None

    def hook(model_name, name):
        def fn(mod, inp, out):
            calls["n"] += 1
            if len(found) < args.limit and not finite(out):
                found.append((calls["n"], model_name, name, type(mod).__name__, finite(inp), absmax(inp)))
                print(f"NONFINITE #{calls['n']} {model_name}.{name} ({type(mod).__name__}) "
                      f"inputs finite={finite(inp)} input absmax={absmax(inp)}", flush=True)
        return fn

    for model_name in ("text_encoder", "model", "vae"):
        m = getattr(dit, model_name, None)
        if m is None:
            continue
        for name, mod in m.named_modules():
            mod.register_forward_hook(hook(model_name, name or "<root>"))

    params = dict(caption=caption_for(cfg, section), lyrics=lyrics, thinking=False, duration=float(section.get("duration", -1)),
                  **settings)
    params.pop("audio_format")
    from acestep.llm_inference import LLMHandler
    res = generate_music(dit, LLMHandler(), GenerationParams(**params),
                         GenerationConfig(batch_size=1, use_random_seed=False, seeds=[args.seed],
                                          audio_format="flac"), save_dir=None)
    print("generate_music success:", res.success, (res.error or "")[:200], flush=True)
    print(f"hooked calls: {calls['n']}; first non-finite modules: {len(found)}", flush=True)
    for f_ in found:
        print("  ", f_, flush=True)


if __name__ == "__main__":
    main()
