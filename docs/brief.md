# Ration Your RAM: Shot List and Production Brief

Nov 4, 2026 · @Albert Armea

## Overview

A cheerful 1940s home-front jingle telling ordinary people to ration their memory because the chips are needed for "the war effort": the AI buildout. The song is generated locally, on camera, on two real machines, and the video is cut as a wartime newsreel. A companion brief, **SOLD OUT: Shot List and Production Brief**, covers the K-pop version with the same section layout so the two can be compared side by side.

**Three acts**

- **Act 1, the old box** (12-year-old Intel workstation, 32 GB DDR4, GTX 970). It can't meet the new model's requirements at all, and even the lighter model took six patches to sing one intro.
- **Act 2, the new box** (Ryzen 9 9950X3D, 64 GB DDR5, RTX 5090, built before the shortage peaked), in two parts. **2a, the first model:** ACE-Step made 73 takes and none were usable. **2b, the sheet music arrives:** YuE2 writes the score first, the user approves it, and the full band arrives with the UPS at overload.
- **Act 3, the old box's turn,** in one of two forms decided at M2. **A, the mender:** if YuE2's output smears transients, the restoration model is retrained for YuE2's decoder and the 970 runs it over the master, a little slower than real time. **B, the reader:** if the output is clean, the 970 plays the approved score back on a plain synth. It can't make the song, but it can still read the music.

**Deliverables**

- A 16:9 master at 1080p or 4K, about 3:30.
- A 9:16 vertical cut of 45–60 s (see Bookends).
- A captions file matching the master as sung.
- A sources file listing every on-screen number with its origin.

**Division of labor.** Claude Code drives the generators (ACE-Step on the old box, YuE2 on the new box), logs every run, runs the 970's part in Act 3 and serves a review page. The user approves every score and chooses every take in that page, films the real footage and approves the sources. Claude Code then builds the Remotion graphics, the timing map and the assembly from the chosen takes and the logs.

## Production rules, content guardrails and logging

The old box's struggle is the honesty of the piece, so nothing about it may be staged.

**Generation rules**

- **Same song config; each box runs the best model it can.** One shared config holds the style prompt, lyrics and settings, and is shown on screen once. The old box runs ACE-Step: 2B SFT with the 0.6B language model and six fp16 patches, which replaced 2B turbo at M0 after the stock setup failed (production log 5–19). The new box ran ACE-Step XL SFT with the 4B language model through Act 2a (production log 23–47), and now runs YuE2 (production log 49). YuE2 needs a 24 GB GPU with BF16, which the 970 can't meet; that requirement is shown on screen, not tested by forcing a run.
- **Old box: one run per section, first output only,** failures included. Claude Code records what happens and does not retry, lower settings or work around an error there unless the user says so. Never trigger an error with settings nobody would use.
- **New box, YuE2: score first, then audio.** Claude Code generates a batch of scores per section or song (start with 4 seeds) and stops. The user approves a score in the review page before any audio is rendered from it, then chooses among the rendered takes. Claude Code never approves a score or picks a take itself.
- **Score edits are disclosed.** YuE2 has no key or length input, so the approved score may need editing, for example transposing to F# major to match the 970's intro. Claude Code makes a score edit only when the user asks in the review page, keeps the original and the edited score side by side, and the user approves the edit before it is rendered. The end card says so.
- **The script follows the real results** (M0 for the old box, M2 for Act 3). If a result differs from the shot list's assumption, the affected shots change, not the footage.

**Content guardrails**

- No real company logos, retailer pages or product renders in generated footage. Real company names and the real quote, if used, appear only in the end card with sources.
- Generated shots carry the "GENERATED" censor stamp. Real footage never does.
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
| Old-box output, exactly as generated | Claude Code | Act 1 (the bring-up and the one intro) |
| Raw 5090 master and restored master | Claude Code | Picture timing; the before/after in Act 3 |
| Run folders and `nvidia-smi` CSVs | Claude Code | Gauges, counters and end-card totals |
| Generated newsreel clips (Wan 2.2 or LTX-2.3 on the new box) | Claude Code, chosen by the user | **V** shots |
| OBS captures of the terminal, review page and training run | User | **S** shots |
| Camera footage of machines, props and the UPS; wattmeter readings | User | **C** shots and totals |
| Sources file: prices, dates and claims with links | Claude Code drafts, user approves | Price cards and the end card |

