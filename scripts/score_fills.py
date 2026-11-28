#!/usr/bin/env python3
"""Fills composed into an instrumental score, for the user to approve before YuE2 renders it (production log 147).

    cd ~/Code/YuE && .venv/bin/python -I ~/Projects/ration-your-ram/scripts/score_fills.py \
        --parent new/song/20261125-135443-edit/score-1_seed-435847401 --section credits_piano --user "<their words>"

User, Nov 27, on the piano cover's takes: "it didn't make any difference at all in the melody at all, try option 4"
(option 4: fills composed into the melody's rests; entry 146). YuE2's score holds one note at a time in its melody
line, so the fills are single-line runs, in the places a pianist riffing on a tune fills:
  - every rest in the line of 3/4 of a beat or more (and the bar before the first note): the run takes the rest's last
    two beats at most, leaving a sixteenth's breath after the phrase when the rest is a beat or longer;
  - every held note of 1.5 beats or more: it keeps its onset and pitch for max(1, length - 2) beats, and the rest of
    the hold becomes a run into the next note.
Each run is composed by rule, not chosen among takes: a sixteenth-note scale run in the chord's scale (the score's key,
C, with the chord's own tones in it, from the score's chord symbols: G# over E7, Ab over Fm, Bb over C7 and Gm),
climbing into the next note from below when the line rises to it, falling from above when it drops, and ending on the
next note's chromatic neighbour. A two-beat run starts with two eighths on the beat, the chord's tones just before the
scale run (a broken chord). Range E3-G6.

The parent is converted first by YuE2's own instrumental recipe (convert_score: the sung melody into the instrumental
part, chords kept), exactly as worker_yue2.py's instrumental stage does; the result is compiled back to YuE2's ABC by
the recipe's own event compiler and must pass its validate_score. The check: every original note keeps its onset and
pitch, every duration is the original's except the shortened held notes (listed), the chords and bars are identical,
and the voice line stays single (no overlaps). The ABC must fit YuE2's 4,096-token budget (its own tokenizer).

Never changes the parent. Writes runs/new/<section>/<stamp>-edit/score-1_seed-<parent seed>/ with score.abc,
fills.json (every fill: where, why, the notes), compare.json, edit.json, score_inspect.json and preview.flac (plain
synth), and run.json listing it as a score, so the review page shows it for approval. No model, no GPU.
"""
import argparse
import datetime as dt
import json
import re
import subprocess
import sys
from fractions import Fraction as F
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
RECIPE = Path.home() / "Code/YuE/skills/yue2-music/instrumental/scripts"
sys.path.insert(0, str(RECIPE))
sys.path.insert(0, str(REPO / "scripts"))
from abc_tools import parse_abc, report  # noqa: E402
from compile_score import compile_events  # noqa: E402
from instrumentalize import convert_score, section_starts  # noqa: E402
import instrumental as recipe  # noqa: E402

SONG_ABC_TOOLS = Path.home() / "Code/YuE/skills/yue2-music/scripts/abc_tools.py"   # score_edit.py's inspector
TOKENIZER = (Path.home() / ".cache/huggingface/hub/models--m-a-p--YuE2-3B/snapshots/"
             "8f24312f187763b9854adeec87e437e2b03bbff1/qwen.tiktoken")          # the pinned revision's own
LO, HI = 52, 91
STEP = F(1, 4)
PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
QUALITIES = [("m7b5", (0, 3, 6, 10)), ("maj7", (0, 4, 7, 11)), ("m7", (0, 3, 7, 10)), ("m6", (0, 3, 7, 9)),
             ("dim", (0, 3, 6)), ("aug", (0, 4, 8)), ("sus4", (0, 5, 7)), ("7", (0, 4, 7, 10)), ("6", (0, 4, 7, 9)),
             ("m", (0, 3, 7)), ("", (0, 4, 7))]


