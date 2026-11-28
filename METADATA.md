# Upload metadata

YouTube metadata for the main video and its two vertical Shorts, ready to paste at upload. Written by the agent; the
human uploads, on or before Cyber Monday (Monday, Nov 30, 2026).

**Before uploading:**
- **Sources review:** done by the human on Nov 28, 2026 ([`docs/sources.md`](docs/sources.md)). Any later change to a
  card means re-rendering.
- **Re-check the prices** the day before. They were read on Nov 27, 2026 (Black Friday), and the tag says "Prices as of
  November twenty twenty-six". Above all "six times its low" (Tom's Hardware's RAM price tracker: $439 against $72): if
  it has moved, the RAM chart, thumbnail B and the text below take the new reading; the lyric stays.
- **Make the repository public.** The end card and every description link to
  https://github.com/Derivative-Work/ration-your-ram, which is private until then.
- **Intervention count.** The credits card counts the entries in `log/human_interventions.md` (160 in this render). If
  more are logged before upload, rebuild (`python3 scripts/build_facts.py`), re-render the end card, and update the
  number in the description.
- **Pick a thumbnail** from `deliverables/thumbnails/` (A–D, below).
- **After Cyber Monday,** switch the title (and thumbnail B, if used) to an evergreen one: the dates stop helping a week
  later.
- **After upload:** put the video's link in the README and the Shorts' footer below. Done: https://youtu.be/CSNvI1Ey5gQ (uploaded by the
  human, 2026-11-28), in the README, the release notes and the Shorts' footer.

---

## Main video (4:3, 1440×1080, 24 fps)

**File:** `deliverables/ration_your_ram.mp4` (3:48.8). Captions: `deliverables/ration_your_ram.en.srt`.

### Title

Clickbait-adjacent, each true to the record. For release week, the first; afterwards, the last.

