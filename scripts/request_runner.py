#!/usr/bin/env python3
"""Carry out the review page's requests, so a click on the page is enough to get new takes.

    python3 scripts/request_runner.py            # watch takes.json, one request at a time (Ctrl-C to stop)
    python3 scripts/request_runner.py --once     # run whatever is open now, then exit

For each open request the user made on the review page (more takes / more YuE2 scores, a render of an approved
YuE2 score, an ACE-Step repaint):
  1. logs the user's page actions since the last commit (takes.json history) in log/human_interventions.md;
  2. runs it through scripts/gen.py (`run new <section> --more`, `render <id>` or `repaint <id>`): the same guards, run folder,
     nvidia-smi, UPS and terminal.cast logging as any run; gen.py decides what the request authorizes;
  3. scores the takes the same way as before (scripts/intelligibility.py: Whisper span WER; scripts/key_estimate.py),
     makes the page's AAC previews, refreshes MANIFEST.sha256;
  4. appends a production log entry built only from the run folder (run.json, result.json, whisper_*, key_*), and
     commits and pushes (one commit per step).
A request gen.py refuses (it exits before making a run folder) is logged with gen.py's message, shown on the page,
and not retried. Score edit requests are not carried out here: the brief has Claude make an edit only when the user
asks, and the user approves the edited score before it is rendered. Nothing here chooses or rejects a take, changes settings, or runs anything the page didn't ask for.
It waits while another process holds GPU memory (another job, training), and holds runner.lock while it works.
Status for the page: runner_state.json (gitignored). Its own output: log/request_runner.log (tracked).
"""
import argparse
import datetime as dt
import fcntl
import json
import re
import subprocess
import sys
import time
import tomllib
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
from gen import GENERATORS  # noqa: E402
from review_server import preview_of  # noqa: E402

TAKES = REPO / "takes.json"
STATE = REPO / "runner_state.json"
LOCKFILE = REPO / "runner.lock"
RUNLOG = REPO / "log/request_runner.log"
PROD = REPO / "log/production_log.md"
HUMAN = REPO / "log/human_interventions.md"
TRAILER = ("\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\n"
           "Claude-Session: https://claude.ai/code/session_01U1tVYn2Z7wTcFCzMBZznj1")
GPU_BUSY_MIB = 1024   # another process holding this much GPU memory means the GPU is in use


def now():
    return dt.datetime.now().astimezone()


def stamp():
    return now().isoformat(timespec="seconds")


def say(msg):
    line = f"{stamp()}  {msg}"
    print(line, flush=True)
    with open(RUNLOG, "a") as f:
        f.write(line + "\n")


def state(**kw):
    s = {}
    if STATE.exists():
        try:
            s = json.loads(STATE.read_text())
        except ValueError:
            s = {}
    s.update(kw, updated_at=stamp())
    tmp = STATE.with_suffix(".tmp")
    tmp.write_text(json.dumps(s, indent=2))
    tmp.replace(STATE)
    return s


def sh(cmd, **kw):
    return subprocess.run(cmd, cwd=REPO, capture_output=True, text=True, **kw)


def load_json(p, default=None):
    try:
        return json.loads(Path(p).read_text())
    except (FileNotFoundError, ValueError):
        return default


def runs_of(section):
    d = REPO / "runs/new" / section
    return [(rd, load_json(rd / "run.json", {})) for rd in sorted(d.glob("*"))] if d.exists() else []


def open_requests():
    """(kind, section, request) for page requests no run folder fulfills yet, oldest first."""
    takes = load_json(TAKES, {"sections": {}})
    cfg = tomllib.loads((REPO / "config/song.toml").read_text())
    new_secs = {s["id"] for s in cfg["sections"] if "new" in s.get("boxes", [])}
    failed = set((load_json(STATE, {}) or {}).get("refused", {}))
    out = []
    for sec_id, sec in (takes.get("sections") or {}).items():
        if sec_id not in new_secs:
            continue
        done = {r.get("fulfills") for _, r in runs_of(sec_id)}
        mt = sec.get("more_takes")
        if mt and mt["id"] not in done and mt["id"] not in failed:
            out.append(("more_takes", sec_id, mt))
        for rp in sec.get("repaints") or []:
            if rp["id"] not in done and rp["id"] not in failed:
                out.append(("repaint", sec_id, rp))
        for rn in sec.get("renders") or []:
            if rn["id"] not in done and rn["id"] not in failed:
                out.append(("render", sec_id, rn))
    return sorted(out, key=lambda x: x[2].get("requested_at", ""))


