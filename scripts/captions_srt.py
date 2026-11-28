#!/usr/bin/env python3
"""Captions files for upload: the timeline's lines, sung and spoken, as SRT (production log 163).

    python3 scripts/captions_srt.py

deliverables/ration_your_ram.en.srt: the master, in its own time (the music starts on frame 0, so master time is mix
time). deliverables/ration_your_ram_short_<id>.en.srt: each Short, each line mapped through its segments
(video/src/data/shorts.json) and clipped to them. The burned-in captions carry only the sung lines (user, Nov 27); these
files carry the announcer's too, for viewers who need them. A line longer than 42 characters breaks in two at the space nearest its middle;
one longer than two lines (the tag) splits at its sentences, its time shared by their lengths.
"""
import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
WIDTH = 42


def stamp(t):
    ms = round(t * 1000)
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def split_long(cues):
    """A cue longer than two lines (the announcer's tag) splits at its sentences, its time shared by their lengths."""
    out = []
    for a, b, text in cues:
        if len(text) <= 2 * WIDTH:
            out.append((a, b, text))
            continue
        parts, cur = [], ""
        for sent in [x + ("." if not x.endswith((".", "!", "?")) else "") for x in text.replace(". ", ".|").split("|")]:
            if cur and len(cur) + 1 + len(sent) > 2 * WIDTH:
                parts.append(cur)
                cur = sent
            else:
                cur = f"{cur} {sent}".strip()
        parts.append(cur)
        total, t = sum(len(x) for x in parts), a
        for x in parts:
            d = (b - a) * len(x) / total
            out.append((t, t + d, x))
            t += d
    return out


def cues_to_srt(cues):
    out = []
    for i, (a, b, text) in enumerate(split_long(cues), 1):
        lines = [text]
        if len(text) > WIDTH:   # two balanced lines: break at the space nearest the middle
            spaces = [i for i, ch in enumerate(text) if ch == " "]
            cut = min(spaces, key=lambda i: abs(i - len(text) / 2))
            lines = [text[:cut], text[cut + 1:]]
        out.append(f"{i}\n{stamp(a)} --> {stamp(b)}\n" + "\n".join(lines) + "\n")
    return "\n".join(out)


def main():
    tl = json.loads((REPO / "video/src/data/timeline.json").read_text())
    sh = json.loads((REPO / "video/src/data/shorts.json").read_text())
    fps = tl["fps"]
    lines = sorted(tl["captions"], key=lambda c: c["start"])
    main_cues = [(c["start"], c["end"], c["text"]) for c in lines]
    (REPO / "deliverables/ration_your_ram.en.srt").write_text(cues_to_srt(main_cues))
    report = [f"deliverables/ration_your_ram.en.srt: {len(split_long(main_cues))} cues"]
    for short in sh["shorts"]:
        cues = []
        for c in lines:
            a, b = c["start"] * fps, c["end"] * fps
            for g in short["segments"]:
                lo, hi = max(a, g["from_frame"]), min(b, g["from_frame"] + g["frames"])
                if hi - lo >= 1:
                    cues.append(((g["out"] + lo - g["from_frame"]) / fps, (g["out"] + hi - g["from_frame"]) / fps, c["text"]))
        cues.sort()
        name = f"deliverables/ration_your_ram_short_{short['id']}.en.srt"
        (REPO / name).write_text(cues_to_srt(cues))
        report.append(f"{name}: {len(split_long(cues))} cues")
    print("; ".join(report))


if __name__ == "__main__":
    main()
