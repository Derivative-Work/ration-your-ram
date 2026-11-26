# Ration Your RAM — mix package (2026-11-25)

The parts accepted on the review page, ready for a DAW. Everything in `mix/` is 48 kHz, 24-bit WAV and starts at
0 s, so dropping the three song files at the same position keeps them sample-aligned.

| File | What it is | Source (on the new box) |
| --- | --- | --- |
| `mix/01_song_full-mix.wav` | The chosen song take, as generated (reference). 203.36 s, stereo. Bit-identical to the FLAC. | `runs/new/song/20261125-144622-render/take-4_seed-1073551200.flac` (YuE2-3B, seed 1073551200) |
| `mix/02_song_vocals.wav` | Vocal stem of that take. One solo voice was asked for; check by ear. | MelBand RoFormer (`vocals_mel_band_roformer.ckpt`, audio-separator 0.48.0) |
| `mix/03_song_instrumental.wav` | Everything else (band) from the same split. | same |
| `mix/04_vo_intro.wav` | Intro voice-over, "Attention, home builders! Your memory is needed at the front." 4.32 s, mono. | `runs/new/vo_intro/20261125-200108/take-2_seed-1804750603.wav` (Qwen3-TTS VoiceDesign, "radio-baritone") |
| `mix/05_vo_tag.wav` | Tag voice-over, the cut 41-word tag. 17.52 s, mono. | `runs/new/vo_tag/20261125-212907/take-4_seed-1805541714.wav` (Qwen3-TTS Base, cloned from the intro take) |
| `originals/` | The two voice-overs exactly as generated (24 kHz mono); `mix/` has them resampled to 48 kHz (soxr). | |
| `score/score.abc` | The approved YuE2 score the song was rendered from (version A of score 1). `score_inspect.json` lists every note and chord. | `runs/new/song/20261125-135443-edit/score-1_seed-435847401` |
| `licenses/` | YuE2 (two differing copies, see their README), Qwen3-TTS (Apache 2.0), audio-separator (MIT). | |
| `manifest.json` | Run ids, seeds, models, and sha256 of every file and its source. | |

## Timing and key (for placing the voice-overs and setting the harmonizer)

- **Key: C major.** The score is written in C (`K:C`); the audio's key estimate for this take is C major.
- **Tempo: written 102 BPM in 2/4** (a bar every 1.176 s). The take runs slightly fast against the score: 203.36 s
  against 205.88 s as written, an average of about 103.3 BPM, and YuE2's timing isn't locked to the grid, so expect
  some drift if you snap to a fixed tempo.
- **Intro bed:** 0 s to the first sung word at about 10.7 s (Whisper; the vocal stem passes −40 dBFS at 11.3 s).
  The intro voice-over is 4.32 s (speech about 4.1 s).
- **Tag bed:** from the end of the singing at about 182.8 s (vocal stem last above −40 dBFS) to the end at 203.36 s:
  20.5 s. The tag voice-over is 17.52 s. The bed is instrumental (the vocal stem is −67 to −94 dBFS there).
- Where exactly the voice-overs sit is yours to decide.

## Notes

- **Stems:** vocals + instrumental sum back to the full mix within −37.4 dBFS (the full mix is −16.7 dBFS RMS), so
  recombined stems differ very slightly from `01`. The vocal stem is essentially silent over both beds.
- **Tag ending:** a pitch measure flagged this take's last phrase ("Unless you already have") as falling much further
  than the others (about 14 semitones), which may be vocal fry or a measuring error.
- **Numbers sung or spoken** come from the logs (828 W, 174 W) and the brief's price date (November 25); see
  `docs/sources.md` in the repo. The sources file is still a draft.
- **Disclosure:** the song (YuE2), its score, and the announcer (Qwen3-TTS) are generated; the end card should say so.
- **Licenses still open:** the copy of YuE2's license bundled with the weights is plain CC BY-NC 4.0, and the creator
  permission is only in the code repository's copy (`licenses/YuE2-licenses-README.md`). The RoFormer model's
  own license wasn't stated where it was downloaded from.