def gpu_busy():
    r = subprocess.run(["nvidia-smi", "--query-compute-apps=pid,process_name,used_memory",
                        "--format=csv,noheader,nounits"], capture_output=True, text=True)
    busy = []
    for line in r.stdout.strip().splitlines():
        parts = [p.strip() for p in line.split(",")]
        if len(parts) == 3 and parts[2].isdigit() and int(parts[2]) >= GPU_BUSY_MIB:
            busy.append(f"{parts[1]} (pid {parts[0]}, {parts[2]} MiB)")
    return busy


# ---- log entries --------------------------------------------------------------------------------------

def next_entry_number():
    nums = [int(m) for m in re.findall(r"^## (\d+)\.", PROD.read_text(), re.M)]
    return max(nums, default=0) + 1


def page_actions_since_commit():
    """takes.json history entries that are not in the last committed takes.json: the user's clicks since then."""
    head = sh(["git", "show", "HEAD:takes.json"])
    old = json.loads(head.stdout).get("history", []) if head.returncode == 0 else []
    new = (load_json(TAKES, {}) or {}).get("history", [])
    return new[len(old):] if new[:len(old)] == old else [h for h in new if h not in old]


def describe_action(h):
    take = (h.get("take") or "").split("/")
    short = "/".join(take[2:]) if len(take) > 2 else h.get("take", "")
    a = h.get("action")
    if a == "note":
        return f"note on {short}: \"{h.get('note', '')}\""
    if a in ("choose", "unchoose", "reject", "unreject"):
        return f"{a} {short}".strip()
    if a == "more_takes":
        gen = GENERATORS.get(h.get("generator") or "acestep", {}).get("label", h.get("generator"))
        return f"asked for {h.get('count')} more takes with {gen}" + (f" (note \"{h['note']}\")" if h.get("note") else "")
    if a == "repaint":
        return f"repaint {short} {h.get('start')}–{h.get('end')} s: \"{h.get('note', '')}\""
    sc = (h.get("score") or "").split("/")
    sshort = "/".join(sc[2:]) if len(sc) > 2 else h.get("score", "")
    if a in ("approve_score", "unapprove_score", "reject_score", "unreject_score"):
        return f"{a.replace('_score', '')} score {sshort}"
    if a == "score_note":
        return f"note on score {sshort}: \"{h.get('note', '')}\""
    if a == "request_edit":
        return f"asked for an edit of score {sshort}: \"{h.get('note', '')}\""
    if a == "request_render":
        return f"asked for {h.get('count')} takes rendered from score {sshort}" + (f" (note \"{h['note']}\")" if h.get("note") else "")
    if a in ("cancel_edit", "cancel_render", "cancel_more_takes", "cancel_repaint"):
        return f"{a.replace('_', ' ')} {h.get('id', '')}".strip()
    return a or "?"


def log_page_actions():
    acts = page_actions_since_commit()
    if not acts:
        return 0
    by_sec = {}
    for h in acts:
        by_sec.setdefault(h.get("section", "?"), []).append(h)
    day = now().date().isoformat()
    text = HUMAN.read_text()
    if f"## {day}" not in text:
        text = text.rstrip("\n") + f"\n\n## {day}\n"
    for sec, hs in by_sec.items():
        span = f"{hs[0]['at'][11:19]}–{hs[-1]['at'][11:19]}"
        text = text.rstrip("\n") + (f"\n- **Review page, {sec}** ({span}, from takes.json history; logged by "
                                    f"scripts/request_runner.py): " + "; ".join(describe_action(h) for h in hs) + ".\n")
    HUMAN.write_text(text)
    return len(acts)


def fmt(v, unit="", d=None):
    if v is None:
        return "—"
    if d is not None:
        v = round(v, d)
    return f"{v:,}{unit}" if isinstance(v, (int, float)) else f"{v}{unit}"


