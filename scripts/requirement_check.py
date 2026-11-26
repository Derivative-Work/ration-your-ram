#!/usr/bin/env python3
"""S18b: read this machine's GPU and print whether it meets YuE2's stated requirement. Never runs YuE2.

Brief S18b: "Claude Code's terminal on the old box reads the card's real memory and compute capability, then prints
that YuE2's requirement isn't met. No run is attempted." Run on kepler through scripts/logged.py (its terminal.cast
is the shot), with ACE-Step's venv for PyTorch:

    scripts/logged.py --box old --label s18b-requirement-check -- \
        'cd ~/Projects/ration-your-ram && ~/Code/ACE-Step-1.5/.venv/bin/python -I scripts/requirement_check.py'

The requirement is YuE2's README sentence, as scripts/build_facts.py read it on the new box (video/src/data/facts.json).
BF16 is checked natively: compute capability 8.0 or higher (Ampere), and PyTorch's own check without emulation.
"""
import json
import re
import subprocess
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def say(s="", pause=0.6):
    print(s, flush=True)
    time.sleep(pause)


def main():
    req = json.loads((REPO / "video/src/data/facts.json").read_text())["yue2_requirement"]
    need_gb = req["vram_gb"]
    say(f'YuE2 asks for: "{req["quote"]}."')
    say("  (README, Quick start; github.com/multimodal-art-projection/YuE)")
    say()
    say("$ nvidia-smi --query-gpu=name,memory.total,compute_cap --format=csv,noheader")
    out = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total,compute_cap", "--format=csv,noheader"],
                         capture_output=True, text=True, check=True).stdout.strip()
    say(out)
    name, mem, cap = [x.strip() for x in out.splitlines()[0].split(",")]
    mib = int(re.match(r"(\d+)", mem).group(1))
    major, minor = (int(x) for x in cap.split("."))
    say()
    say("PyTorch on this card (inside this script):")
    import torch
    t_cap = torch.cuda.get_device_capability(0)
    t_bf16 = torch.cuda.is_bf16_supported(including_emulation=False)
    say(f"torch {torch.__version__}: {torch.cuda.get_device_name(0)}, compute capability {t_cap[0]}.{t_cap[1]}, "
        f"native bf16: {t_bf16}")
    say()
    have_gb = mib / 1024
    mem_ok = have_gb >= need_gb
    bf16_ok = t_bf16 and (major, minor) >= (8, 0)
    say(f"{'requirement':<14}{'needs':<16}{'this card':<22}")
    say(f"{'GPU memory':<14}{f'{need_gb} GB':<16}{f'{have_gb:.1f} GB ({mib} MiB)':<22}{'met' if mem_ok else 'NOT MET'}")
    say(f"{'BF16':<14}{'yes (8.0+)':<16}{f'no (compute {cap})' if not bf16_ok else f'yes ({cap})':<22}{'met' if bf16_ok else 'NOT MET'}")
    say()
    if mem_ok and bf16_ok:
        say(f"{name} meets YuE2's stated requirement.")
    else:
        say(f"{name} does not meet YuE2's stated requirement. No YuE2 run attempted.", pause=1.5)


if __name__ == "__main__":
    main()
