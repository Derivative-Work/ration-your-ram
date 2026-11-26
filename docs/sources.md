# Sources (draft)

Claude Code drafts this file; the user approves each entry (brief, Inputs). Every sung or on-screen number needs an
entry with where it came from. Entries marked **needs link** have no URL in the repo yet.

## Model license

- **YuE2 weights and the creator carve-out.** `runs/licenses/` (production log 51): the weights' bundled license
  (CC BY-NC 4.0) and the code repository's `MODEL_LICENSE` with the "Individual creator permission" (2026-09-16).
  The two differ; see `runs/licenses/README.md`. Repo: https://github.com/multimodal-art-projection/YuE ·
  weights: https://huggingface.co/m-a-p/YuE2-3B (revision `8f24312f`).

## Stem separation

- **Vocal/instrumental split of the chosen take** (production log 57): python-audio-separator 0.48.0 (MIT, https://github.com/karaokenerds/python-audio-separator) with `vocals_mel_band_roformer.ckpt`, MelBand RoFormer by Kimberley Jensen, downloaded from UVR's model repository (https://github.com/TRvlvr/model_repo). **License of the model weights: needs checking** (not stated in what was downloaded).

## Tag numbers (config/song.toml [placeholders], production log 51)

- **828 watts** ("one well-fed machine drawing … watts"): the highest UPS reading over generate on a new-box run with a
  complete UPS log, `runs/new/song_take/20261105-212402/run.json` (`energy_generate.ups.peak_power_w`, 0 failed
  readings). An ACE-Step run (Act 2a); user: "Use the previous generations' numbers". Refresh from the YuE2 song's own
  runs if the user wants it to describe them.
- **174 watts** ("mended on another drawing … watts"): 173.81 W, the GTX 970's GPU peak while running the restoration
  model, `runs_aux/postfilter-970/20261105-050529/run.json` (`energy.gpu_old.peak_power_w`; nvidia-smi only, kepler has
  no UPS).
- **November 25** ("Prices as of …"): the date of the brief's price cards ("As of Nov 25", S31). The brief says to
  recapture prices on the price-card date.
- **Seventy-three takes, fifty-six watt-hours**: Act 2a, the brief's addendum (production log 23–47: 73 takes in
  20 batches; 56.3 Wh over generate). Note: 38 of the 73 were rejected on the page with notes; none was chosen and the
  other 35 were left unmarked, so "seventy-three takes rejected" is the brief's wording, not a count of rejections.

## Prices and claims (from the brief; **needs link**)

- "The price had climbed six times its low": a Nov 23 tracker, 32GB DDR5-6000 at $439 against a historical low of $72.
  Recheck before release.
- "Come back in twenty-thirty": waits on a source.
- DDR4 chip spot price at a tracker high on Nov 16 (S18).
- Receipt (Aug 20, 2025) against today's lowest prices, as of Nov 25: RTX 5090 $2,299.99 paid, about $6,200–6,550 now;
  64GB DDR5-6000 CL30 $223.26 paid, $1,154.99 now; 4TB 9100 Pro $389.99 paid, about $771 now (S31).
