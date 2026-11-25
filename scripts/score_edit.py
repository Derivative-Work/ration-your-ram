#!/usr/bin/env python3
"""Make an edited copy of a YuE2 score for the user to approve (brief: "Score edits are disclosed").

    cd ~/Code/YuE && .venv/bin/python -I ~/Projects/ration-your-ram/scripts/score_edit.py \
        --parent new/song/<run>/score-1_seed-<s> --keep-bars 175 --sections verse1,chorus,... \
        --style-from-parent --style-replace "OLD=>NEW" --note "what the user asked" --user "their words"

Only on the user's request. Never changes the parent: writes a new run folder runs/new/<section>/<stamp>-edit/ with
score-1_seed-<parent seed>/ holding score.abc (the edited score), plan.json (the request a render will use: style,
lyrics, cot), edit.json (parent, operations, the user's words), compare.json (the check below), score_inspect.json and
preview.flac (plain synth), plus run.json listing it as a score, so the review page shows it beside the original for
approval. No model and no GPU: text editing, YuE2's own ABC parser (abc_tools.py) and the CPU synth.

Operation supported: --keep-bars N keeps the first N bars of both voices (chord symbols included) and drops the rest;
a tie running out of the last kept bar is ended there. The check parses parent and edit with YuE2's parser and
requires every note (onset, pitch, duration) and chord in the kept bars to be identical, apart from that one tie.
"""
import argparse
import datetime as dt
import importlib.util
import json
import re
import subprocess
import sys
import tomllib
from fractions import Fraction
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
from worker import build_lyrics  # noqa: E402
from worker_yue2 import score_fields, yue2_lyrics  # noqa: E402

ABC_TOOLS = Path.home() / "Code/YuE/skills/yue2-music/scripts/abc_tools.py"


def tools():
    spec = importlib.util.spec_from_file_location("yue2_abc_tools", ABC_TOOLS)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def bars_in(body):
    """Split a voice line into bar strings (each without its '|'); 'Zk' counts as k bars."""
    out = []
    for b in body.split("|")[:-1]:
        m = re.fullmatch(r"\s*Z(\d*)\s*", b)
        out += ["Z"] * (int(m.group(1) or 1)) if m else [b]
    return out


def keep_bars(abc, n):
    lines = abc.splitlines()
    head, rest = [], []
    for i, line in enumerate(lines):
        if line.startswith("%") or line.startswith("V: Vocal") and not line.startswith("V: Vocal clef"):
            rest = lines[i:]
            break
        head.append(line)
    out, count, voice, done = [], {"Vocal": 0, "Ins": 0}, None, False
    pending_comment = []
    for line in rest:
        if line.startswith("%"):
            pending_comment.append(line)
            continue
        if line.startswith("V:"):
            voice = line.split()[1]
            if count[voice] >= n:
                continue
            out += pending_comment
            pending_comment = []
            out.append(line)
            continue
        if not line.strip():
            continue
        bars = bars_in(line)
        take = bars[: max(0, n - count[voice])]
        count[voice] += len(bars)
        if not take:
            if out and out[-1].startswith("V:"):
                out.pop()
            continue
        if count[voice] >= n:   # the last kept bar: a tie into a dropped bar ends here
            take[-1] = re.sub(r"-\s*$", "", take[-1])
        out.append("|".join(take) + "|")
    return "\n".join(head + out) + "\n"


