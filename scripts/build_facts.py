#!/usr/bin/env python3
"""Every number the G scenes show, each with where it came from: video/src/data/facts.json.

    python3 scripts/build_facts.py

Brief: "Every on-screen number comes from a log or a cited source. No estimates, nothing hard-coded in graphics."
The scenes read only this file (and the receipt data scripts/receipt_render.mjs writes). Each fact carries "source".
Facts whose source still needs a link say so ("link needed"), for the M6 check.
"""
import csv
import glob
import json
import re
import subprocess
import tomllib
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
YUE = Path.home() / "Code/YuE"


def _chosen_takes():
    """Every chosen take in takes.json (written only by the review page; read here, never written), as run paths."""
    t = json.loads((REPO / "takes.json").read_text())
    return [v["chosen"] for v in t.get("sections", {}).values() if isinstance(v.get("chosen"), str)]


def main():
    facts = {}
    # S29/S31: the receipt (paid prices and date, as printed), and today's prices from config/prices.json.
    rc = json.loads((REPO / "video/src/data/receipt.json").read_text())
    pr = json.loads((REPO / "config/prices.json").read_text())
    facts["receipt"] = {"date": rc["date"]["value"], "source": "the user's Micro Center receipt (private/, redacted image "
                        "video/public/gen/receipt_redacted.png), read by scripts/receipt_render.mjs",
                        "lines": {k: {"label": v["label"], "description": v["description"], "paid": float(v["total"])}
                                  for k, v in rc["rows"].items()}}
    facts["prices_today"] = pr
    # S18a: YuE2's stated requirement, read from its README (the code we run).
    readme = (YUE / "README.md").read_text()
    m = re.search(r"NVIDIA GPU with (BF16) support and (\d+) GB VRAM", readme)
    import subprocess
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=YUE, capture_output=True, text=True).stdout.strip()
    facts["yue2_requirement"] = {"vram_gb": int(m.group(2)), "needs": m.group(1), "quote": m.group(0),
                                 "cite": "Source: YuE2 README (Quick start)",
                                 "source": f"YuE2 README, Quick start (~/Code/YuE, {commit[:40]}); "
                                           "https://github.com/multimodal-art-projection/YuE"}
    # S16/S18a/S36: the GTX 970, from the setup notes' measured table, and the bring-up log on bf16.
    setup = (REPO / "docs/setup.md").read_text()
    g = re.search(r"GTX 970, (\d+) GB \(([\d.]+) \+ ([\d.]+)\), sm_(\d)(\d)", setup)
    facts["gtx970"] = {"total_gb": int(g.group(1)), "fast_gb": float(g.group(2)), "slow_gb": float(g.group(3)),
                       "compute_capability": f"{g.group(4)}.{g.group(5)}", "bf16": False,
                       "cite": "Source: nvidia-smi on the GTX 970; production log",
                       "source": "docs/setup.md machine table (nvidia-smi on kepler); bf16: production log 7 "
                                 "('Pre-Ampere cards get fp16 because they have no bf16'); the 3.5 + 0.5 GB split "
                                 "needs a link in docs/sources.md"}
    # S38: the hoarder's drawer, the new box's memory in books the size of the 970's (production log 102). RAM from
    # the receipt's line, the card's memory from the setup notes' table.
    ram = re.search(r"(\d+)GB", rc["rows"]["ram"]["label"])
    vram = re.search(r"RTX 5090, (\d+) GB", setup)
    facts["newbox_memory"] = {"ram_gb": int(ram.group(1)), "vram_gb": int(vram.group(1)),
                              "book_gb": facts["gtx970"]["total_gb"],
                              "books": (int(ram.group(1)) + int(vram.group(1))) // facts["gtx970"]["total_gb"],
                              # S38's insert: the 5090's memory at the song render's peak (the take's run, log 56)
                              "song_peak_mib": json.loads((REPO / "runs/new/song/20261125-144622-render/run.json").read_text())
                                               ["energy_generate"]["gpu_new"]["peak_mem_mib"],
                              "bar_cite": "Source: nvidia-smi during the song's render; setup notes",
                              "source": "RAM: the receipt's line (video/src/data/receipt.json, "
                                        f"'{rc['rows']['ram']['label']}'); graphics card: docs/setup.md machine table "
                                        "('RTX 5090, 32 GB'); one book = the GTX 970's memory (facts gtx970)"}
    # S27b: every Act 2a batch (ACE-Step on the new box, all sections; user: "S27b: use every section"), the key it was
    # asked for and the key each take landed in (scripts/key_estimate.py), in the order they ran.
    batches = []
    act2a = []
    for rd in glob.glob(str(REPO / "runs/new/*/2026*")):
        rd = Path(rd)
        if not (rd / "run.json").exists():
            continue
        if json.loads((rd / "run.json").read_text()).get("generator", "acestep") != "acestep":
            continue
        act2a.append(rd)
    for rd in sorted(act2a, key=lambda r: r.name):
        cfg = tomllib.loads((rd / "config.toml").read_text())
        asked = (dict(cfg["settings"]) | dict(cfg.get("box_settings", {}).get("new", {}))).get("keyscale")
        landed = [json.loads(Path(f).read_text())["key"] for f in sorted(rd.glob("key_*.json"))]
        if landed:
            batches.append({"run": str(rd.relative_to(REPO / "runs")), "section": rd.parent.name, "asked": asked,
                            "landed": landed})
    facts["act2a_keys"] = {"batches": batches, "takes": sum(len(b["landed"]) for b in batches),
                           "chosen": sum(1 for b in batches for c in _chosen_takes() if c.startswith(b["run"] + "/")),
                           "note": "Gb major and F# major are the same key",
                           "cite": "Source: key estimates of every Act 2a take",
                           "source": "runs/new/<section>/*/key_*.json (scripts/key_estimate.py) and each run's config.toml; "
                                     "takes.json for choices; production log 23-47"}
    # S10: the GTX 970's memory over its one finished run (the intro, ACE-Step, production log 19), from nvidia-smi.
    run = REPO / "runs/old/intro/20261105-105703"
    rows = list(csv.reader(open(run / "gpu_old.csv")))[1:]
    mem = [int(r[2].split()[0]) for r in rows if "MiB" in r[2]]
    step = max(1, len(mem) // 80)
    rj = json.loads((run / "run.json").read_text())
    facts["old_intro_memory"] = {"mib": mem[::step], "peak_mib": max(mem), "total_mib": facts["gtx970"]["total_gb"] * 1024,
                                 "fast_mib": int(facts["gtx970"]["fast_gb"] * 1024), "wall_s": rj["wall_s"],
                                 "cite": "Source: nvidia-smi on the GTX 970, its intro run",
                                 "source": f"{run.relative_to(REPO)}/gpu_old.csv, one sample a second ({len(mem)})"}
    # S24: each box's time for the song it made, from the run folders. Old box: its intro (the only song it ever made).
    # New box: the score batch of the song, then the render of version A (four takes).
    def dur(f):
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                             capture_output=True, text=True).stdout
        return float(out)
    old_audio = sum(dur(f) for f in run.glob("take-*.flac"))
    sc = json.loads((REPO / "runs/new/song/20261125-101103/run.json").read_text())
    rd = json.loads((REPO / "runs/new/song/20261125-144622-render/run.json").read_text())
    new_audio = [round(dur(f), 2) for f in sorted((REPO / "runs/new/song/20261125-144622-render").glob("take-*.flac"))]
    facts["box_times"] = {
        "old": {"model": "ACE-Step", "made": "the intro", "takes": len(list(run.glob("take-*.flac"))),
                "audio_s": round(old_audio, 2), "wall_s": rj["wall_s"],
                "per_audio_s": round(rj["wall_s"] / old_audio, 2), "run": str(run.relative_to(REPO))},
        "new": {"model": "YuE2", "made": "the whole song", "scores": len(sc["seeds"]), "score_wall_s": sc["wall_s"],
                "takes": len(new_audio), "audio_s": new_audio, "render_wall_s": rd["wall_s"],
                "wall_s": round(sc["wall_s"] + rd["wall_s"], 2),
                "per_audio_s": round((sc["wall_s"] + rd["wall_s"]) / sum(new_audio), 2),
                "runs": ["runs/new/song/20261125-101103", "runs/new/song/20261125-144622-render"]},
        "cite": "Source: the run folders (wall-clock time of each run)",
        "note": "per_audio_s: seconds of wall-clock per second of music made"}
    # S40: the tag's two wattages, from the runs config/song.toml [placeholders] names (docs/sources.md).
    w1 = json.loads((REPO / "runs/new/song_take/20261105-212402/run.json").read_text())["energy_generate"]["ups"]["peak_power_w"]
    w2 = json.loads((REPO / "runs_aux/postfilter-970/20261105-050529/run.json").read_text())["energy"]["gpu_old"]["peak_power_w"]
    # S40, the tag without Act 3 (production log 98): its shortage date, from config/song.toml [placeholders] SINCE
    # (spoken in words; shown as "FALL 2025"). old_w is kept for the record; the tag no longer says it.
    since = tomllib.loads((REPO / "config/song.toml").read_text())["placeholders"]["SINCE"]
    units = {"twenty": 20, "thirty": 30, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
             "eight": 8, "nine": 9}
    m = re.match(r"the (\w+) of twenty (\w+)-(\w+)$", since["value"])
    facts["tag_since"] = {"spoken": since["value"],
                          "shown": f"{m.group(1).upper()} {2000 + units[m.group(2)] + units[m.group(3)]}",
                          "source": since["source"]}
    # S40: the tag's price date, from config/song.toml [placeholders] DATE (production log 138: "November twenty
    # twenty-six", shown as "NOVEMBER 2026"). The typed line uses it only once the mix's tag says it (Scenes2.jsx).
    date = tomllib.loads((REPO / "config/song.toml").read_text())["placeholders"]["DATE"]
    md = re.match(r"(\w+) twenty (\w+)-(\w+)$", date["value"])
    facts["tag_date"] = {"spoken": date["value"],
                         "shown": f"{md.group(1).upper()} {2000 + units[md.group(2)] + units[md.group(3)]}" if md else None,
                         "source": date["source"]}
    facts["tag_watts"] = {"new_w": w1, "old_w": w2, "cite": "Source: the UPS on the new box; the sources file",
                          "source": "runs/new/song_take/20261105-212402/run.json (UPS peak); "
                                    "runs_aux/postfilter-970/20261105-050529/run.json (GPU peak)"}
    # S08, S26, S27, S40: claims and prices that wait on sources or on the user.
    facts["claims"] = json.loads((REPO / "config/claims.json").read_text())
    # S27c: version A of score 1, the score the song was rendered from, and its size (the cover's "price").
    score = REPO / "runs/new/song/20261125-135443-edit/score-1_seed-435847401/score.abc"
    facts["score"] = {"abc": score.read_text(), "bytes": score.stat().st_size, "path": str(score.relative_to(REPO)),
                      "cite": "The real score: YuE2's score 1, version A"}
    # END card (brief, "End card"): the logs' entry titles, each box's totals, the disclosure's counts, and where every
    # on-screen claim's source stands. Times are wall clock; energy is each run's GPU over the whole worker run
    # (run.json energy_worker), except Act 2a's, which is the brief's figure (GPU during generation, energy_generate).
    def total(dirs, box):
        done = [json.loads((d / "run.json").read_text()) for d in dirs]
        done = [j for j in done if j.get("wall_s") is not None]   # score edits run no worker and no GPU
        return {"runs": len(done), "failed": sum(j.get("status") != "ok" for j in done),
                "wall_s": round(sum(j["wall_s"] for j in done), 2),
                "gpu_wh": round(sum(j["energy_worker"][f"gpu_{box}"]["energy_wh"] for j in done), 3),
                "run_dirs": sorted(str(d.relative_to(REPO)) for d in dirs)}
    new_runs = [p.parent for p in sorted(REPO.glob("runs/new/*/2026*/run.json"))]
    gen_of = {d: json.loads((d / "run.json").read_text()).get("generator", "acestep") for d in new_runs}
    takes_json = json.loads((REPO / "takes.json").read_text())
    scores = sorted(REPO.glob("runs/new/song/*/score-*/score.abc"))
    plog = (REPO / "log/production_log.md").read_text()
    # docs/sources.md, the public list the creator checked on Nov 28 (production log 160): one table row per claim,
    # | Claim | Where | Source | What it says |. A row is pending if it still says it needs a link or an approval.
    sources_md = (REPO / "docs/sources.md").read_text()
    claims = []
    for line in sources_md.splitlines():
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", line.strip())[1:-1]]
        if len(cells) != 4 or cells[0] in ("Claim", "---"):
            continue
        pending = re.search(r"needs (a )?link|needs a source|waits on a source|needs (your|the user's) approval", line, re.I)
        claims.append({"what": cells[0], "status": "link to come" if pending else "sourced"})
    facts["endcard"] = {
        "log_titles": re.findall(r"^## (\d+\. .+)$", plog, re.M),
        "old_box": total([p.parent for p in sorted(REPO.glob("runs/old/*/2026*/run.json"))], "old")
                   | {"what": "GTX 970 · ACE-Step: the intro (its only song output, not in the final mix)"},
        "act3_run": None,   # the 970's Act 3 run: to come
        "yue2": total([d for d in new_runs if gen_of[d] == "yue2"], "new") | {"what": "RTX 5090 · YuE2: the song"},
        "announcer": total([d for d in new_runs if gen_of[d] == "qwen3tts"], "new")
                     | {"what": "RTX 5090 · Qwen3-TTS: the announcer"},
        "act2a": {"batches": len(facts["act2a_keys"]["batches"]), "takes": facts["act2a_keys"]["takes"],
                  "chosen": facts["act2a_keys"]["chosen"],
                  "gpu_wh_generate": round(sum(json.loads((d / "run.json").read_text())["energy_generate"]["gpu_new"]
                                               ["energy_wh"] for d in new_runs if gen_of[d] == "acestep"), 1)},
        "counts": {"music_takes": sum(1 for _ in REPO.glob("runs/new/*/2026*/take-*.flac")),
                   "voice_takes": sum(1 for _ in REPO.glob("runs/new/vo_*/2026*/take-*.wav")),
                   "scores": len(scores), "score_edits": sum("-edit/" in str(s) for s in scores),
                   "scores_approved": len(takes_json["sections"]["song"].get("scores", {}).get("approved", [])),
                   "chosen": sum(1 for v in takes_json["sections"].values() if isinstance(v.get("chosen"), str))},
        "claims": claims,
        "source": "production_log.md (titles); run folders' run.json (totals); takes.json and the run folders (counts); "
                  "docs/sources.md (each claim's status)"}
    facts["endcard"]["power"] = power_slide()
    facts["endcard"]["cards"] = end_cards(facts, claims)
    out = REPO / "video/src/data/facts.json"
    out.write_text(json.dumps(facts, indent=1))
    print(f"{out.relative_to(REPO)}: {', '.join(facts)}; {len(batches)} key batches")


