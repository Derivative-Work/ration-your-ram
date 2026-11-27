# Sources (draft)

Claude Code drafts this file; the user approves each entry (brief, Inputs). Every sung or on-screen number needs an
entry with where it came from. Entries marked **needs link** have no URL in the repo yet.

## Model license

- **YuE2 weights and the creator carve-out.** `runs/licenses/` (production log 51): the weights' bundled license
  (CC BY-NC 4.0) and the code repository's `MODEL_LICENSE` with the "Individual creator permission" (2026-09-16).
  The two differ; see `runs/licenses/README.md`. Repo: https://github.com/multimodal-art-projection/YuE ·
  weights: https://huggingface.co/m-a-p/YuE2-3B (revision `8f24312f`).

## Stem separation

- **Vocal/instrumental split of the chosen take** (production log 57): python-audio-separator 0.48.0 (MIT, https://github.com/karaokenerds/python-audio-separator) with `vocals_mel_band_roformer.ckpt`, MelBand RoFormer by Kimberley Jensen, downloaded from UVR's model repository (https://github.com/TRvlvr/model_repo). **License of the model weights: needs checking** (not stated in what was downloaded).

## Tag numbers (config/song.toml [placeholders], production log 51)

- **828 watts** ("one well-fed machine drawing … watts"): the highest UPS reading over generate on a new-box run with a
  complete UPS log, `runs/new/song_take/20261105-212402/run.json` (`energy_generate.ups.peak_power_w`, 0 failed
  readings). An ACE-Step run (Act 2a); user: "Use the previous generations' numbers". Refresh from the YuE2 song's own
  runs if the user wants it to describe them.
- **174 watts** ("mended on another drawing … watts"): 173.81 W, the GTX 970's GPU peak while running the restoration
  model, `runs_aux/postfilter-970/20261105-050529/run.json` (`energy.gpu_old.peak_power_w`; nvidia-smi only, kepler has
  no UPS).
- **November 25** ("Prices as of …"): the date of the brief's price cards ("As of Nov 25", S31). The brief says to
  recapture prices on the price-card date.
- **Seventy-three takes, fifty-six watt-hours**: Act 2a, the brief's addendum (production log 23–47: 73 takes in
  20 batches; 56.3 Wh over generate). Note: 38 of the 73 were rejected on the page with notes; none was chosen and the
  other 35 were left unmarked, so "seventy-three takes rejected" is the brief's wording, not a count of rejections.

## Prices and claims (from the brief; **needs link**)

- "The price had climbed six times its low": a Nov 23 tracker, 32GB DDR5-6000 at $439 against a historical low of $72.
  Recheck before release.
- "Come back in twenty-thirty": waits on a source.
- DDR4 chip spot price at a tracker high on Nov 16 (S18).
- Receipt (Aug 20, 2025) against today's lowest prices, as of Nov 25: RTX 5090 $2,299.99 paid, about $6,200–6,550 now;
  64GB DDR5-6000 CL30 $223.26 paid, $1,154.99 now; 4TB 9100 Pro $389.99 paid, about $771 now (S31).

## Shot graphics (video/src/data/facts.json, scripts/build_facts.py; production log 71)