def energy_line(e):
    g, u, o = e.get("gpu_new") or {}, e.get("ups") or {}, e.get("gpu_old") or {}
    line = (f"GPU (new) peak {fmt(g.get('peak_power_w'), ' W')} / {fmt(g.get('peak_mem_mib'), ' MiB')}, "
            f"{fmt(g.get('energy_wh'), ' Wh')}; UPS peak {fmt(u.get('peak_power_w'), ' W')}, {fmt(u.get('energy_wh'), ' Wh')} "
            f"({u.get('samples', 0)} samples, {u.get('failed_samples', 0)} failed)")
    if u.get("failed_samples"):
        line += " — **UPS figures incomplete, not for screen**"
    if not o.get("samples"):
        line += "; GTX 970 log empty (kepler not reachable)"
    return line


def run_entry(n, kind, sec_id, req, rd, run):
    res = load_json(rd / "result.json", {}) or {}
    gen = GENERATORS.get(run.get("generator", "acestep"), {}).get("label", run.get("generator"))
    title = {"more_takes": "batch", "repaint": "repaint", "render": "render"}[kind]
    if run.get("kind") == "scores":
        title, count = "score batch", f"{len(run.get('scores') or [])} score(s), no audio"
    else:
        count = f"{len(run.get('takes') or [])} take(s)"
    head = f"## {n}. {now().date().isoformat()} — {sec_id}: review-page {title} with {gen}, {count}"
    req_desc = (f"`{req['id']}` ({req.get('count')} " + ("scores" if run.get("kind") == "scores" else "takes")
                + (f" from approved score `{req['score']}`" if req.get("score") else "")
                + (f", note \"{req['note']}\"" if req.get("note") else "") + f", requested {req.get('requested_at')})")
    lines = [head, "",
             f"- Written by `scripts/request_runner.py` from the run folder. Review-page request {req_desc}. "
             f"`{' '.join(run.get('command') or [])}` → `runs/{run.get('run_id')}`, guard \"{run.get('guard')}\". "
             f"Seeds {', '.join(map(str, run.get('seeds') or []))}.",
             f"- Status **{run.get('status')}**" + (f": {run.get('error')}" if run.get("error") else "")
             + f". Wall {fmt(run.get('wall_s'), ' s')}, generate {fmt(run.get('generate_s'), ' s')}"
             + (f", model load {fmt(res.get('load_s'), ' s')}" if res.get("load_s") is not None else "") + ".",
             f"- Over generate: {energy_line(run.get('energy_generate') or run.get('energy_worker') or {})}."]
    if res.get("request"):
        lines.append(f"- Asked for: style \"{res['request'].get('style')}\"; cot {res['request'].get('cot')}"
                     + (f"; params {res.get('param_overrides')}" if res.get("param_overrides") else "")
                     + "; lyrics as `result.json` `request.lyrics` (section tags without their stage directions). "
                     "YuE2 has no duration or reference input (none used).")
    for s in run.get("scores") or []:
        sc = s.get("score") or {}
        bits = [f"score {s['n']} (seed {s['seed']})", f"{s.get('abc_tokens')} ABC tokens in {s.get('plan_s')} s"]
        if sc:
            bits.append(f"K:{sc.get('key')}" + (f" (also {', '.join(k for k in sc.get('keys', []) if k != sc.get('key'))})"
                                                if len(sc.get("keys") or []) > 1 else "")
                        + f", Q:{sc.get('tempo')}, M:{sc.get('meter')}, {sc.get('chord_count')} chord symbols "
                        f"({len(sc.get('chords') or [])} distinct: {' '.join((sc.get('chords') or [])[:10])}"
                        + (" …" if len(sc.get("chords") or []) > 10 else "") + ")")
        if s.get("nominal_seconds"):
            bits.append(f"{s.get('measures')} bars, {s['nominal_seconds']} s as written")
        if s.get("truncated"):
            bits.append("**truncated**")
        for k in ("inspect_error", "preview_error"):
            if s.get(k):
                bits.append(f"{k.replace('_', ' ')}: {s[k][-160:]}")
        lines.append("- " + "; ".join(bits) + ".")
    if run.get("kind") == "scores":
        lines.append("- No audio rendered: the user approves a score in the review page first (brief, YuE2 score stage).")
    if run.get("src_score"):
        lines.append(f"- Rendered from score `{run['src_score']}` (approved in takes.json)"
                     + ("; its ABC tokens match the saved plan exactly" if res.get("abc_ids_match_saved_plan") else
                        "; ABC re-tokenized (an edited score, or the saved plan's tokens differ)"
                        if res.get("abc_ids_match_saved_plan") is False else "") + ".")
    for t in run.get("takes") or []:
        stem = Path(t["file"]).stem
        w = load_json(rd / f"whisper_{stem}.json", {}) or {}
        k = load_json(rd / f"key_{stem}.json", {}) or {}
        sc = t.get("score") or {}
        bits = [f"take {t['n']} (seed {t['seed']})"]
        if t.get("audio_seconds"):
            bits.append(f"{t['audio_seconds']} s")
        if sc:
            bits.append(f"score K:{sc.get('key')}, Q:{sc.get('tempo')}, M:{sc.get('meter')}, "
                        f"{sc.get('chord_count')} chord symbols ({len(sc.get('chords') or [])} distinct)")
        if t.get("truncated") and any(t["truncated"].values()):
            bits.append(f"**truncated** {t['truncated']}")
        if "span_wer" in w:
            bits.append(f"Whisper span WER {w['span_wer']:.2f}")
        if k.get("key"):
            bits.append(f"key estimate {k['key']} (margin {k.get('margin')})")
        lines.append("- " + "; ".join(bits) + ".")
    lines.append("- Unheard by Claude; on the review page.")
    return "\n".join(lines) + "\n"


