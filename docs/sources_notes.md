# Sources: working notes

How each figure in the video was found, derived and checked, with the production log's references. The public list
of sources, as the creator checked and approved it on Nov 28, 2026, is `docs/sources.md` (production log 160). This
file was `docs/sources.md` until then; it is kept as it stood, apart from this header and the approvals noted below.

## Model license

- **YuE2 weights and the creator carve-out.** `runs/licenses/` (production log 51): the weights' bundled license
  (CC BY-NC 4.0) and the code repository's `MODEL_LICENSE` with the "Individual creator permission" (2026-09-16).
  The two differ; see `runs/licenses/README.md`. Repo: https://github.com/multimodal-art-projection/YuE ·
  weights: https://huggingface.co/m-a-p/YuE2-3B (revision `8f24312f`).

## Stem separation

- **Vocal/instrumental split of the chosen take** (production log 57): python-audio-separator 0.48.0 (MIT, "Copyright (c) 2023 karaokenerds", https://github.com/nomadkaraoke/python-audio-separator, formerly karaokenerds) with `vocals_mel_band_roformer.ckpt`, MelBand RoFormer by Kimberley Jensen, downloaded from UVR's model repository (https://github.com/TRvlvr/model_repo). The file is Jensen's `MelBandRoformer.ckpt` under another name (sha256 `87201f4d31af…`, the same as the LFS hash on https://huggingface.co/KimberleyJSN/melbandroformer). **Weights' licence: MIT**, from that repository's model card (`license: mit`). It has no LICENSE file and no copyright line, and neither Jensen's GitHub repository nor UVR's model repository states a licence. audio-separator's README asks for credit to UVR and its developers. (Checked Nov 27, production log 136.)
- **The instrumental's six stems** (production log 2026-11-27, `runs_aux/stems-instrumental-6s/20261127-095115`): Demucs v4 `htdemucs_6s` (Rouard, Massa, Défossez, "Hybrid Transformers for Music Source Separation", ICASSP 2023) through python-audio-separator. They drive S01's band (`scripts/music_map.py`) and, per the user, are the input for the harmonies (user, Nov 27: "The Demucs output is used as the input for the harmonies"). Code: MIT ("Copyright (c) Meta Platforms, Inc. and affiliates.", https://github.com/facebookresearch/demucs). **Weights' licence: CC BY-NC**, by the maintainer's README (https://github.com/adefossez/demucs, License, at `829d218`): "The 6 source variant of htdemucs was trained only on Meta internal dataset, which likely means CC-NC-BY license is applicable, as it was the case for all models released by FAIR." No licence is given for outputs. The user: "CC NC-BY is sufficient for this project" (Nov 27, production log 139); credit as above. (facebookresearch/demucs's README gives MIT for the code only and says nothing about the weights, `5c90dfd2-34c22ccb.th` from dl.fbaipublicfiles.com; see also https://huggingface.co/adefossez/HTDemucs/discussions/1.)

## Tag numbers (config/song.toml [placeholders], production log 51)

- **828 watts** ("one well-fed machine drawing … watts"): the highest UPS reading over generate on a new-box run with a
  complete UPS log, `runs/new/song_take/20261105-212402/run.json` (`energy_generate.ups.peak_power_w`, 0 failed
  readings). An ACE-Step run (Act 2a); user: "Use the previous generations' numbers". Refresh from the YuE2 song's own
  runs if the user wants it to describe them.
- **174 watts** ("mended on another drawing … watts"): 173.81 W, the GTX 970's GPU peak while running the restoration
  model, `runs_aux/postfilter-970/20261105-050529/run.json` (`energy.gpu_old.peak_power_w`; nvidia-smi only, kepler has
  no UPS).
- **November 2026** ("Prices as of November twenty twenty-six"; production log 138): user, Nov 27: "Make me a version
  of the tag that says "November 2026" so it doesn't keep having to be re-generated as we approach release date". It
  covers every price reading on screen (Nov 27: S26, S31, S40). Was "November 25", the brief's price-card date.
- **Seventy-three takes, fifty-six watt-hours**: Act 2a, the brief's addendum (production log 23–47: 73 takes in
  20 batches; 56.3 Wh over generate). Note: 38 of the 73 were rejected on the page with notes; none was chosen and the
  other 35 were left unmarked, so "seventy-three takes rejected" is the brief's wording, not a count of rejections.

## Prices and claims (from the brief; checked Nov 27, production log 136)

- "The price had climbed six times its low": **sourced** (S26 below): $439 against a lowest-ever $72 on Nov 27, 6.1×.
- "Come back in twenty-thirty": **sourced** (S27 below).
- DDR4 chip spot price "at a tracker high on Nov 16" (S18; the brief's Open lines): **not supported.** DDR4 spot
  prices dipped that week. TrendForce, "[Insights] Memory Spot Price Update: NAND Spot-Contract Price Gap Exceeds 20%
  amid Weak Demand", Nov 18, 2026, https://www.trendforce.com/news/2026/11/18/insights-memory-spot-price-update-nand-spot-contract-price-gap-exceeds-20-amid-weak-demand :
  "The average spot price of the mainstream chips (i.e., DDR4 1Gx8 3200MT/s) slightly decreased by 1.43% from US$44.89
  last week to US$44.25 this week (November 17)." DDR4 is still far above where it started the year: XenoSpectrum,
  Nov 25, 2026, https://xenospectrum.com/en/ddr4-spot-price-down-supply-tight/ : "Even so, it remains about 55.5%
  higher than the $27.857 shown in the Jan. 14 report." S18 shows no number; only the brief's wording needs changing.
- Receipt (Aug 20, 2025) against today's lowest prices: now as of Nov 27 (user, Nov 27: "Use today's prices"), each
  with a link (S31 below). The brief's Nov 25 figures (about $6,200–6,550; $1,154.99; about $771) had none.

## Shot graphics (video/src/data/facts.json, scripts/build_facts.py; production log 71)

- **S29, S31 paid prices and date** ($2,299.99 RTX 5090, $223.26 64GB DDR5-6000 CL30, $389.99 4TB 9100 Pro; 08/20/2025):
  the user's Micro Center receipt, read from the email by `scripts/receipt_render.mjs`. The email stays in `private/`
  (gitignored); the shot uses the redacted image (name, staff names, reference number and barcode, serial numbers,
  card digits and the game voucher blacked out before rendering; the store's remote images never loaded).
- **S31 today's prices** ($5,799.99; $1,049.99; $975, as of Nov 27, 2026): `config/prices.json` `today`. User, Nov 27:
  "Use today's prices" (production log 139; the brief's Nov 25 figures had no links). The "×" column is today ÷ paid
  (2.5×, 4.7×, 2.5×). The card names the three sources.
  - **RTX 5090: $5,799.99**, PCPartPicker: the Asus ROG Astral OC at Asus, in stock, in the new box's parts list
    https://pcpartpicker.com/list/LXtZqd (the user's PDF, Nov 27, 17:20 EST; user, Nov 27: "update S31"; production log
    142). The lowest RTX 5090 price found that day. Before it, S31 used Newegg's $6,499.99 (production log 139), from the
    user's S12 recording (Nov 27): the search https://www.newegg.com/p/pl?d=rtx+5090
    shows the Gigabyte card at $6,499.99 (was $6,599.99), "More options from $6,499.99 - $7,999.00". Tom's Hardware's
    GPU price tracking shows $6,499 the same day (https://www.tomshardware.com/pc-components/gpus/lowest-gpu-prices-tracking;
    its Nov 25 copy, https://web.archive.org/web/20261125234329/https://www.tomshardware.com/pc-components/gpus/lowest-gpu-prices-tracking ,
    had $6,599). Micro Center (Westbury) had no 5090 in stock that day, only RTX PRO 6000s (same recording).
  - **64GB DDR5-6000 CL30: $1,049.99** (KLEVV CRAS V RGB at Amazon), pgrid.app, "Updated 27 Nov 2026",
    https://www.pgrid.app/us/advice/compare-64gb-ddr5-ram : "DDR5-6000 CL30 kits start at $1,049.99." A smaller
    aggregator; some of its listings are eBay. (Tom's Hardware's "DDR5-6000 64GB | $947" is a CL38 kit, so it doesn't
    match the receipt's line.)
  - **4TB 9100 Pro: $975**, best US price (lowest ever $345), Tom's Hardware SSD price tracking, "last updated 27
    November 2026", https://www.tomshardware.com/pc-components/ssds/ssd-price-tracking-2026-lowest-price-on-every-m-2-ssd :
    "Samsung 9100 Pro 4TB | $975 | $345".
- **S18a, YuE2's requirement** ("NVIDIA GPU with BF16 support and 24 GB VRAM"): YuE2's README, Quick start, at
  `1116bea` — https://github.com/multimodal-art-projection/YuE
- **S16, S18a, S36, the GTX 970** (4 GB, 3.5 + 0.5 GB, compute capability 5.2, no bf16): `docs/setup.md`'s machine table
  (nvidia-smi on kepler) and production log 7. The 3.5 + 0.5 GB split: NVIDIA's statement, PC Perspective, Ryan
  Shrout, "NVIDIA Responds to GTX 970 3.5GB Memory Issue", Jan 24, 2015,
  https://pcper.com/2015/01/nvidia-responds-to-gtx-970-3-5gb-memory-issue/ : "The GeForce GTX 970 is equipped with 4GB
  of dedicated graphics memory." … "To optimally manage memory traffic in this configuration, we segment graphics
  memory into a 3.5GB section and a 0.5GB section. The GPU has higher priority access to the 3.5GB section." Also
  bit-tech, Jan 26, 2015, https://bit-tech.net/news/tech/graphics/gtx-970-flaw/1/ (the same sentence, from "an Nvidia
  spokesperson").
- **S27b, Act 2a keys** (20 batches, 73 takes, none chosen; the key asked for and the key each take landed in; every
  section, at the user's word): `runs/new/<section>/*/key_*.json` (`scripts/key_estimate.py`), each run's `config.toml`,
  and `takes.json` for choices (production log 23–47, 72).
- **S10, the 970's memory** (climbing to 3,707 MiB of 4,096; the 3.5 GB line): `runs/old/intro/20261105-105703/`
  `gpu_old.csv` (nvidia-smi, one sample a second; the old box's one finished run).
- **S24, each box's time** (old: the intro, 20.0 s, one take, 165.57 s, 8.3 s per second of music; new: 4 scores in
  88.67 s and 4 takes of 3:23–3:26 in 178.35 s, 0.33 s per second): the run folders' `run.json` (`wall_s`) and the
  takes' lengths (ffprobe). Runs `runs/old/intro/20261105-105703`, `runs/new/song/20261125-101103`,
  `runs/new/song/20261125-144622-render`.
- **S26, a 32GB DDR5-6000 kit** ($72 lowest ever, $439 on Nov 27, 6.1×): `config/prices.json`. Tom's Hardware, Stewart
  Bendle and Zhiye Liu, "The lowest priced RAM in 2026 — price tracking on DDR5 and DDR4 memory of all capacities",
  last updated 27 November 2026,
  https://www.tomshardware.com/gift-guides-seasonal-sales/the-lowest-priced-ram-in-2026-price-tracking-on-ddr5-and-ddr4-memory-of-all-capacities
  (archived: https://web.archive.org/web/20261127185156/https://www.tomshardware.com/gift-guides-seasonal-sales/the-lowest-priced-ram-in-2026-price-tracking-on-ddr5-and-ddr4-memory-of-all-capacities):
  "DDR5-6000 32GB | $439 | $72" (Best U.S. Price | Lowest-Ever U.S. Price). The lowest price of any 32GB DDR5-6000
  kit, as the page says: "We list the lowest price for each available memory kit, regardless of manufacturer". The
  $439 links to a Team Group T-Force Delta RGB DDR5-6000 CL38 at Newegg. The brief's Nov 23 reading isn't archived;
  the page's Nov 16 copy showed $438 | $72. The card is dated Nov 27 and names the tracker (user, Nov 27: "You can put the names of the sources mid-video").
- **S27, the calendar's 2030**: the lyric's year; `config/claims.json` `shortage_until`. The Korea Times, Lee Gyu-lee,
  "SK chairman warns global memory shortage may last through 2030", Mar 17, 2026,
  https://www.koreatimes.co.kr/business/companies/20260317/sk-chair-warns-global-memory-shortage-may-last-through-2030 :
  SK Group chairman Chey Tae-won, "We expect the industry-wide supply shortfall to persist at over 20 percent through
  2030." Also Tom's Hardware, Luke James, "SK Group chairman says memory chip shortage will last until 2030 — wafer
  supply trails demand by 20%", Mar 18, 2026, https://www.tomshardware.com/pc-components/dram/sk-group-chairman-says-memory-chip-shortage-will-last-until-2030 ;
  and SK hynix's CEO to Reuters, via Tom's Hardware, Jul 11, 2026, https://www.tomshardware.com/pc-components/dram/sk-hynix-says-2027-will-be-the-worst-year-for-memory-shortage-forecasts-crunch-to-last-until-2030-ceo-shares-grim-outlook-on-the-day-sk-hynix-gets-listed-on-nasdaq :
  "We still forecast that customer demand will remain higher than our supply capacity even beyond 2030." The corner
  tag reads "Source: SK Group's chairman, via The Korea Times, Mar. 17, 2026". For balance: Acer's CEO has
  said memory makers are hyping 2030 shortage fears (a Tom's Hardware headline; not fetched).
- **S08, the server share of DRAM demand** (57%, "of the DRAM shipped in 2026 goes to data centers"):
  `config/claims.json` `server_dram_share`. Counterpoint Research, Memory Tracker, June 29, 2026,
  https://counterpointresearch.com/en/insights/2026-dram-datacenter-hbm-growth (in Korean): "2026년 D램 출하량의 48%가
  서버용, 9%가 HBM용으로 사용 … 서버용 D램과 HBM 합산 시 전체 D램 출하량의 57%가 데이터 센터 수요에 대응" (48% of 2026's DRAM
  shipments for servers and 9% for HBM; together, 57% go to data centers). In English: TechTimes, Allen Lee, Jul 1,
  2026, https://www.techtimes.com/articles/319284/20260701/more-half-dram-now-goes-data-centers-counterpoint-says.htm :
  "server DRAM accounted for 48% of total DRAM shipments this year and high-bandwidth memory (HBM) for 9% — together
  57%." By revenue the share is 65%. Server DRAM alone (no HBM) would be 48%. Goldman Sachs' forecast ("more than 50%
  of total DRAM demand in 2026 and 2027", via Benzinga, Feb 9, 2026,
  https://finviz.com/news/304723/the-memory-shortage-trade-7-stocks-goldman-says-can-keep-running) is where the
  planning chat's "more than half" came from. The caption's tag reads "Source: Counterpoint Research, Memory Tracker, June
  29, 2026".
- **S27c, the sheet music**: the notes and chord symbols are version A of score 1
  (`runs/new/song/20261125-135443-edit/score-1_seed-435847401/score.abc`, first verse), drawn by
  `video/src/scenes/Sheet.jsx`; the cover's "price" is that file's size (3,530 bytes); the publisher is invented.
- **S40, the tag** (828 W, 174 W): as in "Tag numbers" above, read from the same `run.json` files; each box's build
  price today: `config/prices.json` `builds`, PCPartPicker's totals for the parts lists the user made (Nov 27, 2026;
  their PDFs, `footage/pcpartpicker_2026-11-27/`, text tracked beside them). Named on each card as "PCPartPicker, Nov.
  27, 2026".
  - **The new box: $9,894.12**, https://pcpartpicker.com/list/LXtZqd ("Total: $9894.12"; the same total as in the
    user's S12 recording). User: "the new box is exact". Its graphics card is the Asus ROG Astral OC ($5,799.99, Asus);
    the receipt's, and this machine's (PCI subsystem vendor MSI), is the MSI RTX 5090 Ventus 3X OC. The other parts match
    the receipt. The card says so (user, Nov 27: "Put the note on the new box"): "Priced with an Asus RTX 5090 in place
    of the box's MSI".
  - **The old box: $1,011.69**, https://pcpartpicker.com/list/tBVkbp ("Base Total: $1011.69"; the list's "Total:
    $1001.69" takes off a $10.00 mail-in rebate on the case, not counted here; user, Nov 27: "Remove the rebate from the
    old box"). User: "the old box is a representation only that replaces unavailable or unpriced
    parts with viable equivalents (noting that there is no available replacement for the mobo...)". The CPU, motherboard
    and graphics card are kepler's models (the motherboard has "No Prices Available", so it isn't in the total); the
    memory and SSD stand in for kepler's; the cooler, case and power supply are the list's picks (kepler can't report
    them). The card says so: "Equivalents for parts not sold today; no price for the motherboard".
- **S10 → S11, the newspaper's quote** (user: "Oh put the Sam Altman quote on the newspaper"; production log 105):
  `config/claims.json` `altman_dram`. **Primary source: the video**, Cheeky Pint (John Collison with Sam Altman), "Why
  Sam Altman is against a single superintelligence", Oct 29, 2026, https://youtu.be/iMsUcCYNKqY?t=1762 (approved by the
  user, Nov 27: "Altman source is the linked YouTube video. It's the primary source."; it's the tab in S12). Quoted
  verbatim from its transcript, https://cheekypint.substack.com/p/why-sam-altman-is-against-a-single . The full sentence: "But from a global allocation
  perspective, actually, it’s quite terrible to have everybody have a bunch of the world’s limited supply of DRAM sitting
  in their own computer." The newspaper leaves out "But", marked with an ellipsis. Also reported by Moneywise via Yahoo
  Finance, Oct 31, 2026, https://finance.yahoo.com/technology/ai/articles/quite-terrible-sam-altman-says-184500058.html
  (Tom's Hardware's article, linked in the planning chat, didn't return its text to the fetch tool).
- **S02, the settlement check** ($30.00, "THIRTY AND 00/100"; now a rendered mockup, production log 107):
  `config/claims.json` `gtx970_settlement`. In re: NVIDIA GTX 970 Graphics Chip Litigation, No. 4:15-cv-00760 (N.D.
  Cal.): $30 per GTX 970 to class members with valid claims, no cap; final approval Dec 7, 2016. Tom's Hardware, "GTX
  970 Owners Get $30 From Settlement With Nvidia, Gigabyte, Asus, EVGA",
  https://www.tomshardware.com/news/gtx-970-lawsuit-settlement-nvidia,32358.html ; Game Informer, Jul 29, 2016,
  https://www.gameinformer.com/b/news/archive/2016/07/29/nvidia-will-pay-30-per-customer-in-gtx-970-class-action-settlement.aspx ;
  Top Class Actions, https://topclassactions.com/lawsuit-settlements/closed-settlements/nvidia-gtx-970-graphics-card-class-action-settlement .
  Checked Nov 27 (production log 136):
  - The motion for preliminary approval, Case 4:15-cv-00760-PJH, Document 130, filed 07/25/16,
    https://truthinadvertising.org/wp-content/uploads/2015/10/In-Re-Nvidia-motion-for-pre-app-of-settlement.pdf ,
    p. 10: "Settlement Class Members shall be entitled to a $30 cash payment for each Unit for which a timely Claim is
    submitted and approved by the Administrator."
  - Top Class Actions (Sept 12, 2016): "Nvidia has agreed to pay $30 for each GTX 970 GPU purchased, with no limit on
    the total amount each Class Member can claim." and "UPDATE: On December 7, 2016, the court granted the Nvidia GTX
    970 class action settlement final approval."
  - Game Informer: "The resulting settlement in the class action suit will see $30 paid out to eligible GTX 970
    purchasers."
  - Only Top Class Actions gives the Dec 7 date; the final order itself wasn't reachable (CourtListener refused the
    fetch). Tom's Hardware's article body didn't load. The rest of the check is invented and says nothing
  further: a descriptive payer ("GTX 970 SETTLEMENT FUND", not the administrator's name), an anonymous payee, no date,
  check number, bank, routing or account numbers, and no real signature. The amount is confirmed by the user (Nov 27:
  "$30 is correct"); the user will review these sources with the rest.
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
  for AI infrastructure, Reuters reports that memory giant Samsung has hiked prices 60 percent since September, citing
  two persons familiar with the matter." (checked Nov 27). So a
  shortage was under way by mid-November 2025, with prices climbing since September; "the fall of 2025" covers both.
  It doesn't date the start of the shortage itself. **Approved by the user, Nov 28 ("Everything checked").** If Act 3 goes, the tag's 174 W
  line goes with it.

- **S10, the 970's terminal** ("no new output for 1:27"): the run's own `terminal.cast` (`runs/old/intro/20261105-105703`), typeset by `scripts/cast_json.py` → `video/src/data/cast_s10.json`; the silence is the longest gap between its timestamps (74.08 s → 161.07 s, during the DiT diffusion). The recording has no progress bar.
- **S24, the batch terminal**: `runs/new/song/20261125-144622-render/terminal.cast` (the run S05 shows), `video/src/data/cast_take.json`.
- **S27a, the review page**: a read-only capture of the real page (`scripts/review_capture.mjs`, `assets/gen/review/20261126-085701/`, takes.json unchanged) → `scripts/build_review_strip.py` → `video/public/gen/review_act2a.png`, `video/src/data/review_act2a.json` (73 ACE-Step takes, 38 rejected with the user's notes). The snatches under the line are the takes centred on screen, from their middles.
- **END, the totals and counts**: `facts.json` `endcard` from `takes.json` and the run folders (the disclosure's take and score counts) and `log/human_interventions.md` (the credits' count of interventions, one per entry). The logs' entry titles left the video on Nov 27 (user: "let's drop the logs from the video"; production log 143).
- **END, the power slide** (production log 143): `facts.json` `endcard.power`, from every logged run's `run.json` under `runs/`, `runs_bringup/` and `runs_aux/` (not the dry runs or the harness tests), grouped by what each run was for (`scripts/build_facts.py` `_power_row`). Energy over each run is the new box at the wall (its UPS, which covers the new box only: `docs/setup.md`) plus the old box's GPU (nvidia-smi; the old box has no UPS or wattmeter), so the old box's CPU and the rest of it aren't counted; time is wall-clock. Runs not logged (the Remotion renders and the transcription, on the new box's CPU) aren't in it.
  - **BTU:** EIA, "Units and calculators explained: British thermal units (Btu)", https://www.eia.gov/energyexplained/units-and-calculators/british-thermal-units.php , table of sample conversion factors: "Electricity: 1 kilowatthour=3,412 Btu" (no page date; EIA recalculates its factors yearly in the Monthly Energy Review's Appendix A).
  - **Wind energy:** the creator's framing of their own electricity (user, Nov 27: "Frame the energy total as something like \"[x] kWh of wind energy = [y] BTU not heated via natural gas\""). "Not heated via natural gas": a computer's electricity ends up as heat in the room, so each kWh is 3,412 BTU of heat that a gas furnace didn't make (S39's joke).
- **END, the disclosure: Tuna Fish's training data** (production log 157): Tuna Fish, the creator's harmonizer (the harmonies in the mix), was trained on the new box. Its README (user, Nov 27): "The model is trained on these datasets, all under CC BY 4.0. Cite each as its record asks", the four below, "and on [the creator's] recordings in `data/voice`". Each dataset's Zenodo record, read Nov 27 through Zenodo's API, gives its licence and what to cite. Three of the four records say CC BY-NC 4.0, not the README's CC BY 4.0; the card and this file give each record's own licence.
  - **VocalSet v1.2**, CC BY 4.0: Julia Wilkins, Prem Seetharaman, Alison Wahl and Bryan Pardo (2018), "VocalSet: A Singing Voice Dataset", version 1.2, Zenodo, https://doi.org/10.5281/zenodo.1442513 ("please cite accordingly"; the record names no paper, so the record itself).
  - **Choral Singing Dataset**, CC BY-NC 4.0: https://zenodo.org/records/2649950 . The record asks for its paper: Cuesta, H., Gómez, E., Martorell, A. and Loáiciga, F. (2018), "Analysis of Intonation in Unison Choir Singing", Proceedings of the 15th International Conference on Music Perception and Cognition.
  - **ESMUC Choir Dataset**, CC BY-NC 4.0: https://zenodo.org/records/5848990 . Released with Helena Cuesta (2022), "Data-driven Pitch Content Description of Choral Singing Recordings", PhD thesis, Universitat Pompeu Fabra, Barcelona.
  - **Cantoría Dataset**, CC BY-NC 4.0: https://zenodo.org/records/5878677 . The record: the same thesis "should be cited when using the dataset" (https://zenodo.org/record/6389642).
  - Tuna Fish wasn't trained in this project, so its training energy isn't on the power slide (user: "I don't have the numbers for Tuna Fish, unfortunately, so they will have to be left out").
- **S11, S14, the ration book's stamps** (8 × 512 MB = 4 GB: 7 fast, 1 slow): `facts.json` `gtx970` (from `docs/setup.md`); the props are in `deliverables/props_2026-11-26/`.

## Generators' licences (checked Nov 27, production log 136)

- **ACE-Step 1.5** (Act 2a, the old box's runs): code MIT ("Copyright (c) 2026 ACEStep",
  https://github.com/ace-step/ACE-Step-1.5); weights tagged MIT on Hugging Face. On outputs, the model card
  (https://huggingface.co/ACE-Step/Ace-Step1.5): "ACE-Step v1.5 is designed for creators. You can strictly use the
  generated music for commercial purposes." The README asks users to "clearly disclose AI involvement".
- **Qwen3-TTS** (the announcer): `Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign` and `-Base`, Apache 2.0 (model cards' metadata;
  code: https://github.com/QwenLM/Qwen3-TTS, "Copyright 2026 Alibaba Cloud"). Apache 2.0 says nothing about outputs.
  Qwen3-TTS Technical Report, arXiv:2601.15621.

## Generated stills

- **FLUX.2 [dev]** (S05's cabinet, `assets/gen/stills/monitor_cabinet/`, the user's pick 1103; the V shots' keyframes,
  `assets/gen/stills/kf_*`): the FLUX Non-Commercial License v2.1,
  https://huggingface.co/black-forest-labs/FLUX.2-dev/blob/main/LICENSE.md . §2(d): "We claim no ownership rights in
  and to the Outputs." … "You may use Output for any purpose (including for commercial purposes), except as expressly
  prohibited herein." and "You may not use the Output to train, fine-tune, or distill a model that is competitive with
  a FLUX Model." §2(e) asks that Output "includes disclosure (or other indication) that the Output was generated or
  modified using artificial intelligence technologies to the extent required under applicable law" (the V and R stamps
  and the end card's disclosure). §4(a) bars using the model, or "any data produced by the FLUX Model", "for any
  commercial or production purposes"; this series is non-commercial (CC BY-NC-SA). No attribution is required for
  outputs.
- **LTX-2.3** (the V shots' clips, `scripts/clips.py`; `ltx-2.3-22b-dev` fp8 via ComfyUI): the LTX-2 Community License
  Agreement (Jan 5, 2026), https://huggingface.co/Lightricks/LTX-2.3 , text
  https://raw.githubusercontent.com/Lightricks/LTX-2/main/LICENSE-2 . Free for any purpose below $10,000,000 annual
  revenue. §5: "Except as set forth herein, Licensor claims no rights in the Output you generate using LTX-2." Its use
  restrictions (Attachment A, item 5) bar placing generated content "in any context ... without expressly and
  intelligibly disclaiming that the information and/or content is machine generated": every V shot carries its
  GENERATED stamp, and the end card states that the newsreel is generated. No attribution is required for outputs.

## Analysis

- **M2, YuE2's decoder round trip** (production log 77; not on screen yet): clean audio = ten Slakh2100 test excerpts
  (Manilow et al., WASPAA 2019; CC BY 4.0) from music-deslop's M0 diagnostic; metrics = music-deslop's
  `postfilter/eval/metrics.py`; results `analysis/m2/<stamp>/results.json`. If any of it goes on screen (S33), credit
  Slakh2100: CC BY 4.0, https://zenodo.org/records/4599666 (DOI 10.5281/zenodo.4599666); E. Manilow, G. Wichern,
  P. Seetharaman, J. Le Roux, "Cutting Music Source Separation Some Slakh: A Dataset to Study the Impact of Training
  Data Quality and Quantity", Proc. IEEE WASPAA 2019, pp. 45–49, https://doi.org/10.1109/WASPAA.2019.8937170 .
