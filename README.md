# Ration Your RAM

**AI-generated satire.** A cheerful 1940s home-front jingle about rationing memory for the AI buildout, cut as a wartime
newsreel. RAM prices have climbed six times their low, more than half of 2026's DRAM goes to data centers, and the
shortage is forecast to last until 2030; the newsreel asks the home front to ration its RAM, and the song is sung by a
machine with plenty of it.

It was made locally, on two real PCs. The old box, with a 2014 CPU and a GTX 970 with 3.5 GB of fast memory, couldn't run
the song model (YuE2 asks for 24 GB). The new box, an RTX 5090 bought in August 2025, made the song, the announcer and
the pictures, and its parts now cost two and a half to almost five times what was paid for them. Every run was logged,
watts included, and the end card adds them up.

**Who made it, and who has a stake:** the lyrics were written by Claude and the video made by Claude Code, both from
Anthropic, an AI company whose models run in the kind of data center the song is about. The disclosure card says what
was generated, rendered, drawn and real.

**Watch it on YouTube:** the link goes here after upload · [the release](https://github.com/Derivative-Work/ration-your-ram/releases/tag/v1.0)
(the files: the video, the two Shorts, subtitles, the thumbnail options, the mixes and the production archive)

This repository is the production record the video's credits point to. Claude Code drove the generation, built the
scenes and graphics, and cut the video. A human approved each milestone, chose every score and take, mixed the master
and added the harmonies and oohs, filmed the real footage, recorded the screen, supplied the receipt and the parts lists,
and reviewed every source. Each of those interventions is logged.

**The production log is written by the agent and is a record, not a statement of fact about any company:** where it
discusses a fact, [`docs/sources.md`](docs/sources.md) is the reference.

## How it was made

| Stage | What | Tools |
| --- | --- | --- |
| Lyrics and plan | Written with Claude in the [planning chat](docs/planning_chat/planning_chat.md); the [brief](docs/brief.md) | Claude |
| Song | Whole-song scores and takes on the new box; the human approved a score (edited at their request into version A) and chose take 4 | YuE2 (M-A-P) on an RTX 5090 |
| Act 2a | The first band: 73 takes in 20 batches, none chosen, shown as a review page and a key chart | ACE-Step 1.5 |
| The old box | One finished run (the intro) and the requirement check, recorded as they ran | ACE-Step 1.5 on a GTX 970; `nvidia-smi` |
| Mix | The human's master from the stems: harmonies and oohs added, the tag re-voiced, the UPS's alarm from the camera's audio | Logic Pro; Tuna Fish (the human's harmonizer model); MelBand RoFormer and Demucs for the stems |
| Announcer | A designed voice, the intro and the tag | Qwen3-TTS |
| Piano under the end card | A YuE2 instrumental cover of the song, its score reharmonized with fills by Claude Code | YuE2 |
| Stills and clips | Three moving shots and their keyframes; the period monitors | FLUX.2 [dev] and LTX-2.3 in ComfyUI |
| Rendered scenes | The band, posters, ration books, boxes, rooms and family | Blender 5.2 (Eevee) |
| Graphics and edit | Every chart, card, caption and cut; the film grade | Remotion 4 |
| Logging | Every GPU run with both GPUs' power and memory and the new box's UPS at the wall | `scripts/gen.py`, `scripts/logged.py` |
| Checks | Every on-screen claim with its source; the human's source review (Nov 28, 2026) | a human |

## Real footage and records

The disclosure card lists them; none is generated.

- **The screen recording** (the parts' prices today, the review page's tabs closing): the human's Mac, shown as recorded
  with one censor bar over another creator's video in YouTube's suggestions.
- **The receipt** (Aug 20, 2025): the human's Micro Center receipt, redacted before rendering. The original isn't in the
  repository.
- **Both machines' terminals and logs**, typeset from their own `terminal.cast` recordings and run folders.
- **The review page** where the human chose every take ([`scripts/review_server.py`](scripts/review_server.py)).
- **Two live shots:** the old box's side panel going on, its thumb screws and its fans dusted (S09), and the new box's
  UPS display through an overload (S32), with the UPS's own alarm in the mix.

## Sources

[`docs/sources.md`](docs/sources.md) lists every claim and number in the video with its source and the words that support
it, as the human checked them on Nov 28, 2026. How each figure was found and derived is in
[`docs/sources_notes.md`](docs/sources_notes.md).

## Where things are