# ---- The end card (config/credits.json; production log 143). The power slide (user, Nov 27: "keep the power slide up
# to date, with a full total at the bottom. Frame the energy total as something like \"[x] kWh of wind energy = [y]
# BTU not heated via natural gas\""): every logged run (gen.py's runs/, the bring-up's runs_bringup/, logged.py's
# runs_aux/; not the dry runs or the harness tests), by what it was for. Energy over each run is what the meters saw:
# the new box at the wall (its UPS; it covers the new box only) plus the old box's GPU (nvidia-smi; it has no meter).
BTU_PER_KWH = 3412   # EIA, "Electricity: 1 kilowatthour=3,412 Btu" (docs/sources.md, END, the power slide)
ACT3 = ("m2-", "m8y", "audition-sweeps", "postfilter", "piano-postfilter", "nvidia-smi-training")


def _power_row(path, run):
    label, box = run.get("label") or "", run["box"]
    gen = run.get("generator", "acestep")
    if path.startswith(("runs/old/", "runs_bringup/old/")) or label.startswith(("diag-nan", "q8")):
        return "old"
    if label.startswith(ACT3):
        return "act3"
    if label.startswith(("render-",)):
        return "renders"
    if label.startswith(("stills-", "clips-")):
        return "video"
    if gen == "qwen3tts":
        return "voice"
    if gen == "yue2" or label.startswith(("yue2-", "stems-")):
        return "song"
    if path.startswith(("runs/new/", "runs_bringup/new/")) or label == "ref-audio-test":
        return "act2a"
    return "checks"


