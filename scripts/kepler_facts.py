#!/usr/bin/env python3
"""The old box's own readings for S17 (user, Nov 27: "S17: let's do a render for this one too as the CPU cooler is not
dusty ... and I don't have a good setup to capture of the BIOS screen. Check kepler directly for something compelling").

    python3 scripts/kepler_facts.py

Read-only, over SSH, no root and nothing that touches the GPU: the firmware's vendor, version and date and the board
(/sys/class/dmi/id), and the CPU (lscpu). Writes video/src/data/kepler.json: each command, its output and when, and the
fields S17's screen is typed from. Brand and maker names are kept here as read, but not put on screen (the brief keeps
real company names to the end card).
"""
import datetime as dt
import json
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
CMDS = {
    "dmi": "for f in bios_vendor bios_version bios_date board_vendor board_name; do printf '%s=' $f; cat /sys/class/dmi/id/$f; done",
    "lscpu": "lscpu | grep -E '^(Model name|CPU\\(s\\)|Core\\(s\\) per socket|Thread\\(s\\) per core|Socket\\(s\\)|CPU max MHz):'",
}
out = {"host": "kepler", "read_at": dt.datetime.now().astimezone().isoformat(timespec="seconds"), "commands": {}}
for k, c in CMDS.items():
    r = subprocess.run(["ssh", "-o", "BatchMode=yes", "kepler", c], capture_output=True, text=True, timeout=60)
    out["commands"][k] = {"command": c, "output": r.stdout}
dmi = dict(line.split("=", 1) for line in out["commands"]["dmi"]["output"].splitlines() if "=" in line)
cpu = {}
for line in out["commands"]["lscpu"]["output"].splitlines():
    k, v = line.split(":", 1)
    cpu[k.strip()] = v.strip()
model = cpu["Model name"]
out["fields"] = {
    "bios_version": dmi["bios_version"], "bios_date": dmi["bios_date"],
    # the model as the firmware prints it, the maker's name and trademark marks dropped for the screen
    "cpu": model.replace("Intel(R) Core(TM) ", ""),
    "cpu_max_ghz": f"{float(cpu['CPU max MHz']) / 1000:.2f}",
    "cores": int(cpu["Core(s) per socket"]) * int(cpu["Socket(s)"]),
    "threads": int(cpu["CPU(s)"]),
}
out["as_read"] = {"bios_vendor": dmi["bios_vendor"], "board": f"{dmi['board_vendor']} {dmi['board_name']}", "cpu": model}
(REPO / "video/src/data/kepler.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out["fields"], indent=1))
