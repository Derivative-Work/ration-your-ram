#!/usr/bin/env python3
"""Pipeline step 4-5 (brief): transcribe the master's vocal stems and line each lyric line up with the audio.

    .venv/bin/python -I scripts/transcribe_master.py --mix-dir audio/mix/<mix> --out timing/<mix>

faster-whisper large-v3 on the CPU (int8), no prompt (the lyrics are never shown to it), word timestamps, run on the
user's clean stems: Sung (the YuE2 vocal) and Spoken (the voice-overs). Each lyric line, from config/song.toml (the
lyrics the song and the voice-overs were made from), is aligned to the heard words with difflib on normalized words,
giving the line's start and end in master time and the words heard differently. Writes, never overwriting:
  whisper_<stem>.json  the raw transcription
  lines.json           one entry per lyric line: section, text, heard, start, end, differences
Captions follow the master as sung: a difference here is either the singer's (log it in log/ai_changes.md) or
Whisper's mishearing; the user decides which by ear.
"""
import argparse
import difflib
import json
import re
import sys
import tomllib
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
from worker import build_lyrics  # noqa: E402

NUM = {"828": "eight hundred twenty eight", "174": "a hundred seventy four", "25th": "twenty fifth",
       "1944": "nineteen forty four", "2030": "twenty thirty", "32": "thirty two", "12": "twelve", "70": "seventy",
       "24": "twenty four", "2025": "twenty twenty five", "ddr4": "ddr four", "ddr": "ddr"}


def norm_words(s):
    s = s.lower().replace("’", "'").replace("-", " ")
    out = []
    for w in re.sub(r"[^a-z0-9' ]+", " ", s).split():
        out += NUM.get(w, w).split()
    return out


def passages(audio, sr=16000, thr_db=-45.0, gap_s=1.5, pad_s=0.3):
    """(start, end) seconds of each stretch where the stem is above thr_db (50 ms frames), gaps under gap_s merged."""
    import numpy as np
    hop = int(0.05 * sr)
    n = len(audio) // hop
    db = 10 * np.log10(np.mean(audio[: n * hop].reshape(n, hop) ** 2, axis=1) + 1e-20)
    on = np.where(db > thr_db)[0]
    out = []
    for i in on:
        t0, t1 = i * 0.05, (i + 1) * 0.05
        if out and t0 - out[-1][1] < gap_s:
            out[-1][1] = t1
        else:
            out.append([t0, t1])
    return [(max(0.0, a - pad_s), min(len(audio) / sr, b + pad_s)) for a, b in out]


def transcribe(model, path, by_passage=False):
    """by_passage (the Spoken stem): each voice-over transcribed on its own, so a 30 s window edge can't swallow its
    first words (production log 104: over the new mix, Whisper heard the tag's first 3.3 s as "Thank you.")."""
    import librosa
    audio, _ = librosa.load(path, sr=16000, mono=True)
    clips = passages(audio) if by_passage else [(0.0, len(audio) / 16000)]
    words = []
    out = []
    for c0, c1 in clips:
        segs, info = model.transcribe(audio[int(c0 * 16000):int(c1 * 16000)], language="en", beam_size=5,
                                      word_timestamps=True, vad_filter=False, condition_on_previous_text=False,
                                      temperature=0.0)
        for s in segs:
            ws = [{"w": w.word.strip(), "start": round(c0 + w.start, 2), "end": round(c0 + w.end, 2),
                   "p": round(w.probability, 3)} for w in s.words]
            out.append({"start": round(c0 + s.start, 2), "end": round(c0 + s.end, 2), "text": s.text.strip(), "words": ws})
            words += ws
    return out, words


def align(lines, words):
    """lines: [(section, text)]; words: Whisper words. Returns per-line timing from difflib matches."""
    heard = []
    for i, w in enumerate(words):
        for t in norm_words(w["w"]):
            heard.append((t, i))
    ref = []
    for li, (_, text) in enumerate(lines):
        for t in norm_words(text):
            ref.append((t, li))
    sm = difflib.SequenceMatcher(a=[t for t, _ in ref], b=[t for t, _ in heard], autojunk=False)
    match_of = {}
    for a, b, n in sm.get_matching_blocks():
        for k in range(n):
            match_of[a + k] = b + k
    result = []
    for li, (sec, text) in enumerate(lines):
        idx = [k for k, (_, l) in enumerate(ref) if l == li]
        hits = [match_of[k] for k in idx if k in match_of]
        entry = {"section": sec, "text": text, "words": len(idx), "matched": len(hits)}
        if hits:
            w0, w1 = heard[min(hits)][1], heard[max(hits)][1]
            entry.update(start=words[w0]["start"], end=words[w1]["end"],
                         heard=" ".join(w["w"] for w in words[w0:w1 + 1]))
            got = norm_words(entry["heard"])
            want = norm_words(text)
            entry["differences"] = [f"{op}: {' '.join(want[i1:i2])!r} -> {' '.join(got[j1:j2])!r}"
                                    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(a=want, b=got).get_opcodes()
                                    if op != "equal"]
        result.append(entry)
    return result


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mix-dir", required=True)
    ap.add_argument("--out", required=True)
    # Verse 4A left the master on Nov 26 with Act 3 (production log 104); the rough mix of Nov 25 still has it
    # (--sung ... verse4a ... to transcribe that one again).
    ap.add_argument("--sung", nargs="+", default=["verse1", "chorus", "verse2", "verse3", "verse3b", "bridge", "final_chorus"])
    ap.add_argument("--spoken", nargs="+", default=["vo_intro", "vo_tag"])
    args = ap.parse_args()
    out = REPO / args.out
    out.mkdir(parents=True, exist_ok=False)
    cfg = tomllib.loads((REPO / "config/song.toml").read_text())
    secs = {s["id"]: s for s in cfg["sections"]}

    def section_lines(sid):
        return [(sid, l.strip()) for l in build_lyrics(cfg, secs[sid]).splitlines() if l.strip() and not l.strip().startswith("[")]

    from faster_whisper import WhisperModel, __version__
    model = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=16)
    allres = []
    for stem, sids in (("Sung", args.sung), ("Spoken", args.spoken)):
        path = REPO / args.mix_dir / "stems" / f"{stem}.aif"
        segs, words = transcribe(model, path, by_passage=(stem == "Spoken"))
        (out / f"whisper_{stem}.json").write_text(json.dumps({"stem": str(path.relative_to(REPO)), "model": "large-v3",
                                                             "faster_whisper": __version__, "prompt": None,
                                                             "by_passage": stem == "Spoken",
                                                             "segments": segs}, indent=1))
        lines = [l for sid in sids for l in section_lines(sid)]
        for e in align(lines, words):
            e["stem"] = stem
            allres.append(e)
        print(stem, len(words), "words heard", flush=True)
    (out / "lines.json").write_text(json.dumps(allres, indent=1))
    for e in allres:
        d = "; ".join(e.get("differences") or []) or "-"
        print(f"{e['stem']:6} {e['section']:12} {e.get('start', '?'):>7} {e.get('end', '?'):>7}  {e['matched']}/{e['words']}  {e['text'][:48]:48}  {d[:90]}")


if __name__ == "__main__":
    main()
