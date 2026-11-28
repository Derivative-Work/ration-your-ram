# Ration Your RAM: Shot List and Production Brief

Nov 4, 2026 · @Albert Armea

## Overview

A cheerful 1940s home-front jingle telling ordinary people to ration their memory because the chips are needed for "the war effort": the AI buildout. The song is generated locally, on camera, on two real machines, and the video is cut as a wartime newsreel. A companion brief, **SOLD OUT: Shot List and Production Brief**, covers the K-pop version with the same section layout so the two can be compared side by side.

**Two acts**

- **Act 1, the old box** (12-year-old Intel workstation, 32 GB DDR4, GTX 970). It can't meet YuE2's requirements at all, and is turned away at the door (S18a–S18b). Its ACE-Step bring-up, six patches to sing one intro, is in the logs but not in the video: the interlude that showed it was cut on Nov 25.
- **Act 2, the new box** (Ryzen 9 9950X3D, 64 GB DDR5, RTX 5090, built before the shortage peaked), in two parts. **2a, the first model:** ACE-Step made 73 takes and none were usable. **2b, the sheet music arrives:** YuE2 writes the score first, the user approves it, and the full band arrives with the UPS at overload.
- **Act 3, the old box's turn, was cut on Nov 26.** M2 chose branch A, the mender, and the restoration model was retrained for YuE2's decoder three ways (production log 79–96). By the user's listen none beat the released model, whose change is too subtle to survive streaming or ordinary speakers. Verse 4A, its shots and the tag's 970 line came out; the song runs from the bridge straight into the final chorus.

**Deliverables**

- A 4:3 master at 1440 × 1080 (user, Nov 27: "I want a 4:3 1080p video"), about 3:49 with the end card (the song runs 2:45 since the Act 3 cut).
- Two 9:16 Shorts: the first chorus (20 s) and the bridge into the tag (44 s) (see Bookends).
- A captions file matching the master as sung.
- A sources file listing every on-screen number with its origin.

**Division of labor.** Claude Code drives the generators (YuE2 for the song and Qwen3-TTS for the announcer on the new box; ACE-Step on the old box), logs every run and serves a review page. The user approves every score and chooses every take in that page, mixes the master, films the real footage and approves the sources. Claude Code then builds the Remotion graphics, the timing map and the assembly from the user's mix, the chosen takes and the logs.

## Production rules, content guardrails and logging

The old box's struggle is the honesty of the piece, so nothing about it may be staged.

**Generation rules**