def power_slide():
    invalid = {k: v for k, v in json.loads((REPO / "config/credits.json").read_text())["power"].get("invalid_energy", {}).items()
               if not k.startswith("_")}
    rows, skipped = {}, []
    for pat in ("runs/*/*/*/run.json", "runs_bringup/**/run.json", "runs_aux/*/*/run.json"):
        for f in sorted(REPO.glob(pat)):
            run = json.loads(f.read_text())
            e = run.get("energy_worker") or run.get("energy")
            if not e:
                continue   # a score edit: no worker, no GPU
            path = str(f.relative_to(REPO))
            key = _power_row(path, run)
            r = rows.setdefault(key, {"runs": 0, "wall_s": 0.0, "ups_wh": 0.0, "gpu_old_wh": 0.0, "ups_failed": 0})
            r["runs"] += 1
            r["wall_s"] += run.get("wall_s") or 0
            if str(f.parent.relative_to(REPO)) in invalid:
                skipped.append({"run": str(f.parent.relative_to(REPO)), "row": key, "why": invalid[str(f.parent.relative_to(REPO))]})
                continue   # its readings don't measure the run (config/credits.json, power.invalid_energy)
            ups = e.get("ups") or {}
            r["ups_wh"] += ups.get("energy_wh") or 0
            r["ups_failed"] += ups.get("failed_samples") or 0
            r["gpu_old_wh"] += (e.get("gpu_old") or {}).get("energy_wh") or 0
    for r in rows.values():
        r["wh"] = round(r["ups_wh"] + r["gpu_old_wh"], 1)
        for k in ("wall_s", "ups_wh", "gpu_old_wh"):
            r[k] = round(r[k], 1)
    tot = {k: round(sum(r[k] for r in rows.values()), 1) for k in ("runs", "wall_s", "ups_wh", "gpu_old_wh", "wh")}
    tot["runs"] = int(tot["runs"])
    kwh = tot["wh"] / 1000
    return {"rows": rows, "total": tot, "kwh": round(kwh, 1), "btu": int(round(kwh * BTU_PER_KWH, -2)),
            "btu_per_kwh": BTU_PER_KWH, "energy_not_counted": skipped,
            "source": "every run.json under runs/, runs_bringup/ and runs_aux/ (energy_worker or energy: ups + gpu_old); "
                      "EIA, https://www.eia.gov/energyexplained/units-and-calculators/british-thermal-units.php"}