**Source key:** **G** Remotion graphics, **S** real screen capture, **C** real camera footage, **V** generated video (stamped), **A** audio event.

**Pipeline**

1. Keep ACE-Step on the old box as it stands after M0; set up YuE2 on the new box with the two-stage review page.
2. Generate YuE2 scores on the new box; wait for the user's approvals; render takes from approved scores; wait for the user's choices in `takes.json`.
3. Assemble the raw master from the chosen takes. Run the round-trip check on YuE2's decoder (M2) to choose Act 3's branch. For branch A, retrain the restoration model on YuE2-decoder pairs, then run it on the 970 to produce the restored master, logging its speed against real time. For branch B, have the 970 play the approved score on a plain synth.
4. Transcribe the final master and diff it against the lyrics below. Captions follow the master as sung; log any differences.
5. Build the timing map: each lyric cue in the shot list resolves to a frame range on the master.
6. Build the **G** scenes in Remotion, reading every number from the CSVs, run folders and sources file, never hard-coded.
7. Assemble **S**, **C** and **V** footage against the timing map, then apply the newsreel grade to the whole cut.
8. Render the 16:9 master and the 9:16 cut.

**Timing note.** Act 1 runs on the old box's real output, so its length is unknown until M0. Shots S05–S22 are cued by events (progress, error, restart) as well as lyrics; the timing map records whichever comes first.

## Visual system: the newsreel look

- **Frame:** 4:3 picture pillarboxed inside 16:9, with a thin rounded-corner gate.
- **Grade, applied to everything:** black-and-white for Acts 1 and 3. Act 2 switches to faded two-strip Technicolor when the full band arrives, as if the new box can afford color. Film grain, slight gate weave and occasional dust on all of it, so real and generated footage sit together.
- **Type:** a condensed poster sans for headlines (all caps) and a typewriter face for data, logs and captions. No modern UI fonts on graphics.
- **Graphics style:** flat two-tone poster art: bold shapes, halftone dots and strong diagonals, in cream, black, ration-book buff and a single red. Gauges and counters are drawn as period instruments (dial needles, thermometers, mechanical counters), fed from the logs.
- **Censor stamp:** a red, slightly rotated rectangular stamp reading "GENERATED" in the top-right of every **V** shot, held for the whole shot.
- **Captions:** lower third, typewriter face, cream on a black bar, as in a newsreel subtitle.
- **Real screens:** OBS captures are shown inside a period monitor frame drawn in Remotion and graded with the rest, but never re-created: the text on them must stay the real text.

## Lyrics with section tags

Updated Nov 25 for YuE2: the old box is DDR4, Verse 2 gains the requirements couplet, a sheet-music half-verse (Verse 3b) comes before the bridge, Verse 4 has a version for each Act 3 branch, and the tag carries the Act 2a numbers. Bracketed placeholders are filled from the logs. Lines are written with even syllable counts, since YuE2 sets melody to syllables in its score. Paste into YuE2 without the box notes, and use only the Verse 4 and tag lines for the chosen branch.

```
[Intro — announcer, spoken over a brass fanfare]   (old box, ACE-Step)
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

[Verse 4A — the mender]   (Act 3 branch A: restored on the old box)
The fancy box's song came out a little dull and flat,
The snare went thud, the cymbals hissed — now who'd have reckoned that?
So Grandpa's card came out the shed, too old to sing along,
And darned the edges back by hand — just slower than the song.
Three and a half good gigs, my dears, and half a gig of slack,
He stitched the snap into the snare and sewed the sparkle back.
So when the band plays sharp and bright upon the final chorus,
That's the old man's needlework — he did it all for us.

[Verse 4B — the reader]   (Act 3 branch B: the old box plays the score)
He couldn't sing a note of it — the new song's far too grand —
But give him just the sheet of tune and he'll play it out by hand.
It's just a page of letters, and a page is all it takes;
He reads it off the screen and plays it, every note it makes.
Three and a half good gigs, my dears, and half a gig of slack —
Enough to read the music, though they'll never take him back.
So when the band plays sharp and bright upon the final chorus,
The tune the old man's humming is the one they wrote for us.

[Final Chorus]   (branch A: restored mix; branch B: new box)
Ration your RAM, darling, ration your RAM,
I've got plenty, but I'm doing the best that I can.
The server needs it more than you,
And my machine is helping too —
So ration your RAM, darling, ration your RAM.

[Tag — announcer, fast patter]   (new box)
Seventy-three takes rejected. Fifty-six watt-hours spent. Then the sheet music came.
This message was generated locally on one well-fed machine drawing [WATTS] watts,
(branch A) and mended on another drawing [WATTS] watts, just a little slower than the song.
(branch B) and read back on another drawing [WATTS] watts.
Results not typical. Supplies limited. Prices as of [DATE].
Please do not hoard. Unless you already have.
```