- **Same song config; each box runs the best model it can.** One shared config holds the style prompt, lyrics and settings, and is shown on screen once. The old box runs ACE-Step: 2B SFT with the 0.6B language model and six fp16 patches, which replaced 2B turbo at M0 after the stock setup failed (production log 5–19). The new box ran ACE-Step XL SFT with the 4B language model through Act 2a (production log 23–47), and now runs YuE2 (production log 49). The song is take 4 of version A of the whole-song batch's score 1 (production log 52–56). YuE2 needs a 24 GB GPU with BF16, which the 970 can't meet; that requirement is shown on screen, not tested by forcing a run.
- **Old box: one run per section, first output only,** failures included. Claude Code records what happens and does not retry, lower settings or work around an error there unless the user says so. Never trigger an error with settings nobody would use.
- **New box, YuE2: score first, then audio.** Claude Code generates a batch of scores per section or song (start with 4 seeds) and stops. The user approves a score in the review page before any audio is rendered from it, then chooses among the rendered takes. Claude Code never approves a score or picks a take itself.
- **Score edits are disclosed.** YuE2 has no key or length input, so the approved score may need editing. Version A of score 1 is one: at the user's request, the spoken parts were taken out, the voice was asked to be one solo voice, and the tag's instrumental bed was shortened, with every sung bar kept. Claude Code makes a score edit only when the user asks, keeps the original and the edited score side by side, and the user approves the edit before it is rendered. The end card says so.
- **The announcer is a voice-over.** The intro and tag are spoken by a voice designed from a written description in Qwen3-TTS (no real person's voice), the tag cloned from the chosen intro so the two match. The user chooses the takes in the review page and mixes them over YuE2's fanfare and tag bed.
- **The script follows the real results** (M0 for the old box, M2 for Act 3). If a result differs from the shot list's assumption, the affected shots change, not the footage.

**Content guardrails**

- No real company logos, retailer pages or product renders in generated footage. Real company names appear in the end card with sources, and as source names on the shots that cite them (user, Nov 27: "You can put the names of the sources mid-video"). The one real quote, Sam Altman's, appears verbatim on the S10 → S11 newspaper with his name, the show and the date, and its source is in the end card. The exception is S12, the user's own screen recording of the video's real sources, shown as they were: the new box's build and its price, the retailers' listings, a RAM price history, and the interview the Altman quote comes from, playing with its captions. A pointer is drawn on the tabs' close buttons (they were closed from the keyboard).
- Generated shots carry the "GENERATED LOCALLY" censor stamp. Rendered shots carry its twin, "RENDERED LOCALLY". Real footage carries neither.
- Every on-screen number (price, wattage, days, percentage) comes from a log or a cited source. No estimates.
- The 5090's build date is shown on screen; the bridge owns the hardware rather than hiding it.

**Logging**

- **Claude Code** starts `nvidia-smi --query-gpu=timestamp,utilization.gpu,memory.used,power.draw --format=csv -l 1` on each box for every generation and the whole training run, and stops it afterwards.
- **The user** photographs or films the wall wattmeter for each box at peak.
- **The user** films the UPS display during the 5090's generation.
- **The user** records OBS captures, with an OS clock overlay, of Claude Code's terminal for every generation and of the review page.

## Inputs, pipeline and timing map

**Inputs the user supplies**

**Generation harness (built by Claude Code)**

- **Machines.** One Claude Code session runs on the new box and drives the old box over SSH, so one log covers both. The old box keeps ACE-Step with PyTorch 2.14 and CUDA 12.6, the last release with prebuilt Maxwell support. The new box runs YuE2 with a current build; ACE-Step is no longer installed there.
- **Run folders.** Every generation writes a folder holding the audio, the exact config, seed and model, start and end times, and the matching slice of the `nvidia-smi` CSV. YuE2 runs also keep their score and settings (its saved artifacts).
- **Review page.** A local web page Claude Code serves on the new box, with two stages for YuE2. **Score stage:** each score rendered as sheet music with its chord symbols and a plain-synth preview; the user approves, rejects, or asks for an edit with a note. **Take stage:** each take rendered from an approved score, with a player, a waveform, its seed, generation time and energy; the user chooses, rejects or asks for more. Choices save to `takes.json`, which Claude Code reads before doing anything downstream. Old-box sections appear locked and labeled "first output." Generated newsreel clips are chosen in the same page.
- **License.** Save the YuE2 license text, including the carve-out for generated content, alongside the run folders, and list it in the sources file.
- **On camera.** Claude Code's terminal launching each run is the screen shown in the generation shots, and the review page appears in Act 2 and the end card.

**Inputs**

| Input | From | Used for |
| --- | --- | --- |
| Chosen takes and `takes.json` | Claude Code, with the user's choices | The master |
| The mix and its stems (Instrumental, Sung, Sung harmonies, Ooohs, Spoken, UPS beep) | The user, from the chosen take's stems and the chosen voice-overs | The master's audio; timing frozen Nov 25 (203.4 s); Verse 4A cut Nov 26 (165.1 s); harmonies and oohs added Nov 27 (Demucs's output is the harmonies' input; the creator's harmonizer model, Tuna Fish, makes them); the tag re-voiced Nov 27 to say "November twenty twenty-six"; the UPS's alarm added Nov 27 as its own stem, from S32's camera audio |
| Voice-overs for the intro and tag (Qwen3-TTS) | Claude Code, chosen by the user | The announcer |
| Old-box output, exactly as generated | Claude Code | Not in the video since the Act 1 interlude was cut (Nov 25); kept in the run folders |
| Run folders and `nvidia-smi` CSVs | Claude Code | Gauges, counters and end-card totals |
| Generated newsreel clips (Wan 2.2 or LTX-2.3 on the new box) | Claude Code, chosen by the user | **V** shots |
| OBS captures of the terminal and the review page | User | **S** shots |
| Camera footage of machines, props and the UPS; wattmeter readings | User | **C** shots and totals |
| Sources file: prices, dates and claims with links | Claude Code drafts, user approves | Price cards and the end card |

**Source key:** **G** Remotion graphics, **S** real screen capture, **C** real camera footage, **V** generated video (stamped), **R** Blender render (stamped), **A** audio event.

**Pipeline**

1. Set up YuE2 on the new box with the two-stage review page, and Qwen3-TTS for the announcer. The old box keeps ACE-Step as it stood after M0; none of its output is in the video.
2. Generate YuE2 scores on the new box; wait for the user's approvals; render takes from approved scores; wait for the user's choices in `takes.json`.
3. Package the chosen take's stems and voice-overs; the user mixes the master. The round-trip check on YuE2's decoder (M2) and the restoration retraining ran for Act 3, which was cut on Nov 26; the master is the user's mix with Verse 4A cut.
4. Transcribe the final master and diff it against the lyrics below. Captions follow the master as sung; log any differences.
5. Build the timing map: each lyric cue in the shot list resolves to a frame range on the master.
6. Build the **G** scenes in Remotion, reading every number from the CSVs, run folders and sources file, never hard-coded.
7. Assemble **S**, **C** and **V** footage against the timing map, then apply the newsreel grade to the whole cut.
8. Render the 4:3 master (1440 × 1080) and the two 9:16 Shorts.

**Timing note.** The music starts on frame 0 and plays straight through: the user's mix, its timing frozen on Nov 25 (203.4 s), then Verse 4A cut on Nov 26 (bars 109–141, 38.3 s), leaving 165.1 s. The opening shots play over the intro's 10.7 s fanfare. Every lyric cue resolves on the mix (`scripts/build_timeline.py` → `video/src/data/timeline.json`); the end card holds each card for a third of its reading time (1:04), so the video runs 3:49.

## Visual system: the newsreel look

- **Frame:** 4:3 at 1440 × 1080, the whole frame with no pillarbox (Nov 27), with a thin rounded-corner gate.
- **Grade, applied to everything:** black-and-white for Act 1. Act 2 switches to faded two-strip Technicolor when the full band arrives, as if the new box can afford color, and holds it to the end (Act 3, which returned to black-and-white, was cut on Nov 26). Film grain, slight gate weave (in whole pixels, so text doesn't flicker; Nov 27) and occasional dust on all of it, so real and generated footage sit together.
- **Type:** a condensed poster sans for headlines (all caps) and a typewriter face for data, logs and captions. No modern UI fonts on graphics.
- **Graphics style:** flat two-tone poster art: bold shapes, halftone dots and strong diagonals, in cream, black, ration-book buff and a single red. Gauges and counters are drawn as period instruments (dial needles, thermometers, mechanical counters), fed from the logs.
- **Censor stamp:** a red, slightly rotated round rubber stamp after the period "Passed by Censor" stamps: "GENERATED LOCALLY" in circular lettering around a seal of a GPU chip (its die, pins and cores), in the top-right of every **V** shot, held for the whole shot. Its twin, "RENDERED LOCALLY" around a seal of Blender's default cube, triangulated, sits on every rendered (R) shot while the render is on screen.
- **Captions:** lower third, typewriter face, cream on a black bar, as in a newsreel subtitle. Burned in for the sung lines only: the announcer's spoken intro and tag aren't captioned on screen, though they stay in the captions file.
- **Real screens:** OBS captures are shown inside a period monitor frame drawn in Remotion and graded with the rest, but never re-created: the text on them must stay the real text. Each box has its own cabinet, both the user's picks: the new box's screens (S05, S27a) on one set, the old box's (S10, S18b) on another, with heavier CRT wear (a ghost image, rows slipping sideways, a rolling hum bar, flicker, snow), so the two can't be confused.

## Lyrics with section tags

Updated Nov 25 for YuE2: the old box is DDR4, Verse 2 gains the requirements couplet, and a sheet-music half-verse (Verse 3b) comes before the bridge. Updated Nov 26: Verse 4 went with Act 3 (take 4 sings Verse 4A; the mix drops it), and the tag lost its 970 line and gained "Supplies have been limited since…" (the chosen voice-over is take 3 of `runs/new/vo_tag/20261126-155732`). The intro and tag are spoken voice-overs (Qwen3-TTS) laid over YuE2's instrumental fanfare and tag bed. Bracketed placeholders are filled from the logs and the sources file. Lines are written with even syllable counts, since YuE2 sets melody to syllables in its score. YuE2 sings only the verses and choruses, without the box notes.

```
[Intro — announcer, spoken over a brass fanfare]   (voice-over: Qwen3-TTS, over YuE2's fanfare)
Attention, home builders! Your memory is needed at the front.

[Verse 1]   (new box, YuE2)
The foundries work the whole night through, the fabs have gone to war,
They're stacking memory to the sky for servers by the score.
So Mother's patching up the case and Father's dusting fans,
We'll all make do with what we've got — it's part of someone's plans.

[Chorus]   (new box)
Ration your RAM, darling, ration your RAM,
Close all your tabs like a good citizen can.
The server needs it more than you —
Who's it serving? No one knew —
So ration your RAM, darling, ration your RAM.

[Verse 2 — the old card]   (new box)
My card was sold with four whole gigs, a promise on the box,
But half a gig ran slow as tar — I learned to count my blocks.
My CPU's twelve winters old, it's never asked for more,
It hums along on DDR4 like it's 1944.
The new tune came with a ration card — "Twenty-four gigs or more" —
And Grandpa's got three and a half; they stopped him at the door.

[Verse 3 — the shop]   (new box)
I went down to the corner shop to buy a single stick,
The price had climbed six times its low, the shelves were bare and slick.
The clerk just tipped his hat at me and said, "Now don't you fret,
Come back in twenty-thirty, son, they haven't sold out yet."

[Verse 3b — the sheet music]   (new box)
The first band played it seventy times and never found the key,
Then the new one wrote the music down and sang it back to me.

[Bridge — the lucky neighbor]   (new box: full band arrives)
Now I've a cellar full of chips, I stocked it 'fore the rush,
Thirty-two gigs on the card alone — I keep it hush-hush.
It's worth more now than what I paid, just sitting in the case,
So I'm singing you this rationing song from a well-stocked place.

[Verse 4 — cut Nov 26 with Act 3]   (take 4 sings Verse 4A; the mix drops bars 109–141)

[Final Chorus]   (new box)
Ration your RAM, darling, ration your RAM,
I've got plenty, but I'm doing the best that I can.
The server needs it more than you,
And my machine is helping too —
So ration your RAM, darling, ration your RAM.

[Tag — announcer, fast patter]   (voice-over: Qwen3-TTS, over YuE2's tag bed)
This message was generated locally on one well-fed machine drawing [WATTS] watts.
Results not typical. Prices as of [DATE]. Supplies limited. Supplies have been limited since [SINCE].
Please do not hoard. Unless you already have.
```

**Open lines.** "Six times its low" is from Tom's Hardware's RAM price tracker, rechecked Nov 27: 32GB DDR5-6000 at $439 against a lowest-ever $72 (6.1×). Recheck it before release. "Twenty-thirty" is SK Group's chairman's forecast, via The Korea Times, Mar 17, 2026. "Seventy times" in Verse 3b is sung loosely (Act 2a made 73 takes, production log 23–47). DDR4 is in demand, not scrap: its chip spot price is still about 55% above January's (TrendForce, via XenoSpectrum, Nov 25, 2026), so in S18 two probes carry the sticks off. The tag's "\[WATTS\]" is 828 (the new box's highest complete UPS reading), "\[DATE\]" is "November twenty twenty-six", so the tag needn't be re-voiced as release nears (user, Nov 27; every price reading on screen is from Nov 27), and "\[SINCE\]" is "the fall of twenty twenty-five": The Register reported a shortage under way on Nov 14, 2025, with Samsung's prices up 60% since September; it was approved by the user on Nov 28 (`docs/sources.md`).

## Shot list: Act 1, the old box

Cues are lyric lines or real events; the timing map resolves them to frames. Black-and-white throughout.

### Opening (over the intro fanfare; the music starts on frame 0)

| ID | Cue | Picture | Source |
| --- | --- | --- | --- |
| S01 | Under S03 (0–4 s) | Rendered: a band of the series' probes (drums, upright bass, trombone, trumpet) plays the fanfare on a bandstand before the three posters, each playing its own part from the fanfare's stems, as the machines in Sandbox Rhapsody and the band in All Systems Operational did; the title card plays over it (the leader countdown was removed on Nov 28) | R |
| S02 | Moved into S16 | Now an insert in S16, rendered: a mockup of the GTX 970 settlement check (the user couldn't find theirs; no date, check number, bank or account numbers, and an anonymous payee) pinned to the corkboard like a war bond, under the "Loose tabs sink ships" poster | R |
| S03 | The fanfare's first beats (0–4.2 s) | S01's band from the first frame, then, on the fanfare's fifth beat, the title card under "Attention, home builders!": RATION YOUR RAM, subtitle "A Public Service Message" | G |

### Intro and Verse 1

| ID | Cue | Picture | Source |
| --- | --- | --- | --- |
| S04 | Merged into S34 | The old box powering on with its real POST screen now plays in S34, which shows the same thing | C |
| S05 | Beside S06 (4.2–10.7 s) | A period monitor beside the newsreel, inside the film: the real terminal of the run that made the song's take, typeset from its `terminal.cast` and played fast. It slides out over 12 frames as Verse 1 starts. The monitor is a generated still of a late-1940s cabinet set (FLUX.2 [dev], the user's pick for the new box's screens), cut out, with the real text composited onto its blank screen in Remotion and graded with the film | S |
| S06 | "Your memory is needed at the front" | Newsreel: a dockside crane swings a cargo net of crates full of memory sticks aboard a cargo freighter as dockworkers guide it with ropes (changed Nov 26 from chips marching into a freight car, which read Holocaust-adjacent) | V |
| S07 | "The foundries work the whole night through" | Newsreel: a generic fab at night, no logos | V |
| S08 | "stacking memory to the sky for servers by the score" | Poster graphic: memory chips stacking into a skyscraper with a server-rack crown; a caption gives the server share of DRAM demand, 57% (Counterpoint Research, Memory Tracker, June 29, 2026, named in its tag) | G |
| S09 | "Mother's patching up the case and Father's dusting fans" | Real footage of the old box, cut on the words: its windowed side panel set in place on "Mother's patching up the case", a duster at its fans on "Father's dusting fans", a thumb screw tightened on "We'll all make do". The panel and the thumb screw replace the taped panel (user, Nov 27: "use these two in place of taping the case") | C |
| S10 | "it's part of someone's plans" | The real progress bar crawling; a period thermometer graphic of memory use, needle pinned at the top, fed from the CSV | S + G |

### Chorus

| ID | Cue | Picture | Source |
| --- | --- | --- | --- |
| S11 | "Ration your RAM, darling" | Rendered: the printed ration book open on a table, full. Once the S10 newspaper clears, the camera eases in, and on the second "ration your RAM" one stamp peels up, tears free and lifts out of frame | R |
| S12 | "Close all your tabs like a good citizen can" | The real browser's tabs closing one by one on the beat | S |
| S13 | "Who's it serving? No one knew" | Poster graphic: a giant question mark over a windowless building | G |
| S14 | Chorus end | Rendered: the same book with seven stamps gone. The last, the black slow half-gig, tears free and lifts away, and the camera settles on the empty book | R |

### Verse 2

| ID | Cue | Picture | Source |
| --- | --- | --- | --- |
| S15 | "My card was sold with four whole gigs" | Rendered: a mockup of the GTX 970 retail box on a shelf (the user no longer has it; no maker's name or trade dress), at f/22 so the whole box stays sharp. The camera pushes in to its "4GB" label | R |
| S16 | "half a gig ran slow as tar" | A memory bar: 3.5 GB in cream, the last 0.5 GB dripping black like tar. Insert (from S02, rendered): the mockup GTX 970 settlement check pinned to the corkboard | G + R |
| S17 | "My CPU's twelve winters old" | Rendered: the old box's set showing its power-on screen, typed from kepler's own readings (firmware version P3.10, dated 06/17/2016, and the i7-5820K; the makers' names left off), the camera pushing in on the firmware's date. A depiction made for the render, not a capture | R |
| S18 | "like it's 1944" | Rendered: a scrap-drive bin marked "For the data centers", packed with scrap RAM. Two DDR4 sticks drop in; two probes, Sandbox Rhapsody's and Not Yet's, swoop in, grab one each and zip off with them: DDR4 isn't scrap this year (see Open lines) | R |

### Verse 2, the requirements couplet

| ID | Cue | Picture | Source |
| --- | --- | --- | --- |
| S18a | "The new tune came with a ration card" | A ration-card graphic quoting YuE2's stated requirement (24 GB GPU with BF16) beside the 970's real spec: 4 GB, no BF16. The requirement is cited from the model card in the corner | G |
| S18b | "they stopped him at the door" | Claude Code's terminal on the old box reads the card's real memory and compute capability, then prints that YuE2's requirement isn't met. No run is attempted. The camera pushes in until the text reads, on the old box's worn screen | S |

### The Act 1 interlude (cut Nov 25)

S19–S23 are cut: the first run's errors, the silence and the settlement-check card, the bring-up time-lapse with its overflow gauge, and the 970's first-output intro. The user cut them as a retention risk, and the final audio uses no ACE-Step. The song plays straight through, S18b into S25. The M0 bring-up stays in the production log (entries 5–19) and the run folders; none of it is in the video.

## Shot list: Act 2, the new box

Act 2 switches to faded Technicolor when the full band arrives (S28) and holds it to the end. Act 3 was cut on Nov 26 (Verse 4, below).

### Verse 3 (the shop)

| ID | Cue | Picture | Source |
| --- | --- | --- | --- |
| S25 | "I went down to the corner shop to buy a single stick" | Newsreel: a queue outside a generic shop with a hand-lettered SOLD OUT sign | V |
| S26 | "The price had climbed six times its low" | Poster chart: a 32GB DDR5 kit's lowest-ever price, $72, against its lowest price on Nov 27, $439 (6.1×), from Tom's Hardware's RAM price tracker, named on the chart | G |
| S27 | "Come back in twenty-thirty, son" | A desk calendar flips year by year to 2030, with the source tagged in the corner (SK Group's chairman, via The Korea Times, Mar. 17, 2026) | G |

### Verse 3b (the sheet music): Acts 2a and 2b

| ID | Cue | Picture | Source |
| --- | --- | --- | --- |
| S27a | "The first band played it seventy times" | Flashback to Act 2a: the review page scrolls through the 73 ACE-Step takes with the user's real rejection notes, while snatches of rejected takes play under the line | S + A |
| S27b | "and never found the key" | Key-estimate readouts from `scripts/key_estimate.py`: the key asked for against the key each batch landed in, from the addendum | G |
| S27c | "Then the new one wrote the music down" | YuE2's real approved score, drawn as a period sheet-music cover (song title, an invented publisher, a printed price) that opens to the first page with its chord symbols. The notes are the real score's | G |
| S27d | "and sang it back to me" | The review page's score stage: the user approves the score, then the take stage renders it. Leads straight into the full band at S28 | S |

### Bridge (the lucky neighbor)

| ID | Cue | Picture | Source |
| --- | --- | --- | --- |
| S28 | Full band arrives | The grade blooms into faded Technicolor. Rendered: the new box, at real size beside the probe band, powers up as the band comes in (its fans spin up, the RGB memory comes on), and its UPS's display plays the UPS log of take 4's run, time-lapsed: the load climbing to its peak, with the mains voltage sagging on a line below it (a line the real display doesn't have) | R |
| S29 | "I stocked it 'fore the rush" | The real Micro Center receipt, redacted, with the date (Aug 20, 2025) and the 5090, RAM and SSD lines left legible. Redact the name, serial numbers, card digits, reference number, barcode, staff names and the game voucher code | G |
| S30 | "I keep it hush-hush" | Rendered: outside at night, a taped window in a brick wall. The new box's RGB glows through a gap in the blackout curtain and round its edges; the gap is pulled shut as an air-raid warden's flashlight sweeps the wall | R |
| S31 | "It's worth more now than what I paid" | Card: each receipt line against today's lowest price, from the sources file. As of Nov 27 (user: "Use today's prices"): RTX 5090 $2,299.99 paid, $5,799.99 now (PCPartPicker); 64GB DDR5-6000 CL30 $223.26 paid, $1,049.99 now (pgrid.app); 4TB 9100 Pro $389.99 paid, $975 now (Tom's Hardware). The sources are named under the table | G |
| S32 | "from a well-stocked place" | The real UPS display, filmed through the overload: dark, then lit by the alarm at 993 W, then past 1.00 kW. The beep in the mix is the camera's own audio, so the picture is synced to it. S32 runs into the final chorus as far as "darling" (user, Nov 27: "S32 can eat into S38 a little so more of the UPS is visible"), framed wide enough to keep the new box's RAM RGB behind the display | C + A |

### Verse 4 (cut Nov 26)

Verse 4A (the mender: S33–S37) and Verse 4B (the reader: S33B–S37B) went with Act 3. Take 4 sings Verse 4A; the mix drops bars 109–141, so the bridge's last bar leads straight into the final chorus (production log 97–99). S04's power-on, merged into S34, has no shot now; S17's BIOS screen could take it.

### Final chorus and tag

| ID | Cue | Picture | Source |
| --- | --- | --- | --- |
| S38 | "darling" (S32 takes "Ration your RAM"; final chorus) | Rendered: the hoarder's drawer. On "Ration your RAM", S14's emptied ration book lies open on a desk (seen from "darling": the render skips its first 40 frames to stay on the words), then the desk's drawer slides open, packed with full ration books: the new box's 64 GB of RAM and 32 GB graphics card, as 24 books the size of the 970's. On "I've got plenty", a 2–3 s insert: S16's memory bar for the 5090, filled to the song render's logged peak (10,292 MiB, production log 56). Under the insert, the top book of one pile opens; on "but I'm doing the best that I can", one stamp peels up, sags back, then tears free: reluctantly, with no hand. On "The server needs it more than you", the stamp flutters down into S18's scrap bin. Props: deliverables/props\_hoard\_2026-11-26 | R + G |
| S39 | "And my machine is helping too" | Rendered: a household of four (people from the Ever Present / All Systems Operational figure library) warms their hands at the new box instead of the cold coal stove beside it, silhouetted against its RGB, which lights the room round the colour wheel | R |
| S40 | Tag patter (voice-over on the tag bed) | Two price cards: what each box costs to build today, from PCPartPicker on Nov 27 (named on the cards): the new box $9,894, its parts list priced with an Asus RTX 5090 in place of its MSI, which its card says; the old box $1,012 without the list's mail-in rebate, a representative list (equivalents for parts not sold today; the motherboard has no price), which its card says. The patter's numbers (828 W, November 2026, fall 2025) appear as typed lines, from the logs and the sources file | G |

## Transitions

Default is a straight cut on the beat. These are the exceptions.

| From → To | Transition | Why |
| --- | --- | --- |
| Start → S03 | S01's band starts on the music's first beat (no leader countdown since Nov 28: "remove the countdown from the intro entirely") | Opens the newsreel frame with the music already playing |
| S03 → S06 | Iris wipe into the newsreel as the S05 monitor slides in beside it; the monitor slides out over 12 frames as Verse 1 starts | Period convention for entering the newsreel world; the real terminal shows the song being made |
| S10 → S11 | Spinning-newspaper headline: "RATIONING BEGINS", with Sam Altman's DRAM remark quoted under it (Cheeky Pint, Oct 29, 2026); the paper holds 2 s into S11 so the quote can be read | Marks the first chorus |
| S27 → S28 | Black-and-white blooms into Technicolor over 12 frames as the band enters | The new box can afford color |
| S40 → end card | Iris close | Closes the newsreel |

## Bookends, end card and vertical cut

**Bookends.** The video opens on a band of probes playing before the posters (S01), with the music already playing and the title card over it, and closes on the hoarder's drawer of full ration books (S38) and a household warming their hands at the new box beside a cold coal stove (S39). No talking head and no narration beyond the announcer.

**End card (1:04), in order:**

1. Power, "What it took": every logged run on both boxes as runs, time and energy, by what it was for, totalled as "[x] kWh of wind energy = [y] BTU not heated via natural gas" (1 kWh = 3,412 BTU, EIA; user, Nov 27). The logs themselves are no longer shown (user, Nov 27: "let's drop the logs from the video"); the repository has them.
2. The disclosure: what was generated by AI on the two machines (the song, and the piano cover with Claude Code's reharmonization and fills; the announcer, Qwen3-TTS, a designed voice, no real person's; three moving shots and their stills; the period monitors), that the harmonies are AI too (Tuna Fish, the creator's harmonizer, trained on the new box on four singing datasets and the creator's own singing), what was rendered in Blender from scenes Claude Code wrote, what was drawn in code, and what is real (the creator's screen recording, receipt, live shots and the UPS's alarm; both machines' terminals and logs; the review page). Every score and take was chosen by hand, with the counts; Claude Code drove the generation. A still of the review page sits beside the text.
3. Sources: each claim on screen in plain words with its source, without shot numbers. The links are in the repository's sources file, with the YuE2 license and its carve-out for generated content. Tuna Fish's four training datasets have a line of their own, each with its record's licence (VocalSet CC BY 4.0; Choral Singing, ESMUC Choir and Cantoría CC BY-NC 4.0).
4. The Altman quote's source, since the quote is on the S10 → S11 newspaper (Nov 26): Cheeky Pint, "Why Sam Altman is against a single superintelligence", John Collison with Sam Altman, Oct 29, 2026, with a link to the transcript. The paper quotes him exactly: "…from a global allocation perspective, actually, it’s quite terrible to have everybody have a bunch of the world’s limited supply of DRAM sitting in their own computer." ("But", the sentence's first word, is left out.)
5. Credits: who and what made each part, the human interventions count, the repository's link (public on release) and the licenses (video and assets CC BY-NC-SA 4.0, code MIT).
6. The series title: Derivative Work, with the series' socials under it: youtube.com/@DerivativeWork and github.com/Derivative-Work.

Each card holds for its reading time, the siblings' rule: 160 words a minute for prose and 260 for lists, plus 2 s, at least 4 s, and since Nov 28 a third of that (user: "if folks want to read it in detail without skimming, they can pause the video") (`config/credits.json`). Under the cards, take 3 of the YuE2 piano cover (the reharmonized score) plays at its own level and fades over the last 5 s.

**Shorts (9:16).** Two (user, Nov 28: "Let's go with two shorts: the first chorus, then "so I'm singing you..." into the current short"). The first chorus, whole (20.1 s): the S10 newspaper, the full ration book, the browser's tabs closing, WHO'S IT SERVING? and the emptied book. Then the bridge's last line into the tag (43.9 s): the price card, the UPS overload (S32), the final chorus over the hoarder's drawer (S38) and the household (S39), and the tag's cards and jokes (S40). The newspaper, the cards, S12 and S32 show whole on a dark ground; the book, the drawer and the family fill the height. Captions sit above the Shorts player's bottom bar, and the stamps are redrawn in the tall frame (`config/shorts.json`, `video/src/Short.jsx`).

## Milestones, review gates and acceptance criteria

The user reviews at each gate before work continues.

| ID | Deliverable | Gate |
| --- | --- | --- |
| M0 | Old box: ACE-Step bring-up and its first-output intro | **Done** Nov 5 (production log 5–19); not in the video since Nov 25 |
| M1a | New box, ACE-Step: 20 batches, 73 takes | **Closed** Nov 5 with no take chosen; becomes Act 2a footage |
| M1b | New box, YuE2 test: Verse 1 and the Chorus, 4 score seeds, plus one score from a hand-written chord chart; transposed to F# major if needed | **Skipped** Nov 25: the user went straight to the whole song |
| M1c | The whole song on YuE2 | **Done** Nov 25: score 1 of the whole-song batch approved, edited at the user's request into version A, take 4 of its render chosen; voice-overs chosen; the user's mix, timing frozen (production log 50–64) |
| M2 | Raw master; round-trip check of YuE2's decoder (log-spectral distance and onset error against clean audio, plus a listen) | **Done** Nov 26: branch A chosen and the restoration model retrained three ways (production log 77–96). By the user's listen none beat the released model, whose change is too subtle to survive streaming, so Act 3 was cut (production log 97–99) |
| M3 | All footage in; transcription diff; timing map | **Passed** Nov 27: all footage in (S09, S32 and the UPS's alarm; production log 152–153), and the user confirmed the captions match the master as sung ("The captions are correct") |
| M4 | Every **G** scene built in Remotion, reading from the logs and the sources file | No hard-coded numbers |
| M5 | Rough cut of the full video in the newsreel grade | **Passed** Nov 28: the user's review of the full cut, v44 ("Full cut is good"): pacing, the turn from 2a to 2b and the Technicolor switch |
| M6 | Facts checked; end card and sources file complete, including the YuE2 license | **Passed** Nov 28: every number traced, every source approved by the user ("Everything checked"), and the newspaper's quote checked against the transcript; the cleaned-up list is the public sources file |
| M7 | Final 4:3 master (1440 × 1080), 9:16 cut and captions | **Delivered** Nov 28: the master (no countdown, no working labels), two Shorts (the first chorus; the bridge into the tag), three captions files, four thumbnail options and the upload text (`METADATA.md`). The files are in the [GitHub release v1.0](https://github.com/Derivative-Work/ration-your-ram/releases/tag/v1.0) (Nov 28). Acceptance criteria below |

**Acceptance criteria**

- Every on-screen number traces to a run folder, a log or a cited source in the sources file.
- Every score rendered on YuE2 was approved by the user first; every score edit was requested by the user, and both versions are kept.
- Every take in the master is one the user chose in `takes.json`; Claude Code chose none.
- Every run folder and `takes.json` are kept, including rejected scores and takes.
- Anything shown of the old box is shown as recorded, and no YuE2 run is forced on the old box.
- Every **V** shot carries the GENERATED LOCALLY stamp and every **R** shot the RENDERED LOCALLY stamp, and the period monitors (generated stills) carry GENERATED LOCALLY as their maker's badge; no **C** or **S** shot carries either.
- No real logos or retailer pages in the song or the newsreel, and no real people apart from Sam Altman's attributed quote on the S10 → S11 newspaper, except in S12, the user's screen recording of the real sources, shown as-is. Sources may be named on the shots that cite them.
- Captions match the master as sung.
- The disclosure line, the review-page still, the take and score counts, the generated announcer and the YuE2 license appear in the end card or sources.
- Loudness around −14 LUFS integrated, with true peak below −1 dBTP.

## Addendum (Nov 5): what the new box has tried

**Status.** M1 has no chosen take. On the RTX 5090 (XL SFT with the 4B language model, 50 steps), ACE-Step has made 73 takes in 20 batches. The user rejected 38 with notes, marked none of the rest, and chose none. The user's view after the last batch: "I don't think that this is going to work (at least not for this song)." Production log 23–47 has every run, and `takes.json` has every note. Every batch is in `runs/new/`, kept.

**What worked.** The words come through: most takes score 0.00–0.06 on the Whisper span check. The key now matches the 970 intro (see step 6). The harness, the review page and the logging all held up.

**What never worked.** The melody and harmony don't fit the backing in any take. The user's notes return to this throughout: "inconsistent melody and harmony", "poor harmony choices", "melody and song not in same key", "dissonant", "non-functional harmony", "questionable chord structure", and on the best take so far, "still moments where the melody is clashing with the backing".

**Attempts, in order**

| # | What changed | Batches / takes | Result (user's notes in quotes) |
| --- | --- | --- | --- |
| 1 | Verse 1, length left to the language model | 2 / 7 | It chose 35 s, then 82 s. At 82 s ACE-Step's own VRAM guard cut the batch from 4 to 3, and the verse took about 25 s of each take. "no singing whatsoever", "a cappella intro", "inconsistent melody and harmony", "long drone", "near-silent middle". |
| 2 | Verse 1 set to 35 s | 2 / 8 | Words from start to end. "melody and song not in same key", "poor harmony choices", "key drifting", "good on its own, but key not the same as the intro", "distorted beyond the postfilter's ability to restore". |
| 3 | Style prompt for the sung sections without "spoken newsreel announcer" (the intro and tag keep it) | 1 / 4 | "dissonant", "key drifting", "a cappella singing", "accompaniment very quiet". |
| 4 | Key measured (`scripts/key_estimate.py`): the 970 intro is Gb major, not the Bb asked for. New box set to "Gb major" | 1 / 4 | D major in 3 of 4. "wrong gender", "mostly okay, but different key than the intro", "non-functional harmony", "does not lead into the chorus". |
| 5 | The 970 intro as Verse 1's reference audio | 1 / 4 | D major in 4 of 4. "questionable harmony", "not enough backing", "obvious artifacts beyond what the postfilter can fix", "singing and backing are not in the same key". |
| 6 | Key spelled "F# major" (same pitch) | 1 / 4 | F# major in 4 of 4: the key problem was the spelling. "questionable harmony", "does not lead into the chorus" (2), "lyrically slow". |
| 7 | Two more batches, same settings | 2 / 8 | Not chosen; user: "still plenty of musicality issues". |
| 8 | Verse 1 and the Chorus in one 64 s take | 1 / 4 | The verse leads into the chorus. Singing ends at 29–41 s, then band only. "garbled lyrics" (2), "melody does not fit the backing", "best one yet but there are still moments where the melody is clashing with the backing". |
| 9 | Settings comparison on Verse 1, same 4 seeds: current; language-model temperature 0.6 (default 0.85); guidance 4.5 (was 7.0); both; no language-model audio codes | 5 / 20 | No measure separates them (level and crest factor alike; keys all F# or its dominant). "none of these are quite right". |
| 10 | The whole sung song in one 87 s take (Verse 1, Chorus, Verse 2, Bridge, Final Chorus; Verse 3 on hold, Verse 4 and the Tag have unfilled placeholders) | 2 / 6 | The VRAM guard cut both batches to 3. In each, one take sang all five sections, done by 73–77 s; the rest were garbled. |
| 11 | The whole song at 145 s (80 bars), batches of 2 | 2 / 4 | The model sings at the same pace (about 2 bars a line), and the extra length goes into gaps, a long band intro and a repeated chorus. "track itself stutters" (2), "questionable chord structure". |

All 20 batches together: 547.4 s of generation and 56.3 Wh on the 5090 during it (run folders, `energy_generate`).

**Not tried.** Repainting stretches of a near-miss, a written melody and chords for ACE-Step to cover, the 1.7B language model, the second-order sampler or adaptive guidance, a LoRA, and any other generator.

**Logging note.** The UPS daemon on the host was answering in 1–2 s and the logger gave up at 0.9 s, so the UPS figures for five batches (production log 37 and 41) are incomplete and not for screen. The timeout is now 5 s, and every run counts its failed readings.

**Nov 25: YuE2 made the song.** At the user's request, YuE2 (M-A-P, released Sep 10, 2026) was set up on the new box (production log 49). It writes a melody-and-chord score first, then renders the song from it. Score 1 of the whole-song batch was approved, edited at the user's request into version A (no spoken parts, one solo voice, the tag's bed shortened), and take 4 of its render chosen (production log 52–56). The announcer's intro and tag are Qwen3-TTS voice-overs, and the user mixed the master. ACE-Step is no longer installed on the new box.