def chord_map(name):
    """{pitch class: interval above the root} for a chord symbol (the slash bass is ignored)."""
    m = re.fullmatch(r"([A-G])([#b]?)([^/]*)(?:/.*)?", name)
    if not m:
        raise ValueError(f"chord {name!r}")
    root = (PC[m.group(1)] + {"#": 1, "b": -1, "": 0}[m.group(2)]) % 12
    for q, ivs in QUALITIES:
        if m.group(3) == q:
            return {(root + i) % 12: i for i in ivs}
    raise ValueError(f"chord quality {m.group(3)!r} in {name!r}")


def chord_scale(cmap):
    """The score's key (C major, K:C) with the chord's own tones in it: a raised tone (a major third, sixth or
    seventh, or a root off the scale) replaces the note below it, a lowered one (a minor third, flat five or flat
    seven) the note above it. E7 gives G#, Fm Ab, C7 and Gm Bb, A7 C#."""
    sc = {0, 2, 4, 5, 7, 9, 11}
    for pc, iv in cmap.items():
        if pc not in sc:
            sc.discard((pc + 1) % 12 if iv in (3, 6, 10) else (pc - 1) % 12)
            sc.add(pc)
    return sc


def chord_at(chords, t):
    name = None
    for ct, cn in chords:
        if ct <= t:
            name = cn
    return name or chords[0][1]


def run_into(target, prev, cmap, n, lead):
    """n pitches leading into `target`: a scale run in the chord's scale ending on target's chromatic neighbour, up
    from below when the line rises to the target (or starts the tune), down from above when it falls (the other way
    if the range runs out). The first `lead` notes (the run's eighths, on the beat) become the chord's tones just
    before the scale run, a broken chord: below it when it climbs, above it when it falls."""
    steps = [p for p in range(LO, HI + 1) if p % 12 in chord_scale(cmap)]
    tones = [p for p in range(LO, HI + 1) if p % 12 in cmap]

    def up():
        c = [p for p in steps if p <= target - 2][-(n - 1):] if n > 1 else []
        return c + [target - 1] if len(c) == n - 1 and target - 1 >= LO else None

    def down():
        c = list(reversed([p for p in steps if p >= target + 2][:n - 1])) if n > 1 else []
        return c + [target + 1] if len(c) == n - 1 and target + 1 <= HI else None
    first, second = (up, down) if prev is None or prev <= target else (down, up)
    out = first() or second()
    if out and lead and len(out) > lead:   # the on-beat eighths: the chord's two tones just before the run, as a broken chord
        rising = out[-1] >= out[lead]
        near = [t for t in tones if t < out[lead]][-lead:] if rising else list(reversed([t for t in tones if t > out[lead]][:lead]))
        if len(near) == lead:
            out[:lead] = near
    return out


