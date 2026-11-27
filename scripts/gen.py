#!/usr/bin/env python3
"""Run harness: generate a section on the old box (GTX 970, over SSH) or the new box (RTX 5090, here).

    scripts/gen.py run old intro            # old box: one run per section, first output only
    scripts/gen.py run new verse1           # new box: one batch of [takes].new seeds
    scripts/gen.py run new verse1 --more    # another batch, only if takes.json asks for more takes
    scripts/gen.py repaint <request id>     # new box, only for a repaint requested in takes.json
    scripts/gen.py status                   # what has run so far
    scripts/gen.py run old intro --dry-run  # resolve and print everything, load no models (runs_dry/)

Every run, on either box, logs both GPUs (nvidia-smi, 1 s) and the UPS (scripts/ups_log.py, 1 s) from a few
seconds before the worker starts until a few seconds after it ends. A run folder holds:
    run.json            what ran, when, where, the guards it passed, energy/peak summaries
    config.toml         the exact config used (sha256 in run.json)
    result.json         the worker's own record: runtime settings, versions, timings, seeds, error if any
    worker.log          everything the worker printed (what the terminal showed)
    terminal.cast       the whole terminal session of the run, timestamped (asciinema v2), so the screen can
                        be rebuilt in post with its real text and real timing
    gpu_old.csv gpu_new.csv ups.csv
    take-<n>_seed-<seed>.flac, raw/
The harness never retries, never changes settings after a failure and never picks a take. Choices come only
from takes.json, which only the review page writes.
"""
import argparse
import codecs
import csv
import datetime as dt
import hashlib
import json
import re
import os
import secrets
import shlex
import shutil
import signal
import subprocess
import sys
import time
import tomllib
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
from worker import build_lyrics  # noqa: E402  (stdlib-only part of the worker)

OLD_HOST = "kepler"
REMOTE_REPO = "~/Projects/ration-your-ram"
REMOTE_RUNS = "~/ration-your-ram-runs"  # old-box outputs land here (outside its checkout), then rsync back
ACESTEP = "~/Code/ACE-Step-1.5"
# Generators on the new box: where each is installed and which worker drives it. The old box is ACE-Step only.
GENERATORS = {"acestep": {"label": "ACE-Step 1.5", "code": ACESTEP, "worker": "scripts/worker.py"},
              "yue2": {"label": "YuE2-3B", "code": "~/Code/YuE", "worker": "scripts/worker_yue2.py"},
              "qwen3tts": {"label": "Qwen3-TTS 1.7B", "code": "~/Code/Qwen3-TTS", "worker": "scripts/worker_tts.py"}}
NVSMI = ["nvidia-smi", "--query-gpu=timestamp,utilization.gpu,memory.used,power.draw", "--format=csv", "-l", "1"]
LEAD_S = 3.0  # logging before the worker starts and after it ends


def now():
    return dt.datetime.now().astimezone()


def iso(t):
    return t.isoformat(timespec="milliseconds")


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_config(path):
    with open(path, "rb") as f:
        return tomllib.load(f)


def load_takes(runs_dir):
    p = takes_path(runs_dir)
    return json.loads(p.read_text()) if p.exists() else {"sections": {}}


def takes_path(runs_dir):
    return Path(runs_dir).parent / "takes.json" if Path(runs_dir).name == "runs" else Path(runs_dir) / "takes.json"


def section_runs(runs_dir, box, section):
    d = Path(runs_dir) / box / section
    out = []
    for rd in sorted(d.glob("*")) if d.exists() else []:
        rj = rd / "run.json"
        if rj.exists():
            out.append((rd, json.loads(rj.read_text())))
    return out


class Cast:
    """Timestamped copy of everything the harness puts on the terminal during a run (asciinema v2 format).

    The header's "timestamp" is the Unix time of the first event, so the OS clock overlay can be rebuilt."""
    f = None

    @classmethod
    def start(cls, path):
        size = shutil.get_terminal_size((120, 40))
        cls.t0 = time.time()
        cls.dec = codecs.getincrementaldecoder("utf-8")(errors="replace")
        cls.f = open(path, "w", encoding="utf-8")
        cls.f.write(json.dumps({"version": 2, "width": size.columns, "height": size.lines, "timestamp": cls.t0,
                                "env": {"TERM": os.environ.get("TERM", ""), "TZ": "America/New_York"},
                                "title": " ".join(sys.argv)}) + "\n")

    @classmethod
    def out(cls, data):
        if cls.f is None:
            return
        text = cls.dec.decode(data) if isinstance(data, bytes) else data
        if text:
            cls.f.write(json.dumps([round(time.time() - cls.t0, 6), "o", text]) + "\n")
            cls.f.flush()

    @classmethod
    def stop(cls):
        if cls.f is not None:
            cls.f.close()
            cls.f = None


def say(msg=""):
    print(msg, flush=True)
    Cast.out(msg.replace("\n", "\r\n") + "\r\n")


