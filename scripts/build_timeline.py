#!/usr/bin/env python3
"""Pipeline step 5 (brief): the timing map. Every shot in the brief's shot list gets a frame range on the master.

    .venv/bin/python -I scripts/build_timeline.py --mix audio/mix/<mix>/ration-your-ram.wav \
        --transcript timing/<mix> --out video/src/data/timeline.json [--fps 24] [--spoken-transcript timing/<mix2>]

Inputs: the shot tables in docs/brief.md (ID, cue, picture, source; no Verse 4 since Act 3 was cut), Whisper's word timings
of the user's Sung and Spoken stems (scripts/transcribe_master.py), and the Sung stem itself (to find where a sung
word actually stops). Lyric cues resolve to the time the cue's words start; event cues ("Fans only", "Full band
arrives", "Chorus end", "Tag patter", "The bring-up") use the rules below. A shot runs until the next shot starts.

Master timeline, as the brief lays it out (Shot list, Transitions, M0 result):
  cold open S01-S03 and S04-S05 before the music  ->  song part 1 (S05 over the fanfare, S06-S18b)  ->
  hard cut to silence on the end of "door" (S18 -> S19)  ->  Act 1 interlude S19-S23 (S23 plays the 970's
  first-output intro as generated)  ->  song part 2 from a one-bar lead-in to Verse 3 (S25-S40)  ->  end card.
Since 2026-11-25 (production log 65; user: "Let's cut that whole middle section, it's also a viewer retention risk.
The final audio doesn't use ACE Step anyway") the Act 1 interlude S19-S23 is cut by default and the song plays straight
through, S18b running into S25; --with-interlude restores the brief's original layout. S24 was cut on Nov 27 (user:
"delete S24 entirely and give its time to the "SOLD OUT" shop instead"): S25 starts on S24's cue, "I went down to the
corner shop".
Opening (production log 66; user: "The time it takes to get to the audio starting is also a retention risk. See about
combining shots (captures, terminals, etc.) with the generated footage to reduce this. See how Effective Immediately
did this"): by default the music starts at frame 0, as in Effective Immediately (decisions 34) and Distillation
(Allegedly) (production log 22). S03's leader counts 5 to 1 on the fanfare's beats over S01's real room, its title
card sits under "Attention, home builders!", then S06's newsreel plays with S05 as a panel beside it: the real
terminal of the run that made the take (its terminal.cast), sliding out as Verse 1 starts. S02 (the settlement check)
becomes an insert in S16, and S04 (the old box powering on) merged into S34 until Act 3 was cut (2026-11-26, brief rev 86;
production log 104): the mix drops Verse 4A, S32 runs into the final chorus, S38 is the hoarder's drawer with the 5090's
memory bar cut in on "I've got plenty" (an insert window), and Technicolor holds from S28 to the end.
--opening preroll restores the 23 s cold open before the music.
Non-song shots have no footage yet: they get PLACEHOLDER lengths (marked "placeholder": true), to be replaced by the
real footage's length. The song's timing is the user's frozen mix and is never changed here.
"""
import argparse
import os
import difflib
import json
import re
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf

REPO = Path(__file__).resolve().parent.parent
import sys
sys.path.insert(0, str(REPO / "scripts"))
PLACEHOLDER = {"S01": 4.0, "S02": 4.0, "S03": 7.0, "S04": 4.0, "S05": 4.0,
               "S19": 8.0, "S20": 4.0, "S21": 5.0, "S22": 35.0, "S23": 24.0, "END": 15.0}
INSERT_S = 2.5   # S38's memory-bar insert (brief: "a 2-3 s insert")
BAR_S = 60 / 102 * 2 * (203.36 / 205.88)   # a 2/4 bar at the take's measured average tempo (production log 63)
FIRST_INTERLUDE_AUDIO = "runs/old/intro/20261105-105703/take-1_seed-1228559104.flac"   # S23, the 970's first output