**Open lines.** "Six times its low" is from a Nov 23 tracker: 32GB DDR5-6000 at $439 against a historical low of $72. Recheck it before release. "Twenty-thirty" still waits on the sources file. "Seventy times" in Verse 3b is sung loosely; the tag's 73 takes and 56 Wh come from the addendum (production log 23–47, `energy_generate`). DDR4 is in demand, not scrap: its chip spot price hit a tracker high on Nov 16, so S18 now has the gloved hand keep the sticks. In branch A, the restoration runs a little slower than real time on the 970 (earlier runs), so Verse 4A and the tag say so; if it isn't clearly audible, Verse 4A ends "…and not a soul could tell." The tag's "\[DATE\]" is the day the price cards were captured.

## Shot list: Act 1, the old box

Cues are lyric lines or real events; the timing map resolves them to frames. Black-and-white throughout.

### Cold open

| ID | Cue | Picture | Source |
| --- | --- | --- | --- |
| S01 | Before the music | Both boxes side by side, powered off, in a room dressed with period posters | C |
| S02 | Projector clatter | Slow pan across the corkboard: "Loose tabs sink ships" above a real browser with 40 tabs open; the real GTX 970 settlement check pinned up like a war bond | C |
| S03 | Leader countdown | Newsreel leader counts 5 to 1, then the title card: RATION YOUR RAM, subtitle "A Public Service Message" | G |

### Intro and Verse 1

| ID | Cue | Picture | Source |
| --- | --- | --- | --- |
| S04 | Fans only | The old box powers on; real POST screen | C |
| S05 | Fans only | Claude Code's terminal on the old box launches the first run from the shared config, clock overlay visible. It is stock ACE-Step and fails before any audio (runs/old/intro/20261105-041819) | S |
| S06 | "Your memory is needed at the front" | Newsreel: chips marching up a ramp into a freight car bound for a windowless hall | V |
| S07 | "The foundries work the whole night through" | Newsreel: a generic fab at night, no logos | V |
| S08 | "stacking memory to the sky for servers by the score" | Poster graphic: memory chips stacking into a skyscraper with a server-rack crown; a caption gives the server share of DRAM demand from the sources file | G |
| S09 | "Mother's patching up the case and Father's dusting fans" | Hands dust the old box with compressed air; a strip of tape patches a case panel | C |
| S10 | "it's part of someone's plans" | The real progress bar crawling; a period thermometer graphic of memory use, needle pinned at the top, fed from the CSV | S + G |

### Chorus

| ID | Cue | Picture | Source |
| --- | --- | --- | --- |
| S11 | "Ration your RAM, darling" | A printed ration book with stamps in gigabytes; one stamp torn out | C |
| S12 | "Close all your tabs like a good citizen can" | The real browser's tabs closing one by one on the beat | S |
| S13 | "Who's it serving? No one knew" | Poster graphic: a giant question mark over a windowless building | G |
| S14 | Chorus end | The last stamp is torn out; the book is empty | C |

### Verse 2

| ID | Cue | Picture | Source |
| --- | --- | --- | --- |
| S15 | "My card was sold with four whole gigs" | Close on the GTX 970 retail box and its "4GB" label | C |
| S16 | "half a gig ran slow as tar" | A memory bar: 3.5 GB in cream, the last 0.5 GB dripping black like tar | G |
| S17 | "My CPU's twelve winters old" | Close on the old box's dusty CPU cooler or a BIOS date screen | C |
| S18 | "like it's 1944" | Scrap-drive bin marked "For the data centers": DDR4 sticks go in, and a gloved hand snatches them straight back out and pockets them: DDR4 isn't scrap this year (see Open lines) | C |

### Verse 2, the requirements couplet