def check(parent_text, edit_text, n):
    t = tools()
    a, b = t.parse_abc(parent_text), t.parse_abc(edit_text)
    end = None
    report = {"kept_bars": n, "voices": {}}
    ok = True
    for name in ("Vocal", "Ins"):
        bars = a.voices[name].bars
        end = sum(Fraction(x[1]) for x in bars[:n]) if isinstance(bars[0], (list, tuple)) else None
        pa = [x for x in a.voices[name].notes if x[0] < end]
        pb = b.voices[name].notes
        same = [x == y for x, y in zip(pa, pb)]
        diffs = [{"parent": [str(x[0]), x[1], str(x[2])], "edit": [str(y[0]), y[1], str(y[2])]}
                 for x, y in zip(pa, pb) if x != y]
        tie_only = len(pa) == len(pb) and len(diffs) <= 1 and (not diffs or (
            pa[-1][0] == pb[-1][0] and pa[-1][1] == pb[-1][1] and pb[-1][0] + pb[-1][2] == end))
        ca = [c for c in a.voices[name].chords if c[0] < end]
        cb = b.voices[name].chords
        v_ok = len(pa) == len(pb) and tie_only and ca == cb
        ok &= v_ok
        report["voices"][name] = {"notes_parent": len(pa), "notes_edit": len(pb), "identical": sum(same),
                                  "differences": diffs, "chords_parent": len(ca), "chords_edit": len(cb),
                                  "chords_identical": ca == cb, "ok": v_ok}
    report["end_quarters"] = str(end)
    report["nominal_seconds"] = round(float(end) * 60 / b.bpm, 2)
    report["ok"] = ok
    return report


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--parent", required=True, help="score id, e.g. new/song/<run>/score-1_seed-<s>")
    ap.add_argument("--keep-bars", type=int, required=True)
    ap.add_argument("--sections", required=True, help="comma-separated config sections whose lyrics are sung")
    ap.add_argument("--style-replace", action="append", default=[], metavar="OLD=>NEW")
    ap.add_argument("--note", required=True, help="what the edit does, in plain words")
    ap.add_argument("--user", required=True, help="the user's words asking for it")
    ap.add_argument("--label", default="", help="short suffix for the run folder (e.g. a, b)")
    args = ap.parse_args()

    runs = REPO / "runs"
    pdir = runs / args.parent
    parent_abc = (pdir / "score.abc").read_text(encoding="utf-8")
    parent_req = json.loads((pdir / "plan.json").read_text())["request"]
    cfg = tomllib.loads((REPO / "config/song.toml").read_text())
    secs = {s["id"]: s for s in cfg["sections"]}
    lyrics = yue2_lyrics("\n\n".join(build_lyrics(cfg, secs[s]) for s in args.sections.split(",")))
    style = parent_req["style"]
    for rep in args.style_replace:
        old, _, new = rep.partition("=>")
        if style.count(old) != 1:
            raise SystemExit(f"style replace: {old!r} not found exactly once in the parent's style")
        style = style.replace(old, new)

    edited = keep_bars(parent_abc, args.keep_bars)
    rep = check(parent_abc, edited, args.keep_bars)
    if not rep["ok"]:
        raise SystemExit("edit check failed (kept bars differ from the parent):\n" + json.dumps(rep, indent=1))

    section = args.parent.split("/")[1]
    seed = re.search(r"seed-(\d+)$", args.parent).group(1)
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    rd = runs / "new" / section / f"{stamp}-edit"
    rd.mkdir(parents=True)
    d = rd / f"score-1_seed-{seed}"
    d.mkdir()
    (d / "score.abc").write_text(edited, encoding="utf-8")
    request = {"style": style, "lyrics": lyrics, "cot": parent_req["cot"], "cfg_scale": parent_req.get("cfg_scale"),
               "seed": int(seed), "abc": None, "id": f"edit-of-score-{seed}"}
    (d / "plan.json").write_text(json.dumps({"request": request, "edit_of": args.parent}, indent=2))
    edit = {"parent": args.parent, "operations": [{"keep_bars": args.keep_bars}],
            "sections_sung": args.sections.split(","),
            "style_replace": args.style_replace, "note": args.note, "user": args.user,
            "made_by": "scripts/score_edit.py (Claude Code), on the user's request", "made_at": dt.datetime.now().astimezone().isoformat(timespec="seconds")}
    (d / "edit.json").write_text(json.dumps(edit, indent=2))
    (d / "compare.json").write_text(json.dumps(rep, indent=2))
    py = str(Path.home() / "Code/YuE/.venv/bin/python")
    ins = subprocess.run([py, "-I", str(ABC_TOOLS), "inspect", str(d / "score.abc")], capture_output=True, text=True, check=True)
    (d / "score_inspect.json").write_text(ins.stdout)
    insr = json.loads(ins.stdout)
    syn = subprocess.run([py, "-I", str(REPO / "scripts/score_synth.py"), str(d / "score.abc"), str(d / "preview.flac")],
                         capture_output=True, text=True, check=True)
    item = {"n": 1, "seed": int(seed), "dir": d.name, "score": score_fields(edited), "truncated": False,
            "nominal_seconds": round(insr["nominal_duration_seconds"], 2), "measures": insr["voices"]["Vocal"]["measures"],
            "preview": f"{d.name}/preview.flac", "preview_info": json.loads(syn.stdout),
            "parent": args.parent, "edit_note": args.note}
    run = {"run_id": str(rd.relative_to(runs)), "box": "new", "section": section, "kind": "score-edit",
           "generator": "yue2", "model_label": "YuE2-3B", "status": "ok", "guard": f"score edit, user asked: {args.user}",
           "scores": [item], "takes": [], "src_score": args.parent, "created_at": edit["made_at"],
           "command": sys.argv, "gpu": "none (text edit, CPU parser and synth)"}
    (rd / "run.json").write_text(json.dumps(run, indent=2))
    print(json.dumps({"run": run["run_id"], "score": f"{run['run_id']}/{d.name}", "nominal_seconds": item["nominal_seconds"],
                      "measures": item["measures"], "check": {k: v["ok"] for k, v in rep["voices"].items()},
                      "style": style}, indent=1))


if __name__ == "__main__":
    main()