def norm(s):
    from transcribe_master import norm_words
    return norm_words(s)


def shot_rows(brief):
    rows, on = [], False
    for line in brief.splitlines():
        if line.startswith("## Shot list"):
            on = True
        elif line.startswith("## ") and on and not line.startswith("## Shot list"):
            break
        m = re.match(r"^\| (S\d+[a-dA-D]?) \| (.+?) \| (.+) \| ([A-Z+ ]+) \|$", line)
        if on and m and not m.group(1).endswith("B"):
            rows.append({"id": m.group(1), "cue": m.group(2).replace("\\_", "_"), "picture": m.group(3).replace("\\_", "_"),
                         "source": m.group(4).strip()})
    return rows


def words_of(path):
    w = []
    for s in json.loads(Path(path).read_text())["segments"]:
        for x in s["words"]:
            for t in norm(x["w"]):
                w.append({"t": t, "start": x["start"], "end": x["end"]})
    return w


def find(words, phrase, after):
    """Start time of the best match of phrase in words at or after `after` (seconds)."""
    target = norm(re.sub(r"\(.*?\)", "", phrase).strip('"“” '))
    cand = [i for i, x in enumerate(words) if x["start"] >= after - 0.05][:80]   # cues come in order: look ahead 80 words
    best = None
    for i in cand:
        seg = [x["t"] for x in words[i:i + len(target)]]
        r = difflib.SequenceMatcher(a=target, b=seg).ratio()
        if r >= 0.6 and (best is None or r > best[0] + 1e-9):   # the best match; the earliest of equals
            best = (r, i)
    if best is None:
        raise SystemExit(f"cue not found after {after:.2f} s: {phrase!r}")
    return words[best[1]]["start"], best[1], best[0]