- **S29, S31 paid prices and date** ($2,299.99 RTX 5090, $223.26 64GB DDR5-6000 CL30, $389.99 4TB 9100 Pro; 08/20/2025):
  the user's Micro Center receipt, read from the email by `scripts/receipt_render.mjs`. The email stays in `private/`
  (gitignored); the shot uses the redacted image (name, staff names, reference number and barcode, serial numbers,
  card digits and the game voucher blacked out before rendering; the store's remote images never loaded).
- **S31 today's prices** (about $6,200–6,550; $1,154.99; about $771, as of Nov 25, 2026): `config/prices.json`, from the
  brief's S31 row. **Needs links**, recaptured on the price-card date. The "×" column is today ÷ paid.
- **S18a, YuE2's requirement** ("NVIDIA GPU with BF16 support and 24 GB VRAM"): YuE2's README, Quick start, at
  `1116bea` — https://github.com/multimodal-art-projection/YuE
- **S16, S18a, S36, the GTX 970** (4 GB, 3.5 + 0.5 GB, compute capability 5.2, no bf16): `docs/setup.md`'s machine table
  (nvidia-smi on kepler) and production log 7. **The 3.5 + 0.5 GB split needs a link.**
- **S27b, Act 2a keys** (20 batches, 73 takes, none chosen; the key asked for and the key each take landed in; every
  section, at the user's word): `runs/new/<section>/*/key_*.json` (`scripts/key_estimate.py`), each run's `config.toml`,
  and `takes.json` for choices (production log 23–47, 72).
- **S10, the 970's memory** (climbing to 3,707 MiB of 4,096; the 3.5 GB line): `runs/old/intro/20261105-105703/`
  `gpu_old.csv` (nvidia-smi, one sample a second; the old box's one finished run).
- **S24, each box's time** (old: the intro, 20.0 s, one take, 165.57 s, 8.3 s per second of music; new: 4 scores in
  88.67 s and 4 takes of 3:23–3:26 in 178.35 s, 0.33 s per second): the run folders' `run.json` (`wall_s`) and the
  takes' lengths (ffprobe). Runs `runs/old/intro/20261105-105703`, `runs/new/song/20261125-101103`,
  `runs/new/song/20261125-144622-render`.
- **S26, a 32GB DDR5-6000 kit** ($72 low, $439 on Nov 23, 6.1×): `config/prices.json`, from the brief. **Needs link.**
- **S27, the calendar's 2030**: the lyric's year; `config/claims.json` `shortage_until`, **waits on a source** (shown
  as "SOURCE TO COME").
- **S08, the server share of DRAM demand**: `config/claims.json` `server_dram_share`, **needs a source** (shown as
  "SOURCE TO COME").
- **S27c, the sheet music**: the notes and chord symbols are version A of score 1
  (`runs/new/song/20261125-135443-edit/score-1_seed-435847401/score.abc`, first verse), drawn by
  `video/src/scenes/Sheet.jsx`; the cover's "price" is that file's size (3,530 bytes); the publisher is invented.
- **S40, the tag** (828 W, 174 W): as in "Tag numbers" above, read from the same `run.json` files; each box's build
  price today: `config/prices.json` `builds`, **for the user to fill** (shown as "PRICE TO COME").
- **S10 → S11, the newspaper's quote** (user: "Oh put the Sam Altman quote on the newspaper"; production log 105):
  `config/claims.json` `altman_dram`, verbatim from the transcript of Cheeky Pint (John Collison with Sam Altman), "Why
  Sam Altman is against a single superintelligence", Oct 29, 2026, https://cheekypint.substack.com/p/why-sam-altman-is-against-a-single
  (video: https://www.youtube.com/watch?v=iMsUcCYNKqY&t=1747s). The full sentence: "But from a global allocation
  perspective, actually, it’s quite terrible to have everybody have a bunch of the world’s limited supply of DRAM sitting
  in their own computer." The newspaper leaves out "But", marked with an ellipsis. Also reported by Moneywise via Yahoo
  Finance, Oct 31, 2026, https://finance.yahoo.com/technology/ai/articles/quite-terrible-sam-altman-says-184500058.html
  (Tom's Hardware's article, linked in the planning chat, didn't return its text to the fetch tool). **Needs the user's
  approval**, like every source.
- **S02, the settlement check** ($30.00, "THIRTY AND 00/100"; now a rendered mockup, production log 107):
  `config/claims.json` `gtx970_settlement`. In re: NVIDIA GTX 970 Graphics Chip Litigation, No. 4:15-cv-00760 (N.D.
  Cal.): $30 per GTX 970 to class members with valid claims, no cap; final approval Dec 7, 2016. Tom's Hardware, "GTX
  970 Owners Get $30 From Settlement With Nvidia, Gigabyte, Asus, EVGA",
  https://www.tomshardware.com/news/gtx-970-lawsuit-settlement-nvidia,32358.html ; Game Informer, Jul 29, 2016,
  https://www.gameinformer.com/b/news/archive/2016/07/29/nvidia-will-pay-30-per-customer-in-gtx-970-class-action-settlement.aspx ;
  Top Class Actions, https://topclassactions.com/lawsuit-settlements/closed-settlements/nvidia-gtx-970-graphics-card-class-action-settlement .
  From the search results' summaries; the pages weren't fetched. The rest of the check is invented and says nothing
  further: a descriptive payer ("GTX 970 SETTLEMENT FUND", not the administrator's name), an anonymous payee, no date,
  check number, bank, routing or account numbers, and no real signature. **Needs the user's approval.**
- **S15, the box** ("GTX 970", "4GB"): a mockup with the model's name and `facts.json` `gtx970.total_gb`; no maker's
  name, logo or trade dress.
- **S18, the sticks** ("DDR4", "DDR3", "DDR5" labels): the memory generation only, as on the printable models; no brand
  or capacity.
- **S38, the hoarder's ration books** ("BOOK n OF 24", "4 GB", 512 MB stamps): `facts.json` `newbox_memory`, by
  `scripts/build_facts.py`. RAM 64 GB is the receipt's line ("64GB DDR5-6000 CL30"); the graphics card's 32 GB is from
  `docs/setup.md` ("RTX 5090, 32 GB"). One book holds the GTX 970's 4 GB (`gtx970`), so 96 GB makes 24 books; the
  props are in `deliverables/props_hoard_2026-11-26/` (production log 102).
- **S38's insert, the 5090's memory bar**: the song render's peak, 10,292 MiB (`runs/new/song/20261125-144622-render`,
  production log 56: GPU (new) peak memory over generate). Not built yet.
- **The tag without Act 3, "Supplies have been limited since the fall of twenty twenty-five"** (`config/song.toml`
  `SINCE`, voice-over run `runs/new/vo_tag/20261126-155732`, production log 98): The Register, 14 Nov 2025, "Memory
  boom-bust cycle booms again as Samsung reportedly jacks memory prices 60%",
  https://www.theregister.com/2025/11/14/samsung_price_jump/ : "Amid a shortage broadly attributed to a surge in demand
  for AI infrastructure, Reuters reports that memory giant Samsung has hiked prices 60 percent since September". So a
  shortage was under way by mid-November 2025, with prices climbing since September; "the fall of 2025" covers both.
  It doesn't date the start of the shortage itself. **Needs the user's approval.** If Act 3 goes, the tag's 174 W
  line goes with it.

- **S10, the 970's terminal** ("no new output for 1:27"): the run's own `terminal.cast` (`runs/old/intro/20261105-105703`), typeset by `scripts/cast_json.py` → `video/src/data/cast_s10.json`; the silence is the longest gap between its timestamps (74.08 s → 161.07 s, during the DiT diffusion). The recording has no progress bar.
- **S24, the batch terminal**: `runs/new/song/20261125-144622-render/terminal.cast` (the run S05 shows), `video/src/data/cast_take.json`.
- **S27a, the review page**: a read-only capture of the real page (`scripts/review_capture.mjs`, `assets/gen/review/20261126-085701/`, takes.json unchanged) → `scripts/build_review_strip.py` → `video/public/gen/review_act2a.png`, `video/src/data/review_act2a.json` (73 ACE-Step takes, 38 rejected with the user's notes). The snatches under the line are the takes centred on screen, from their middles.
- **END, the totals and counts**: `facts.json` `endcard` from the run folders' `run.json` (wall time; GPU energy over each worker run; Act 2a's 56.3 Wh during generation, as the brief's addendum), `takes.json` and the run folders (103 takes, 6 scores), and the production log's entry titles.
- **S11, S14, the ration book's stamps** (8 × 512 MB = 4 GB: 7 fast, 1 slow): `facts.json` `gtx970` (from `docs/setup.md`); the props are in `deliverables/props_2026-11-26/`.

## Generated stills

- **FLUX.2 [dev]** (S05's cabinet, `assets/gen/stills/monitor_cabinet/`, the user's pick 1103; the V shots' keyframes,
  `assets/gen/stills/kf_*`): its license terms for outputs **need checking** and a line here, as for YuE2.
- **LTX-2.3** (the V shots' clips, `scripts/clips.py`, once the user picks keyframes): its license terms for outputs
  **need checking** too.

## Analysis

- **M2, YuE2's decoder round trip** (production log 77; not on screen yet): clean audio = ten Slakh2100 test excerpts
  (Manilow et al., WASPAA 2019; CC BY 4.0) from music-deslop's M0 diagnostic; metrics = music-deslop's
  `postfilter/eval/metrics.py`; results `analysis/m2/<stamp>/results.json`. If any of it goes on screen (S33), Slakh2100
  needs a credit line here with its link.
