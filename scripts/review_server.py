#!/usr/bin/env python3
"""Take-review page: one row per section, every take with player, waveform, seed, time and energy.

    scripts/review_server.py                 # http://<this machine>:8770/
    scripts/review_server.py --port 8770 --bind 127.0.0.1

The user's clicks are the only writer of takes.json (choose, reject, notes, more-takes and repaint requests).
Every click is also appended to takes.json's "history". The harness only reads takes.json. Old-box runs are
shown locked ("first output") and can't be chosen or rejected.

Stdlib only (plus the ffmpeg binary). Serves review/index.html, GET /api/state, POST /api/action and the audio
under runs/: /media/<take> is the take as generated (lossless FLAC); /preview/<take> is a 128 kbps AAC copy for
listening over a slow link, made by ffmpeg on first request and cached in review_cache/ (gitignored, outside the
run folders, keyed by the take's path, size and mtime). The page plays and draws waveforms from the preview by
default; its "Lossless" switch uses /media/ instead.
"""
import argparse
import datetime as dt
import hashlib
import json
import mimetypes
import os
import re
import subprocess
import sys
import threading
import tomllib
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
from gen import GENERATORS, SCORE_ID, generator_installed  # noqa: E402  (stdlib only; no models load)

LOCK = threading.Lock()
RUNNER_STATE = REPO / "runner_state.json"   # written by scripts/request_runner.py (gitignored)
mimetypes.add_type("audio/flac", ".flac")
mimetypes.add_type("audio/mp4", ".m4a")
mimetypes.add_type("text/plain", ".abc")   # YuE2 scores
CACHE = REPO / "review_cache"
PREVIEW_ARGS = ["-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart"]  # ffmpeg's native AAC encoder
ENCODERS = threading.BoundedSemaphore(4)   # the page asks for every waveform at once
FILE_LOCKS: dict = {}


def preview_of(src: Path) -> Path:
    """The 128 kbps AAC copy of src, transcoding it on first use. Never writes into the run folder."""
    st = src.stat()
    key = hashlib.sha256(f"{src}|{st.st_size}|{st.st_mtime_ns}|{PREVIEW_ARGS}".encode()).hexdigest()[:24]
    out = CACHE / f"{key}.m4a"
    with LOCK:
        flock = FILE_LOCKS.setdefault(key, threading.Lock())
    with flock:
        if not out.exists():
            CACHE.mkdir(exist_ok=True)
            tmp = out.with_suffix(f".tmp{threading.get_ident()}.m4a")
            with ENCODERS:
                subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(src), "-vn", *PREVIEW_ARGS,
                                str(tmp)], check=True, timeout=600)
            os.replace(tmp, out)
    return out


def now():
    return dt.datetime.now().astimezone().isoformat(timespec="seconds")


