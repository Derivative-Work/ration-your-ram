# Human interventions

Append-only. Every action the human takes, in their words where possible.

## 2026-11-04

- **Brief and repo:** pointed to the brief, created github.com/Derivative-Work/ration-your-ram, gave access to `kepler`. "Your very first set of actions are to write me a script that logs the power statistics as reported by APC UPS connected directly to this VM's host, then get both machines set up -- don't continue until I say so."
- **UPS daemon:** set up apcupsd on the VM host, then fixed its NISIP so the VM can reach port 3551.
- **Go-ahead:** "make sure to record when doing runs. go ahead with the run harness and review page"
- **Planning chat:** "IIRC there's a style prompt in the planning chat, which you'll have to record for the process anyway" (https://claude.ai/share/3588a54a-23af-401d-bf68-9a867eb73a79).

## 2026-11-05

- **Filming:** "The cameras are not going to have the desired effect because the screen does not stay on unfortunately. Just log it so we can make the effect in post." The M0 old-box attempt runs unfilmed; every run now also writes `terminal.cast` (the terminal, timestamped) so the screen and clock overlay can be rebuilt in post from the real text.
- **Style prompt:** "The style prompt is fine." (Taken to cover the proposed 132 BPM, Bb major, 4/4 as well.)
- **New-box model:** "Let's use whatever the best possible model runs on the new box, which should generate every section outside act 1."
- **Power:** "Kepler does not have a UPS and they are on different circuits (otherwise it would trip all the time). No wattmeter unfortunately, so we're only using the GPU log there."
- **Postfilter:** "The postfilter has already been trained for a while now. It peaked at 850W per the UPS." (music-deslop M6f, trained on the 5090 box Oct 14–18; per its model card about 1 h 50 min + 1 h on one RTX 5090. The 850 W peak is the user's UPS reading; no log file of it is in this repo.)
- **Compiler on kepler + rerun:** installed build-essential on kepler after the M0 intro failed for lack of a C compiler. "It's installed, try again" — the approval for a second old-box intro run.
- **Bring-up + Act 3:** "Let's at least get it running at all on kepler, which is needed for either 1 or 2, then I'll decide. For Act 3, see about running the postfilter on kepler -- you'll have to check it out there, copy the weights from here, and potentially make it so that it can stream in the audio rather than keeping the whole thing in VRAM. Don't update the `music-deslop` remote with any of these changes yet."
- **Listened to the bring-up intro take** (`runs_bringup/old/intro/20261105-050019`): "I mean, it generated *something*, it's just not very musical. This might take a few takes before it makes something viable". No further old-box runs approved yet; count and settings pending.
- **Four more 970 intro takes, 10 s:** "Do 4 takes, set the intro to 10 seconds". `config/song.toml` intro gets `duration = 10`; four bring-up runs in `runs_bringup/` with the same settings as the first (patches 01–04, fp32 lyric encoder), new random seeds.
- **Intelligibility:** "the spoken text is missing or garbled for most of these -- it might need to be longer, and try iterating until you can actually hear it with whisper or similar (as done in the other projects for lyrics syncing)". Approval for repeated old-box intro runs and longer durations, judged by faster-whisper (`scripts/intelligibility.py`, CPU, no prompt), same approach as the sibling projects' `transcribe_vocals.py`.
- **"Tens" take rejected by ear:** "do more 20 second takes -- it absolutely does not sound like "attention" to me". More 20 s runs; pass mark tightened to span WER 0 (every word, "Attention" included); stop at 2 passes or 12 runs.
- **Punctuation, then longer:** "try the punctuation, then 30s and 45s". Intro lyric becomes "Attention! Home builders! Your memory is needed at the front." (was "Attention, home builders! …"; same words). Up to 4 runs each at 20 s with the new punctuation, then 30 s, then 45 s; stop at 2 takes with every word heard.
- **Model failure; knobs:** "these are all terrible -- I'd treat this as a failure of the model itself. Are there any more knobs that can be tuned on the 970 box to try to get better results". Claude listed: LM 0.6B, `acestep-v15-sft`, more turbo steps / SDE / shift, `int8_weight_only`; recommended the LM first, at 20 s with the original lyric.
- **LM on the 970:** "Yes try the language model". `acestep-5Hz-lm-0.6B` downloaded to kepler from ACE-Step/acestep-5Hz-lm-0.6B, revision 148d8ea0225bdab342ee1ae3a354275ccd60ca80 (1.3 GB). Intro back to "Attention, home builders! …" at 20 s. Runtime overrides as ACE-Step's tier3 (6–8 GB) config: `init_llm=true`, `lm_model=acestep-5Hz-lm-0.6B`, `lm_backend=vllm`.
- **LM for all of Act 1; more intro takes:** "use the language model for all of act 1 on the 970. try some more, it's still not musical enough". `config/song.toml` gets `[box_runtime.old]` (init_llm, lm_model 0.6B, lm_backend pt) and `[box_env.old]` (ACESTEP_FP32_LYRIC_ENCODER=1); `scripts/worker.py` applies and records both. Eight more 20 s intro takes in `runs_bringup/`, all kept for the review page (no stopping at a Whisper pass).
- **SFT model on the 970:** "Yes try the model". `acestep-v15-sft` downloaded to kepler from ACE-Step/acestep-v15-sft, revision c410d249e71ea9385a7b586865e65b1473e1098d (4.5 GB). `song.toml`: `models.old = "acestep-v15-sft"`, `[box_settings.old]` 50 steps, guidance 7.0 (ACE-Step's UI settings for SFT, same as the new box). One test run first, then a batch of takes if it fits.
