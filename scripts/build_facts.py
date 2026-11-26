#!/usr/bin/env python3
"""Every number the G scenes show, each with where it came from: video/src/data/facts.json.

    python3 scripts/build_facts.py

Brief: "Every on-screen number comes from a log or a cited source. No estimates, nothing hard-coded in graphics."
The scenes read only this file (and the receipt data scripts/receipt_render.mjs writes). Each fact carries "source".
Facts whose source still needs a link say so ("link needed"), for the M6 check.
"""
import glob
import json
import re
import tomllib
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
YUE = Path.home() / "Code/YuE"


def main():
    facts = {}
    # S29/S31: the receipt (paid prices and date, as printed), and today's prices from config/prices.json.
    rc = json.loads((REPO / "video/src/data/receipt.json").read_text())
    pr = json.loads((REPO / "config/prices.json").read_text())
    facts["receipt"] = {"date": rc["date"]["value"], "source": "the user's Micro Center receipt (private/, redacted image "
                        "video/public/gen/receipt_redacted.png), read by scripts/receipt_render.mjs",
                        "lines": {k: {"label": v["label"], "description": v["description"], "paid": float(v["total"])}
                                  for k, v in rc["rows"].items()}}
    facts["prices_today"] = pr
    # S18a: YuE2's stated requirement, read from its README (the code we run).
    readme = (YUE / "README.md").read_text()
    m = re.search(r"NVIDIA GPU with (BF16) support and (\d+) GB VRAM", readme)
    import subprocess
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=YUE, capture_output=True, text=True).stdout.strip()
    facts["yue2_requirement"] = {"vram_gb": int(m.group(2)), "needs": m.group(1), "quote": m.group(0),
                                 "cite": "Source: YuE2 README (Quick start)",
                                 "source": f"YuE2 README, Quick start (~/Code/YuE, {commit[:40]}); "
                                           "https://github.com/multimodal-art-projection/YuE"}
    # S16/S18a/S36: the GTX 970, from the setup notes' measured table, and the bring-up log on bf16.
    setup = (REPO / "docs/setup.md").read_text()
    g = re.search(r"GTX 970, (\d+) GB \(([\d.]+) \+ ([\d.]+)\), sm_(\d)(\d)", setup)
    facts["gtx970"] = {"total_gb": int(g.group(1)), "fast_gb": float(g.group(2)), "slow_gb": float(g.group(3)),
                       "compute_capability": f"{g.group(4)}.{g.group(5)}", "bf16": False,
                       "cite": "Source: nvidia-smi on the GTX 970; production log",
                       "source": "docs/setup.md machine table (nvidia-smi on kepler); bf16: production log 7 "
                                 "('Pre-Ampere cards get fp16 because they have no bf16'); the 3.5 + 0.5 GB split "
                                 "needs a link in docs/sources.md"}
    # S27b: the key each Act 2a Verse 1 batch was asked for, and the key each take landed in (scripts/key_estimate.py).
    batches = []
    for rd in sorted(glob.glob(str(REPO / "runs/new/verse1/2026*"))):
        rd = Path(rd)
        cfg = tomllib.loads((rd / "config.toml").read_text())
        asked = (dict(cfg["settings"]) | dict(cfg.get("box_settings", {}).get("new", {}))).get("keyscale")
        landed = [json.loads(Path(f).read_text())["key"] for f in sorted(rd.glob("key_*.json"))]
        if landed:
            batches.append({"run": str(rd.relative_to(REPO / "runs")), "asked": asked, "landed": landed})
    facts["act2a_keys"] = {"batches": batches, "note": "Gb major and F# major are the same key",
                           "cite": "Source: key estimates of every Act 2a Verse 1 take",
                           "source": "runs/new/verse1/*/key_*.json (scripts/key_estimate.py) and each run's config.toml; "
                                     "production log 30-41"}
    out = REPO / "video/src/data/facts.json"
    out.write_text(json.dumps(facts, indent=1))
    print(f"{out.relative_to(REPO)}: {', '.join(facts)}; {len(batches)} key batches")


if __name__ == "__main__":
    main()
