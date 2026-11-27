# Tag voice-over, "November twenty twenty-six" (chosen take 2)

- `vo_tag_take-2_48k.wav`: 48 kHz, 24-bit mono, 16.56 s. Resampled from the 24 kHz original with ffmpeg's soxr (`aresample=resampler=soxr:precision=28`), the same way as the Nov 26 tag. Peak −3.92 dBFS. Speech runs from 0.48 s to 16.54 s in the file, so it ends 20 ms before the file does; there is no silent tail to trim.
- `originals/take-2_seed-121669358.wav`: the take as generated (24 kHz). Source: `runs/new/vo_tag/20261127-155733`, Qwen3-TTS Base 1.7B in clone mode, in the voice of the chosen intro take. Seed 121669358. Chosen on the review page on 2026-11-27 (`takes.json`).
- Text: "This message was generated locally on one well-fed machine drawing eight hundred twenty-eight watts. Results not typical. Prices as of November twenty twenty-six. Supplies limited. Supplies have been limited since the fall of twenty twenty-five. Please do not hoard. Unless you already have."
- Placement: the Nov 26 take's speech started 0.35 s into its file; this one's starts 0.48 s in. To start the speech where the old tag's did, put this file 0.13 s earlier than the old one. It is 0.64 s shorter (speech 16.06 s against 16.69 s); the pause before "Unless" is about 190 ms (180 ms before).

| file | sha256 |
| --- | --- |
| vo_tag_take-2_48k.wav | ae92a645ef8373745e4f93442c94915b05f3e9640695d1f4c74a60dc3f526547 |
| originals/take-2_seed-121669358.wav | 317ea4ff3ad38e26df56a17437826ca246a31eca665247e4c64451c9e17d9c68 |
