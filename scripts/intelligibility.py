#!/usr/bin/env python3
"""Can the words be heard? Transcribe takes with faster-whisper and score them against the section's lyrics.

Runs on the CPU (int8), so it touches neither GPU. No initial prompt: the lyrics are never shown to Whisper, so
they can't bias what it hears. The score is word error rate (WER) after lowercasing and stripping punctuation.
Also scores span_wer: the best WER against any contiguous run of heard words (reference length +/- 3), so a
line sung twice, or Whisper's habit of adding "Thank you." in silence, doesn't count against an audible line.
This is a filter for the user, not a take choice: takes.json stays the review page's.

    .venv/bin/python -I scripts/intelligibility.py RUN_DIR [RUN_DIR ...]   [--model large-v3]

Writes RUN_DIR/whisper_<take stem>.json (never overwrites an existing one) and prints one line per take.
"""
import argparse
import json
import re
import sys
import tomllib
from pathlib import Path

import jiwer
import librosa
from faster_whisper import WhisperModel, __version__

REPO = Path(__file__).resolve().parent.parent


def norm(s):
    return " ".join(re.sub(r"[^a-z0-9' ]+", " ", s.lower().replace("’", "'")).split())


def span_wer(ref, hyp):
    r, h = norm(ref).split(), norm(hyp).split()
    if not h:
        return 1.0
    best = 1.0
    for n in range(max(1, len(r) - 3), len(r) + 4):
        for i in range(0, max(1, len(h) - n + 1)):
            best = min(best, jiwer.wer(" ".join(r), " ".join(h[i:i + n])))
    return round(best, 3)


def section_text(cfg_path, section_id):
    """The words as given to the generator: tags dropped, placeholders filled (scripts/worker.py build_lyrics)."""
    sys.path.insert(0, str(REPO / "scripts"))
    from worker import build_lyrics
    cfg = tomllib.load(open(cfg_path, "rb"))
    sec = next(s for s in cfg["sections"] if s["id"] == section_id)
    return " ".join(l for l in build_lyrics(cfg, sec).splitlines() if l.strip() and not l.strip().startswith("["))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="+")
    ap.add_argument("--model", default="large-v3")
    args = ap.parse_args()
    model = WhisperModel(args.model, device="cpu", compute_type="int8", cpu_threads=16)
    rc = 0
    for rd in map(Path, args.runs):
        run = json.loads((rd / "run.json").read_text())
        res = json.loads((rd / "result.json").read_text()) if (rd / "result.json").exists() else {}
        if (res.get("request") or {}).get("lyrics"):   # YuE2: the lyrics this run was actually given
            ref = " ".join(l for l in res["request"]["lyrics"].splitlines() if l.strip() and not l.strip().startswith("["))
        else:
            ref = section_text(rd / "config.toml", run["section"])
        for t in run.get("takes", []):
            out = rd / f"whisper_{Path(t['file']).stem}.json"
            if out.exists():
                res = json.loads(out.read_text())
            else:
                # Decoded here: faster-whisper's own decoder can break on the installed PyAV.
                audio, _ = librosa.load(rd / t["file"], sr=16000, mono=True)
                segs, info = model.transcribe(audio, language="en", beam_size=5, word_timestamps=True,
                                              vad_filter=False, condition_on_previous_text=False, temperature=0.0)
                segs = [{"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip(),
                         "no_speech_prob": round(s.no_speech_prob, 3), "avg_logprob": round(s.avg_logprob, 3),
                         "words": [{"w": w.word.strip(), "start": round(w.start, 2), "end": round(w.end, 2),
                                    "p": round(w.probability, 3)} for w in s.words]} for s in segs]
                hyp = " ".join(s["text"] for s in segs)
                res = {"model": args.model, "faster_whisper": __version__, "device": "cpu int8", "prompt": None,
                       "take": t["file"], "reference": ref, "hypothesis": hyp,
                       "wer": round(jiwer.wer(norm(ref), norm(hyp) or "<none>"), 3), "segments": segs}
                out.write_text(json.dumps(res, indent=1))
            res.setdefault("span_wer", span_wer(ref, res["hypothesis"]))
            out.write_text(json.dumps(res, indent=1))
            print(f"{rd.relative_to(REPO) if rd.is_absolute() else rd}  {t['file']}  WER {res['wer']:.2f}  span {res['span_wer']:.2f}  "
                  f"heard: {res['hypothesis']!r}", flush=True)
    sys.exit(rc)


if __name__ == "__main__":
    main()