# ---- logging subprocesses ---------------------------------------------------

class Loggers:
    def __init__(self, run_dir):
        self.procs = []
        self.files = []
        self.run_dir = run_dir

    def start(self):
        self._start(NVSMI, "gpu_new.csv")
        self._start(["ssh", "-o", "BatchMode=yes", OLD_HOST, "exec " + shlex.join(NVSMI)], "gpu_old.csv")
        self._start([sys.executable, str(REPO / "scripts/ups_log.py")], "ups.csv")

    def _start(self, cmd, name):
        f = open(self.run_dir / name, "wb")
        self.files.append(f)
        self.procs.append(subprocess.Popen(cmd, stdout=f, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL,
                                           start_new_session=True))

    def stop(self):
        for p in self.procs:
            try:
                os.killpg(p.pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
        for p in self.procs:
            try:
                p.wait(timeout=5)
            except subprocess.TimeoutExpired:
                os.killpg(p.pid, signal.SIGKILL)
        for f in self.files:
            f.close()


# ---- energy / peaks from the logs -------------------------------------------

def _gpu_rows(path):
    rows = []
    try:
        with open(path, newline="") as f:
            for r in csv.reader(f):
                if len(r) < 4 or r[0].startswith("timestamp"):
                    continue
                try:
                    t = dt.datetime.strptime(r[0].strip(), "%Y/%m/%d %H:%M:%S.%f").astimezone()
                    rows.append((t, float(r[1].split()[0]), float(r[2].split()[0]), float(r[3].split()[0])))
                except (ValueError, IndexError):
                    continue
    except FileNotFoundError:
        pass
    return rows  # (time, util %, mem MiB, power W)


def _ups_rows(path):
    rows = []
    try:
        with open(path, newline="") as f:
            for r in csv.DictReader(f):
                if r.get("error") or not r.get("power_w"):
                    continue
                rows.append((dt.datetime.fromisoformat(r["timestamp"]), float(r["power_w"]), r["status"]))
    except FileNotFoundError:
        pass
    return rows


def _wh(samples, t0, t1):
    """Trapezoid energy in Wh of (time, watts) samples within [t0, t1]."""
    pts = [(t, w) for t, w in samples if t0 <= t <= t1]
    e = sum((b[0] - a[0]).total_seconds() * (a[1] + b[1]) / 2 for a, b in zip(pts, pts[1:]))
    return round(e / 3600, 3), len(pts)


def summarize(run_dir, box, t0, t1):
    out = {"window": [iso(t0), iso(t1)]}
    for b in ("old", "new"):
        rows = _gpu_rows(run_dir / f"gpu_{b}.csv")
        win = [r for r in rows if t0 <= r[0] <= t1]
        wh, n = _wh([(r[0], r[3]) for r in rows], t0, t1)
        out[f"gpu_{b}"] = {"energy_wh": wh, "samples": n,
                           "peak_power_w": max((r[3] for r in win), default=None),
                           "peak_mem_mib": max((r[2] for r in win), default=None),
                           "peak_util_pct": max((r[1] for r in win), default=None)}
    ups = _ups_rows(run_dir / "ups.csv")
    win = [r for r in ups if t0 <= r[0] <= t1]
    wh, n = _wh([(r[0], r[1]) for r in ups], t0, t1)
    failed = 0
    try:
        with open(run_dir / "ups.csv") as f:
            for r in csv.DictReader(f):
                if r.get("error") and t0 <= dt.datetime.fromisoformat(r["timestamp"]) <= t1:
                    failed += 1
    except FileNotFoundError:
        pass
    out["ups"] = {"energy_wh": wh, "samples": n, "failed_samples": failed,
                  "peak_power_w": max((r[1] for r in win), default=None),
                  "statuses": sorted({r[2] for r in win})}
    return out


# ---- running the worker -----------------------------------------------------

def stream(cmd, log_path):
    """Run cmd, copying its output byte-for-byte to the terminal and the log (progress bars included)."""
    with open(log_path, "ab") as log:
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
        try:
            while True:
                chunk = p.stdout.read1(4096)
                if not chunk:
                    break
                sys.stdout.buffer.write(chunk)
                sys.stdout.buffer.flush()
                Cast.out(chunk)
                log.write(chunk)
                log.flush()
        except KeyboardInterrupt:
            p.send_signal(signal.SIGINT)
            p.wait()
            raise
        return p.wait()


def generator_installed(name):
    """True when the generator's checkout and venv exist on this machine (the new box)."""
    return (Path(os.path.expanduser(GENERATORS[name]["code"])) / ".venv/bin/python").exists()


def worker_cmd(box, cfg_path, section, seeds, out_dir, dry_run, extra=(), env=(), generator="acestep"):
    args = ["--config", cfg_path, "--box", box, "--section", section,
            "--seeds", ",".join(map(str, seeds)), "--out", out_dir, *extra]
    if dry_run:
        args.append("--dry-run")
    envs = "".join(shlex.quote(kv) + " " for kv in env)
    if box == "new":
        home = os.path.expanduser
        gen = GENERATORS[generator]
        return ["bash", "-c", f"cd {home(gen['code'])} && {envs}PYTHONUNBUFFERED=1 exec .venv/bin/python "
                + shlex.join([str(REPO / gen["worker"]), *args])]
    remote = (f"cd {ACESTEP} && {envs}PYTHONUNBUFFERED=1 exec .venv/bin/python {REMOTE_REPO}/scripts/worker.py "
              + " ".join(a if a.startswith("~") else shlex.quote(a) for a in args))
    # -tt so Ctrl-C reaches the remote worker; output still streams.
    return ["ssh", "-tt", "-o", "BatchMode=yes", OLD_HOST, remote]


def sync_to_old(cfg_path):
    """Put this exact config and worker on the old box and check they match byte for byte."""
    rel_cfg = Path(cfg_path).resolve().relative_to(REPO)
    for rel in (rel_cfg, Path("scripts/worker.py")):
        subprocess.run(["ssh", "-o", "BatchMode=yes", OLD_HOST, f"mkdir -p {REMOTE_REPO}/{rel.parent}"], check=True)
        subprocess.run(["scp", "-q", str(REPO / rel), f"{OLD_HOST}:{REMOTE_REPO}/{rel}"], check=True)
        remote = subprocess.run(["ssh", "-o", "BatchMode=yes", OLD_HOST, f"sha256sum {REMOTE_REPO}/{rel}"],
                                check=True, capture_output=True, text=True).stdout.split()[0]
        if remote != sha256(REPO / rel):
            raise SystemExit(f"{rel} differs on {OLD_HOST} after copy")
    return f"{REMOTE_REPO}/{rel_cfg}"


def reference_for(cfg, runs_dir, section_id):
    """[consistency]: the previous new-box section's chosen take, as a take id; for the first section, anchor_reference (or None).

    Song order is config order; sections not on the new box are skipped. Refuses while the previous section has
    no chosen take (or is on hold), so the chain is followed in order and only the user's choices feed it.
    """
    if not cfg.get("consistency", {}).get("reference_previous_chosen"):
        return None
    sec = next(s for s in cfg["sections"] if s["id"] == section_id)
    if sec.get("combines"):  # a combined take (verse1_chorus) takes its first part's reference; not a chain link
        return reference_for(cfg, runs_dir, sec["combines"][0])
    new_secs = [s for s in cfg["sections"] if "new" in s.get("boxes", []) and not s.get("combines")]
    i = next(i for i, s in enumerate(new_secs) if s["id"] == section_id)
    if i == 0:
        anchor = cfg["consistency"].get("anchor_reference")
        if anchor and not (Path(runs_dir) / anchor).is_file():
            raise SystemExit(f"anchor_reference {anchor!r} is not a file under {runs_dir}")
        return anchor or None
    prev = new_secs[i - 1]
    chosen = load_takes(runs_dir).get("sections", {}).get(prev["id"], {}).get("chosen")
    if not chosen:
        why = f" (on hold: {prev['hold']})" if prev.get("hold") else ""
        raise SystemExit(f"{section_id!r} is generated with the previous section's chosen take as reference audio "
                         f"([consistency]); {prev['id']!r} has no chosen take in takes.json yet{why}")
    if not (Path(runs_dir) / chosen).is_file():
        raise SystemExit(f"chosen take for {prev['id']!r} not found: {chosen}")
    return chosen


def do_run(args, box, section_id, seeds, kind, guard, extra_worker=(), fulfills=None, src_take=None,
           reference_take=None, generator="acestep", src_score=None):
    cfg_path = Path(args.config).resolve()
    stamp = now().strftime("%Y%m%d-%H%M%S")
    run_dir = Path(args.runs_dir) / box / section_id / (stamp + {"repaint": "-repaint", "render": "-render"}.get(kind, ""))
    run_dir.mkdir(parents=True)
    shutil.copy2(cfg_path, run_dir / "config.toml")
    cfg_sha = sha256(cfg_path)
    run = {"run_id": str(run_dir.relative_to(args.runs_dir)), "box": box, "section": section_id, "kind": kind,
           "seeds": seeds, "config": str(cfg_path.relative_to(REPO)), "config_sha256": cfg_sha,
           "dry_run": args.dry_run, "env": list(args.env), "guard": guard, "fulfills": fulfills, "src_take": src_take, "reference_take": reference_take, "generator": generator, "src_score": src_score,
           "model_label": GENERATORS[generator]["label"], "command": sys.argv,
           "created_at": iso(now())}
    (run_dir / "run.json").write_text(json.dumps(run, indent=2))
    Cast.start(run_dir / "terminal.cast")
    Cast.out("$ " + shlex.join(["scripts/gen.py", *sys.argv[1:]]) + "\r\n")

    cfg = load_config(cfg_path)
    gcfg = cfg.get("generators", {}).get(generator, {})
    if generator == "acestep":
        model = cfg["models"][box]
    elif "model" in gcfg:
        model = f"{gcfg['model']} @ {gcfg['model_revision'][:7]}"
    else:   # Qwen3-TTS: a design model and a clone model
        model = f"{gcfg['design_model']} @ {gcfg['design_revision'][:7]} / {gcfg['clone_model']} @ {gcfg['clone_revision'][:7]}"
    say("=" * 78)
    say(f"RATION YOUR RAM   {box.upper()} BOX ({'GTX 970, ' + OLD_HOST if box == 'old' else 'RTX 5090, this machine'})")
    say(f"section   {section_id}    {kind}    {'scores' if kind == 'scores' else 'takes'} {len(seeds)}    seeds {seeds}")
    say(f"config    {run['config']}  sha256 {cfg_sha[:16]}")
    say(f"model     {model}   ({GENERATORS[generator]['label']})")
    say(f"run dir   {run_dir.relative_to(REPO)}")
    say(f"guard     {guard}")
    if reference_take:
        say(f"reference {reference_take}  (previous section's chosen take, or [consistency] anchor_reference for the first; ACE-Step reference_audio)")
    elif generator == "yue2":
        say("reference none: YuE2 has no reference-audio input")
    if src_score:
        say(f"score     {src_score}  (approved in takes.json)")
    say("=" * 78)

    if box == "old":
        remote_cfg = sync_to_old(cfg_path)
        out_dir = f"{REMOTE_RUNS}/{run_dir.relative_to(REPO)}"
        cmd = worker_cmd(box, remote_cfg, section_id, seeds, out_dir, args.dry_run, extra_worker, args.env)
    else:
        cmd = worker_cmd(box, str(cfg_path), section_id, seeds, str(run_dir), args.dry_run, extra_worker, args.env,
                         generator=generator)
    (run_dir / "worker.log").write_bytes(b"")

    run["worker_started_at"] = run["worker_ended_at"] = iso(now())
    logs = Loggers(run_dir)
    logs.start()
    rc = None
    try:
        time.sleep(LEAD_S)
        run["worker_started_at"] = iso(now())
        rc = stream(cmd, run_dir / "worker.log")
        run["worker_ended_at"] = iso(now())
        time.sleep(LEAD_S)
    except KeyboardInterrupt:
        run["worker_ended_at"] = iso(now())
        run["interrupted"] = True
        say("\n[interrupted]")
    finally:
        logs.stop()
        run["worker_exit_code"] = rc
        if box == "old":
            r = subprocess.run(["rsync", "-a", f"{OLD_HOST}:{out_dir}/", f"{run_dir}/"])
            run["fetched_from_old"] = r.returncode == 0
        res_p = run_dir / "result.json"
        res = json.loads(res_p.read_text()) if res_p.exists() else {}
        run["status"] = res.get("status", "no_result")
        run["error"] = res.get("error")
        t0 = dt.datetime.fromisoformat(run["worker_started_at"])
        t1 = dt.datetime.fromisoformat(run["worker_ended_at"])
        run["wall_s"] = round((t1 - t0).total_seconds(), 2)
        run["generate_s"] = res.get("generate_s")
        run["energy_worker"] = summarize(run_dir, box, t0, t1)
        if res.get("generate_started_at") and res.get("generate_ended_at"):
            run["energy_generate"] = summarize(run_dir, box, dt.datetime.fromisoformat(res["generate_started_at"]),
                                               dt.datetime.fromisoformat(res["generate_ended_at"]))
        run["takes"] = res.get("takes", [])
        if res.get("scores") is not None:
            run["scores"] = res["scores"]
        run["finished_at"] = iso(now())
        (run_dir / "run.json").write_text(json.dumps(run, indent=2))
        with open(Path(args.runs_dir) / "runs.jsonl", "a") as f:
            f.write(json.dumps({k: run.get(k) for k in ("run_id", "box", "section", "kind", "status", "error",
                                                        "seeds", "wall_s", "generate_s", "dry_run",
                                                        "worker_started_at", "worker_ended_at")}) + "\n")
        e = run["energy_worker"]
        g = e[f"gpu_{box}"]
        say("=" * 78)
        say(f"{run['status'].upper()}   {run['run_id']}   wall {run['wall_s']} s   generate {run['generate_s']} s"
            + (f"   {len(run['scores'])} scores (no audio until one is approved)" if run.get("scores") is not None else ""))
        if run["error"]:
            say(f"error     {run['error']}")
        say(f"GPU ({box})  {g['energy_wh']} Wh   peak {g['peak_power_w']} W   peak mem {g['peak_mem_mib']} MiB")
        say(f"UPS       {e['ups']['energy_wh']} Wh   peak {e['ups']['peak_power_w']} W   {' '.join(e['ups']['statuses'])}"
            + ("   (new box only; kepler is not on the UPS)" if box == "old" else "")
            + (f"   ** {e['ups']['failed_samples']} UPS readings failed: figures incomplete **"
               if e['ups'].get('failed_samples') else ""))
        say("=" * 78)
        Cast.stop()
    return 0 if run["status"] in ("ok", "dry_run") else 1


# ---- commands ---------------------------------------------------------------

def get_section(cfg, section_id, box, off_box_ok=False):
    sec = next((s for s in cfg["sections"] if s["id"] == section_id), None)
    if sec is None:
        raise SystemExit(f"no section {section_id!r}; sections: {', '.join(s['id'] for s in cfg['sections'])}")
    if box not in sec.get("boxes", []) and not off_box_ok:
        raise SystemExit(f"section {section_id!r} is not generated on the {box} box (boxes = {sec.get('boxes')})")
    if sec.get("hold"):
        raise SystemExit(f"section {section_id!r} is on hold: {sec['hold']}")
    for part in sec.get("combines", []):
        ps = next((s for s in cfg["sections"] if s["id"] == part), None)
        if ps is None:
            raise SystemExit(f"section {section_id!r} combines unknown section {part!r}")
        if ps.get("hold"):
            raise SystemExit(f"section {section_id!r} includes {part!r}, which is on hold: {ps['hold']}")
    build_lyrics(cfg, sec)  # raises on unfilled placeholders
    return sec


def cmd_run(args):
    cfg = load_config(args.config)
    # A section on the other box (e.g. a comparison run) only with the user's words and never into runs/.
    off_box = args.box not in next((s.get("boxes", []) for s in cfg["sections"] if s["id"] == args.section), [])
    if off_box and not (args.user_approved and Path(args.runs_dir).resolve() != (REPO / "runs").resolve()):
        get_section(cfg, args.section, args.box)  # raises the usual error
    get_section(cfg, args.section, args.box, off_box_ok=True)
    prior = [r for _, r in section_runs(args.runs_dir, args.box, args.section)
             if r.get("kind") in ("batch", "scores") and not r.get("dry_run")]
    if args.box == "old":
        if args.more:
            raise SystemExit("--more is for the new box; the old box gets one run per section")
        if prior and not args.user_approved:
            raise SystemExit(f"old box already ran {args.section!r} ({prior[0]['run_id']}). First output only: no "
                             "retries unless the user says so (--user-approved \"<their words>\").")
        guard = "first run of this section" if not prior else f"user approved: {args.user_approved}"
        n = int(cfg["takes"]["old"])
        fulfills = None
    else:
        fulfills = None
        if args.more or (prior and not args.user_approved):
            # A page request authorizes a batch, the section's first one included.
            if not args.more:
                raise SystemExit(f"new box already has a batch for {args.section!r}. Another batch needs a "
                                 "more-takes request in the review page (then: --more).")
            req = load_takes(args.runs_dir).get("sections", {}).get(args.section, {}).get("more_takes")
            done = {r.get("fulfills") for _, r in section_runs(args.runs_dir, "new", args.section)}
            if not req or req.get("id") in done:
                raise SystemExit(f"no open more-takes request for {args.section!r} in takes.json")
            req_gen = req.get("generator", "acestep")
            if args.generator and args.generator != req_gen:
                raise SystemExit(f"request {req['id']} asks for {req_gen}, not {args.generator}")
            args.generator = req_gen
            sec_n = get_section(cfg, args.section, args.box, off_box_ok=True).get("takes", cfg["takes"]["new"])
            n = int(req.get("count", sec_n))
            if req_gen == "acestep":   # a section's `takes` caps ACE-Step batches (its VRAM guard); YuE2 runs takes one by one
                n = min(n, int(sec_n))
            fulfills = req["id"]
            guard = f"more-takes request {req['id']} from takes.json" + ("" if prior else " (the section's first batch)")
        else:
            n = int(get_section(cfg, args.section, args.box, off_box_ok=True).get("takes", cfg["takes"]["new"]))
            guard = "first batch" if not prior else f"user approved: {args.user_approved}"
    if off_box:
        guard = f"off-box check, user approved: {args.user_approved}"
    sec_cfg = next(s for s in cfg["sections"] if s["id"] == args.section)
    generator = args.generator or ("qwen3tts" if sec_cfg.get("tts_mode") else "acestep")
    if bool(sec_cfg.get("tts_mode")) != (generator == "qwen3tts"):
        raise SystemExit(f"{args.section!r}: voice-over sections are for Qwen3-TTS only, and Qwen3-TTS is for them only")
    if args.box == "old" and generator != "acestep":
        raise SystemExit("the old box runs ACE-Step only")
    if args.box == "new" and not args.dry_run and not generator_installed(generator):
        raise SystemExit(f"{GENERATORS[generator]['label']} is not installed on this machine "
                         f"({GENERATORS[generator]['code']}/.venv not found)")
    if generator != "acestep" and (args.env or args.runtime):
        raise SystemExit("--env and --runtime are ACE-Step settings")
    if args.env and not args.user_approved:
        raise SystemExit("--env changes how ACE-Step runs: only with --user-approved")
    if args.env:
        guard += f"; env {args.env}"
    if args.runtime and not args.user_approved:
        raise SystemExit("--runtime changes ACE-Step's own settings for this GPU: only with --user-approved")
    extra = [a for kv in args.runtime for a in ("--runtime-override", kv)]
    if (args.param or args.seeds) and not args.user_approved:
        raise SystemExit("--param and --seeds change what ACE-Step is asked for: only with --user-approved")
    extra += [a for kv in args.param for a in ("--param", kv)]
    if args.param:
        guard += f"; params {args.param}"
    if args.runtime:
        guard += f"; runtime overrides {args.runtime}" + ("" if "user approved" in guard
                                                            else f"; user approved: {args.user_approved}")
    # The reference chain is ACE-Step's reference_audio; YuE2 has no such input, so its batches neither need nor use it.
    reference = (None if (off_box or args.box != "new" or generator != "acestep")
                 else reference_for(cfg, args.runs_dir, args.section))
    if reference:
        extra += ["--reference-audio", str((Path(args.runs_dir) / reference).resolve())]
    seeds = ([int(x) for x in args.seeds.split(",")] if args.seeds
             else [secrets.randbelow(2**31 - 1) + 1 for _ in range(n)])
    tts_mode = getattr(args, "tts_mode", None) or sec_cfg.get("tts_mode")
    if generator == "qwen3tts" and args.tts_mode:
        if args.tts_mode not in sec_cfg.get("tts_modes", [sec_cfg["tts_mode"]]):
            raise SystemExit(f"{args.section!r} allows tts modes {sec_cfg.get('tts_modes', [sec_cfg['tts_mode']])}")
        if not args.user_approved and args.tts_mode != sec_cfg["tts_mode"]:
            raise SystemExit("--tts-mode other than the section's default needs --user-approved")
        extra += ["--mode", args.tts_mode]
        guard += f"; tts mode {args.tts_mode}"
    if generator == "qwen3tts" and tts_mode == "clone":
        # The tag speaks in the voice of a vo_intro take: each take of --from-run in turn (take n -> take n), or the
        # take chosen in takes.json for the section named by voice_of.
        if args.from_run:
            src = Path(args.runs_dir) / args.from_run
            refs = [f"{args.from_run}/{x['file']}" for x in json.loads((src / "run.json").read_text()).get("takes", [])]
            if not refs:
                raise SystemExit(f"{args.from_run} has no takes")
            n = len(refs)
            reference = args.from_run
        else:
            chosen = load_takes(args.runs_dir).get("sections", {}).get(sec_cfg["voice_of"], {}).get("chosen")
            if not chosen:
                raise SystemExit(f"{args.section!r} clones the chosen {sec_cfg['voice_of']!r} take; none chosen yet "
                                 "(or pass --from-run <run id> to pair each take with one of that run's)")
            refs = [chosen] * n
            reference = chosen
        for ref in refs:
            rres = json.loads((Path(args.runs_dir) / ref).parent.joinpath("result.json").read_text())
            extra += ["--ref-audio", str((Path(args.runs_dir) / ref).resolve()), "--ref-text", rres["text"],
                      "--ref-take", ref]
    if args.seeds:
        guard += "; fixed seeds"
    kind = "batch"
    if generator == "yue2":   # brief: YuE2 makes scores first; audio only from a score the user approves (gen.py render)
        kind = "scores"
        extra += ["--stage", "plan"]
    return do_run(args, args.box, args.section, seeds, kind, guard, extra_worker=extra, fulfills=fulfills,
                  reference_take=reference, generator=generator)


SCORE_ID = re.compile(r"new/[a-z0-9_]+/[0-9]{8}-[0-9]{6}(-edit)?/score-\d+_seed-\d+")


def cmd_render(args):
    """Takes from an approved YuE2 score, for a render request the user made in the review page."""
    cfg = load_config(args.config)
    takes = load_takes(args.runs_dir)
    if args.score:   # the user's words in chat instead of a page render request; the score must still be approved
        if args.request or not args.user_approved:
            raise SystemExit("render --score needs --user-approved \"<their words>\" and no request id")
        sec_id = args.score.split("/")[1] if args.score.count("/") >= 3 else ""
        sec = takes.get("sections", {}).get(sec_id, {})
        rq = {"id": None, "score": args.score, "count": args.count, "note": f"user approved: {args.user_approved}"}
    else:
        found = None
        for sec_id, sec in takes.get("sections", {}).items():
            for rq in sec.get("renders", []):
                if rq.get("id") == args.request:
                    found = (sec_id, sec, rq)
        if not found:
            raise SystemExit(f"no render request {args.request!r} in takes.json")
        sec_id, sec, rq = found
        done = {r.get("fulfills") for _, r in section_runs(args.runs_dir, "new", sec_id)}
        if rq["id"] in done:
            raise SystemExit(f"render request {rq['id']} has already been run")
    score = rq.get("score", "")
    if not SCORE_ID.fullmatch(score) or score.split("/")[1] != sec_id:
        raise SystemExit(f"render request {rq['id']}: {score!r} is not a score of {sec_id!r}")
    if score not in (sec.get("scores") or {}).get("approved", []):
        raise SystemExit(f"score {score} is not approved in takes.json; the user approves a score before it is rendered")
    sdir = Path(args.runs_dir) / score
    if not (sdir / "score.abc").exists():
        raise SystemExit(f"{sdir}/score.abc not found")
    get_section(cfg, sec_id, "new")
    if not args.dry_run and not generator_installed("yue2"):
        raise SystemExit("YuE2-3B is not installed on this machine (~/Code/YuE/.venv not found)")
    n = int(rq.get("count", cfg["takes"]["new"]))
    if not 1 <= n <= 8:
        raise SystemExit("render count must be 1-8")
    seeds = [secrets.randbelow(2**31 - 1) + 1 for _ in range(n)]
    if args.seeds:   # e.g. a chosen take's seed first, to stay close to it
        if not args.user_approved:
            raise SystemExit("render --seeds needs --user-approved")
        fixed = [int(x) for x in args.seeds.split(",")]
        seeds = (fixed + seeds)[:max(n, len(fixed))]
    extra = ["--stage", "audio", "--score", str(sdir.resolve())]
    guard = (f"render request {rq['id']} from takes.json: {rq.get('note', '')}".rstrip(": ") if rq["id"]
             else f"render of approved score, {rq['note']}")
    return do_run(args, "new", sec_id, seeds, "render", guard,
                  extra_worker=extra, fulfills=rq["id"], generator="yue2", src_score=score)


def cmd_cover(args):
    """YuE2: takes of an approved score played by instruments alone (the section's cover_of; worker_yue2.py --stage
    instrumental, YuE2's own instrumental recipe). One batch for a new section, on the user's words; the score must be
    approved in takes.json. User, Nov 27: "hm let's see what YuE2 can make of a piano cover" (production log 145)."""
    cfg = load_config(args.config)
    takes = load_takes(args.runs_dir)
    if not args.user_approved:
        raise SystemExit("cover needs --user-approved \"<their words>\"")
    section = get_section(cfg, args.section, "new")
    score = section.get("cover_of", "")
    if not SCORE_ID.fullmatch(score):
        raise SystemExit(f"section {args.section!r} has no cover_of score id")
    src_sec = score.split("/")[1]
    if score not in ((takes.get("sections", {}).get(src_sec, {}).get("scores") or {}).get("approved", [])):
        raise SystemExit(f"score {score} is not approved in takes.json")
    sdir = Path(args.runs_dir) / score
    if not (sdir / "score.abc").exists():
        raise SystemExit(f"{sdir}/score.abc not found")
    done = [r for _, r in section_runs(args.runs_dir, "new", args.section) if not r.get("dry_run")]
    if done and not args.dry_run and not args.again:
        raise SystemExit(f"{args.section} already has a batch ({done[-1].get('run_id')}); more takes come from the review page, "
                         "or --again on the user's words (e.g. after a change to the section's style)")
    if not args.dry_run and not generator_installed("yue2"):
        raise SystemExit("YuE2-3B is not installed on this machine (~/Code/YuE/.venv not found)")
    n = args.count
    if not 1 <= n <= 8:
        raise SystemExit("cover count must be 1-8")
    seeds = [secrets.randbelow(2**31 - 1) + 1 for _ in range(n)]
    extra = ["--stage", "instrumental", "--score", str(sdir.resolve())]
    return do_run(args, "new", args.section, seeds, "render", f"instrumental cover of {score}, user approved: {args.user_approved}",
                  extra_worker=extra, generator="yue2", src_score=score)


def cmd_repaint(args):
    cfg = load_config(args.config)
    takes = load_takes(args.runs_dir)
    found = None
    for sec_id, sec in takes.get("sections", {}).items():
        for rq in sec.get("repaints", []):
            if rq.get("id") == args.request:
                found = (sec_id, rq)
    if not found:
        raise SystemExit(f"no repaint request {args.request!r} in takes.json")
    sec_id, rq = found
    done = {r.get("fulfills") for _, r in section_runs(args.runs_dir, "new", sec_id)}
    if rq["id"] in done:
        raise SystemExit(f"repaint request {rq['id']} has already been run")
    get_section(cfg, sec_id, "new")
    src = Path(args.runs_dir) / rq["take"]
    if not src.exists():
        raise SystemExit(f"take {src} not found")
    seeds = [secrets.randbelow(2**31 - 1) + 1 for _ in range(int(rq.get("count", 1)))]
    extra = ["--src-audio", str(src.resolve()), "--repaint-start", str(rq["start"]), "--repaint-end", str(rq["end"])]
    # A repaint keeps the reference its source take was made with, so the patch matches the take around it.
    src_run = json.loads((src.parent / "run.json").read_text())
    if src_run.get("generator", "acestep") != "acestep":
        raise SystemExit(f"{rq['take']} is a {src_run['generator']} take; only ACE-Step takes can be repainted")
    if not args.dry_run and not generator_installed("acestep"):
        raise SystemExit("ACE-Step 1.5 is not installed on this machine (~/Code/ACE-Step-1.5/.venv not found)")
    reference = src_run.get("reference_take")
    if reference:
        extra += ["--reference-audio", str((Path(args.runs_dir) / reference).resolve())]
    return do_run(args, "new", sec_id, seeds, "repaint", f"repaint request {rq['id']}: {rq.get('note', '')}",
                  extra_worker=extra, fulfills=rq["id"], src_take=rq["take"], reference_take=reference)


def cmd_status(args):
    cfg = load_config(args.config)
    say(f"{'section':18} {'boxes':10} {'old':28} new")
    for s in cfg["sections"]:
        cells = []
        for box in ("old", "new"):
            rs = [r for _, r in section_runs(args.runs_dir, box, s["id"])]
            cells.append(", ".join(f"{r.get('status', '?')}({len(r.get('takes', []))})" for r in rs) or
                         ("—" if box in s.get("boxes", []) else ""))
        flag = " HOLD" if s.get("hold") else ""
        say(f"{s['id']:18} {','.join(s.get('boxes', [])):10} {cells[0]:28} {cells[1]}{flag}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default=str(REPO / "config/song.toml"))
    ap.add_argument("--runs-dir", help="default: runs/ (runs_dry/ with --dry-run)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("box", choices=["old", "new"])
    r.add_argument("section")
    r.add_argument("--more", action="store_true", help="new box: run the open more-takes request")
    r.add_argument("--user-approved", metavar="QUOTE", help="the user's words authorizing a re-run")
    r.add_argument("--runtime", action="append", default=[], metavar="KEY=VALUE",
                   help="override one of ACE-Step's resolved runtime settings (needs --user-approved)")
    r.add_argument("--env", action="append", default=[], metavar="KEY=VALUE",
                   help="environment for the worker, e.g. ACESTEP_DTYPE=float32 (needs --user-approved)")
    r.add_argument("--param", action="append", default=[], metavar="KEY=VALUE",
                   help="set one ACE-Step generation setting for this run, e.g. lm_temperature=0.6 (needs --user-approved)")
    r.add_argument("--seeds", help="comma-separated seeds instead of random ones, for comparisons (needs --user-approved)")
    r.add_argument("--from-run", help="Qwen3-TTS clone sections: pair each take with one take of this run (run id)")
    r.add_argument("--tts-mode", choices=["design", "clone"], help="Qwen3-TTS: override the section's tts_mode (needs --user-approved)")
    r.add_argument("--generator", choices=sorted(GENERATORS),
                   help="new box: acestep or yue2 (default acestep; with --more, the request's own choice)")
    r.add_argument("--dry-run", action="store_true")
    p = sub.add_parser("repaint")
    p.add_argument("request")
    p.add_argument("--dry-run", action="store_true")
    p.set_defaults(env=[], generator="acestep")
    rn = sub.add_parser("render", help="YuE2: takes from a score approved in the review page (a render request)")
    rn.add_argument("request", nargs="?", help="a render request id from takes.json (the page's Render takes)")
    rn.add_argument("--score", help="instead of a request: an approved score id, with --user-approved")
    rn.add_argument("--count", type=int, default=4)
    rn.add_argument("--user-approved", metavar="QUOTE")
    rn.add_argument("--seeds", help="seeds to use first (rest random), e.g. a chosen take's; needs --user-approved")
    rn.add_argument("--dry-run", action="store_true")
    rn.set_defaults(env=[], generator="yue2")
    cv = sub.add_parser("cover", help="YuE2: an approved score played by instruments alone (the section's cover_of)")
    cv.add_argument("section")
    cv.add_argument("--count", type=int, default=4)
    cv.add_argument("--again", action="store_true", help="another batch for a section that has one, on the user's words")
    cv.add_argument("--user-approved", metavar="QUOTE")
    cv.add_argument("--dry-run", action="store_true")
    cv.set_defaults(env=[], generator="yue2")
    s = sub.add_parser("status")
    s.set_defaults(dry_run=False)
    args = ap.parse_args()
    if args.runs_dir is None:
        args.runs_dir = str(REPO / ("runs_dry" if getattr(args, "dry_run", False) else "runs"))
    args.runs_dir = str(Path(args.runs_dir).resolve())
    Path(args.runs_dir).mkdir(exist_ok=True)
    sys.exit({"run": cmd_run, "repaint": cmd_repaint, "render": cmd_render, "cover": cmd_cover, "status": cmd_status}[args.cmd](args) or 0)


if __name__ == "__main__":
    main()
