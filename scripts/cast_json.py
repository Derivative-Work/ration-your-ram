#!/usr/bin/env python3
"""A run's terminal.cast (asciinema v2) as the JSON the video's monitor typesets: output events only, ANSI colour codes
removed, text otherwise exactly as recorded. The screen can't be filmed (CLAUDE.md), so S shots of the terminal are
set from these recordings, never re-created.

    python3 scripts/cast_json.py runs_aux/s18b-requirement-check/20261126-002610/terminal.cast video/src/data/cast_s18b.json
"""
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
ANSI = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]")


def main():
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    lines = (REPO / src if not src.is_absolute() else src).read_text().splitlines()
    head = json.loads(lines[0])
    events = []
    for line in lines[1:]:
        t, kind, text = json.loads(line)
        if kind == "o":
            events.append({"t": round(t, 3), "text": ANSI.sub("", text)})
    data = {"source": str(src), "width": head["width"], "height": head["height"],
            "duration_s": round(events[-1]["t"], 3) if events else 0, "events": events}
    (REPO / out).write_text(json.dumps(data, indent=1))
    print(f"{out}: {len(events)} events, {data['duration_s']} s")


if __name__ == "__main__":
    main()