class State:
    def __init__(self, config, runs_dir):
        self.config = Path(config)
        self.runs = Path(runs_dir)
        self.takes_file = self.runs.parent / "takes.json" if self.runs.name == "runs" else self.runs / "takes.json"

    def load_takes(self):
        if self.takes_file.exists():
            return json.loads(self.takes_file.read_text())
        return {"version": 1, "sections": {}, "history": []}

    def save_takes(self, t):
        t["updated_at"] = now()
        tmp = self.takes_file.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(t, indent=2))
        os.replace(tmp, self.takes_file)

    def runs_for(self, box, section):
        d = self.runs / box / section
        out = []
        for rd in sorted(d.glob("*")) if d.exists() else []:
            rj = rd / "run.json"
            if not rj.exists():
                continue
            r = json.loads(rj.read_text())
            res = {}
            if (rd / "result.json").exists():
                res = json.loads((rd / "result.json").read_text())
            takes = []
            for t in r.get("takes") or res.get("takes") or []:
                if t.get("file"):
                    rel = f"{r['run_id']}/{t['file']}"
                    item = {"id": rel, "seed": t.get("seed"), "n": t.get("n"), "url": "/media/" + rel,
                            "preview_url": "/preview/" + rel}
                    if t.get("artifacts") and (rd / t["artifacts"] / "score.abc").exists():   # YuE2's written score
                        item["score_url"] = f"/media/{r['run_id']}/{t['artifacts']}/score.abc"
                        item["score"] = t.get("score")
                    if t.get("truncated") and any(t["truncated"].values()):
                        item["truncated"] = t["truncated"]
                    if t.get("audio_seconds"):
                        item["audio_seconds"] = t["audio_seconds"]
                    takes.append(item)
            scores = []
            for s in r.get("scores") or res.get("scores") or []:   # YuE2 score stage
                sid = f"{r['run_id']}/{s['dir']}"
                item = {"id": sid, "n": s.get("n"), "seed": s.get("seed"), "score": s.get("score"),
                        "nominal_seconds": s.get("nominal_seconds"), "measures": s.get("measures"),
                        "truncated": s.get("truncated"), "abc_tokens": s.get("abc_tokens"),
                        "abc_url": f"/media/{sid}/score.abc", "parent": s.get("parent"), "edit_note": s.get("edit_note"),
                        "error": s.get("inspect_error") or s.get("preview_error")}
                if s.get("preview"):
                    item["preview_url"] = f"/preview/{r['run_id']}/{s['preview']}"
                    item["preview_flac"] = f"/media/{r['run_id']}/{s['preview']}"
                scores.append(item)
            e = r.get("energy_generate") or r.get("energy_worker") or {}
            out.append({
                "run_id": r.get("run_id"), "kind": r.get("kind"), "status": r.get("status", "running"),
                "error": r.get("error"), "fulfills": r.get("fulfills"), "guard": r.get("guard"),
                "started": r.get("worker_started_at"), "wall_s": r.get("wall_s"), "generate_s": r.get("generate_s"),
                "gpu_wh": (e.get(f"gpu_{box}") or {}).get("energy_wh"),
                "gpu_peak_w": (e.get(f"gpu_{box}") or {}).get("peak_power_w"),
                "ups_wh": (e.get("ups") or {}).get("energy_wh"), "ups_peak_w": (e.get("ups") or {}).get("peak_power_w"),
                "ups_failed": (e.get("ups") or {}).get("failed_samples"),
                "model": (res.get("runtime") or {}).get("dit_model"), "takes": takes,
                "generator": r.get("generator", "acestep"), "scores": scores, "src_score": r.get("src_score"),
                "src_take": r.get("src_take"), "reference_take": r.get("reference_take"),
            })
        return out

    def snapshot(self):
        with open(self.config, "rb") as f:
            cfg = tomllib.load(f)
        sections = []
        for s in cfg["sections"]:
            lyrics = s.get("lyrics")
            if s.get("combines"):  # e.g. verse1_chorus: show its parts' tags and lyrics
                parts = [next(p for p in cfg["sections"] if p["id"] == c) for c in s["combines"]]
                lyrics = "\n\n".join(f"{p['tag']}\n{p['lyrics'].strip()}" for p in parts)
            sections.append({k: s.get(k) for k in ("id", "tag", "boxes", "note", "hold", "takes")} | {"lyrics": lyrics} | {
                "runs": {b: self.runs_for(b, s["id"]) for b in ("old", "new")}})
        runner = None
        if RUNNER_STATE.exists():
            try:
                runner = json.loads(RUNNER_STATE.read_text())
            except ValueError:
                runner = None
        gens = {k: {"label": v["label"], "installed": generator_installed(k)} for k, v in GENERATORS.items()}
        return {"title": cfg.get("title"), "takes_per_batch": cfg["takes"]["new"], "sections": sections,
                "generators": gens, "runner": runner, "choices": self.load_takes(), "now": now()}

    def check_score(self, score_id, section):
        if not SCORE_ID.fullmatch(score_id or "") or score_id.split("/")[1] != section:
            raise ValueError("bad score id for this section")
        if not (self.runs / score_id / "score.abc").exists():
            raise ValueError("score not found")

    def take_box(self, take_id):
        if not re.fullmatch(r"(old|new)/[a-z0-9_]+/[0-9-]+(-repaint|-render)?/take-\d+_seed-\d+\.\w+", take_id or ""):
            raise ValueError("bad take id")
        if not (self.runs / take_id).exists():
            raise ValueError("take not found")
        return take_id.split("/")[0]

    def act(self, a):
        section = a.get("section")
        with open(self.config, "rb") as f:
            ids = {s["id"] for s in tomllib.load(f)["sections"]}
        if section not in ids:
            raise ValueError("unknown section")
        with LOCK:
            t = self.load_takes()
            sec = t["sections"].setdefault(section, {"chosen": None, "rejected": [], "notes": {},
                                                     "more_takes": None, "repaints": []})
            kind = a.get("action")
            take = a.get("take")
            score = a.get("score")
            if kind in ("approve_score", "unapprove_score", "reject_score", "unreject_score", "score_note",
                        "request_edit", "request_render"):
                self.check_score(score, section)
                sc = sec.setdefault("scores", {"approved": [], "rejected": [], "notes": {}})
                sec.setdefault("edits", [])
                sec.setdefault("renders", [])
            if kind in ("choose", "reject", "unreject", "note", "repaint"):
                if self.take_box(take) != "new" or take.split("/")[1] != section:
                    raise ValueError("only new-box takes of this section can be chosen, rejected or repainted")
            if kind == "choose":
                sec["chosen"] = take
                if take in sec["rejected"]:
                    sec["rejected"].remove(take)
            elif kind == "unchoose":
                sec["chosen"] = None
            elif kind == "reject":
                if take not in sec["rejected"]:
                    sec["rejected"].append(take)
                if sec["chosen"] == take:
                    sec["chosen"] = None
            elif kind == "unreject":
                if take in sec["rejected"]:
                    sec["rejected"].remove(take)
            elif kind == "note":
                note = str(a.get("note", "")).strip()
                if note:
                    sec["notes"][take] = note
                else:
                    sec["notes"].pop(take, None)
            elif kind == "more_takes":
                count = int(a.get("count", 4))
                if not 1 <= count <= 8:
                    raise ValueError("count must be 1-8")
                generator = a.get("generator") or "acestep"
                if generator not in GENERATORS:
                    raise ValueError(f"unknown generator {generator!r}")
                if not generator_installed(generator):
                    raise ValueError(f"{GENERATORS[generator]['label']} is not installed on this machine")
                sec["more_takes"] = {"id": "mt-" + dt.datetime.now().strftime("%Y%m%d-%H%M%S"), "count": count,
                                     "generator": generator, "note": str(a.get("note", "")).strip(),
                                     "requested_at": now()}
            elif kind == "cancel_more_takes":
                sec["more_takes"] = None
            elif kind == "repaint":
                src_run = json.loads((self.runs / take).parent.joinpath("run.json").read_text())
                if src_run.get("generator", "acestep") != "acestep":
                    raise ValueError("only ACE-Step takes can be repainted (YuE2 has no repaint)")
                start, end = float(a["start"]), float(a["end"])
                if not 0 <= start < end:
                    raise ValueError("repaint needs 0 <= start < end (seconds)")
                note = str(a.get("note", "")).strip()
                if not note:
                    raise ValueError("a repaint needs a note saying what to fix")
                sec["repaints"].append({"id": "rp-" + dt.datetime.now().strftime("%Y%m%d-%H%M%S"), "take": take,
                                        "start": start, "end": end, "note": note, "count": 1,
                                        "requested_at": now()})
            elif kind == "cancel_repaint":
                sec["repaints"] = [r for r in sec["repaints"] if r["id"] != a.get("id")]
            # ---- YuE2 score stage: the user's approval comes before any audio is rendered from a score ----
            elif kind == "approve_score":
                if score not in sc["approved"]:
                    sc["approved"].append(score)
                if score in sc["rejected"]:
                    sc["rejected"].remove(score)
            elif kind == "unapprove_score":
                if any(r["score"] == score for r in sec["renders"]):
                    raise ValueError("this score already has a render request; cancel it first (renders stay)")
                if score in sc["approved"]:
                    sc["approved"].remove(score)
            elif kind == "reject_score":
                if score not in sc["rejected"]:
                    sc["rejected"].append(score)
                if score in sc["approved"]:
                    sc["approved"].remove(score)
            elif kind == "unreject_score":
                if score in sc["rejected"]:
                    sc["rejected"].remove(score)
            elif kind == "score_note":
                note = str(a.get("note", "")).strip()
                if note:
                    sc["notes"][score] = note
                else:
                    sc["notes"].pop(score, None)
            elif kind == "request_edit":
                note = str(a.get("note", "")).strip()
                if not note:
                    raise ValueError("an edit request needs a note saying what to change")
                sec["edits"].append({"id": "ed-" + dt.datetime.now().strftime("%Y%m%d-%H%M%S"), "score": score,
                                     "note": note, "requested_at": now()})
            elif kind == "cancel_edit":
                sec["edits"] = [e for e in sec.get("edits", []) if e["id"] != a.get("id")]
            elif kind == "request_render":
                if score not in sc["approved"]:
                    raise ValueError("approve the score first; audio is rendered only from an approved score")
                count = int(a.get("count", 4))
                if not 1 <= count <= 8:
                    raise ValueError("count must be 1-8")
                sec["renders"].append({"id": "rn-" + dt.datetime.now().strftime("%Y%m%d-%H%M%S"), "score": score,
                                       "count": count, "note": str(a.get("note", "")).strip(), "requested_at": now()})
            elif kind == "cancel_render":
                sec["renders"] = [r for r in sec.get("renders", []) if r["id"] != a.get("id")]
            else:
                raise ValueError(f"unknown action {kind!r}")
            t.setdefault("history", []).append({"at": now(), **{k: v for k, v in a.items() if v is not None}})
            self.save_takes(t)
            return t


