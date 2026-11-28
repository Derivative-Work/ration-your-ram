# Licence for the video and its assets

Copyright 2026 Albert Armea.

"Ration Your RAM" (the video) and its assets are licensed under the
[Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International licence](https://creativecommons.org/licenses/by-nc-sa/4.0/)
(CC BY-NC-SA 4.0). The full legal code is in [LICENSES/CC-BY-NC-SA-4.0.txt](LICENSES/CC-BY-NC-SA-4.0.txt).

The code is under the MIT licence instead: see [LICENSE](LICENSE).

## What this covers

- The video and its two Shorts, with their captions files, and the thumbnails.
- The music: the YuE2 scores and takes (the song and the piano cover) and their stems, the ACE-Step takes (Act 2a and
  the old box's intro), the human's mix and its stems, and the announcer's takes (Qwen3-TTS).
- The generated stills and clips, as picked and as the edit uses them; the Blender renders; the printable props in
  `deliverables/`.
- The live footage the human filmed (the old box's case and fans, the UPS display), as cut into the video.
- The on-screen text: the cards, captions, end card and credits, and the frames the code renders from them.
- The production record, written by the agent: the logs under `log/`, the run records, the prompts under `shots/`, the
  timing maps and the documents under `docs/`, including the planning chat in `docs/planning_chat/`.

## What this doesn't cover

- **Code** (`scripts/`, `video/src/`, `scenes/blender/`, `review/`, `comfy/api/`, `config/` and the build files): MIT, see
  [LICENSE](LICENSE). Where a source file holds both code and on-screen text or design, the code is MIT and the frames it
  renders are CC BY-NC-SA.
- **Remotion** (4.0.547), which renders the video from `video/src/`, isn't part of this repository. It is used under its
  own [Remotion License](https://www.remotion.dev/license): free for individuals, small companies and non-profits; larger
  companies need a company licence to render this project.
- **The generative models.** None is included. Their outputs are offered here as far as each model's terms allow, and
  those terms are listed with links in [docs/sources.md](docs/sources.md) ("The models and their licences"): YuE2's
  weights are CC BY-NC 4.0 (the code repository's licence adds an individual-creator permission; both texts are in
  `runs/licenses/`), ACE-Step 1.5 is MIT, Qwen3-TTS is Apache 2.0, FLUX.2 [dev] is under the FLUX Non-Commercial License,
  LTX-2.3 under the LTX-2 Community License, the MelBand RoFormer weights are MIT and Demucs's six-source weights CC BY-NC.
- **Tuna Fish's training data.** The harmonies come from the human's harmonizer model, trained on VocalSet v1.2
  (CC BY 4.0), the Choral Singing Dataset, the ESMUC Choir Dataset and the Cantoría Dataset (each CC BY-NC 4.0 by its own
  record) and on the human's own recordings. The datasets aren't included; their citations are in
  [docs/sources.md](docs/sources.md).
- **The vendored kits** in `scenes/blender/vendor/`: Sandbox Rhapsody's probe kit and look, Not Yet's look, and All
  Systems Operational's people kit, each by the same author, MIT (the `LICENSE` in each folder). The figure library they
  build (`assets/vendor/aso/`, not in git) comes from MakeHuman's CC0 system assets, with the MPFB add-on under its own
  licence.
- **The ComfyUI workflow template** (`comfy/api/video_ltx2_3_i2v.api.json`, the API form of ComfyUI's `video_ltx2_3_i2v`
  template): from Comfy Org's `comfyui-workflow-templates` package, MIT, copyright 2023-present Comfy Org.
- **The patches** in `patches/` are changes to ACE-Step (MIT) and music-deslop (Apache 2.0), under those projects'
  licences.
- **Fonts:** Oswald, Courier Prime and Noto Music, each under the SIL Open Font License 1.1 by its authors, loaded through
  `@remotion/google-fonts`; they aren't in this repository.
- **The real records.**
  - The receipt is the human's, shown redacted; the original isn't included.
  - The screen recording shows other sites' pages (Micro Center, Newegg, PCPartPicker, pgrid.app, Tom's Hardware,
    YouTube, Cheeky Pint) as a record, cropped, with one censor bar over another creator's video. The full recording
    isn't included, and those pages aren't licensed here.
  - The text of the PCPartPicker lists in `footage/pcpartpicker_2026-11-27/` is PCPartPicker's output, kept as a record.
  - The terminals and `nvidia-smi` readings are records of those tools running on the production machines.
- **The sources.** The news reports, trackers, filings and statements behind the numbers, including Sam Altman's words on
  Cheeky Pint, are quoted or summarised as a record, with links in [docs/sources.md](docs/sources.md). They aren't
  reproduced or licensed here.

## Attribution

Credit "Ration Your RAM" by Albert Armea, made with Claude Code (Opus 5.5) and YuE2, licensed CC BY-NC-SA 4.0, with a
link to https://github.com/Derivative-Work/ration-your-ram.