def sung_stop(sung, sr, t_start, t_word_end):
    """Where the sung word starting at t_start actually decays (first 20 ms frame under -40 dBFS after its end)."""
    hop = int(0.02 * sr)
    i = int(t_word_end * sr)
    while i + hop < len(sung):
        if 20 * np.log10(np.sqrt(np.mean(sung[i:i + hop] ** 2)) + 1e-12) < -40:
            return i / sr
        i += hop
    return len(sung) / sr


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mix", required=True)
    ap.add_argument("--transcript", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--opening", choices=["panel", "preroll"], default="panel")
    ap.add_argument("--spoken-transcript",
                    help="take the Spoken stem's words and lines from this transcript instead: for a mix whose voice-overs "
                         "changed while the sung stem kept its timing, so Whisper's run-to-run drift on the unchanged "
                         "vocal doesn't move the shots (production log 140)")
    ap.add_argument("--cast", default="runs/new/song/20261125-144622-render/terminal.cast",
                    help="the terminal recording shown in S05's panel (the run that made the take)")
    ap.add_argument("--with-interlude", action="store_true",
                    help="the brief's original layout: hard cut at \"door\", Act 1 interlude S19-S23, then Verse 3")
    args = ap.parse_args()
    # The monitor cabinets by the box whose screen they show (config/picks.json; user, Nov 27, "Yes, 1101 means the new
    # box"): the new box's (S05, S27a) and the old box's (S10, S18b). Production log 115.
    picked = json.loads((REPO / "config/picks.json").read_text())["stills"]
    cabinets = {"old_box": picked.get("monitor_cabinet_old_box"), "new_box": picked.get("monitor_cabinet_new_box")}
    fps = args.fps
    rows = {r["id"]: r for r in shot_rows((REPO / "docs/brief.md").read_text())}
    tr = REPO / args.transcript
    trs = REPO / (args.spoken_transcript or args.transcript)
    sung_w, spoken_w = words_of(tr / "whisper_Sung.json"), words_of(trs / "whisper_Spoken.json")
    mix_path = REPO / args.mix
    # the mix as video/public serves it: a hard link named after its folder (Remotion's bundle copy breaks symlinks)
    audio_src = f"audio/{Path(args.mix).parent.name}.wav"
    info = sf.info(mix_path)
    sung, sr = sf.read(REPO / Path(args.mix).parent / "stems/Sung.aif", always_2d=True)
    sung = sung.mean(1)
    mix = sf.read(mix_path, always_2d=True)[0].mean(1)
    mix_end = (np.where(np.abs(mix) > 1e-6)[0][-1] + 1) / info.samplerate

    # Song cues, in master (mix) time.
    t = {}
    sp_first, sp_i, _ = find(spoken_w, "Your memory is needed at the front", 0)
    t["S06"] = sp_first
    pos = 0.0
    lyric = ["S07", "S08", "S09", "S10", "S11", "S12", "S13"]
    for sid in lyric:
        t[sid], _, _ = find(sung_w, rows[sid]["cue"], pos)
        pos = t[sid]
    t["S14"], _, _ = find(sung_w, "So ration your RAM, darling, ration your RAM", t["S13"])   # Chorus end: its last line
    pos = t["S14"]
    for sid in ["S15", "S16", "S17", "S18", "S18a", "S18b"]:
        t[sid], _, _ = find(sung_w, rows[sid]["cue"], pos)
        pos = t[sid]
    _, i_door, _ = find(sung_w, "door", t["S18b"])
    cut1 = sung_stop(sung, sr, sung_w[i_door]["start"], sung_w[i_door]["end"])
    v3, _, _ = find(sung_w, "I went down to the corner shop", cut1)
    resume = max(cut1, v3 - BAR_S)
    t["S25"] = v3       # S25, the SOLD OUT shop, from "I went down to the corner shop" (S24 cut Nov 27)
    pos = v3
    for sid in ["S26", "S27", "S27a", "S27b", "S27c", "S27d"]:
        t[sid], _, _ = find(sung_w, rows[sid]["cue"], pos)
        pos = t[sid]
    _, i_me, _ = find(sung_w, "sang it back to me", t["S27d"])
    t["S28"] = sung_w[i_me + 4]["end"] if i_me + 4 < len(sung_w) else t["S27d"] + 3   # Full band: after "…back to me"
    pos = t["S28"]
    for sid in ["S29", "S30", "S31", "S32"]:
        t[sid], _, _ = find(sung_w, rows[sid]["cue"], pos)
        pos = t[sid]
    chorus, i_ch, _ = find(sung_w, "Ration your RAM, darling", t["S32"])
    # S32 runs into the final chorus as far as "darling" (user, Nov 27: "S32 can eat into S38 a little so more of the UPS
    # is visible"): the UPS display passes 1.00 kW (master 127.10-127.77 s) before the cut. S38's render keeps its sync
    # with the words by skipping its head (below). Production log 155.
    assert sung_w[i_ch + 3]["t"].startswith("darling"), sung_w[i_ch + 3]
    t["S38"] = sung_w[i_ch + 3]["start"]
    plenty, _, _ = find(sung_w, "I've got plenty", chorus)   # S38's insert cue
    learned, _, _ = find(sung_w, "I learned to count my blocks", t["S16"])   # S16's insert cue (S02, the check)
    t["S39"], _, _ = find(sung_w, rows["S39"]["cue"], t["S38"])
    t["S40"], _, _ = find(spoken_w, "This message was generated locally", t["S39"])

    # Master timeline.
    shots, segments, audio = [], [], []
    now = 0.0

    def add_shot(sid, start, dur, segment, placeholder=False, mix_from=None):
        r = rows.get(sid, {"id": sid, "cue": "", "picture": "", "source": ""})
        shots.append(r | {"start": round(start, 3), "end": round(start + dur, 3), "segment": segment,
                          "placeholder": placeholder, "mix_start": None if mix_from is None else round(mix_from, 3),
                          "from_frame": round(start * fps), "to_frame": round((start + dur) * fps)})

    merged = {}
    if args.opening == "preroll" or args.with_interlude:
        seg0 = now
        for sid in ["S01", "S02", "S03", "S04"]:
            add_shot(sid, now, PLACEHOLDER[sid], "cold open", placeholder=True)
            now += PLACEHOLDER[sid]
        s05 = now
        now += PLACEHOLDER["S05"]
        segments.append({"name": "cold open (before the music)", "start": seg0, "end": now})
        song1_at = now   # master time where mix 0 s plays
        add_shot("S05", s05, PLACEHOLDER["S05"] + t["S06"], "cold open + fanfare", placeholder=True)
    else:   # music from frame 0: the cold open folds into the fanfare
        song1_at = 0.0
        beat = 60 / 102 * (203.36 / 205.88)
        add_shot("S03", 0.0, t["S06"], "opening (over the fanfare)", mix_from=0.0)
        shots[-1].update(countdown={"from": 5, "beat_s": round(beat, 4), "title_at": round(5 * beat, 3)},
                         underlay={"id": "S01", **{k: rows["S01"][k] for k in ("cue", "picture", "source")}},
                         combined="S03 over S01")
        merged.update(S01="under S03 (the countdown and title play over the real room)",
                      S05="a panel beside S06: the real terminal of the run that made the take",
                      S02="an insert in S16 (the settlement check, on \"half a gig ran slow as tar\")",
                      S04="no shot since Act 3 was cut (it had merged into S34); S17's BIOS screen could take it, the user's call")
    order1 = ["S06", "S07", "S08", "S09", "S10", "S11", "S12", "S13", "S14", "S15", "S16", "S17", "S18", "S18a", "S18b"]
    order2 = ["S25", "S26", "S27", "S27a", "S27b", "S27c", "S27d", "S28", "S29", "S30", "S31", "S32",
              "S38", "S39", "S40"]
    if not args.with_interlude:   # the song straight through: no cut at "door", no interlude
        order = order1 + order2
        for k, sid in enumerate(order):
            end = t[order[k + 1]] if k + 1 < len(order) else mix_end
            add_shot(sid, song1_at + t[sid], end - t[sid], "song", mix_from=t[sid])
            if merged and sid == "S06":
                # style "monitor": inside the film, in a period monitor frame, graded with it (brief, Visual system;
                # user 2026-11-25 "Try the monitor frame", production log 68)
                shots[-1]["panel"] = {"id": "S05", "source": "S", "cast": "cast_take.json", "slide_out_frames": 12,
                                      "style": "monitor",
                                      # the new box's cabinet still, the user's pick (config/picks.json), cut out by
                                      # scripts/cutouts.py: S05 shows the new box's run
                                      "cabinet": cabinets["new_box"],
                                      "picture": "The real terminal of the run that made the song's take, replayed from "
                                                 "its terminal.cast (" + args.cast + ")"}
            if merged and sid == "S16":
                shots[-1]["inserts"] = [{"id": "S02", "source": rows["S02"]["source"], "picture": rows["S02"]["picture"]}]
                # the check, rendered (user 2026-11-26), cut in from "I learned to count my blocks" to the shot's end
                w0 = round((learned - t["S16"]) * fps)
                shots[-1]["insert_windows"] = [{"id": "S02", "from": w0,
                                                "frames": shots[-1]["to_frame"] - shots[-1]["from_frame"] - w0}]
            if sid == "S38":   # brief S38: "On "I've got plenty", a 2-3 s insert: S16's memory bar for the 5090"
                w0 = round((plenty - t["S38"]) * fps)
                shots[-1]["inserts"] = [{"id": "S38i", "source": "G", "picture": "The 5090's memory bar, filled to the song "
                                         "render's logged peak (on \"I've got plenty\")"}]
                shots[-1]["insert_windows"] = [{"id": "S38i", "from": w0, "frames": round(INSERT_S * fps)}]
        audio.append({"src": audio_src, "at": round(song1_at, 3), "from": 0.0, "to": round(mix_end, 3),
                      "what": "the song, mix 0 s to the end"})
        segments.append({"name": "the song (straight through)", "start": song1_at, "end": song1_at + mix_end})
        cut1 = resume = mix_end
        song2_at = song1_at
        now = song1_at + mix_end
    for k, sid in enumerate(order1 if args.with_interlude else []):
        end = t[order1[k + 1]] if k + 1 < len(order1) else cut1
        add_shot(sid, song1_at + t[sid], end - t[sid], "song part 1", mix_from=t[sid])
    if args.with_interlude:
        audio.append({"src": audio_src, "at": round(song1_at, 3), "from": 0.0, "to": round(cut1, 3),
                      "what": "song part 1: mix 0 s to the end of \"door\""})
        segments.append({"name": "song part 1 (mix 0 s to the end of \"door\")", "start": song1_at, "end": song1_at + cut1})
        now = song1_at + cut1
    seg = now
    for sid in (["S19", "S20", "S21", "S22", "S23"] if args.with_interlude else []):
        add_shot(sid, now, PLACEHOLDER[sid], "Act 1 interlude", placeholder=True)
        if sid == "S23":
            audio.append({"src": "audio/970_intro_first_output.flac", "at": round(now, 3), "from": 0.0, "to": 20.0,
                          "what": "the 970's first-output intro, as generated (" + FIRST_INTERLUDE_AUDIO + ")"})
        now += PLACEHOLDER[sid]
    if args.with_interlude:
        segments.append({"name": "Act 1 interlude (placeholder lengths)", "start": seg, "end": now})
        song2_at = now - resume   # master time where mix 0 s would be, for part 2
        lead = t["S25"] - resume
        add_shot("S25", now, lead + (t["S26"] - t["S25"]), "song part 2", mix_from=resume)
        for k, sid in enumerate(order2[1:], 1):
            end = t[order2[k + 1]] if k + 1 < len(order2) else mix_end
            add_shot(sid, song2_at + t[sid], end - t[sid], "song part 2", mix_from=t[sid])
        audio.append({"src": audio_src, "at": round(now, 3), "from": round(resume, 3),
                      "to": round(mix_end, 3), "what": "song part 2: one bar before Verse 3 to the end of the mix"})
        segments.append({"name": "song part 2 (one bar before Verse 3 to the end)", "start": now, "end": song2_at + mix_end})
        now = song2_at + mix_end
    # The end card runs as long as its cards take to read (config/credits.json's pace; scripts/build_facts.py times them:
    # production log 143); without that, the placeholder length.
    facts_p = REPO / "video/src/data/facts.json"
    end_s = (json.loads(facts_p.read_text()).get("endcard", {}).get("cards") or {}).get("total_s") if facts_p.exists() else None
    end_len = end_s or PLACEHOLDER["END"]
    add_shot("END", now, end_len, "end card", placeholder=not end_s)
    segments.append({"name": "end card" if end_s else "end card (placeholder length)", "start": now, "end": now + end_len})
    total = now + end_len
    # The end card's music: the piano cover the user chose on the review page (takes.json credits_piano; user, Nov 27:
    # "Chose a take"; production log 150), from the card's first frame, at the take's own level (about 3 dB under the
    # mix), faded out over the last 5 s if the take runs longer than the cards. Hard-linked under video/public/audio/.
    tk = REPO / "takes.json"
    piano = ((json.loads(tk.read_text()).get("sections", {}).get("credits_piano") or {}).get("chosen")
             if tk.exists() else None)
    if piano and end_s:
        src_path = REPO / "runs" / piano
        rel = f"audio/credits_piano_{Path(piano).parent.name}_{Path(piano).stem}.flac"
        link = REPO / "video/public" / rel
        if not link.exists() or link.stat().st_ino != src_path.stat().st_ino:
            link.unlink(missing_ok=True)
            os.link(src_path, link)
        plen = sf.info(src_path).duration
        audio.append({"src": rel, "at": round(now, 3), "from": 0.0, "to": round(min(end_len, plen), 3),
                      "what": f"the end card's piano: {piano}", "gain": 1.0,
                      "fade_out_s": 5.0 if plen > end_len else 0.0})

    # Captions: the lyric lines as written, at their heard times (scripts/transcribe_master.py lines.json).
    lines = ([ln for ln in json.loads((tr / "lines.json").read_text()) if ln["stem"] != "Spoken"]
             + [ln for ln in json.loads((trs / "lines.json").read_text()) if ln["stem"] == "Spoken"])
    captions = []
    for ln in lines:
        if "start" not in ln:
            continue
        m = ln["start"]
        at = (song1_at + m) if m < cut1 else (song2_at + m if m >= resume else None)
        if at is None:
            continue
        captions.append({"text": ln["text"], "start": round(at, 3), "end": round(at + (ln["end"] - ln["start"]), 3),
                         "stem": ln["stem"], "section": ln["section"], "differences": ln.get("differences")})

    grade = {}
    for s in shots:
        n = s["id"]
        grade[n] = "technicolor" if n in order2[order2.index("S28"):] else "bw"
    # V shots: the generated clip the user picked (config/picks.json "clips", e.g. "S07_s1201"), played in place of
    # the shot's card; None until picked. Production log 73.
    clip_picks = json.loads((REPO / "config/picks.json").read_text()).get("clips", {})
    for s in shots:
        if "V" in s["source"]:
            s["clip"] = clip_picks.get(s["id"])
            # the clip's length, so a shot longer than its clip can play it slowed to fit (S25 since S24 was cut)
            cp = REPO / "video/public/gen/clips" / f"{s['clip']}.mp4"
            if s["clip"] and cp.exists():
                s["clip_frames"] = int(subprocess.run(
                    ["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries",
                     "stream=nb_read_packets", "-of", "csv=p=0", str(cp)], capture_output=True, text=True).stdout.strip())
    # Rendered shots (user 2026-11-26: "Let's do some of these are as renders and/or Remotion to speed this up: S02, S14,
    # S15, S18, S38"): config/renders.json names each one's Blender render (renders/<id>/<run>/), encoded by
    # scripts/encode_render.sh to video/public/renders/<id>.mp4, played in place of the card or in the insert window.
    rp = REPO / "config/renders.json"
    renders = json.loads(rp.read_text())["shots"] if rp.exists() else {}
    for s in shots:
        if s["id"] in renders:
            s["render"] = {"src": f"renders/{s['id']}.mp4", "run": renders[s["id"]]}
            # A render made for a shot that now starts later plays from the frame that was on screen then, so it keeps
            # its sync with the words (S38, since S32 runs to "darling"; production log 155).
            rj = json.loads((REPO / renders[s["id"]] / "render.json").read_text()).get("timeline") or {}
            if rj.get("from_frame") is not None and s["from_frame"] - rj["from_frame"] > 1:
                s["render"]["trim"] = s["from_frame"] - rj["from_frame"]
                print(f"{s['id']}: its render starts {s['render']['trim']} frames in "
                      f"(made for frame {rj['from_frame']}, the shot now starts at {s['from_frame']})")
        for w in s.get("insert_windows", []):
            if w["id"] in renders:
                w["render"] = {"src": f"renders/{w['id']}.mp4", "run": renders[w["id"]]}
        # A shot played under another (S01, the probe band, under S03's countdown; user, Nov 27): with its render's note,
        # since the brief's row for it may not describe the render yet.
        u = s.get("underlay")
        if u and u["id"] in renders:
            note = json.loads((REPO / renders[u["id"]] / "render.json").read_text()).get("note", "")
            u["render"] = {"src": f"renders/{u['id']}.mp4", "run": renders[u["id"]], "note": note}
    # Real screen captures (config/captures.json; user, Nov 27: "Screen recording for S12 is in. You'll need to crop and
    # maybe pan it appropriately"): the synced encode, the crop keys and the censor bars, the bars' times as shot frames.
    # Camera footage ("kind": "camera": S09's three clips cut into one encode, S32's UPS synced by its beep; production
    # log 153) takes the same path.
    cpath = REPO / "config/captures.json"
    captures = json.loads(cpath.read_text())["shots"] if cpath.exists() else {}
    for s in shots:
        c = captures.get(s["id"])
        if c:
            r0 = c["sync"]["recording_s"]
            e0 = c.get("encode_start_s", r0)
            if c.get("frames") and c["frames"] != s["to_frame"] - s["from_frame"]:
                print(f"WARNING: {s['id']} runs {s['to_frame'] - s['from_frame']} frames; its encode "
                      f"({c['encode']}) was cut for {c['frames']}")
            s["capture"] = {"src": c["src"], "size": c["size"], "recording": c["recording"], "keys": c["keys"],
                            "kind": c.get("kind", "screen"),
                            "sync": {k: c["sync"][k] for k in ("recording_s", "master_s", "offset_s")},
                            # where each segment starts in the shot, and in the encode (frames from its start)
                            "segments": [{"f": g["f"], "trim": round((g["recording_s"] - e0) * fps)}
                                         for g in c.get("segments", [{"f": 0, "recording_s": r0}])],
                            "pointer": c.get("pointer"),
                            "mask": c.get("mask"),
                            "redact": [{"from": round((r["from_s"] - r0) * fps), "to": round((r["to_s"] - r0) * fps),
                                        "box": r["box"]} for r in c.get("redact", [])]}
    # the video is the 4:3 picture itself, 1440 x 1080, no pillarbox (user, Nov 27: "I want a 4:3 1080p video";
    # production log 144); it was 1920 x 1080 with the picture pillarboxed
    out = {"fps": fps, "width": 1440, "height": 1080, "duration_s": round(total, 3),
           "duration_frames": round(total * fps), "mix": args.mix, "mix_end_s": round(mix_end, 3),
           "interlude": args.with_interlude, "cut_after_door_mix_s": round(cut1, 3) if args.with_interlude else None,
           "resume_mix_s": round(resume, 3) if args.with_interlude else None, "bar_s": round(BAR_S, 4),
           "segments": [s | {"start": round(s["start"], 3), "end": round(s["end"], 3)} for s in segments],
           "shots": [s | {"grade": grade[s["id"]]} for s in shots], "audio": audio, "captions": captions,
           "placeholders_s": PLACEHOLDER, "opening": args.opening, "merged_shots": merged, "cabinets": cabinets,
           **({"transcript": args.transcript, "spoken_transcript": args.spoken_transcript} if args.spoken_transcript else {}),
           "notes": ["Shots marked placeholder have no footage yet; their lengths are guesses to be replaced.",
                     "Technicolor from S28 to the end (brief rev 86: Act 3 and its return to black-and-white were cut)."]}
    Path(REPO / args.out).parent.mkdir(parents=True, exist_ok=True)
    (REPO / args.out).write_text(json.dumps(out, indent=1))
    print(f"total {total:.1f} s ({total / 60:.2f} min); song {mix_end:.1f} s; "
          + (f"cut after 'door' at mix {cut1:.2f} s; resume at mix {resume:.2f} s; " if args.with_interlude else "no interlude; ")
          + f"{len(shots)} shots; {len(captions)} captions")
    for s in out["shots"]:
        print(f"  {s['id']:5} {s['start']:7.2f}-{s['end']:7.2f}  {s['end'] - s['start']:5.2f} s  {'PH ' if s['placeholder'] else '   '}"
              f"{s['source']:6} {s['segment']:20} {s['cue'][:44]}")


if __name__ == "__main__":
    main()