| ID | Cue | Picture | Source |
| --- | --- | --- | --- |
| S18a | "The new tune came with a ration card" | A ration-card graphic quoting YuE2's stated requirement (24 GB GPU with BF16) beside the 970's real spec: 4 GB, no BF16. The requirement is cited from the model card in the corner | G |
| S18b | "they stopped him at the door" | Claude Code's terminal on the old box reads the card's real memory and compute capability, then prints that YuE2's requirement isn't met. No run is attempted | S |

### The failure

| ID | Cue | Picture | Source |
| --- | --- | --- | --- |
| S19 | The first run's error | Hard cut to the real errors, full frame, each held at least 3 s: no C compiler (041819), then, with gcc installed, "Cannot set version\_counter for inference tensor" (044215). The VRAM dial reads from the CSV; it was not pinned | A + S + G |
| S20 | Silence | Fans only. Slow push-in on the settlement check on the corkboard | C |
| S21 | Silence continues | Card: "What this check buys today" over a sliver of a DDR5 stick, price from the sources file | G |

### Make do and mend

| ID | Cue | Picture | Source |
| --- | --- | --- | --- |
| S22 | The bring-up | Time-lapse with the real clock overlay as cold coffee cups pile up: the real bring-up runs in runs\_bringup/old/intro (58 runs, 51 with audio), patches 01–06 landing in the git log, and snatches of the garbled takes with what Whisper heard. Bring-up takes are footage here, never song audio | C + S |
| S23 | The 970's intro, first output, with S06 over its second line | The terminal runs the intro once with the settings frozen at M0 (runs/old/intro, third run) and it plays as generated, captioned with what was actually sung. Then Claude Code's terminal switches its target to the new box, naming the same config file. The 5090's retail box sits on a pantry shelf between tins and sugar, half under a tea towel | C |

**S22 in detail: one beat per fix, each followed by the real result it unlocked.** The order is the production log's (entries 5–18). Each beat shows the real diff or config change in the terminal, a short leaflet-style title card (G) that says what it does, then a few seconds of that stage's own takes, captioned with what Whisper heard. The audio runs from silence to noise to nearly the words.