| # | Title | Characters | Pairs with | Why it's true |
| --- | --- | --- | --- | --- |
| 1 (recommended for Cyber Monday) | `This Cyber Monday, Ration Your RAM: a 1940s PSA for the AI memory shortage` | 74 | B or A | A public-service parody; 57% of 2026's DRAM goes to data centers (Counterpoint) |
| 2 | `RAM Hit 6× Its Low Price on Black Friday. A 1940s Newsreel Says: Ration It.` | 75 | B | $439 against $72 for a 32GB DDR5-6000 kit, read on Nov 27, 2026 (Tom's Hardware) |
| 3 | `My PC Is Worth More Than I Paid for It. So It Sang Me a Rationing Song.` | 71 | C | RTX 5090: $2,299.99 paid (Aug 2025), $5,799.99 lowest on Nov 27; the song was made on it |
| 4 | `Don't Panic-Buy RAM This Cyber Monday (an AI-made 1940s PSA)` | 60 | A | The song's own message: "Please do not hoard." Satire, not buying advice |
| 5 (evergreen) | `Ration Your RAM — a 1940s home-front jingle for the AI memory shortage` | 70 | D or A | — |

Avoid "AI ate all the RAM": more than half goes to data centers, not all of it, and not all of that is AI.

### Thumbnail options

Rendered from `video/src/Thumbnail.jsx` (`npx remotion still src/index.jsx Thumb-A … --frame=720`; B and C at frame 0,
D at 768), 1280×720, in `deliverables/thumbnails/`. Every number is from `facts.json`.

| Option | Picture | Text | Notes |
| --- | --- | --- | --- |
| **A** | The newspaper from the video: THE DAILY ALLOCATION, "RATIONING BEGINS", the Altman quote | PUBLIC SERVICE MESSAGE · RAM IS / RATIONED / NOW · close your tabs, citizen | The premise in four words; reads as period satire. |
| **B (recommended for Cyber Monday)** | Two bars: $72 (its low) and $439 (Nov 27) | BLACK FRIDAY PRICE · RAM: 6.1× ITS LOW · 32GB DDR5-6000 kit, Tom's Hardware, Nov 27, 2026 | The most clickable and the most dated. True: the reading was taken on Black Friday. Swap after release week. |
| **C** | Big prices | RTX 5090 · WORTH MORE THAN I PAID · $2,300 → $5,800 | Rounded to the dollar from $2,299.99 and $5,799.99 (PCPartPicker, Nov 27). |
| **D (evergreen)** | The full ration book from S11, its 512 MB stamps | RATION YOUR RAM · a 1940s jingle for the RAM shortage | The brand; works with any title. |

### Description

```
AI-generated satire.

A cheerful 1940s home-front jingle, cut as a wartime newsreel, about rationing memory for the AI buildout. RAM prices have climbed six times their low, more than half of 2026's DRAM goes to data centers, and the shortage is forecast to last until 2030. So the newsreel asks the home front to ration its RAM, and the song is sung by a machine with plenty of it.

It was made locally, on two real PCs. The old box, with a 2014 CPU and a GTX 970 with 3.5 GB of fast memory, couldn't run the song model, which asks for 24 GB. The new box, an RTX 5090 bought in August 2025, made the song, the announcer and the pictures, and its parts now cost two and a half to almost five times what was paid for them. Every run was logged, watts included: 5.9 kWh in all.

The lyrics were written by Claude and the video made by Claude Code, both from Anthropic, an AI company whose models run in the kind of data center the song is about. A human chose every score and take, mixed the master, filmed the real footage and checked every source; all 160 of their interventions are logged in the repository:
https://github.com/Derivative-Work/ration-your-ram

CHAPTERS
0:00 Attention, home builders
0:10 Verse 1: the fabs have gone to war
0:29 Chorus: ration your RAM
0:49 Verse 2: four whole gigs
1:18 Verse 3: the corner shop
1:36 The first band, and a cellar full of chips
2:06 Final chorus
2:26 The tag: one well-fed machine
2:45 What it took
2:57 What's generated, rendered, drawn and real
3:20 Sources
3:35 Credits

WHAT'S REAL
• Real: the creator's screen recording and receipt, both machines' terminals and logs, the review page where every take was chosen, two live shots and the UPS's overload alarm.
• Generated by AI on the two machines: the song and the piano under the end card (YuE2), the announcer (Qwen3-TTS, a designed voice, no real person's), three moving shots and their stills (LTX-2.3, FLUX.2 [dev]) and the period monitors (FLUX.2 [dev], badged GENERATED LOCALLY). The harmonies are AI too: Tuna Fish, the creator's harmonizer.
• Rendered in Blender, with no AI image model: the band, posters, ration books, boxes, rooms and family (stamped RENDERED LOCALLY).

THE NUMBERS (as of Black Friday, Nov 27, 2026)
• RTX 5090: $2,299.99 paid (Aug 20, 2025), $5,799.99 now. 64GB DDR5-6000 CL30: $223.26, now $1,049.99. 4TB 9100 Pro: $389.99, now $975.
• A 32GB DDR5 kit: $72 at its lowest, $439 now (Tom's Hardware's RAM price tracker).
• 57% of 2026's DRAM goes to data centers (Counterpoint Research).
• "We expect the industry-wide supply shortfall to persist at over 20 percent through 2030" (SK Group's chairman, via The Korea Times).
• Sam Altman, on Cheeky Pint (Oct 29, 2026): "…it's quite terrible to have everybody have a bunch of the world's limited supply of DRAM sitting in their own computer."
Every claim, with its source: https://github.com/Derivative-Work/ration-your-ram/blob/main/docs/sources.md

CREDITS
Words: Claude (Anthropic)
Music: YuE2 (M-A-P) on the RTX 5090 · mix, harmonies and oohs: the creator, using Apple Logic Pro and Tuna Fish, a harmonizer vibe-coded with Claude and trained on the new box
Piano cover: YuE2, reharmonized by Claude Code
Announcer: Qwen3-TTS, a designed voice · Act 2a: ACE-Step 1.5
Stills and moving shots: FLUX.2 [dev] and LTX-2.3 in ComfyUI · rendered scenes: Blender
Edit, graphics and code: Claude Code with Opus 5.5 (Remotion)
Type: Oswald, Courier Prime and Noto Music (SIL OFL)

Video and assets: CC BY-NC-SA 4.0 · Code: MIT
Satire. Not affiliated with or endorsed by any company named here.

#AIgenerated #musicvideo #satire
```

The description is under YouTube's 5,000 characters (checked by length). If an edit pushes it over, shorten THE NUMBERS
first; every line of it is in `docs/sources.md`.

### Tags

Paste as one comma-separated line:

```
Ration Your RAM, RAM shortage, RAM prices, Cyber Monday, Black Friday, DRAM, memory shortage, AI data centers, RTX 5090, GTX 970, PC building, home-front, 1940s, newsreel, jingle, AI music video, AI generated, AI satire, YuE2, Claude, Claude Code, Qwen3-TTS, FLUX.2, LTX-2.3, Blender, Remotion, Derivative Work
```

### Settings

| Setting | Value |
|---|---|
| Category | Music |
| Audience | Not made for kids |
| Altered or synthetic content | **Yes.** The song, the singing voice and the announcer are AI-generated, and the scenes are generated or rendered. The disclosure card says which. |
| Language / caption language | English / English |
| Captions | Upload `deliverables/ration_your_ram.en.srt` as English subtitles (35 cues: the lyrics as sung and the announcer's lines). The burned-in captions carry the sung lines only. |
| License | Standard YouTube License. YouTube's only Creative Commons option is CC BY, which would drop the NC-SA terms; the description states the licence instead. |
| Thumbnail | From `deliverables/thumbnails/` (the human's pick of A–D). |
| Chapters | From the description (first at 0:00, each 10 s or longer). |
| End screen | Over the last 5 s (from 3:44): the credits' last 3.7 s and the title card (1.3 s, with the series' links). YouTube's minimum is 5 s, so place its elements clear of the credits' lines (the right half is free below them), or hold the title card longer. The end cards run a third of their reading time (user, Nov 28: "if folks want to read it in detail without skimming, they can pause the video"). |
| Comments | Open. |
| Visibility | Unlisted for a check pass, then public. |

---

## Vertical Shorts (9:16, 1080×1920)

Two Shorts, each a stretch of the master (`config/shorts.json`, `video/src/Short.jsx`): the newspaper, the cards and the
UPS shot are shown whole on a dark ground; the book, the drawer and the family fill the height; the captions sit above
the player's bottom bar, clear of its buttons. Upload them after the main video, so their footer can link to it.

Settings as the main video: Music; not made for kids; altered or synthetic content: yes; English captions from each
Short's SRT; Standard YouTube License. Related video: the main video. No thumbnails; the app picks a frame.

**Shared footer** (end of every description):

```
Full video, with what's real and every source: https://youtu.be/CSNvI1Ey5gQ
Production log, with every run and every human intervention: https://github.com/Derivative-Work/ration-your-ram
Words: Claude (Anthropic) · Music: YuE2 · Video: Claude Code
Video and assets CC BY-NC-SA 4.0. Satire; not affiliated with any company named.

#AIgenerated #satire #Shorts
```

**Shared tags:**

```
Ration Your RAM, RAM shortage, RAM prices, Cyber Monday, Black Friday, DRAM, RTX 5090, 1940s, newsreel, AI music, AI generated, AI satire, YuE2, Claude, shorts
```

### 1. "chorus" (the first chorus)

Master frames 697–1178, **20.1 s**. File `deliverables/ration_your_ram_short_chorus.mp4`, captions
`deliverables/ration_your_ram_short_chorus.en.srt` (5 cues). The newspaper (THE DAILY ALLOCATION, "RATIONING BEGINS"),
the full ration book, the browser's tabs closing, WHO'S IT SERVING?, and the book with its stamps gone, the black slow one
torn away last.

**Title** (pick one):
```
Close all your tabs like a good citizen can. #Shorts
```
- `Cyber Monday PSA: RAM is rationed now. Close your tabs. #Shorts`
- `A 1940s newsreel says your RAM is needed at the front #Shorts`

**Description** (then the footer):
```
AI-generated satire. More than half of 2026's DRAM goes to data centers (Counterpoint Research), so a 1940s newsreel asks the home front to close its tabs. The first chorus of Ration Your RAM, made locally on an RTX 5090.
```

### 2. "bridge" (the bridge, the final chorus and the tag)

Master frames 2908–3961, **43.9 s**. File `deliverables/ration_your_ram_short_bridge.mp4`, captions
`deliverables/ration_your_ram_short_bridge.en.srt` (10 cues). "So I'm singing you this rationing song from a
well-stocked place" over the price card, the UPS overload with its alarm, the final chorus over the hoarder's drawer and
the family, and the tag's price cards and jokes.

**Title** (pick one):
```
My PC is worth more now than what I paid for it. #Shorts
```
- `Black Friday: my RAM costs 4.7× what I paid for it #Shorts` (64GB DDR5-6000 CL30: $223.26 paid, $1,049.99 on Nov 27)
- `Ration your RAM, darling. The machine singing it has plenty. #Shorts`

**Description** (then the footer):
```
AI-generated satire. The RTX 5090 that made this song cost $2,299.99 in August 2025; on Black Friday 2026 the lowest price was $5,799.99, and its 64GB of RAM went from $223.26 to $1,049.99. So it sings you a rationing song from a well-stocked place, with its UPS filmed in overload. The bridge and final chorus of Ration Your RAM.
```