def refused_entry(n, kind, sec_id, req, message):
    return (f"## {n}. {now().date().isoformat()} — {sec_id}: review-page request refused by gen.py\n\n"
            f"- Written by `scripts/request_runner.py`. Request `{req['id']}` ({kind}, requested {req.get('requested_at')}"
            + (f", generator {req.get('generator')}" if req.get("generator") else "") + "). gen.py made no run folder and said: "
            f"\"{message}\". Not retried; nothing generated.\n")


def append_prod(entry):
    PROD.write_text(PROD.read_text().rstrip("\n") + "\n\n" + entry)


def commit(msg):
    """Log the user's page clicks not yet in a commit, then commit and push. Returns (head line, clicks logged)."""
    n_acts = log_page_actions()
    if n_acts:
        msg += f"; {n_acts} page action(s) logged"
    sh(["git", "add", "-A", "runs", "log", "takes.json", "MANIFEST.sha256"])
    if sh(["git", "diff", "--cached", "--quiet"]).returncode == 0:
        return "nothing to commit"
    r = sh(["git", "commit", "-q", "-m", msg + TRAILER])
    if r.returncode:
        return f"commit failed: {r.stderr.strip()[:300]}"
    try:
        p = sh(["git", "push", "-q"], timeout=180)
        pushed, err = p.returncode == 0, p.stderr.strip()[:200]
    except subprocess.TimeoutExpired:
        pushed, err = False, "timed out"
    head = sh(["git", "log", "--oneline", "-1"]).stdout.strip()
    return head if pushed else f"{head} (push failed: {err}; the next commit pushes it)"


# ---- one request ---------------------------------------------------------------------------------------

