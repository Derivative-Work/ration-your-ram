#!/usr/bin/env python3
"""A review grid of a V shot's clip takes: up to four takes side by side (2 x 2), each labelled with its seed, played
together, for the user to pick from. Nothing here picks.

    python3 scripts/clip_sheet.py S07 [S25 ...]      -> video/out/clips-<shot>.mp4 (its first four takes)
    python3 scripts/clip_sheet.py S07=1205,1206,1207,1208   -> video/out/clips-S07_s1205-1208.mp4 (those seeds)
"""
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def main():
    for arg in sys.argv[1:]:
        shot, _, seeds = arg.partition("=")
        if seeds:
            takes = [REPO / "assets/gen/clips" / shot / f"{shot}_s{s}.mp4" for s in seeds.split(",")][:4]
        else:
            takes = sorted((REPO / "assets/gen/clips" / shot).glob(f"{shot}_s*.mp4"))[:4]
        if not takes:
            print(shot, "no takes")
            continue
        out = REPO / "video/out" / (f"clips-{shot}_s{seeds.split(',')[0]}-{seeds.split(',')[-1]}.mp4" if seeds else f"clips-{shot}.mp4")
        inputs, parts = [], []
        for i, t in enumerate(takes):
            inputs += ["-i", str(t)]
            seed = t.stem.split("_s")[-1]
            parts.append(f"[{i}:v]scale=640:480,setsar=1,drawtext=text='{seed}':x=12:y=10:fontsize=30:fontcolor=white:"
                         f"box=1:boxcolor=black@0.7[v{i}]")
        n = len(takes)
        layout = "|".join(["0_0", "w0_0", "0_h0", "w0_h0"][:n])
        filt = ";".join(parts) + ";" + "".join(f"[v{i}]" for i in range(n)) + \
            (f"xstack=inputs={n}:layout={layout}:fill=black" if n > 1 else "null")
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *inputs, "-filter_complex", filt, "-an",
                        "-c:v", "libx264", "-crf", "23", "-pix_fmt", "yuv420p", str(out)], check=True)
        print(shot, n, "takes ->", out.relative_to(REPO))


if __name__ == "__main__":
    main()