- [`log/production_log.md`](log/production_log.md): every generation, training run, render and analysis, with the
  command, inputs, outputs and energy.
- [`log/human_interventions.md`](log/human_interventions.md): every human action, in the human's words.
- [`docs/brief.md`](docs/brief.md): a plain-text mirror of the brief (shot list, look, lyrics, gates). The planning chat is
  in [`docs/planning_chat/`](docs/planning_chat/); the machines in [`docs/setup.md`](docs/setup.md).
- [`config/`](config/): the song's sections and prompts (`song.toml`), prices, claims, captures, the end card's text
  (`credits.json`) and the Short (`short.json`).
- [`runs/`](runs/), [`runs_bringup/`](runs_bringup/), [`runs_aux/`](runs_aux/): every logged run's record, `run.json`
  with its power and memory logs and terminal recording. [`takes.json`](takes.json): every choice made on the review page.
- [`scenes/blender/`](scenes/blender/): the rendered scenes. [`video/src/`](video/src/): the graphics and the edit.
  [`shots/`](shots/): the still and clip prompts with their seeds.
- [`scripts/`](scripts/): one script per step, each documented at the top. [`patches/`](patches/): the changes that got
  ACE-Step and the restoration model running on the GTX 970.
- [`deliverables/`](deliverables/): the captions files, the printable props and the mix packages.
- [`METADATA.md`](METADATA.md): the YouTube title, description, tags and settings, and the checklist before upload.

## Reproducing it

Large files (audio, footage, stills, renders, weights and the videos) are not in git;
[`MANIFEST.sha256`](MANIFEST.sha256) lists them with checksums. The production archive is the
[v1.0 release](https://github.com/Derivative-Work/ration-your-ram/releases/tag/v1.0), built by
[`scripts/release.sh`](scripts/release.sh): the upload files, the human's mixes and stems, every YuE2, ACE-Step and
announcer take, every generated still and clip, and the two live shots as cut. The steps, in order, with their exact
commands, are in the production log.

- The song can't be regenerated exactly: YuE2's takes come from seeds that the run folders record, but the master is the
  human's mix in Logic Pro.
- The receipt and the full screen recording aren't in the repository (they show the human's purchase and browser); the
  crops the video uses are listed in the manifest.
- Tuna Fish, the harmonizer, isn't published yet. The restoration model's work (Act 3, cut) used
  [music-deslop](https://github.com/Derivative-Work/music-deslop).

## Licences

- **Video and assets:** [CC BY-NC-SA 4.0](LICENSE-media.md). That file lists what it covers and what it doesn't (the
  generators' terms, the fonts, the vendored kits, the real records and third-party pages, the sources).
- **Code:** [MIT](LICENSE). Rendering it needs [Remotion](https://www.remotion.dev), which has its own licence: free for
  individuals, small companies and non-profits.

## Credits

- **Words:** Claude (Anthropic), in the [planning chat](docs/planning_chat/planning_chat.md).
- **Music:** YuE2 (M-A-P) on the RTX 5090: score 1, version A, take 4. **Mix, harmonies and oohs:** the human, using
  Apple Logic Pro and Tuna Fish, a harmonizer vibe-coded with Claude and trained on the new box.
- **Piano cover:** YuE2 on the RTX 5090. **Reharmonization and fills:** Claude Code (Opus 5.5).
- **Announcer:** Qwen3-TTS, a designed voice. **Act 2a and the old box's intro:** ACE-Step 1.5.
- **Stems:** MelBand RoFormer (audio-separator) and Demucs.
- **Stills and moving shots:** FLUX.2 [dev] (Black Forest Labs) and LTX-2.3 (Lightricks) in ComfyUI.
- **Rendered scenes:** Blender; the probes from Sandbox Rhapsody and Not Yet; people from Ever Present's figure library
  (MakeHuman), by way of All Systems Operational.
- **Edit, graphics and code:** Claude Code with Opus 5.5 (Remotion).
- **Type:** [Oswald](https://fonts.google.com/specimen/Oswald), [Courier Prime](https://fonts.google.com/specimen/Courier+Prime)
  and [Noto Music](https://fonts.google.com/noto/specimen/Noto+Music) (SIL Open Font License 1.1).
- **Real footage:** the human.

A series: **Derivative Work** — [youtube.com/@DerivativeWork](https://youtube.com/@DerivativeWork) ·
[github.com/Derivative-Work](https://github.com/Derivative-Work).
