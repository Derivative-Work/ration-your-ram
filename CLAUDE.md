# Ration Your RAM

A cheerful 1940s home-front jingle about rationing memory for the AI buildout, generated locally with ACE-Step on two real machines and cut as a wartime newsreel. Claude Code drives ACE-Step on both boxes, logs every run, trains the 970's restoration model and serves the take-review page. The human chooses every take, films the real footage, approves sources and reviews at each milestone gate (M0–M7).

**Start here:** the brief is the Claude Doc https://claude.ai/artifact/Gjo7H4ArV5h51aQLwTeiuK (read it with the docs tools, not a web fetch; plain-text mirror in `docs/brief.md`). The song draft is https://claude.ai/artifact/NavRmMuGwjqKkKvQ5xJmXH; the planning chat is captured in `docs/planning_chat/`. Then read the latest entries of `log/production_log.md` and `log/human_interventions.md`.

- **Machines:** this VM is the new box (RTX 5090). The old box is `kepler` (GTX 970) over SSH; one session here drives both. ACE-Step is `~/Code/ACE-Step-1.5` on each (setup: `docs/setup.md`). Never modify sibling projects in `~/Projects`.
- **Generation:** only through `scripts/gen.py`, from the one shared `config/song.toml`. Old box: one run per section, first output only, failures included; never retry, lower settings or work around an error unless the user says so (`--user-approved "<their words>"`). New box: one batch per section, more only on a request from the review page. Claude never chooses a take: choices come only from `takes.json`, written by `scripts/review_server.py`.
- **Logging:** every run logs both GPUs (nvidia-smi) and the UPS (`scripts/ups_log.py`, apcupsd on the VM host 192.168.122.1) into its run folder. Don't run anything on either GPU outside the harness without the same logging.
- **Logs:** `log/production_log.md` gets one entry per generation, training, render or analysis step. Every human action goes in `log/human_interventions.md`. Anything the generator changed (words sung differently, structure) goes in `log/ai_changes.md`.
- **Numbers:** every on-screen number comes from a run folder, a log or the sources file. No estimates, nothing hard-coded in graphics.
- **Assets:** never delete or overwrite a run folder, take or `takes.json`, rejected ones included. Superseded or mistaken files go to `archive/` with a log note.
- **Large files** (audio, video, weights) stay out of git; run `scripts/manifest.sh` after adding any. Run folders' JSON, CSV and logs are tracked.
- **Commits:** one git commit per logged step; push to `origin` (github.com/Derivative-Work/ration-your-ram). After changing anything kepler runs, `git pull` there (gen.py copies `config/song.toml` and `scripts/worker.py` and checks their hashes before each old-box run).
