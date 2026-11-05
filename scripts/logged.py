#!/usr/bin/env python3
"""Run any command on either box with the same logging as a generation run.

    scripts/logged.py --box old --label postfilter-smoke -- 'cd ~/Code/music-deslop && .venv/bin/python -m ...'
    scripts/logged.py --box new --label bench -- 'nvidia-smi'

For work that isn't a song section (bring-up checks, the postfilter, tests): anything that touches a GPU goes
through here or gen.py, never bare. Writes runs_aux/<label>/<YYYYmmdd-HHMMSS>/ with
    run.json        command, box, times, exit code, energy/peak summaries
    output.log      everything the command printed
    terminal.cast   the same, timestamped (asciinema v2)
    gpu_old.csv gpu_new.csv ups.csv
The command is a shell string; on the old box it runs over `ssh -tt kepler`.
"""
import argparse
import datetime as dt
import json
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gen import LEAD_S, OLD_HOST, REPO, Cast, Loggers, iso, now, say, stream, summarize  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--box", required=True, choices=["old", "new"])
    ap.add_argument("--label", required=True)
    ap.add_argument("--note", default="", help="why this ran (goes in run.json)")
    ap.add_argument("--runs-dir", default=str(REPO / "runs_aux"))
    ap.add_argument("cmd", nargs=argparse.REMAINDER)
    args = ap.parse_args()
    cmd = " ".join(args.cmd[1:] if args.cmd[:1] == ["--"] else args.cmd)
    if not cmd:
        raise SystemExit("no command")

    run_dir = Path(args.runs_dir).resolve() / args.label / now().strftime("%Y%m%d-%H%M%S")
    run_dir.mkdir(parents=True)
    run = {"label": args.label, "box": args.box, "command": cmd, "note": args.note, "created_at": iso(now())}
    Cast.start(run_dir / "terminal.cast")
    say("=" * 78)
    say(f"LOGGED RUN   {args.box.upper()} BOX   {args.label}")
    say(f"$ {cmd}")
    say(f"run dir   {run_dir.relative_to(REPO)}")
    say("=" * 78)
    full = (["ssh", "-tt", "-o", "BatchMode=yes", OLD_HOST, cmd] if args.box == "old" else ["bash", "-c", cmd])
    logs = Loggers(run_dir)
    logs.start()
    rc = None
    try:
        time.sleep(LEAD_S)
        run["started_at"] = iso(now())
        rc = stream(full, run_dir / "output.log")
        run["ended_at"] = iso(now())
        time.sleep(LEAD_S)
    except KeyboardInterrupt:
        run["ended_at"] = iso(now())
        run["interrupted"] = True
    finally:
        logs.stop()
        run["exit_code"] = rc
        t0, t1 = (dt.datetime.fromisoformat(run[k]) for k in ("started_at", "ended_at"))
        run["wall_s"] = round((t1 - t0).total_seconds(), 2)
        run["energy"] = summarize(run_dir, args.box, t0, t1)
        (run_dir / "run.json").write_text(json.dumps(run, indent=2))
        g = run["energy"][f"gpu_{args.box}"]
        say("=" * 78)
        say(f"EXIT {rc}   wall {run['wall_s']} s   GPU ({args.box}) {g['energy_wh']} Wh   peak {g['peak_power_w']} W"
            f"   peak mem {g['peak_mem_mib']} MiB   peak util {g['peak_util_pct']} %")
        say("=" * 78)
        Cast.stop()
    sys.exit(0 if rc == 0 else 1)


if __name__ == "__main__":
    main()
