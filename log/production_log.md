# Production log

Append-only. One entry per generation, training, render or analysis step.

## 1. 2026-11-04 — Brief, UPS logger, machine setup

- Read the brief (rev 17) with the docs tools; mirrored to `docs/brief.md` (`scripts/doc_to_md.py`, from `../not-yet`).
- `scripts/ups_log.py`: the APC UPS hangs off the VM host, not the VM (the VM's only USB HID device is the QEMU tablet), so it reads apcupsd's NIS over the network. First real reading 22:48: ONLINE, 19 % load = 171 W of 900 W nominal, 119 V in, battery 100 %. LOADPCT is whole percent, so power steps by 9 W; this UPS reports no output voltage.
- New box: ACE-Step `ca1e85f`, torch 2.10.0+cu128 (unchanged). Added `acestep-v15-xl-turbo` and `acestep-v15-xl-sft` (`acestep-download --skip-main -m …`).
- Old box (`kepler`): uv, ACE-Step `ca1e85f`, Python 3.12, torch 2.14.1+cu126 / torchvision 0.29.1 / torchaudio 2.11.0, setuptools 80.9.0 (details and why in `docs/setup.md`). `get_arch_list()` starts at sm_50. Checkpoints (2B turbo, LM 1.7B, Qwen3 embedding, VAE) rsynced from the new box; 26 files md5-identical.
- torchao 0.16 skips its C++ extensions on torch 2.14. Checked that this isn't a spurious failure source: on the 970, ACE-Step's own `_build_quantization_config("w8a8_dynamic")` and `"int8_weight_only"` quantize a toy 2-layer MLP and run (fp16 and fp32, relative error 0.012 / 0.006). No song was generated.
- Clocks: both NTP-synced, America/New_York; measured offset within SSH round-trip noise.

## 2. 2026-11-04 — Planning chat captured

- `node scripts/fetch_share.mjs https://claude.ai/share/3588a54a-23af-401d-bf68-9a867eb73a79 docs/planning_chat/planning_chat` → `planning_chat.json`; `python3 -I scripts/chat_snapshot_to_md.py … > planning_chat.md` (both scripts from `../buy-it-on-margin`). Snapshot 2026-11-05T03:52:58Z, 32 messages.
- The style prompt in the chat (message 24: 120 BPM, 4/4, C# minor, "crisp snappy snare") went into the SOLD OUT K-pop doc, not the swing song. The swing song draft (https://claude.ai/artifact/NavRmMuGwjqKkKvQ5xJmXH) has no style prompt, only direction: "bright swing tempo, one female lead in the 1940s radio style, plus a spoken newsreel announcer" and "one lead voice, a small swing band, no close-harmony trio".
- `config/song.toml` caption written from that direction, keeping "crisp snappy snare" for the same reason as SOLD OUT (the restoration needs a smeared detail to fix). BPM 132, Bb major, 4/4 are proposals: neither doc sets them. **Pending the user's approval before any real run.**

## 3. 2026-11-04 — Run harness and review page (M0 build)

- `config/song.toml`: the shared config. Lyrics from the brief, box notes moved into `boxes`/`note` fields, placeholders ([DAYS], [WATTS], [DATE]) filled from a `[placeholders]` table. Verse 3 is on `hold` (open lines wait on the sources file). Models: old `acestep-v15-turbo`, new `acestep-v15-xl-turbo` (same steps/shift as the 2B turbo, so one settings block fits both); LM `acestep-5Hz-lm-1.7B` where ACE-Step's tier loads one.
- `scripts/worker.py`: one section per process through ACE-Step's Python API; runtime settings resolved exactly as `acestep/acestep_v15_pipeline.py` does for the detected GPU. No retries or fallbacks of our own; the real error goes to the terminal and `result.json`.
- `scripts/gen.py`: guards (old box once per section; new box one batch unless takes.json asks for more; holds; unfilled placeholders), run folders, nvidia-smi on both boxes + UPS around every run, energy/peak summaries, `runs/runs.jsonl`.
- `scripts/review_server.py` + `review/index.html`: http://192.168.122.107:8770/. Only the user's clicks write `takes.json` (with a `history`); old-box takes are locked.
- Tests: guard refusals with fake prior runs; review API (old-box choose refused, cross-section refused, path traversal refused, repaint without a note refused, HTTP range works); harness picks up a more-takes and a repaint request from the page (run stubbed); headless-Chrome screenshot of the page.
- Old-box dry run (`gen.py run old intro --dry-run`, no models loaded) → `runs_dry/old/intro/20261104-225918`: tier1, 3.93 GB, no LM, offload_to_cpu + offload_dit_to_cpu, quantization w8a8_dynamic, max batch 1, max duration 360 s. Config copied to kepler with matching sha256; both GPU logs and the UPS log recorded.
- **Unplanned real run (my error):** while testing the `--more` refusal, `gen.py run new verse1 --more` fell through to a first batch because no batch existed yet, and generated 4 verse1 takes on the 5090 with the not-yet-approved caption (seeds 512274738, 1279414681, 1390625691, 616236274; generate 14.7 s, wall 73.4 s; GPU peak 458 W; UPS peak 648 W). It was not requested and comes before M0. Moved, unchanged, to `archive/unplanned_runs/new/verse1/20261104-225701` (with its `runs.jsonl` line); not for the master. Fixed: `--more` now refuses without a first batch. It did confirm the new box end to end: tier unlimited, LM 1.7B on vllm, no offload or quantization, 38 s takes, and apcupsd updating each second under load.

## 4. 2026-11-05 — Decisions applied; new box on XL SFT + LM 4B; terminal recording

- New box: `acestep-v15-xl-sft` + `acestep-5Hz-lm-4B`, ACE-Step's own "best quality" row for >=24 GB GPUs (README GPU table). LM 4B downloaded (`acestep-download --skip-main -m acestep-5Hz-lm-4B`, 7.9 GB). SFT settings as ACE-Step's UI sets them for an SFT model: 50 steps, shift 3.0, guidance 7.0, in `[box_settings.new]` of the same config; the old box keeps 2B turbo, 8 steps, shift 3.0. The 970's tier loads no LM, so the LM change doesn't touch it.
- Sections: intro, verse 1, chorus, verse 2 and the attempted chorus are old box only (Act 1 is its real output). The new box generates every section outside Act 1: verse 3 (still on hold for the sources file), bridge, verse 4, final chorus, tag.
- Kepler has no UPS and no wattmeter: its power is the GPU log only. The UPS log in an old-box run folder is the new box's draw, labeled so in the run summary.
- `scripts/gen.py`: every run writes `terminal.cast` (asciinema v2: everything the harness and worker put on the terminal, with timestamps; header timestamp = Unix time of the first byte), because the screen can't be filmed.
- Dry runs: `runs_dry/new/bridge/20261105-041656` (tier unlimited, xl-sft, LM 4B on vllm, no offload/quantization, max batch 8, steps 50, guidance 7.0) and `runs_dry/old/intro/20261105-041713` (unchanged: tier1, turbo, no LM, full offload, w8a8_dynamic, steps 8).
- **Open (Act 3):** the brief has the 970 training the restoration model for days; the user says the postfilter (music-deslop M6f) is already trained, on the 5090. Verse 4, the tag's second [WATTS]/[DAYS] and S35 depend on how that's told. Not resolved here.

## 5. 2026-11-05 — M0: old box first attempt, intro — FAILED (setup gap, not the card)

- `scripts/gen.py run old intro` → `runs/old/intro/20261105-041819`, unfilmed (terminal in `terminal.cast`). Seed in `run.json`. DiT 2B turbo loaded in 8.22 s (tier1, full offload, w8a8_dynamic); generation failed after 4.5 s; wall 21.82 s. GPU (970) peak 49.5 W, peak memory 1,402 MiB, 0.201 Wh.
- Error: `RuntimeError: Failed to find C compiler. Please specify via CC environment variable or set triton.knobs.build.impl.`
- Where: the Qwen3 text encoder's rotary embedding (`conditioning_embed.infer_text_embeddings`) → torch 2.14's native op router (`torch/_native/ops/bmm_outer_product/triton_impl.py`) sends a batched matmul to a Triton kernel → Triton compiles its CUDA driver helper with the system C compiler → kepler has none (`which gcc cc clang` empty). The new box has `/usr/bin/gcc`.
- So this is a gap in my old-box install (missing compiler), not the GTX 970 struggling. The toy-MLP check in entry 1 didn't reach this path. Per the rules: no retry, no workaround; waiting on the user.

## 6. 2026-11-05 — M0: old box intro, second run (user-approved) — FAILED

- After the user installed build-essential on kepler: `scripts/gen.py run old intro --user-approved "It's installed, try again"` → `runs/old/intro/20261105-044215`, seed 940312593. Wall 24.47 s, generation failed after 7.78 s. GPU (970) peak 48.63 W, peak memory 1,445 MiB, 0.222 Wh.
- This time Triton compiled its helper (gcc warnings in `worker.log`), and the text and lyric embeddings finished. The text encoder was offloaded to the CPU, then ACE-Step moved the DiT onto the GPU for diffusion and failed:
  `RuntimeError: Cannot set version_counter for inference tensor`
- Where: `init_service_offload_context._load_model_context` → `_recursive_to_device`. `model.to()` raised NotImplementedError ("AffineQuantizedTensor on older torch"), and ACE-Step fell back to moving parameters one by one. → `_move_quantized_param` → torchao `LinearActivationQuantizedTensor` (w8a8_dynamic) → fails inside inference mode.
- Context: this path (CPU offload of a w8a8-quantized DiT) is what ACE-Step picks for a 4 GB pre-Volta card, and only the old box takes it. It runs on torch 2.14 + torchao 0.16, a pairing torchao flags as incompatible. torch 2.14 is the last release with Maxwell builds. So it follows from the 970, but through software versions, not a VRAM or speed limit. No retry, no setting change; waiting on the user.

## 7. 2026-11-05 — Old-box bring-up: ACE-Step now generates on the GTX 970 (4 patches)

On the user's instruction to get it running at all (not an Act 1 decision). Bring-up runs go to `runs_bringup/` (same logging as `runs/`; the two Act 1 runs in `runs/` are untouched). Diagnostics that aren't song runs go through the new `scripts/logged.py` into `runs_aux/`. Harness additions, all user-approved only and recorded in `run.json`/`result.json`: `--runtime KEY=VALUE` (override one of ACE-Step's resolved settings) and `--env KEY=VALUE`. `result.json` now records the sha256 and file list of any local ACE-Step diff. Kepler's run outputs now land in `~/ration-your-ram-runs/` outside its checkout (the earlier copies were moved there after checking they matched these byte for byte).

| Run (`runs_bringup/old/intro/`) | Change | Result | Wall / generate | GPU peak W / MiB |
| --- | --- | --- | --- | --- |
| 20261105-044846 | `offload_dit_to_cpu=false` | OOM at load: the fp16 DiT goes to the GPU before quantization | 10.7 s / — | 55.0 / 4,026 |
| 20261105-045003 | defaults + patch 01 | same `version_counter` error (patch 01 never reached) | 20.9 / 6.0 | 51.7 / 1,402 |
| 20261105-045103 | + patch 02 | **8 diffusion steps ran**, latents all NaN | 125.3 / 108.9 | 133.2 / 3,728 |
| 20261105-045357 | + patch 03, `ACESTEP_DTYPE=float32` | OOM moving the fp32 DiT to the GPU | 24.2 / 7.1 | 59.7 / 4,009 |
| 20261105-045446 | `quantization=int8_weight_only` | NaN latents again | 68.1 / 51.5 | 141.3 / 4,013 |
| 20261105-050019 | defaults + patch 04, `ACESTEP_FP32_LYRIC_ENCODER=1` | **OK: one 120.0 s take**, seed 1044320026 | 111.5 / 96.9 | 163.7 / 3,925 |

- `runs_aux/diag-nan/20261105-045714` (`scripts/diag_nan.py`): the first non-finite output is `model.encoder.lyric_encoder.layers.7.mlp.down_proj`. The residual stream reaches 61,088 and the MLP output overflows fp16 (max 65,504). Pre-Ampere cards get fp16 because they have no bf16.
- Patches on kepler's ACE-Step (`patches/`, applied there only; the new box is unpatched):
  1. `01-quantized-offload-move`: move quantized params outside inference mode.
  2. `02-detect-w8a8-quantized`: ACE-Step only recognized `AffineQuantizedTensor`, but `w8a8_dynamic` (its default below compute 7.0) gives `LinearActivationQuantizedTensor`. So the offload move to the GPU always failed on such cards.
  3. `03-honor-acestep-dtype`: ACE-Step's NaN hint says to set `ACESTEP_DTYPE=float32`, but nothing read it.
  4. `04-fp32-lyric-encoder`: opt-in; each lyric-encoder layer is cast to fp32 only while it runs.
- Take: 120.0 s (ACE-Step's fallback when there's no LM to pick a duration; the intro is one line). RMS −15.7 to −22.1 dBFS per 10 s, so it's audio, not silence or noise; unheard by me. On the bring-up review page, http://192.168.122.107:8771/.
- Not a take for Act 1: the user decides between branch 1 and 2 next.

## 8. 2026-11-05 — Postfilter (music-deslop M6f) runs on the GTX 970

- Kepler: `~/Code/music-deslop` (existing clone at `2469907` = origin; the new box's two later commits are doc notes only) on a new **local** branch `kepler-maxwell`, commit `a6cf579`, not pushed (user: don't update the remote yet). Copy in `patches/kepler-music-deslop-01-maxwell-streaming.patch`. venv: Python 3.12, torch 2.14.1+cu126 via the same overrides as ACE-Step. Weights `m6f_10k.safetensors` copied from the new box to `~/Code/music-deslop-data/release/`; sha256 `8ec6156d…` matches.
- Unmodified code on the 970 → `runs_aux/postfilter-baseline/20261105-050423`: `CUDA out of memory. Tried to allocate 3.70 GiB` in attention. Each 8 s chunk has 6,400 tokens with full attention; bf16 is emulated on sm_52, and the fallback attention builds the whole matrix (about 0.9 GB per chunk × default batch 4).
- Change (`postfilter/infer.py` only):
  - `--dtype auto`: bf16 on compute 8.0+, float32 otherwise.
  - `--batch auto`: fits the free VRAM from the measurements below.
  - Streaming: the output accumulator lives in system RAM, so only the current batch of chunks is on the GPU and VRAM doesn't grow with track length.
- Results (test inputs: archived unplanned verse1 take 1, 38 s; a 272 s file of those 4 takes plus the bring-up intro take; test use only):

| Run (`runs_aux/`) | Box, settings | Input | Wall | GPU peak W / MiB |
| --- | --- | --- | --- | --- |
| postfilter-970/20261105-050529 | 970, fp32, batch 1 | 38 s | 131.8 s | 173.8 / 1,221 |
| postfilter-5090-original/… | 5090, unmodified code | 38 s | 6.4 s | 538.9 / 4,906 |
| postfilter-5090-kepler-branch/… | 5090, branch defaults (bf16, batch 4) | 38 s | 5.2 s | 541.7 / 4,830 |
| postfilter-970/20261105-050845 | 970, fp32, batch 2 | 272 s | 753.8 s | 172.0 / 2,031 |
| postfilter-970/20261105-052207 | 970, fp32, batch auto = 3 | 38 s | 120.2 s | 171.8 / 2,871 |

- 5090 output with the branch's defaults is **bit-identical** to the unmodified code. On the 970 (fp32) vs the 5090 (bf16), the change is −50.6 vs −50.2 dBFS against −15.5 dBFS input; the two outputs differ by −67.0 dBFS, 17 dB below the change. Batch 1 vs 3 on the 970: ≤ 4 LSB at 24 bit.
- 970 throughput is 2.8–3.5 s per second of audio at 100% GPU utilization. A 3-minute master would take roughly 8–10 minutes on the 970. That's an extrapolation from these runs, not a measurement: the real number comes from the M2 run.
- One unlogged GPU touch: a `resolve_batch` check (CUDA init + free-memory query, no compute) ran on kepler outside `logged.py`.

## 9. 2026-11-05 — Four 10 s intro bring-up takes on the GTX 970

- User on the 120 s take: "it generated *something*, it's just not very musical". Then: "Do 4 takes, set the intro to 10 seconds". `config/song.toml` intro: `duration = 10`.
- Same settings as entry 7 (ACE-Step tier1 defaults, patches 01–04, `ACESTEP_FP32_LYRIC_ENCODER=1`), random seeds, one run each through `gen.py --runs-dir runs_bringup`.

| Run (`runs_bringup/`) | Seed | Generate | GPU (old) peak W / MiB | GPU energy, generate |
| --- | --- | --- | --- | --- |
| old/intro/20261105-072959 | 878194038 | 14.81 s | 166.91 / 3,554 | 0.338 Wh |
| old/intro/20261105-073037 | 1979387306 | 14.84 s | 169.56 / 3,554 | 0.343 Wh |
| old/intro/20261105-073115 | 1404793587 | 14.89 s | 160.94 / 3,554 | 0.337 Wh |
| old/intro/20261105-073154 | 983093654 | 14.99 s | 171.64 / 3,554 | 0.327 Wh |

- All four: status ok, 10.000 s, peak −1.0 dBFS, mean −16.2 to −19.1 dB, so audio, not silence; unheard by me. On http://192.168.122.107:8771/. Not Act 1 takes; the user chooses.

## 10. 2026-11-05 — Whisper-guided intro length on the GTX 970

- `scripts/intelligibility.py`: faster-whisper 1.2.1, large-v3, CPU int8 (neither GPU), no prompt. Scores WER and span WER (best match over any run of heard words, so a repeated line or a hallucinated "Thank you." doesn't count against it).
- Earlier takes: 120 s take (`20261105-050019`) heard the line word for word, twice (span WER 0.00). The four 10 s takes: nothing, "Thank you for watching!", nothing, "You know who is who." (span WER 1.00, 1.00, 1.00, 0.90).
- `scripts/iterate_intro.sh`: lengths 20/30/45/60 s, up to 4 runs each, stop at span WER ≤ 0.10. Same settings as entry 7.
- Stopped at the first run: `runs_bringup/old/intro/20261105-073525`, 20 s, seed 877393414, generate 17.94 s, GPU (old) peak 173.47 W / 3,552 MiB. Heard 7.26–13.14 s: "Tens Home Builders, your memory is needed at the front." (span WER 0.10; "Attention" heard as "Tens", p 0.46). Unheard by me; on http://192.168.122.107:8771/.
- `config/song.toml` intro: `duration = 20`.

## 11. 2026-11-05 — Twelve more 20 s intro takes on the GTX 970, none passes

- After the user rejected the "Tens" take by ear: `DURATIONS=20 RUNS=12 PASSES=2 MAX_SPAN=0 scripts/iterate_intro.sh`. Same settings as entry 7, random seeds, `runs_bringup/old/intro/20261105-073813` … `-074657`. Each: generate 17.92–18.14 s, wall 32.35–32.71 s.
- No take has every word (span WER 0). Best: `-074435` seed 390358677, 0.10, "Home builders, your memory is needed at the front" (no "Attention"); `-074347` 0.20, the line minus "Attention, home builders" twice. "Attention" heard in 2 of 12 (p 0.59 at 9.74 s in `-073948`, which garbles the rest; p 0.02 in `-074259`); "Tension"/"The tension" in 2. Two takes heard only as Whisper's "Thank you for watching!" hallucination.
- `-074610`'s transcript holds a Whisper mishearing that is an offensive word; that's in its whisper JSON only, not in any audio label or graphic.
- Across the 13 takes at 20 s: 1 at span WER ≤ 0.10 ("Tens"), 0 with "Attention" clearly heard. The one 120 s take had the whole line twice.

## 12. 2026-11-05 — Punctuated intro at 20, 30, 45 s on the GTX 970, none passes

- Lyric "Attention! Home builders! Your memory is needed at the front." (user: "try the punctuation, then 30s and 45s"). `DURATIONS="20 30 45" RUNS=4 PASSES=2 MAX_SPAN=0 scripts/iterate_intro.sh`, same settings as entry 7, random seeds. Generate: 18.0–18.1 s (20 s), 20.9–21.0 s (30 s), 25.6–25.7 s (45 s).

| Run (`runs_bringup/old/intro/`) | Length | Span WER | Heard |
| --- | --- | --- | --- |
| 20261105-074916 | 20 s | 1.00 | (nothing) |
| 20261105-075002 | 20 s | 0.30 | Your memory is needed at the front |
| 20261105-075051 | 20 s | 0.30 | Your memory is needed at the front |
| 20261105-075138 | 20 s | 0.60 | attention home builders your memories need |
| 20261105-075227 | 30 s | 0.70 | Knee at the front |
| 20261105-075317 | 30 s | 0.30 | Your memory is needed at the front. |
| 20261105-075407 | 30 s | 1.00 | Thanks for watching! (hallucination) |
| 20261105-075456 | 30 s | 0.10 | Tension, home builders Your memory is needed at the front |
| 20261105-075550 | 45 s | 0.60 | Attention, home base, your memory erased Thanks for watching! |
| 20261105-075649 | 45 s | 0.10 | Home builders, your memory is needed at the front Is needed at the front |
| 20261105-075747 | 45 s | 0.10 | 🎵 🎵 Thank you. Home builders, your memory is needed at the front. |
| 20261105-075848 | 45 s | 0.20 | High mountain Attention home builder Your memory is neat at the front Your memory is needed at the front |

- No take has every word. "Attention" heard in 3 of 12, each time with other words wrong. `song.toml` is left at the last length tried (45 s), not a chosen one.

## 13. 2026-11-05 — Intro with the 0.6B language model on the GTX 970

- User: "these are all terrible -- I'd treat this as a failure of the model itself", then "Yes try the language model". `acestep-5Hz-lm-0.6B` (rev `148d8ea`) on kepler; intro back to "Attention, home builders! …" at 20 s. Same as entry 7 plus runtime overrides `init_llm=true`, `lm_model=acestep-5Hz-lm-0.6B` (ACE-Step's tier3, 6–8 GB, choice).
- First run asked for `lm_backend=vllm` (tier3's recommendation); ACE-Step had already flagged pre-Volta GPUs for PyTorch, and nano-vllm failed (`GPUTooOldForTriton`, Triton needs compute 7.0+). ACE-Step fell back to its PyTorch backend itself, so the take is a real LM take. Later runs ask for `lm_backend=pt` directly.

| Run (`runs_bringup/old/intro/`) | Seed | Generate | GPU (old) peak W / MiB | Span WER | Heard |
| --- | --- | --- | --- | --- | --- |
| 20261105-081324 | 1301949856 | 36.73 s | 171.93 / 3,716 | 0.20 | Attention holders, your memory is needed at the front. |
| 20261105-081539 | 1598540508 | 37.79 s | 169.07 / 3,707 | **0.00** | Attention home builders, your memory is needed at the front. |
| 20261105-081721 | 681321740 | 37.17 s | 171.44 / 3,707 | 0.40 | Your memory is needed, needed at the front |
| 20261105-081900 | 468126154 | 36.77 s | 182.71 / 3,707 | 0.40 | attention home builder your memory is needed |
| 20261105-082037 | 2125029752 | 36.91 s | 161.96 / 3,707 | 0.90 | Remember me, it's just needed lots of fun |

- `-081539` is the first 20 s take with every word heard. Run stopped at 4 more (1 pass of the 2 asked). Wall 82.9–97.4 s each; the LM adds about 50 s of load time per run. Unheard by me; on http://192.168.122.107:8771/.

## 14. 2026-11-05 — Eight more 20 s intro takes with the LM on the GTX 970

- User: "use the language model for all of act 1 on the 970. try some more, it's still not musical enough". LM and fp32 lyric encoder now come from `song.toml` `[box_runtime.old]` / `[box_env.old]` (recorded in each `result.json`). The LM keeps the caption, BPM and key as given (its metadata phase is skipped). `DURATIONS=20 RUNS=8 PASSES=99 MAX_SPAN=0 scripts/iterate_intro.sh`, all 8 kept.

| Run (`runs_bringup/old/intro/`) | Seed | Generate | GPU (old) peak W / MiB | Span WER | Heard |
| --- | --- | --- | --- | --- | --- |
| 20261105-083046 | 562585942 | 36.84 s | 171.06 / 3,707 | 0.30 | Your memory is needed at the front |
| 20261105-083222 | 788224626 | 36.83 s | 167.94 / 3,707 | 1.00 | Thank you for watching! (hallucination) |
| 20261105-083400 | 1858719792 | 36.99 s | 171.01 / 3,707 | 0.40 | your memory is needed at the |
| 20261105-083537 | 1125319320 | 36.87 s | 172.60 / 3,707 | 0.20 | Pension on builders? Your memory is needed at the front. |
| 20261105-083714 | 930425184 | 36.98 s | 170.91 / 3,702 | 0.10 | Attention, home builders, your memory is here at the front. |
| 20261105-083853 | 465491416 | 36.98 s | 166.56 / 3,702 | 0.30 | Your memory is needed at the front |
| 20261105-084031 | 774389012 | 36.86 s | 170.38 / 3,702 | 1.00 | (nothing) |
| 20261105-084207 | 1391546263 | 37.04 s | 167.82 / 3,702 | 1.00 | (nothing) |

- No take has every word; `-083714` is closest ("needed" heard as "here"). With the LM so far: 13 takes at 20 s, 1 with every word (`-081539`, entry 13). Musicality is the user's call; unheard by me; on http://192.168.122.107:8771/.

## 15. 2026-11-05 — acestep-v15-sft on the GTX 970: NaN, then patch 05

- User: "Yes try the model". `acestep-v15-sft` (rev `c410d24`, 4.5 GB) on kepler; `song.toml` `models.old = "acestep-v15-sft"`, `[box_settings.old]` 50 steps, guidance 7.0 (ACE-Step's UI settings for SFT). LM 0.6B and patches 01–04 as before.
- Test run `runs_bringup/old/intro/20261105-085241`: fits (GPU peak 3,702 MiB) but `Generation produced NaN or Inf latents`.
- `runs_aux/diag-nan-sft/` (`scripts/diag_nan.py`, no LM, not a take), three runs:
  1. Unpatched: first non-finite output is `model.decoder.layers.20` (input absmax 6,440); layer 21 then sees 64,640 and inf. All of layer 20's submodules stay finite, so the overflow is in the residual adds between them.
  2. Patch 05 v1 (residual stream in fp32, Linear inputs back to fp16): still NaN; layer 21's input reaches 65,693 (past fp16's 65,504), plus inf from the fp16 gate multiplies.
  3. Patch 05 v2 (Linear outputs also fp32): **no non-finite module**, generation OK; wall 172.79 s with the diagnostic hooks, GPU peak 164.27 W / 3,549 MiB.
- Side test `runs_aux/q8-fp32-input/`: a w8a8 Linear on the 970 only takes fp16 input ("mat1 and mat2 must have the same dtype"), so the int8 weights can't run in fp32 the way patch 04 does it.
- Patch 05: `patches/kepler-acestep-05-fp32-decoder-residual.patch`, kepler only, opt-in `ACESTEP_FP32_DECODER_RESIDUAL=1`, now in `[box_env.old]`. No extra weights on the GPU.
- Not done: an unlogged `chmod`-less call of `scripts/logged.py` failed with "Permission denied" before running anything (no GPU use).

## 16. 2026-11-05 — Four 20 s intro takes with acestep-v15-sft on the GTX 970

- `acestep-v15-sft`, 50 steps, guidance 7.0, LM 0.6B (PyTorch backend), patches 01–05 (`[box_env.old]` both fp32 flags), all recorded in each `result.json`. `DURATIONS=20 RUNS=4 PASSES=99 MAX_SPAN=0 scripts/iterate_intro.sh`, all 4 kept.

| Run (`runs_bringup/old/intro/`) | Seed | Wall | Generate | GPU (old) peak W / MiB | GPU energy, generate | Span WER | Heard |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 20261105-090345 | 1646548036 | 166.10 s | 119.81 s | 162.15 / 3,707 | 3.726 Wh | **0.00** | Attention home builders, your memory is needed at the front. |
| 20261105-090647 | 4911747 | 166.51 s | 119.72 s | 174.00 / 3,707 | 3.725 Wh | **0.00** | attention home builders your memory is needed at the front |
| 20261105-090948 | 917727782 | 165.92 s | 119.50 s | 163.21 / 3,707 | 3.705 Wh | 1.00 | Station for an home builder |
| 20261105-091248 | 1487806154 | 165.57 s | 119.77 s | 176.13 / 3,707 | 3.734 Wh | 0.10 | attention home builders your memory is neat at the front |

- 2 of 4 with every word heard, 3 of 4 with "attention" (turbo + LM, entries 13–14: 1 of 13). Generate is about 3.2× turbo + LM (36.8–37.8 s). User asked during the run whether one pegged CPU core was expected: yes, ACE-Step's Python thread (GPU launches and the PyTorch LM's per-token sampling), GPU at 94% then. Unheard by me; on http://192.168.122.107:8771/.

## 17. 2026-11-05 — New-box intro check; int8_weight_only on the GTX 970 needs patch 06

- User: "do the new box check, then int8_weight_only".
- New box, `runs_bringup/new/intro/20261105-091925` (off-box comparison, not an Act 1 take): XL SFT + LM 4B, 20 s, 4 takes in 13.6 s generate, GPU (new) peak 533.4 W / 24,537 MiB, UPS peak 360.0 W. Whisper span WER 0.20 / 0.00 / 0.00 / 0.00; take 1 heard "your memories needed" (= "memory's"). The lyric and caption work; the 970's gap is its setup.
- 970, `int8_weight_only` (runtime override; ACE-Step picks `w8a8_dynamic` before Volta): `runs_bringup/old/intro/20261105-092048` failed, NaN latents (generate 102.82 s, GPU peak 154.28 W / 3,713 MiB).
- `runs_aux/diag-nan-int8wo/` (1st): first non-finite output is `decoder.condition_embedder` (Linear, input absmax 60.3), the first quantized layer.
- `runs_aux/q8wo-fp32-input/`: toy int8 weight-only 2048×2048 Linear, input ×60: fp16 in → inf; fp32 in → finite, max error 0.51 of 144 vs the unquantized fp32 layer. torchao's weight-only path multiplies by the unscaled int8 values in the input dtype.
- Patch 06 (`patches/kepler-acestep-06-fp32-int8wo-input.patch`, opt-in `ACESTEP_FP32_INT8WO_INPUT=1`, now in `[box_env.old]`, acts only with `int8_weight_only`): the 271 quantized Linears get fp32 input; outputs return to their input's dtype, or stay fp32 inside patch 05's decoder layers.
- `runs_aux/diag-nan-int8wo/` (2nd), patches 01–06: no non-finite module, generation OK; wall 114.86 s with diagnostic hooks (w8a8 + patch 05: 172.79 s), GPU peak 168.01 W / 3,632 MiB.

## 18. 2026-11-05 — Four 20 s intro takes with int8_weight_only on the GTX 970

- `acestep-v15-sft`, 50 steps, guidance 7.0, LM 0.6B, runtime override `quantization=int8_weight_only`, patches 01–06. `DURATIONS=20 RUNS=4 PASSES=99 MAX_SPAN=0 EXTRA="--runtime quantization=int8_weight_only" scripts/iterate_intro.sh`, all 4 kept.

| Run (`runs_bringup/old/intro/`) | Seed | Wall | Generate | GPU (old) peak W / MiB | GPU energy, generate | Span WER | Heard |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 20261105-092907 | 1614521213 | 155.69 s | 109.32 s | 165.72 / 3,708 | 3.217 Wh | 0.10 | The Tension Home Builders Your memory is needed at the front |
| 20261105-093159 | 1575108719 | 156.03 s | 109.47 s | 162.35 / 3,708 | 3.208 Wh | 0.90 | ATTENTION! RESTORE! |
| 20261105-093449 | 25245753 | 156.07 s | 109.55 s | 160.12 / 3,708 | 3.205 Wh | 0.10 | attention home builder your memory is needed at the front |
| 20261105-093741 | 478311189 | 156.85 s | 109.61 s | 169.36 / 3,708 | 3.230 Wh | **0.00** | attention home builders your memory is needed at the front |

- 1 of 4 with every word, 2 more off by one word. Generate 109.3–109.6 s vs 119.5–119.8 s with w8a8 (entry 16). Unheard by me; on http://192.168.122.107:8771/.

## 19. 2026-11-05 — M0 decision; the 970's Act 1 intro, first output

- User chose option 1, "Freeze, first output", "After the intro" (`log/human_interventions.md`). The old box sings only the intro; Verse 1, Chorus, Verse 2 and Verse 3 move to the new box in `config/song.toml`; `chorus_attempted` is on hold (cut). Brief updated (Claude Doc and `docs/brief.md`): model line, S04, S05, S19, S22, S23, the M0 result paragraph (replaces "If M0 changes the outcome"), box notes in the lyrics.
- Settings frozen as `config/song.toml` stood: `acestep-v15-sft`, 50 steps, guidance 7.0, LM 0.6B on pt, ACE-Step's own `w8a8_dynamic` (the `int8_weight_only` of entry 18 was a per-run override, not in the config), patches 01–06 on kepler (06 inactive under w8a8), 20 s.
- `scripts/gen.py run old intro --user-approved "…"` → `runs/old/intro/20261105-105703`, the third old-box intro run in `runs/` after the two stock failures (041819, 044215). Unfilmed (terminal in `terminal.cast`). Seed 1228559104. OK: one take, wall 165.57 s, generate 119.43 s. GPU (old) peak 177.67 W, 3,707.0 MiB, 100% util, 3.985 Wh over the worker; UPS (new box only) peak 207.0 W, 6.54 Wh.
- Whisper (`scripts/intelligibility.py`, CPU, no prompt): WER 0.00, span 0.00, heard "Attention home builders, your memory is needed at the front." First output, no choice made: it is the Act 1 intro unless the user rejects it. Unheard by me; on http://192.168.122.107:8770/ (old-box takes are locked there as first output).

## 20. 2026-11-05 — Brief: S22 broken into one beat per fix; overflow gauge

- Added under the "Make do and mend" table (Claude Doc and `docs/brief.md`): seven S22 beats in production-log order (patches 01–02, 03, 04, length/punctuation, LM, SFT + patch 05, patch 06), each with the result it unlocked, and the fp16 overflow gauge (red line 65,504; readings 61,088 from entry 7, 65,693 from entry 15).
- Correction to what I told the user in chat (not in any file): I first said patch 05 was when Whisper first heard the whole line. The logs say otherwise: the first audio take (`runs_bringup/old/intro/20261105-050019`) already had it twice, and turbo + LM had it in 1 of 13. The brief follows the logs.

## 21. 2026-11-05 — One more 970 intro bring-up take (request withdrawn after run 1 of 4)

- Requested as four more `int8_weight_only` takes (settings as entry 18), then withdrawn by the user while run 1 was generating. I stopped `scripts/iterate_intro.sh` (kill of the loop only) so runs 2–4 never started; run 1 completed normally.
- `runs_bringup/old/intro/20261105-162633`, seed 1895805597: OK, wall 156.04 s, generate 109.43 s, GPU (old) peak 162.35 W / 3,708.0 MiB, 3.090 Wh over generate. Whisper span WER 0.10, heard "Home builders, your memory is needed at the front." ("Attention" missing).
- Bring-up footage only (S22); not an Act 1 take.

## 22. 2026-11-05 — Harness: each new-box section uses the previous chosen take as reference audio

- User chose option 1 for musical consistency. `config/song.toml` `[consistency] reference_previous_chosen = true`. `scripts/gen.py`: for a new-box batch (first, `--more`), the previous new-box section in song order must have a chosen take in `takes.json`; that take goes to the worker as `--reference-audio` and into `run.json` as `reference_take`. The first new-box section (Verse 1) is the anchor, with no reference. A repaint reuses its source run's reference. Refuses while the previous section has no choice or is on hold (so Bridge waits on Verse 3). Off-box and old-box runs take no reference. `scripts/worker.py` passes it as ACE-Step `reference_audio`. Review page shows each batch's reference.
- What ACE-Step does with it (read in its code): in text2music `reference_audio` is a style guide, sampled as 3 × 10 s and fed to the condition encoder. It has no strength setting there; `audio_cover_strength` only acts in cover/remix (ACE-Step resets it in text2music, `generate_music_request.py:79`). So the strength tests I proposed in chat aren't needed; none were run.
- Plumbing check (test, not a take): `runs_aux/ref-audio-test/20261105-163254` (`scripts/logged.py`), worker on the new box, Verse 1 lyrics, seed 1, reference = `runs_bringup/new/intro/20261105-091925/take-3_seed-1316321916.flac` as a stand-in. ACE-Step logged "Processing reference audio… 20.000000 seconds"; generate 11.51 s; exit 0. GPU (new) peak 446.9 W / 26,363 MiB, 1.385 Wh; UPS peak 738.0 W, 2.576 Wh. Output in `runs_aux/ref-audio-test-out/20261105-163254` (not for the master). The "cover task … audio codes provided" line it printed is the normal LM path: the no-reference batch `runs_bringup/new/intro/20261105-091925` prints it too.

## 23. 2026-11-05 — M1: first new-box batch, Verse 1 (anchor of the reference chain)

- `scripts/gen.py run new verse1` → `runs/new/verse1/20261105-163448`, guard "first batch", no reference (first new-box section). XL SFT + LM 4B, 50 steps, guidance 7.0. Unfilmed (terminal in `terminal.cast`).
- 4 takes of 35.0 s each (duration chosen by ACE-Step's LM; the section sets none), seeds 862043063, 1144292849, 1619871426, 640925524. Wall 53.88 s, generate 22.79 s. GPU (new) peak 529.3 W / 24,295.0 MiB, 2.857 Wh; UPS peak 693.0 W, 5.644 Wh.
- Whisper span WER (filter for the user, not a choice): take 1 0.04, take 2 **0.00**, take 3 0.98 (heard only "Thank you. Thanks for watching!", Whisper's usual output on audio with no clear words), take 4 0.06. Unheard by me; on http://192.168.122.107:8770/. Chorus waits on the user's choice here.

## 24. 2026-11-05 — Verse 1, more-takes batch: 3 takes, not 4 (ACE-Step's VRAM guard)

- `scripts/gen.py run new verse1 --more` → `runs/new/verse1/20261105-164139`, guard "more-takes request mt-20261105-163836 from takes.json" (user: 4 takes, after rejecting all four of entry 23). Seeds 1188797154, 1110616826, 1622278453, 1355509189. Wall 71.32 s, generate 40.8 s. GPU (new) peak 545.99 W / 24,759.0 MiB, 4.792 Wh; UPS peak 765.0 W, 7.939 Wh.
- **3 takes, not 4.** The LM chose 82 s for this batch (35 s in entry 23; the section sets no duration). With the 4B LM holding its memory, ACE-Step's own guard logged "[VRAM guard] Free VRAM 8.6 GB can safely fit ~3 samples (requested 4). Reducing batch_size to 3." The 4th seed (1355509189) got LM codes but no audio. Not retried or worked around; reported to the user.
- Whisper (filter, not a choice): span WER 0.02 / 0.04 / 0.04, but the verse is sung once in about 25 s of each 82 s take. Take 1: words 0.0–25.5 s, then Whisper's filler ("We'll be right back.") over the rest. Take 2: words from 41.5 s, part of it repeated and garbled ("Thomas, Thomas…"). Take 3: words from 66.6 s, after 66 s with only Whisper's filler.

## 25. 2026-11-05 — Verse 1, third batch at a set 35 s

- User rejected all three takes of entry 24 and asked for 4 more (`mt-20261105-164501`). Before running, asked about length: "Set 35 s, then run". `config/song.toml` verse1 `duration = 35`.
- `scripts/gen.py run new verse1 --more` → `runs/new/verse1/20261105-164556`, seeds 1752780176, 1906571292, 1194882603, 1492923876. **4 takes** of 35.0 s (no VRAM guard reduction). Generate 20.27 s; wall 136.42 s, of which DiT load 92.84 s (it was short in entries 23–24; the checkpoint was re-read from disk). GPU (new) peak 534.22 W / 24,549.0 MiB, 4.355 Wh; UPS peak 702.0 W, 10.773 Wh.
- Whisper span WER 0.04 / 0.04 / **0.00** / 0.04; in all four the words run from 0.0 s to 31–35 s, so no long instrumental stretches this time. Unheard by me; on http://192.168.122.107:8770/.

## 26. 2026-11-05 — Chorus duration set from its bars (16 bars, 29.09 s)

- User: "yes, set the chorus length from its bars too". `config/song.toml` chorus `duration = 29.09`: 16 bars of 4/4 at 132 BPM (one bar 1.818 s). Count by Claude: 4 bars for each of the three long lines, 2 for each of the two short ones (4+4+2+2+4 = 16), the usual 16-bar chorus. Nothing generated; the Chorus still waits on a chosen Verse 1 take (reference chain, entry 22).
- Checked while the user rejected Verse 1 batch 3 ("melody and song not in same key"): the key does reach the model. The LM's plan in `runs/new/verse1/20261105-164556/worker.log` reads bpm 132, timesignature 4, keyscale Bb major, duration 35 s, caption unchanged. The drift is in the generated audio, not the config.

## 27. 2026-11-05 — Verse 1, fourth batch (35 s, settings unchanged)

- `scripts/gen.py run new verse1 --more` → `runs/new/verse1/20261105-191011`, guard "more-takes request mt-20261105-190818 from takes.json" (user rejected all of entry 25). Seeds 253101541, 2110136591, 908519948, 587747005. 4 takes of 35.0 s. Wall 48.2 s, generate 20.06 s. GPU (new) peak 525.87 W / 24,561.0 MiB, 2.628 Wh; UPS peak 765.0 W, 5.489 Wh.
- Whisper span WER 0.04 / 0.04 / 0.04 / 0.06. Words from 0.0 s in takes 2–4; take 1 from 6.86 s (a lead-in of about 3.8 bars). Unheard by me; on http://192.168.122.107:8770/.

## 28. 2026-11-05 — Style prompt without the announcer for the sung sections

- User: "try option 1, drop the announcer from the sung sections" (after rejecting all of entry 27; notes on 15 Verse 1 takes so far include "a cappella" three times). `config/song.toml` `[captions] sung`: the approved caption minus "spoken newsreel announcer, ". Sections verse1, chorus, verse2, verse3, bridge, verse4, final_chorus get `caption = "sung"`; intro, tag (the announcer's parts) and the cut chorus_attempted keep the top-level caption, so the frozen 970 intro is unchanged. `scripts/worker.py` `caption_for()` picks it (also used by `scripts/diag_nan.py`); runs record the caption used in `result.json`.

## 29. 2026-11-05 — Verse 1 trial batch with the sung caption

- `scripts/gen.py run new verse1 --user-approved "try option 1, drop the announcer from the sung sections (trial batch, caption = sung)"` → `runs/new/verse1/20261105-191608`; `result.json` caption is `[captions] sung`. Seeds 1213975839, 153172928, 1320726936, 1896793724; 4 takes of 35.0 s, no reference (Verse 1 is the anchor). Wall 49.82 s, generate 19.96 s. GPU (new) peak 530.1 W / 24,601.0 MiB, 2.607 Wh; UPS peak 747.0 W, 5.499 Wh.
- Whisper span WER 0.04 / 0.30 / 0.04 / 0.04. Take 2 repeats line 3 with a garbled ending ("dusting stand their score") and drops the last half-line; there is a 3.3 s gap in the words at 11.3–14.6 s. Take 4: Whisper places the whole verse in 0.0–14.3 s, with no words after; Whisper's timestamps can be off, so this may be fast singing or a long instrumental tail. Takes 1 and 3: words 0.0–31 s. Unheard by me; on http://192.168.122.107:8770/.

## 30. 2026-11-05 — Key estimates: the 970 intro and every Verse 1 take

- User: "measure the intro's key first". New `scripts/key_estimate.py` (CPU, librosa 1.0.0 `chroma_cqt` + Krumhansl–Kessler profiles; whole take plus 8 s windows every 4 s; tuning offset; margin to the runner-up key). Writes `key_<take>.json` beside each take. No GPU used. An estimate for the user, not a choice.
- **Intro** (`runs/old/intro/20261105-105703`, the 970's first output): **Gb major**, r 0.64, margin 0.196 to Gb minor; windows Gb, Gb, B, Gb major; tuning +1 cent. Asked for Bb major (`[settings] keyscale`); Gb is 4 semitones (a major third) below.
- **Verse 1**, whole-take keys over 20 takes: Bb major 9; Bb minor 3; G minor 3; Gb major 2; C major 2; A minor 1; Db major 1. Batch 4 take 2 (user: "good on its own, but key not the same as the intro") estimates Bb major. Most margins are small (0.005–0.09), and the window keys are mostly Bb's neighbours (F major, D minor, G minor), which this method often confuses with Bb, so per-window "drift" here is weak evidence; the whole-take result for the intro is the clearer one.

## 31. 2026-11-05 — New box set to Gb major, to match the 970 intro

- User: "go with option 1, put the new box in Gb major". `[box_settings.new] keyscale = "Gb major"` (overrides `[settings]` Bb major for the new box only; ACE-Step accepts "Gb", `acestep/constants.py` KEYSCALE_ACCIDENTALS). The 970 intro is not shifted or rerun. The 20 Verse 1 takes so far were asked for Bb; they stay in `runs/` as generated.

## 32. 2026-11-05 — Verse 1 batch asked for Gb major: estimates D major

- `scripts/gen.py run new verse1 --user-approved "go with option 1, put the new box in Gb major (Verse 1 batch in Gb, sung caption)"` → `runs/new/verse1/20261105-192058`. The LM's plan reads keyscale Gb major; caption `[captions] sung`. Seeds 1012903629, 1474376103, 914869272, 721267751; 4 takes of 35.0 s. Wall 49.81 s, generate 20.45 s. GPU (new) peak 531.32 W / 24,569.0 MiB, 2.663 Wh; UPS peak 747.0 W, 5.271 Wh.
- Whisper span WER 0.06 / 0.04 / 0.04 / 0.04; words 0.0 s to 30–33 s in all four.
- Key estimates (`scripts/key_estimate.py`): **D major** for takes 1–3 (r 0.88–0.90, margins 0.10–0.17, the clearest results so far), G minor for take 4 (margin 0.026). D is 4 semitones below the Gb asked for, so these don't match the intro either. Unheard by me; on http://192.168.122.107:8770/.

## 33. 2026-11-05 — Verse 1 takes the 970 intro as reference audio

- User: "use the intro as the reference audio". `[consistency] anchor_reference = "old/intro/20261105-105703/take-1_seed-1228559104.flac"` (the 970's first output, entry 19). `scripts/gen.py` `reference_for()`: the first new-box section (Verse 1) now gets the anchor as `reference_audio` instead of none; it must exist under the runs dir (a dry run into `runs_dry/` refused, as it should). The rest of the chain is unchanged. Keyscale stays Gb major (entry 31); caption `[captions] sung`.

## 34. 2026-11-05 — Verse 1 batch with the intro as reference: still D major

- `scripts/gen.py run new verse1 --user-approved "use the intro as the reference audio (Verse 1 batch, Gb major, sung caption)"` → `runs/new/verse1/20261105-192426`, `reference_take` = the 970 intro; ACE-Step logged "Processing reference audio…". Seeds 808333127, 1178491736, 1506786825, 810751442; 4 takes of 35.0 s. Wall 48.86 s, generate 20.61 s. GPU (new) peak 530.45 W / 26,517.0 MiB, 2.751 Wh; UPS peak 756.0 W, 5.308 Wh.
- Whisper span WER 0.04 / 0.09 / 0.09 / 0.04; words 0.0 s to 30.6–34.8 s.
- Key estimates: **D major for all four** (r 0.49–0.88, margins 0.09–0.21). The intro as reference didn't move the key.
- Estimator check (synthetic I–IV–V–I progressions in Gb, D and Bb major, in the scratchpad, not kept): each read back correctly, r 0.97, margin 0.37. So the tool tells Gb from D on clean input; it's the takes that are in D.
- `scripts/gen.py`: the "reference" line now says the anchor can be `anchor_reference` (it said "previous section's chosen take" for this run, which was wrong; `run.json` has the right take).

## 35. 2026-11-05 — New box keyscale spelled "F# major"

- User: "try F# major". `[box_settings.new] keyscale = "F# major"` (was "Gb major", the same pitch; "Gb" gave D major in all 8 takes of entries 32 and 34). Reference audio stays the 970 intro; caption `[captions] sung`.

## 36. 2026-11-05 — Verse 1 batch asked for "F# major": all four in Gb/F# major

- `scripts/gen.py run new verse1 --user-approved "try F# major (Verse 1 batch, intro as reference, sung caption)"` → `runs/new/verse1/20261105-192733`; LM plan keyscale F# major; reference the 970 intro. Seeds 977992468, 843295875, 1448965466, 1385779418; 4 takes of 35.0 s. Wall 50.39 s, generate 21.11 s. GPU (new) peak 528.05 W / 26,456.0 MiB, 2.734 Wh; UPS peak 756.0 W, 5.276 Wh.
- Whisper span WER 0.04 / 0.04 / 0.06 / 0.04.
- Key estimates: **Gb (= F#) major for all four**, matching the intro (r 0.68–0.85, runner-up Db major, the dominant, margins 0.035–0.150). Windows read Gb or Db major. So the spelling mattered: "Gb" gave D major 8 of 8 times, "F#" gave the key asked for 4 of 4. Unheard by me; on http://192.168.122.107:8770/.

## 37. 2026-11-05 — Two more Verse 1 batches at the current settings; UPS gap in the second

- User: "still plenty of musicality issues, keep trying...". Two batches, settings as entry 36 (F# major, the 970 intro as reference, caption `[captions] sung`, 35 s).
- `runs/new/verse1/20261105-200752`: seeds 796431413, 372082974, 1351414866, 151305474. Wall 46.78 s, generate 20.71 s. GPU (new) peak 521.65 W / 26,497.0 MiB, 2.614 Wh; UPS peak 693.0 W, 4.586 Wh (3 of 52 UPS samples timed out, all at the end, after generation). Whisper span 0.13 / **0.00** / 0.04 / 0.04. Keys: Gb major ×4 (margins 0.036–0.320).
- `runs/new/verse1/20261105-200845`: seeds 1049001833, 952380781, 1445579133, 454035445. Wall 47.68 s, generate 20.71 s. GPU (new) peak 536.07 W / 26,497.0 MiB, 2.731 Wh. Whisper span 0.02 / 0.04 / **0.00** / 0.06. Keys: Db major (takes 1, 2; take 1 clear, margin 0.265, take 2 not, 0.023), Gb major (takes 3, 4). Db is the dominant of Gb.
- **UPS gap:** in this second batch apcupsd on the VM host timed out on 50 of 53 samples (20:08:46–20:09:38; three readings at 20:09:01–20:09:21). Its `run.json` UPS figures (1.528 Wh, peak 315 W, 3 samples) are **not usable** and must not go on screen; the GPU logs are complete. Probed afterwards (`scripts/ups_log.py --once`, 20:12:08): answering again, ONLINE, 180 W. Cause unknown; not rerun for the UPS. The host itself was not touched (NIS port 3551 only).
- Unheard by me; on http://192.168.122.107:8770/.

## 38. 2026-11-05 — Harness: Verse 1 and the Chorus as one combined take

- User: "try generating Verse 1 and the Chorus together". `config/song.toml` new section `verse1_chorus`: `combines = ["verse1", "chorus"]`, new box, caption `[captions] sung`, `duration = 64.09` (Verse 1's 35 s + the Chorus's 16 bars, 29.09 s). Settings as entry 36 (F# major, 132 BPM).
- `scripts/worker.py` `build_lyrics()`: a combined section is its parts' tag + lyrics in order, blank line between (so ACE-Step gets "[Verse 1] … [Chorus] …"); the lyrics live only in the two sections. `scripts/intelligibility.py` scores against both parts' words. `scripts/review_server.py` shows both parts' lyrics. `scripts/gen.py` `reference_for()`: a combined section takes its first part's reference (Verse 1's: the 970 intro) and is not a link in the chain, so the Chorus still waits on a choice for `chorus` (refused as before, checked).
- To be cut at the bar line between the two at assembly.

## 39. 2026-11-05 — First Verse 1 + Chorus batch (64 s)

- `scripts/gen.py run new verse1_chorus` → `runs/new/verse1_chorus/20261105-201548`, guard "first batch" (user: "try generating Verse 1 and the Chorus together"), reference the 970 intro, LM plan F# major / 64 s. Seeds 1010256946, 261683710, 2008219516, 2111884452; **4 takes of 64.0 s** (ACE-Step rounded 64.09; no VRAM guard reduction). Wall 65.71 s, generate 36.26 s. GPU (new) peak 549.7 W / 26,601.0 MiB, 4.545 Wh; UPS peak 819.0 W, 8.785 Wh (65 samples; 2 timeouts). Review server restarted to show the new section.
- Whisper span WER 0.02 / 0.04 / 0.06 / 0.41. Take 4 sings the verse, then garbles the chorus ("I'm a ram, I'm a ram / Grass is your ram"). Takes 1–3 sing the verse into the chorus with no gap: chorus starts at 14.5 / 21.4 / 18.0 s (Whisper times); words end at 28.6 / 40.9 / 32.5 s.
- After the words, every take runs on 23–35 s with no words heard; RMS per 5 s stays −14 to −19 dBFS to the end, so it's band, not silence. The model sings about 2 bars per line, half what the 16-bar chorus length assumed.
- Keys: Db major (takes 1, 2; take 1 ambiguous, margin 0.018), Gb major (takes 3, 4). Unheard by me; on http://192.168.122.107:8770/ (section "verse1_chorus").

## 40. 2026-11-05 — Harness: fixed seeds and per-run generation settings, for the comparison

- `scripts/gen.py run … --seeds a,b,c,d` (fixed seeds) and `--param KEY=VALUE` (any ACE-Step `GenerationParams` field, e.g. `lm_temperature=0.6`), both refused without `--user-approved` (checked). `scripts/worker.py` applies `--param` after the config's settings and records `param_overrides` and the full `generation_params_set` in `result.json`; the run's guard names them.
- Comparison seeds (drawn once with `secrets`, the same for all five batches): 728332732,1182951463,1199818681,162760509.

## 41. 2026-11-05 — Settings comparison on Verse 1 (A–E, same seeds); UPS logger timeout fixed

- User: "yes, run the comparison". Verse 1, 35 s, F# major, the 970 intro as reference, caption `[captions] sung`, seeds 728332732, 1182951463, 1199818681, 162760509 in every batch. All five ran OK, 4 takes each:
  - A current settings → `runs/new/verse1/20261105-203023`: generate 20.66 s, GPU (new) peak 528.73 W, 2.668 Wh.
  - B `lm_temperature=0.6` (default 0.85) → `runs/new/verse1/20261105-203118`: 20.87 s, 534.77 W, 2.75 Wh.
  - C `guidance_scale=4.5` (was 7.0) → `runs/new/verse1/20261105-203213`: 20.61 s, 540.83 W, 2.752 Wh.
  - D both → `runs/new/verse1/20261105-203307`: 20.73 s, 544.09 W, 2.806 Wh.
  - E `thinking=false` (no LM audio codes; the LM still ran for caption/metadata) → `runs/new/verse1/20261105-203402`: 14.04 s, 541.66 W, 2.945 Wh (worker); its log has no "Generating audio codes" step, A's does.
- Whisper span WER, takes 1–4: A 0.04/0.02/0.00/0.02; B 0.04/0.06/0.06/0.06; C 0.45/0.04/0.06/0.09; D 0.06/0.04/0.04/0.00; E 0.00/0.04/0.06/0.06. Words start at 0.0 s in all but C take 4 (3.0 s).
- Keys (estimate): Gb or Db major in all 20 (Db is Gb's dominant). Margin above 0.15, i.e. a clear key, in A 1 of 4, B 2, C 0, D 0, E 3. Loudness: RMS −16.7 to −18.8 dBFS, crest factor 14.9–16.7 dB in every take, so no condition is louder or more compressed by these measures. None of this measures harmony; that's for the user's ear.
- **UPS:** apcupsd on the host answered in 0.95–1.97 s (8 timed reads, 20:35), but `scripts/ups_log.py` waited at most 0.9 s (its timeout was tied to the 1 s interval). Failed readings within the generate windows: A 0, B 15, C 9, D 13, E 10 (and entry 37's second batch). **UPS figures for B–E are incomplete and not for screen**; GPU logs are complete. Fixed: `--timeout`, default 5 s (20 s test: 14 readings, 0 failures; readings slow to about one per 1–2 s while the daemon is slow). `gen.py` now counts `failed_samples` in each run's UPS summary and prints a warning when there are any.
- Review page shows each batch's guard line ("why: …", which names the condition and its settings) and any failed UPS readings. Server restarted.

## 42. 2026-11-05 — Harness: the whole sung song as one take (trial)

- User: "try the whole song in one take". `config/song.toml` section `song_take`: `combines = ["verse1", "chorus", "verse2", "bridge", "final_chorus"]`, 87.27 s (48 bars), caption `[captions] sung`, F# major, reference the 970 intro (Verse 1's). Left out: Verse 3 (on hold for its source lines), Verse 4 (its `[DAYS]` is the 970's restoration training time, which hasn't run; the harness refuses unfilled placeholders and no stand-in number was sung), the Tag (announcer, placeholders). 237 words with tags.
- `scripts/gen.py get_section()`: a combined section is refused if any part is on hold or unknown (checked with Verse 3 added).

## 43. 2026-11-05 — First whole-song batch: 3 takes (VRAM guard), one sung through

- `scripts/gen.py run new song_take` → `runs/new/song_take/20261105-211444`, guard "first batch", reference the 970 intro, LM plan F# major / 87 s. Seeds 796500044, 1933610196, 1060429525, 2040166926; **3 takes of 87 s**: ACE-Step's guard, "Free VRAM 9.0 GB can safely fit ~3 samples (requested 4). Reducing batch_size to 3." (seed 2040166926 got no audio; not worked around). Wall 70.78 s, generate 43.32 s. GPU (new) peak 529.14 W / 26,142.0 MiB, 4.427 Wh; UPS peak 774.0 W, 6.713 Wh over generate (43 samples, 0 failed; first run on the 5 s UPS timeout).
- Whisper span WER 0.02 / 0.80 / 0.97. **Take 1** sings all five sections in order with no gaps (Whisper times): Verse 1 0.0 s, Chorus 14.9 s, Verse 2 28.7 s, Bridge 43.7 s, Final Chorus 58.3–72.6 s, then a last "So ration your RAM, darling, ration your RAM" at 82.9–86.9 s. Small mishearings only ("DDI3", "plan"). Take 2: Verse 1 (spread out), then "Ration, you're r-r-r-r…" at 30.6–42.4 s and nothing sung after. Take 3: no lyric heard ("Brass in your rim", "Rassignore him").
- Keys: Gb major (takes 1, 3), Gb minor (take 2). Unheard by me; on http://192.168.122.107:8770/ (section "song_take").

## 44. 2026-11-05 — Second whole-song batch (87 s): 3 takes again, one sung through

- User: "run another whole-song batch". `runs/new/song_take/20261105-211953`, guard "user approved: run another whole-song batch". Seeds 664183997, 355738681, 1249292300, 2078431330; 3 takes (VRAM guard again: "Free VRAM 9.0 GB can safely fit ~3 samples (requested 4)"; seed 2078431330 got no audio). Wall 69.9 s, generate 42.45 s. GPU (new) peak 527.56 W / 26,142.0 MiB, 4.415 Wh; UPS peak 765.0 W, 6.629 Wh (42 samples, 0 failed).
- Whisper span WER 0.06 / 0.71 / 0.98. Take 1 sings all five sections, done at 76.7 s (Verse 2 from 33.1 s, Final Chorus 62.8 s). Take 2 garbled ("rashin' your ram", "GTA 3") and stops at Verse 2. Take 3 no lyric heard. Keys Gb major (1, 2), B minor (3, unclear).

## 45. 2026-11-05 — Whole song: 80 bars (145.45 s), batches of 2

- User: "these seem to be turning out way too short -- maybe only do them in batches of 2 so that there is enough VRAM to generate a long enough song". `song_take`: `duration = 145.45` (80 bars: each of the five sections 16 bars, 4 bars a long line and 2 a short one, as for the Chorus in entry 26; Claude's count) and `takes = 2`.
- `scripts/gen.py`: a section's `takes` sets its batch size (first batch, user-approved batches, and caps a page request). `scripts/review_server.py` sends it and the page's "Ask for more takes" defaults to it. Server restarted.

## 46. 2026-11-05 — Whole song at 145 s, 2 takes

- `runs/new/song_take/20261105-212402`, guard "user approved: maybe only do them in batches of 2 … (145.45 s, 2 takes)". Seeds 2036363566, 757803138; **2 takes of 145.4 s**, no VRAM guard reduction. Wall 78.04 s, generate 49.11 s. GPU (new) peak 547.58 W / 26,265.0 MiB, 5.196 Wh; UPS peak 828.0 W, 7.924 Wh over generate (49 samples, 0 failed).
- Whisper span WER 0.08 / 0.39. **Take 1:** a band intro to 7.3 s, then Verse 1, Chorus from 23.6 s, Verse 2 51.3 s, Bridge 67.3–83.1 s, then 23 s with no words heard, Final Chorus from 106.4 s without its first line ("Ration your RAM, darling, ration your RAM" isn't heard there), last words 125.0 s, band to the end. Lines are sung at about 2 bars each again, with gaps between. **Take 2:** "One, two, three, four", then no lyrics until 68.5 s; skips the Chorus; ends mid-Final Chorus at the end of the take.
- Keys: Db major for both (runner-up Gb major, margins 0.09–0.10; Db is Gb's dominant). Unheard by me; on http://192.168.122.107:8770/ (section "song_take").

## 47. 2026-11-05 — Whole song at 145 s, second 2-take batch

- User: "duration is fine, just do another batch". `runs/new/song_take/20261105-213007`, seeds 742330209, 1230095366; 2 takes of 145 s. Wall 80.08 s, generate 51.79 s. GPU (new) peak 535.57 W / 26,787.0 MiB, 5.429 Wh; UPS peak 792.0 W, 8.426 Wh over generate (50 samples, 0 failed).
- Whisper span WER 0.06 / 0.62. **Take 1:** band intro to 7.1 s; Verse 1, Chorus 22.0 s, Verse 2 43.6 s, Bridge from about 58 s, Final Chorus to 94.7 s; then about 30 s with no words; a second Final Chorus, all five lines, 124.3–138.3 s; band to the end. Whisper runs the Bridge and first Final Chorus together, so lines there may be rushed. **Take 2:** Verse 1 and the Chorus (4.6–37.6 s), then no lyric heard for the remaining 107 s (only Whisper's filler).
- Keys: Gb major for both (take 1 margin 0.176; take 2 0.015, unclear). Unheard by me; on http://192.168.122.107:8770/ (section "song_take").

## 48. 2026-11-05 — Brief addendum: everything tried on the new box

- User: "put an addendum to the brief that says everything that's been tried so far; I don't think that this is going to work (at least not for this song)". Added "Addendum (Nov 5): what the new box has tried" at the end of the Claude Doc brief (rev 36) and `docs/brief.md`: status, what worked, what never worked, the 11 attempts (20 batches, 73 takes, 38 rejected with notes, none chosen; from `runs/new/*/*/run.json` and `takes.json`), totals (547.4 s generate, 56.3 Wh GPU over generate), what hasn't been tried, and the UPS logging gap. No plan change made; nothing generated.

## 49. 2026-11-25 — YuE2 set up on the new box; review-page requests now run on their own

- User: "I want to try using Yue 2 for generation. It appears it will only run on this machine. Go ahead and get it set up so I can use it from the takes interface." YuE2 (M-A-P, released 2026-09-10) writes a melody-and-chord score (ABC) from lyrics and style, then renders the song from it.
- **State found:** `~/Code/ACE-Step-1.5` is no longer on this machine (weights still in `~/.cache/huggingface`), so new-box ACE-Step runs are now refused with that message; not reinstalled. kepler unreachable over SSH (timed out), so the GTX 970 columns of today's GPU logs are empty.
- **Install** (`docs/setup.md`): `~/Code/YuE` at `1116bea` (yue2-infer 0.1.6), Python 3.12 venv, torch 2.10.0+cu128. Weights pinned: `m-a-p/YuE2-3B` @ `8f24312f` (7.3 GB), `m-a-p/YuE2-Vae` @ `152733a1` (0.53 GB), CC BY-NC 4.0 with an additional creator permission.
- **Checks** (`scripts/logged.py`; not takes): `runs_aux/yue2-doctor` (environment check, exit 0, wall 1.19 s). `runs_aux/yue2-smoke`: YuE2's own example request (`examples/song.json`, seed 831001) → 59.4 s of audio in 20.2 s; wall 26.26 s; GPU (new) peak 443.92 W / 9,239 MiB, 1.401 Wh; UPS peak 630 W, 2.618 Wh (0 failed). Output in `runs_aux/yue2-smoke-out`.
- **Harness:** `scripts/worker_yue2.py` (same result.json/take contract as `worker.py`; per take, YuE2's artifacts in `take-<n>_seed-<s>/`, incl. `score.abc`); `[generators.yue2]` in `config/song.toml` (pinned revisions, `cot = "full"`, style template = the section's caption + "English", bpm, key and meter in words, since YuE2 has no bpm/key fields). Section tags lose their stage directions ("[Verse 2 — the old card]" → "[Verse 2]"); duration, reference audio and repaint are not YuE2 inputs, recorded as not used. `scripts/gen.py`: `--generator acestep|yue2`, an install check before any run folder, no reference chain for YuE2, a page request may start a section's first batch, ACE-Step-only repaints. `.npy` files gitignored (MANIFEST).
- **Harness test** with YuE2's example lyrics as a scratch section (not this song; `runs_aux/yue2-harness-test/20261125-053929`, moved from gitignored `runs_test/`): 4 takes, 41.6–47.2 s, generate 53.45 s; GPU (new) peak 497.96 W / 9,625 MiB, 4.256 Wh; UPS peak 657 W, 6.811 Wh (1 of 35 readings failed, incomplete). The style asked for "132 BPM, F# major": the scores' tempos were 130/134/138/134 but their keys C, F, F, Bb, so YuE2 doesn't take the key from the style text.
- **Review page:** a generator menu on "Ask for more takes" (installed ones only); requests record it. Each batch shows its generator; YuE2 takes show their score's key, tempo, meter and chords with a link to `score.abc`, and have no Repaint button. Header shows the request runner's status; a refused request shows gen.py's reason.
- **`scripts/request_runner.py`:** carries out open page requests one at a time through gen.py, waits while another process holds ≥ 1 GB of GPU memory, then runs Whisper and the key estimate, makes previews, updates MANIFEST, writes the human-actions and production-log entries from the run folder, and commits and pushes. Refused requests are logged once, not retried. Running as a background process of this Claude session (with the review page). Claude's attempt to install them as systemd user services was blocked by the permission system; `config/systemd/` has the units for the user to install if wanted.

## 50. 2026-11-25 — song_take: review-page batch with YuE2-3B, 2 take(s)

- Written by `scripts/request_runner.py` from the run folder. Review-page request `mt-20261125-055118` (2 takes, requested 2026-11-25T05:51:18-05:00). `scripts/gen.py run new song_take --more` → `runs/new/song_take/20261125-055122`, guard "more-takes request mt-20261125-055118 from takes.json". Seeds 1584177183, 790698045.
- Status **ok**. Wall 87.86 s, generate 83.09 s, model load 3.33 s.
- Over generate: GPU (new) peak 487.2 W / 9,969.0 MiB, 7.621 Wh; UPS peak 738.0 W, 11.073 Wh (81 samples, 1 failed) — **UPS figures incomplete, not for screen**; GTX 970 log empty (kepler not reachable).
- Asked for: style "English, 1940s home-front jingle, bright swing tempo, small swing band, brass fanfares, clarinet, walking upright bass, crisp snappy snare, stride piano, one female lead vocal in 1940s radio style, cheerful wartime public service message, 132 BPM, F# major, 4/4 time"; cot full; lyrics as `result.json` `request.lyrics` (section tags without their stage directions). YuE2 has no duration or reference input (none used).
- take 1 (seed 1584177183); 162.92 s; score K:F, Q:1/4=145, M:4/4, 105 chord symbols (7 distinct); Whisper span WER 0.04; key estimate F major (margin 0.006).
- take 2 (seed 790698045); 122.04 s; score K:F, Q:1/4=105, M:2/4, 128 chord symbols (13 distinct); Whisper span WER 0.09; key estimate C major (margin 0.168).
- Unheard by Claude; on the review page.

## 51. 2026-11-25 — Brief re-read; YuE2 in two stages (scores, then takes); the whole song set up

- **Config** (`config/song.toml`), lyrics now match the brief's code block line for line (checked by script): Verse 2 (DDR4, the requirements couplet), Verse 3 ("climbed six times its low"; hold lifted, note keeps "twenty-thirty" open), new `verse3b`, `verse4` → `verse4a` (new last line, no [DAYS]) plus `verse4b`, `tag` → `tag_a`/`tag_b` (new text). New section `song`: intro, Verse 1, Chorus, Verse 2, Verse 3, Verse 3b, Bridge, Verse 4A, Final Chorus, branch-A tag (537 words); top-level caption (with the announcer, whose parts are the intro and tag). Placeholders (user: "Use the previous generations' numbers"): WATTS 1 "eight hundred twenty-eight" (828.0 W, the highest UPS reading on a new-box run with a complete UPS log, `runs/new/song_take/20261105-212402`), WATTS 2 "a hundred seventy-four" (173.81 W, GTX 970 GPU peak running the restoration model, `runs_aux/postfilter-970/20261105-050529`), DATE "November twenty-fifth" (the brief's price cards, "As of Nov 25"). `song_take` noted as the ACE-Step trial.
- **Two stages** (brief: "score first, then audio"): `gen.py run new <section> --generator yue2` now makes a batch of **scores** (kind `scores`, `worker_yue2.py --stage plan`): per seed, YuE2's saved plan (`score.abc`, `plan.json`, token ids), `score_inspect.json` (YuE2's own ABC parser) and `preview.flac`, a plain-synth rendering by new `scripts/score_synth.py` (YuE2's parser for pitches; additive sine/triangle voices, chord pad and bass; CPU). No audio from the model. New `gen.py render <request>`: takes from a score the user approved in `takes.json` (refused otherwise), with the score's own style, lyrics and ABC (`--stage audio`), run folder `<stamp>-render`. A YuE2 score batch counts as a section's batch, so further ones need a page request.
- **Review page:** score cards (key, tempo, meter, bars, length as written, chords, plain-synth preview, sheet music drawn with abcjs 6.4.4 after writing out the accidentals YuE2's dialect carries across octaves), Approve / Reject / note / "Ask for an edit" / "Render takes" (approved scores only). `takes.json` sections gain `scores` (approved, rejected, notes), `edits` and `renders`. Edits wait for Claude (shown as such); renders run via the request runner, which now also writes score-batch and render log entries. Whisper's reference text now uses the filled lyrics.
- **License** (brief): `runs/licenses/` holds the weights' bundled LICENSE (CC BY-NC 4.0, no carve-out; HF `8f24312f`) and the repo's `MODEL_LICENSE` (adds the individual-creator permission, 2026-09-16); they differ (README there). **Sources:** `docs/sources.md` started (draft for the user): license, the tag's numbers, the brief's price claims (links still needed). Note there: "seventy-three takes rejected" is the brief's wording; 38 of the 73 were rejected on the page, 35 unmarked, none chosen.
- `docs/brief.md` re-exported from the Claude Doc (rev 57).

## 52. 2026-11-25 — First YuE2 whole-song score batch (4 scores, no audio)

- Brief rule ("generates a batch of scores per section or song (start with 4 seeds) and stops") and the user's "regenerate the whole song using this model". `scripts/gen.py run new song --generator yue2` → `runs/new/song/20261125-101103`, guard "first batch". Seeds 435847401, 1964580752, 503888428, 1919146510. Unfilmed (terminal in `terminal.cast`).
- Wall 88.67 s, generate 83.35 s. Over generate: GPU (new) peak 327.42 W / 8,641.0 MiB, 6.806 Wh; UPS peak 468.0 W, 9.869 Wh (81 samples, 2 failed — **UPS figures incomplete, not for screen**); GTX 970 log empty (kepler unreachable).
- Score 1 (seed 435847401): 2942 ABC tokens in 18.48 s, not truncated; K:C, Q:1/4=102, M:2/4; 217 bars, 255.29 s as written; 227 chord symbols, 15 distinct (F C Dm7 F6 F#m7b5 G E7 Am Gm7 C7 Fm Cmaj7/B A7 Dm Gm).
- Score 2 (seed 1964580752): 4000 ABC tokens in 22.06 s, not truncated; K:C, Q:1/4=133, M:2/4; 294 bars, 265.26 s as written; 292 chord symbols, 6 distinct (C Dm7 G7 F G Dm).
- Score 3 (seed 503888428): 3299 ABC tokens in 18.1 s, not truncated; K:F, Q:1/4=106, M:2/4; 197 bars, 223.02 s as written; 240 chord symbols, 7 distinct (C F D7 Gm7 C7 G#dim7 Bb).
- Score 4 (seed 1919146510): 3618 ABC tokens in 19.93 s, not truncated; K:Bb, Q:1/4=130, M:4/4; 175 bars, 323.08 s as written; 173 chord symbols, 3 distinct (Bb F Eb).
- Section comments in the scores (YuE2's own labels): 1 intro, verse, chorus, verse, chorus, verse, chorus, interlude, outro; 2 intro, verse, chorus, verse, chorus, interlude, bridge, chorus; 3 intro, then verse/chorus four times, bridge, outro; 4 intro, verse/chorus four times, outro. The lyrics have ten sections; the ABC carries no words, so where each lyric falls shows only in rendered audio. None is in F# major (asked for in the style; the intro the 970 made is Gb/F# major, production log 30, now footage only). Score 2 used 4,000 of the 4,096 ABC tokens allowed.
- Plain-synth previews made for all four (`preview.flac` in each score folder). No audio rendered: the user approves a score in the review page first. Unheard by Claude.

## 53. 2026-11-25 — Entry numbers fixed; render of an approved score on the user's words

- Entries 51–52 were first written as 50–51, colliding with the request runner's entry 50 (the song_take YuE2 batch the user asked for on the page at 05:51, rendered directly, before the two-stage flow). Renumbered, with the references in `config/song.toml`, `docs/sources.md` and `runs/licenses/README.md`; the copy in `runs/new/song/20261125-101103/config.toml` keeps "production log 50" (run folders are not changed). The runner numbers its entries from the file; Claude now does the same.
- `scripts/gen.py render --score <id> --count N --user-approved "<words>"`: takes from a score already approved in takes.json, when the user asks in chat rather than with the page's Render button (takes.json stays the page's). Refusals checked: an unapproved score; no quoted approval.

## 54. 2026-11-25 — Whole song: 4 takes rendered from approved score 1

- User approved `new/song/20261125-101103/score-1_seed-435847401` on the page (scores 2 and 3 rejected; 3 "simplistic chord structure"; score 4 unmarked), then in chat: "Approved a score, keep going". `scripts/gen.py render --score … --count 4 --user-approved "Approved a score, keep going"` → `runs/new/song/20261125-132337-render`. Seeds 1305770635, 1975443700, 1532477094, 963161922. YuE2 given the score's own style, lyrics and ABC; its ABC tokens matched the saved plan exactly (`abc_ids_match_saved_plan` True).
- Status ok. Wall 224.27 s, generate 219.23 s (49.7–58.0 s a take). Over generate: GPU (new) peak 557.51 W / 10,507.0 MiB, 23.398 Wh; UPS peak 729.0 W, 33.009 Wh (212 samples, 5 failed — **UPS figures incomplete, not for screen**, even with the 5 s timeout); GTX 970 log empty (kepler unreachable).
- Take 1 (seed 1305770635): 254.88 s, not truncated; score K:C, Q:1/4=102 (score 1's); Whisper WER 0.31, span 0.09; key estimate C major (margin 0.12).
- Take 2 (seed 1975443700): 254.88 s, not truncated; score K:C, Q:1/4=102 (score 1's); Whisper WER 0.20, span 0.20; key estimate C major (margin 0.199).
- Take 3 (seed 1532477094): 251.48 s, not truncated; score K:C, Q:1/4=102 (score 1's); Whisper WER 0.10, span 0.09; key estimate C major (margin 0.119).
- Take 4 (seed 963161922): 226.28 s, not truncated; score K:C, Q:1/4=102 (score 1's); Whisper WER 0.06, span 0.06; key estimate C major (margin 0.151).
- Section starts (Whisper times, takes 1–4): intro "Attention" 0.0 s in all; Verse 1 about 9 s; Chorus 28–30 s; Verse 2 48–50 s; Verse 3 77–80 s; Verse 3b 96–98 s; Bridge 106–109 s; Verse 4A 125–127 s; Final Chorus about 165–171 s; tag 184–186 s, ending about 205–216 s. All ten sections in order in every take; the score fixes the layout. In every take Whisper heard the tag's filled numbers ("828 watts", "174 watts", "November 25th"), "73 takes rejected" and "56 watt-hours" (as digits), and Verse 2's "DDR4" and "twenty-four gigs". Whisper heard "mended" as "then it"/"then did" and "RAM" as "am" in the Final Chorus. After the tag: take 1 repeats "Please do not hoard…" at 226.7 s and has "la, la…" from 246.4 s; take 4 ends its words at 210.6 s.
- Unheard by Claude; on http://192.168.122.107:8770/ (section "song", take stage).

## 55. 2026-11-25 — Score 1 edited at the user's request: no spoken parts, one voice, shorter ending (two versions, not rendered)

- New `scripts/score_edit.py` (CPU; YuE2's ABC parser; no model): keeps the first N bars of both voices with their chord symbols, ends a tie at the cut, and refuses unless every kept note (onset, pitch, duration) and chord is identical to the parent's (`compare.json`). Writes a new run folder `<stamp>-edit` (kind `score-edit`) with the edited `score.abc`, the request a render will use (`plan.json`), `edit.json` (parent, operation, the user's words), inspection and a plain-synth preview; the parent is untouched.
- Score 1 (`new/song/20261125-101103/score-1_seed-435847401`, 217 bars of 2/4 at 102 BPM, 1.176 s a bar) mapped against take 1's Whisper times and the score's vocal phrases: intro fanfare bars 0–9 (spoken line, no notes); Verse 1 10–25; Chorus 26–42; Verse 2 43–67 (couplet 59–67); Verse 3 68–83; Verse 3b 84–92; Bridge 93–108; Verse 4A 109–141; Final Chorus 142–158; tag spoken over an instrumental 159–197 (the same 16-bar progression twice, resolving on C at bars 174 and 193; no notes); outro 198–216 with a wordless 31-note vocal line ("la la").
- Lyric cuts: none (user: "leave it alone"). Edits, both with the intro fanfare kept as a bed, every sung bar unchanged (495 vocal notes, identical), lyrics = the eight sung sections (437 words, no intro or tag lines), and the style's voice changed from "one female lead vocal in 1940s radio style, spoken newsreel announcer," to "one solo female vocal in 1940s radio style, a single voice with no backing vocals and no harmonies, no spoken words," (rest of score 1's style unchanged):
  - `runs/new/song/20261125-135443-edit`: 175 bars, 205.9 s as written; tag bed to its first resolution (bars 159–174, 18.8 s).
  - `runs/new/song/20261125-135445-edit`: 194 bars, 228.2 s as written; tag bed through its second statement (bars 159–193, 41.2 s). (The user asked for about 26 s; that point, bar 180, is mid-phrase on Am.)
- The style can ask for one voice but not guarantee it (YuE2's docs: vocal descriptions guide generation without guaranteeing a singer). Waiting for the user to approve one before rendering (brief). `gen.py render --seeds` added (user-approved) to start a render from a chosen take's seed; `scripts/intelligibility.py` now scores a YuE2 run against the lyrics it was given.

## 56. 2026-11-25 — Version A (edited score 1) rendered: 4 takes

- User approved version A on the page and chose take 4 of the first render (`new/song/20261125-132337-render/take-4_seed-963161922.flac`), then: "I went with version A, approved in the interface". `scripts/gen.py render --score new/song/20261125-135443-edit/score-1_seed-435847401 --count 4 --seeds 963161922 --user-approved …` → `runs/new/song/20261125-144622-render`. Seeds 963161922, 2032389786, 1288611585, 1073551200 (the first is take 4's, to stay close to it). Style, lyrics and ABC from version A's `plan.json`/`score.abc` (one solo voice, no spoken words; the eight sung sections).
- Status ok. Wall 178.35 s, generate 173.45 s (42.4–45.2 s a take). Over generate: GPU (new) peak 576.94 W / 10,292.0 MiB, 18.362 Wh; UPS peak 819.0 W, 28.726 Wh (171 samples, 1 failed — **UPS figures incomplete, not for screen**); GTX 970 log empty (kepler unreachable).
- Take 1 (seed 963161922): 205.6 s, not truncated; Whisper WER 0.13, span 0.05; key estimate A minor (margin 0.031); Whisper hears word-like sounds over the tag bed, 187.9–205.0 s ("Just alleys with the viable, so prodific…"): a voice where the score has no notes.
- Take 2 (seed 2032389786): 205.0 s, not truncated; Whisper WER 0.06, span 0.06; key estimate C major (margin 0.172); after the Final Chorus only Whisper's filler ("Thanks for watching!" at 204.6 s).
- Take 3 (seed 1288611585): 204.6 s, not truncated; Whisper WER 0.04, span 0.04; key estimate C major (margin 0.13); after the Final Chorus only Whisper's filler ("Thank you." at 204.1 s).
- Take 4 (seed 1073551200): 203.36 s, not truncated; Whisper WER 0.07, span 0.06; key estimate C major (margin 0.208); after the Final Chorus only Whisper's filler ("Thanks for watching!" at 191.9 s); last sung word ends 200.2 s.
- In all four, nothing heard over the intro fanfare: Verse 1 starts at 9.7–10.8 s. Whisper's filler phrases are its usual output on instrumental audio, so takes 2–4 likely have no voice over the tag bed, but that, and whether any take has a second voice, is for the user's ear. Unheard by Claude; on the review page (section "song").

## 57. 2026-11-25 — Stems of version A take 4: MelBand RoFormer vocal split

- User: "Take 4 is the best of these. Let's try one of the RoFormer models on it". Installed python-audio-separator 0.48.0 (`docs/setup.md`); of its vocal models, `vocals_mel_band_roformer.ckpt` (MelBand RoFormer, Kimberley Jensen) has the highest vocals SDR in its list, 12.6 dB (BS-RoFormer Viperx models 11.8–12.1).
- `scripts/logged.py` → `runs_aux/stems-song-take4/20261125-195024`: input `runs/new/song/20261125-144622-render/take-4_seed-1073551200.flac`, output `audio/stems/song/20261125-144622-render_take-4/vocals_mel_band_roformer/` (vocals and other, FLAC 24-bit, 48 kHz). Separation 5 s; wall 19.91 s; GPU (new) peak 535.92 W / 4601.0 MiB, 0.544 Wh; UPS peak 702.0 W, 1.214 Wh (20 samples, 0 failed).
- Checks (RMS, dBFS): take −16.7, vocals −21.4, other −19.9; take − (vocals + other) = −37.4, so the two stems sum back to within about 21 dB of the take, not exactly. Vocal stem over the intro fanfare (0–10 s) −77.1 (loudest second −72.6); over the tag bed (183–199 s) −67 to −94 per second; digital silence from 200 s; −21.1 over the sung span. Drops between sections at 48, 78 and 145 s.
- Correction to entry 56: take 4's singing ends at about 182 s, not 200.2 s; the last "word" was Whisper's filler ("Thanks for watching!" from 191.9 s). Its tag bed is about 20 s.
- Whether the vocal stem is one voice (no harmony) is not measured here; for the user's ear. Model weights' license still to check (`docs/sources.md`).

## 58. 2026-11-25 — Qwen3-TTS set up for the announcer's voice-overs

- User: "Yes, try it". Installed Qwen3-TTS (`docs/setup.md`): VoiceDesign 1.7B @ `5ecdb673` and Base 1.7B @ `fd4b2543`, Apache 2.0.
- `config/song.toml`: `[generators.qwen3tts]` with four voice descriptions written by Claude (newsreel, radio-baritone, pitchman, narrator-woman; no real person); sections `vo_intro` (the intro's words, VoiceDesign, bed 10.7 s) and `vo_tag` (the branch-A tag's 59 words, cloned from a vo_intro take, bed 20.5 s). Beds measured on take 4 of the version A render (`runs/new/song/20261125-144622-render`): Whisper's first word at 10.7 s (the vocal stem passes −40 dBFS at 11.3 s); the vocal stem last above −40 dBFS at 182.8 s of 203.4 s.
- `scripts/worker_tts.py` (design or clone mode; seed set with torch.manual_seed per take; WAV 24-bit). `scripts/gen.py`: generator `qwen3tts`, for voice-over sections only (and they for it only); a clone batch pairs each take with one take of `--from-run`, or uses the chosen `vo_intro` take.

## 59. 2026-11-25 — Voice-overs: 4 designed intro voices, 4 tags in the same voices

- `scripts/gen.py run new vo_intro` → `runs/new/vo_intro/20261125-200108` (design; Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign @ 5ecdb673). Seeds 1507844213, 1804750603, 1395267775, 807244723. Wall 13.81 s, generate 8.6 s; GPU (new) peak 140.86 W / 5,143.0 MiB, 0.293 Wh; UPS peak 297.0 W, 0.582 Wh (9 samples, 0 failed).
  - take 1 (newsreel): file 3.52 s, speech 3.33 s against the 10.7 s bed (fits); Whisper WER 0.00.
  - take 2 (radio-baritone): file 4.32 s, speech 4.11 s against the 10.7 s bed (fits); Whisper WER 0.00.
  - take 3 (pitchman): file 2.96 s, speech 2.84 s against the 10.7 s bed (fits); Whisper WER 0.00.
  - take 4 (narrator-woman): file 3.52 s, speech 3.32 s against the 10.7 s bed (fits); Whisper WER 0.00.
- `scripts/gen.py run new vo_tag --from-run new/vo_intro/20261125-200108` → `runs/new/vo_tag/20261125-200135` (clone; Qwen/Qwen3-TTS-12Hz-1.7B-Base @ fd4b2543). Seeds 516190987, 1489381076, 536332495, 1671898288. Wall 57.28 s, generate 52.42 s; GPU (new) peak 155.89 W / 6,189.0 MiB, 2.002 Wh; UPS peak 306.0 W, 4.068 Wh (53 samples, 0 failed).
  - take 1 (voice of take-1): file 20.8 s, speech 20.61 s against the 20.5 s bed (over by 0.1 s); Whisper WER 0.21.
  - take 2 (voice of take-2): file 26.16 s, speech 25.54 s against the 20.5 s bed (over by 5.0 s); Whisper WER 0.21.
  - take 3 (voice of take-3): file 21.2 s, speech 21.05 s against the 20.5 s bed (over by 0.6 s); Whisper WER 0.21.
  - take 4 (voice of take-4): file 23.76 s, speech 23.11 s against the 20.5 s bed (over by 2.6 s); Whisper WER 0.21.
- Whisper hears every word of all eight. The tags' 0.21 is Whisper writing the numbers as digits (73, 56, 828, 174, 25th), not missing words. 24 kHz mono WAV, peaks −2.6 to −5.4 dBFS. Tag take n speaks in the voice of intro take n. Unheard by Claude; on the review page (sections vo_intro, vo_tag).

## 60. 2026-11-25 — Tag cut to 41 words; a design mode for the tag voice-over

- User: the tag is "too fast and the intonation is unnatural"; cut "the takes" (the whole first line, "Seventy-three takes rejected. Fifty-six watt-hours spent. Then the sheet music came.") and ", just a little slower than the song". `config/song.toml` `tag_a` now: "This message was generated locally on one well-fed machine drawing [WATTS] watts, and mended on another drawing [WATTS] watts. Results not typical. Supplies limited. Prices as of [DATE]. Please do not hoard. Unless you already have." (41 words; was 59). `tag_b` loses the same first line (shared by both branches). The brief's tag text is the user's to update.
- Intonation: every earlier tag was cloned from a 3 s intro clip. `vo_tag` now also allows `design` mode (`gen.py --tts-mode design`, user-approved): VoiceDesign with each voice's `timbre` (its description without pace words, so they don't contradict) plus the section's `delivery` ("Unhurried, natural delivery with relaxed pauses between sentences; warm, conversational intonation, never sing-song or rushed."). Clone mode stays the default for page requests.

## 61. 2026-11-25 — Tag voice-over, cut text: 4 designed (unhurried) and 4 cloned readings

- `runs/new/vo_tag/20261125-211851` (design), guard "user approved: Let's cut the takes and the "just a little slower..." to get it to fit; tts mode design". Seeds 606291146, 1741744207, 2113308816, 1528110733. Wall 52.13 s, generate 46.93 s; GPU (new) peak 149.63 W / 6,341.0 MiB, 1.756 Wh; UPS peak 288.0 W, 3.457 Wh (47 samples, 0 failed).
  - take 1 (newsreel): speech 20.23 s against the 20.5 s bed (fits), 2.03 words/s, 6 pauses of 0.25 s or more; Whisper WER 0.22 (digits for the numbers; every word heard).
  - take 2 (radio-baritone): speech 17.96 s against the 20.5 s bed (fits), 2.28 words/s, 6 pauses of 0.25 s or more; Whisper WER 0.22 (digits for the numbers; every word heard).
  - take 3 (pitchman): speech 21.01 s against the 20.5 s bed (over by 0.5 s), 1.95 words/s, 8 pauses of 0.25 s or more; Whisper WER 0.22 (digits for the numbers; every word heard).
  - take 4 (narrator-woman): speech 18.31 s against the 20.5 s bed (fits), 2.24 words/s, 7 pauses of 0.25 s or more; Whisper WER 0.20 (digits for the numbers; every word heard).
- `runs/new/vo_tag/20261125-211950` (clone), guard "user approved: Let's cut the takes and the "just a little slower..." to get it to fit (clone, paired with the intro takes, for comparison)". Seeds 1309715179, 859399898, 626979014, 411852073. Wall 41.15 s, generate 36.95 s; GPU (new) peak 147.97 W / 6,131.0 MiB, 1.387 Wh; UPS peak 297.0 W, 2.636 Wh (42 samples, 0 failed).
  - take 1 (voice of intro take 1): speech 15.13 s against the 20.5 s bed (fits), 2.71 words/s, 3 pauses of 0.25 s or more; Whisper WER 0.22 (digits for the numbers; every word heard).
  - take 2 (voice of intro take 2): speech 15.61 s against the 20.5 s bed (fits), 2.63 words/s, 1 pauses of 0.25 s or more; Whisper WER 0.22 (digits for the numbers; every word heard).
  - take 3 (voice of intro take 3): speech 14.43 s against the 20.5 s bed (fits), 2.84 words/s, 2 pauses of 0.25 s or more; Whisper WER 0.22 (digits for the numbers; every word heard).
  - take 4 (voice of intro take 4): speech 15.4 s against the 20.5 s bed (fits), 2.66 words/s, 5 pauses of 0.25 s or more; Whisper WER 0.22 (digits for the numbers; every word heard).
- Design mode reads at 1.95–2.28 words/s with 6–8 pauses; clone mode, from the 3 s intro clips, at 2.63–2.84 words/s with 1–5. Whisper wrote design take 1's "Results not typical" as "Results? Not typical." The user had chosen vo_intro take 2 (radio-baritone) on the page at 21:13; design take 2 uses the same description but is not cloned from it, so the voices may differ. Unheard by Claude; on the review page (section vo_tag).

## 62. 2026-11-25 — Four more tag takes like the rejected near-miss (clone of intro take 2)

- User rejected `new/vo_tag/20261125-211950/take-2_seed-859399898.wav` ("intonation off at the very end") and asked: "Make more takes like this one". `scripts/gen.py run new vo_tag --user-approved Make more takes like this one` → `runs/new/vo_tag/20261125-212907`: clone mode, reference the chosen intro take (`new/vo_intro/20261125-200108/take-2_seed-1804750603.wav`, radio-baritone), the cut 41-word text. Seeds 1745148001, 1786826669, 497950289, 1805541714. Wall 46.55 s, generate 41.09 s; GPU (new) peak 149.12 W / 6,251.0 MiB, 1.515 Wh; UPS peak 279.0 W, 3.0 Wh (41 samples, 0 failed).
  - take 1: 17.36 s (bed 20.5 s); Whisper WER 0.22 (digits only); last phrase "Unless you already have" falls 4.5 semitones (pYIN, start third to end, range 9.0 st).
  - take 2: 16.24 s (bed 20.5 s); Whisper WER 0.22 (digits only); last phrase "Unless you already have" falls 9.9 semitones (pYIN, start third to end, range 11.8 st).
  - take 3: 17.52 s (bed 20.5 s); Whisper WER 0.22 (digits only); last phrase "Unless you already have" falls 9.6 semitones (pYIN, start third to end, range 10.8 st).
  - take 4: 17.52 s (bed 20.5 s); Whisper WER 0.22 (digits only); last phrase "Unless you already have" falls 14.1 semitones (pYIN, start third to end, range 14.6 st).
- The rejected take is 15.76 s with a 5.0-semitone fall over the same phrase; every ending falls, so the measure doesn't show what the user heard. Take 4's 14.1 may be vocal fry or a pitch-tracking octave error. Unheard by Claude; on the review page (section vo_tag).

## 63. 2026-11-25 — Mix package for the user's other machine

- User: "Selected a take. Package up the accepted parts of the audio (stems, voiceovers) for me to do my mix on a different machine". New `scripts/package_mix.py` (reads the chosen takes from takes.json; chooses nothing) → `deliverables/ration-your-ram_mix_2026-11-25/` and `.zip` (129.0 MB, 16 files, zip test OK, sha256 `209e59cd…`). No GPU.
- Contents: `mix/` 48 kHz 24-bit WAV from 0 s: the chosen song take (`runs/new/song/20261125-144622-render/take-4_seed-1073551200.flac`; the WAV is sample-identical to it), its vocal and instrumental stems (entry 57), and the chosen voice-overs (`vo_intro` take 2 of `20261125-200108`, `vo_tag` take 4 of `20261125-212907`), resampled from 24 kHz with ffmpeg's soxr; `originals/` the voice-overs as generated; `score/` version A's score.abc and inspection; `licenses/`; `README.md` (timing, key, beds, notes) and `manifest.json` (sources and sha256 of everything).
- Facts in the README: key C major (score K:C; key estimate C major); written 102 BPM 2/4, the take averaging about 103.3 BPM (203.36 s against 205.88 s as written); intro bed to about 10.7 s; tag bed 182.8–203.36 s (20.5 s); voice-overs 4.32 s and 17.52 s.
- `.gitignore`: `*.zip` (in MANIFEST.sha256 instead).

## 64. 2026-11-25 — Rough mix in; transcription, timing map and a first animatic

- User: "Rough mix is in ~/Downloads/ration-your-ram.wav, and corresponding stems are in ~/Downloads/ration-your-ram/. Consider the timing frozen, so you can get started with the video while I thicken up the mix." Copied unchanged (sha256 matches) to `audio/mix/rough_2026-11-25/` (`ration-your-ram.wav` `3c974927…`; `stems/Instrumental.aif` `05fcc28f…`, `Spoken.aif` `72cb5fe3…`, `Sung.aif` `3df1e2e5…`); `.gitignore` gains `*.aif`, `*.aiff`.
- The mix: 203.405 s of audio, then digital silence to 256.0 s (bounce length). RMS −21.5 dBFS, peak −2.6 dBFS. The user's Instrumental and Sung stems line up with the packaged stems at 0.000 s (same timeline as `runs/new/song/20261125-144622-render/take-4_seed-1073551200.flac`). Spoken stem active 2.54–6.73 s (intro voice-over) and 185.1–203.38 s (tag).
- **Transcription** (pipeline step 4; new `scripts/transcribe_master.py`: faster-whisper large-v3, CPU, no prompt, word timings, on the Sung and Spoken stems; each lyric line aligned with difflib) → `timing/rough_2026-11-25/` (`whisper_Sung.json`, `whisper_Spoken.json`, `lines.json`). All 43 lines placed. Heard differently, **to check by ear** (Whisper or the singer; nothing entered in `log/ai_changes.md` yet): "RAM" as "am" in both choruses; "fabs" as "faps"; "Mother's/Father's" as "mothers/fathers"; "its low" as "its load"; "The first band" as "a first band"; "I've … stocked … 'fore" as "I have … stopped … for"; "box's" as "boxes"; "hissed" as "hiss"; "darned" as "arm"; "He stitched … sewed" missing / "sew"; "home builders" as "homebuilders". Other differences are line-end alignment artifacts.
- **Timing map** (pipeline step 5; new `scripts/build_timeline.py`) → `video/src/data/timeline.json`, 24 fps, 1920×1080. 47 shots from the brief's tables (branch A for Verse 4). Song cues are found in Whisper's word timings (best match among the next 80 words). Master: cold open S01–S04 and S05 before the music; song part 1 from mix 0 s to the end of "door" (the Sung stem under −40 dBFS at mix 77.18 s); the Act 1 interlude S19–S23 (S23 plays the 970's first-output intro, `runs/old/intro/20261105-105703`); song part 2 from mix 77.24 s (one bar before Verse 3, which starts at 78.40 s) to 203.41 s; end card. **Placeholder lengths** (no footage yet): S01 4, S02 4, S03 7, S04 4, S05 4 s before the music; S19 8, S20 4, S21 5, S22 35, S23 24 s; end card 15 s. **Total 317.3 s (5:17)** against the brief's "about 3:30"; the song alone is 203.4 s.
- **Remotion** 4.0.547 (with `@remotion/google-fonts` Oswald and Courier Prime, React 19.3.1) in `video/`; composition `Animatic`: each shot as a card (ID, cue, picture, sources, segment, grade, master and mix timecodes, placeholder flag) in the brief's 4:3 gate, the GENERATED stamp on V shots, captions from `lines.json`, the real audio split as above, a timeline strip. Stills checked (S06, S12, S28).
- Rendered `video/out/animatic_v1_540p.mp4` (960×540 at `--scale=0.5`, CRF 30, AAC 128k; 317.33 s, 6.6 MB; 52 s on the CPU). Audio checked in the render: song to 100.18 s master, silence 101–152 s, the 970's intro 152.5–171 s, the song again from 176.2 s, silence over the end card. The audio is hard-linked into `video/public/audio/` (Remotion's bundle copy broke relative symlinks; the links are gitignored).

## 65. 2026-11-25 — Act 1 interlude cut: the song straight through (animatic v2, 4:01)

- User: "Let's cut that whole middle section, it's also a viewer retention risk. The final audio doesn't use ACE Step anyway". `scripts/build_timeline.py` now leaves out S19–S23 by default (`--with-interlude` restores the brief's layout): no hard cut at "door", S18b runs into S24, one audio track from mix 0 s to 203.405 s, no 970 audio. `video/src/data/timeline.json`: 42 shots, 43 captions, **241.4 s (4:01)**: cold open 23 s (placeholders), the song 203.4 s, end card 15 s (placeholder).
- Rendered `video/out/animatic_v2_540p.mp4` (241.43 s, 5.0 MB). Audio checked: continuous through the old cut (99–104 s master −17.0 dBFS); silent only over the cold open and the end card.
- Left as the brief has them, for the user: S04–S05 (the old box powers on; the terminal launches stock ACE-Step, which "fails before any audio") now lose their payoff, which was S19; the vertical cut is built from S11, **S19–S21**, S32 and S37 and starts on S19's error frame as the hook; the transitions table's S18→S19, S19→S20 and S22→S23 rows; the M0 result paragraph.

## 66. 2026-11-25 — Music from frame 0: the cold open folds into the fanfare (animatic v3, 3:38)

- User: the time to the audio starting "is also a retention risk. See about combining shots (captures, terminals, etc.) with the generated footage to reduce this. See how Effective Immediately did this". Read (not changed): `../effective-immediately/log/decisions.md` 34 ("The song starts on frame 0 (it started at 10.7 s)": the screenshot and terminal in a 1,100 px panel on the left, the intro's footage on the right, the panel sliding out over 12 frames as the dots finish), following `../distillation-allegedly/log/production_log.md` 22 ("D01 merged into D02: no 10 s pre-roll; the music starts at frame 0", the real chat in an 800 px panel outside the film layer). Also there: words written onto generated surfaces at measured positions, and corner-pinned screens (`remotion/src/look/pin.ts`).
- Applied (`scripts/build_timeline.py --opening panel`, the default; `--opening preroll` restores the old cold open): music at frame 0. S03's leader counts 5 to 1 on the fanfare's beats (0.581 s each) over S01's real room, then its title card from 2.904 s under "Attention, home builders!"; S06 (4.16–10.72 s) plays docked right at 75% with **S05 as a panel**: the real terminal of the run that made the take, typeset from `runs/new/song/20261125-144622-render/terminal.cast` (111 output events, 185.1 s, replayed fast; `video/src/data/cast_take.json`), sliding out over 12 frames as Verse 1 starts. **S02** (the settlement check) becomes an insert in S16 ("half a gig ran slow as tar"); **S04** (the old box powering on) merges into S34, which shows the same. 38 shots; **218.4 s (3:38)**: the song 203.4 s and the end card 15 s (placeholder).
- `video/src/Animatic.jsx`: the countdown and title, the panel and the docked gate, inserts and merged shots on their cards. Rendered `video/out/animatic_v3_540p.mp4` (218.43 s, 4.8 MB); the first audible sample is at 0.000 s.
- The brief's cold-open rows, the S05 description (stock ACE-Step) and the Transitions rows for S02→S03 and S05→S06 still describe the old opening; the user's to update.

## 67. 2026-11-25 — Brief updated to the decisions since rev 57 (Claude Doc rev 60)

- User: "Go ahead and update the brief". Edited in place (not as suggestions), rev 57 → 60, mirror re-exported to `docs/brief.md`:
  - **Overview:** Act 1 is the old box turned away by YuE2's requirements (S18a–S18b); its ACE-Step bring-up is in the logs, not the video. Division of labor: YuE2 and Qwen3-TTS on the new box; the user mixes the master.
  - **Generation rules:** the song is take 4 of version A of score 1; score edits give version A as the example; a new rule for the announcer's Qwen3-TTS voice-overs. **Inputs:** rows for the user's mix and stems and for the voice-overs; old-box output no longer in the video. **Pipeline** steps 1 and 3 (Qwen3-TTS; the user mixes). **Timing note:** music from frame 0, the frozen mix, about 3:38.
  - **Lyrics:** intro and tag marked as Qwen3-TTS voice-overs on YuE2's fanfare and tag bed; the tag as cut (both branches); the intro paragraph and Open lines updated (the tag's numbers: 828, 174, November 25).
  - **Shot list:** "Opening (over the intro fanfare; the music starts on frame 0)": S01 under S03, S02 moved into S16 as an insert (S16 now G + C), S03 on the fanfare's beats; S04 merged into S34; S05 the terminal panel beside S06 (panel style still to decide). The Failure and Make do and mend sections, S22's detail, the overflow gauge and the M0 result paragraph replaced by one note: "The Act 1 interlude (cut Nov 25)". S40 as a voice-over, wattage only (no day counts).
  - **Transitions:** Start → S03 and S03 → S06 replace S02 → S03 and S05 → S06; S18 → S19, S19 → S20 and S22 → S23 removed. **Bookends:** S01 under the countdown. **End card:** "73 takes, none chosen"; the disclosure names version A and the generated announcer. **Vertical cut:** S11, S32, S37; its hook needs choosing again (candidates S32, S11). **Milestones:** M0 not in the video; M1b skipped; M1c done Nov 25; M3 in progress. **Acceptance:** the failure-footage line becomes "anything shown of the old box is shown as recorded"; the generated announcer added. **Addendum:** "Nov 25: YuE2 made the song".
- `video/src/data/timeline.json` rebuilt from the new mirror: same cuts (218.4 s), new wording on the opening cards.

## 68. 2026-11-25 — S05 as a period monitor inside the film (animatic v4)

- User: "Try the monitor frame". `scripts/build_timeline.py`: S06's panel gets `style: "monitor"`. `video/src/Animatic.jsx`: `Monitor` (drawn in code: a wood cabinet, a dark bezel, a rounded CRT with scanlines, curvature shading and a glass highlight, a speaker grille and two brass knobs) and `MonitorSplit`: the gate stays full size and centred; inside it the monitor sits on the left (graded black-and-white with the picture) and the newsreel on the right (scaled to 58%), and over the shot's last 12 frames the monitor slides out as the newsreel returns to the full frame. The CRT shows the run's real terminal output (`video/src/data/cast_take.json`, from `runs/new/song/20261125-144622-render/terminal.cast`), typeset in Courier Prime, the last 24 lines at each moment. The ungraded side panel stays available as `style` other than "monitor".
- Brief (Claude Doc rev 63): the S05 row and the S03 → S06 transition now say a period monitor inside the film, graded (the "panel style to decide" note removed). Mirror re-exported; timeline rebuilt (unchanged cuts, 218.4 s).
- Stills checked (S06 mid-shot and its slide-out). Rendered `video/out/animatic_v4_540p.mp4` (218.43 s, 4.8 MB).

## 69. 2026-11-25 — S05's monitor as a generated still, cut out, with the real text composited (4 options)

- User: "Not a huge fan of that look. Per the generation and compositing plan from the other projects (most recently Effective Immediately), generate a still of such a cabinet, segment away the background, and composite in the text". Read (not changed) Effective Immediately's `CLAUDE.md` memory plan, `scripts/stills.py`, `comfy_client.py`, `comfy_batch.sh`, `cutouts.py`, `config/stills.json`, `remotion/src/look/pin.ts`.
- Adapted into this repo: `config/stills.json` (FLUX.2 [dev] `flux2_dev_fp8mixed`, text encoder `mistral_3_small_flux2_fp4_mixed`, VAE `flux2-vae`; 28 steps, euler, guidance 4.0, as there; seeds 1101–1104), `scripts/comfy_client.py`, `scripts/stills.py` (same graph), `scripts/comfy_batch.sh` (copied: refuses a busy machine, starts ComfyUI fresh, samples RAM/swap/VRAM, frees models, stops the server). `.gitignore`: generated PNGs; `scripts/manifest.sh` covers `assets` and `video/public/gen`. Repo venv: `opencv-python-headless` 5.1.0.95.
- Prompt (`shots/prompts/monitor_cabinet.txt`): a late-1940s wooden table-top television receiver, front view, the screen blank and evenly glowing pale white with all four corners visible, a cloth speaker grille and two knobs, no brand, nothing written; a clean studio photograph on a plain light-grey backdrop.
- `scripts/logged.py` → `runs_aux/stills-monitor-cabinet/20261125-230003`: 4 stills (`assets/gen/stills/monitor_cabinet/monitor_cabinet_s1101–s1104.png`, 1024×1344), 52.4, 29.4, 30.0, 30.2 s. Wall 156.0 s; GPU (new) peak 578.32 W / 32,023 MiB, 19.157 Wh; UPS peak 756.0 W, 26.812 Wh (1 of 153 readings failed); RAM lowest available 2.0 GB, peak swap 8.3 GB (`log/render_logs/stills-monitor-cabinet_mem.log`); 36.3 GB available after the stop.
- New `scripts/cutouts.py` (Effective Immediately's method): the object is what differs from the backdrop (Lab distance), refined with GrabCut, holes filled, the largest region kept; the screen is the largest bright, unsaturated region inside it. v1 used one backdrop colour and kept patches of the darker floor (moved to `archive/cutouts_v1/`); v2 models the backdrop row by row and drops grey unsaturated pixels outside the cabinet's core. The screen mask is also written as alpha for CSS masks (the first alpha masks didn't cover the screen's pale rim; moved to `archive/cutouts_v2_alpha/`), grown up to 12 px into bright pixels so it stops at the bezel. Outputs `assets/gen/cutouts/monitor_cabinet/` (cabinet RGBA, screen mask, alpha mask, JSON with the screen box).
- `video/src/Animatic.jsx` `CabinetMonitor`: the cutout, and over its screen a layer masked to the screen's shape: a dark tube, the real terminal text (`cast_take.json`), scanlines, curvature shading and a glass highlight, graded black-and-white with the picture. Until the user picks, `--props '{"monitorAsset": "monitor_cabinet_s<seed>"}'` chooses the cabinet. Stills of all four at S06 + 90 frames: `video/out/still-cab-<seed>.png`, `still-cabinets.png`, `still-cabinets-detail.png`.
- Waiting for the user's pick. FLUX.2 [dev]'s license (its terms for outputs) to go in the sources file with YuE2's.

## 70. 2026-11-25 — S05's cabinet: the user's pick, 1103 (animatic v5)

- User: "Let's go with 1103". New `config/picks.json` (the user's picks of generated stills; Claude never picks): `monitor_cabinet` → `monitor_cabinet_s1103`. `scripts/build_timeline.py` reads it into S06's panel (`cabinet`), so the animatic and later renders use it without `--props`.
- Brief (Claude Doc rev 64; mirror changed by the same line): the S05 row now says the monitor is a generated still of a late-1940s cabinet set (FLUX.2 [dev], the user's pick), cut out, with the real text composited onto its blank screen in Remotion and graded with the film.
- Rendered `video/out/animatic_v5_540p.mp4` (218.43 s, 4.7 MB) and a full-size still at S06 + 90 frames (`video/out/still-S06-1103.png`).

## 71. 2026-11-25 — G scenes from the data in hand: the receipt (S29), the price card (S31), the memory bar (S16, S36), the ration card (S18a), the key readout (S27b)

- User: "Keep going with what you're able to make on your own", and attached the Micro Center receipt email. The email is kept in `private/` (new; gitignored): it holds the customer's name, staff names, the reference number and barcode, six serial numbers, card digits and a game voucher code.
- New `scripts/receipt_render.mjs` (Puppeteer): renders the receipt's HTML with every network request blocked (18: the store's remote product photos and tracking) and images hidden; redacts in the page before drawing (the value replaced by block characters on black), finding values by their labels and shapes, never by the values themselves; counts 14 "name" (the label also matched "Customer Care" and "Customer Account" lines, which over-redacts outside the crop), 2 staff names, 1 reference number, 6 serial numbers, 1 card digits, 1 voucher code, 1 barcode. Crops from the store block to the payment line. First renders tiled the page (Chrome's GPU raster on this VM); fixed by rendering on the CPU into a viewport the size of the crop (the check images stay in `private/`). Output `video/public/gen/receipt_redacted.png` (1520×1370) and `video/src/data/receipt.json` (the crop, the rows' positions, the three lines' prices as printed, the date; checked to hold none of the sensitive values). `config/receipt.json`: the lines by SKU.
- New `scripts/build_facts.py` → `video/src/data/facts.json`: every number the scenes show, each with its source (receipt; `config/prices.json` "today" prices from the brief's S31 row, links needed; YuE2's README requirement; the GTX 970 from `docs/setup.md` and production log 7; the Act 2a keys from `key_*.json` and each run's config). `docs/sources.md`: entries for all of them, and FLUX.2 [dev]'s output terms to check.
- `video/src/scenes/Scenes.jsx` (shared palette and fonts in `video/src/theme.js`): **S16** memory bar, 3.5 GB cream and 0.5 GB black dripping (the S02 settlement-check insert still to be filmed); **S36** the same bar whole and steady; **S18a** a ration card, "24 GB or more" and "BF16" required against the 970's 4 GB and none (compute 5.2), with a NOT ELIGIBLE stamp and YuE2's README quoted; **S27b** a split-flap readout of the 15 Act 2a batches, key asked for against key landed in, ending "15 BATCHES · 59 TAKES · NONE CHOSEN" (from Verse 1 batch 8 on, asked for F# major, the takes landed in Gb, the same key; the line "never found the key" is loose); **S29** the redacted receipt with the date and the 5090, RAM and SSD lines boxed in turn, tagged "REAL RECEIPT · REDACTED"; **S31** paid against today's lowest with the ratio. The animatic plays these in place of their cards. Stills checked; layouts fixed (short citations at top right, the receipt sized clear of the caption bar).
- Rendered `video/out/animatic_v6_540p.mp4` (218.43 s, 5.1 MB).

## 72. 2026-11-25 — The rest of the G scenes that can be built now (S08, S10, S13, S24, S26, S27, S27b for every section, S27c, S40), and keyframe stills for the V shots (S06, S07, S25)

- User: "S27b: use every section"; "'Never found the key' for the later batches: leave it alone, it took more work to get there than it should have"; "I'll update the prices later."; "Keep going with the rest of the Remotion shots and still/video generation".
- `scripts/build_facts.py` now also writes: **every Act 2a batch** (ACE-Step on the new box, all sections: 15 Verse 1, 1 Verse 1 + chorus, 4 whole-song; **20 batches, 73 takes**, matching the brief's count; 0 chosen in `takes.json`), the 970's memory over its one finished run (`runs/old/intro/20261105-105703/gpu_old.csv`, peak 3,707 MiB of 4,096), each box's time for the song it made (old: the intro, 20.0 s, 1 take, 165.57 s = 8.28 s per second of music; new: 4 scores in 88.67 s + 4 takes of 203.36–205.6 s in 178.35 s = 0.33 s per second), the tag's watts (828.0 W UPS peak, 173.81 W GPU peak, the runs `docs/sources.md` names), version A's score and its size (3,530 bytes). New `config/claims.json` (S08's server share of DRAM demand and S27's 2030: no source yet, shown as "SOURCE TO COME"); `config/prices.json` gains the 32GB DDR5 kit (2 low, 39 on Nov 23, from the brief) and S40's build totals (null, for the user; shown as "PRICE TO COME"). `docs/sources.md` updated for all of them.
- `video/src/scenes/Scenes2.jsx`: **S08** chips stacking into a skyscraper with a server-rack crown, the share caption waiting on its source; **S10** a thermometer of the 970's memory over the intro run, past its 3.5 GB line, with the live MiB reading and run time; **S13** a giant question mark over a windowless hall under searchlights; **S24** old box against new box, seconds of running per second of music; **S26** the DDR5 kit's low against Nov 23, 6.1×; **S27** a desk calendar flipping 2026 to 2030, "SOURCE TO COME"; **S27b** rebuilt as a board of all 20 batches filling in, then "20 BATCHES · 73 TAKES · NONE CHOSEN" (the old Verse-1-only flip readout removed); **S27c** a sheet-music cover (title, "Music written down by YuE2 · score 1, version A", an invented publisher, "PRICE 3,530 BYTES") opening to the first verse's 16 bars with chord symbols; **S40** the two "to build today" cards and the tag's numbers typed as they're spoken (timed from the captions). All graded black-and-white with their acts.
- S27c's notation: `npm install abcjs@6.4.4` in `video/` (the library the review page loads) was refused by the session's permission classifier, so `video/src/scenes/Sheet.jsx` is a small engraver written here: staff, clef and rests from Noto Music (in the installed `@remotion/google-fonts`), note heads, stems, beams by the beat, dots, ties, accidentals (YuE2's carry-across-octaves rule applied) and chord symbols.
- **Keyframes for the V shots** (Effective Immediately's method: FLUX.2 [dev] keyframe → the user's pick → LTX-2.3 image-to-video → the user's pick). `config/stills.json` gains named styles (newsreel: 1940s black-and-white, clean, no writing; S25's allows its SOLD OUT sign, which the brief puts in the shot) and three items: `kf_S06_freight` (memory modules marching up a ramp into a boxcar, a windowless hall beyond), `kf_S07_fab` (a fab at night, steam from its stacks), `kf_S25_queue` (a queue outside a corner radio-parts shop, a hand-lettered SOLD OUT sign). `scripts/stills.py` reads the item's style. `scripts/logged.py` → `runs_aux/stills-keyframes-v/20261125-233235`: 12 stills (seeds 1101–1104, 1280×960), about 29 s each; wall 386.4 s; GPU (new) 54.812 Wh, peak 581.34 W, 32,023 MiB; UPS 72.333 Wh, peak 765 W (1 failed reading); RAM lowest 1.9 GB available, peak swap 8.5 GB. Sheet: `video/out/keyframes-sheet.png`. Waiting for the user's picks.
- Ready for the picks: `config/clips.json` (motion, camera and negatives per shot; 1024×768, 24 fps; S06 7 s, S07 6 s, S25 3 s; seeds 1201–1204), `scripts/clips.py` (Effective Immediately's, adapted; skips any shot whose keyframe isn't picked), `comfy/api/video_ltx2_3_i2v.api.json` (copied from there), `scripts/comfy_client.py` gains `upload_image`.
- Rendered `video/out/animatic_v7_540p.mp4` (218.43 s, 5.5 MB); stills `video/out/scenes-sheet2.png`.

## 73. 2026-11-25 — V shots: S07 and S25 clips from the user's keyframes; S06 rethought as a cargo ship (new keyframes)

- User: "1101 for the datacenter and the storefront. Make suggestions for alternatives for the train scene -- it is currently reading Holocaust-adjacent". `config/picks.json` stills: `kf_S07_fab` → `kf_S07_fab_s1101`, `kf_S25_queue` → `kf_S25_queue_s1101`. No S06 freight keyframe picked; its four stills stay in `assets/gen/stills/kf_S06_freight/`, unused.
- **Clips** (`scripts/logged.py` → `runs_aux/clips-v/20261125-235128`, `scripts/comfy_batch.sh` + `scripts/clips.py S07 S25`): LTX-2.3 image-to-video, 1024×768, 24 fps, seeds 1201–1204. S07 6 s (145 frames) ×4: 43.7, 20.1, 17.0, 17.1 s; S25 3 s (73 frames) ×4: 13.2, 9.0, 10.0, 10.0 s. Wall 155.0 s; GPU (new) 13.739 Wh, peak 578.72 W, 32,021 MiB; UPS 21.646 Wh, peak 792 W (91 readings, 1 failed); RAM lowest 1.7 GB available, peak swap 8.9 GB. Outputs `assets/gen/clips/S07/S07_s120{1..4}.mp4`, `assets/gen/clips/S25/S25_s120{1..4}.mp4`; prompts `shots/prompts/S07_clip.txt`, `S25_clip.txt`. New `scripts/clip_sheet.py`: 2×2 review grids `video/out/clips-S07.mp4`, `clips-S25.mp4`. Seen in frames sampled across the grids (for the user, not a pick): S07's prompted pan carries all four off the steam stacks by the end; 1202 draws a camera tripod into the shot; 1204 morphs into a different building. S25: 1201 holds the queue nearly still; 1202–1204 have the queue start walking right; the sign stays legible in all.
- **S06 rethought.** Claude offered four alternatives with none of what made the freight car read that way (rail freight, ranks filing into a closed car, an unseen windowless destination): cargo ship, truck convoy, cargo plane, send-off parade. User chose **cargo ship**. `config/stills.json` `kf_S06_ship`: a dockside crane swings a cargo net of open crates of memory modules toward a 1940s freighter's hold, dockworkers with ropes seen from behind, crates on the quay, gulls. `scripts/logged.py` → `runs_aux/stills-keyframe-s06-ship/20261125-235421`: 4 stills (seeds 1101–1104, 1280×960), 48.4, 29.0, 29.2, 29.1 s; wall 149.6 s; GPU (new) 18.702 Wh, peak 575.76 W, 31,895 MiB; RAM lowest 2.1 GB, peak swap 7.8 GB. Sheet `video/out/keyframes-kf_S06_ship.png`. Seen (not a pick): garbled ship names on the bows of 1101 and 1102; some mid-ground faces in 1101, 1102, 1104. `config/clips.json` S06 now uses `kf_S06_ship` (the crane swings the load into the hold). The brief's S06 row still describes the freight car.
- The animatic now plays a V shot's picked clip in place of its card, with the GENERATED stamp: `scripts/build_timeline.py` copies `config/picks.json` "clips" into each V shot's `clip` (rebuilt; identical otherwise), `video/src/Animatic.jsx` `Clip` (OffthreadVideo from `public/gen/clips/`, black-and-white with its act). No clip picked yet.

## 74. 2026-11-26 — V shots: S25's clip picked; S06 clips from the cargo ship; S07 regenerated with the camera held still (animatic v8)

- User: "S07: regenerate / S25: 1201 / S06: 1104". `config/picks.json`: clip `S25` → `S25_s1201`; still `kf_S06_ship` → `kf_S06_ship_s1104`. S07's four takes (1201–1204) rejected; kept.
- S07's first takes all panned off the stacks and one drew a camera tripod (the prompt said "from a tripod"). `config/clips.json`: every shot's camera is now "a static locked-off camera" (S07's adds "that does not move or pan, the whole factory and its stacks staying in frame"; S06 keeps its slow push-in), and the shared negatives add "tripod, camera equipment, film crew, camera pan". `scripts/clips.py` now writes the negative into each prompt file and moves a changed prompt to `archive/prompts/` before writing the new one (S07's first prompt: `archive/prompts/S07_clip_20261126-000303.txt`). `scripts/clip_sheet.py` takes chosen seeds (`S07=1205,...`).
- `scripts/logged.py` → `runs_aux/clips-v2/20261126-000100` (`scripts/comfy_batch.sh`, two stages): S06 from `kf_S06_ship_s1104`, 7 s (seeds 1201–1204: 46.4, 23.5, 20.1, 20.0 s); S07 from `kf_S07_fab_s1101`, 6 s (seeds 1205–1208: 39.3, 20.1, 17.0, 17.5 s). Wall 221.4 s; GPU (new) 20.434 Wh, peak 580.65 W, 32,021 MiB; UPS 31.824 Wh, peak 765 W (134 readings, 2 failed); RAM lowest 1.1 GB available, peak swap 9.9 GB. Grids `video/out/clips-S06.mp4`, `video/out/clips-S07_s1205-1208.mp4`. Seen in sampled frames (for the user, not a pick): S07's camera now holds in all four, the steam moving; in S06 the crane lifts the load toward the ship in all four, with 1201 widening rather than pushing in and 1203 bringing the load down toward the quay.
- `video/public/gen/clips/S25_s1201.mp4` (hard link); timeline rebuilt (only S25's `clip` changes). Rendered `video/out/animatic_v8_540p.mp4` (218.43 s, 5.5 MB): S25 plays the clip, black-and-white, with the GENERATED stamp.

## 75. 2026-11-26 — V clips picked for S06 and S07; the brief's S06 row is the cargo ship (rev 65); animatic v9

- User: "S06: 1201 / S07: 1206", and "Yes, update the brief". `config/picks.json` clips: `S06` → `S06_s1201`, `S07` → `S07_s1206` (hard links in `video/public/gen/clips/`).
- Brief rev 64 → 65 (Claude Doc, edited in place): S06's picture now reads "Newsreel: a dockside crane swings a cargo net of crates full of memory sticks aboard a cargo freighter as dockworkers guide it with ropes (changed Nov 26 from chips marching into a freight car, which read Holocaust-adjacent)". Nothing else changed (the export differs from `docs/brief.md` only there, plus the export escaping "[dev]"); the mirror's S06 line updated to match. Timeline rebuilt (S06's picture text is the only change).
- Rendered `video/out/animatic_v9_540p.mp4` (218.43 s, 5.8 MB): S06 (the cargo ship, beside the S05 monitor), S07 and S25 play their picked clips, black-and-white, each with the GENERATED stamp.

## 76. 2026-11-26 — S18b: the old box's real requirement check, recorded on kepler (no YuE2 run attempted)

- User: "Kepler is back, keep going". Kepler up (GTX 970, 4096 MiB, compute 5.2, driver 580.178.04); its repo was at `a76a465` with a clean tree, pulled to current.
- New `scripts/requirement_check.py`: prints YuE2's README requirement (from `video/src/data/facts.json`, as `scripts/build_facts.py` read it on the new box), runs `nvidia-smi --query-gpu=name,memory.total,compute_cap`, asks PyTorch for the device's compute capability and native bf16 (`torch.cuda.is_bf16_supported(including_emulation=False)`), and prints a needs/has table and the verdict. It never imports or runs YuE2.
- `scripts/logged.py --box old` → `runs_aux/s18b-requirement-check/20261126-002531` (16.4 s): its PyTorch step was labelled `$ python -c 'import torch; ...'`, which reads as a typed command that wasn't; relabelled "PyTorch on this card (inside this script):" and re-run → `runs_aux/s18b-requirement-check/20261126-002610` (11.5 s; GPU (old) 0.045 Wh, peak 14.89 W, 227 MiB). Result: GPU memory needs 24 GB, has 4.0 GB (4096 MiB): NOT MET; BF16 needs 8.0+, has compute 5.2, native bf16 False: NOT MET; "NVIDIA GeForce GTX 970 does not meet YuE2's stated requirement. No YuE2 run attempted." The first folder is kept, superseded by the second.
- New `scripts/cast_json.py` (terminal.cast → output events, ANSI codes stripped, text as recorded) → `video/src/data/cast_s18b.json`. `video/src/Animatic.jsx` `TerminalShot`: S18b is the run's real terminal on the picked cabinet monitor (1103), full frame, black-and-white; the recording plays through by 60% of the shot and its last screen holds. `CabinetMonitor` takes `cols` to fit a 66-column terminal on the screen.
- Rendered `video/out/animatic_v10_540p.mp4` (218.43 s, 5.8 MB).

## 77. 2026-11-26 — M2: the round-trip check on YuE2's decoder (for the user's choice of Act 3's branch)

- Brief M2: "round-trip check of YuE2's decoder (log-spectral distance and onset error against clean audio, plus a listen)"; review: the user chooses branch A (the mender) or B (the reader).
- Clean audio: the ten 30 s Slakh2100 test excerpts (CC BY 4.0, 48 kHz stereo) music-deslop's M0 diagnostic left in `~/Code/music-deslop-data/m0_out/audio/`, beside their ACE-Step 1.5 VAE round-trips and MP3 128k/64k encodes. Read only; nothing in music-deslop or its data changed.
- New `scripts/m2_roundtrip.py`. Step 1, `roundtrip` (YuE's venv; `scripts/logged.py` → `runs_aux/m2-roundtrip/20261126-002717`): YuE2's VAE (`m-a-p/YuE2-Vae` @ `152733a1`, encoder and decoder, FP32) encodes each excerpt and decodes the posterior mean; 750 latent frames each, 0.17 s per track; wall 5.45 s; GPU (new) 0.137 Wh, peak 404.2 W, 4,685 MiB; UPS 0.341 Wh, peak 558 W. Step 2, `metrics` (music-deslop's venv, CPU): its `postfilter/eval/metrics.py` `paired_metrics`, imported read only, after FFT alignment (every lag 0). Recomputed ACE-Step and MP3 numbers match music-deslop's M0 `results.json` (ACE-Step LSD 6.8739, onset error 0.1750; MP3 128k 3.5994, 0.0531), so the comparison is like for like. Outputs `analysis/m2/20261126-002717/`: `results.json`, `roundtrip.json`, `listen.flac` + `listen.txt` (per track, the most percussive 4 s: clean, YuE2's round trip, ACE-Step's; 132 s), the decoded WAVs (gitignored).
- Means over the ten tracks (lower is better except the last column, 0 dB = same top end as clean):

| | LSD (dB) | MR-STFT | onset error | energy above 8 kHz |
| --- | --- | --- | --- | --- |
| YuE2 VAE | 6.44 | 1.27 | 0.169 | −1.36 dB |
| ACE-Step VAE | 6.87 | 1.24 | 0.175 | −0.26 dB |
| MP3 128k | 3.60 | 1.40 | 0.053 | −0.73 dB |
| MP3 64k | 6.78 | 2.80 | 0.160 | −2.53 dB |

- Reading: YuE2's decoder smears onsets about as much as ACE-Step's (onset error 0.169 against 0.175; lower on 9 of 10 tracks), 3.2 times MP3 128k's and close to MP3 64k's, and it takes more off the top end than ACE-Step's (−1.36 dB above 8 kHz against −0.26; lower on all ten). A round trip is the decoder's best case (YuE2's songs decode latents its language model writes). Waiting for the user's listen and their choice of branch.
- `scripts/manifest.sh` now covers `analysis/`.

## 78. 2026-11-26 — Act 3 is branch A (user); the existing restoration model on YuE2's output makes no measurable difference

- User: "Do A, and let's try the existing model". `scripts/m2_roundtrip.py` step `postfilter`: music-deslop's release chain (`postfilter.infer`, unmodified, branch `m1-data-pipeline` @ `68441e2`, its own venv), M6f (`music-deslop-data/release/m6f_10k.safetensors`), `--source other` (YuE2 isn't a named source; every source has strength 1.0 and the null latent embedding), on YuE2's ten round trips, ACE-Step's ten (its own decoder, for reference) and the raw take 4.
- `scripts/logged.py` → `runs_aux/m2-existing-model/`: failed in 0.07 s before any GPU work (the step was started with system Python, which has no numpy). → `runs_aux/m2-existing-model/` with music-deslop's venv: 21 files, about 4.5 s per 30 s track, 17.7 s for take 4 (203.4 s); wall 109.85 s; GPU (new) 7.712 Wh, peak 576.21 W, 4,121 MiB; UPS 11.299 Wh, peak 738 W (48 readings, 3 failed). `postfilter.json` records the runs.
- Measured from the audio (output minus input, against the input's level): YuE2 round trips changed by −39.0 to −40.6 dB, processed throughout (no second passed through); take 4 by −36.2 dB. ACE-Step round trips: −34.8 to −50.9 dB, with the chain's fallback passing the input through for 2–26 s of 30 on seven of ten tracks.
- Scored against the clean audio (`metrics` again → `results_m6f.json`; `results.json` unchanged), means over ten tracks:

| | LSD (dB) | MR-STFT | onset error | energy above 8 kHz |
| --- | --- | --- | --- | --- |
| YuE2 round trip | 6.443 | 1.275 | 0.169 | −1.362 dB |
| YuE2 + existing model | 6.441 | 1.275 | 0.169 | −1.276 dB |
| ACE-Step round trip | 6.874 | 1.238 | 0.175 | −0.260 dB |
| ACE-Step + existing model | 6.859 | 1.237 | 0.173 | −0.260 dB |

- Reading: on YuE2's output the existing model changes almost nothing measurable (onset error unchanged, +0.09 dB above 8 kHz), and little more on ACE-Step's, the decoder it was trained for; its model card says as much ("No transient gain on average"; its gain is less warble). Brief branch A calls for retraining on YuE2-decoder pairs. That needs the training audio rebuilt: music-deslop's prepared Slakh audio was deleted (manifests kept), the archive (`music-deslop-data/raw/slakh_full/slakh2100_flac_redux.tar.gz`, 104 GB) remains; its notes put a full 200k-step run at about 8–9 h on the 5090, and M6f shipped at 10k steps. Waiting for the user's listen (`analysis/m2/20261126-002717/listen_m6f.flac`, 194.4 s: per track clean / YuE2 / YuE2 + model, then take 4 raw and with the model, 10 s from 30, 95 and 150 s) and go-ahead.

## 79. 2026-11-26 — M8y data: YuE2-decoder training pairs for the restoration model

- User: "Yes, retrain". In `~/Code/music-deslop` (outside `~/Projects`), a new **local** branch `ryr-yue2` from `m1-data-pipeline` @ `68441e2`, commit `d904ff8`, no upstream, not pushed (standing instruction: don't update music-deslop's remote): `postfilter/data/roundtrip.py` `load_vae` loads YuE2's VAE when given a local snapshot (`YuE2VAEAdapter`: diffusers' `encode(x).latent_dist` / `decode(z).sample` calls; same 64 × 25 frames/s latents; FP32; YuE2's 1920·T − 64 sample output zero-padded to 1920·T; checked on a 6 s Slakh test crop on the CPU: lag 0); `latent_blur.py` uses the same loader. `postfilter/configs/data_yue2.yaml` (data.yaml's recipe, 4 windows per Slakh track instead of 20, root `prepared_yue2`) and `postfilter/configs/m8y.yaml` (M6f's settings; root `prepared_yue2`; p_vae 0.9, p_identity 0.1, no pool; latent dropout 0.2 as M6f; 20k steps; checkpoints every 2.5k, all kept). Note in its `docs/ai-history/2026-11-26 0050 m8y-yue2-finetune.md`.
- Slakh2100 redux: only `train/*/mix.flac` and `validation/*/mix.flac` extracted from `music-deslop-data/raw/slakh_full/slakh2100_flac_redux.tar.gz` (104 GB) into `music-deslop-data/raw/slakh2100_flac_redux/` (1,289 + 270 mixes, 17 GB, 3.4 min). Test tracks stay in the archive, so M2's ten test excerpts are unseen.
- `postfilter.data.prepare` (CPU, 20 workers, 5.9 min) → `music-deslop-data/prepared_yue2/`: 9,370 clean 6 s segments, all CC BY 4.0 (train 4,970 instrumental, 1,586 vocal over instrumental, 793 solo vocal, 397 dry vocal; validation 1,043 / 332 / 166 / 83), from 1,558 Slakh tracks plus VocalSet and VCTK.
- `scripts/logged.py` → `runs_aux/m8y-data/20261126-005444`: `postfilter.data.roundtrip` with YuE2's VAE (`m-a-p/YuE2-Vae` @ `152733a1`; mean and posterior-sample decodes plus latents for all 9,370; 7 with |lag| 2–3 samples, which the loader drops), then `postfilter.data.latent_blur` (blurred YuE2 latents decoded by YuE2's decoder, train and validation, 9,370). Wall 905.6 s; GPU (new) 127.236 Wh, peak 567.06 W, 16,069 MiB; UPS 172.605 Wh, peak 756 W (5 failed readings). `prepared_yue2` is 37 GB; 131 GB free after.

## 80. 2026-11-26 — M8y smoke test (60 steps)

- `scripts/logged.py` → `runs_aux/m8y-smoke/20261126-011518`: `postfilter.train_flow --config postfilter/configs/m8y.yaml --init music-deslop-data/e2e_eval/ckpts/m6f_step0010000.pt --steps 60 --run-dir music-deslop-data/runs/m8y_smoke`. 7,740 training items (6 dropped for alignment), 33.7M parameters. Identity baseline on YuE2 validation crops: LSD 6.806, onset error 0.184, −1.07 dB above 8 kHz. Validation at step 60 ran (still in warm-up, worse than identity: LSD 7.088) and completed; PyTorch's allocator logged out-of-memory retries during validation (peak 29,133 MiB of 32 GB) without failing. Wall 293.3 s; GPU (new) 25.217 Wh, peak 524.35 W; UPS 39.468 Wh, peak 783 W (8 failed readings). The full 20k-step run started after.

## 81. 2026-11-26 — M8y trained: M6f fine-tuned on YuE2's decoder, 20k steps

- `scripts/logged.py` → `runs_aux/m8y-train/20261126-012030`: `postfilter.train_flow --config postfilter/configs/m8y.yaml --init music-deslop-data/e2e_eval/ckpts/m6f_step0010000.pt` (music-deslop branch `ryr-yue2` @ `d904ff8`). 20,000 steps, batch 16, 72–98 items/s; checkpoints `music-deslop-data/runs/m8y/ckpt/step_0002500.pt` … `step_0020000.pt` (all eight kept, 4.2 GB with `best_ema.pt`). Wall 5,777.6 s (1 h 36 min, with eight validations); GPU (new) 729.444 Wh, peak 578.84 W, 31,877 MiB; UPS 1,116.333 Wh, peak 927 W (54 of 5,671 readings failed). PyTorch's allocator logged out-of-memory retries during validations without failing.
- Validation (model only, temperature 1, no post-processing; YuE2 validation crops; identity in brackets): plain set LSD 6.917 → 6.830 by 20k (6.806), MR-STFT 1.164 → 1.051 (1.243), onset error 0.199 → 0.198 (0.184), above 8 kHz −0.41 → −0.85 dB (−1.07); latent-blur set LSD 7.274 → 7.091 (7.294), onset error 0.278 → 0.254 (0.297), above 8 kHz −2.38 → −2.12 dB (−3.08). Its composite picks step 15,000 (`best.json`, score 1.0978). The deciding test is M2's ten unseen excerpts through the release chain (next entry).

## 82. 2026-11-26 — M8y judged on M2's unseen excerpts and on take 4: a small gain on round trips, none on the song

- `scripts/m2_roundtrip.py` step `checkpoints` (new): each checkpoint through music-deslop's release chain (`postfilter.infer --source other`, branch `ryr-yue2`) on YuE2's round trips of M2's ten unseen Slakh test excerpts and on take 4, scored against the clean audio → `analysis/m2/20261126-002717/results_checkpoints.json`. `scripts/logged.py` → `runs_aux/m8y-eval/20261126-025708`: 8 checkpoints × 11 files; wall 780.4 s; GPU (new) 42.379 Wh, peak 577.7 W, 4,661 MiB; UPS 75.614 Wh, peak 756 W (24 of 760 readings failed).
- Means over the ten excerpts (lower is better; above 8 kHz, 0 dB = clean):

| | LSD (dB) | MR-STFT | onset error | above 8 kHz |
| --- | --- | --- | --- | --- |
| YuE2 round trip | 6.4433 | 1.2746 | 0.1687 | −1.362 dB |
| + M6f (existing) | 6.4415 | 1.2753 | 0.1689 | −1.276 dB |
| + M8y 2,500 | 6.4421 | 1.2743 | 0.1689 | −1.294 dB |
| + M8y 5,000 | 6.4399 | 1.2745 | 0.1688 | −1.235 dB |
| + M8y 7,500 | 6.4365 | 1.2748 | 0.1687 | −1.114 dB |
| + M8y 10,000 | 6.4350 | 1.2746 | 0.1686 | −1.022 dB |
| + M8y 12,500 | 6.4333 | 1.2750 | 0.1685 | −1.038 dB |
| + M8y 15,000 | 6.4315 | 1.2756 | 0.1685 | −1.006 dB |
| + M8y 17,500 | 6.4309 | 1.2757 | 0.1686 | −1.095 dB |
| + M8y 20,000 | 6.4307 | 1.2769 | 0.1685 | −1.115 dB |

- On take 4 (measured from the audio against the raw take): the release chain's fallback passed the input through for 0 s (2,500) rising to 57 s (10,000), 103 s (15,000) and 81 s (20,000) of 203 s; the change stays −33 to −37 dB below the music, and the treble above 8 kHz moves −0.05 to −0.14 dB (M6f: −0.04 dB). `runs_aux/m8y-take4-nofallback/20261126-031836` (`--no-fallback`, steps 15,000 and 20,000; wall 35.2 s, GPU (new) 3.054 Wh): the change grows to −27.2 / −27.3 dB and the treble falls 0.49 / 0.42 dB.
- Reading: fine-tuned on YuE2's decoder, the model gives back about a third of a dB of top end on round trips of real audio (−1.36 → −1.01 dB at 15,000, the validator's pick too) with LSD 0.012 lower and onset error unchanged; on the generated song it either backs off (the fallback) or darkens it. Branch A's gate is that the improvement is audible; on these numbers it isn't there yet. `analysis/m2/20261126-002717/listen_m8y.flac` (225.6 s; cue sheet `listen_m8y.txt`): per excerpt clean / YuE2 / YuE2 + M8y 15,000; then take 4 raw / with M8y 15,000 / with the fallback off, 10 s from 0:30, 1:35 and 2:30. Waiting for the user's listen and decision.

## 83. 2026-11-26 — M8y and the song in music-deslop's audition tool, for the user's own A/B

- User: "Put both the model and the song in music-deslop's audition tool so I can compare honestly".
- **Tracks:** music-deslop's `postfilter.eval.e2e import` added take 4 (`runs/new/song/20261125-144622-render/take-4_seed-1073551200.flac`, sha256 `6e3e62bf…`) and the user's rough mix of 2026-11-25 (`audio/mix/rough_2026-11-25/ration-your-ram.wav`, `3c974927…`) to its audition set as `ration-your-ram-take-4` and `ration-your-ram-rough-mix` (generator "other", as in entry 82; `music-deslop-data/e2e_eval/manifest.json`, now 15 active tracks). M8y step 15,000 (the validator's pick, entry 81) copied to `e2e_eval/ckpts/m8y_step0015000.pt` (sha256 matches `runs/m8y/ckpt/step_0015000.pt`).
- **Sweeps:** new `scripts/audition_sweeps.sh`, which runs only music-deslop's own `e2e sweep` and `e2e depump`, with the settings of its M6f release sweep: batch 4, 18 kHz input lowpass, energy_match up, temperature 0; de-pump with a 1.5 dB cut cap, gain smoothed 0.333 oct × 5 frames, fallback 0.25–0.4. `scripts/logged.py` → `runs_aux/audition-sweeps/20261126-075251`: wall 1,180.6 s; GPU (new) 40.164 Wh, peak 578.7 W, 9,183 MiB; UPS 79.053 Wh, peak 756 W (37 of 1,181 readings failed).
- **New sweeps** under `music-deslop-data/e2e_eval/sweeps/` (13.5 GB):
  - M8y over all 15 tracks: model only (`m8y_step0015000_t0_lp18`), the release chain (`…_dp_cut1.5_sm0.333x5_fb`), and the same with the fallback off (`…_dp_cut1.5_sm0.333x5`).
  - M6f over the song's two: `m6f_step0010000_t0_lp18_ryr`, `…_ryr_dp_cut1.5_sm0.333x5_fb`, `…_ryr_dp_cut1.5_sm0.333x5`.
  - M6f's release sweep of music-deslop's 13 tracks already existed (`m6f_step0010000_t0_lp18_dp_cut1.5_sm0.333x5_fb`). No existing sweep was written to.
  - M6f's no-fallback sweep of those 13 has no audio (deleted in music-deslop on 2026-10-19), so that pair can only be heard on the song's two.
- **Tool change** (music-deslop `postfilter/eval/audition.html`, local branch `ryr-yue2` @ `39ea383`, not pushed): slot labels name the run and chain as well as the step (e.g. "m8y 15k t0_lp18_dp_cut1.5_sm0.333x5_fb · s1.00"). Before, the release chain and the no-fallback chain of one checkpoint were both "15k · s1.00", in the blind reveal and in logged picks too.
- **Server:** http://192.168.122.107:8765/ (`postfilter.eval.audition --host 192.168.122.107`). Checked headless: take 4 loads with input + 3 chains, each label distinct, and blind mode hides the labels. Blind picks and notes go to `music-deslop-data/e2e_eval/listening_log.jsonl`.
- **Measured from the audio** (new `scripts/audition_summary.py` → `analysis/audition/20261126-081334/summary.json`, CPU). Each cell: seconds left untouched (1 s windows whose change is below −100 dBFS) / track seconds, change against the input in dB, change in energy above 8 kHz in dB:

| track | M6f release | M8y release | M6f no fallback | M8y no fallback |
| --- | --- | --- | --- | --- |
| end-of-the-show-suno | 0/359 s, −34.1, −0.05 | 293/359 s, −43.9, −0.01 | — | 0/359 s, −22.6, −0.45 |
| field-of-humming-things-suno | 38/238 s, −34.0, −0.08 | 157/238 s, −37.0, +0.05 | — | 0/238 s, −22.1, −0.13 |
| folks-like-us-suno | 3/141 s, −33.4, −0.00 | 75/141 s, −35.9, +0.02 | — | 0/141 s, −22.5, −0.21 |
| ghost-in-the-machine-suno | 0/190 s, −34.2, +0.01 | 73/190 s, −33.0, +0.06 | — | 0/190 s, −23.5, +0.01 |
| grading-ghosts-suno | 0/196 s, −36.5, +0.02 | 0/196 s, −31.3, +0.23 | — | 0/196 s, −31.3, +0.23 |
| lgtm-suno | 0/305 s, −33.0, −0.05 | 285/305 s, −49.5, −0.00 | — | 0/305 s, −20.8, −0.47 |
| nine-hundred-acres-ace | 36/365 s, −33.9, −0.13 | 256/365 s, −43.1, −0.02 | — | 0/365 s, −24.1, −0.72 |
| nine-hundred-acres-elevenmusic | 33/255 s, −32.4, −0.12 | 218/255 s, −42.1, +0.01 | — | 0/255 s, −21.7, −0.52 |
| nobody-wrote-this-song-suno | 0/155 s, −34.5, +0.02 | 57/155 s, −33.1, +0.07 | — | 0/155 s, −22.5, −0.01 |
| read-only-suno | 0/196 s, −35.1, +0.01 | 116/196 s, −36.2, +0.01 | — | 0/196 s, −22.5, −0.10 |
| run-it-again-suno | 0/287 s, −34.2, −0.04 | 189/287 s, −38.7, −0.02 | — | 0/287 s, −22.6, −0.47 |
| sandbox-rhapsody-suno | 0/323 s, −34.1, −0.00 | 157/323 s, −35.6, +0.01 | — | 0/323 s, −22.0, −0.14 |
| sanding-the-truth-suno | 0/292 s, −32.3, −0.09 | 19/292 s, −29.6, +0.18 | — | 0/292 s, −27.7, +0.17 |
| ration-your-ram-take-4 | 0/203 s, −36.2, +0.02 | 103/203 s, −36.9, −0.03 | 0/203 s, −36.2, +0.02 | 0/203 s, −27.2, −0.42 |
| ration-your-ram-rough-mix | 52/256 s, −36.2, +0.01 | 147/256 s, −36.7, −0.03 | 52/256 s, −36.2, +0.01 | 52/256 s, −27.1, −0.42 |

- **Notes on the table:**
  - The rough mix's last 52 s (204–256 s) are digital silence, untouched by every chain. Of its 204 s of audio, M8y's release chain passes 95 s through.
  - On music-deslop's 13 tracks, the release chain's fallback passes the input through for 110 of 3,302 s with M6f (3.3%, at most 38 s on one track) and 1,895 s with M8y (57.4%; over half the track on 8 of 13). So fine-tuned on YuE2's decoder, the model's raw output turns noisy on the other generators' music far more often, and the chain hands back the input there.
  - With the fallback off, M8y changes the music by −20.8 to −31.3 dB and lowers the energy above 8 kHz on 12 of 15 tracks (−0.72 to +0.23 dB).
  - M6f's fallback never engaged on take 4, so its two chains are the same there.
- Unheard by me. Which (if any) sounds better is the user's call in the tool; Act 3 waits on it.

## 84. 2026-11-26 — nvidia-smi on the new box while M8y2 trains (for the S shots)

- User, mid-run: "you may also want an `nvidia-smi` capture from right now, while the training is running", with their own capture pasted (08:57:40), saved verbatim to `assets/captures/20261126-085740_nvidia-smi_user.txt`: RTX 5090 at 573 W of 575 W, 82 °C, fan 80%, 100% utilization, 31,583 of 32,607 MiB, the training's `.venv/bin/python` holding 31,258 MiB.
- `scripts/logged.py` → `runs_aux/nvidia-smi-training/20261126-085954` (`nvidia-smi; sleep 5; nvidia-smi`, so there's a `terminal.cast` to typeset): 574 W of 575 W, 98%, 75–80 °C. The UPS read 95–100% of its 900 W rating over those 5 s (peak 900 W, status ONLINE). The figures cover the whole GPU, so they're the training's: wall 5.07 s, GPU (new) 0.795 Wh, UPS 0.967 Wh.
- Candidates (the user's call): S28 (the new box under load, "wattmeter on the wall") and S32 (the UPS near its rating). The last training run (entry 81) held the UPS at or above 100% for 56 readings (peak 103%) without an overload status.

## 85. 2026-11-26 — Animatic v11: S10, S24 and S27a from real recordings, the grade and transitions, a first end card

- User: "Yes go ahead" (the parts that need neither the user nor the GPU, while M8y2 trains).
- **S10** (`video/src/scenes/Scenes3.jsx` `TerminalThermo`): the 970's real terminal from its one finished run (`runs/old/intro/20261105-105703/terminal.cast` → `video/src/data/cast_s10.json`, `scripts/cast_json.py`) on the user's cabinet monitor, beside the thermometer (same run's nvidia-smi log). **The brief's "real progress bar" doesn't exist**: through the DiT diffusion the run printed nothing for 87.0 s (74.08 s → 161.07 s in the recording). So the recording plays up to that line and holds, while "no new output for m:ss" counts that recorded silence. Per the brief ("The script follows the real results"), S10 shows the stall.
- **S24** (`BatchThenTime`): the render run that made take 4 (`cast_take.json`, the run S05 shows) fast-forwarded to its last line for the first 40% of the shot, then the time card. The review-page beat (the user picking a take) waits on the user's call: their own screen recording, or a headless capture without clicks.
- **S27a** (`ReviewScroll`):
  - New `scripts/review_capture.mjs`, a read-only capture of the real review page. A local review server ran on 127.0.0.1:8779. Every request other than a GET to that server or to the page's Google Fonts was aborted (only abcjs was blocked), and nothing was clicked. `takes.json`'s sha256 was the same before and after.
  - The first capture (`archive/review_capture/20261126-085552`) took its clip in viewport coordinates, which gave the top of the page, and ran without the page's fonts. It was superseded by `assets/gen/review/20261126-085701`.
  - New `scripts/build_review_strip.py` builds `video/public/gen/review_act2a.png` (1232 × 10,930) and `video/src/data/review_act2a.json`: Verse 1, Verse 1 + Chorus and "song take" in page order, cut above the YuE2 batch at the bottom of "song take" (Act 2b). That leaves exactly the 73 ACE-Step takes, 38 of them rejected with the user's notes.
  - The page's new-box column scrolls through the cabinet monitor.
  - Under the line, six snatches (11 frames each, volume 0.3, faded) play, each the take centred on screen at that moment, from its middle; that rule decides which takes sound. Each take is hard-linked into `video/public/gen/act2a/`. Measured in the render: the snatches sit 12.8 dB under the mix there (elsewhere v10 and v11 differ by −29.9 dB, encoding only).
- **Grade** (`video/src/Animatic.jsx`):
  - Black-and-white for Acts 1 and 3. Faded two-strip Technicolor for Act 2 (S28–S32): an SVG colour matrix with no true blue and slightly lifted blacks.
  - Over the whole picture: grain (a new noise field each frame), gate weave (about ±1.5 px), flicker (±3%), a soft vignette, and dust specks on about 22% of frames with a hair on about 3%. All of it is seeded per frame, so renders repeat.
  - Captions stay steady above it.
- **Transitions** (brief, Transitions):
  - iris into S06 as the S05 monitor slides in;
  - the spinning newspaper from S10 to S11: an invented paper, "The Daily Allocation", headline "RATIONING BEGINS", Verse 1's line as the subhead, greeked body, no numbers. It spins in over S10's last 14 frames and lands on S11's first frame;
  - S28 blooms into colour over 12 frames;
  - S33 drains back over 12 frames;
  - whip pan from S37 to S38 (6 + 6 frames, horizontal blur);
  - iris close from S40 into the end card.
- **End card** (`EndCard`, 15 s), in the brief's order:
  - **Logs:** the production log's entry titles scroll as typewriter text.
  - **Totals** (new `facts.json` `endcard`, from the run folders):
    - GTX 970, ACE-Step: 3 runs, 2 failed, 3:31, 4.4 Wh.
    - Its Act 3 run: to come.
    - YuE2: 4 runs, 9:39, 56.5 Wh.
    - Qwen3-TTS: 5 runs, 3:30, 7.3 Wh.
    - Act 2a: 20 batches, 73 takes, none chosen, 56.3 Wh generating.
  - **Disclosure** with a still of the review page: 103 new-box takes (83 music, 20 voice), 6 scores (2 edits, 2 approved), 3 takes chosen.
  - **Sources:** each on-screen claim and whether its link is in yet.
  - **"SERIES TITLE TO COME":** the brief names no series title.
  - **The optional quote (item 5):** waits on the user, not shown.
- **Fixed, a bug since entry 71:** inside the animatic's shot Sequences, Remotion's `useVideoConfig()` returns the whole composition's length (5242 frames, checked at S10), not the shot's. So every G scene that timed its animation from it barely moved in v10: S08, S10, S24, S26, S27, S27b and S29 (the receipt's marks never appeared). New `video/src/shot.js` (`ShotDuration`, `useShotDuration`): each shot provides its own length, and the scenes read it. Checked: the receipt's marks and the thermometer now run within their shots.
- Also: `CabinetMonitor` moved to `video/src/Monitor.jsx` (it can now show a captured page), with `castAt`, which honours carriage returns.
- `docs/sources.md`: S10, S24, S27a, END and the ration-book stamps.
- Rendered `video/out/animatic_v11_540p.mp4` (218.43 s, 45 MB; v10 was 5.6 MB, so the grain costs bitrate). CPU only (Remotion's Chrome); the GPU was training M8y2 throughout.

## 86. 2026-11-26 — Props for the camera shots

- User: "also make the props" (the printables Claude offered for S01/S02, S11/S14 and S18).
- New `video/src/props/Props.jsx`, registered in `video/src/Root.jsx` as one-frame compositions (`PropPosterTabs`, `PropPosterFront`, `PropPosterRation`, `PropBookOutside`, `PropBookInside`, `PropScrapLabel`), rendered with `remotion still` at 300 dpi to `deliverables/props_2026-11-26/` (PNGs and `props_print_letter_300dpi.pdf`, six pages; out of git, in `MANIFEST.sha256`; README with what each is for and how to print and fold).
- **Posters** (US Letter portrait):
  - "LOOSE TABS SINK SHIPS", the brief's S02 caption: a browser tab going down like a ship.
  - "YOUR MEMORY IS NEEDED AT THE FRONT", Verse 1: a memory stick before red rays.
  - "RATION YOUR RAM / A Public Service Message", S03's title: a perforated stamp.
- **Ration book** (US Letter landscape, folded):
  - The outside: the back with the chorus line, and the front cover "MEMORY RATION BOOK · HOME BUILDERS' ISSUE".
  - The inside: rules from the song, and the stamps.
  - The stamps add up to the GTX 970's memory from `facts.json` (`docs/setup.md`): seven 512 MB stamps for the 3.5 GB at full speed, and one black 512 MB stamp, "slow as tar", for the last half-gig.
- **Scrap-bin label** (US Letter landscape): "SCRAP DRIVE · FOR THE DATA CENTERS", S18.
- The issuer, "Home Builders' Memory Board", is invented. No real agency, seal or masthead appears, and no slogan is credited to anyone. Previewed at quarter size and fixed twice: "SINK SHIPS" was cream on cream, and the title poster's stamp overlapped its headline.

## 87. 2026-11-26 — Animatic v12: the censor stamp made round, "GENERATED LOCALLY" around a chip

- User: "The real censor stamps are round, and read "PASSED BY CENSOR" in circular lettering around a seal. Make the GENERATED stamp closer to this: "GENERATED LOCALLY" around a seal evoking a GPU or RAM".
- `video/src/Animatic.jsx` `Stamp`: an SVG rubber stamp in the brief's red, rotated −11°, 290 px across in the 1440 px picture, at the top right of every V shot for the whole shot.
  - A double outer ring, with "GENERATED" around the top arc and "LOCALLY" around the bottom, a star at each side.
  - Inside an inner ring, the seal: a chip with six pins on each side and a 4 × 4 grid of cores on its die.
  - Worn-ink texture from a fixed noise, so it doesn't crawl.
- **Fixed, a regression from v11:** v11's grade wrapped the whole shot, so the stamp went grey with the footage. The stamp now has its own layer above the grade (`StampLayer`), so it stays red. In S06 the layer follows the picture as it docks beside the S05 monitor and opens with the picture's iris, so it can't sit on black before the picture is there.
- Checked at S06 (docked, and in the iris), S07 and S25. Rendered `video/out/animatic_v12_540p.mp4` (218.43 s, 47 MB).
- The brief's Visual system still describes "a red, slightly rotated rectangular stamp reading 'GENERATED'". Not changed; that waits on the user.

## 88. 2026-11-26 — Brief rev 67 (the round stamp); 3D-printable memory and SSDs for the S18 scrap bin

- **Brief:** the user said "Yes go ahead", so the brief's two stamp lines were rewritten for the round "GENERATED LOCALLY" stamp (direct edit, rev 65 → 67). `docs/brief.md` was patched to match.
- **3D props.** User: "I have 4 sticks of dead DDR4 to put in the box live, but it looks a little empty. Make me models of DDR3, 4, 5, and NVMe and 2.5" SSDs for me to 3D print. I have gray, black, clear, white, and yellow filament, and can switch colors at layer boundaries."
  - New `scripts/props3d.py` (Blender 5.2.5, headless; exact booleans) → `deliverables/props3d_2026-11-26/`: five STLs, `models.json`, `README.md`, and two previews (Cycles on the CPU; the GPU was training M8y2).
  - The five STLs are DDR3, DDR4 and DDR5 DIMMs, an M.2 2280 NVMe and a 2.5" SATA SSD. Each is one closed solid in mm (0 non-manifold edges), printed flat with no supports, at 0.2 mm layers.
- **Colour by height**, so a single-extruder printer only needs filament changes at fixed heights:
  - Memory sticks: gray board 0–1.2 mm, yellow 1.2–1.4 (the contacts, plus a hairline at each chip's foot), black chips 1.4–2.2, white label 2.2–2.4, black text 2.4–2.6.
  - M.2: black board 0–0.8, yellow 0.8–1.0, black chips 1.0–1.8, white label, black text.
  - 2.5" SSD: black or gray body 0–7.0 (the SATA recess with power and data blades; M3 holes on the sides and underneath), white label 7.0–7.2, black text 7.2–7.4.
  - Clear isn't used.
- **Outlines are real**; contact pitch, chip layouts, the DDR4/DDR5 key positions and the SSD's hole positions are approximate, and the README says which. The text is generic ("DDR3", "NVMe", "SOLID STATE DRIVE"): no brands, no capacities.
- **The previews** render the exported solids, coloured by height as the filament changes will colour them. The first versions rendered the parts before the SSD's cuts, and an empty material slot left them white; both are fixed.
- STLs and PNGs are out of git (`.gitignore`) and listed in `MANIFEST.sha256`.

## 89. 2026-11-26 — The 3D props made support-free

- User: "Check for overhangs and things that might require supports -- this really shouldn't need them. It looks suspicious under the labels in particular, and get rid of the connector on the 2.5" SSD (the hole is fine and will print on my printer)".
- **Checked on the STLs** (facets above the bed facing down more steeply than 45°), and the user was right:
  - every label bridged the gaps between chips: z 2.18 on the sticks, 124–271 mm²; DDR5's label crossed the 26 mm gap over the power chip;
  - the M.2's sticker bridged between its two NAND chips: z 1.78, 172 mm²;
  - the SSD's connector recess and blades needed support: z 2.4–5.0, with the screw holes, 435 mm².
- **Fixed** (`scripts/props3d.py`):
  - Each DIMM label now spans two neighbouring chips (DDR5: the pair right of the power chip) and rests on a black backing its own size at chip height. The M.2's sticker rests on a backing too.
  - The SSD's SATA connector is gone.
  - The four holes underneath end in 53° cones instead of flat 3 mm ceilings.
  - `overhangs()` runs on every build and goes into `models.json`. Faces under 0.01 mm² are skipped: the boolean leaves 48 zero-width slivers on the seam where each cone meets its hole, 0.03 mm² in all.
- **Result:** the three sticks and the M.2 have no overhangs. The SSD keeps only the tops of its four side screw holes (36.9 mm², 4.1–4.5 mm up), which the user said print fine. 0 non-manifold edges throughout. The previous STLs, previews and `models.json` are in `archive/props3d_v1/`.

## 90. 2026-11-26 — M8y2: M8y trained 40k more steps

- User, after the A/B in the audition tool: "I'm able to hear the difference between the input and the previous version of the model. The noise artifacts in the retrained model seem like something that would go away with more iteration; try it."
- music-deslop `postfilter/configs/m8y2.yaml` (local branch `ryr-yue2` @ `e3bde98`): M8y's settings and data, `--init` from M8y's step-20,000 weights (generator and EMA; a fresh optimizer and schedule, 1,000-step warm-up to 1e-4, cosine to 1e-5), 40,000 steps, validation and checkpoints every 5,000, all kept.
- `scripts/logged.py` → `runs_aux/m8y2-train/20261126-084835`: exit 0. Wall 8,598.7 s (2 h 23 min); GPU (new) 1,243.492 Wh, peak 579.8 W, 31,583 MiB; UPS 1,873.557 Wh, peak 936 W, past its 900 W rating (59 of 8,452 readings failed). The allocator logged a recoverable out-of-memory retry at the start, as M8y's run did (3 times there); training went on.
- Validation (model only, temperature 1, no post-processing; same sets as entry 81):

| step | composite | LSD | MR-STFT | onset error | above 8 kHz | wobble |
| --- | --- | --- | --- | --- | --- | --- |
| M8y 20k (start) | 1.1020 | 6.830 | 1.051 | 0.1985 | −0.85 dB | 0.845 |
| 5k | 1.0899 | 6.830 | 1.047 | 0.1982 | −0.81 dB | 0.845 |
| 10k | 1.0959 | 6.828 | 1.043 | 0.1977 | −0.82 dB | 0.836 |
| 15k | 1.1007 | 6.820 | 1.029 | 0.1974 | −0.89 dB | 0.827 |
| 20k | 1.0978 | 6.809 | 1.029 | 0.1971 | −0.88 dB | 0.808 |
| 25k | 1.0897 | 6.802 | 1.027 | 0.1968 | −0.84 dB | 0.805 |
| 30k | 1.0849 | 6.800 | 1.032 | 0.1967 | −0.84 dB | 0.797 |
| 35k | 1.0833 | 6.795 | 1.036 | 0.1966 | −0.84 dB | 0.789 |
| 40k | 1.0857 | 6.794 | 1.029 | 0.1966 | −0.89 dB | 0.788 |

- Small, steady gains on validation, and the wobble measure falls through the run. The composite picks step 35,000 (`runs/m8y2/best.json`). Step 5k's row and M8y's last row differ only by the fresh optimizer. The deciding tests are next: M2's unseen excerpts and take 4 through the release chain, then the audition sweeps for the user's ears.

## 91. 2026-11-26 — M8y2 judged on M2's unseen excerpts and on take 4: more training made the song's noise worse

- `scripts/m2_roundtrip.py` step `checkpoints`: the summary now keeps every checkpoint scored before (their outputs are on disk) instead of only that run's. All eight M8y2 checkpoints went through the release chain (`postfilter.infer --source other`) on YuE2's round trips of the ten unseen Slakh excerpts and on take 4 → `analysis/m2/20261126-002717/results_checkpoints.json`. `scripts/logged.py` → `runs_aux/m8y2-eval/20261126-111241`: wall 884.0 s; GPU (new) 42.995 Wh, peak 577.4 W, 4,661 MiB; UPS 83.111 Wh, peak 747 W (33 of 884 readings failed).
- Means over the ten excerpts (lower is better; above 8 kHz, 0 dB = clean). YuE2's round trip alone: LSD 6.4433, MR-STFT 1.2746, onset error 0.1687, −1.362 dB.
- Take 4: measured from the audio against the raw take, in 1 s windows. A window whose change is below −100 dBFS was passed through untouched; this reproduces entry 82's 103 s for M8y 15k, and gives 80 s for M8y 20k where entry 82 had 81.

| checkpoint | LSD | MR-STFT | onset error | above 8 kHz | take 4 passed through | take 4 change | take 4 above 8 kHz |
| --- | --- | --- | --- | --- | --- | --- | --- |
| M6f (released) | 6.4415 | 1.2753 | 0.1689 | −1.276 dB | 0 of 203 s | −36.2 dB | +0.017 dB |
| M8y 15k | 6.4315 | 1.2756 | 0.1685 | −1.006 dB | 103 s | −36.9 dB | −0.027 dB |
| M8y 20k | 6.4307 | 1.2769 | 0.1685 | −1.115 dB | 80 s | −35.1 dB | −0.025 dB |
| M8y2 5k | 6.4299 | 1.2745 | 0.1684 | −0.947 dB | 125 s | −41.1 dB | −0.036 dB |
| M8y2 10k | 6.4347 | 1.2743 | 0.1691 | −1.059 dB | 145 s | −45.2 dB | −0.019 dB |
| M8y2 15k | 6.4376 | 1.2749 | 0.1690 | −1.221 dB | 156 s | −46.5 dB | −0.012 dB |
| M8y2 20k | 6.4385 | 1.2755 | 0.1688 | −1.196 dB | 166 s | −47.3 dB | −0.010 dB |
| M8y2 25k | 6.4269 | 1.2757 | 0.1699 | −1.307 dB | 165 s | −47.1 dB | −0.010 dB |
| M8y2 30k | 6.4306 | 1.2751 | 0.1703 | −1.285 dB | 169 s | −48.4 dB | −0.006 dB |
| M8y2 35k (validator's pick) | 6.4364 | 1.2752 | 0.1691 | −1.231 dB | 169 s | −49.1 dB | −0.005 dB |
| M8y2 40k | 6.4348 | 1.2749 | 0.1698 | −1.239 dB | 182 s | −49.7 dB | −0.004 dB |

- **On take 4,** the release chain's fallback (it hands back the input wherever the raw output's 2 s warble turns noisy) passed more of the song through the longer the model trained: 103 s at M8y 15k, 169 s at M8y2 35k, 182 of 203 s at 40k. So by the chain's own detector, more training made the noise on the song worse, not better.
- **On the unseen excerpts,** the top-end gain shrank back toward the round trip's −1.362 dB (−1.006 → −1.231 dB at 35k), and onset error rose a little (0.1685 → 0.1691).
- **Only the validation crops kept improving** (entry 90), and they come from the training data's own distribution. That reads as fitting the training set, not converging on the song.
- Unheard by me. Next: M8y2 35k and 40k into the audition tool, with and without the fallback, so the user can hear what the numbers say.

## 92. 2026-11-26 — M8y2 35k and 40k in music-deslop's audition tool

- New `scripts/audition_sweeps_ckpt.sh <run> <step>...`: the same sweeps as entry 83 for any checkpoint. It copies the checkpoint to `e2e_eval/ckpts/<run>_step<N>.pt`, runs music-deslop's own `e2e sweep` (release settings) over all 15 active tracks, then `e2e depump` with the fallback (the release chain) and without it. It refuses to touch an existing sweep.
- Checkpoints by rule: the validator's pick (35,000) and the last (40,000). `scripts/logged.py` → `runs_aux/audition-sweeps/20261126-112830`: wall 1,947.6 s; GPU (new) 71.818 Wh, peak 579.4 W, 9,204 MiB; UPS 143.415 Wh, peak 783 W (16 of 1,948 readings failed). New sweeps `m8y2_step0035000_t0_lp18[_dp_cut1.5_sm0.333x5[_fb]]` and the same for `0040000` (24.3 GB in all under `music-deslop-data/e2e_eval/sweeps/`).
- Measured (`scripts/audition_summary.py`, now with `--ckpt`, → `analysis/audition/20261126-120421/summary.json`; same method as entry 83):

| chain | take 4: passed through · change · above 8 kHz | rough mix (204 s of audio) | music-deslop's 13 tracks passed through |
| --- | --- | --- | --- |
| M6f release | 0 s · −36.2 dB · +0.02 dB | 0 s · −36.2 dB · +0.01 dB | 110 of 3,302 s (3.3%) |
| M8y 15k release | 103 s · −36.9 dB · −0.03 dB | 95 s · −36.7 dB · −0.03 dB | 1,895 s (57.4%) |
| M8y2 35k release | 169 s · −49.1 dB · −0.01 dB | 169 s · −49.7 dB · −0.01 dB | 2,215 s (67.1%) |
| M8y2 40k release | 182 s · −49.7 dB · −0.00 dB | 173 s · −50.6 dB · −0.00 dB | 2,160 s (65.4%) |
| M8y 15k, no fallback | 0 s · −27.2 dB · −0.42 dB | −27.1 dB · −0.42 dB | 0 s |
| M8y2 35k, no fallback | 0 s · −24.9 dB · −0.73 dB | −24.8 dB · −0.73 dB | 0 s |
| M8y2 40k, no fallback | 0 s · −24.9 dB · −0.76 dB | −24.8 dB · −0.76 dB | 0 s |

- **With the fallback off,** M8y2's raw output strays further from the input than M8y's (−24.9 against −27.2 dB) and darkens the song more (−0.73 to −0.76 against −0.42 dB above 8 kHz).
- **With the fallback on,** the chain hands back the input for more of every track.
- **The rough mix's 52 s of trailing silence** is left out of its column.
- Unheard by me. In the audition tool (http://192.168.122.107:8765/) the new sweeps are labelled "m8y2 35k …" and "m8y2 40k …", beside M6f and M8y, for the user's blind comparison.

## 93. 2026-11-26 — M8ym's data: YuE2 and ACE-Step round trips of the same segments, and the generalisation pool back

- User: "Try option 2" (retrain differently, not longer: put the original training data back and keep the fine-tune short).
- M6f's original training audio was deleted in music-deslop on 2026-10-19; only its manifests remain (51,301 segments). Two things set M6f's training apart from M8y's:
  - its round trips went through ACE-Step's decoder;
  - 30% of its items came from the generalisation pool (DAC codec, MP3, AAC and Opus damage, and VAE-then-codec chains). M8y and M8y2 had no pool at all (`p_pool 0.0`).
- The YuE2 set has the same make-up as the original: 35% of segments with vocals.
- **Built**, without changing music-deslop's dataset code (local branch `ryr-yue2` @ `62b7ef5`):
  - `postfilter/configs/data_ace.yaml` → `prepared_ace`: ACE-Step-decoder round trips and latent-blur decodes of `prepared_yue2`'s 7,746 training segments. The clean audio is shared through a symlink.
  - New `postfilter/data/mix_roots.py` builds `prepared_mix`: the YuE2 rows (symlinks), then a fresh generalisation pool for them (`postfilter.data.pool`, `data_mix.yaml`; its VAE chains decode through YuE2), then an `-ace` copy of every training segment with its ACE-Step decodes and its segment's pool file.
  - Where a pool chain starts with a VAE (770), the copy is relabelled `vae-a`, so the trainer never pairs YuE2-decoded audio with an ACE-Step latent.
  - Validation stays YuE2's alone, so validation scores compare directly with M8y's.
- New `scripts/m8ym_data.sh` (resumable). `scripts/logged.py` → `runs_aux/m8ym-data/20261126-121155`: exit 0. Wall 1,705.8 s; GPU (new) 209.186 Wh, peak 569.5 W, 25,747 MiB; UPS 296.581 Wh, peak 747 W (43 of 1,703 readings failed).
  - 3 ACE-Step round trips and 1 pool item failed the alignment check (lag beyond ±1); the trainer drops them.
  - New disk: `prepared_ace` 23 GB, `prepared_mix` 8.6 GB (its pool). 49 GB left free.
- **Checked by loading it with music-deslop's `PairDataset`:**
  - 15,481 training rows: 7,739 YuE2 and 7,742 ACE-Step (11 dropped for alignment);
  - 1,623 validation rows, all YuE2;
  - source mix 0.6 VAE / 0.3 pool / 0.1 identity;
  - items from every source load at the expected shapes.
- `postfilter/configs/m8ym.yaml`: M6f's own recipe (p_vae 0.6, p_pool 0.3, p_identity 0.1, latent blur, codec, mastering), from M6f's 10k weights, 10,000 steps (M6f's own release point), validation and checkpoints every 2,500, all kept. Training started → `runs_aux/m8ym-train/` (next entry).

## 94. 2026-11-26 — M8ym trained: M6f's recipe, 10k steps, on the mixed data

- `scripts/logged.py` → `runs_aux/m8ym-train/20261126-124056`: `postfilter.train_flow --config postfilter/configs/m8ym.yaml --init music-deslop-data/e2e_eval/ckpts/m6f_step0010000.pt` (music-deslop `ryr-yue2` @ `62b7ef5`). Exit 0. Wall 2,759.6 s (46 min); GPU (new) 360.845 Wh, peak 578.9 W, 30,719 MiB; UPS 538.73 Wh, peak 918 W, past its 900 W rating again (34 of 2,617 readings failed). Throughput was about 70 items/s against M8y's 98, because of the on-the-fly codec and mastering.
- Validation on the YuE2 validation crops (the same sets as M8y's, so directly comparable; model only, temperature 1; identity: LSD 6.806, MR-STFT 1.243, onset error 0.184, above 8 kHz −1.07 dB):

| step | composite | LSD | MR-STFT | onset error | above 8 kHz | wobble |
| --- | --- | --- | --- | --- | --- | --- |
| M8y 10k, for comparison | 1.1096 | 6.845 | 1.046 | 0.1995 | −0.82 dB | 0.874 |
| 2.5k | 1.1224 | 6.944 | 1.205 | 0.1982 | −0.17 dB | 0.839 |
| 5k | 1.1338 | 6.890 | 1.122 | 0.2008 | −0.56 dB | 0.904 |
| 7.5k | 1.1220 | 6.877 | 1.079 | 0.2012 | −0.64 dB | 0.913 |
| 10k | 1.1123 | 6.869 | 1.075 | 0.2013 | −0.65 dB | 0.907 |

- On YuE2's own crops it scores a little below M8y (half its training is now ACE-Step and pool damage). It brings back more top end than M8y did, most at 2.5k. The validator picks 10,000. The deciding tests are next: M2's unseen excerpts and take 4, then the audition sweeps.

## 95. 2026-11-26 — M8ym judged on M2's unseen excerpts and on take 4: no noise, and no gain

- `scripts/m2_roundtrip.py checkpoints` (release chain, `--source other`) with M8ym's four checkpoints, scored beside every earlier checkpoint → `analysis/m2/20261126-002717/results_checkpoints.json`. `scripts/logged.py` → `runs_aux/m8ym-eval/20261126-132719`: wall 549.3 s; GPU (new) 21.381 Wh, peak 578.8 W, 4,661 MiB; UPS 42.573 Wh, peak 747 W (14 of 551 readings failed).
- Take 4 measured as in entry 91.

| checkpoint | LSD | MR-STFT | onset error | above 8 kHz | take 4 passed through | take 4 change | take 4 above 8 kHz |
| --- | --- | --- | --- | --- | --- | --- | --- |
| YuE2 round trip alone | 6.4433 | 1.2746 | 0.1687 | −1.362 dB | — | — | — |
| M6f (released) | 6.4415 | 1.2753 | 0.1689 | −1.276 dB | 0 of 203 s | −36.2 dB | +0.017 dB |
| M8y 15k | 6.4315 | 1.2756 | 0.1685 | −1.006 dB | 103 s | −36.9 dB | −0.027 dB |
| M8ym 2.5k | 6.4425 | 1.2750 | 0.1689 | −1.317 dB | 0 s | −37.0 dB | +0.012 dB |
| M8ym 5k | 6.4444 | 1.2750 | 0.1689 | −1.325 dB | 0 s | −37.0 dB | +0.014 dB |
| M8ym 7.5k | 6.4451 | 1.2748 | 0.1689 | −1.327 dB | 0 s | −37.3 dB | +0.015 dB |
| M8ym 10k | 6.4446 | 1.2746 | 0.1688 | −1.324 dB | 0 s | −37.0 dB | +0.014 dB |

- **The noise is gone.** M8ym's raw output never trips the fallback on take 4, as with M6f.
- **So is M8y's gain.** On the unseen excerpts M8ym restores almost no top end (−1.32 dB, against −1.36 untreated and −1.28 for M6f), and LSD and onset error don't move. By these measures M8ym behaves like M6f: stable on the song, no measurable mend of YuE2's decoder.
- Unheard by me. Next: M8ym 10k (the validator's pick and the last checkpoint) into the audition tool.

## 96. 2026-11-26 — M8ym 10k in music-deslop's audition tool

- `scripts/audition_sweeps_ckpt.sh m8ym 10000` (the validator's pick is also the last checkpoint). `scripts/logged.py` → `runs_aux/audition-sweeps/20261126-133707`: wall 1,170.8 s; GPU (new) 36.709 Wh, peak 579.6 W, 9,183 MiB; UPS 77.118 Wh, peak 747 W (16 of 1,171 readings failed). New sweeps `m8ym_step0010000_t0_lp18[_dp_cut1.5_sm0.333x5[_fb]]` (12.7 GB).
- Measured (`scripts/audition_summary.py` → `analysis/audition/20261126-135937/summary.json`, the same method as entries 83 and 92):

| chain | take 4: passed through · change · above 8 kHz | rough mix (204 s of audio) | music-deslop's 13 tracks passed through |
| --- | --- | --- | --- |
| M6f release | 0 s · −36.2 dB · +0.02 dB | 0 s · −36.2 dB · +0.01 dB | 110 of 3,302 s (3.3%) |
| M8y 15k release | 103 s · −36.9 dB · −0.03 dB | 95 s · −36.7 dB · −0.03 dB | 1,895 s (57.4%) |
| M8y2 35k release | 169 s · −49.1 dB · −0.01 dB | 169 s · −49.7 dB · −0.01 dB | 2,215 s (67.1%) |
| M8ym 10k release | 0 s · −37.0 dB · +0.01 dB | 0 s · −37.0 dB · +0.01 dB | 35 s (1.1%) |
| M8ym 10k, no fallback | 0 s · −37.0 dB · +0.01 dB | −37.0 dB · +0.01 dB | 0 s |

- M8ym never trips the fallback on the song. It trips it on less of the other generators' music than M6f does (1.1% against 3.3%), and it changes the song by as much as M6f does.
- With the pool and ACE-Step's decoder back, the model holds steady everywhere, but it doesn't measurably mend YuE2's decoder (entry 95). Unheard by me. In the audition tool as "m8ym 10k …".
- Disk: 33 GB free (97% used). music-deslop-data now holds the sweeps of entries 83, 92 and 96 (about 50 GB) and `prepared_ace` (23 GB). Nothing deleted; that's the user's call.

## 97. 2026-11-26 — Where Verse 4A could come out of the rough mix (measured, nothing cut)

- User, after the audition: the released model (M6f) is still the best, and its difference is too subtle to survive YouTube or ordinary speakers; asked what removing the Act 3 storyline would cut and lose. New `scripts/act3_cut_check.py` (CPU, reads the rough mix and stems, version A's score) → `analysis/act3_cut/20261126-154837/cut.json`.
- Bar grid: 1.16206 s a bar (as `build_timeline.py`), bar 0 at +0.046 s. The beat grid fitted to the Instrumental stem's onsets is −0.535 or +0.046 s, a beat apart; +0.046 puts Verse 4A's sung pickup ("The", onset about 126.55 s) on bar 108's last sixteenth.
- Verse 4A is bars 109–141: mix 126.712–165.060 s, 38.348 s. Both sides end on the same cadence (Dm, G, C), and the band hits on the C bar either way (Instrumental −16.1 dB in bar 108, −15.5 dB in bar 141). So a cut from bar 109's downbeat to bar 142's gives the Final Chorus the same lead-in it has now. Bar 108's pickup "The" (about 126.55–126.71 s on the Sung stem) would need muting. Song after the cut: 165.06 s; the animatic would be about 3:00 with the 15 s end card (now 3:38).
- The tag's branch-A line, "and mended on another drawing a hundred seventy-four watts" (Whisper 190.2–193.74 s), sits between quiet runs in the Spoken stem at 190.26–190.32, 190.72–190.96 and 193.98–194.06 s. Line 1 ends "watts," on a continuing inflection, so whether the tag still reads well with line 2 out is for the user's ear.
- Not changed: the mix, `timeline.json`, the brief. The take sings Verse 4A's words, not Verse 4B's, so branch B would need the song re-rendered.

## 98. 2026-11-26 — Tag without Act 3: 4 voice-over takes with "Supplies have been limited since the fall of twenty twenty-five"

- User (above), for a preview with Verse 4A cut. New section `tag_noact3` in `config/song.toml`; `vo_tag` now combines it (was `tag_a` through `runs/new/vo_tag/20261125-212907`). Text, 42 words: "This message was generated locally on one well-fed machine drawing [WATTS] watts. Results not typical. Prices as of [DATE]. Supplies limited. Supplies have been limited since [SINCE]. Please do not hoard. Unless you already have."
  - The branch-A line ("and mended on another drawing [WATTS] watts") is out.
  - The Nov 5 sentence is back, as the user quoted it.
  - "Prices as of" moved before "Supplies limited", so the user's sequence runs straight into "Please do not hoard".
- `[SINCE]` = "the fall of twenty twenty-five". The Register, 14 Nov 2025 (https://www.theregister.com/2025/11/14/samsung_price_jump/), describes a shortage under way, with Samsung's prices up 60 percent since September (Reuters). It doesn't date the start of the shortage, so the month is left out (`docs/sources.md`). **Needs the user's approval.**
- `scripts/gen.py run new vo_tag --user-approved "<the user's words above>"` → `runs/new/vo_tag/20261126-155732`.
  - Clone mode, in the voice of the chosen intro take (`new/vo_intro/20261125-200108/take-2_seed-1804750603.wav`, as the chosen tag was).
  - Seeds 1557333630, 2070066190, 1948800634, 2086951200.
  - Wall 46.54 s, generate 40.14 s.
  - Over generate: GPU (new) 1.503 Wh, peak 150.63 W / 6,103 MiB; UPS 2.936 Wh, peak 288 W (40 samples, 0 failed); GTX 970 idle (14.7 W).
- `scripts/intelligibility.py`: WER 0.20 on all four takes. That's digits only ("828", "25th", "2025"); every word was heard. Whisper puts a comma after "drawing" in takes 1 and 2.
- Speech length, from its onset to its end: take 1 17.97 s, take 2 16.87 s, take 3 16.73 s, take 4 16.54 s. All end before the tag bed does: the old tag's speech onset to the bed's end is 18.23 s.
- Unheard by Claude; on the review page (section vo_tag), now served at http://192.168.122.107:8770/.

## 99. 2026-11-26 — Preview: the song with Verse 4A cut and each new tag take (for the user's ear; the real cut is theirs)

- New `scripts/preview_act3_cut.py` (CPU) → `audio/preview/20261126-160009-act3-cut/`: `preview_take-1.flac` … `preview_take-4.flac` (48 kHz, 24-bit), one per take of entry 98, and `preview.json` (sha256 of each). No take chosen.
- **Stems:** the rough mix is its three stems summed at −3.00 dB (gain 0.707946, fitted on 30–120 s, residual −151.9 dB), so the preview is rebuilt from the stems.
- **The cut:** bars 109–141 (38.3483 s; the Instrumental's onsets on the two pre-chorus cadences line up at 0 ms lag, entry 97).
  - Each stem switches where it is silent on both sides, so there are no fades:
    - Instrumental and Spoken at 125.30 s, resuming at 163.648 s: the band's half-bar stop before each chorus, −70.0 / −74.8 dBFS.
    - Sung at 126.45 s, resuming at 164.798 s: after "place", before Verse 4A's pickup "The"; −86.4 / −81.9 dBFS.
  - So the final chorus's lead-in hit is Verse 4A's (bar 141), under the bridge's last word.
  - Before the cut the preview matches the user's mix to −92.3 dB.
- **Tag:** the old voice-over is out of the Spoken stem; the intro voice-over stays. Each new take is laid in unedited (24 → 48 kHz, 0 dB, as the old one sits in the stem), its speech starting where the old tag's did (146.78 s after the cut).
  - The user had placed the old take's phrases by hand; that spacing isn't reproduced.
  - Speech ends at 164.75 / 163.65 / 163.51 / 163.32 s against the bed's end at 165.01 s.
  - Files run 165.09–165.27 s; peaks −2.1 to −3.0 dBFS.
- Unheard by Claude. The song would be 165.1 s; with the 15 s end card, the video about 3:00 (now 3:38). Not changed: the mix, `timeline.json`, the brief.

## 100. 2026-11-26 — Chosen tag take delivered; what the Act 3 training left on disk (listed, nothing deleted)

- `deliverables/vo_tag_2026-11-26/`: the chosen take (`takes.json`: take 3 of `runs/new/vo_tag/20261126-155732`), sent to the user.
  - `vo_tag_take-3_48k.wav`: 48 kHz 24-bit, via ffmpeg soxr as `scripts/package_mix.py` does; sha256 `b07b9ab9…`.
  - `originals/`: the take as generated, 24 kHz; sha256 `1aa5554a…`.
  - `README.md`: its placement in the preview. The file starts at 184.779 s on the uncut timeline (146.431 s cut); speech runs 0.35–17.08 s into the file.
- Disk: 33 GB free (97%). Everything the Act 3 work (entries 79–96) put in `music-deslop-data`, measured file by file (GB = 10⁹ bytes, symlinks not counted):
  - Audition sweep audio, FLAC only (the PNGs and `stats.json` are the rest): M8y 15k 12.9, M8y2 35k 12.8, M8y2 40k 12.8, M8ym 10k 13.5, M6f on the song (`_ryr`) 1.4.
  - Checkpoints: the sweep copies in `e2e_eval/ckpts/` 2.2 (exact copies of step files); `step_*.pt` in `runs/m8y` 4.3, `runs/m8y2` 4.3, `runs/m8ym` 2.2; `runs/m8y_smoke` 0.7. Each run's `best_ema.pt` (0.13 each) is separate.
  - Training data: `prepared_yue2` 38.9, `prepared_ace` 24.2, `prepared_mix` 8.8 (its pool, plus links into the other two), `raw/slakh2100_flac_redux` 18.0 (the mixes extracted from the archive, which stays).
  - Rebuilding the data from the archive took about 44 min and 336 Wh on the 5090 (entries 79 and 93: 905.6 s and 127.2 Wh, 1,705.8 s and 209.2 Wh).
- The user decides what goes. Older items in `music-deslop-data` predate this project and aren't assessed here: `raw/slakh_full`, `extracted`, runs m2–m7, the m3 and m6 sweep checkpoints, and M6f's own sweep.

## 101. 2026-11-26 — Disk: the M8 audition audio and training data deleted (user: "yes go ahead")

- **Group 1:** 1,140 FLACs out of the twelve M8y 15k, M8y2 35k/40k and M8ym 10k sweeps in `music-deslop-data/e2e_eval/sweeps/`, then their emptied track folders. Each sweep's PNGs, JSON and Markdown stay, as music-deslop trimmed its own sweeps on Oct 19. The M6f song sweeps (`_ryr`) are untouched.
  - The tool still lists these sweeps, but they no longer play.
  - The numbers in entries 83, 92 and 96 stay in `analysis/audition/*/summary.json`. `scripts/audition_summary.py` now finds no audio for those rows.
  - To re-sweep a checkpoint, its trimmed folder would have to go first, since `scripts/audition_sweeps_ckpt.sh` refuses to touch an existing sweep.
- **Group 3:** deleted `prepared_yue2`, `prepared_ace`, `prepared_mix` and `raw/slakh2100_flac_redux`. Their manifests (`manifest`, `roundtrip`, `latent_blur` and `pool.jsonl`, 27 MB) were copied first to `music-deslop-data/logs/ryr-yue2_manifests_2026-11-26/`, outside the roots, so a rebuild starts clean. (`scripts/m8ym_data.sh` and `mix_roots.py` skip steps whose manifest exists.)
- **Rebuilding needs no downloads:**
  - the archive `raw/slakh_full`;
  - `extracted/vocalset` and `vctk`;
  - the cached YuE2 VAE (`152733a1`), ACE-Step VAE and DAC 44 kHz weights in `~/.cache`;
  - `~/Code/YuE/src`.
  - Order: entry 79 (extract 3.4 min, prepare 5.9 min, the YuE2 round trips 905.6 s), then entry 93 (1,705.8 s).
- **Group 2 kept:** the M8 checkpoints, the sweep copies and `runs/m8y_smoke`, 13.7 GB.
- **Disk:** 133 GiB freed (49 + 84); 166 GB free, 83% used (was 33 GB, 97%).

## 102. 2026-11-26 — S38's props: the hoarder's 24 ration books

- User: "Let's go with 1+3. Make the books and update the brief". S38 becomes the hoarder's drawer, with the 5090's memory bar as an insert on "I've got plenty".
- **The count:** each book is the size of the 970's book: its whole 4 GB in eight 512 MB stamps, none of them black. The drawer holds the new box's memory in those books:
  - 64 GB of RAM (the receipt's line) plus the 32 GB graphics card (`docs/setup.md`) = 96 GB = 24 books;
  - books 1–16 are system memory and books 17–24 the graphics card.
  - New `facts.json` `newbox_memory` (`scripts/build_facts.py` parses both sources). The same rebuild refreshed the end card's log titles, the announcer totals (now with `runs/new/vo_tag/20261126-155732`: 6 runs, 24 voice takes, 257.46 s, 8.886 Wh) and the claims list.
- `video/src/props/Props.jsx`:
  - `HoardBookOutside`, one composition frame per book. Back: "I've got plenty, but I'm doing the best that I can." Front: the S11 cover with its fields typed in red (THE NEW BOX · 4 GB · SYSTEM MEMORY or GRAPHICS CARD) and a red "BOOK n OF 24" stamp.
  - `HoardBookInside`: rules ("When the stamps are gone, open the next book." "Keep the other books hush-hush.") and eight 512 MB stamps.
  - `video/src/Root.jsx` gives a prop composition as many frames as it has books.
- Rendered to `deliverables/props_hoard_2026-11-26/`:
  - 24 covers (`remotion render --sequence`) and the inside sheet (`remotion still`);
  - `hoard-books_duplex_letter_300dpi.pdf`: 48 pages, cover then inside for each book, 31.7 MB. It was over the 30 MiB send limit, so it's also split into `hoard-books_01-12_…` and `hoard-books_13-24_…` (15.9 MB each, the same pages), and those two were sent;
  - a README. The images and PDF are out of git, in `MANIFEST.sha256`.
- Checked at quarter size. The book-number stamp first crowded the headline; it now sits above "NOT TRANSFERABLE TO DATA CENTERS". `docs/sources.md` gains S38's books and the insert's 10,292 MiB, the song render's peak from production log 56; the insert itself isn't built yet.

## 103. 2026-11-26 — Brief rev 86: Act 3 cut, S38 the hoarder's drawer

- User: "update the brief". Claude Doc 67 → 86 (two update calls, direct edits; nobody had edited since rev 67). The mirror `docs/brief.md` is patched to match.
- **Overview:**
  - "Three acts" → "Two acts", with the Act 3 bullet now recording the cut and why.
  - The deliverable runs about 3:00 (was 3:30), since the song runs 2:45.
  - Division of labor: "runs the 970's part in Act 3" dropped.
- **Inputs and pipeline:**
  - Inputs: the mix row notes the cut (165.1 s); the restored-master row is gone; OBS captures no longer list the training run.
  - Pipeline step 3 records that M2 and the retraining ran for Act 3, which was cut.
  - Timing note: bars 109–141 cut, 165.1 s, about 3:00.
- **Grade:** black-and-white for Act 1, then Technicolor from S28, held to the end (Act 3's return to black-and-white went with it). This is the user's to change.
- **Lyrics:**
  - Verse 4A/4B replaced by one line noting the cut.
  - The final chorus's branch note is gone.
  - The tag is the new text with `[SINCE]`.
  - Open lines: the branch-A sentence is gone, and the tag's numbers are now 828 W, November 25 and "the fall of twenty twenty-five", the last awaiting the user's approval.
- **Shot list:**
  - Act 2's heading and grade note updated.
  - Verse 4A and 4B's tables replaced by a short "Verse 4 (cut Nov 26)" note, which says S04's power-on has no shot now and S17's BIOS screen could take it.
  - S38 is the hoarder's drawer with the memory-bar insert (C + G).
  - S40's typed lines are now the patter's numbers.
- **Transitions:** the S32 → S33 colour drain and the S37 → S38 whip pan are gone.
- **Bookends, end card and vertical cut:**
  - The video now closes on the drawer and the warm exhaust (S38, S39).
  - The end card's "970's Act 3 run" totals are gone.
  - The vertical cut needs a closer; S38 is the candidate.
- **Milestones:** M2 Done.
- Not changed: `video/src/data/timeline.json` and the animatic, which still have Verse 4A and the old S38–S40.

## 104. 2026-11-26 — The user's new mix: Verse 4A cut, tag take 3; timing map and animatic v13 (3:00)

- User: "I updated the audio in ~/Downloads in place. Pull it in to get the timing, then make the animatic". Copied unchanged into `audio/mix/mix_2026-11-26/`; the Nov 25 rough mix stays.
  - `ration-your-ram.wav`, sha256 `d732d62c…`: 48 kHz 32-bit float stereo, 165.69 s of file, audio to 165.09 s. RMS −16.3 dBFS, peak −1.04 dBFS; the rough mix was −21.5 / −2.6.
  - Stems, 16-bit: `Instrumental.aif` `f3d23910…`, `Sung.aif` `ee68dfb9…`, `Spoken.aif` `33f2cfd5…`.
- **Measured against the rough mix's stems:**
  - Sung and Instrumental line up at 0 s offset up to the cut, and at +38.370 s after it. That is 22 ms longer than entry 97's 33 bars (38.348 s).
  - Outside the splice they match the old stems within −73 to −78 dB, 1.1 dB lower.
  - The tag is take 3, placed at 146.367 s (speech from 146.72 s), 3.6 dB up. Its phrases are hand-placed: the later ones move by −0.25, +0.25 and +0.75 s.
- **Transcription:** `scripts/transcribe_master.py`, faster-whisper large-v3 on the CPU, no prompt.
  - The default sung sections no longer include `verse4a`, and "2025" now maps to its words.
  - First pass: every sung line was placed. On the Spoken stem, Whisper heard the tag's first 3.3 s ("This message was generated locally on one well-fed machine") as "Thank you." at the edge of a 30 s window. That pass is moved to `archive/timing/mix_2026-11-26_first-pass/`.
  - Fix: the Spoken stem is now transcribed one passage at a time (stretches above −45 dBFS, gaps under 1.5 s merged, 0.3 s padding).
  - Second pass → `timing/mix_2026-11-26/`: all 31 lines placed. Tag 16/16, 22/22 and 8/8 words; intro 8/10 ("homebuilders"). Heard differently as before ("RAM" as "am" or "aim", "fabs" as "faps", "stocked" as "stopped", "its low" as "its load"), plus "foundries" as "foundry's"; for the user's ear.
- **Timing map:** `scripts/build_timeline.py --mix audio/mix/mix_2026-11-26/ration-your-ram.wav --transcript timing/mix_2026-11-26` → `video/src/data/timeline.json`.
  - No S33–S37 (brief rev 86). S38 is found after S32, with an insert window (`S38i`, 2.5 s) on "I've got plenty".
  - S04 is noted as having no shot. The audio source is named after the mix folder (`video/public/audio/mix_2026-11-26.wav`, a hard link). Technicolor runs from S28 to S40.
  - Result: 33 shots, 34 captions, 180.1 s (3:00). The song is 165.1 s; the end card is a 15 s placeholder.
  - S32 now runs 2.66 s (123.82–126.48), into S38 (11.38 s), then S39 (8.54 s) and S40 (146.40–165.09).
- **Animatic code:**
  - `Animatic.jsx`: the S33 drain and the S37/S38 whip pan are gone. A shot's `insert_windows` cut a G scene in at its cue. Cards with a long description use a smaller type, with the insert note set below it; S38's text had run into the note.
  - `Scenes.jsx` `NewBoxBar`: the 5090's 32 GB, filled to the song render's peak of 10,292 MiB (10.1 GB), in colour (`facts.newbox_memory.song_peak_mib`).
  - `Scenes2.jsx` S40: in colour; the typed lines are now "ONE WELL-FED MACHINE: 828 W", "PRICES AS OF NOV 25", "SUPPLIES LIMITED SINCE FALL 2025" (`facts.tag_since`, from `[SINCE]`) and "PLEASE DO NOT HOARD."
  - `Scenes3.jsx`: the end card's "GTX 970 · the restoration model, Act 3" row is gone.
- **Render:** `video/out/animatic_v13_540p.mp4` (960×540, CRF 30), 180.10 s, 13.6 MB, 40 s on the CPU; the GPU was not used.
  - Its audio is the new mix at 0 s lag (checked at 100 s), silent over the end card.
  - Checked: S38's card, the insert, S40 and the end card at half size.
  - It's much smaller than v12 (47 MB at 1.41 Mb/s against 0.28 Mb/s here) with the same mean brightness, so v12 was likely encoded at a lower CRF; the render settings v11 and v12 used aren't in the log.
- `takes.json` is committed with the review page's tag notes (the user's: take 1 "cut off at the end", take 2 "needs gap between "do not hoard" and "unless..."", take 3 chosen).

## 105. 2026-11-26 — The Altman quote on the S10 → S11 newspaper; animatic v14

- User: "Oh put the Sam Altman quote on the newspaper". The repo had only a paraphrase (the planning chat, Oct 30; brief, End card item 5). The exact words came from the primary source:
  - Tom's Hardware's article, the one in the planning chat, returned only site navigation to the fetch tool, and TechSpot returned 403.
  - Moneywise's article via Yahoo Finance (Rudro Chakrabarti, Oct 31, 2026) quotes "quite terrible to have everybody have a bunch of the world's limited supply" and links the episode and its transcript.
  - The transcript: Cheeky Pint, "Why Sam Altman is against a single superintelligence", John Collison with Sam Altman, Oct 29, 2026. The sentence is continuous there, checked twice: "But from a global allocation perspective, actually, it’s quite terrible to have everybody have a bunch of the world’s limited supply of DRAM sitting in their own computer."
  - So the remark is from Oct 29, not Oct 30 as the brief has it.
- `config/claims.json` `altman_dram` holds the quote, the full sentence, the attribution and the sources. The newspaper shows the sentence from "…from a global allocation perspective" on: "But" is left out, marked by the ellipsis. `facts.json` is rebuilt; `docs/sources.md` gets the entry, awaiting the user's approval.
- `video/src/scenes/Scenes3.jsx` `Newspaper`: the quote replaces the old pull line ("Your memory is needed at the front"), with "— SAM ALTMAN ON THE CHEEKY PINT PODCAST, OCT. 29, 2026" under it. The headline is 132 px (was 148), and the photo block and columns are shorter. Checked at full size, frame 702.
- **Timing unchanged:** a 14-frame spin, then a 10-frame hold (0.42 s), so in the animatic only the headline reads.
- Rendered `video/out/animatic_v14_540p.mp4` (180.10 s, 13.7 MB); otherwise the same as v13.
- **The brief disagrees until the user says how to change it.** End card item 5 says the quote "goes here only, never in the song or the newsreel". The guardrails put "the real quote, if used" in the end card only. The acceptance criteria rule out real people in the newsreel.

## 106. 2026-11-26 — The newspaper holds 2 s into S11; brief rev 90 for the quote; animatic v15

- User: "Yes let it eat into S11, but not quite that much. Update the brief to match". Claude had offered about 3 s; `PAPER_HOLD` in `video/src/Animatic.jsx` goes from 10 frames to 48 (2.0 s).
  - The paper spins in over the last 14 frames of S10 and stays up to 31.04 s, then S11 (29.06–33.88 s) has 2.8 s of its own.
  - Checked at 30.9 s (the paper, the quote readable at 540p) and 31.2 s (S11).
- Rendered `video/out/animatic_v15_540p.mp4` (180.10 s, 13.7 MB); otherwise the same as v14.
- **Brief, Claude Doc 86 → 90** (one update call, direct; nobody had edited since 86). The mirror `docs/brief.md` is patched to match.
  - Guardrails: real company names stay in the end card only; the one real quote appears verbatim on the S10 → S11 newspaper with the speaker, show and date, and its source goes in the end card.
  - Transitions, S10 → S11: the quote under the headline, and the 2 s hold into S11.
  - End card item 5: was the optional quote; now the quote's source (Cheeky Pint, Oct 29, 2026, not Oct 30) and the words as shown.
  - M6: "decide on the optional quote" becomes checking the newspaper's quote against the transcript.
  - Acceptance criteria: no real people in the newsreel apart from the attributed quote on the newspaper.

## 107. 2026-11-26 — A render kit for S02, S14, S15, S18 and S38: textures, models, the probes, test stills

- User: "Let's do some of these are as renders and/or Remotion to speed this up: S02 (make a mockup of the check, I can't find mine), S14, S15 (I don't have the box anymore, this will have to be mocked up), S18 (instead of a hand snatching the stick, make it the probes from Sandbox and Not Yet; make prop models that suit rendering rather than printing), S38. Make a "RENDERED LOCALLY" censor stamp for these with a triangulated "default" cube in the middle".
- **Blender 5.2.5 (snap), Eevee**, 1440 × 1080 (the 4:3 picture) at 24 fps, AgX Medium High Contrast; colour, graded by the animatic with its act like any footage.
- **The probes** are the series' probe, copied read-only (the sibling projects untouched) into `scenes/blender/vendor/` at their upstream paths, with a README:
  - Sandbox Rhapsody's `sr_kit.py` and `config/look.json` (798000c27d96) build the chassis unchanged, as Not Yet did. Its amber LED is Sandbox Rhapsody's.
  - Not Yet's `config/look.json` (68e0c9b1b0dd) gives the crib probe's `standby` green. Not Yet's own `sr_kit.py` differs elsewhere, but its `probe()` is identical.
  - Both projects are the user's, MIT.
- **The kit**, `scenes/blender/lib/ryr_kit.py`:
  - Two-sided printed card: a folded sheet's back is read mirrored across the fold.
  - The ration book: two leaves, a hinged cover, and stamps that tear out of holes in the stamp page.
  - Render-ready memory sticks: the printable models' outlines (`scripts/props3d.py`) with board, gold and chip materials, contacts at 0.85 mm pitch, and a label.
  - The scrap crate with the S18 label, wood, cork, plaster, lights, cameras.
  - `render()` writes `renders/<SHOT>/<run>/` with `render.json` (timeline window, settings, texture hashes) and the scene's `.blend`.
- **Textures made in Remotion** (`video/src/props/Props.jsx`, `Tex*`; `remotion still` to `assets/render/textures/`):
  - **S02, the check:** the settlement's $30 from new `config/claims.json` `gtx970_settlement` (Tom's Hardware, Game Informer, Top Class Actions; `docs/sources.md`, waiting on the user's approval). The payer "GTX 970 SETTLEMENT FUND" is a description, the payee "ONE GTX 970 OWNER" is anonymous, and the check has no date, number, bank, routing or account numbers, or real signature.
  - **S15, the box faces:** "GTX 970" and a "4GB MEMORY" sticker from `facts.json`, no maker's name or trade dress.
  - **The stick labels:** "DDR4" (and DDR3 and DDR5 for the scrap), with a fixed bar pattern.
  - `facts.json` is rebuilt for the claim.
- **The stamp holes:** `scripts/book_holes.py` finds each stamp in both printed inside sheets, and checks every one is where Props.jsx lays it out (the 970's book has its black stamp at 7). It writes the hole mask (the tear on the perforation's centre line, a 3 px ragged edge) and `book_holes.json`.
- **Shots** (`scenes/blender/shots/`; cues are read from the timing map's transcript):
  - **S02**, 45 frames in S16's new insert window: the check on one red pin, under "Loose tabs sink ships" on a corkboard. The camera pushes from the poster to the check.
  - **S14:** the S11/S14 book open, seven holes and the black stamp, which curls up and tears away on the second "ration your RAM". The book is left empty.
  - **S15:** the box on a shelf. The camera pushes from "GTX 970" to the 4GB sticker by "four whole gigs", pulling focus.
  - **S18:** two DDR4 sticks fall into the crate (free fall). The amber probe and the green probe swoop in, each takes a stick, rises over the rim, blinks at us and zips off.
  - **S38:** S14's empty book on a desk, then the drawer opens on "ration your RAM": 24 hoard books, 3 to a pile, covers "BOOK n OF 24". Under the S38i insert the top book of one pile opens. Its stamp 7 peels, sags back and tears free on "can". On "The server needs it more than you" it flutters into S18's crate. Three cameras, cut by markers.
- **Test stills:** 11 logged runs, `runs_aux/render-tests/*` (0.85 Wh on the 5090 in all), in `renders/<SHOT>/*-stills/`. They found and fixed:
  - overexposure;
  - banded wood, then slat grain;
  - a stamp turned by single-key rotation channels;
  - a gap above S38's drawer;
  - S38's close-up blocked by the drawer front;
  - the falling stamp mostly above the frame, then landing under the scrap.
- In Act 1's black-and-white, the two probes' LEDs (amber, green) both read as a bright grey; only S38 is in colour.

## 108. 2026-11-26 — The five shots rendered

- One logged run, `runs_aux/render-shots/20261126-192232`: 218 s, 18.3 Wh on the 5090 (peak 385 W, 3.5 GB), the UPS 38.5 Wh. Eevee, 64 samples, every frame, motion blur:

  | Shot | Run | Frames |
  | --- | --- | --- |
  | S02 | `renders/S02/20261126-192237` | 45 |
  | S14 | `renders/S14/20261126-192251` | 139 |
  | S15 | `renders/S15/20261126-192335` | 125 |
  | S18 | `renders/S18/20261126-192417` | 43 |
  | S38 | `renders/S38/20261126-192437` | 273 |

- A path slip in `render()` wrote the frames as `frames0000.png` beside `frames/`; they were moved into `frames/` unchanged, and the kit now writes into the folder.
- `render.json` records git f170a35, the commit before these scripts were committed. The scripts that made the renders are the ones committed here and in 107. Since then only comments changed (the user's words quoted exactly) and the frame path fix.
- `scripts/encode_render.sh`: H.264 CRF 12 to `<run>/<SHOT>.mp4`, hard-linked to `video/public/renders/<SHOT>.mp4`.
- `config/renders.json` names each shot's run, quoting the user. These are the renders the user asked for; nothing was chosen among takes.

## 109. 2026-11-26 — The "RENDERED LOCALLY" stamp; the renders in the animatic; animatic v16

- **The stamp** (user: "a "RENDERED LOCALLY" censor stamp for these with a triangulated "default" cube in the middle"): the twin of the V shots' "GENERATED LOCALLY" stamp in `video/src/Animatic.jsx`, which now takes its words and seal as props. Same round double ring, red worn ink, stars and position, turned +8° where the other turns −11°.
- **The seal is Blender's actual default cube:** `scenes/blender/default_cube_seal.py` (no render, no GPU; committed with 107) opens the factory startup scene and adds a Triangulate modifier with its defaults (shortest diagonal). It projects the cube through the default camera to `video/src/data/default_cube.json`. That gives the 3 faces facing the camera, as 12 edges: 9 cube edges plus each face's diagonal. The stamp draws them, the diagonals thinner, with a dot at each vertex.
- **Where it shows:** on every rendered shot while its render is on screen: S14, S15, S18, S38 (not over S38's G insert), and S16 only during the S02 window. It is drawn above the grade, so it stays red in black-and-white.
- **Timeline** (`scripts/build_timeline.py`):
  - S16 gets an insert window for S02, from "I learned to count my blocks" to the shot's end (frames 47–92, 1.9 s).
  - Shots and windows named in `config/renders.json` get `render` (`renders/<SHOT>.mp4`), played in place of the card.
  - Rebuilt: 33 shots, 180.1 s, otherwise unchanged.
- S16's scene tag no longer says "insert to come: S02".
- `scripts/manifest.sh` now also covers `renders/` and `video/public/renders/` (1,426 files).
- Rendered `video/out/animatic_v16_540p.mp4` (180.10 s, 14.1 MB, CPU, 57 s).
  - Checked at 0:46 (S14), 0:51 (S15), 0:56 (S16, the bar, then the check with the stamp), 1:06 (S18), and in S38 (the drawer; the insert without the stamp; the close-up; the bin).
  - The stamp up close at full size: the cube and its diagonals read.
- **The brief still lists these shots as camera (C) shots.** It hasn't been changed: that waits for the user.
- `assets/render/textures/book_holes.json` (from 107, read by the kit) was left out of 107's commit; it's committed on its own after this one.

## 110. 2026-11-26 — The user's notes on the renders: S11 rendered too; S02 reframed; S15 at f/22; a packed scrap heap (test stills)

- User, on animatic v16: "S11: render this one too", "GTX 970 box: use a higher f stop so more is in focus", ""loose tabs sink ships": reframe so that the text is visible", "bin of RAM: the false floor is visible" (and S18b, entry 112).
- **S11**, new `scenes/blender/shots/s11.py` (116 frames):
  - The S11/S14 ration book open on S14's table, under S14's light, full: all eight stamps.
  - The S10 newspaper covers the first 48 frames (`PAPER_HOLD`). After that the camera eases from the whole book in on the stamp page.
  - On the second "ration your RAM" (32.22 s), stamp 2 (second row, by the spine) peels up, curls, tears free and lifts away, leaving its hole. It is torn the way S14's is, a little faster, because the shot ends on "RAM".
  - The first test tore stamp 0, top of the page. It peeled out of the top of the frame, so stamp 2 was used instead.
- **S02** (`s02.py`):
  - The camera now holds the whole poster, "LOOSE TABS" to "SINK SHIPS", with the check under it. It eases from 1.00 m to 0.86 m and stays at f/5.6, focused on the check.
  - The two plain cards moved in from the board's edge to sit in the wider frame.
  - Before, the camera pushed from the poster's lower half down to the check, and the first frame cut off "LOOSE".
- **S15** (`s15.py`): f/2.8 → f/22, with the same push and focus pull. A test at f/16 still left "970" soft at the end of the push.
- **The bin** (`ryr_kit.py`): new `scrap_heap()` replaces the flat dark box and the 9 loose sticks.
  - 48 old sticks (DDR3 and DDR5), 3 layers of a jittered 4×4 grid, any angle, each kept inside the crate. They sit over a near-black core that no longer shows.
  - It returns the pile's top, where S18's two DDR4 sticks and S38's stamp now land.
  - `scrap_fill()` is kept, marked superseded, for the first renders' scripts. S18 and S38 use the new heap.
- Logged test stills, `runs_aux/render-tests/`:
  - `20261126-203733`: 85.6 s, GPU (new) 0.70 Wh, peak 200 W, UPS 7.84 Wh.
  - `20261126-203943`: 5.1 s, 0.125 Wh, UPS 0.45 Wh.
  - Stills in `renders/<SHOT>/*-stills/`.

## 111. 2026-11-26 — S11 rendered; S02, S15, S18 and S38 rendered again

- One logged run, `runs_aux/render-shots/20261126-204011`. Eevee, 64 samples, every frame. 287.4 s; GPU (new) 17.86 Wh, peak 375 W, 3.5 GB; UPS 37.5 Wh, peak 630 W.

  | Shot | Run | Frames |
  | --- | --- | --- |
  | S02 | `renders/S02/20261126-204015` (superseded below) | 45 |
  | S11 | `renders/S11/20261126-204029` | 116 |
  | S15 | `renders/S15/20261126-204105` | 125 |
  | S18 | `renders/S18/20261126-204220` | 43 |
  | S38 | `renders/S38/20261126-204320` | 273 |

- **S02, again.** In animatic v17 the lyric caption covered the bottom of the check.
  - The check moved up under the poster (its centre from Z − 0.115 to Z − 0.075). The camera now frames the poster and the check in the upper four fifths of the picture, easing in from 1.06 m to 0.96 m.
  - Logged run `runs_aux/render-shots/20261126-204702`: 14.1 s, GPU (new) 0.83 Wh, UPS 1.50 Wh → `renders/S02/20261126-204706`.
- **Which scripts made them.**
  - The S02 (first), S11, S15 and S18 renders record git `2e34004` in their `render.json`, because the run started before entry 110's commit. They were made by the scripts committed in 110 (`726390f`).
  - S38 records `726390f`.
  - The second S02 records `726390f` plus the check move, which is committed here.
- All six were encoded (`scripts/encode_render.sh`) and linked into `video/public/renders/`.
- `config/renders.json` now names these runs and adds S11. The runs they replace stay in `renders/` and are listed under `superseded`: S02 (`192237`, `204015`), S15 (`192335`), S18 (`192417`), S38 (`192437`). S14 is unchanged.
- Timeline rebuilt: S11 gets its render. Nothing else changed; still 33 shots, 180.1 s.

## 112. 2026-11-26 — S18b pushes in until its real terminal can be read; animatic v17

- User, of S18b on v16: ""stopped him at the door": this appears to show a YuE2 run in error, potentially the one new box".
- **What S18b shows** (entry 76): the old box's logged requirement check, `runs_aux/s18b-requirement-check/20261126-002610`, recorded on kepler.
  - The header reads "LOGGED RUN OLD BOX". The card is "NVIDIA GeForce GTX 970, 4096 MiB, 5.2".
  - Both requirements are "NOT MET", and it ends "No YuE2 run attempted" with "GPU (old) 0.045 Wh".
  - No YuE2 run, on either box, is in it.
- **Why it read as an error.** On the full cabinet the 66-column text was about 6 px high at 540p: too small to read. Only "YuE2" and the NOT MET table's shape came across.
- **The change** (`video/src/Animatic.jsx` `TerminalShot`):
  - From frame 6 to 45% of the shot (eased), the camera pushes in until the screen's text area fills the picture: ×2.7, about 32 px text at 1080p, 16 px at 540p. It then holds.
  - The recording still plays through by 60% of the shot. The text is the same events, typeset as before; nothing is re-typeset or added.
  - Checked in v17: "OLD BOX" reads mid-push. The hold shows "YuE2 asks for…", the GTX 970 line, both NOT MET lines, the verdict and the footer's "GPU (old)".
- **The RENDERED stamp over S11** is held back until the S10 newspaper clears (`PAPER_HOLD`, 48 frames). In the first v17 it showed through at the paper's edge.
- Rendered `video/out/animatic_v17_540p.mp4` (180.10 s, 14.3 MB, CPU), then rendered it again after S02's second render (entry 111). Checked:
  - 29.8 s and 30.9 s: the paper, with no stamp.
  - 31.2 s: S11's full book.
  - 32.9 s and 33.7 s: the tear and the hole.
  - 52 s: S15 at f/22.
  - 56.6 s and 58.0 s: S02's poster and check, both above the caption.
  - 66.4 s: S18's packed crate.
  - 77.8 s: S18b's hold.
  - 136 s: S38's bin.
- **The brief** still lists S02, S11, S14, S15, S18 and S38 as camera (C) shots and has no RENDERED stamp. It hasn't been changed: that waits for the user.

## 113. 2026-11-27 — S24 is the new box's terminal alone, pushed in on its result; the time card dropped; animatic v18

- User: "Clarify what's supposed to be happening at S24", then "Yes go ahead" to Claude's recommendation (below).
- **What was wrong with S24 on v17** (Claude's reading):
  - The time card set the old box's ACE-Step intro (`runs/old/intro/20261105-105703`) against the new box's YuE2 song: two different models. The ACE-Step bring-up was cut on Nov 25, and S18b, just before, shows the old box can't run YuE2.
  - Its 2.3 s held a terminal (0.9 s) and a two-column card (1.4 s); neither could be read.
  - The terminal ended on its UPS line, "\*\* 1 UPS readings failed: figures incomplete \*\*", which reads as an error, though the run finished OK.
  - The user's v16 note on "stopped him at the door" ("this appears to show a YuE2 run in error, potentially the one new box") most likely meant this shot, which starts as that line ends. Entry 112's S18b push-in answered it on S18b; that change stays.
- **The change** (`video/src/Animatic.jsx` `TERMINAL_SHOTS`, `TerminalShot`):
  - S24 is now a terminal shot like S18b, from the same recording as before: `runs/new/song/20261125-144622-render/terminal.cast`, the render that made take 4.
  - It fast-forwards through the four takes by 40% of the shot. It stops on the result line, "OK   new/song/20261125-144622-render   wall 178.35 s   generate 173.45 s", just under "done: 4 take(s) in 173.45 s".
  - The recording's last three lines (the GPU and UPS totals and the closing rule) are cut. They share the OK line's timestamp (185.12 s), so the cut is made at the line, not at a time. Nothing is re-typeset.
  - It is set at 80 columns, so the result line and the rules don't wrap. S18b keeps 66.
  - The push-in ends with the bottom of the screen's text at y 880, above the two-line lyric caption (its top is at y 896). S18b still centres on the screen.
  - The tag reads the whole run folder, "new/song/20261125-144622-render"; S18b's tag is unchanged.
  - `BatchThenTime` (`Scenes3.jsx`) and `TimeCard` (`Scenes2.jsx`) are kept but unused. S24's `SCENES` entry is commented out as superseded. `facts.box_times` is unchanged.
- **Checked:**
  - Stills at frames 1884, 1900, 1912 and 1936 (half scale): the full cabinet; mid-push, with take 4 scrolling; then the hold, from about 79.2 s to 80.7 s, with "done: 4 take(s) in 173.45 s" and the OK line both above the caption.
  - S18b is the same as in v17 (PSNR 46.5 dB over 75.2–78.3 s, which is encoder noise).
- Rendered `video/out/animatic_v18_540p.mp4` (180.10 s, 14.4 MB, CPU).
- **The brief's S24 row** still describes the review page and the side-by-side card. It hasn't been changed: that waits for the user.

## 114. 2026-11-27 — S24 on cabinet 1101; the old box's screen worn (S10, S18b); animatic v19

- User, of v18: "I think my biggest issue with this is that it's hard to tell the two apart. Show me the other cabinet options again so they can be distinct" (S18b, the old box turned away, and S24, the new box let in, were the same cabinet, 1103, with the same screen).
- **The options:** stills of all four cabinets from entry 69 (`monitor_cabinet_s1101`–`s1104`), each at S18b's opening and held frames and S24's held frame, rendered with `--props monitorAsset`. Claude noted that once pushed in, all four look almost alike.
- User: "1101, and modify the CRT effect on the older one to have more CRT artifacts".
  - Claude read "1101" as S24's cabinet, following its own suggestion to give S24 a cabinet different from S18b's.
  - It read "the older one" as the old box's screen. That covers S18b and S10, the 970's terminal; both stay on 1103.
- **The pick:**
  - `config/picks.json` `stills.monitor_cabinet_S24` = `monitor_cabinet_s1101`. `monitor_cabinet` (1103) stays every other monitor's.
  - `scripts/build_timeline.py` puts a shot's own `monitor_cabinet_<id>` pick on the shot as `cabinet`. `Animatic.jsx` `TerminalShot` uses it before the default.
  - Timeline rebuilt: only S24 gained `cabinet`; still 33 shots, 180.092 s.
- **The worn screen** (`video/src/Monitor.jsx` `CabinetMonitor` `worn`, set on S18b in `TERMINAL_SHOTS` and on S10's `TerminalThermo`):
  - A ghost: the same text at 26%, blurred, 1.2% of the text width to the right.
  - The hold slips: on each tick (every 2 frames), each of three slots has a 45% chance to tear 1–2 whole rows sideways by up to ±0.45 of a line height. The rows follow the text's own line grid, counted from the bottom. Rows only move; letters don't slant.
    - The first try, an SVG displacement filter from noise, slanted letters within a line so they read as italics, and was replaced.
  - A hum bar rolling down the screen every 70 frames, and per-frame flicker (up to 14% darker).
  - Snow at 13%, scanlines at 0.36 (was 0.22), bloom at 9 px (was 6), and a darker edge (vignette from 38% to 0.88, was 50% to 0.65).
  - All of it is seeded by the frame number, so renders repeat. The text and its timing are unchanged.
  - S05, S24 and S27a (`worn` off) render as before.
- **Checked:**
  - Test stills at frames 1850, 1876, 1878 and 1880 (S18b), and 670 (S10).
  - Frames 1808, 1879, 1886 and 1935 taken from v19: the worn 1103 next to the clean 1101.
  - "NOT MET" and "No YuE2 run attempted" still read through the wear.
- Rendered `video/out/animatic_v19_540p.mp4` (180.10 s, 14.4 MB, CPU).

## 115. 2026-11-27 — Cabinets by box (the new box's 1101, the old box's 1103, worn); the brief updated; animatic v20

- User: "Yes, 1101 means the new box. Go ahead and update the brief too."
- **Cabinets by box:**
  - `config/picks.json`: `monitor_cabinet` and `monitor_cabinet_S24` are replaced by `monitor_cabinet_new_box` = `monitor_cabinet_s1101` and `monitor_cabinet_old_box` = `monitor_cabinet_s1103`. 1103 is the user's first pick (entry 70). The `_doc` keeps the history.
  - `scripts/build_timeline.py` writes them to the timeline as `cabinets` and gives S05's panel the new box's. The per-shot `cabinet` from entry 114 is gone.
  - `video/src/Animatic.jsx`:
    - `TERMINAL_SHOTS` entries name their `box` (S18b old, S24 new). `TerminalShot` takes that box's cabinet.
    - The screen is worn when the box is old.
    - `cabinetOf` is gone.
    - The card legend gains R, "Blender render".
  - `video/src/scenes/Scenes3.jsx`: S10 uses the old box's cabinet (worn). S27a, the review page, uses the new box's. So does the unused `BatchThenTime`.
  - **Result:** S05, S24 and S27a are on 1101 with a clean screen. S10 and S18b are on 1103, worn.
- **The brief** (the Claude Doc, rev 90 → 115, edited directly; mirror `docs/brief.md` patched to match):
  - **Source key:** adds **R**, Blender render (stamped).
  - **Content guardrails:** rendered shots carry the "RENDERED LOCALLY" stamp; real footage carries neither stamp.
  - **Visual system:**
    - Censor stamp: adds the RENDERED LOCALLY twin, with the triangulated default cube for its seal.
    - Real screens: each box has its own cabinet, and the old box's screen has heavier CRT wear.
  - **Acceptance criteria:** every R shot carries the RENDERED LOCALLY stamp.
  - **Open lines:** in S18, the probes carry the sticks off (it was the gloved hand).
  - **Rows:**
    - S02: the rendered mockup check (no date, check number, bank or account numbers; an anonymous payee), C → R.
    - S05: the cabinet is the new box's.
    - S11: rendered, the book full, one stamp torn out after the newspaper clears, C → R.
    - S14: rendered, the last stamp torn out, C → R.
    - S15: a rendered mockup box at f/22, C → R.
    - S16: its S02 insert is rendered, G + C → G + R.
    - S18: rendered, the probes in place of the hand, C → R.
    - S18b: the push-in and the worn screen.
    - S24: the new box's terminal alone, pushed in to its "done" and "OK" lines, with no review page or time card, S + G → S.
    - S38: rendered, the drawer opening on its own and the stamp tearing free with no hand, C + G → R + G.
  - The S02 check's dollar amount stays out of the brief: its source still waits for the user's approval.
- **Timeline rebuilt** from the patched mirror: the sources above changed; still 33 shots, 180.092 s.
- **Checked:** stills at frames 150 (S05 on 1101), 2350 (S27a on 1101), 670 (S10, worn 1103) and 1880 (S18b, worn 1103).
- Rendered `video/out/animatic_v20_540p.mp4` (180.10 s, 14.4 MB, CPU).

## 116. 2026-11-27 — The user's updated mix: harmonies and oohs added, timing unchanged; animatic v21

- User: "stems and master updated in place in ~/Downloads/ration-your-ram*". Copied unchanged (sha256 checked) into `audio/mix/mix_2026-11-27/`; the Nov 26 mix stays. `.DS_Store` not copied.
  - `ration-your-ram.wav` `ace8d75f…`: 48 kHz 32-bit float stereo, 165.116 s of file (was 165.691 s). Audio still ends at 165.00 s (−90 dBFS), as yesterday's did. RMS −16.5 dBFS, peak −1.04 dBFS (was −16.3 / −1.04).
  - Stems, 16-bit: `Instrumental.aif` `6d069f06…`, `Sung.aif` `9202bea2…`, `Spoken.aif` `912004d3…`, and two new ones, `Ooohs.aif` `9f637517…` and `Sung harmonies.aif` `e1d68df1…`.
- **Measured against the Nov 26 stems** (CPU, numpy):
  - Instrumental and Spoken: the audio is sample-identical. Only the files' bytes outside it differ.
  - Sung: the same timing; cross-correlation lag is 0.00 ms (within ±0.08 ms) in every 4 s window from 8 to 148 s. It is 1.2–4.4 dB quieter, about 3 dB in most windows. It is also processed differently: after matching lag and gain, the residual is −6 to −12 dB.
  - New stems, spans above −45 dBFS (0.1 s steps, gaps under 1.5 s merged):
    - Ooohs (94.21 s of file): 59.3–64.2, 68.6–71.0 and 88.3–93.2 s.
    - Sung harmonies (141.32 s of file): 27.8–43.9, 52.2–53.8, 56.9–58.6, 70.8–75.3, 81.2–82.8, 85.9–87.5, 95.3–96.7 and 126.6–140.5 s.
- **Transcription not rerun:** the lead vocal's and the voice-overs' timing is unchanged, so `timing/mix_2026-11-26/` still applies.
- **Timing map:** `scripts/build_timeline.py --mix audio/mix/mix_2026-11-27/ration-your-ram.wav --transcript timing/mix_2026-11-26 --opening panel` → `video/src/data/timeline.json`. The mix is hard-linked as `video/public/audio/mix_2026-11-27.wav`.
  - Every shot (33) and caption (34) lands on the same frame as in v20. The song's end moves from 165.092 to 165.091 s, and the total is still 4,322 frames.
- Rendered `video/out/animatic_v21_540p.mp4` (180.10 s, 14.4 MB, 49 s on the CPU; the GPU was not used).
  - **Audio:** it is the new mix, at 0 ms lag. At 30, 60, 90 and 135 s, the residual against the new mix is −10.3 to −10.7 dB, the AAC floor (v20 measures −10.7 / −10.3 against its own mix). Against yesterday's mix it is −4.9 to −7.2 dB. The end card is silent.
  - **Picture:** against v20, average PSNR is 51.7 dB. The 258 frames under 45 dB all fall in S27a–S28 (frames 2357–2635), down to 35.6 dB, and the difference is encoder block noise. Rendered as a still, frame 2498 is bit-identical on both timelines.
- Not changed: the brief. Its Inputs row lists three stems (Instrumental, Sung, Spoken), and the mix now has five.

## 117. 2026-11-27 — The posters' memory sticks redrawn

- User: "while you're at it, also look into the posters themselves: the RAM sticks don't look quite right (pins in air, etc.)".
- **What was wrong** (`Dimm` in `video/src/props/Props.jsx`, used only by the "Your memory is needed at the front" and "Ration your RAM" posters):
  - The gold contacts were separate strips below the board's edge, on the poster's background.
  - They ran straight across the key notch.
  - The notch was a black tab sticking down out of the board, not a slot cut into it.
- **Now:**
  - The board runs to its bottom edge, and the contacts are pads on it, flush with that edge.
  - The key notch is a round-topped slot cut up into the edge, off-centre as on DDR4, and the contacts stop either side of it.
  - The bottom corners are chamfered, and each end has the round notch for the slot's retention clip.
  - The chips sit above the contacts.
- **Re-rendered** with `npx remotion still src/index.jsx PropPosterFront|PropPosterRation` (CPU): `deliverables/props_2026-11-26/poster_your-memory-is-needed.png` and `poster_ration-your-ram.png`, 2550×3300 (Letter at 300 dpi).
  - The six-page `props_print_letter_300dpi.pdf` was rebuilt with PIL in the same page order. The other four pages are unchanged.
  - The first versions (both posters and the PDF) moved unchanged to `archive/props_2026-11-26_v1/`, which has a README. `.gitignore` keeps them out of git like the deliverables; they are listed in `MANIFEST.sha256`.
- No rendered shot used these two posters yet: S02 has only "Loose tabs sink ships". They are for S01.

## 118. 2026-11-27 — The fanfare split for the S01 probe band; its music map

- User: "For the intro scene (at the countdown), use the techniques from Sandbox and All Systems Operational to animate a "band" of probes with the posters behind them". The intro scene is S01, under S03's countdown (0–4.24 s).
  - Both films drove each player from its own part: Sandbox Rhapsody from MIDI and stems (`sr_anim.py`), All Systems Operational from a music map of its stems (`scripts/music_map.py`, entry 16 there).
  - This mix has only one Instrumental stem, so it is split here first.
- **Split** (`scripts/logged.py` → `runs_aux/stems-instrumental-6s/20261127-095115`): python-audio-separator 0.48.0, Demucs v4 `htdemucs_6s` (weights `5c90dfd2-34c22ccb.th`, sha256 `34c22ccb381c…`, downloaded on first use; their licence is still to record in `docs/sources.md`, as for the RoFormer model).
  - Input: `audio/mix/mix_2026-11-27/stems/Instrumental.aif`. Output: `audio/stems/mix_2026-11-27/instrumental_htdemucs_6s/` (bass, drums, guitar, other, piano, vocals; FLAC, 16-bit, 48 kHz).
  - Separation 7 s; wall 10.55 s; GPU (new) peak 234.97 W / 1,839 MiB, 0.265 Wh; UPS peak 414 W, 0.677 Wh (10 samples, 0 failed).
  - Levels over the song (RMS, dBFS): bass −25.1, drums −25.0, other −30.3, guitar −37.9, piano −43.9, vocals −72.5. The six sum back to the Instrumental within −20.7 dB.
- **What plays under the countdown:**
  - 0–1.75 s: the drums alone.
  - From 1.76 s: the bass and "other" (the brass) come in, and the drums drop to about −40 dB.
  - The piano and guitar stay at −74 to −92 dB, so they're not in the band.
- **Music map** (new `scripts/music_map.py`, CPU, no random process; `.venv/bin/python -I scripts/music_map.py` → `timing/mix_2026-11-27/music_map.json`, window 0–4.8 s, 1.5 s):
  - Drum hits in three bands:
    - kick (under 120 Hz): 6 hits, 0.34–2.07 s;
    - snare (2–5 kHz): 11, 0.34–4.77 s;
    - cymbal (over 7 kHz): 7, 0.63–4.40 s.
  - Notes from pYIN:
    - bass: G2 at 1.74 s, F2 at 2.16, C2 at 2.76, F2 at 3.34, C2 at 3.92, plus quieter repeats;
    - brass, the line the tracker follows: E3 at 1.86 s, F3 at 2.16, A3 at 2.42, A3 at 3.00, 3.58 and 4.16, and so on.
  - Each event carries its level (dB re its part's loudest moment in the window).
  - Per-frame envelopes for the drums, bass and brass, and S03's beat grid (0.581 s).
  - The score's intro line (version A's `score.abc`) doesn't line up with the render (its first brass note falls at about 2.0 s, the stem's at 1.86 s), so the band plays from the stems.

## 119. 2026-11-27 — "YOUR MEMORY" on a plain panel

- User: "also, "YOUR MEMORY" is hard to read". The black headline of "Your memory is needed at the front" was set straight over the red and cream rays.
- `PosterFront` (`video/src/props/Props.jsx`): the top of the poster, behind the headline, is now a plain cream panel (halftone kept) with a heavy ink rule where the rays begin. It mirrors the ink panel under "IS NEEDED AT THE FRONT". The stick and the rays below are unchanged.
- Re-rendered with `npx remotion still src/index.jsx PropPosterFront` (CPU) → `deliverables/props_2026-11-26/poster_your-memory-is-needed.png`. `props_print_letter_300dpi.pdf` was rebuilt again with PIL.
- The versions from entry 117 (this poster and the PDF) moved unchanged to `archive/props_2026-11-26_v2/`, which has a README.

## 120. 2026-11-27 — The master again, harmonies tightened

- User: "for the next animatic (likely this one): I updated the master in ~/Downloads again. The only change is tightened timing on the harmonies (nothing you need to handle differently on your part)."
- Only `ration-your-ram.wav` changed (sha256 `c9998534…`, 165.691 s of file; audio still ends at 165.00 s; RMS −16.5 dBFS, peak −1.04 dBFS). The five stems are byte-identical to entry 116's.
- Copied unchanged into `audio/mix/mix_2026-11-27b/`. The stems there are hard links to `audio/mix/mix_2026-11-27/stems/` (the same files), and that mix stays.
- **Against entry 116's master:** differences only at 28–45, 52–54, 56–65, 68–76, 81–83, 86–93, 95–97 and 126–141 s. Those are the spans where the Sung harmonies and Ooohs stems play. Elsewhere it is within −81 dB, and it is identical under the countdown (0–4.3 s).
- **Timing map** rebuilt on it (`--mix audio/mix/mix_2026-11-27b/ration-your-ram.wav --transcript timing/mix_2026-11-26 --opening panel`; hard link `video/public/audio/mix_2026-11-27b.wav`). Every shot and caption is on the same frame as before; still 4,322 frames.
- The S01 band's music map (entry 118) stays `timing/mix_2026-11-27/music_map.json`: it comes from the Instrumental stem, which hasn't changed. `scenes/blender/lib/ryr_band.py` names it directly.

## 121. 2026-11-27 — S01 rendered: a probe band before the posters, under the countdown; animatic v22

- User (entry 118): "For the intro scene (at the countdown), use the techniques from Sandbox and All Systems Operational to animate a "band" of probes with the posters behind them".
- **The shot** (`scenes/blender/shots/s01.py`, new; library `scenes/blender/lib/ryr_band.py`, new; 102 frames, 0–4.24 s, under S03):
  - **Set:** a wooden bandstand against a plaster wall dressed with the three posters as printed (entries 117 and 119): "Loose tabs sink ships", "Ration your RAM" and "Your memory is needed at the front".
  - **Players:** four of the series' probes, built by Sandbox Rhapsody's kit unchanged. The trumpet and bass players have its amber LED; the trombone and the drummer have Not Yet's green.
- **How each part plays** (from the music map, entry 118):
  - **Drums** (alone 0–1.75 s): sticks struck onto the snare and cymbal on each hit's frame. The cymbal is the right hand's; the snare figure alternates hands. On the kicks, the bass drum thumps and the drummer dips.
  - **Upright bass** (from 1.74 s):
    - the left hand stops each note on its string (G2 open; F2 on the D string; C2 on the A string; positions from the semitone spacing);
    - the right hand plucks across the string on the onset;
    - the plucked string rings.
  - **Trumpet and trombone** (from 1.86 s): the horns are lowered while the drums play alone and come up between 1.05 and 1.55 s.
    - The trumpet's pistons follow Bb-trumpet fingerings of the brass line.
    - The trombone's slide moves to each note's position over the 4 frames before it.
    - The probes' "sing" (lift, lens up, halo) breathes with the brass envelope.
  - **Everyone:** LEDs pulse on their own notes. Each player's light comes up when their part comes in. The camera eases in and bumps on the main kicks.
- **Techniques and where they come from** (both films are the user's, MIT):
  - **Sandbox Rhapsody** (`sr_anim.py` @ 9ff2b2a): `write_keys`, `_merge` and the striker, key_press, bell and led_pulse rigs are copied into `ryr_band.py` with their timings. They're copied, not imported, because `sr_anim` loads that film's own config at import. Every contact lands on its event's frame.
  - **All Systems Operational** (`blender/perf_band.py`, `perf.py` @ cf59e82):
    - each player is driven by its own stem's map;
    - everyone has a bob on the beat (scaled by the part's energy), breathing, a half-time weight shift and lean-ins;
    - grips are solved every frame with a two-bone IK;
    - the camera bumps on the main kicks.
  - For the IK, the drivers from the probe's single arm-reach value to its shoulder and elbow are removed, and those rotations are keyed from the solve. The drumsticks are extensions of the forearms.
- **Checks:**
  - **Reach** (the IK reports how far each hand falls short of its target): 0 mm for the horn players and the drummer. The bassist's left hand is 4.6 mm short at frame 43, lifting off the board for the open G; the right hand is 0.7 mm short.
  - **Hits** (on the saved scene, CPU): a stick tip is closest to the cymbal on the hit's own frame for 6 of 6 hits. For the snare it is 5 of 9 on the frame and 8 within one frame.
- **Renders** (`scripts/logged.py` → `runs_aux/render-S01/`; Blender 5.2.5, EEVEE): six test-still runs, kept in `renders/S01/*-stills`.
  - Between tests: reframed closer, the light down, the rim light made a spot (an area light lit the wall above it in a hard diagonal), the bass scaled 1.15 and darker, the kit scaled 1.3, and the cymbal and bassist moved within reach.
  - The shot: `renders/S01/20261127-100909`, 1440×1080, 64 samples, 102 frames. Wall 37.34 s; GPU (new) 2.817 Wh, peak 309.89 W / 2,406 MiB; UPS 4.281 Wh, peak 450 W (38 samples, 0 failed).
  - Encoded with `scripts/encode_render.sh` (4.4 MB) and listed in `config/renders.json` as S01.
- **Animatic:**
  - `scripts/build_timeline.py` attaches a render to a shot's underlay, with its render note. The brief's row for S01 still describes the boxes powered off.
  - `video/src/Animatic.jsx` `Countdown`: S01 plays under the leader. Inside the circle there's a light scrim with a sweep on each count; the ring, cross and numbers have a dark halo; the title sits on a dark band; the label reads from the render note.
  - The RENDERED LOCALLY stamp shows over S03 while S01 plays.
  - Fixed during the check: the title was hidden behind the render (stacking), now drawn above it.
  - Rendered `video/out/animatic_v22_540p.mp4` (180.10 s, 14.6 MB, 49.6 s on the CPU). Its audio is entry 120's master: at 2, 30, 60 and 130 s the residual against it is −10.7 dB (the AAC floor), while against entry 116's it is −6.3 to −8.8 dB where the harmonies changed.
- Not changed: the brief. Its S01 row still has "Both boxes side by side, powered off, in a room dressed with period posters" as C.

## 122. 2026-11-27 — S28 rendered: the new box beside the probe band, its UPS playing take 4's run (superseded by 123)

- User: "Also render S28. Show a depiction of the box next to the band of probes, and use real power data from one of the runs. I put a video of the machine in ~/Downloads: most obvious visible internals: the 5090, RGB RAM, and Noctua CPU fan; the UPS showing both load in watts and later mains voltage sag as a result. I also sent reference photos of the UPS and case here (marketing photos direct from APC and Lian Li)."
- **Inputs:**
  - The video: `~/Downloads/20261015_185043.mp4` (filmed Oct 15; 24.05 s, 3840×2160, HEVC, 59 fps), copied unchanged to `footage/new_box_2026-10-15/`.
    - Through the glass, from the front corner, it shows a twin-tower air cooler with beige-framed brown fans, RGB memory glowing purple beside it, and the black graphics card under them with its 12V-2x6 cable.
    - The UPS's LCD shows an ON LINE plug icon, a five-step LOAD wedge and a battery gauge, then "LOAD 845 W" and "IN 114 V" in seven-segment digits.
  - The two product photos (UPS and case), copied to `footage/reference_2026-11-27/`. `.gitignore` keeps them out of git: they are reference only.
  - No maker's name, logo or model text is modelled. The brief keeps real names to the end card.
- **Which run:** take 4's render, `runs/new/song/20261125-144622-render` (the run S05 and S24 show). Its `ups.csv` has 181 readings with power, one a second:
  - from 162 W at 119 V at the start, to a peak of 819 W 87.2 s in;
  - the line voltage at its lowest, 114 V, 134 s in.
  - Other runs peaked higher (936 W, the M8y2 training), but this is the run that made the song.
- **Music:** S28 (105.72–109.80 s) is a stop and a hit.
  - The band is silent until 106.08 s, then comes in: a cymbal crash and the snare, the brass line A3–C5, the bass and the kicks.
  - It stops about 108.4 s, under "I've a cellar full of chips".
  - `scripts/music_map.py` gained `--from`/`--name`: event times stay song times, and a later window's beat grid is anchored on its first strong drum hit. That produced `timing/mix_2026-11-27/music_map_S28.json` (105.2–110.4 s). Re-run without the new options, S01's map comes out byte-identical.
- **Code:**
  - `ryr_band.py`: S01's set, band and stage lights move into `bandstand()`, `band()`, `stage_lights()`, `kick_bumps()` and `solve()`. `use_map()` sets a shot's window and start time. The beat bob is anchored to the map.
    - Sticking change: the snare is now always the left hand's. In S01 every snare hit already went to the left, but in S28 one alternated to the right, which can't reach the snare (17 mm short).
    - `scenes/blender/shots/s01.py` now calls these functions. Re-rendered on the new code (frames 8, 31, 50 and 80, `runs_aux/render-S01/20261127-103137`), it matches the committed S01 render within one level per channel (PSNR 80–90 dB), so that render stands.
  - `scenes/blender/lib/ryr_box.py` (new): the case, the UPS and its LCD.
    - The LCD's digits are seven-segment bars, each a lit copy over a faint "ghost", switched per frame (`key_lcd`).
  - `scenes/blender/shots/s28.py` (new): the bandstand and band, then the new box at real size on the floor beside the stand, the UPS in front of it.
    - On the band's entrance (frame 9) the box powers up. The cooler, rear and intake fans spin up from idle, the card's fans start from stopped, and the memory's RGB comes on, cycling purple to blue as in the video.
    - **The LCD:** it shows LOAD from the run's first reading (162 W) to its peak (819 W) over frames 9–58, which is 42.7× real time, holding the peak. It then switches to IN and shows the voltage from 119 V to its low of 114 V over frames 65–90 (128.6×). Each reading is the run's own, changing at most every other frame. The load bars follow `load_pct`; the battery reads full.
    - **Camera:** wide on band and box, then pushing in to the LCD from frame 26 to 64, its focus following.
- **Renders** (`runs_aux/render-S28/`): two test-still runs (the second turned the case to a three-quarter view as in the photo, and fixed the fins, glass, wall and sticking), then all 98 frames → `renders/S28/20261127-103832` (wall 51.96 s; GPU 4.682 Wh, peak 378.61 W; UPS 6.864 Wh, peak 540 W).
  - Rendered `video/out/animatic_v23_540p.mp4` with it (14.7 MB). It was not sent: the user's notes (entry 123) came in during the check, so it is superseded and kept.

## 123. 2026-11-27 — S28 after the user's notes: the digits spaced, the case and motherboard detailed; animatic v24

- User: "add some more spacing between the 7-segment numbers: the digits are blending together, making it hard to read. also add more detail to the case, particularly the motherboard".
- **The LCD** (`ryr_box.ups`): the digits are 7.2 mm wide (from 9.5), 11.8 mm apart, with about 3 mm between them (it was 0.2 mm). The segments are thinner (1.5 mm), and the LOAD/IN label and W/V unit are moved clear of the digits.
- **The motherboard** (`ryr_box.pc_case`): it was modelled sideways (305 mm front to back), with the memory off its front edge. It is now an ATX board, 244 mm front to back and 305 mm tall, laid out as real boards are:
  - a textured board with faint traces;
  - the rear I/O shroud with an accent line, the VRM heatsink over the socket (machined grooves), capacitors beside it, and the 8-pin CPU power with its cable up through the top;
  - the socket, four DIMM slots with latches, and the two RGB sticks in slots 2 and 4;
  - the 24-pin with its sleeved cable into a tray grommet, and three grommets in the tray;
  - SATA ports, three expansion slots (the first and third steel-armoured), an M.2 plate, the chipset heatsink, and headers along the bottom edge.
  - The cooler sits on the socket (a nickel base, heat pipes up into the towers), held clear of the I/O shroud and the memory. The card hangs from the first slot with its fan side down.
- **The case:**
  - slot covers on the back wall, the card's bracket over the first four;
  - two intake fans behind the front mesh, spinning up with the rest;
  - the glass's printed black border and a perforated PSU shroud;
  - the card's backplate perforated, with end caps and its power plug.
  - A soft light inside the glass, on the board, comes up with the power so the board's parts read. The glass reflects less.
- **Renders** (`runs_aux/render-S28/`): two test-still runs, then all 98 frames → `renders/S28/20261127-104537`.
  - Wall 53.66 s; GPU (new) 4.897 Wh, peak 395.54 W / 2,408 MiB; UPS 7.218 Wh, peak 567 W (56 samples, 0 failed).
  - Encoded (3.6 MB). `config/renders.json` lists entry 122's run as superseded.
  - **Checks:**
    - IK: the drummer and horn players are within reach; the bassist's left hand is 4.3 mm short at frame 49.
    - Hits: a stick tip is closest to the cymbal on the hit's frame for 2 of 2, and to the snare for 2 of 3.
    - The LCD reads 162, 198, 522, 783, 594, 549 and 819 (W), then 117, 116 and 114 (V).
- **Animatic:** timeline rebuilt (S28 gets its render; still 4,322 frames). Rendered `video/out/animatic_v24_540p.mp4` (180.10 s, 14.7 MB, 50.5 s on the CPU).
  - Against v22, only frames 2537–2750 differ: S28, and the encoder settling into S29.
  - Checked: the bloom into Technicolor and the RENDERED LOCALLY stamp on S28. "IN 114" sits above the caption.
- Entries 122 and 123 are one commit: the notes came in while 122's render was being checked, so its code was changed before it was committed.
- Not changed: the brief. Its S28 row still says "The new box's fans spin up; wattmeter on the wall", source C.

## 124. 2026-11-27 — S28: the flicker in the case fixed, the UPS display slowed; the brief updated (S01, S28); animatic v25

- User: "Yes, update the brief. Looks like there's some z-fighting/flicker inside the case. Also reduce the framerate on the UPS display; it's hard to read as a result as-sis".
- **The flicker:** measured on entry 123's render over frames 66–97, where the camera holds still. A pixel counts as flickering if it changes by more than 10 grey levels between frames in at least 30% of the frames.
  - 2,479 such pixels in the case, nearly all on the cooler's front fan (3,037 in the frame; the rest are the cymbal still ringing and the LCD's digits).
  - The fans' rotation was blurred in a single straight step, so at 24 fps the blades strobed. `s28.py` now blurs over 8 steps along the arc (`eevee.motion_blur_steps`, max blur 64 px).
  - After: 5 flickering pixels in the case (506 in the frame).
- **Surfaces that shared a plane, separated** (`ryr_box.pc_case`), as they could fight while the camera moves:
  - the walnut frame's corners (the horizontal pieces now run between the verticals; the top and rear pieces stop short of the front and top pieces);
  - the top panel, 0.5 mm below the walnut's top;
  - the right panel short of the back panel;
  - the glass's printed border, now 1.6 mm behind the glass (it was 0.1 mm);
  - the card's end caps, clear of its fins.
  - The UPS screen's layers are spaced: ghost segments 0.35 mm and lit ones 0.7 mm in front of the backing, with the cover glass 1 mm in front of them.
  - The camera's clipping range is 0.05–10 m. The fin stripes are half as fine (they shimmered as the camera moved).
- **The UPS display** changes reading every 8 frames, three times a second; it was every other frame.
  - LOAD steps 162, 513, 522, 783, 531, 549, 819 W, the last on the run's peak, and holds.
  - IN steps 119, 115, 115, 114 V.
  - That is 43.6× and 134× real time. Read back from the saved scene's keyed segments.
- **Render:** `renders/S28/20261127-105731`, all 98 frames (`runs_aux/render-S28/20261127-105723`). Wall 57.64 s; GPU (new) 4.933 Wh, peak 363.87 W / 2,408 MiB.
  - UPS 7.473 Wh, peak 531 W (58 samples, 0 failed).
  - `config/renders.json` lists entry 123's run as superseded.
- **The brief** (the Claude Doc, rev 115 → 120, edited directly; mirror `docs/brief.md` patched):
  - S01: rendered, the probe band before the three posters, each probe playing its own part from the fanfare's stems as in Sandbox Rhapsody and All Systems Operational, the countdown and title over it. C → R.
  - S28: rendered, the new box at real size beside the band, powering up as the band comes in, its UPS's display playing take 4's run time-lapsed (the load to its peak, then the mains sag). C → R.
  - Bookends: the video opens on the probe band, not the two machines switched off.
- **Timeline** rebuilt from the mirror: S01's underlay and S28 are now R; still 4,322 frames.
- Rendered `video/out/animatic_v25_540p.mp4` (180.10 s, 14.7 MB, 50.5 s on the CPU). Against v24, only frames 2537–2750 differ (S28, and the encoder settling after it).

## 125. 2026-11-27 — S28: the UPS display slowed to four readings, the voltage on a line below the power; animatic v26

- User: "hm now there's too much going on in the UPS display. Cut the voltage sag, just show the power increase", then, before that was rendered: "actually: deviate from the UPS' actual display and put the voltage below the power".
- **The display** (`ryr_box.ups`, `key_lcd`): it departs from the real UPS in one way.
  - The screen is 18 mm taller. Under the load line (LOAD … W, as before) is a second, smaller line, IN … V: the input voltage of the same reading.
  - The real display shows one or the other.
- **The readings** (`s28.py`): the run's first reading until the band comes in (frame 9). Then four readings evenly spaced through take 4's run up to its peak, one every 29.1 s of the run (43.6× real time). Each is held 16 frames (two-thirds of a second), and the peak is held to the end:
  - frame 0: 162 W / 119 V;
  - frame 25: 522 W / 117 V;
  - frame 41: 531 W / 117 V;
  - frame 57: 819 W / 115 V.
  - Even spacing gives a climb without choosing readings; the run's dips between them (e.g. 783 W then 531 W) fall between samples. The lowest voltage (114 V, 134 s in) comes after the peak and isn't shown.
  - Read back from the saved scene's keyed segments.
- **An interrupted run:** `runs_aux/render-S28/20261127-110419` began a LOAD-only render after the first message. It was cut off before Blender started: its `output.log` is empty, there is no `run.json`, and no frames were written. It's kept as it is.
- **Render:** `renders/S28/20261127-110609`, all 98 frames, after one test-still run.
  - Wall 58.09 s; GPU (new) 4.986 Wh, peak 374.73 W / 2,408 MiB.
  - Encoded. `config/renders.json` lists entry 124's run as superseded.
  - Flicker re-measured as in entry 124: 5 pixels in the case. The voltage line clears the caption.
- **The brief** (Doc rev 120 → 121, edited directly; mirror patched): S28's display is now "the load climbing to its peak, with the mains voltage sagging on a line below it (a line the real display doesn't have)". It read "then the mains voltage sagging".
- Timeline rebuilt; `video/out/animatic_v26_540p.mp4` (180.10 s, 14.7 MB, 50.9 s on the CPU). Against v25, only frames 2537–2750 differ.

## 126. 2026-11-27 — S24 cut, its time given to S25 (the SOLD OUT shop); spoken lines no longer captioned on screen; animatic v27

- User: "hm, delete S24 entirely and give its time to the "SOLD OUT" shop instead. also remove the burned-in captions from the spoken parts".
- **S24 cut:** the new box's terminal on "I went down to the corner shop" (entries 113–115).
  - S25, the generated newsreel of a queue outside a shop with a hand-lettered SOLD OUT sign (`S25_s1201`, the user's pick), now starts on S24's cue. It runs 78.40–82.08 s (3.68 s, 88 frames); it was 80.70–82.08 (1.38 s). Nothing else moved; still 4,322 frames, now 32 shots.
  - The clip is 3.04 s (73 frames). Rather than freeze on its last frame, it plays slowed to fill the shot: 0.83× (73/88), Remotion's `playbackRate`. `scripts/build_timeline.py` writes each clip's frame count (`clip_frames`, from ffprobe) for this.
  - Code: `build_timeline.py` puts S25 on "I went down to the corner shop" and drops S24 from the order. `Animatic.jsx` drops S24's terminal entry, leaving a note. The superseded S24 scene components stay, unused.
- **Captions:** the burned-in captions now cover the sung lines only.
  - The announcer's lines (the intro, `vo_intro`, 2.2 s; the tag, `vo_tag`, from 146.4 s; the `Spoken` stem) stay in the timeline's captions, for the captions file the brief asks for, but aren't drawn (`Animatic.jsx`).
- **The brief** (the Claude Doc, rev 121 → 125, edited directly; mirror `docs/brief.md` patched):
  - S24's row deleted. S25's cue is now "I went down to the corner shop to buy a single stick".
  - "S18b into S24" → "S18b into S25". The new box's screens are now S05 and S27a.
  - Captions: "Burned in for the sung lines only: the announcer's spoken intro and tag aren't captioned on screen, though they stay in the captions file."
- **Checks** (stills at half size): S25 at its new start and end, with the sung caption; no caption over the intro's title card or the tag; sung captions as before.
  - Through S25's last 20 frames the picture keeps changing (mean change 7–12 levels a frame; one near-repeat, from the slowed rate).
- Rendered `video/out/animatic_v27_540p.mp4` (180.10 s, 14.5 MB, 50.7 s on the CPU).
  - Against v26, these frames differ: 32–256 (the intro's caption gone), 1851–1969 (S18b's end into S25), and 3514–3959 (the tag's captions gone).
  - Plus scattered frames in S08 and S26 at 38–40 dB, which look identical side by side (compression noise on fine halftone).

## 127. 2026-11-27 — S12 from the user's screen recording: synced, cropped and panned; animatic v28

- User: "Screen recording for S12 is in. You'll need to crop and maybe pan it appropriately. It's of my Mac with the following windows: QuickTime with the animatic from above for syncing (there's a timestamp visible in the player to sync to in addition to the actual video itself), Firefox with the tabs I'm closing, and Activity Monitor showing RAM usage." The tabs, in order: this Claude Code session; PCPartPicker with the new box's build and its current price; Newegg's Black Friday listings for 5090s; Micro Center's 32 GB+ Blackwell cards (only PRO 6000s, the 5090s out of stock); camelcamelcamel's price history of a 64 GB DDR5 laptop kit; the source of the Altman quote, playing silently with captions.
- **The recording:** `~/Downloads/Screen Recording 2026-11-27 at 11.46.06.mov`, copied unchanged to `footage/s12_2026-11-27/` (3600×2338, H.264, 20.83 s, 813 frames at a variable rate).
- **Sync:** QuickTime in the recording plays animatic v27.
  - At 12.00 s its S12 card reads "master 00:34:14 · mix 34.59 s".
  - The animatic's cuts into S10, S12, S13 and S14 show at 4.39, 11.31, 18.39 and 20.77 s.
  - So master = recording + 22.58 s, and S12 (33.88–40.94 s) is 11.30–18.36 s of the recording.
  - Encoded from 11.30 s, 7.125 s at a constant 24 fps, full size (libx264 CRF 14, CPU, 7.4 s) → `footage/s12_2026-11-27/S12_from-11.30s_24fps.mp4` (6.1 MB), hard-linked as `video/public/captures/S12.mp4`. Its first frame reads "master 00:33:21 · mix 33.88 s", S12's first frame.
- **What happens in it:**
  - The five tabs close at 13.48, 14.00, 14.54, 15.15 and 15.72 s of the recording (master 36.06, 36.58, 37.12, 37.73, 38.30 s), on the beat, under "like a good citizen can". As each closes, the next tab's page shows.
  - The video starts at 17.0 s; its captions read "And so we're not going to need all the stuff in the data center." from 17.6 s. The quoted line, "from a global allocation perspective…", comes at about 19.5 s, after S12 has cut to S13.
  - Activity Monitor (16 GB physical memory, 11.10 GB swap throughout): Memory Used 14.28 GB before the closes, 13.71 GB after, then 13.91 and 14.12 GB as the video plays.
- **Crop and pan** (`config/captures.json`, new; boxes in the recording's pixels, 4:3):
  - Frames 0–112: the whole Firefox window, `[1380, 40, 2136]`, from y 40 so the tab strip clears the gate's rounded corners. A sliver of the menu bar shows.
  - Eased in over frames 112–136.
  - From frame 136 to the end: `[1400, 1112, 1634]`, the video's captions over Activity Monitor's memory panel, low enough that the panel clears the lyric caption. That arrives with "The server needs it more than you".
- **Censor bars:** none. Bars were measured and set for three things, then removed at the user's word:
  - the store, "7 items in-stock in Westbury": "you can leave Westbury alone, it's also left uncensored in the receipt";
  - the YouTube account photo: "also the YouTube avatar is fine too; it's one of the profile photos associated with the GitHub account I upload the source code as";
  - the other sessions in the Claude Code sidebar: "the Claude Code sidebar is fine too; they're all either open source projects or other videos in the series".
  - "Albert · Max" at the foot of that sidebar is below the crop. The mechanism stays, with an empty list.
- **Code:**
  - `scripts/build_timeline.py` attaches `config/captures.json` to its shot (`capture`, with the bars' times as shot frames).
  - `video/src/Animatic.jsx` `CaptureShot` plays the encode at full size inside the 4:3 picture, transformed by the eased keyed boxes, graded with its act (black-and-white), and tagged "S12 · real screen capture".
- Rendered `video/out/animatic_v28_540p.mp4` (180.10 s, 15.0 MB, 59.5 s on the CPU). Against v27 only frames 813–982 (S12) differ.
  - Checked at half size: frames 820–982, the tabs and pages through the closes, the pan, and the end framing above the caption.
- **Against the brief, for the user** (not changed):
  - Its guardrails say "No real logos or retailer pages in the song or the newsreel, and no real people apart from Sam Altman's attributed quote on the S10 → S11 newspaper".
  - S12 shows four retailer pages, with makers' names (the case's maker, Amazon, the card makers) and the YouTube page of Altman, with him on screen.

## 128. 2026-11-27 — S12: the cut forward to the Altman quote, a pointer on the close buttons; the brief's exception for S12; animatic v29

- User: "Yes I'm good with the rules exception here. They're actual sources for the video, shown as-is. Move the Sam Altman cut so that it actually shows the quote (it's okay and preferred that it doesn't show the "play" go over it). I used the keyboard shortcut so I could get the timing exact while closing tabs -- add a mouse pointer on the tabs' "x" button."
- **The quote:** in the recording the video's captions read "And so we're not going to need all the stuff in the data center." from 17.24 s. "But from a global allocation perspective, actually, it's quite terrible to have" shows from 19.31 s to the recording's end at 20.83 s (from 20.25 s lower down, as the player's controls hide). The play icon shows at 16.5–17.0 s.
  - S12 is now two segments of the recording (`config/captures.json` `segments`):
    - frames 0–111 in sync with the animatic, from 11.30 s, as before (the five closes, the wide Firefox framing);
    - frames 112–169 a cut forward to 18.41 s, cut in to the captions over Activity Monitor (Memory Used 14.12 → 14.22 GB here).
  - The play icon is skipped. The last of the "data center" caption runs to frame 133, then the quote from frame 134 to S12's end (1.5 s, all of it the recording has), under "The server needs it more than you".
  - It can't run longer: the quote's caption starts 1.52 s before the recording ends.
  - Re-encoded from 11.30 s to the end (9.54 s, 229 frames; `footage/s12_2026-11-27/S12_from-11.30s-to-end_24fps.mp4`, 8.4 MB), hard-linked as `video/public/captures/S12.mp4`. Entry 127's shorter encode stays, listed as superseded.
- **The pointer**, drawn on (not in the recording; the closes were made from the keyboard): the system arrow, about 30×47 px in the recording's pixels.
  - It starts over the page, moves to the Claude Code tab's close button by frame 48, and presses each tab's button one frame before that tab goes (frames 51, 64, 77, 91, 105; each pressed for 2 frames).
  - It glides to the next tab's button between presses. The buttons were measured in the recording just before each close: x 1849, 1904, 1984, 2030 and 2030, y 131.
  - It's gone at the cut. The user's real pointer, resting near the bottom of the screen, shows in the second segment as recorded.
- **Code:** `build_timeline.py` passes the segments (start frames in the encode) and the pointer. `Animatic.jsx` `CaptureShot` plays each segment as a `Sequence` with `trimBefore`, and draws the pointer (`Pointer`, eased along its path).
- **The brief** (Doc rev 125 → 127, edited directly; mirror patched):
  - Content guardrails: "The exception is S12, the user's own screen recording of the video's real sources, shown as they were: the new box's build and its price, the retailers' listings, a RAM price history, and the interview the Altman quote comes from, playing with its captions. A pointer is drawn on the tabs' close buttons (they were closed from the keyboard)."
  - Acceptance: "… no real people apart from Sam Altman's attributed quote on the S10 → S11 newspaper, except in S12, the user's screen recording of the real sources, shown as-is."
- **Checked** (stills at half size): the pointer on each tab's close button, pressed on frames 864, 877, 904 and 918 of the master; the cut; the quote above the lyric caption.
- Rendered `video/out/animatic_v29_540p.mp4` (180.10 s, 14.9 MB, 61.7 s on the CPU). Against v28 only frames 815–982 (S12) differ.

## 129. 2026-11-27 — S12: the pan to the Altman quote back, the jump forward made mid-pan; animatic v30

- User: "Bring back the pan on the Altman quote; don't cut directly".
- **The pan:** S12 eases from the wide Firefox framing to the captions over Activity Monitor over frames 112–136 again (`config/captures.json` keys), as in entry 127.
- **The jump forward** in the recording, still needed to reach the quote, is now made mid-pan, at frame 125, so the camera's move carries it.
  - The first segment runs to 16.47 s of the recording (frame 124). The play icon starts fading in over the video at 16.52 s (measured in its own spot this time; entry 128's 16.5 s was by eye).
  - The second segment starts at 18.967 s, so it ends on the recording's last frame (encode frame 228).
  - The "data center" caption shows frames 125–133, then the quote from frame 134 to S12's end, as before.
- **The drawn pointer** stays on the last tab's close button and leaves the frame with the pan (until frame 136).
- **Checked** (stills at half size, master frames 925–960): the wide framing, the pan with the jump at 938 (frame 125), and the quote above the lyric caption.
- Rendered `video/out/animatic_v30_540p.mp4` (180.10 s, 14.9 MB, CPU). Against v29 only S12's frames differ.

## 130. 2026-11-27 — S12: the whole Firefox window above the caption, the rest of the screen masked; animatic v31

- User: "watch the positioning of the burned captions atop it: it's currently covering the PCPartPicker price quote".
- **What was wrong:** the wide framing (`[1380, 40, 2136]`, 0.67×) cut off the window's lower 200 px behind the lyric caption. PCPartPicker's total, "$9894.12" (recording y 1647–1690), was below the picture's edge.
- **Now** (`config/captures.json`):
  - The wide framing is `[1062, 60, 2768]` (0.52×), centred on the Firefox window (x 1388–3503, y 85–1845), so the whole window sits above the one-line caption. That includes the total and its "Buy From Amazon" button, and every page shown in full.
  - The pan to the captions over Activity Monitor (frames 112–136) and that framing are unchanged.
- **Mask** (new, `mask` in the config; `CaptureShot` draws it as an even-odd SVG): only the windows show, with rounded corners (radius 26).
  - Firefox shows throughout; Activity Monitor from the pan on (until then its top peeked out under the window, beside the caption).
  - The rest of the screen is black: QuickTime with the animatic on the left, the desktop's file icons on the right, and the area past the screen's edge that the wider framing now takes in.
- **Checked** (stills at half size): the PCPartPicker total above the caption (master frame 870); no Activity Monitor under the window before the pan (924); the pan (930) and the captions framing (940).
- Rendered `video/out/animatic_v31_540p.mp4` (180.10 s, CPU). Against v30 only S12's frames differ.

## 131. 2026-11-27 — S17 rendered: the old box's set and its power-on screen, from kepler's own readings

- User: "S17: let's do a render for this one too as the CPU cooler is not dusty (I had dusted it before starting this song...) and I don't have a good setup to capture of the BIOS screen. Check kepler directly for something compelling".
- **kepler, read directly** (new `scripts/kepler_facts.py`; read-only over SSH, no root, nothing on the GPU → `video/src/data/kepler.json` with each command, its output and the time):
  - The firmware is version P3.10, dated **06/17/2016**, the date it has had ever since. That is the compelling part.
  - The CPU is the i7-5820K at 3.30 GHz (3.60 GHz max), 6 cores and 12 threads: the CPU the song calls "twelve winters old".
  - The board and the firmware's maker are kept in the file as read, but not put on screen.
  - The installed memory isn't shown: it needs root (`dmidecode`), and kepler has no passwordless sudo. `/proc/meminfo` gives only what's usable.
- **The screen:** a texture (`Props.jsx` `PostScreen`, registered as `TexPostScreen` → `assets/render/textures/post-screen.png`, 1600×1200): a period power-on screen typed from those readings, with the makers' names and trademark marks left off.
  - It is a depiction made for the render, not a capture. The brief's rule against re-creating real screens covers captures shown as captures; this is flagged for the user.
- **The render** (`scenes/blender/shots/s17.py`):
  - The set is the old box's, modelled on the cabinet still its screens use in S10 and S18b (`monitor_cabinet_s1103`): a wooden 1940s cabinet, a bulging rounded screen behind a black bezel, a cloth grille and two knobs, on a table in a dim, lamp-lit room.
  - Its screen has the old box's wear: about 300 scanlines, a hum bar rolling once every 70 frames (as `Monitor.jsx`'s worn screen does), flicker (seeded, 1703) and a trace of snow.
  - The camera holds on the set for 26 frames, then pushes in until "BIOS Date : 06/17/2016" fills the upper frame above the caption (frame 150), and holds.
  - Two test-still runs. Fixed between them: the snow, at 0.10, had washed the screen grey; it is now 0.012.
  - The shot: `renders/S17/20261127-130002`, 185 frames, 1440×1080, 64 samples (`runs_aux/render-S17/20261127-125958`). Wall 53.9 s; GPU (new) 4.155 Wh, peak 319.65 W / 2,276 MiB; UPS 6.338 Wh, peak 477 W (54 samples, 0 failed). Encoded (19 MB, the dark screen's grain).

## 132. 2026-11-27 — S27d from the real review page: the approved score, then the chosen take

- User: "S27d: script something using the actual review page (read-only)".
- **Capture:** `scripts/review_capture.mjs` (read-only: only GETs to the review server and its fonts get through, and nothing is clicked or focused) of the page's song section, at `http://192.168.122.107:8770/`.
  - It now also records each score card's box and whether it was approved or rejected.
  - The first capture, `assets/gen/review/20261127-125058`, was made before that. The second, `20261127-125147`, has the same pixels.
  - One request was blocked, the page's score engraver from a CDN. Its "Sheet music" panels are collapsed on the page, so nothing visible is missing.
- **Data** (new `scripts/build_review_song.py`): hard-links the screenshot to `video/public/gen/review_song.png` (1232×3550) and writes `video/src/data/review_song.json`.
  - That file holds the approved score card the takes were rendered from (the last approved one: version A's edit of score 1, y 2025) and the chosen take (take 4 of `new/song/20261125-144622-render`, y 3258), both from the page's own state.
- **Scene** (`Scenes3.jsx` `ReviewApprove`, set as S27d in `Scenes.jsx`), on the new box's clean screen, as S27a: it opens on the APPROVED stamp of version A's card and scrolls down the real page to take 4, CHOSEN, eased over the shot's 38 frames.
  - It shows the right part of the page's column (from x 560, 60 px clear of the screen's rounded corners), where both stamps are, so they read on the small screen. A first framing of the whole column left them too small and in the corners.
  - Nothing on it is re-typeset.

## 133. 2026-11-27 — S30 rendered: the new box's RGB through a blackout curtain, a warden's flashlight; the RGB round the whole wheel (S28 again); animatic v32

- User: "S30: this is turning out too dark to shoot well; render something here too now that you have the case model". Then, while it was being made: "check the brick texture, it's not aligned below the window", and "also the RAM RGB cycles through all of the colors (I never figured out how to turn it off or change it from the default...)".
- **S30** (`scenes/blender/shots/s30.py`, 49 frames, colour):
  - **Outside:** a brick wall and a sash window, its panes taped in X's against blast.
  - **Inside:** a blackout curtain in two folded panels, and behind it the new box (`ryr_box.pc_case`) on a desk at window height. Its RGB lights the room, leaks round the curtain's edges and top, and shows through a gap between the panels, the box visible in it.
  - **The beat:** over frames 10–22 the right panel is drawn across. It is bunched past the window's edge, so it still covers when drawn. Then a warden's flashlight comes along the wall from the street (out of frame, in a night haze that shows its beam) and passes over the dark window around frame 30.
  - **Light:** night from a cool moon, a street-side fill and a dark blue sky.
  - **Tests and fixes:**
    - The first tests were too dark to read and the glow too faint. Fixed with more moonlight and fill, a stronger RGB wash and spill, the camera moved in, and the gap widened.
    - The first full render (`renders/S30/20261127-130104`, superseded) had each piece of wall round the window start its own brick pattern. The pattern now uses world position, one bond across all four.
- **The RGB** (`ryr_box.rgb_hues`, `key_rgb`): the memory's light bars, the case's glow light, and in S30 the room's wash and the spill, now go round the whole colour wheel.
  - The cycle runs on the song's clock (4 s a cycle), so it carries on from S28 into S30.
  - The user's video holds blue-violet for its 9 s (hue 230–260° measured on the glow, 10 frames a second), so the real cycle is slower or that light was another source. 4 s was chosen so the cycle reads in shots of 2–4 s.
  - Before, it swung between purple and blue.
- **Renders:**
  - S30 `renders/S30/20261127-130304` (`runs_aux/render-S30/20261127-130259`): wall 25.07 s; GPU (new) 2.033 Wh, peak 357.73 W; UPS 3.067 Wh, peak 522 W.
  - S28 again, `renders/S28/20261127-130339` (`runs_aux/render-S28/20261127-130331`): wall 58.42 s; GPU (new) 5.118 Wh, peak 392.59 W; UPS 7.549 Wh, peak 540 W. Entry 125's run is listed as superseded.
  - S17, S28 and S30 are encoded and in `config/renders.json`; timeline rebuilt.
- Rendered `video/out/animatic_v32_540p.mp4` (180.10 s, 15.2 MB, 65 s on the CPU). Against v31 these frames differ: S17 (1396–1580), S27d (2499–2536) and S30 (2750–2799); S28's colour change stays under the 35 dB threshold at half size.
- Not changed: the brief.
  - Its S17 row still has "Close on the old box's dusty CPU cooler or a BIOS date screen" (C), and S30's "Exterior at night … air-raid warden's flashlight sweeps past" (C).
  - S30's picture now matches its row, apart from the source.
- Entries 131–133 are one commit: their files overlap (the renders list, the timeline).

## 134. 2026-11-27 — S39 rendered: a household at the new box beside a cold coal stove; the brief updated (S17, S30, S39); animatic v33

- User: "Yes, update the brief. Make a render for S39 too. Put the PC next to a coal stove, with the PC visibly on and the stove visibly off. Find a suitable group of people from the Ever Present/All Systems Operational kit and show them silhouetted, with the PC's RGB being the primary source of light (it's okay if it has to be unrealistically bright)".
- **The people:** All Systems Operational's copy of Ever Present's figure library v6. That is MakeHuman/MPFB adults of 32–70, of mixed gender, build and height, on a Mixamo rig, 48 people in 9 poses.
  - Copied unchanged with its textures into `assets/vendor/aso/` (431 MB, out of git, in the manifest; `figures.blend` sha256 `a587ce45…`, byte-identical to the source). Also copied: `figlib.py`, the kit's README and both licences, into `scenes/blender/vendor/all_systems_operational/` (`VENDORED.md`). All Systems Operational's tree is unchanged.
  - Chosen from a lineup render of all 48 (`runs_aux/render-S39`, the first run), by outline since they are silhouettes: 6 (a tall man in a suit), 1 and 7 (women in skirts) and 4 (an older, grey-haired man). Suits and skirts give period outlines.
- **New `scenes/blender/lib/ryr_people.py`:** links the library's standing people (never copied into a saved scene) and adds the pose it lacks, "warm": elbows bent and a little out, forearms forward and down, open hands held out, the head bowed toward the heat.
  - The pose is made on a posed copy of the person's rig, as All Systems Operational's `poses.variant()` does, and keeps that project's rule against straight-armed forward arms.
- **The shot** (`scenes/blender/shots/s39.py`, 205 frames, colour):
  - **Room:** a dim room at night.
  - **Stove:** a pot-belly coal stove stands cold: cast iron, its door ajar on grey ash, no glow, its pipe up into the wall, a coal scuttle beside it.
  - **Box:** next to the stove, on a crate at stove height, the new box: fans turning, its memory's RGB going round the colour wheel on the song's clock. It is the room's light: brighter than real inside, three coloured panels keyed with it (on the people, up the wall, on the stove's near side), and a faint cool window light so the cold stove can be seen.
  - **People:** the four stand round the box in two pairs, the middle left open so it glows between them, the outer two side-on, hands out to it. Each sways and breathes a little at their own pace.
  - **Camera:** behind them, so they are silhouettes; it eases in over the shot.
- **Tests and fixes** (four test-still runs):
  - The camera was too close and the people hid the box and stove. They were rearranged round it and the camera moved back and up.
  - The fourth person was hidden; they were spread out.
  - The box didn't read as on; its inside was made brighter.
  - The stove was too dark; light from the box now catches its near side.
  - A floor light's square showed on the floor; that light was dropped, the RGB lights' reflections turned off and the floor roughened.
- **Render:** `renders/S39/20261127-132503`, 205 frames (`runs_aux/render-S39/20261127-132457`). Wall 110.95 s; GPU (new) 12.571 Wh, peak 450.75 W; encoded (7.4 MB), in `config/renders.json`.
- **The brief** (Doc rev 127 → 134, edited directly; mirror patched):
  - S17: rendered, the old box's set and its power-on screen from kepler's readings, "a depiction made for the render, not a capture"; C → R.
  - S30: rendered, the taped window and the curtain pulled shut as the flashlight sweeps; C → R.
  - S39: rendered, as above; C → R.
  - Bookends: the video closes on "a household warming their hands at the new box beside a cold coal stove (S39)".
  - Two camera shots remain: S09 (the old box dusted, a panel taped) and S32 (the real UPS display climbing to overload, its beep).
- Timeline rebuilt; `video/out/animatic_v33_540p.mp4` (180.10 s, 15.3 MB, 67 s on the CPU).

## 135. 2026-11-27 — S39's family checked: a man of 1.69 m for the one of 2.17 m; hands re-posed so none meet; re-rendered; animatic v34

- User: "check the family, particularly for intersecting hands and height differences".
- **What was wrong** (measured on v33's scene, `renders/S39/20261127-132503`, frame 100):
  - **Height:** person 6 stood 2.17 m tall (MakeHuman height 0.80), against 1.70, 1.63 and 1.51 m for the others.
  - **Hands:** all four used the same fixed arm pose, whatever their size or place. The tall man's hands were 30 cm higher than everyone else's. Fingertips from different people came within 19 cm of each other (1 and 4; 1 and 7), close enough to cross on screen.
- **Changes:**
  - **People:** person 44 (a man in a suit; 1.68 m in the render, head bowed) replaces 6. The household is now 1.50, 1.62, 1.68 and 1.69 m (mesh tops, heads bowed). The shorter two stand in front; 4 moves to the back right, where the camera sees past the front pair (in v33, 7 was mostly hidden behind 4).
  - **Hands:** new `ryr_people.warm_to()` places each palm over its own target:
    - Targets are 20 cm apart, over that person's own side of the box, at their shoulder height less 29 cm (at least 0.98 m; the case top is 0.82 m).
    - Palms face down, turned about 35° inward, fingers splayed a little.
    - Each arm is solved as two bones with the elbow bent down and out. The palm is turned by the forearm.
    - The library's wide-set thumbs lie along the hand (their tips had met between a person's hands in the second test).
  - **Spacing:** the four stand 56–70° apart round the box (`scenes/blender/shots/s39.py`).
- **New `scenes/blender/tools/hands_check.py`:** reads a saved scene (saves nothing) and reports everyone's height, how close each hand comes to their own other hand, to anyone else and to the case, on the posed mesh as rendered (the body's masks applied).
  - First run on the v33 scene: 3.4 cm between 1's and 44's hands in an early test; thumbs 0.1 cm apart in the second.
  - Final, on frames 0, 50, 100, 150 and 204: own hands ≥ 7.2 cm apart; every hand ≥ 6.9 cm from anyone else; no hand in the case; the lowest hand at 0.938 m. Report in the run folder (`hands_check.txt`).
- **Tests:** five test-still runs (`renders/S39/20261127-1332…`–`1339…-stills`, `runs_aux/render-S39/20261127-133159`–`133936`). The first used the old group: the edit to `s39.py` hadn't applied.
- **Render:** `renders/S39/20261127-134019`, 205 frames (`runs_aux/render-S39/20261127-134012`). Wall 109.78 s; GPU (new) 12.316 Wh, peak 444.49 W; UPS 17.053 Wh, peak 612 W, 110 samples, none failed. Encoded (7.7 MB); `config/renders.json` points to it, and `20261127-132503` (v33's) is listed as superseded.
- The brief's S39 row still describes the shot; unchanged.
- Timeline rebuilt; `video/out/animatic_v34_540p.mp4` (180.10 s, 15.3 MB, 67 s on the CPU).

## 136. 2026-11-27 — Sources pulled: S08, S26, S27, the new box's build price, the GTX 970's split, the settlement and the generators' licences; source names on screen; animatic v35

- User: "once done, pull sources for everything you can and let me know what you can't. Ideally the only thing left for me once you're done would be the two remaining (that's it, right?) real shots". Mid-task: "You can put the names of the sources mid-video".
- **How:** two research subagents searched and fetched public pages; no personal data went into any query. The figures that go on screen were checked against the downloaded pages before use. One subagent asked the Wayback Machine to archive five public pages; one archive (Tom's Hardware's RAM tracker, 20261127185156) is cited.
- **Also read:** the user's S12 recording (`footage/s12_2026-11-27/…11.46.06.mov`; frames at 13.80, 14.35, 14.95 and 15.50 s), as the source tabs it shows:
  - **PCPartPicker:** the new box's list, "Total: $9894.12". The list is unsaved: `pcpartpicker.com/list/`, no permalink.
  - **Newegg:** RTX 5090 from $6,499.99 (was $6,599.99), "More options from $6,499.99 - $7,999.00".
  - **Micro Center Westbury:** only RTX PRO 6000s in stock, no 5090.
  - **camelcamelcamel:** a Crucial 64GB DDR5-5600 laptop kit; Amazon low $130.99, latest $629.99; third-party new $1,147.00 (Nov 25); Walmart $1,199.99 (Nov 27).
- **On screen now (all in `docs/sources.md` with links and verbatim quotes):**
  - **S08:** 57%, "of the DRAM shipped in 2026 goes to data centers". Counterpoint Research's Memory Tracker, June 29, 2026: server DRAM 48% plus HBM 9% of 2026 shipments (65% by revenue). Tag: "Source: Counterpoint Research, Memory Tracker, June 29, 2026".
  - **S26:** $439 against a lowest-ever $72, 6.1×, Tom's Hardware's RAM price tracker ("DDR5-6000 32GB | $439 | $72"), last updated Nov 27, 2026, with an archived copy. The values are unchanged; the date is now Nov 27 (was the unarchived Nov 23 reading).
  - **S27:** 2030, from The Korea Times, Mar 17, 2026, quoting SK Group's chairman: "We expect the industry-wide supply shortfall to persist at over 20 percent through 2030." Tag: "Source: SK Group's chairman, via The Korea Times, Mar. 17, 2026".
  - **S40, the new box:** $9,894 (PCPartPicker's $9,894.12 in the user's recording), on the card with "SOURCE: PCPARTPICKER, NOV. 27, 2026". The cards are 30 px taller to fit it.
- **Sourced in the file only:**
  - **GTX 970's 3.5 + 0.5 GB:** NVIDIA's statement via PC Perspective, Jan 24, 2015.
  - **Settlement:** the court motion (Doc 130, $30 per unit), Top Class Actions (final approval Dec 7, 2016) and Game Informer.
  - **The Register:** the full sentence.
  - **Licences:**
    - MelBand RoFormer: MIT (its model card).
    - ACE-Step 1.5: MIT; its card allows commercial use of outputs.
    - Qwen3-TTS: Apache 2.0.
    - FLUX.2 [dev]: FLUX Non-Commercial License v2.1. Outputs are allowed, with AI disclosure where the law requires; commercial production use is barred.
    - LTX-2.3: LTX-2 Community License. Outputs must be disclaimed as machine generated, which the GENERATED LOCALLY stamps and the end card's disclosure do.
    - Slakh2100: CC BY 4.0, with its citation.
- **Not sourced (left for the user):**
  - **S31's Nov 25 prices** ($6,200–6,550; $1,154.99; about $771): no link found.
    - The RTX 5090's best US price on Nov 25 was $6,599 (Tom's Hardware's GPU tracker, Wayback copy 20261125234329).
    - On Nov 27: 4TB 9100 Pro $975 (Tom's SSD tracker); 64GB DDR5-6000 CL30 $1,049.99 (pgrid.app); RTX 5090 $6,499.
    - Not changed on screen.
  - **The new box's PCPartPicker permalink**, and its Nov 27 date against the tag's "Prices as of Nov 25".
  - **The old box's build price.**
  - **S18's "DDR4 at a tracker high on Nov 16":** not supported. TrendForce shows DDR4 spot down 1.43% that week, though about 55.5% above January (XenoSpectrum). S18 shows no number; only the brief's Open line says it.
  - **Demucs htdemucs_6s weights' licence:** unconfirmed. Its stems only drive S01's animation; none of their audio is in the film.
  - **Still awaiting the user's approval:** the Altman quote's and the settlement's sources.
- **Code:**
  - `config/claims.json`: S08 value, label, cite and source; S27 cite and source.
  - `config/prices.json`: S26 as_of, cite and source; S40 new box total, as_of, cite and source.
  - `Scenes2.jsx`: S08 gets its Cite; S26's names its tracker; S27 shows the cite; S40's cards show their source.
  - `facts.json` rebuilt. The end card's list now marks S08, S26, S27, the GTX 970 and the settlement as sourced; S31 and S40 still read "link to come".
- `video/out/animatic_v35_540p.mp4` (180.10 s, 15.6 MB, 68 s on the CPU).

## 137. 2026-11-27 — The old box's parts read from kepler, for S40's price card

- User: "passwordless sudo on kepler enabled, pull the hardware details for me so I can get the pricing".
- **How:** read-only commands over SSH: `sudo dmidecode` (BIOS, board, chassis, CPU, memory), `sudo lshw -short`, `lspci -nn` and `-vnn`, `sudo hdparm -I`, `lsblk`, `lsusb`, `nvidia-smi`, the HDMI display's EDID and `/proc/asound`. Nothing installed or changed on kepler; no GPU work. Serial numbers, UUIDs and MAC addresses were removed before saving: `runs_aux/kepler-hardware/20261127-154114/hardware.txt`.
- **Parts** (table in `docs/setup.md`, "Old box parts"):
  - **CPU:** Intel Core i7-5820K, 6C/12T, LGA2011-3.
  - **Motherboard:** ASRock X99 OC Formula, BIOS P3.10 (06/17/2016). Onboard Intel I218-V and Qualcomm Atheros QCA8171 Ethernet, Realtek ALC1150 audio.
  - **Memory:** 4 × 8 GB DDR4-2400, part BLS8G4D240FSA.16FBD (Crucial Ballistix Sport), dual-rank, in DIMM A1/B1/C1/D1; four slots empty.
  - **Graphics:** GTX 970 4 GB, EVGA (subsystem 3842:2974; EVGA's 04G-P4-2974-KR is the GTX 970 SC GAMING ACX 2.0, by Newegg's listing), power limit 170 W.
  - **Storage:** one 256 GB M.2 SATA SSD reporting "SPCC M.2 SSD" (Silicon Power), firmware H190505.
  - **Wi-Fi/Bluetooth:** MediaTek MT7922 on an AzureWave module, in a PCIe slot.
  - **Display:** a Samsung over HDMI (model year 2025), probably a TV.
  - **Not readable from software:** case, power supply, CPU cooler, case fans.
- **Fixed:** `docs/setup.md` had the old box at "30 GB DDR3"; it's 32 GB DDR4-2400 (30 GB usable). The brief and the song already say DDR4 (since Nov 25, production log 51).
- `config/prices.json` `builds.old`: still no total; its note points at the parts list. `facts.json` rebuilt.

## 138. 2026-11-27 — The tag says "November twenty twenty-six": 4 voice-over takes; S40's typed line follows the mix

- User: "Make me a version of the tag that says \"November 2026\" so it doesn't keep having to be re-generated as we approach release date".
- `config/song.toml` `[placeholders]` DATE: "November twenty-fifth" → "November twenty twenty-six" (the old value and its source kept in a comment). It covers every price reading on screen (Nov 25 for S31, Nov 27 for S26 and S40), so it also settles the Nov 25 / Nov 27 conflict from entry 136.
- `scripts/gen.py run new vo_tag --user-approved "<the user's words above>"` → `runs/new/vo_tag/20261127-155733`. (The dry run can't resolve the cloned voice: it reads `runs_dry/takes.json`, which has no vo_intro choice.)
  - Same text as the chosen tag (`tag_noact3`, entry 98) except the date: "This message was generated locally on one well-fed machine drawing eight hundred twenty-eight watts. Results not typical. Prices as of November twenty twenty-six. Supplies limited. Supplies have been limited since the fall of twenty twenty-five. Please do not hoard. Unless you already have."
  - Clone mode, in the voice of the chosen intro take (`new/vo_intro/20261125-200108/take-2_seed-1804750603.wav`), as before.
  - Seeds 449329782, 121669358, 1764895477, 250593247. Wall 47.08 s, generate 39.74 s.
  - Over generate: GPU (new) 1.476 Wh, peak 152.23 W / 6,423 MiB; UPS 3.535 Wh, peak 351 W (39 samples, 0 failed); GTX 970 idle (14.89 W).
- `scripts/intelligibility.py` (CPU): WER 0.21 on takes 2–4, 0.23 on take 1. Digits only ("828", "2026", "2025"); every word heard. Take 1: Whisper heard "have been been limited".
- Measured (RMS over 10 ms frames, −40 dBFS):

  | Take | Speech | Pause before "Unless" | Last 50 ms |
  | --- | --- | --- | --- |
  | 1 | 15.74 s | 100 ms | −20.8 dB (ends mid-sound) |
  | 2 | 16.06 s | 190 ms | −32.6 dB |
  | 3 | 16.64 s | 10 ms | −83.1 dB |
  | 4 | 18.13 s | 280 ms | −93.5 dB |
  | chosen Nov 26 take 3 | 16.69 s | 180 ms | −95.7 dB |

  The old tag's speech onset to the bed's end is 18.23 s (entry 98). The user's notes on earlier takes were "cut off at the end" and "needs gap between \"do not hoard\" and \"unless...\"".
- Unheard by Claude; no take chosen. On the review page (section vo_tag, http://192.168.122.107:8770/).
- **S40's typed line:** new `facts.tag_date` (`build_facts.py`, from DATE: spoken "November twenty twenty-six", shown "NOVEMBER 2026"). `Scenes2.jsx` types "PRICES AS OF NOVEMBER 2026" only when the mix's tag caption says those words; until the user remixes with a new take, it stays "PRICES AS OF NOV 25", matching the audio. Checked with a still at frame 3800, the captions patched in a copy and then restored: the line fits.
- Not changed: the mix, `timeline.json`, the animatic, the brief (its Open lines still say "\[DATE\]" is November 25).

## 139. 2026-11-27 — Tag take 2 delivered; S31 at today's prices; the Altman source approved; Demucs's licence; the series title, Derivative Work

- **Tag:** the user chose take 2 of `runs/new/vo_tag/20261127-155733` on the review page (`takes.json`; notes on the others: take 1 "cut off at the end", take 3 "too British", take 4 "mostly good but cut off at the end"). User: "Chose a take, send it to me so I can put it in my mix".
  - `deliverables/vo_tag_2026-11-27/`: `vo_tag_take-2_48k.wav` (48 kHz 24-bit mono, 16.56 s, soxr as before; peak −3.92 dBFS; speech 0.48–16.54 s; sha256 `ae92a645…`), `originals/take-2_seed-121669358.wav` (sha256 `317ea4ff…`) and `README.md`. Sent.
  - To start its speech where the old tag's did, the file goes 0.13 s earlier than the old one (speech onsets 0.48 s against 0.35 s).
- User on the rest of entry 136's list:
  - "Use today's prices": **S31** now shows Nov 27 prices, each with a link (`config/prices.json` `today`, `as_of` 2026-11-27; the old figures kept under `was`):
    - RTX 5090 $6,499.99, Newegg (in the user's S12 recording; Tom's Hardware's tracker $6,499); 2.8×.
    - 64GB DDR5-6000 CL30 $1,049.99, pgrid.app; 4.7×.
    - 4TB 9100 Pro $975, Tom's Hardware's SSD tracker; 2.5×.
    - The card's footnote names them and moved up under the table (the burned caption covered it). The end card now lists S31 as sourced; S40 is the only "link to come".
  - "I'll get you the new box's PCPartPicker along with the old box's": waiting.
  - "Altman source is the linked YouTube video. It's the primary source.": `claims.json` `altman_dram` and `docs/sources.md` give https://youtu.be/iMsUcCYNKqY?t=1762 as the primary source, approved.
  - "I'll validate your settlement sources when I validate the rest of the sources (but $30 is correct)": recorded in both.
  - "The Demucs output is used as the input for the harmonies. Per the GitHub repo, the weights are CC NC-BY but do not specify an output license. CC NC-BY is sufficient for this project.": `docs/sources.md` corrected (entry 136 said none of the six stems' audio was in the film), quoting the maintainer's README (adefossez/demucs at `829d218`): "The 6 source variant of htdemucs was trained only on Meta internal dataset, which likely means CC-NC-BY license is applicable".
  - "Series title is Derivative Work": the end card's last frame reads DERIVATIVE WORK.
- `docs/sources.md`: the tag's date entry is now November 2026 (entry 138); S40's Nov 25 / Nov 27 conflict note removed.
- Checked with stills (frames 2950, 4262, 4310). No animatic: the next one waits for the user's mix with the new tag. Until then S40's typed line would read "PRICES AS OF NOV 27" against the old take's "November twenty-fifth"; with the new take it reads "PRICES AS OF NOVEMBER 2026" (entry 138).
- Not changed: the brief.

## 140. 2026-11-27 — The user's mix with the November 2026 tag; both boxes' PCPartPicker lists on S40; the brief updated (rev 148); animatic v36

- User: "Yes, update the brief. Master and stems updated in ~/Downloads for you to import. I've attached the PCPartPicker output for both boxes -- note that while the new box is exact, the old box is a representation only that replaces unavailable or unpriced parts with viable equivalents (noting that there is no available replacement for the mobo...)"
- **The mix:** copied unchanged (sha256 checked) into `audio/mix/mix_2026-11-27c/`; `.DS_Store` not copied, and the Nov 27b mix stays.
  - `ration-your-ram.wav` `85633bc3…`: 48 kHz 32-bit float stereo, 165.691 s of file. RMS −16.6 dBFS, peak −1.05 dBFS.
  - Stems, 16-bit: `Instrumental.aif` `dddfaf89…`, `Sung.aif` `00092a98…`, `Spoken.aif` `98b00664…`, `Sung harmonies.aif` `faa8af50…`, `Ooohs.aif` `20b92c36…`. All five changed.
- **Measured against the Nov 27b stems** (CPU, numpy; lag by cross-correlation, then gain-matched):
  - Instrumental and Sung: the same audio at 0 ms lag, 2.86 dB quieter (residual −73 to −79 dB).
  - Spoken: the intro (2.5–6.7 s) is at 0 ms lag, 1.2–1.3 dB quieter, processed differently (residual −8 dB). The tag is take 2 (entry 139): the file starts at 146.28 s, speech 146.765–164.165 s (the old take's was 146.725–164.170 s), so its speech starts 40 ms later than before.
  - Sung harmonies and Ooohs: remixed over the same spans (gain −1.2 to −7.9 dB, residual −1.4 to −25 dB; one Ooohs window, 59–63 s, lines up best at −44 ms).
- **Transcription:** `scripts/transcribe_master.py` → `timing/mix_2026-11-27c/` (CPU, 1 min 20 s).
  - The tag: 16/16, 20/23 and 8/8 words. Whisper heard "twenty twenty six" as "2026". The intro: 8/10 ("homebuilders").
  - On the Sung stem, which only got quieter, Whisper's line starts moved by up to 0.94 s (the first chorus line, 29.06 → 30.00 s, now heard as "RAM", not "am"). That is Whisper's drift from the level change, not the singer.
- **Timing map:** `scripts/build_timeline.py` gained `--spoken-transcript`: the Spoken stem's words and lines come from that transcript, the Sung stem's from `--transcript`. Without it the output is byte-identical to v35's `timeline.json` (checked).
  - Run: `--mix audio/mix/mix_2026-11-27c/ration-your-ram.wav --transcript timing/mix_2026-11-26 --spoken-transcript timing/mix_2026-11-27c --opening panel`; hard link `video/public/audio/mix_2026-11-27c.wav`.
  - Still 4,322 frames. Two cuts move one frame:
    - S03 → S06 is a frame earlier (4.24 → 4.21 s; Whisper's "Your" in the reprocessed intro).
    - S39 → S40 is a frame later (146.40 → 146.45 s; the new tag starts later). S39 now runs 206 frames against its 205-frame render; Remotion holds the render's last frame (still at frame 3514).
  - S01's music map (entry 118) is not rerun: the Instrumental is the same audio, only quieter.
- **S40, both boxes' build prices** (`config/prices.json` `builds`; `docs/sources.md`). The user's PDFs (Firefox, Nov 27, 17:19–17:20 EST) are in `footage/pcpartpicker_2026-11-27/`; the PDFs are git-ignored and in the manifest, and their text (`pdftotext -layout`) is tracked beside them. Not logged in; no personal data in them.
  - **New box: $9,894.12**, https://pcpartpicker.com/list/LXtZqd, the same total as in the S12 recording. Its link is now in the sources file.
  - **Old box: $1,001.69**, https://pcpartpicker.com/list/tBVkbp (base $1,011.69 less a $10.00 mail-in rebate on the case; PCPartPicker's "Total"). The motherboard (ASRock X99 OC Formula) has "No Prices Available" and isn't in it.
    - Against kepler's read (entry 137): the CPU, motherboard and graphics card are kepler's models. The memory (G.Skill Aegis 4 × 8 GB DDR4-3200 CL16 for Crucial Ballistix Sport DDR4-2400) and the SSD (Samsung 980 500 GB for a 256 GB Silicon Power) stand in. The cooler, case and power supply are the list's picks.
    - Its card says so under the price: "EQUIVALENTS FOR PARTS NOT SOLD TODAY; NO PRICE FOR THE MOTHERBOARD." (`screen_note`).
    - Both cards are 70 px taller to fit the note, and the typed lines are 70 px lower.
  - Every end-card claim now reads "in the sources file". The line "…the sources file (links to come)" keeps its "(links to come)" only while a claim is pending (`Scenes3.jsx`).
  - **Raised with the user, not changed:**
    - The new box's list has an Asus ROG Astral OC RTX 5090 ($5,799.99, Asus). The receipt's card, and this machine's (PCI subsystem vendor MSI, 1462), is the MSI RTX 5090 Ventus 3X OC. The list's other parts match the receipt.
    - That Astral price is below S31's "lowest" RTX 5090 today ($6,499.99, Newegg; Tom's Hardware $6,499).
- `config/song.toml`: DATE's source note now says the price readings are all Nov 27; the value is unchanged. `git pull` on kepler.
- **The brief** (Claude Doc, rev 134 → 148; `docs/brief.md` synced; the user: "Yes, update the brief"):
  - Content guardrails and acceptance criteria: sources may be named on the shots that cite them.
  - Inputs: the five stems; harmonies and oohs added Nov 27, with Demucs's output as the harmonies' input; the tag re-voiced.
  - Open lines:
    - "Six times its low" is Tom's Hardware's tracker, rechecked Nov 27.
    - "Twenty-thirty" is SK Group's chairman via The Korea Times.
    - DDR4's spot price is still about 55% above January's (TrendForce via XenoSpectrum); the unsupported "tracker high on Nov 16" is gone.
    - "[DATE]" is "November twenty twenty-six".
  - Shot rows:
    - S08 gives the 57% and its source.
    - S26 gives $72 against $439 (6.1×) and its tracker.
    - S27 names its source.
    - S31 has the Nov 27 prices.
    - S40 has the PCPartPicker totals and the old box's caveat.
  - End card item 6: "The series title: Derivative Work."
- **Animatic:** `video/out/animatic_v36_540p.mp4` (180.10 s, 15.8 MB, 68 s on the CPU; the GPU was not used).
  - Checked with stills: S40 reads "PRICES AS OF NOVEMBER 2026", and the old box's note sits clear of its price (frames 3800 and 3950). The end card's sources are all sourced (frame 4262).

## 141. 2026-11-27 — S12: a censor bar over the YouTube suggestion; animatic v37

- User (mid-task): "oh there is *one* censor bar needed on the screen recording: the unrelated creators' videos in the YouTube suggestions".
- One suggested video shows: another creator's music video (thumbnail, title, channel, views), under the All / From the series / Related chips at the YouTube page's lower right. It appears when the last tab before it closes (15.70 s of the recording, shot frame 106; found by frame difference) and stays to S12's end, before and after the pan.
- `config/captures.json` `S12.redact`: box `[2800, 1688, 680, 158]` (recording pixels, to the Firefox window's bottom edge), 15.70 s to the recording's end. The bar's times map onto shot frames as before the jump (frame 125), so it holds through the jump to S12's last frame (timeline: frames 106–229). The chips stay. `not_redacted` now names this bar and keeps the three things the user cleared.
- Checked with stills: frame 918 (the camelcamelcamel tab, no bar), 919 and 982 (barred, before and after the pan).
- `video/out/animatic_v37_540p.mp4` (180.10 s, 15.8 MB, 68 s on the CPU; the GPU was not used). Its audio is the Nov 27c mix at 0 ms lag; residual −38 to −40 dB at 60, 150 and 158 s, against −0.7 dB for the Nov 27b mix in the tag.

## 142. 2026-11-27 — S40: the new box's card notes its Asus card, the old box without the rebate; S31's 5090 at PCPartPicker's $5,799.99; animatic v38

- User, on entry 140's three questions: "Put the note on the new box and update S31. Remove the rebate from the old box."
- **S40, the new box:** `config/prices.json` `builds.new.screen_note`, under its price: "PRICED WITH AN ASUS RTX 5090 IN PLACE OF THE BOX'S MSI." The total stays $9,894.12.
- **S40, the old box:** $1,011.69, PCPartPicker's "Base Total" (was $1,001.69, its "Total" after a $10.00 mail-in rebate on the case). On screen: $1,012. The rebate is kept in `builds.old.rebate_not_counted`, and the case's price in the parts list is now $59.99.
- **S31, the RTX 5090:** $5,799.99 now, cite "PCPartPicker". That's the Asus ROG Astral OC at Asus, in stock, in the new box's list (Nov 27, 17:20 EST). It was $6,499.99 from Newegg (entry 139), kept under `was`.
  - The "×" is 2.5× (was 2.8×); the RAM and SSD lines are unchanged (4.7×, 2.5×).
  - The footnote now reads "RTX 5090, PCPartPicker".
  - `docs/sources.md` is updated to match. Newegg's $6,499.99 and Tom's Hardware's $6,499 stay there as the other readings that day.
- **The brief** (rev 148 → 150; `docs/brief.md` synced): the S31 row's 5090 price; the S40 row's two caveats and $1,012.
- Checked with stills: S31 (frame 2950: $5,799.99, 2.5×, the footnote under the table) and S40 (frame 3950: both notes clear of their prices).
- `video/out/animatic_v38_540p.mp4` (180.10 s, 15.8 MB, 67 s on the CPU; the GPU was not used).

## 143. 2026-11-27 — 16:9 to the frame's edges, every render again at 1920 × 1080; the end card rebuilt (no logs, a power slide with a full total, an honest disclosure, plain sources, credits with the repository); animatic v39 at full resolution

- User: "Inspect the sibling projects for the credits structure. In particular, let's drop the logs from the video. Update the "song and newsreel..." slide to be honest, particularly about the renders. The S* on the sources slide is not going to make sense in the final video. We'll need a proper credits slide. Add a link to the repository there -- it will be public upon publish. Let me know how long the credits run if played at a readable pace … From here on out, let's work in full resolution. Let's drop the letterboxing so that taller screens (iPads, foldables) don't add additional letterboxing on the 16x9 video. Check to see which gates are passed". Mid-task: "also make sure to keep the power slide up to date, with a full total at the bottom. Frame the energy total as something like "[x] kWh of wind energy = [y] BTU not heated via natural gas"".
- **The siblings' credits** (read only; a survey subagent over Effective Immediately, Share the Shares, Sugar Push, All Systems Operational, Ever Present, Sandbox Rhapsody and Buy It on Margin):
  - The shared pattern is a title, then one line per contributor, "Human interventions: N, each logged" and "Full production log: github.com/Derivative-Work/<repo>", with licences (CC BY-NC-SA 4.0 for video and assets, MIT for code) where given.
  - The pace rule comes from All Systems Operational (decisions 44 and 53), carried to Sugar Push. A card holds for 160 words a minute, plus 2 s, and never under 4 s. A scanned list holds for 260 words a minute.
  - Music under the credits was the human's cover in five of the seven.
- **The end card** (`config/credits.json`, new; `scripts/build_facts.py` fills and times it; `Scenes3.jsx` `EndCard` rewritten). Five cards, each as long as it takes to read. `build_timeline.py` now makes END that long, so the video runs 5:28.
  1. **What it took**, 37.3 s. Every logged run (`runs/`, `runs_bringup/`, `runs_aux/`) is grouped by what it was for: runs, wall-clock time and energy. The energy is the new box at the wall (its UPS) plus the old box's GPU (nvidia-smi; it has no meter). There's a full total at the bottom: 195 runs, 10:41, 5.80 kWh. Then "5.8 kWh of wind energy = 19,800 BTU not heated via natural gas" (EIA: 1 kWh = 3,412 Btu). The largest row is the cut Act 3's restoration model, 4.74 kWh of it. The UPS missed some readings over that training (347 samples), so its figure is a floor.
  2. **What's generated, rendered, drawn and real**, 53.8 s.
     - It replaces "Song and newsreel generated locally; everything else is real", which wasn't true of the renders.
     - Generated: the song, the announcer, the three moving shots and their stills, and the period monitors around the real terminals. The monitors are generated stills and carry no stamp.
     - Rendered in Blender with no AI image model, a few showing real readings.
     - Drawn in code (Remotion).
     - Real: the screen recording, the receipt, the terminals and logs, the review page, the live shots and the UPS's alarm.
     - Chosen by hand: 3 of 111 takes. The review-page still stays.
  3. **Sources**, 39.2 s. Thirteen lines in plain words, no shot IDs, ending on the link to `docs/sources.md`. Each line names the `sources.md` items it rests on, and `build_facts.py` stops if one is missing. None is "link to come".
  4. **Credits**, 29.0 s. Words, music, mix, announcer, ACE-Step, stems, stills and moving shots, rendered scenes (with the series' probes and Ever Present's figure library), edit, type, real footage, "Human interventions: 138, each logged", "Full production log: github.com/Derivative-Work/ration-your-ram", and the series' licences.
  5. **DERIVATIVE WORK**, 4 s.
  - Total 163.3 s. The logs' entry titles are gone from the video.
- `docs/sources.md`:
  - New **END, the power slide**: what's counted, the EIA factor (https://www.eia.gov/energyexplained/units-and-calculators/british-thermal-units.php, "Electricity: 1 kilowatthour=3,412 Btu"), and "wind energy" as the creator's own framing.
  - **END, the totals and counts** is updated.
- **16:9, no pillarbox:**
  - **Remotion** (`theme.js` `W`, `Stage`): the picture fills 1920 × 1080 inside the thin rounded gate.
    - The grain, dust, whip pan and countdown span the full width.
    - Each card's 4:3 layout sits on a centred 1440-wide Stage, while its background, halftone, rules and corner citations run to the frame's edges.
    - S08 and S13 are recentred on the frame, with their ground and beams the full width.
    - The animatic's scrubber is a 12 px strip at the bottom.
  - **S12** (`config/captures.json`):
    - Before the pan, the crop is `[600, 60, 3691]`: the same 0.52× and height, so the window still clears the caption, with the mask's black at the sides.
    - After it, the crop is `[1388, 1112, 2115]`, the window's full width.
  - **The three generated clips** (S06, S07, S25, 1024 × 768) fill the frame cropped top and bottom, until the user says whether to regenerate them at 16:9.
  - **Blender** (`ryr_kit.py`): 1920 × 1080, with the sensor fitted to the height (27 mm, the 4:3 frame's), so each shot keeps its vertical framing and lens and gains width.
    - Test stills of all eleven (first, middle and last frames, 16 samples): `runs_aux/render-16x9-stills/`. Wall 115 s; GPU (new) 1.14 Wh, peak 193 W; UPS 6.7 Wh. Nothing at the new edges needed changing.
    - Then the full renders: `runs_aux/render-16x9/`, 64 samples. Wall 713.8 s; GPU (new) 64.65 Wh, peak 500 W; UPS 97.8 Wh, peak 639 W (1 sample missed); GTX 970 idle 2.9 Wh.
    - Encoded and swapped into `config/renders.json`; the 4:3 runs are listed under superseded. S01 is 101 frames and S39 206, following the timeline (entry 140).
- **Animatic:** `video/out/animatic_v39_1080p.mp4`, full resolution (1920 × 1080, CRF 23), 328.4 s, 140.8 MB, 5 min 39 s on the CPU.
  - Its audio is the Nov 27c mix (residual −38 to −40 dB), with silence over the end card.
  - Checked with stills: every Remotion shot and the five end cards (full size), plus frames of the renders from the video.
- **Gates** (the brief's milestone table; reported to the user, not changed in the brief):
  - **Passed:** M0, M1c and M2; M1a closed, M1b skipped.
  - **M3 open:** the live shots S09 and S32 and the UPS's alarm are still to come, and the caption differences Whisper heard were never checked by ear ("RAM"/"am", "fabs"/"faps", "stocked"/"stopped", "its low"/"its load"; no `log/ai_changes.md`).
  - **M4 met** as far as Claude can check: every G scene is built and reads its numbers from facts.
  - **M5:** the user's review of the full cut.
  - **M6:** the source review, The Register's date for "[SINCE]", and licence files in this repo (it has none yet).
  - **M7:** not started (the master, the 9:16 cut, the captions file).
- Not changed: the brief (its visual system still says 4:3, and its end card still lists the logs).

## 144. 2026-11-27 — 4:3, not 16:9: the video is the 1440 × 1080 picture with no pillarbox; the 4:3 renders back; the credits' mix line; animatic v40

- User: "I think you misunderstood: I want a 4:3 1080p video". Entry 143 had read "drop the letterboxing" as widening the picture to 16:9. What was meant: the video itself is 4:3, 1440 × 1080, so it has no pillarbox, and a 4:3 screen shows it with no bars at all.
- **The frame:** `build_timeline.py` writes `width` 1440 (was 1920), and the composition follows it.
  - `theme.js` `W` is 1440, so the Stage is the whole frame (`SX` 0) and every card is back where it was.
  - S08's title and caption box, and S13's building and beams, are back at their 4:3 positions (S13's now offset by `SX`).
  - The grain, whip pan and countdown follow `W`. The picture fills the frame inside the thin rounded gate, with no offset.
- **S12:** the 4:3 crop keys again (`[1062, 60, 2768]`, then `[1400, 1112, 1634]`). The censor bar is unchanged.
- **Blender:** `ryr_kit.py` is exactly as before entry 143 (1440 × 1080, the camera's default sensor fit).
  - `config/renders.json` points at the 4:3 runs again, and the eleven 1920 × 1080 runs (`runs_aux/render-16x9/`) are listed under superseded. Their files are kept, and their energy stays on the power slide, since it was used.
  - The 4:3 files are hard-linked again in `video/public/renders/`. S01's render has 102 frames for a 101-frame shot; S39's has 205 for 206, and its last frame holds (entry 140).
- **The three generated clips** fill the frame uncropped, as before.
- **The end card**, laid out again for 1440. The power table's columns narrowed and its type went down to 24 px; the disclosure's title is set at 48 px on one line, with a smaller review-page still; the sources at 22 px; the credits' grid is 440 px plus the rest at 22 px.
- **Credits:** "Mix, harmonies and oohs: the creator, using Apple Logic Pro and Tuna Fish, a harmonizer vibe-coded with Claude" (user: ""mix harmonies and oohs" are "the creator, using Apple Logic Pro and Tuna Fish, a harmonizer vibe-coded with Claude""). "Music" now reads "YuE2 (M-A-P) on the RTX 5090: score 1, version A, take 4", which fits on one line. The interventions count is 139.
- **Timings:** power 37.3 s, disclosure 53.8 s, sources 39.2 s, credits 31.8 s, title 4 s. That's 166.1 s in all, and the video runs 5:31. The power total is unchanged at 5.8 kWh = 19,800 BTU.
- Checked with stills: the four text cards at full size, plus S08, S13, S12 before and after the pan, S40 and S39 at half size.
- `video/out/animatic_v40_1440x1080.mp4` (1440 × 1080, CRF 23): 331.2 s, 115.9 MB, 4 min 24 s on the CPU. Its audio is the Nov 27c mix (residual −38 to −40 dB).
- Not changed: the brief. Its M7 row still says "Final 16:9 master", and its end card still lists the logs.

## 145. 2026-11-27 — A piano cover for the end card: YuE2's instrumental recipe on score 1, version A; 4 takes on the review page

- User: "hm let's see what YuE2 can make of a piano cover" (for the end card, which runs 166 s at a readable pace, entry 144; earlier: "I'll arrange and record a period-appropriate piano cover to run underneath").
- **Method:** YuE2's own instrumental recipe. It's the yue2-music skill's instrumental workflow in the pinned checkout (`~/Code/YuE/skills/yue2-music/instrumental`, at `1116bea`): for an ABC score, it moves the sung melody into the score's instrumental part, gives YuE2 only the section names as lyrics, and asks for "Instrumental, …, no vocals, no singing, no choir, no spoken words."
  - It uses the same model and decoder revisions as the song (YuE2-3B `8f24312`, YuE2-Vae `152733a`), not the recipe's pinned older ones (yue2-infer 0.1.5, YuE2-3B `14fc6c6`), so nothing new was installed or downloaded.
  - Its `validate_request` checks each request.
- **Code:**
  - `scripts/worker_yue2.py` `--stage instrumental`: `convert_score(overlap="vocal", keep_chords=True)` on the approved score, the recipe's style form and section-tag lyrics. It saves `instrumental_score.abc`, `conversion.json` and `prompt.txt` in the run folder. A section may now set its own `style` template.
  - `scripts/gen.py cover <section>`: the section's `cover_of` must be a score approved in `takes.json`. It runs one batch for a new section, on the user's words, logged like every run.
- **`config/song.toml`:**
  - `[captions] piano`, proposed by Claude: "1940s solo stride piano, warm upright piano, bright swing tempo, the melody in the right hand over a stride left hand, cheerful wartime public service tune".
  - Section `credits_piano`: `cover_of` the edit of score 1 (`new/song/20261125-135443-edit/score-1_seed-435847401`, version A, the one take 4 was rendered from); style template without "English".
  - `git pull` on kepler.
- **Conversion** (`conversion.json`): 495 sung notes moved to the instrumental part, the 77 instrumental notes kept with no overlaps (572 in all), and the tempo, meter and chords kept. On paper it's 205.9 s: the whole song as rendered, from the intro to the tag's bed, Verse 4A included (the master cuts it).
  - Style as sent: "Instrumental, 1940s solo stride piano, warm upright piano, bright swing tempo, the melody in the right hand over a stride left hand, cheerful wartime public service tune, 132 BPM, F# major, 4/4 time, no vocals, no singing, no choir, no spoken words." Those are the song's score request's tempo and key words.
  - Lyrics: [Intro] [Verse] [Chorus] [Verse] [Chorus] [Verse] [Chorus] [Interlude]. The ABC is 3,185 tokens; the recipe's budget is 4,096.
  - The worker's dry run checked it (no model loaded). `gen.py cover --dry-run` can't, since it reads `runs_dry/takes.json`, which has no approved score.
- **Run:** `scripts/gen.py cover credits_piano --user-approved "hm let's see what YuE2 can make of a piano cover"` → `runs/new/credits_piano/20261127-184220-render`.
  - Seeds 231264955, 654695755, 1654909385, 7190669. Wall 180.44 s, generate 174.25 s.
  - Over generate: GPU (new) 18.32 Wh, peak 576.93 W; UPS 25.18 Wh, peak 738 W, 3 readings failed; GTX 970 idle.
  - Each take's saved score is the converted score.

  | Take | Length | RMS | Samples at full scale | sha256 |
  | --- | --- | --- | --- | --- |
  | 1 | 204.80 s | −17.2 dBFS | 0 (peak 0.996) | `e40f3e9b…` |
  | 2 | 200.16 s | −17.1 dBFS | 6 | `b17aa6fe…` |
  | 3 | 204.00 s | −18.9 dBFS | 29 | `506416c5…` |
  | 4 | 204.56 s | −16.4 dBFS | 196 | `e1175cd5…` |

  - All four play from the start to the end with no gap over 2 s. None is truncated.
  - The song's take 4 peaks at 0.991 and doesn't reach full scale, so takes 2–4 may clip a little.
- **Not checked:** whether any take has a voice, and whether it plays the score faithfully. The recipe says files and checks can't confirm either, and Claude hasn't heard them. They're for the user's ear, on the review page (section credits_piano); none chosen.
- Not changed: the end card's audio (silent until a take is chosen) and its length (166 s against about 200 s of piano).

## 146. 2026-11-27 — The piano cover again, asked in words for harmony and fills; 4 more takes

- User, on entry 145's takes: "None of these are *bad*, but they're all lacking in some way. Is there a way to get it to add more harmony in the melodic lines, like someone actually riffing would do".
  - Claude: YuE2's score can hold only one note at a time in the melody line and one chord symbol at a time (the recipe's `event-schema.md`: "只能单旋律" — a single melody, no stacked pitches), so harmony can't be written into the right hand. The options offered, cheapest first:
    1. Ask for it in the style text.
    2. Raise `cfg_scale`.
    3. Richer chord symbols, as a version B of the score for the user to approve.
    4. Fills composed into the melody's rests, on the user's explicit request.
  - User: "yes" to trying option 1.
- `config/song.toml` `[captions] piano`: "1940s solo stride piano, warm upright piano, bright swing tempo, an improvising pianist embellishing a cheerful wartime tune: the melody in the right hand in octaves and thirds with block-chord voicings, swing fills and runs between phrases, over a stride left hand". Batch 1's text is kept in a comment. Score, tempo and key words, and settings are unchanged. `git pull` on kepler.
- `scripts/gen.py cover` gained `--again`: another batch for a section that has one, on the user's words.
- `scripts/gen.py cover credits_piano --again --user-approved "yes"` → `runs/new/credits_piano/20261127-184848-render`.
  - Seeds 1307769123, 1059721402, 560341196, 302103517. Wall 178.74 s, generate 173.43 s.
  - Over the worker: GPU (new) 18.6 Wh, peak 580 W; UPS 25.7 Wh, peak 738 W, 4 readings failed (over generate alone: 18.5 and 25.5 Wh).
  - Takes: 203.72, 201.08, 204.96 and 202.32 s. None truncated; each take's score is the converted score.
- **Measured against batch 1** (CPU, librosa 1.0.0; rough proxies, not a listen):

  | Measure | Batch 1 | Batch 2 |
  | --- | --- | --- |
  | Pitch classes sounding at once (chroma of the harmonic part, bins above half the frame's peak) | 1.66–1.70 | 1.54–1.74 |
  | Onsets per second | 3.67–4.58 (mean 4.07) | 3.78–4.85 (mean 4.30) |
  | Samples at full scale | 0, 6, 29, 196 | 24, 0, 0, 58 |

  So no more notes at once and a little more motion, by these measures.
- On the review page (credits_piano); none chosen. If the user hears too little harmony, option 3 (a version B of the score) is the next lever.

## 147. 2026-11-27 — The piano cover's score with fills composed into it (option 4), for the user to approve

- User, on entry 146's takes: "it didn't make any difference at all in the melody at all, try option 4". Option 4: fills composed into the melody's rests. YuE2's recipe allows Claude to compose only on an explicit request, and the brief has the user approve a score before YuE2 renders it.
- **New `scripts/score_fills.py`** (CPU only: no model, no GPU). It never changes the parent; it writes `runs/new/credits_piano/20261127-185938-edit/score-1_seed-435847401/`.
  - It starts from the approved score 1, version A, converted exactly as the cover's renders convert it (YuE2's `convert_score`).
  - It composes runs by rule into the places a pianist riffing on a tune fills:
    - each rest in the line of ¾ beat or more, and the bar before the first note;
    - each held note of 1½ beats or more. The note keeps its onset and pitch for max(1, length − 2) beats, and the rest of its hold becomes the run. A note is shortened only where a run was composed.
  - The rule: a sixteenth-note scale run in the chord's scale (the score's key, C, with the chord's own tones in it: G♯ over E7, A♭ over Fm, B♭ over C7 and Gm, C♯ over A7). It climbs into the next note from below when the line rises to it and falls from above when the line drops, ending on the next note's chromatic neighbour. A two-beat run starts with two eighths on the beat, the chord's tones just before the run (a broken chord). Range E3–G6.
  - A first draft had empty fills where a triad ran out of notes, which would have left holes, plus octave leaps into arpeggios. It was redrafted before anything was written; neither draft is in `runs/`.
- **Result:**
  - 35 fills (28 in rests, 6 under held notes, 1 pickup), 136 notes, about one every 6 s. They begin at 0:00.9, 0:03.2, 0:05.4, 0:11.0, 0:15.7 …, and close together in the interlude, from 3:08 on. The full list with notes is in `fills.json`.
  - 708 notes in the line, up from 572.
  - Held notes shortened (beat, pitch, from → to): 71/4 G4 2 → 1; 318 E5 4 → 2; 322 G♯5 4 → 2; 326 A5 4 → 2; 330 A♯5 2 → 1; 334 F5 4 → 2.
- **Checked** (`compare.json`, with YuE2's parser):
  - Every parent note keeps its onset and pitch, and its duration except the six holds. Nothing was added outside the fills.
  - The chords (183) and bars (175 of 2/4, 205.9 s at ♩ = 102) are identical, and the vocal line has no notes.
  - It passes the recipe's `validate_score`. The ABC is 3,437 tokens by YuE2's own tokenizer at the pinned revision (budget 4,096).
  - The worker's dry run of the instrumental stage on it passes the score through unchanged.
- In the edit folder: `score.abc`, `fills.json`, `compare.json`, `edit.json` (with the user's words), `plan.json`, `score_inspect.json` and `preview.flac` (plain synth, 206.9 s). It's on the review page (credits_piano) as a score to approve; nothing is rendered until it's approved.
- Then: `cover_of` → this score, and `gen.py cover credits_piano --again` on the user's words.

## 148. 2026-11-27 — The piano cover's score reharmonized (option 3) under recomposed fills, for the user to approve

- User, on entry 147's score: "again, it's *fine*, but does YuE2 not accept chords in there?"
  - Claude, from YuE2's own docs: chords only as chord symbols, which it voices itself ("Both parts are monophonic melody lines. The `Ins` part can carry an instrumental theme or solo; it is not a piano chord-voicing staff. Harmony is represented by quoted symbols", `skills/yue2-music/references/abc-editing.md`).
  - The vocabulary: major, m, dim, aug, 7, maj7, m7, dim7, m7b5, sus4, sus2, 6, m6, 7sus4 and m(maj7), with slash basses. A third voice gives no independent part (`docs/generation.md`). Its documented harmony edit keeps every note and changes the symbols (`docs/editing.md`).
  - User: "okay, add option 3 on top".
- **`scripts/score_fills.py --reharm`** (new; `--approach-min-beats`, 2 here). It reharmonizes by rule from the same parent, the approved score 1, version A, converted as before. Then it composes the fills on the new chords (the same rule as entry 147), so each run fits the harmony under it.
  - **Colour:** C and F take the sixth, or the major seventh where the melody leans on it. G and the major chords on D, E, A and B take the dominant seventh. Dm, Em, Am and Gm take the minor seventh, and Fm the sixth.
  - **Approach:** a chord of two beats or more gives its last beat to a chord leading into the next one. That's a passing diminished seventh when the bass climbs a whole step (C, C♯dim7, Dm), else the next chord's dominant seventh, or its ii when the next chord is itself a dominant.
  - **Fit:** counting the melody notes that land on a beat or last half a beat or more, a new chord is kept only if no more of them fall outside it than under the chord it replaces. Outside means not a chord tone, not its ninth or sixth, not a minor chord's eleventh, and not a whole step above a diminished chord's tones.
- **Result:** `runs/new/credits_piano/20261127-190531-edit/score-1_seed-435847401/`.
  - 87 chord spans changed; chords 183 → 218.
  - 35 approach chords: D7 19, A7 6, G7 5, C♯dim7 3, C7 1, Bm7b5 1. Every change is listed in `compare.json` `reharm`.
  - With the approach limited to chords of two bars or more, it would have been 26 (209 chords). The other candidates were refused by the fit check, where a melody note on that beat would have clashed.
  - The same 35 fills (136 notes) and the same six shortened holds.
- **Checked:**
  - The melody is the parent's to the note, apart from the holds and the fills. Every parent chord time still has a chord, the bars are identical, and the vocal line has no notes.
  - It passes `validate_score`, and YuE2's parser accepted every new symbol. It's 3,718 tokens (budget 4,096).
  - The worker's dry run of the instrumental stage passes it through unchanged. Its `preview.flac` plays the chords as a pad and bass, so the new harmony can be heard.
- On the review page (credits_piano) beside entry 147's fills-only score, for approval; nothing rendered.

## 149. 2026-11-27 — The piano cover from the reharmonized score: 4 takes

- The user approved entry 148's score on the review page (`takes.json`: credits_piano, scores approved) and wrote: "viable jazz reharmonization, go ahead and generate".
- `config/song.toml` `credits_piano.cover_of` → `new/credits_piano/20261127-190531-edit/score-1_seed-435847401` (it was score 1, version A itself, for batches 1–2). The style text is batch 2's, unchanged. `git pull` on kepler.
- `scripts/gen.py cover credits_piano --again --user-approved "viable jazz reharmonization, go ahead and generate"` → `runs/new/credits_piano/20261127-190922-render`.
  - Seeds 1119548040, 1272671681, 8982643, 452210134. Wall 197.12 s, generate 190.34 s.
  - Over the worker: GPU (new) 20.2 Wh, peak 576 W; UPS 27.8 Wh, peak 756 W, 3 readings failed.
  - None truncated; each take's score is the approved one.
- **Measured** (CPU, librosa 1.0.0; rough proxies, not a listen):

  | Take | Length | Pitch classes at once | Onsets/s | RMS | Samples at full scale |
  | --- | --- | --- | --- | --- | --- |
  | 1 | 203.1 s | 1.65 | 4.31 | −18.1 dBFS | 45 |
  | 2 | 221.9 s | 2.11 | 4.60 | −24.8 dBFS | 0 |
  | 3 | 212.1 s | 1.85 | 4.05 | −20.3 dBFS | 0 |
  | 4 | 223.0 s | 1.86 | 4.61 | −17.7 dBFS | 0 |

  - Batches 1–2 measured 1.54–1.74 pitch classes at once, so takes 2–4 sound more notes together.
  - Takes 2–4 run 6–17 s past the score's 205.9 s at the same detected tempo (103; take 3 108). The measures don't say where the extra time is.
  - Take 2 is about 7 dB quieter than the rest. No gap over 2 s in any take.
- On the review page (credits_piano); none chosen.

## 150. 2026-11-27 — Take 3 of the piano cover under the end card; Claude Code credited for the reharmonization and fills; animatic v41

- The user chose take 3 of `runs/new/credits_piano/20261127-190922-render` (seed 8982643) on the review page. They rejected take 1 ("not solo piano") and take 2 ("harmony chords overlapping with melody is not period-appropriate"); take 4 is unmarked. User: "Chose a take. Make sure to credit yourself for the reharm".
- **The end card's music** (`scripts/build_timeline.py`): the take `takes.json` names, hard-linked as `video/public/audio/credits_piano_20261127-190922-render_take-3_seed-8982643.flac`.
  - It starts on the end card's first frame (frame 3962, 165.083 s) at the take's own level: peak −0.77 dBFS, RMS −19.6 dBFS, about 3 dB under the mix.
  - It runs the card's length and fades over the last 5 s (`fade_out_s`): the take is 212.1 s and the cards 174.2 s.
  - `Animatic.jsx` plays an audio entry's `gain` and `fade_out_s`.
- **Credits** (`config/credits.json`): "Piano cover: YuE2 on the RTX 5090" and "Reharmonization and fills: Claude Code (Opus 5.5)".
  - The disclosure's first line: "the song and this piano (YuE2; the piano's reharmonization and fills composed by Claude Code)". Its count is now "4 of 123 takes".
  - The power slide's song row: "The new box: YuE2, the song, its stems and the piano". The four cover batches are counted there.
  - The cards: power 37.8 s, disclosure 58.2 s, sources 39.2 s, credits 35.0 s, title 4 s. That's 174.2 s, and the video runs 5:39. The interventions count is 144.
- **Checked:**
  - The disclosure and credits cards fit (stills).
  - In v41's audio, the song is the Nov 27c mix (residual −38 to −40 dB). The piano is take 3 at 0 ms lag and −0.01 dB (residual −42 to −43 dB at 20, 100 and 160 s into the card).
  - The fade: −17.3 dBFS 168 s into the card, −34.1 dBFS at 173.5 s, −74 dBFS at its last frame.
- `video/out/animatic_v41_1440x1080.mp4` (1440 × 1080, CRF 23): 339.3 s, 119.9 MB, 4 min 34 s on the CPU.
- The piano's own ending, the score's closing interlude from about 187 s, isn't heard. Alternatives for the user: start the take later so its ending lands on the title card, or slow the cards to the take's 212 s (about 128 words a minute for the prose against 160).

## 151. 2026-11-27 — The released postfilter (M6f) on the piano cover's take 3, for the user to hear

- User: "try running the postfilter on this (released model, m6f) and send it to me to see how it sounds" (the chosen piano take).
- `scripts/logged.py` → `runs_aux/piano-postfilter-m6f/20261127-213937`: music-deslop's release chain, `postfilter.infer --source other` with its defaults, M6f (`music-deslop-data/release/m6f_10k.safetensors`), on `runs/new/credits_piano/20261127-190922-render/take-3_seed-8982643.flac`. music-deslop is on local branch `ryr-yue2` @ `bb374a4`; `postfilter/infer.py` and the model code are unchanged from `m1-data-pipeline` (the branch adds only configs, data scripts and the audition page).
  - Exit 0. Wall 41.2 s. **The run's energy readings are invalid.** User: "(measurements from that run are invalid: I was trying to capture the overload for the shot)". The creator was loading the UPS at the same time, so its readings aren't the run's. As recorded (`run.json`, unchanged): GPU (new) 1.845 Wh, peak 558.78 W, 4,109 MiB; UPS 4.482 Wh, peak 990 W.
  - What the UPS logged, now known to be the creator's test and not the run (`ups.csv`): 396 W before the run, with the GPU idle at 15 W. Then 945–990 W (105–110% of its 900 W rating) from 21:39:45 to 21:39:51, with status ONLINE LOWBATT and then ONLINE OVERLOAD LOWBATT. The battery stayed at 100%; LOWBATT followed the runtime estimate at that load (1.6 min). Back to ONLINE at 21:39:54. These timestamps may help line up the alarm audio for the shot.
  - **The power slide** (`scripts/build_facts.py`, `config/credits.json` → `power.invalid_energy`): a run listed there counts as a run and its time, not its energy. This run is listed, with the user's words. `piano-postfilter` runs go in the restoration model's row (Act 3), with the other postfilter runs. Rebuilt facts: 199 runs, 10 h 50 min; energy unchanged at 5,877.1 Wh, 5.9 kWh = 20,100 BTU. The interventions count is 146, after this entry's intervention. Animatic v41 shows 144 because it was rendered before entry 150's intervention was logged; the facts committed with entry 150 say 145. The end cards' timing is unchanged at 174.2 s. Nothing was re-rendered.
- Output: `analysis/piano_postfilter/20261127-213937/take-3_seed-8982643_m6f.flac` (212.1 s, 48 kHz, 24-bit; sha256 `9866da8b…`). At 30.4 MiB it was over the 30 MiB limit for sending, so `…_m6f_16bit.flac` (ffmpeg, 16-bit with triangular dither, 12.7 MB; `26217e63…`) was sent instead.
- Measured against the input (CPU). The audio isn't affected by the UPS test:
  - The change is −38.2 dB below the piano, steady from −37.7 to −38.5 dB in every 20 s stretch. The fallback never passed the input through; no second matches it.
  - Peak −0.77 → −0.68 dBFS; RMS −19.63 → −19.54 dBFS.
  - Each band from 0 to 16 kHz moves by 0.00 to +0.11 dB.
  - Above 16 kHz, where YuE2's decoder leaves almost nothing (16–20 kHz about −96 dB of the total), the model adds a faint layer at about −84 dB of the total.
  - This matches M6f on take 4 (−36.2 dB, +0.02 dB above 8 kHz; entries 87 and 93).
- Unheard by me. The end card still plays the raw take.

## 152. 2026-11-27 — The user's mix with the UPS's alarm (Nov 27d)

- User: "New masters and stems, now containing the UPS beep are in ~/Downloads."
- **The mix:** copied unchanged (sha256 checked) into `audio/mix/mix_2026-11-27d/`, stems in `stems/` as before. `.DS_Store` not copied; the Nov 27c mix stays.
  - `ration-your-ram.wav` `1bb95eef…`: 48 kHz 32-bit float stereo, 165.691 s, the same length as 27c. RMS −16.75 dBFS (27c −16.40), peak −1.04 dBFS (unchanged).
  - Stems, 16-bit: `Instrumental.aif` `3451655d…`, `Sung.aif` `e84104f3…`, `Spoken.aif` `0ef32420…`, `Sung harmonies.aif` `9c6f9aff…`, `Ooohs.aif` `7a828b0f…`, and a new one, `UPS beep.aif` `49176662…` (stereo, 131.755 s).
- **Measured against the Nov 27c stems** (CPU, numpy; lag by cross-correlation, then gain-matched):
  - Instrumental, Sung, Spoken and Sung harmonies: the same audio at 0 ms lag and 0.00 dB, with residuals below −205 dB. Only the files' bytes differ.
  - Ooohs: the same until 70.5 s. After that the last ooh decays more slowly: −24.2 dBFS at 70.75–71.0 s, against −40.2 before. It is silent from 73.0 s, against 72.75 s before.
  - UPS beep: one span, 125.65–131.35 s (above −50 dBFS). It is the UPS's alarm tone at 2.4 kHz with its 4.8 kHz harmonic; peak −34.8 dBFS. It is the camera's audio of C0151, EQ'd (entry 153).
- **The master** is sample-aligned with 27c: stretches the stems don't touch null exactly, for example 7–28 s and 98–123 s. It differs at 2–7 s (the intro's voice), 28–45, 52–59, 70–76, 81–83, 86–88 and 95–97 s (the harmonies and oohs), 123–141 s (the beep and the final chorus) and 146–165 s (the tag), by −3.5 to −54 dB against the new master. Those are mix changes: the stems that play there are unchanged.
- **Not re-transcribed:** the Sung and Spoken stems are the same audio as before, so the timing transcripts still hold (`timing/mix_2026-11-26` for the Sung stem, `timing/mix_2026-11-27c` for the Spoken one). The Instrumental is unchanged, so S01's music map stands too.
- The timeline moves to this mix in the next entry, with the live shots.

## 153. 2026-11-27 — The live shots: S09 from three clips, S32's UPS synced by its beep; the timeline on the Nov 27d mix; animatic v42

- User: "Real shots are in ~/Downloads/ration-your-ram-shots: C0152: dusting starts at 0:04; C0155: placing case cover starts at 0:10; C0156: tightening thumb screws starts at 0:03 (use these two in place of taping the case)". Then: "C0151 is the UPS shot. Use the camera audio to align the beep with the master". Then, on S32's crop: "my framing was intentional so that the RGB from the RAM is still visible".
- **Footage:** copied unchanged (sha256 checked) into `footage/s09_2026-11-27/` (C0152 `17efeeab…`, C0155 `511369f5…`, C0156 `d682af31…`) and `footage/s32_2026-11-27/` (C0151 `fa00157e…`).
  - All four are Sony XAVC S: 3840 × 2160 H.264 at 29.97 fps, with 48 kHz camera audio.
  - Lengths: C0151 24.5 s, C0152 31.5 s, C0155 34.0 s, C0156 11.0 s.
  - `.gitignore` now ignores `*.MP4` and `*.MOV`. `*.mp4` didn't match the camera's upper-case names, so they would otherwise have been tracked.
- **What's in them** (contact sheets, 1 and 4 per second):
  - C0151: the UPS's display reads 436 W at 0 s, then goes dark from about 1 s. It lights again at 9.85 s, with the alarm, and reads 993 W, 1.00 kW, 998, 994, 1.01 kW, then 1.12 kW at 15 s. It falls to 990 and 852–857 W, then 359 and 343 W from 22 s. The new box's RAM RGB and MSI fan are behind it.
  - C0152: the old box from above, its two fans, cooler and EVGA GTX 970; an electric duster comes in from the top right at 4 s.
  - C0155: the old box open from above; the windowed side panel comes in at 10.5 s and is down by 12.5 s.
  - C0156: fingers turning a thumb screw on the closed case at 3–5 s.
  - The camera's clock (C0151 created 21:39:02) runs about 33 s behind this machine's. The UPS log of entry 151 has the overload at 21:39:45–51; the camera has the alarm at 21:39:12–18 by its own clock.
- **S32's sync:** the master's UPS beep (entry 152) is the camera's own audio, EQ'd.
  - The 2.4 kHz tone alone can't place it: a steady tone matches at many offsets (best 0.960, next 0.959).
  - The room noise under it can (300–2000 Hz band): master = camera + 115.7998 s on the left channel (r 0.574, next best 0.289), + 115.7980 s on the right (0.535 against 0.194). The tone's onset agrees: camera 9.8547 s, master 125.6544 s (+115.7997).
  - S32 (frames 2972–3036, 123.833–126.5 s) therefore shows camera 8.034–10.70 s. The display is dark through shot frame 42, starts to light at 43 and is lit at 44. The beep starts at 43.7.
  - The beep runs on to 131.35 s, under S38. The display's climb to 1.12 kW (camera 10–15 s, master 125.8–130.8 s) falls there too, so it isn't seen.
- **Encodes** (ffmpeg, libx264 CRF 14, 24 fps, nearest frame, full size, CPU):
  - `footage/s09_2026-11-27/S09_C0155-10.00s_C0152-4.00s_C0156-3.00s_24fps.mp4` (155 frames, 103 MB, 8.4 s to encode), hard-linked as `video/public/captures/S09.mp4`. It holds the three parts back to back, each from the user's in-point at its own speed:
    - C0155 from 10.00 s, 57 frames, on "Mother's patching up the case and";
    - C0152 from 4.00 s, 49 frames, on "Father's dusting fans";
    - C0156 from 3.00 s, 49 frames, on "We'll all make do with what we've".
  - The cuts fall on the sung words (Whisper): "Father's" at 22.88 s (shot frame 57) and "We'll" at 24.90 s (frame 106). The order follows the lyric, not the order filmed.
  - `footage/s32_2026-11-27/S32_from-8.034s-to-end_24fps.mp4` (396 frames, 279 MB, 15.9 s), hard-linked as `video/public/captures/S32.mp4`. Its first frame is S32's first frame. It runs to the clip's end, so the shot can be lengthened without a new encode.
- **In the film** (`config/captures.json`, the same path as S12's screen recording):
  - New `"kind": "camera"`; the animatic's corner tag reads "real footage".
  - `scripts/build_timeline.py` passes the kind and makes the censor bars optional. It warns if a shot's length no longer matches an encode cut for it (S09: 155 frames).
  - S09's crops are full-height 4:3 windows, one per part, with hard cuts:
    - C0155 [480, 0, 2880]: the case and the hand bringing the panel in;
    - C0152 [960, 0, 2880]: the fans, the cooler and the duster;
    - C0156 [0, 0, 2880]: the thumb screw near the picture's centre.
  - S09 is in black and white, as Act 1 is.
  - **S32's crop is [400, 0, 2880]**: the camera's framing, as wide as 4:3 allows. It keeps the display (x 860–1440) and the RAM's RGB (x 2720–3020); only the UPS's black side is lost.
  - S32 is in two-strip colour, as the rest of Act 2 is.
  - Two other S32 crops were tried in stills and not used: [0, 540, 2160], centred on the display at 1.33× (I chose it; it lost the RAM's RGB, and the user said the framing was intentional), and [0, 0, 2880] (the RGB at the picture's edge). A v42 render with the 1.33× crop was stopped before it finished.
- **Timeline** on the Nov 27d mix:
  - `--mix audio/mix/mix_2026-11-27d/ration-your-ram.wav --transcript timing/mix_2026-11-26 --spoken-transcript timing/mix_2026-11-27c --opening panel`.
  - Hard link `video/public/audio/mix_2026-11-27d.wav`.
  - Still 8,143 frames, every cut where it was. Only the mix and the S09, S12 (`kind: screen`) and S32 capture entries changed.
- `video/src/data/facts.json` rebuilt: the interventions count is 148, with entries 152 and 153.
- `video/out/animatic_v42_1440x1080.mp4` (1440 × 1080, CRF 23): 8,143 frames, 339.3 s, 122.7 MB, 4 min 53 s on the CPU.
- **Checked:**
  - Stills from the video at frames 520, 570 and 630 (S09's three parts, black and white), 2990 and 3020 (S32: the dark display, then 993 W with the RAM's RGB behind), and 7500 (credits: 148 interventions).
  - Audio: the Nov 27d mix at 0 ms lag and −0.01 to −0.02 dB, residual −38 to −41 dB, including the beep's span (123.8–126.5 s: −39.7 dB; 126.5–131.5 s: −37.6 dB).
- **Gate M3** ("All footage in; transcription diff; timing map"): all footage is now in, the UPS's alarm included. Still open: the captions checked by ear against the master as sung.
- Not changed: the brief. Its S09 row still reads "a strip of tape patches a case panel".

## 154. 2026-11-27 — The slides' flicker: the gate weave moves by whole pixels

- User: "I'm also noticing that the slides are flickering on pixel boundaries -- probably the same subpixel issue that was previously fixed in the other songs".
- **The precedent:** the siblings round animated offsets to whole pixels. folks-like-us `overlays/folks.js`: "whole pixels: subpixel scrolls rasterize unrepeatably", and its `log/decisions.md`: "S35's chat scroll landed on fractional pixels … so it now scrolls by whole pixels". Sugar Push's `Prompts.tsx` rounds its translate too. Read only; nothing there was changed.
- **The cause here:** the gate weave (entry 59's film layer, `Animatic.jsx` `weave`) moved the whole picture by a fractional offset each frame (up to about ±1.7 px, to 0.01 px), under a 1.006 scale. A still slide's text edges were re-rasterized at a new sub-pixel phase every frame.
- **The change:** the weave's x and y offsets are rounded to whole pixels, now −2 to +2 px. The 1.006 overscan is unchanged and constant, so it doesn't change the sampling between frames.
- **Measured** on eight consecutive frames each of three still slides: S31's price card (frames 2900–2907), the power slide (4450–4457) and the credits (7500–7507). Each pair of frames was aligned by the best whole-pixel shift; then I measured the change on text edges (gradient > 40) and on flat areas:

| slide | before: edge change | before: edge pixels > 24 levels | after: edge change | after: edge pixels > 24 levels | flat (grain), before / after |
| --- | --- | --- | --- | --- | --- |
| S31 | 27.6 | 33.8% | 3.5 | 0.0% | 2.8 / 2.6 |
| power | 24.8 | 30.7% | 2.8 | 0.0% | 2.8 / 2.6 |
| credits | 22.5 | 26.7% | 4.6 | 0.0% | 3.1 / 3.0 |

- After the change, the edges change by about as much as the grain does everywhere else. The weave still moves the picture (the measured shifts are up to 2 px a frame).
- No animatic yet; v43 follows with the next entry.

## 155. 2026-11-27 — S32 runs into the final chorus as far as "darling"; Tuna Fish's credit; M3 passed; animatic v43

- User: "S09 is fine. S32 can eat into S38 a little so more of the UPS is visible. … The captions are correct." Then: "oh also for the credits: Tuna Fish was trained on the new box".
- **What the display shows** (C0151 at 6 frames a second, mapped to the master by entry 153's sync, master = camera + 115.80 s):

| master (s) | reading |
| --- | --- |
| 125.65 | wakes, 988 → 993 W |
| 127.10 | 1.00 kW |
| 127.93 | 998 W |
| 128.43 | 996 W |
| 129.27 | 994 W |
| 129.77 | 1.01 kW |
| 130.60 | 1.08 kW |
| 131.10 | 1.12 kW |

- **The cut:** S38 now starts on "darling" (128.18 s), the fourth word of "Ration your RAM, darling", so S32 runs 4.36 s (it was 2.66). The display passes 1.00 kW (127.10–127.77 s) and reads 998 W at the cut.
  - Reaching the 1.12 kW peak would have taken 4.6 s of S38's 11.4 s, more than "a little".
  - `scripts/build_timeline.py` asserts that the word after "Ration your RAM" is "darling". S38's insert cue ("I've got plenty") is still found from the chorus's start.
- **S38's render keeps its sync with the words:**
  - It was rendered for frame 3036 (`render.json` `timeline`), and the shot now starts at 3076. So it plays from its frame 40 (`trimBefore`; `render.trim` in the timeline, set by `build_timeline.py` whenever a shot starts more than a frame after the frame its render was made for). S38 is the only render this applies to.
  - It opens on S14's emptied book on the desk, about 0.6 s before the drawer opens.
  - The 5090's memory-bar insert is now 72 frames in, at frame 3148 (131.167 s): one frame earlier than before (3149), nearer the word ("I've" at 131.18 s).
  - S38 runs 9.68 s.
- **Credits** (`config/credits.json`): "Mix, harmonies and oohs: the creator, using Apple Logic Pro and Tuna Fish, a harmonizer vibe-coded with Claude and trained on the new box".
  - The line runs to three lines. The credits' values now wrap with `text-wrap: pretty` (`Scenes3.jsx`), so the last line is "new box", not "box".
  - The credits card holds 36.4 s (was 35.0). The end card is 175.6 s and the video 340.7 s (8,177 frames).
  - Tuna Fish's training isn't in this project's run folders, so the power slide doesn't count it.
- **Gate M3 passed:** all footage is in (entries 152–153), and the user confirmed the captions ("The captions are correct").
- `video/out/animatic_v43_1440x1080.mp4` (1440 × 1080, CRF 23): 8,177 frames, 340.7 s, 87.5 MB (v42: 122.7 MB; whole-pixel weave frames compress better), 4 min 54 s on the CPU. It has entry 154's whole-pixel weave.
- **Checked:**
  - Frames 3050, 3070 and 3075: S32 reading 1.00 kW, then 998 W, under "Ration your RAM, darling, ration your RAM", the caption below the display.
  - Frame 3076: S38's first frame, the emptied book on the desk.
  - Frame 3150: the insert.
  - Frame 7520: the credits with the new line.
  - Audio: the Nov 27d mix at 0 ms lag, residual −37.5 to −41.3 dB (123.8–128.2 s: −38.7 dB).
- v43's credits read 148 interventions. With this round's entry the count is 149; `facts.json` is rebuilt, and the next render shows it.

## 156. 2026-11-27 — The brief updated (rev 150 → 165)

- User: "Update the brief." Claude Doc https://claude.ai/artifact/Gjo7H4ArV5h51aQLwTeiuK; no one had edited it since rev 150. `docs/brief.md` is synced from its markdown export.
  - Line 162 keeps its old escaping (`\[WATTS\]`); the export's only other difference there is escaping.
  - The timeline reads the new rows unchanged except S09's, S32's and S38's text.
- **Changed:**
  - Deliverable, pipeline step 8, the frame and M7: 4:3 at 1440 × 1080 with no pillarbox (was 16:9, the picture pillarboxed). About 5:41 with the end card.
  - Timing note: the end card holds each card for its reading time (2:56).
  - Grade: the gate weave moves by whole pixels (entry 154).
  - Inputs: the mix's stems include "UPS beep", the UPS's alarm from S32's camera audio (entry 152).
  - S09: the real footage, cut on the words. The side panel and thumb screw replace the taped panel, at the user's word.
  - S32: the display synced to its own beep; it runs to "darling", framed to keep the RAM's RGB.
  - S38: its cue is "darling", and its render skips its first 40 frames.
  - The end card, in its current order:
    1. power;
    2. the disclosure;
    3. sources;
    4. the Altman quote's source (unchanged);
    5. credits;
    6. the series title.
    The reading-pace rule and the piano under the cards follow the list. Dropped: the scrolling logs, the totals-only item and the old disclosure wording.
  - M3: passed on Nov 27.
- Not changed: the vertical cut, the other gates and the acceptance criteria. One criterion names "the review-page still" in the end card. I wrote here that the end card doesn't have one; it does, on the disclosure card (corrected in entry 157).

## 157. 2026-11-27 — The harmonies disclosed as AI (Tuna Fish) and its datasets credited; the socials on the title card; animatic v44

- User: "I don't have the numbers for Tuna Fish, unfortunately, so they will have to be left out. Tuna Fish is a trained model, using the vocal-only portions of the data that went into music-deslop plus my own singing. The review page has already been shown a few times in the video, and its data should be in the repo which will be made public, so I don't think it needs to go in here. On the "Derivative Work" slide, also put socials: youtube.com/@DerivativeWork". Then: "github.com/Derivative-Work".
- **A first try, corrected:** I took "the data that went into music-deslop" to mean its README's vocal sets, VocalSet 1.2 and VCTK 0.92, and wrote VCTK into the disclosure and the sources. The user: "not quite, here's the relevant portion from Tuna Fish's README". The README's list: VocalSet v1.2, the Choral Singing Dataset, the ESMUC Choir Dataset and the Cantoría Dataset, "all under CC BY 4.0. Cite each as its record asks", and the creator's own recordings. A v44 render with the first wording was stopped before it finished.
- **The four records** (Zenodo's API, Nov 27):
  - VocalSet v1.2 is CC BY 4.0.
  - Choral Singing, ESMUC Choir and Cantoría are CC BY-NC 4.0. That's non-commercial, not the README's CC BY 4.0.
  - The card and `docs/sources.md` give each record's own licence. The video's licence (CC BY-NC-SA 4.0) is non-commercial too.
  - What each asks to be cited, now in `docs/sources.md` "END, the disclosure: Tuna Fish's training data":
    - VocalSet: the record itself (Wilkins, Seetharaman, Wahl and Pardo, 2018, v1.2).
    - Choral Singing: Cuesta, Gómez, Martorell and Loáiciga's ICMPC 2018 paper.
    - ESMUC Choir and Cantoría: Helena Cuesta's 2022 PhD thesis, Universitat Pompeu Fabra.
- **The disclosure** (`config/credits.json`, line 1), a sentence after the list of what was generated on the two machines: "The harmonies are AI too: Tuna Fish, the creator's harmonizer, trained on the new box on four singing datasets (VocalSet, Choral Singing, ESMUC Choir, Cantoría) and the creator's own singing."
  - It is a separate sentence because I don't know where Tuna Fish runs (the creator uses it with Logic Pro), so "Generated by AI on these two machines" isn't claimed for the harmonies.
- **The sources card**, a new line: "Tuna Fish's training singing: VocalSet (CC BY 4.0); the Choral Singing, ESMUC Choir and Cantoría datasets (CC BY-NC 4.0)".
- **Not counted:** Tuna Fish's training energy, at the user's word (no numbers). It wasn't trained in this project, and the power slide counts "Every logged run".
- **The review page:** no change. It is already on the end card: the disclosure card shows a still of it beside the text. That meets the acceptance criterion; entry 156 wrongly said the end card didn't have it, now corrected there. It is also in S27a and S27d.
- **The title card:** "DERIVATIVE WORK", then youtube.com/@DerivativeWork and github.com/Derivative-Work in the typewriter face, in buff, fading in after the title (`credits.json` `socials`; `build_facts.py`; `Scenes3.jsx`). It still holds 4 s, the minimum, at the list pace.
- **Timing:**
  - The disclosure holds 69.5 s (was 58.2), the sources 43.5 s (was 39.2) and the title 4 s. The end card runs 191.2 s, still inside the piano take's 212.1 s.
  - The video runs 356.3 s.
  - The interventions count is 151, both of this round's interventions logged before the render.
  - Checked with stills: frame 6500 (disclosure: all five paragraphs fit beside the review page), 7540 (sources), 7700 (credits) and 8455 (title with both links; the end shifted by 3.5 s since, the layout unchanged).
- `video/out/animatic_v44_1440x1080.mp4` (1440 × 1080, CRF 23): 8,551 frames, 356.3 s, 91.7 MB, 5 min 4 s on the CPU.
- **Checked in the video:**
  - Frames 6500 (disclosure), 7540 (sources), 7800 (credits: 151 interventions) and 8530 (the title and both links).
  - Audio: the Nov 27d mix at 0 ms lag, residual −37.5 to −41.3 dB. The piano fades over the last 5 s (−14.9 dBFS six seconds from the end, −31.0 in the last second).

## 158. 2026-11-27 — The brief updated (rev 165 → 172); what's left before an upload-ready cut

- User: "Yes, update the brief. What's left at this point before cutting a ready-for-upload video? Off the top of my head it's cleaning up the repository for publishing, my sources check, and figuring out shorts cuts".
- **The brief** (rev 165 → 172, no one else's edits since 165; `docs/brief.md` synced, the open-lines paragraph keeping its old escaping):
  - The video runs about 5:56 and the end card 3:11.
  - Inputs: Tuna Fish makes the harmonies.
  - The end card's disclosure: the harmonies are AI (Tuna Fish, its four datasets and the creator's singing), and a still of the review page sits beside the text.
  - The sources: Tuna Fish's datasets have their own line with each record's licence.
  - The title: the series' socials.
- **Checked for the list of what's left** (CPU, read only):
  - No placeholder shots, and every sources-card line is sourced.
  - `docs/sources.md` still marks "the fall of 2025" (The Register, Nov 14, 2025) as "Needs the user's approval".
  - Loudness (ffmpeg `ebur128`, true peak), against the brief's "around −14 LUFS integrated, with true peak below −1 dBTP":
    - v44: −16.0 LUFS, −0.7 dBTP.
    - The Nov 27d mix alone: −14.8 LUFS, −1.0 dBTP.
    - The end card from 165.1 s: −17.4 LUFS, −1.7 dBTP.
    - So the long, quieter end card lowers the whole, and the animatic's AAC encode lifts the peak above −1 dBTP.
  - The animatic draws working overlays that a master would drop: the shot-ID tags (`SceneTag`; the capture and terminal labels, e.g. "S32 · real footage · s32_2026-11-27") and the timeline strip at the bottom (`Strip`). Only the `Animatic` composition exists (`Root.jsx`).
  - Publishing:
    - The repository has no README and no LICENSE files, though the credits name CC BY-NC-SA 4.0 and MIT.
    - One tracked file has the user's email address: the From line of `patches/kepler-music-deslop-01-maxwell-streaming.patch`.
    - 310 of 2,217 tracked files have this machine's home path or LAN addresses (logs, run records, casts).
    - `private/` (8 files) is git-ignored.
    - The large files (audio, video, weights) are only listed in `MANIFEST.sha256`.

## 159. 2026-11-27 — The sources, cleaned up for the user's review (a Claude Doc)

- User: "the sources is hard to go through as-is; I'd like to review a properly cleaned-up version instead".
- **New Claude Doc, "Ration Your RAM: Sources for Review"**: https://claude.ai/artifact/DYsHEkRPbqFKj4PqrujH9N (doc `65a0b4f8-042e-4448-8f57-49d82ac27b95`, rev 7).
  - Every claim and number in the video, one row each: the claim as sung or shown, where it appears, the source with its link, the words that support it, and a Status dropdown (To check / Approved / Needs a change) for the user.
  - Sections: Prices (8 rows); The memory shortage (5); The old box (4); The models and their licences (9); Numbers from the machines' own logs (10); Still open (6 items to tick).
  - Built from `docs/sources.md`, `config/claims.json`, `facts.json` and the timeline's captions, with no new reading of the sources. The Altman row is marked Approved (the user, Nov 27); every other row is "To check".
- **New in it:**
  - "My CPU's twelve winters old" had no entry in `docs/sources.md`. Its row cites the old box's own reading (i7-5820K) and the setup notes' "launched 2014", and needs a link. Intel's product page refused an automated fetch (553 bytes back).
  - The DDR4 row (S18's picture, no number on screen) and the settlement's final-approval date are marked as context.
- **Unchanged:** `docs/sources.md`, the file the end card links to. Once the user has reviewed the doc, its rows can replace that file, with the working notes moved to a separate notes file. `build_facts.py` parses the current file's sections, so that change needs the parser updated too.

## 160. 2026-11-28 — Sources approved; the cleaned-up list is the public `docs/sources.md`

- The user marked all 36 rows of the review doc (https://claude.ai/artifact/DYsHEkRPbqFKj4PqrujH9N) Approved and ticked its six open items. Then: "Everything checked. Tuna Fish is not yet released publicly. The Intel page confirms the release date in 2014."
- **The review doc** (rev 7 → 53; the statuses and ticks are the user's):
  - The CPU row cites Intel's product page for the i7-5820K, https://www.intel.com/content/www/us/en/products/sku/82932/intel-core-i75820k-processor-15m-cache-up-to-3-60-ghz/specifications.html . A web search (intel.com only) gives that address and "Launch Date Q3'14". The page itself still refuses an automated fetch; the user checked it.
  - The Tuna Fish row notes its README isn't public yet. The "Still open" lead records the approval.
- **`docs/sources.md` is now the public list**, the file the end card's sources card links to. It has the doc's rows, without the review's Status column and without the words addressed to the user:
  - five sections: prices, the memory shortage, the old box, the models and their licences, and numbers from the machines' own logs;
  - one table row per claim: Claim | Where | Source | What it says;
  - the dates (prices read Nov 27; sources checked Nov 28);
  - the end card's totals given without their numbers, which change with every run.
- **The old file** moved to `docs/sources_notes.md` (`git mv`), kept as it stood apart from a new header. Its "Needs the user's approval" on the fall of 2025 now reads approved, Nov 28.
- **`scripts/build_facts.py`** reads the new tables: one claim per row, pending only if a row still says it needs a link or an approval (none do).
  - `config/credits.json`: each sources-card line's `refs` now name rows by the start of their Claim cell, and the build checks that each names exactly one row.
  - The sources card is unchanged on screen. Every line is sourced.
  - The build notes twelve rows no card line covers: the licence rows, the CPU's age, DDR4, the UPS footage and the tag's date. Those are in the public file, not on the card.
- **`config/song.toml`:** the notes on "twenty-thirty", "six times its low" and SINCE now say approved, Nov 28. Notes only, no values changed. The `git pull` on kepler failed: "No route to host" (kepler is off). It's owed when kepler is next up; gen.py checks the config's hash before any old-box run.
- `facts.json` rebuilt: only the credits' interventions count changes (151 → 155: entries 158–160). The timeline and the end card's length (191.2 s) are unchanged. Not re-rendered: v44's only difference from now is that count.
- **Gate M6** ("Facts checked; end card and sources file complete, including the YuE2 license"): met by this entry. The brief's M6 row and its open-lines note on SINCE are unchanged until the user says to update the brief.

## 161. 2026-11-28 — M5 passed; the monitors' GENERATED LOCALLY badge; decisions; music-deslop's branch pushed

- User: "Full cut is good. Short makes sense -- go with S11. Put GENERATED LOCALLY as a brand icon on the monitor. Credits wording is good. Piano ending is good. Loudness: isn't the main song already at -14 LUFS? I'll handle Tuna Fish's README separately. Push up the music-deslop branch."
- **Gate M5 passed** ("Full cut is good"; the review of v44).
- **Settled:**
  - The credits' wording, including "Words: Claude (Anthropic)" and the "AI-generated satire" label.
  - The piano's ending, with the fade on the title as it is.
  - Tuna Fish's README licence is left to the user.
- **The monitors' badge** (`video/src/Monitor.jsx` `Badge`): the period cabinets are FLUX.2 [dev] stills, which had no mark (entry 143's disclosure names them).
  - Each now carries GENERATED LOCALLY as its maker's badge: a brass pill-shaped nameplate, "GENERATED" over a letter-spaced "LOCALLY" in Oswald, drawn in Remotion over the still and scaled with the cabinet.
  - It sits where a period set's maker put its name: on 1101 (the new box's) the wood panel between the knobs, at (451, 926) and 270 px wide in the image's pixels; on 1103 (the old box's) the grille between the knobs, at (460, 783) and 290 px wide.
  - Checked with stills: S05 (frame 150), S10 (680) and S27a (2350); S18b's terminal fills the frame. At S05's size, the smallest, "LOCALLY" reads at full resolution and was enlarged slightly (0.24 → 0.28 of the badge's height).
- **music-deslop:** pushed at the user's word, lifting the standing "Don't update the `music-deslop` remote".
  - `git push -u origin ryr-yue2` to https://github.com/Derivative-Work/music-deslop : a new branch at `bb374a4`, now tracking `origin/ryr-yue2`.
  - It carries 8 commits over `origin/main`: the two `m1-data-pipeline` notes it was built on, then the YuE2 adapter, data and fine-tune configs, the audition labels and the M8y/M8y2/M8ym notes.
  - 11 files, 564 lines. Checked first: no home paths, LAN addresses or large files added; the author line is the user's.
  - Kepler's local `kepler-maxwell` branch wasn't pushed (kepler is off); its change is `patches/kepler-music-deslop-01-maxwell-streaming.patch` here.
- **Loudness, the user's question** (measured in entry 158):
  - The song is close: the Nov 27d mix alone is −14.8 LUFS integrated, true peak −1.0 dBTP.
  - The video as a whole is −16.0 LUFS because the 3:11 end card, with the piano under it, is −17.4 LUFS.
  - YouTube measures the whole file and only turns loud uploads down, so nothing here is turned down and the song plays at its own −14.8.
  - The one thing to fix is the encode: the animatic's AAC lifted the true peak to −0.7 dBTP, above the brief's −1.

## 162. 2026-11-28 — The Short, v1: S11's hook, then the UPS overload, the drawer and the tag (48.75 s, 9:16)

- User: "Short makes sense -- go with S11." The brief's vertical cut: "Built from S11 and S32, a ration-book chorus and the UPS overload, plus a closer … S38's drawer is the candidate", 45–60 s, the hook to choose between S32 and S11.
- **The cut** (`config/short.json`): two segments of the master, one splice.
  1. **The hook:** master frames 697–812, S11 from its first frame. The S10 newspaper (THE DAILY ALLOCATION, "RATIONING BEGINS", the Altman quote) holds for 48 frames, then the full ration book under "Ration your RAM, darling, ration your RAM,". 4.83 s.
  2. **Frames 2908–3961, unbroken:** "So I'm singing you this rationing song from a well-stocked place" over the price card (S31), the UPS overload with its beep (S32), the final chorus over the drawer and its memory-bar insert (S38), the household (S39), and the tag's two price cards and its jokes (S40), to the mix's last sound at 165.091 s. 43.92 s.
  - Total: 1,170 frames, 48.75 s.
- **The splice** (master 33.875 s → 121.167 s, 2,095 frames on, so picture and sound move together), chosen from the stems (CPU, librosa 1.0.0):
  - The bridge's last line brings the harmony the chorus's second line would. Chroma of the Instrumental stem over the 1.7 s after each point: 0.982 (the chorus's own repeat at 131.18 s: 0.977).
  - Both points are line starts on the beat grid (103.4 BPM), 73 and 64 ms before the beats at 33.948 and 121.231 s, where the Sung stem is quiet (−30 and −36 dB).
  - A 10 ms equal-power crossfade. Checked: no click (the largest sample step within ±50 ms of the cut is 0.089, below the whole file's 99.9th percentile, 0.151), and the level runs on (−17.8, −17.2, −16.1 dBFS at −20, 0 and +20 ms).
- **The picture** (`video/src/Short.jsx`, composition "Short", 1080 × 1920, 24 fps): the animatic's own frames, rendered inside it without labels, captions, stamps or audio (new `video/src/Bare.jsx`: what a composition built on the animatic leaves out; the animatic itself is unchanged), placed shot by shot (`scripts/build_short.py` → `video/src/data/short.json`).
  - **Filling the height (×1.778, about 608 px of the 4:3 frame across):**
    - S11's book, centred on its stamps (x 900);
    - S38, the drawer, then the scrap bin (x 650);
    - S39, the family (x 810).
  - **The whole 4:3 frame on a dark ground (#141210):**
    - the newspaper over S11's first 48 frames (×1.0);
    - the cards: S31, S38's memory-bar insert and S40 (×0.75, full width);
    - S32 (×1.08 from x 100 to 1100). A crop there would cut the display or the RAM's RGB, and the user framed it for both (Nov 27).
  - The film grain, weave and gate stay inside the 4:3 frame.
- **Captions:** the sung lines only, as in the video, in their master timing.
  - Placed above the strip that YouTube's Shorts player covers: bottom edge 470 px up, x 60–920, clear of its buttons on the right. 42 px typewriter type on ink.
- **Stamps:** RENDERED LOCALLY on the R shots (S11 after the newspaper, S38 outside its insert, S39), drawn in the tall frame at 0.75 of the animatic's size, top right, below the player's top bar. None on the cards or on S32 (camera).
- **Audio:** `video/public/audio/short_s11.wav` (`build_short.py`, from the Nov 27d mix: the same frames, the splice crossfade, 5 ms fades at the ends). −13.5 LUFS integrated, −1.0 dBTP.
- `video/out/short_s11_v1_1080x1920.mp4` (Remotion, CRF 20, AAC 320 kb/s): 1,170 frames, 48.8 s, 33.8 MB, 33 s on the CPU.
  - −13.5 LUFS, −0.9 dBTP after the AAC encode, 0.1 dB over the brief's −1. The final encode will keep it under.
  - A copy at CRF 24 (13.4 MB, `…_send.mp4`) was sent to the user; the 30 MiB limit.
- **Checked** (frames of the render):
  - 5 and 47: the newspaper, whole.
  - 48: the book, cropped on its stamps, with the stamp.
  - 115: S11's last frame, the stamps close and the black "SLOW AS TAR" one.
  - 116: the price card.
  - 250: S32 at 993 W, display and RGB both in.
  - 330: the drawer's books.
  - 700: the family.
  - 1160: the tag's cards and lines.
- The animatic is unchanged by `Bare.jsx`: its default shows everything (a still of S10 rendered as before).
- Not done: a final master (the animatic without its working labels and strip, through the same `Bare` switch), its encode, the captions file, the README and LICENSE files.

## 163. 2026-11-28 — The final master and the Short for upload; the captions files; the true peak under −1 dBTP

- User: "yes, go ahead -- put the upload text in METADATA.md like the sibling songs" (the final master, its encode, the captions files, the README and LICENSE files, the upload text and the brief; entries 163–165).
- **The master** (`video/src/Master.jsx`, composition "Master"): the animatic through `Bare.jsx` without its working labels (the shot tags, the "real terminal · path" and "real footage" lines, the end card's tag) and without the timeline strip. Stamps, burned-in captions, badges and audio as in the animatic.
  - Checked with stills at frames 150, 680, 2350, 3020 and 8540, and with frames 520, 3030 and 8540 of the final file.
- **Renders** (CPU):
  - Master: CRF 17, 8,551 frames, 2 min 45 s.
  - Its audio as WAV: 16-bit, 356.29 s, 41 s.
  - The Short: CRF 17, 1,170 frames, 33 s.
  - All in `deliverables/upload_work/`.
- **The true peak.** Remotion's AAC lifted the master's true peak to −0.7 dBTP (the WAV's mix is at −1.0) and the Short's to −0.9; the brief asks for below −1.
  - Test encodes (AAC 320 kb/s) of the master's audio: 0 dB → −0.7 dBTP; −0.3 dB → −1.0; −0.5 dB → −1.2. At −0.4 dB: −1.1 (master), −1.4 (Short).
  - So both files take a plain −0.4 dB trim. Nothing else in the user's mix changes.
- **The deliverables** (ffmpeg: the video streams copied unchanged, the audio trimmed and encoded once at AAC 320 kb/s, `+faststart`):
  - `deliverables/ration_your_ram.mp4`: 1440 × 1080, 24 fps, 8,551 frames, 5:56.3, 308 MB. −16.4 LUFS integrated, −1.1 dBTP. Its audio is the Nov 27d mix at 0 ms lag and −0.41 dB, residual −36.6 to −39.7 dB.
  - `deliverables/ration_your_ram_short_s11.mp4`: 1080 × 1920, 1,170 frames, 48.75 s, 68 MB. −13.9 LUFS, −1.4 dBTP.
  - The credits read 157 interventions.
- **Loudness**, against the brief's "around −14 LUFS integrated":
  - The song alone is −14.8 LUFS before the trim, −15.2 after.
  - The whole master is −16.4 because the 3:11 end card, with the piano, is quieter. YouTube only turns loud uploads down, so it plays as mixed.
  - The Short is −13.9.
- **Captions files** (new `scripts/captions_srt.py`): every timeline line, the announcer's as well as the sung ones (the burned-in captions carry the sung lines only).
  - A line over 42 characters breaks in two at the space nearest its middle. A cue over two lines (the tag) splits at its sentences, its time shared by their lengths.
  - `deliverables/ration_your_ram.en.srt`: 35 cues.
  - `deliverables/ration_your_ram_short_s11.en.srt`: 11 cues, mapped through the Short's segments.

## 164. 2026-11-28 — README, the licence files and METADATA.md (the upload text), as the sibling songs have them

- Following the siblings' layout (read only; Effective Immediately the most recent):
  - `README.md`: what it is; who made it and who has a stake; how it was made; the real footage and records; sources; where things are; reproducing it; licences; credits.
  - `LICENSE`: MIT, "Copyright (c) 2026 Albert Armea", copied from Effective Immediately's, the same author and year.
  - `LICENSE-media.md`: CC BY-NC-SA 4.0, with what it covers and what it doesn't.
  - `LICENSES/CC-BY-NC-SA-4.0.txt`: the legal code, copied unchanged (sha256 matches Effective Immediately's).
  - `METADATA.md`: the YouTube text, with a checklist before upload.
- **`LICENSE-media.md` doesn't cover:**
  - the code (MIT) and Remotion 4.0.547 (its own licence);
  - the generative models, whose terms are listed in `docs/sources.md`: YuE2's weights CC BY-NC 4.0, ACE-Step MIT, Qwen3-TTS Apache 2.0, FLUX.2 [dev] non-commercial, LTX-2 Community, MelBand MIT, Demucs's weights CC BY-NC;
  - Tuna Fish's training data, three of its four datasets CC BY-NC 4.0 by their own records;
  - the vendored kits in `scenes/blender/vendor/` (MIT, each with its `LICENSE`), with the figure library from MakeHuman's CC0 assets;
  - the ComfyUI template (MIT, Comfy Org) and the patches, under ACE-Step's MIT and music-deslop's Apache 2.0;
  - the fonts (OFL, not in the repository);
  - the real records and the third-party pages in the screen recording;
  - the sources, including Sam Altman's words.
- **`METADATA.md`:**
  - **Checklist before upload:** recheck "six times its low" the day before; make the repository public; keep the intervention count (157) current; no thumbnail yet; after upload, the links.
  - **The main video:** a recommended title (70 characters) and three alternatives. The description, 3,589 of 5,000 characters: what it is, the two machines, who made it and the 157 logged interventions, twelve chapters (each 10 s or more; Verse 3b's 9 s joined to the bridge), what's real, the numbers as of Nov 27 with the sources link, the credits, the licence.
  - **Tags and settings:** Music; not made for kids; altered or synthetic content: yes; the SRT; Standard YouTube License (its only Creative Commons option is CC BY); the end screen over the last 5 s.
  - **The Short:** its file, captions and what it shows, a title (68 characters), a description (678 characters) with a footer that links the main video after upload, and tags.
- Every relative link and path in the three files resolves (checked by script: 53, 26 and 11).
- Not done: a thumbnail (options named in the checklist), and the release archive of the large files that the siblings make (`scripts/release.sh` there).

## 165. 2026-11-28 — The brief updated (rev 172 → 182): M5 and M6 passed, M7 under way, the Short, the monitors' badge

- The user's "yes, go ahead" (entry 163) covered the brief's update for M5, M6 and the Short. No one else had edited it since rev 172; `docs/brief.md` is synced, the open-lines paragraph keeping its escaping.
- **Changed:**
  - M5: passed Nov 28 ("Full cut is good").
  - M6: passed Nov 28 (every source approved, the cleaned-up public sources file).
  - M7: in progress (the master, the Short v1 for review, the captions files, `METADATA.md`).
  - The vertical cut: 48.8 s, S11's hook and the one splice, the framing, captions and stamps.
  - The open lines: SINCE approved on Nov 28.
  - The acceptance criteria: the period monitors carry GENERATED LOCALLY as their maker's badge.

## 166. 2026-11-28 — No countdown in the opening; stray animatic text gone; two Shorts; the finals re-rendered

- User: "Hm remove the countdown from the intro entirely (and also stray animatic text). Let's go with two shorts: the first chorus, then "so I'm singing you..." into the current short. Give me clickbait-adjacent options for titles and thumbnails, noting that the release will be on or before Cyber Monday".
- **The opening** (S03, `Animatic.jsx` `Countdown`):
  - The leader that counted 5 to 1 over S01's probe band is gone: the numbers, the circle, the crosshair and the sweep.
  - The band plays from frame 0, and the title card (RATION YOUR RAM, "A Public Service Message") comes in on the fanfare's fifth beat (2.9 s) as before.
- **Stray text:**
  - The master still drew one working line: "S03 over S01 (rendered): a probe band…" at the bottom left of the opening. It's removed.
  - The unused S05 panel's "S05 · REAL TERMINAL" line now sits behind the labels switch.
  - Checked on a half-size render of the song (82 s), a frame every 2 s. What's left is meant for viewers: the source tags on the graphics, "REAL RECEIPT · REDACTED" on the receipt, and the real terminals' own output.
- **Two Shorts** (`config/short.json` → `config/shorts.json`, a list; `scripts/build_short.py` builds each; `video/src/Short.jsx` takes the Short's id; compositions `Short-chorus` and `Short-bridge`; `video/src/data/shorts.json`):
  1. **"chorus":** master frames 697–1178, 20.08 s, the first chorus whole. The newspaper over S11's first 48 frames, the full book (S11, cropped on its stamps), the browser's tabs closing (S12, whole at 1.0×, its edges trimmed; at 0.75 the tabs were too small), WHO'S IT SERVING? (S13, whole) and the emptied book (S14, cropped as S11).
  2. **"bridge":** master frames 2908–3961, 43.92 s. The first Short's second segment, unchanged: "So I'm singing you…" to the end of the tag.
  - Neither has a splice. Fades: 5 ms in; 60 ms out, since the chorus Short ends on Verse 2's downbeat.
  - The first Short (short_s11: S11's hook spliced to the bridge, entry 162) is superseded. Its config is kept under `superseded` in `config/shorts.json`; its files (the renders, the review copy, the audio, the SRT, its data) are in `archive/short_s11_v1/`.
- **Captions files** (`scripts/captions_srt.py`, one per Short):
  - `deliverables/ration_your_ram_short_chorus.en.srt`, 5 cues.
  - `deliverables/ration_your_ram_short_bridge.en.srt`, 10 cues.
  - The master's, 35 cues, unchanged.
- **Renders** (CPU; the human intervention logged first this time, so the credits read 158), then muxed with the −0.4 dB trim of entry 163:

| file | frames | length | size | loudness | true peak | render |
| --- | --- | --- | --- | --- | --- | --- |
| `deliverables/ration_your_ram.mp4` | 8,551 | 5:56.3 | 308 MB | −16.4 LUFS | −1.1 dBTP | 2 min 41 s, audio 39 s |
| `deliverables/ration_your_ram_short_chorus.mp4` | 482 | 20.08 s | 35 MB | −14.9 LUFS | −1.4 dBTP | 24 s |
| `deliverables/ration_your_ram_short_bridge.mp4` | 1,054 | 43.92 s | 60 MB | −13.9 LUFS | −1.3 dBTP | 29 s |

- The master's audio is the Nov 27d mix at 0 ms lag, −0.41 dB.
- Checked frames: the master's 10 (the band alone) and 75 (the title over it) and 8200 (credits: 158); the chorus Short's 5, 200 and 470.
- A render started before the intervention was logged was stopped: the TaskStop, then its orphaned process killed by its id.

## 167. 2026-11-28 — Thumbnail options and clickbait-adjacent titles for a release by Cyber Monday

- User (entry 166): "Give me clickbait-adjacent options for titles and thumbnails, noting that the release will be on or before Cyber Monday".
- **The dates:** Thanksgiving was Nov 26, 2026, so Black Friday was Nov 27, the day every price on screen was read, and Cyber Monday is Nov 30 (computed, not looked up).
- **Thumbnails** (`video/src/Thumbnail.jsx`, compositions `Thumb-A` to `Thumb-D`, 1280 × 720) in `deliverables/thumbnails/ration_your_ram_thumbnail_{A,B,C,D}.png`. Every number is from `facts.json`.
  - A: the newspaper from the video, then "RAM IS / RATIONED / NOW".
  - B: "BLACK FRIDAY PRICE · RAM: 6.1× ITS LOW", two bars, $72 and $439, with the source.
  - C: "RTX 5090 · WORTH MORE THAN I PAID", "$2,300 → $5,800" (rounded to the dollar from $2,299.99 and $5,799.99).
  - D: the full ration book from S11, with the title.
  - A and D show the master's own frames (720, 768). Remotion's `<Freeze>` left the animatic's shots on frame 0 (the first renders showed the opening's posters), so each thumbnail composition runs as long as the master and is rendered at its frame.
  - Fixed after a first look: A's "RATIONED" ran off the right edge (132 px type, a wider column); B's source line ran into a bar label (two lines); D's subtitle ran onto the book (two lines). D's cut-off stamp was taken off: the thumbnails draw no stamps.
- **`METADATA.md`, rewritten for two Shorts and the release:**
  - **Checklist:** release by Cyber Monday; the prices read on Black Friday; the count of 158; pick a thumbnail; switch to an evergreen title after release week.
  - **Five titles for the main video,** each with its length, a thumbnail to pair it with, and why it's true: for Cyber Monday "This Cyber Monday, Ration Your RAM: a 1940s PSA for the AI memory shortage"; the evergreen one after.
  - **A note on what to avoid:** "AI ate all the RAM" (57% goes to data centers, and not all of that is AI).
  - **A thumbnail table:** B recommended for release week, D evergreen.
  - **Each Short's section:** its frames, file, captions and three titles; for the bridge, "Black Friday: my RAM costs 4.7× what I paid for it" ($223.26 → $1,049.99).
  - **Lengths checked by script:** title counts corrected to their measured lengths; the description at 3,603 characters; the Shorts' at 222 and 331.
- `LICENSE-media.md` covers the two Shorts and the thumbnails.

## 168. 2026-11-28 — The brief updated (rev 182 → 190); the v1.0 release staged

- User: "update the brief, then create the GitHub release".
- **The brief** (no one else's edits since rev 182; `docs/brief.md` synced):
  - The deliverables and pipeline step 8: two 9:16 Shorts.
  - S01's row: the title card plays over the band; the leader countdown was removed on Nov 28.
  - S03's row: the band from the first frame, then the title card on the fanfare's fifth beat.
  - Transitions, Start → S03: the band starts on the music's first beat, no countdown.
  - Bookends: no countdown.
  - "Vertical cut" became "Shorts (9:16)": the two Shorts, their framing, captions and stamps.
  - M7: delivered Nov 28 (the master, two Shorts, three captions files, four thumbnail options, `METADATA.md`).
- **The release, staged** (`scripts/release.sh`, after Effective Immediately's; read only). `release/` is git-ignored, the videos hard-linked.
  - The upload files: the master, the two Shorts, their three SRTs and the four thumbnail options.
  - `inputs-mix.tar`: 992 MB, the human's mixes and stems, 33 files.
  - `takes-yue2-voice.tar`: 846 MB; the song's, the piano's and the announcer's takes, 76 files.
  - `takes-acestep.tar`: 1,967 MB; Act 2a, the old box's intro and the bring-up runs, 264 files.
  - `pictures.tar`: 80 MB; `assets/gen`, 60 files.
  - `footage.tar`: 399 MB; S09's and S32's encodes as the video uses them.
  - `SHA256SUMS`.
  - Each file is under GitHub's 2 GiB, every file in the tars is in `MANIFEST.sha256` or in git, and the manifest matches.
  - Left out, as the script's header says: the receipt and the full screen recording, the camera originals, the earlier new-box footage and the reference photos, the PCPartPicker PDFs, the test runs' audio, the animatic's hard-linked copies, the people kit library, renders and animatics, Act 3's analyses and checkpoints, and the session transcript.
- **Fixed on the way:** `scripts/manifest.sh` never listed `runs_bringup/` or `runs_aux/`, so their audio had no checksums. Both are added (5,556 → 5,699 files). The release check accepts files git tracks: a few small notes in `assets/gen`.
- `docs/release_notes.md`: what it is, the stake, and a table of the files. The README links the release.
- The video's credits count 158 interventions (rendered after entry 166's). This entry's request is the 159th; the master isn't re-rendered for it.

## 169. 2026-11-28 — The GitHub release v1.0

- `scripts/release.sh --create`: https://github.com/Derivative-Work/ration-your-ram/releases/tag/v1.0, "Ration Your RAM v1.0", published 2026-11-28 07:01 UTC with `docs/release_notes.md`.
  - The tag `v1.0` is at `507a649`.
  - The repository is still private, so the release is too until it is made public.
  - 18 min 19 s to stage and upload.
- **16 files,** each the size of its staged copy:
  - the master (322.9 MB), the two Shorts (36.3 and 62.7 MB), three SRTs and four thumbnail PNGs;
  - `inputs-mix.tar` (992.4 MB), `takes-yue2-voice.tar` (845.7 MB), `takes-acestep.tar` (1,967.5 MB), `pictures.tar` (79.6 MB) and `footage.tar` (399.0 MB);
  - `SHA256SUMS`.
  - GitHub's own sha256 digests for the 15 data files all match `SHA256SUMS`.
- **The brief** (rev 190 → 191): M7's row links the release. `docs/brief.md` synced.
- **Not in the release:** the human's Logic project, which this repository doesn't hold; it can be added with `gh release upload v1.0 <file>`. The video's link goes in the README, the release notes and the Shorts' footer after upload.

## 170. 2026-11-28 — The end cards a third as long: 1:04, the video 3:49; the release not yet updated

- User: "hm, the end cards section is way too long -- just cut the duration for everything there to a third of its current duration. if folks want to read it in detail without skimming, they can pause the video".
- `config/credits.json` `pace.scale` 0.3333; `scripts/build_facts.py` `hold()` scales every card's reading time by it, the title's too.
  - The cards: power 12.6 s (was 37.8), disclosure 23.2 (69.5), sources 14.5 (43.5), credits 12.1 (36.4), title 1.3 (4.0). The end card runs 63.7 s (was 191.2).
  - The video runs 228.8 s (5,491 frames; was 356.3).
  - The piano under the cards still fades over the last 5 s.
- **Checked with stills near each card's last frame** (4258, 4815, 5165, 5455, 5485): every line has settled in. The reveals take under 2 s, the last on the disclosure card at 46 frames. The title's links are in by frame 20 of its 31.
- **The master** (CPU: 2 min 10 s, audio 27 s), muxed with the −0.4 dB trim of entry 163:
  - `deliverables/ration_your_ram.mp4`: 5,491 frames, 3:48.8, 244 MB, −16.0 LUFS, −1.1 dBTP.
  - Its audio is the Nov 27d mix at 0 ms lag; the last 6 s fall from −20.7 to −36.7 dBFS.
  - The credits read 160 interventions.
  - The Shorts, their SRTs and the thumbnails don't include the end card and are unchanged.
- **`METADATA.md`:**
  - The file is 3:48.8.
  - The end card's chapters: 2:45 What it took, 2:57 What's generated…, 3:20 Sources, 3:35 Credits, each 10 s or more.
  - The end screen runs from 3:44 over the credits' last 3.7 s and the 1.3 s title card, its elements to be placed clear of the credits' lines.
  - The count is 160.
- **The brief** (rev 191 → 195; `docs/brief.md` synced): about 3:49; the end card 1:04, each card a third of its reading time, with the user's words.
- `docs/release_notes.md`: the video is 3:49.
- **The release is not updated yet.** `scripts/release.sh` re-staged it: only `ration_your_ram.mp4` changed (`ed5501dc…`); the tars are byte-identical to v1.0's.
  - Moving the `v1.0` tag to this commit (a force-push of the tag) and replacing the release's video and `SHA256SUMS` (`gh release upload --clobber`) was refused by the session's permission check as destructive.
  - Left for the user to choose: move v1.0 and replace its video; replace only the video and keep v1.0's tag where it is (`507a649`, the code with the long end card); or publish v1.1 alongside.


## 171. 2026-11-28 — The v1.0 release moved to the 3:49 master

- User, on entry 170's choice: "Yes, move 1.0".
- The tag `v1.0` moved from `507a649` to `194e2cf` (`git tag -f`, `git push -f origin refs/tags/v1.0`), the commit whose code renders the 3:49 master.
- `gh release upload v1.0 release/ration_your_ram.mp4 release/SHA256SUMS --clobber` (70 s): the 3:49 master (255.7 MB, `ed5501dc…`) and the new `SHA256SUMS` replace the 5:56 master and its checksums.
- `gh release edit --notes-file docs/release_notes.md`: the notes say 3:49.
- **Checked:** 16 files, each the size of its staged copy, and GitHub's digests for all 15 data files match `SHA256SUMS`. The other 14 files are unchanged from entry 169; the re-made tars are byte-identical.
- The video's credits read 160 interventions. This entry's choice is the 161st; the master isn't re-rendered for it.

## 172. 2026-11-28 — The video is on YouTube

- User: "YouTube link https://www.youtube.com/watch?v=CSNvI1Ey5gQ". The human uploaded the main video (`deliverables/ration_your_ram.mp4`, 3:48.8).
- The link, as https://youtu.be/CSNvI1Ey5gQ, is now in:
  - the README ("Watch it on YouTube");
  - `docs/release_notes.md`, and the v1.0 release's notes on GitHub (`gh release edit`; only the text changes, the files don't);
  - `METADATA.md`: the Shorts' shared footer, and the checklist item marked done.
- The Shorts are next to upload, with that footer. Not changed: the brief.
