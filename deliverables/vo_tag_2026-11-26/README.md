# Tag voice-over without Act 3 (chosen take 3)

- `vo_tag_take-3_48k.wav`: 48 kHz, 24-bit mono, 17.20 s. It was resampled from the 24 kHz original with ffmpeg's soxr (`aresample=resampler=soxr:precision=28`), the same way as the Nov 25 mix package. Peak −2.64 dBFS; speech runs from 0.35 s to 17.08 s in the file.
- `originals/take-3_seed-1948800634.wav`: the take as generated (24 kHz). Source: `runs/new/vo_tag/20261126-155732`, Qwen3-TTS Base 1.7B in clone mode, in the voice of the chosen intro take. Seed 1948800634. Chosen on the review page on 2026-11-26 at 16:08.
- Text: "This message was generated locally on one well-fed machine drawing eight hundred twenty-eight watts. Results not typical. Prices as of November twenty-fifth. Supplies limited. Supplies have been limited since the fall of twenty twenty-five. Please do not hoard. Unless you already have."
- Placement in the preview (`audio/preview/20261126-160009-act3-cut/preview_take-3.flac`):
  - The file starts at 146.431 s on the cut timeline (184.779 s on the uncut rough mix), so its speech starts where the old tag's did (185.129 s uncut).
  - Its speech ends at 163.511 s cut; the tag bed ends at 165.012 s cut (203.36 s uncut).
  - In the stems it sits at 0 dB, and the rough mix sums the stems at −3 dB.

| file | sha256 |
| --- | --- |
| vo_tag_take-3_48k.wav | b07b9ab931c5b7ccb106c0381d5c02b3c05b69145ac518381f8e775ec2d06cb8 |
| originals/take-3_seed-1948800634.wav | 1aa5554a195c637af8a147da447297b703af41debb350bc60d01897a0982c7fc |