def _words(text):
    return len(re.findall(r"\S+", text))


def end_cards(facts, claims):
    """The end card's text with its placeholders filled, each card's reading time, and a check that every source
    line rests on items of docs/sources.md that have their links."""
    cfg = json.loads((REPO / "config/credits.json").read_text())
    pace = cfg["pace"]
    e, pw = facts["endcard"], facts["endcard"]["power"]
    hi = (REPO / "log/human_interventions.md").read_text()
    counts = e["counts"] | {"takes": e["counts"]["music_takes"] + e["counts"]["voice_takes"]}
    fill = {"repo": cfg["repo"], "interventions": len(re.findall(r"^- \*\*", hi, re.M)),
            "act2a_takes": e["act2a"]["takes"], "kwh": f"{pw['kwh']:.1f}", "btu": f"{pw['btu']:,}"} | counts
    f = lambda t: t.format(**fill)
    status = {c["what"]: c["status"] for c in claims}
    used = set()
    src = []
    for ln in cfg["sources"]["lines"]:
        # each ref names a row of docs/sources.md by the start of its Claim cell, and must name exactly one
        rows = {r: [w for w in status if w.startswith(r)] for r in ln["refs"]}
        bad = {r: m for r, m in rows.items() if len(m) != 1}
        if bad:
            raise SystemExit(f"config/credits.json: source line {ln['claim']!r} refs match no row, or several, in "
                             f"docs/sources.md: {bad}")
        hits = [m[0] for m in rows.values()]
        used.update(hits)
        src.append({"claim": ln["claim"], "source": ln["source"],
                    "status": "sourced" if all(status[h] == "sourced" for h in hits) else "link to come"})
    unlisted = [c for c in status if c not in used]
    if unlisted:
        print("NOTE: sources.md items no source line covers:", unlisted)

    def hold(words, wpm):   # the reading time, then scaled (a third since Nov 28: pause to read; production log 170)
        return round(max(pace["min_s"], words / wpm * 60 + pace["find_s"]) * pace.get("scale", 1), 1)
    p = cfg["power"]
    rows = [{"key": r["key"], "what": f(r["what"])} for r in p["rows"] if r["key"] in pw["rows"]]
    power_words = _words(" ".join([p["title"], *p["columns"], *(r["what"] + " 0 0:00 0.00" for r in rows),
                                   p["total_label"], "0 0:00 0.00", f(p["headline"]), p["note"]]))
    disc = [f(x) for x in cfg["disclosure"]["lines"]]
    credits = [[a, f(b)] for a, b in cfg["credits"]["lines"]]
    cards = [
        {"part": "power", "title": p["title"], "columns": p["columns"], "rows": rows, "total_label": p["total_label"],
         "headline": f(p["headline"]), "note": p["note"], "words": power_words, "s": hold(power_words, pace["list_wpm"])},
        {"part": "disclosure", "title": cfg["disclosure"]["title"], "lines": disc,
         "words": _words(" ".join([cfg["disclosure"]["title"], *disc]))},
        {"part": "sources", "title": cfg["sources"]["title"], "lines": src, "footer": f(cfg["sources"]["footer"]),
         "words": _words(" ".join([cfg["sources"]["title"], *(l["claim"] + " " + l["source"] for l in src), f(cfg["sources"]["footer"])]))},
        {"part": "credits", "label": cfg["credits"]["label"], "title": cfg["credits"]["title"], "lines": credits,
         "words": _words(" ".join([cfg["credits"]["label"], cfg["credits"]["title"], *(a + " " + b for a, b in credits)]))},
        # the series title with its socials (user, Nov 27: "On the "Derivative Work" slide, also put socials:
        # youtube.com/@DerivativeWork", then "github.com/Derivative-Work"; production log 157)
        {"part": "title", "title": cfg["series"], "socials": cfg.get("socials", []),
         "words": _words(" ".join([cfg["series"], *cfg.get("socials", [])]))},
    ]
    for c in cards[1:]:
        c["s"] = hold(c["words"], pace["prose_wpm"] if c["part"] == "disclosure" else pace["list_wpm"])
    t = 0.0
    for c in cards:
        c["at_s"] = round(t, 1)
        t += c["s"]
    return {"cards": cards, "total_s": round(t, 1), "pace": pace, "fill": fill,
            "source": "config/credits.json; docs/sources.md (each source line's items); log/human_interventions.md (the count)"}


if __name__ == "__main__":
    main()