def compose(t0, t1, target, prev, cmap):
    """Notes [onset, pitch, duration] (the parser's order) filling [t0, t1) exactly, ending at t1; [] if none fits."""
    length = t1 - t0
    if length >= 2:
        rhythm, start, lead = [F(1, 2), F(1, 2)] + [STEP] * 4, t1 - 2, 2
    else:
        k = int(length / STEP)
        rhythm, start, lead = [STEP] * k, t1 - k * STEP, 0
    if len(rhythm) < 2:
        return []
    pitches = run_into(target, prev, cmap, len(rhythm), lead)
    if not pitches:
        return []
    out, t = [], start
    for d, p in zip(rhythm, pitches):
        out.append([t, p, d])
        t += d
    assert t == t1
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--parent", required=True, help="score id, e.g. new/song/<run>/score-1_seed-<s>")
    ap.add_argument("--section", required=True, help="the config section the edit is for (its review-page section)")
    ap.add_argument("--user", required=True, help="the user's words asking for it")
    ap.add_argument("--check-only", metavar="DIR", help="write score.abc, fills.json and compare.json here and stop")
    args = ap.parse_args()

    runs = REPO / "runs"
    pdir = runs / args.parent
    converted, conversion = convert_score((pdir / "score.abc").read_text(encoding="utf-8"), overlap="vocal", keep_chords=True)
    s = parse_abc(converted)
    notes = [list(x) for x in s.voices["Ins"].notes]          # [onset, pitch, duration], quarters
    chords = list(s.voices["Vocal"].chords)
    bars = s.voices["Ins"].bars                                 # (start, length, meter)
    total = sum(b[1] for b in bars)

    fills, out = [], []
    first = notes[0]
    if first[0] >= 1:                                          # the bar before the first note
        t0 = max(F(0), first[0] - 2)
        f = compose(t0, first[0], first[1], None, chord_map(chord_at(chords, t0)))
        if f:
            fills.append({"kind": "pickup", "before": str(first[0]), "chord": chord_at(chords, t0), "notes": f})
            out += f
    for i, (on, pitch, dur) in enumerate(notes):
        nxt = notes[i + 1] if i + 1 < len(notes) else None
        if not nxt:
            out.append([on, pitch, dur])
            continue
        gap = nxt[0] - (on + dur)
        keep = max(F(1), dur - 2) if dur >= F(3, 2) and gap < 2 else dur   # a held note gives up its last beats
        end = on + keep
        room = nxt[0] - end
        f = []
        if room >= F(3, 4):
            t0 = max(end + (STEP if keep == dur and room >= 1 else 0), nxt[0] - 2)
            f = compose(t0, nxt[0], nxt[1], pitch, chord_map(chord_at(chords, t0)))
        if f:
            out.append([on, pitch, keep])
            kind = "rest" if keep == dur else "under a held note"
            fills.append({"kind": kind, "after": [str(on), pitch, str(dur)], "kept": str(keep), "into": [str(nxt[0]), nxt[1]],
                          "chord": chord_at(chords, f[0][0]), "notes": f})
            out += f
        else:
            out.append([on, pitch, dur])
    out.sort(key=lambda x: x[0])
    for a, b in zip(out, out[1:]):
        if a[0] + a[2] > b[0]:
            raise SystemExit(f"overlap at {a} / {b}")

    starts = section_starts(converted, s)
    ev_bars = []
    for b in bars:
        e = {}
        if not ev_bars:
            e["meter"] = f"{b[2][0]}/{b[2][1]}"
        if b[0] in starts:
            e["section"] = starts[b[0]]
        ev_bars.append(e)
    events = {"bpm": s.bpm, "key": "C", "bars": ev_bars,
              "notes": [[str(on), str(d), p] for on, p, d in out],   # compiler: [onset, duration, pitch]
              "chords": [[str(t), c] for t, c in chords]}
    text, compiled_check = compile_events(events)
    recipe.validate_score(text)

    # The check: the parent's notes (onset, pitch) all there, durations unchanged except the shortened holds, the
    # chords and bars identical, and the fills only where listed.
    e = parse_abc(text)
    en = [tuple(x) for x in e.voices["Ins"].notes]
    orig = {(x[0], x[1]): x[2] for x in notes}
    got = {(x[0], x[1]): x[2] for x in en}
    missing = [k for k in orig if k not in got]
    shortened = [[str(k[0]), k[1], str(orig[k]), str(got[k])] for k in orig if k in got and got[k] != orig[k]]
    added = sorted(set(got) - set(orig))
    fill_set = {(x[0], x[1]) for fl in fills for x in fl["notes"]}
    rep = {"parent_notes": len(notes), "edit_notes": len(en), "fill_notes": len(fill_set), "fills": len(fills),
           "missing_parent_notes": [[str(a), b] for a, b in missing], "shortened_holds": shortened,
           "added_outside_fills": [[str(a), b] for a, b in added if (a, b) not in fill_set],
           "chords_identical": list(e.voices["Vocal"].chords) == chords,
           "bars_identical": [tuple(b[:2]) for b in e.voices["Ins"].bars] == [tuple(b[:2]) for b in bars],
           "vocal_notes": len(e.voices["Vocal"].notes), "total_quarters": str(total),
           "conversion": {k: v for k, v in conversion.items() if not isinstance(v, list)}}
    rep["ok"] = (not missing and not rep["added_outside_fills"] and rep["chords_identical"] and rep["bars_identical"]
                 and rep["vocal_notes"] == 0 and len(en) == len(notes) + len(fill_set))
    from yue2.tokenization_yue2 import YuE2TextTokenizer
    rep["abc_tokens"] = len(YuE2TextTokenizer(TOKENIZER).encode(text))
    rep["ok"] &= rep["abc_tokens"] <= 4096
    if not rep["ok"]:
        raise SystemExit("fills check failed:\n" + json.dumps(rep, indent=1))

    if args.check_only:
        c = Path(args.check_only)
        c.mkdir(parents=True, exist_ok=True)
        (c / "score.abc").write_text(text, encoding="utf-8")
        (c / "fills.json").write_text(json.dumps({"fills": fills}, indent=1, default=str))
        (c / "compare.json").write_text(json.dumps(rep, indent=1, default=str))
        print(json.dumps({k: rep[k] for k in ("fills", "fill_notes", "edit_notes", "shortened_holds", "abc_tokens", "ok")}, default=str))
        return
    seed = re.search(r"seed-(\d+)$", args.parent).group(1)
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    rd = runs / "new" / args.section / f"{stamp}-edit"
    rd.mkdir(parents=True)
    d = rd / f"score-1_seed-{seed}"
    d.mkdir()
    (d / "score.abc").write_text(text, encoding="utf-8")
    (d / "fills.json").write_text(json.dumps({"rule": __doc__.split("\n\n")[1], "fills": fills}, indent=1, default=str))
    (d / "compare.json").write_text(json.dumps(rep, indent=1, default=str))
    request = {"style": None, "lyrics": recipe.lyric_tags(text), "cot": "full", "cfg_scale": None, "seed": int(seed),
               "abc": None, "id": f"fills-of-score-{seed}",
               "note": "rendered by worker_yue2.py --stage instrumental, which takes the style from the section"}
    (d / "plan.json").write_text(json.dumps({"request": request, "edit_of": args.parent}, indent=2))
    edit = {"parent": args.parent, "operations": [{"instrumental": "convert_score(overlap=vocal, keep_chords=True)"},
                                                  {"fills": len(fills), "fill_notes": len(fill_set), "shortened_holds": len(shortened)}],
            "note": "fills composed by rule into the rests and under the held notes (scripts/score_fills.py)",
            "user": args.user, "made_by": "scripts/score_fills.py (Claude Code), on the user's request",
            "made_at": dt.datetime.now().astimezone().isoformat(timespec="seconds")}
    (d / "edit.json").write_text(json.dumps(edit, indent=2))
    ins = subprocess.run([sys.executable, "-I", str(SONG_ABC_TOOLS), "inspect", str(d / "score.abc")],
                         capture_output=True, text=True, check=True)
    (d / "score_inspect.json").write_text(ins.stdout)
    insr = json.loads(ins.stdout)
    syn = subprocess.run([sys.executable, "-I", str(REPO / "scripts/score_synth.py"), str(d / "score.abc"), str(d / "preview.flac")],
                         capture_output=True, text=True, check=True)
    from worker_yue2 import score_fields
    item = {"n": 1, "seed": int(seed), "dir": d.name, "score": score_fields(text), "truncated": False,
            "nominal_seconds": round(insr["nominal_duration_seconds"], 2), "measures": insr["voices"]["Vocal"]["measures"],
            "preview": f"{d.name}/preview.flac", "preview_info": json.loads(syn.stdout),
            "parent": args.parent, "edit_note": edit["note"]}
    run = {"run_id": str(rd.relative_to(runs)), "box": "new", "section": args.section, "kind": "score-edit",
           "generator": "yue2", "model_label": "YuE2-3B", "status": "ok", "guard": f"score edit, user asked: {args.user}",
           "scores": [item], "takes": [], "src_score": args.parent, "created_at": edit["made_at"],
           "command": sys.argv, "gpu": "none (text edit, CPU parser, tokenizer and synth)"}
    (rd / "run.json").write_text(json.dumps(run, indent=2))
    print(json.dumps({"run": run["run_id"], "score": f"{run['run_id']}/{d.name}", "fills": len(fills),
                      "fill_notes": len(fill_set), "shortened_holds": shortened, "abc_tokens": rep["abc_tokens"],
                      "nominal_seconds": item["nominal_seconds"]}, indent=1))


if __name__ == "__main__":
    main()