1. Patches 01–02 (quantized weights could not move to the GPU): 8 diffusion steps run, but the latents are all NaN, so silence.
2. Patch 03 (honor `ACESTEP_DTYPE=float32`, as ACE-Step's own hint says): out of memory moving the fp32 model to the 4 GB card.
3. Patch 04 (lyric encoder in fp32), with the overflow gauge: the first audio, a 120 s take that isn't music, though Whisper hears the line in it twice.
4. Length and punctuation, 10–45 s (entries 9–12): Whisper never hears the whole line.
5. The 0.6B language model (entries 13–14): the whole line heard in 1 of 13 takes.
6. The SFT model: NaN again, until patch 05 (decoder in fp32), with the gauge a second time; then the whole line in 2 of 4 takes.
7. Patch 06 (the other compression mode): it runs, and the whole line is heard in 1 of 4 takes.

**The overflow gauge (G).** The 970 has no bf16, so it runs in fp16, whose largest number is 65,504. A period pressure gauge with that red line: the needle reaches 61,088 in the lyric encoder before its MLP overflows, and 65,693 in the SFT decoder (`runs_aux` diagnostics; production log 7 and 15). Past the line it shows NaN. After the patch, the dial is swapped for one with a larger scale (fp32). Every reading comes from the diagnostic logs.

**M0 result (Nov 5).** Stock ACE-Step on the 970 failed twice before any audio. It ran only after six patches and a switch to 2B SFT with the 0.6B language model, and none of the 58 bring-up runs gave a take the user judged viable. The bring-up becomes the story, and the old box sings only the intro. Act 1 runs S01–S05, S19–S21 (the stock failures), S22 (the bring-up), then S23 (the 970's one first-output intro). The new box sings from Verse 1, and S07–S18 keep their pictures. The attempted chorus is cut.

## Shot list: Acts 2 and 3, the new box and the old box's turn

Act 2 switches to faded Technicolor when the full band arrives (S28). Act 3 returns to black-and-white.

### Verse 3 (the shop)

| ID | Cue | Picture | Source |
| --- | --- | --- | --- |
| S24 | "I went down to the corner shop" | The new box's batch finishes almost at once; cut to the review page as the user picks a take. A side-by-side card: old box's total time against the new box's, from the logs | S + G |
| S25 | "to buy a single stick" | Newsreel: a queue outside a generic shop with a hand-lettered SOLD OUT sign | V |
| S26 | "The price had climbed six times its low" | Poster chart: a 32GB DDR5 kit's historical low against today's lowest price, drawn from the sources file | G |
| S27 | "Come back in twenty-thirty, son" | A desk calendar flips year by year to 2030, with the source tagged in the corner | G |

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
| S28 | Full band arrives | The grade blooms into faded Technicolor. The new box's fans spin up; wattmeter on the wall | C |
| S29 | "I stocked it 'fore the rush" | The real Micro Center receipt, redacted, with the date (Aug 20, 2025) and the 5090, RAM and SSD lines left legible. Redact the name, serial numbers, card digits, reference number, barcode, staff names and the game voucher code | G |
| S30 | "I keep it hush-hush" | Exterior at night: the RGB glows through a blackout curtain as an air-raid warden's flashlight sweeps past | C |
| S31 | "It's worth more now than what I paid" | Card: each receipt line against today's lowest price, from the sources file. As of Nov 25: RTX 5090 $2,299.99 paid, about $6,200 to $6,550 now; 64GB DDR5-6000 CL30 $223.26 paid, $1,154.99 now; 4TB 9100 Pro $389.99 paid, about $771 now. Recapture on the price-card date | G |
| S32 | "from a well-stocked place" | The real UPS display climbs to overload; its alarm beep lands on the beat | C + A |

### Verse 4A (branch A: the mender)

| ID | Cue | Picture | Source |
| --- | --- | --- | --- |
| S33 | "The fancy box's song came out a little dull and flat" | Back to black-and-white. The raw 5090 snare plays solo under a waveform graphic showing the smeared hit | A + G |
| S34 | "So Grandpa's card came out the shed" | The old box wheeled back into frame and powered on | C |
| S35 | "just slower than the song" | Two clocks side by side: the song's running time and the 970's processing time, the second falling just behind, with a GPU-utilization dial at 100%, all from the run log and CSV | S + G |
| S36 | "Three and a half good gigs, my dears" | The memory bar from S16 returns, this time full and steady | G |
| S37 | "He stitched the snap into the snare" | Before/after: the raw snare, then the restored snare, with both waveforms | A + G |

### Verse 4B (branch B: the reader)

Used instead of S33–S37 if M2 finds YuE2's output clean.

| ID | Cue | Picture | Source |
| --- | --- | --- | --- |
| S33B | "He couldn't sing a note of it" | Back to black-and-white. The old box wheeled back into frame and powered on | C |
| S34B | "But give him just the sheet of tune" | Claude Code copies the approved score to the old box over SSH; the terminal shows its real file size | S |
| S35B | "It's just a page of letters" | The score's real ABC text scrolling in the terminal, then the same notes as the sheet-music page from S27c | S + G |
| S36B | "Enough to read the music" | The memory bar from S16 returns, barely touched, with the real VRAM reading from the CSV | G |
| S37B | "The tune the old man's humming" | The 970 plays the melody on a plain synth, thin and period-sounding, then the full band takes over for the final chorus | A + C |

### Final chorus and tag

| ID | Cue | Picture | Source |
| --- | --- | --- | --- |
| S38 | "Ration your RAM, darling" (restored mix) | Split frame: the old box still running at full utilization (branch A) or still playing the melody (branch B), the new box idle and done | C |
| S39 | "And my machine is helping too" | Someone warms their hands over the new box's exhaust like a coal stove | C |
| S40 | Tag patter | Two price cards: what each box costs to build today. The wattage and day counts in the patter appear as typed lines, from the logs | G |

## Transitions

Default is a straight cut on the beat. These are the exceptions.

| From → To | Transition | Why |
| --- | --- | --- |
| S02 → S03 | Projector flicker into the leader countdown | Opens the newsreel frame |
| S05 → S06 | Iris wipe | Period convention for moving from the real room into the newsreel world |
| S10 → S11 | Spinning-newspaper headline: "RATIONING BEGINS" | Marks the first chorus |
| S18 → S19 | Hard cut with the audio dropping to silence on the same frame | The failure has to feel abrupt and unedited |
| S19 → S20 | Hold, then a slow cut in silence | Lets the error be read |
| S22 → S23 | Time-lapse ends on daylight, straight cut | Morning after the vigil |
| S27 → S28 | Black-and-white blooms into Technicolor over 12 frames as the band enters | The new box can afford color |
| S32 → S33 | Color drains back to black-and-white as the UPS alarm stops | Act 3 belongs to the old box |
| S37 → S38 | Whip pan between the two machines, landing in the split frame | Joins the two acts |
| S40 → end card | Iris close | Closes the newsreel |

## Bookends, end card and vertical cut

**Bookends.** The video opens on both machines switched off (S01) and closes on the old box still at work, restoring the master (branch A) or playing the melody (branch B), while the new box sits idle (S38). No talking head and no narration beyond the announcer.

**End card (about 15 s), in order:**

1. The full generation and training logs for both machines, scrolling as typewriter text.
2. Totals from the logs: time and energy for each box's generation, and for the 970's Act 3 run; plus Act 2a's 73 rejected takes and 56.3 Wh.
3. The disclosure: "Song and newsreel generated locally; everything else is real." Add "Generation driven by Claude Code; every take chosen by hand," a still of the review page, the new box's take and score counts, any score edits made at the user's request, and the YuE2 license with its carve-out for generated content (in the sources).
4. Sources: every price, date and claim used on screen, with links, in small type.
5. *Optional, pending your call:* Sam Altman's Oct 30 remark that home DRAM sitting mostly idle is bad for global allocation, quoted exactly and attributed with the date and source. It goes here only, never in the song or the newsreel.
6. The series title.

**Vertical cut (9:16, 45–60 s).** Built from S11, S19–S21, S32 and S37: a ration-book chorus, the real failure and the settlement check, the UPS overload, then the before/after snare (branch A) or the 970 playing the score (branch B). Crop to the center of the 4:3 frame; captions move above the bottom safe area. Start on the error frame from S19 as the hook, then rewind to S11.

## Milestones, review gates and acceptance criteria

The user reviews at each gate before work continues.

| ID | Deliverable | Gate |
| --- | --- | --- |
| M0 | Old box: ACE-Step bring-up and its first-output intro | **Done** Nov 5 (production log 5–19) |
| M1a | New box, ACE-Step: 20 batches, 73 takes | **Closed** Nov 5 with no take chosen; becomes Act 2a footage |
| M1b | New box, YuE2 test: Verse 1 and the Chorus, 4 score seeds, plus one score from a hand-written chord chart; transposed to F# major if needed | **Review:** approve a score and choose a take; go or no-go for the whole song |
| M1c | The whole song on YuE2 | **Review:** every score approved and every take chosen |
| M2 | Raw master; round-trip check of YuE2's decoder (log-spectral distance and onset error against clean audio, plus a listen) | **Review:** choose Act 3 branch A or B. For A, retrain the restoration model on YuE2-decoder pairs, then check the improvement is audible |
| M3 | All footage in; transcription diff; timing map | Captions match the master as sung |
| M4 | Every **G** scene built in Remotion, reading from the logs and the sources file | No hard-coded numbers |
| M5 | Rough cut of the full video in the newsreel grade | **Review:** pacing, the failure beat, the turn from 2a to 2b and the Technicolor switch |
| M6 | Facts checked; end card and sources file complete, including the YuE2 license | **Review:** every number traced; decide on the optional quote |
| M7 | Final 16:9 master, 9:16 cut and captions | Acceptance criteria below |

**Acceptance criteria**

- Every on-screen number traces to a run folder, a log or a cited source in the sources file.
- Every score rendered on YuE2 was approved by the user first; every score edit was requested by the user, and both versions are kept.
- Every take in the master is one the user chose in `takes.json`; Claude Code chose none.
- Every run folder and `takes.json` are kept, including rejected scores and takes.
- The old box's failure footage is shown as recorded, without trims inside the error shot, and no YuE2 run is forced on the old box.
- Every **V** shot carries the censor stamp; no **C** or **S** shot does.
- No real logos, retailer pages or real people in the song or the newsreel.
- Captions match the master as sung.
- The disclosure line, the review-page still, the take and score counts and the YuE2 license appear in the end card or sources.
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

**Nov 25: YuE2 as a second generator.** At the user's request, YuE2 (M-A-P, released Sep 10, 2026) is set up on the new box as a second generator, chosen per request on the review page (production log 49). It first writes a melody-and-chord score, then renders the song from it, and each take's score is kept and shown on the page. It has no length, key or reference-audio input: in a test, its scores followed the asked-for 132 BPM but not F# major. No song takes from it yet. ACE-Step is no longer installed on the new box.