def carry_out(kind, sec_id, req):
    gen_label = GENERATORS.get(req.get("generator") or "acestep", {}).get("label")
    state(status="running", request=req["id"], section=sec_id, generator=gen_label, started_at=stamp(), message=None)
    say(f"request {req['id']} ({kind}, {sec_id}, {gen_label})")
    cmd = {"more_takes": ["python3", "scripts/gen.py", "run", "new", sec_id, "--more"],
           "repaint": ["python3", "scripts/gen.py", "repaint", req["id"]],
           "render": ["python3", "scripts/gen.py", "render", req["id"]]}[kind]
    say("$ " + " ".join(cmd))
    with open(RUNLOG, "a") as f:
        p = subprocess.run(cmd, cwd=REPO, stdout=f, stderr=subprocess.STDOUT, text=True)
    run = next(((rd, r) for rd, r in runs_of(sec_id) if r.get("fulfills") == req["id"]), None)
    if run is None:
        tail = [l for l in RUNLOG.read_text().splitlines() if l.strip()][-1:]
        message = tail[0].strip() if tail else f"exit {p.returncode}"
        say(f"refused: {message}")
        s = load_json(STATE, {}) or {}
        refused = s.get("refused", {})
        refused[req["id"]] = {"section": sec_id, "message": message, "at": stamp()}
        append_prod(refused_entry(next_entry_number(), kind, sec_id, req, message))
        head = commit(f"{sec_id}: review-page request {req['id']} refused by gen.py")
        state(status="idle", request=None, section=None, refused=refused,
              last={"request": req["id"], "section": sec_id, "result": "refused", "message": message, "commit": head})
        return
    rd, r = run
    say(f"run {r.get('run_id')}: {r.get('status')}")
    state(status="scoring", message=f"{r.get('run_id')}: Whisper and key estimates")
    if r.get("takes"):
        for script in ("scripts/intelligibility.py", "scripts/key_estimate.py"):
            q = subprocess.run([str(REPO / ".venv/bin/python"), "-I", script, str(rd)], cwd=REPO,
                               capture_output=True, text=True)
            with open(RUNLOG, "a") as f:
                f.write("\n".join(l for l in (q.stdout + q.stderr).splitlines() if "warn" not in l.lower()) + "\n")
    for f in [t["file"] for t in r.get("takes") or []] + [s["preview"] for s in r.get("scores") or [] if s.get("preview")]:
        try:
            preview_of(rd / f)
        except Exception as e:  # the page makes it on first play instead
            say(f"preview of {f} failed: {e}")
    subprocess.run(["bash", "scripts/manifest.sh"], cwd=REPO, capture_output=True)
    append_prod(run_entry(next_entry_number(), kind, sec_id, req, rd, r))
    gen = GENERATORS.get(r.get("generator", "acestep"), {}).get("label")
    what = ("score batch" if r.get("kind") == "scores" else {"more_takes": "batch", "repaint": "repaint", "render": "render"}[kind])
    n_items = f"{len(r.get('scores') or [])} score(s)" if r.get("kind") == "scores" else f"{len(r.get('takes') or [])} take(s)"
    head = commit(f"{sec_id}: review-page {what} {req['id']} ({gen}), {n_items}, {r.get('status')}")
    say(f"committed: {head}")
    state(status="idle", request=None, section=None, message=None,
          last={"request": req["id"], "section": sec_id, "result": r.get("status"), "run_id": r.get("run_id"),
                "takes": len(r.get("takes") or []), "scores": len(r.get("scores") or []), "commit": head, "at": stamp()})


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--once", action="store_true")
    ap.add_argument("--interval", type=float, default=10.0)
    args = ap.parse_args()
    lock = open(LOCKFILE, "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        raise SystemExit("another request_runner holds runner.lock")
    say("runner started")
    state(status="idle", pid=__import__("os").getpid(), started=stamp(), request=None, section=None, message=None)
    try:
        while True:
            reqs = open_requests()
            if reqs:
                busy = gpu_busy()
                if busy:
                    state(status="waiting", message="GPU in use by " + "; ".join(busy))
                else:
                    kind, sec_id, req = reqs[0]
                    try:
                        carry_out(kind, sec_id, req)
                    except Exception as e:  # keep watching; the page shows what broke; never retried in a loop
                        msg = f"runner error: {type(e).__name__}: {e}"
                        say(f"{req['id']}: {msg}")
                        refused = (load_json(STATE, {}) or {}).get("refused", {})
                        refused[req["id"]] = {"section": sec_id, "message": msg, "at": stamp()}
                        state(status="idle", request=None, section=None, refused=refused, message=msg)
                    continue
            elif (load_json(STATE, {}) or {}).get("status") == "waiting":
                state(status="idle", message=None)
            if args.once:
                break
            time.sleep(args.interval)
    except KeyboardInterrupt:
        pass
    finally:
        state(status="stopped", request=None)
        say("runner stopped")


if __name__ == "__main__":
    main()