class Handler(BaseHTTPRequestHandler):
    state: State = None

    def log_message(self, fmt, *args):
        sys.stderr.write(f"{now()} {self.address_string()} {fmt % args}\n")

    def _send(self, code, body, ctype="application/json"):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = unquote(urlparse(self.path).path)
        if path in ("/", "/index.html"):
            return self._send(200, (REPO / "review/index.html").read_bytes(), "text/html; charset=utf-8")
        if path == "/api/state":
            return self._send(200, self.state.snapshot())
        if path.startswith("/media/"):
            return self._media(path[len("/media/"):])
        if path.startswith("/preview/"):
            return self._media(path[len("/preview/"):], preview=True)
        self._send(404, {"error": "not found"})

    def _media(self, rel, preview=False):
        base = self.state.runs.resolve()
        f = (base / rel).resolve()
        if base not in f.parents or not f.is_file():
            return self._send(404, {"error": "not found"})
        if preview:
            try:
                f = preview_of(f)
            except (subprocess.SubprocessError, OSError) as e:
                return self._send(500, {"error": f"preview transcode failed: {e}"})
        size = f.stat().st_size
        ctype = mimetypes.guess_type(f.name)[0] or "application/octet-stream"
        if ctype.startswith("text/"):
            ctype += "; charset=utf-8"
        start, end = 0, size - 1
        rng = self.headers.get("Range")
        m = re.fullmatch(r"bytes=(\d*)-(\d*)", rng or "")
        if m and (m.group(1) or m.group(2)):
            if m.group(1):
                start = int(m.group(1))
                end = int(m.group(2)) if m.group(2) else size - 1
            else:
                start = max(0, size - int(m.group(2)))
            end = min(end, size - 1)
            self.send_response(HTTPStatus.PARTIAL_CONTENT)
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        else:
            self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Cache-Control", "private, max-age=86400")   # takes are never overwritten
        self.send_header("Content-Length", str(end - start + 1))
        self.end_headers()
        with open(f, "rb") as fh:
            fh.seek(start)
            left = end - start + 1
            while left > 0:
                chunk = fh.read(min(65536, left))
                if not chunk:
                    break
                try:
                    self.wfile.write(chunk)
                except (BrokenPipeError, ConnectionResetError):
                    return
                left -= len(chunk)

    def do_POST(self):
        if urlparse(self.path).path != "/api/action":
            return self._send(404, {"error": "not found"})
        try:
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
            t = self.state.act(body)
            self._send(200, {"ok": True, "choices": t})
        except (ValueError, KeyError, TypeError) as e:
            self._send(400, {"ok": False, "error": str(e)})


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default=str(REPO / "config/song.toml"))
    ap.add_argument("--runs-dir", default=str(REPO / "runs"))
    ap.add_argument("--bind", default="0.0.0.0")
    ap.add_argument("--port", type=int, default=8770)
    args = ap.parse_args()
    Handler.state = State(args.config, args.runs_dir)
    Path(args.runs_dir).mkdir(exist_ok=True)
    srv = ThreadingHTTPServer((args.bind, args.port), Handler)
    print(f"review page on http://{args.bind}:{args.port}/  (takes file: {Handler.state.takes_file})", flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
