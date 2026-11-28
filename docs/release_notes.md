A cheerful 1940s home-front jingle about rationing memory for the AI buildout, cut as a wartime newsreel, and made locally on two real PCs: an old box with a GTX 970 that couldn't run the song model, and a new box with an RTX 5090 whose parts are now worth more than was paid for them. YuE2 made the song on the RTX 5090; a human mixed it in Logic Pro and added the harmonies and oohs with Tuna Fish, their harmonizer. Claude wrote the words, and Claude Code (Opus 5.5) produced the video with Remotion, Blender, FLUX.2 [dev], LTX-2.3 and Qwen3-TTS. Every run was logged, watts included, and every human action is in [log/human_interventions.md](https://github.com/Derivative-Work/ration-your-ram/blob/main/log/human_interventions.md).

AI-generated satire. Every claim and number on screen is listed with its source in [docs/sources.md](https://github.com/Derivative-Work/ration-your-ram/blob/main/docs/sources.md); the prices were read on November 27, 2026. Who has a stake: Claude, made by Anthropic, wrote the lyrics, and Anthropic's models run in the kind of data center the song is about. See the [README](https://github.com/Derivative-Work/ration-your-ram#ration-your-ram).

**Watch:** [the video](https://youtu.be/CSNvI1Ey5gQ)

## Files

| File | What |
| --- | --- |
| `ration_your_ram.mp4` | The video, 3:49, H.264 1440×1080 (4:3), 24 fps, AAC: the YouTube upload file itself |
| `ration_your_ram_short_chorus.mp4` | Short 1, 20 s, 1080×1920: the first chorus |
| `ration_your_ram_short_bridge.mp4` | Short 2, 44 s, 1080×1920: the bridge's last line, the UPS overload, the final chorus and the tag |
| `ration_your_ram.en.srt`, `…_short_chorus.en.srt`, `…_short_bridge.en.srt` | Captions: the lyrics as sung and the announcer's lines |
| `ration_your_ram_thumbnail_A.png` … `_D.png` | The four thumbnail options, 1280×720 |
| `inputs-mix.tar` | The human's mixes and their stems, from the rough mix of November 25 to the master of November 27 (33 files) |
| `takes-yue2-voice.tar` | Every YuE2 take, chosen or not: the song and the piano cover; and every take of the announcer (76 files) |
| `takes-acestep.tar` | Every ACE-Step take: Act 2a's 73 on the new box, the old box's intro and the bring-up runs on both boxes (264 files) |
| `pictures.tar` | Every generated still, clip and cutout, used or not, and the review page's captures (60 files) |
| `footage.tar` | The two live shots as the video uses them: the old box's panel, fans and thumb screw (S09), and the UPS display through its overload (S32) |
| `SHA256SUMS` | Checksums for every file above; the files inside the tars are in `MANIFEST.sha256` |

Each run's record (its `run.json`, power and memory logs, terminal recording and scores) is in the repository; the tars carry the audio and pictures git doesn't hold. [`scripts/release.sh`](https://github.com/Derivative-Work/ration-your-ram/blob/main/scripts/release.sh) builds this release and says what it leaves out: the receipt and the full screen recording (the video shows them cropped and redacted), the camera originals, and everything that regenerates from the logged commands.

Video and assets: [CC BY-NC-SA 4.0](https://github.com/Derivative-Work/ration-your-ram/blob/main/LICENSE-media.md) · Code: [MIT](https://github.com/Derivative-Work/ration-your-ram/blob/main/LICENSE). Part of the series **Derivative Work**: [youtube.com/@DerivativeWork](https://youtube.com/@DerivativeWork) · [github.com/Derivative-Work](https://github.com/Derivative-Work).
