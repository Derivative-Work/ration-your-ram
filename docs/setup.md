# Machine setup

Both boxes use ACE-Step-1.5 at commit `ca1e85f` in `~/Code/ACE-Step-1.5`, with a uv-managed Python 3.12 venv in `.venv`.
Both run Ubuntu 26.04.1 with the same kernel. Clocks are NTP-synced and both are on America/New_York.

| | New box (this VM) | Old box (`kepler`) |
| --- | --- | --- |
| CPU / RAM | Ryzen 9 9950X3D (24 vCPU, 38 GB to VM) | i7-5820K, 6C/12T, 32 GB DDR4-2400 (4 × 8 GB; 30 GB usable) |
| GPU | RTX 5090, 32 GB, driver 595.99.02 | GTX 970, 4 GB (3.5 + 0.5), sm_52, driver 580.178.04 |
| PyTorch | 2.10.0+cu128 (ACE-Step's lockfile, `uv sync`) | 2.14.1+cu126, torchvision 0.29.1, torchaudio 2.11.0 |
| DiT models | `acestep-v15-xl-sft` (used), `acestep-v15-xl-turbo`, `acestep-v15-turbo` | `acestep-v15-sft` (used from 2026-11-05, rev `c410d24`), `acestep-v15-turbo` |
| LM | `acestep-5Hz-lm-4B` (used), `acestep-5Hz-lm-1.7B` | `acestep-5Hz-lm-1.7B`, `acestep-5Hz-lm-0.6B` (tier1 loads none; 0.6B for the LM test, rev `148d8ea`) |
| Shared | `Qwen3-Embedding-0.6B`, `vae` | same (rsynced from the new box) |
| Power logging | UPS (apcupsd on the VM host) + nvidia-smi | nvidia-smi only: no UPS (separate circuit), no wattmeter |

## Old box parts

Read from kepler on Nov 27, 2026 with `sudo dmidecode`, `lshw`, `lspci`, `hdparm` and `nvidia-smi` (passwordless sudo enabled by the user that day). The full read, with serial numbers, UUIDs and MAC addresses removed, is `runs_aux/kepler-hardware/20261127-154114/hardware.txt`. For pricing S40's old-box card (`config/prices.json` `builds.old`).

| Part | What kepler reports | Notes |
| --- | --- | --- |
| CPU | Intel Core i7-5820K, 6 cores / 12 threads, 3.3 GHz (3.6 GHz turbo), LGA2011-3 | Haswell-E, launched 2014 |
| Motherboard | ASRock X99 OC Formula, BIOS P3.10 (06/17/2016) | Onboard: Intel I218-V and Qualcomm Atheros QCA8171 gigabit Ethernet, Realtek ALC1150 audio (`/proc/asound`), ASMedia USB 3.0 hubs |
| Memory | 4 × 8 GB DDR4-2400, part BLS8G4D240FSA.16FBD (Crucial Ballistix Sport by its BLS prefix; which colour isn't confirmed), dual-rank, non-ECC, in DIMM A1, B1, C1, D1 | 32 GB, quad channel; four of eight slots empty. Ballistix is discontinued (2022) |
| Graphics | NVIDIA GeForce GTX 970, 4 GB GDDR5, EVGA board (subsystem 3842:2974), VBIOS 84.04.36.00.70, power limit 170 W (max 187 W) | 2974 is EVGA's model code for the 04G-P4-2974-KR, the GTX 970 SC GAMING ACX 2.0; the sticker on the card would confirm it |
| Storage | 256 GB M.2 SATA SSD, model string "SPCC M.2 SSD" (Silicon Power), firmware H190505 | The only drive. The model string doesn't name the product line |
| Wi-Fi / Bluetooth | MediaTek MT7922 (Wi-Fi 6E, Bluetooth over USB), AzureWave module (1a3b:5916), in a PCIe slot | An add-in card, not onboard |
| Display | Samsung over HDMI (EDID name "SAMSUNG", model year 2025) | Probably a TV; likely not part of the build |
| Not readable | Case, power supply, CPU cooler, case fans | None report to software: the DMI chassis and system fields are "To Be Filled By O.E.M.", and no fan sensors are loaded |

## Old box install

The cu126 wheels are the ones that still contain Maxwell kernels: `torch.cuda.get_arch_list()` starts at `sm_50`, which runs on the 970's sm_52.
The cu128 wheels in ACE-Step's lockfile don't include Maxwell.
torchaudio stopped publishing after 2.11, so it is one minor version behind torch here; `load`/`save` go through torchcodec.

```sh
cd ~/Code/ACE-Step-1.5
uv venv -p 3.12 .venv
uv pip install -p .venv/bin/python --no-sources -e . ./acestep/third_parts/nano-vllm \
  --override ~/Code/torch-maxwell-overrides.txt \
  --extra-index-url https://download.pytorch.org/whl/cu126 --index-strategy unsafe-best-match
```

`~/Code/torch-maxwell-overrides.txt`:

```
torch==2.14.1+cu126
torchvision==0.29.1+cu126
torchaudio==2.11.0+cu126
setuptools==80.9.0
```

ACE-Step pins `setuptools<72` only so pytorch_wavelets can import `pkg_resources`. torch 2.14 needs `>=77.0.3`, and 80.9 still ships `pkg_resources`.
A DTCWT forward pass on the GPU runs, so the wavelet correction is live.
`--no-sources` keeps the cu128 index pins from overriding the cu126 build, so the vendored nano-vllm has to be listed explicitly.

Known differences on the old box:

- torchao 0.16 skips its C++ extensions on torch 2.14 and falls back to Python. ACE-Step's own `w8a8_dynamic` and `int8_weight_only` configs still quantize and run a toy MLP on the 970, so this mismatch shouldn't cause a failure that the hardware wouldn't.
- ACE-Step's defaults for the 970 are tier1: no LM, full CPU offload (`offload_to_cpu` + `offload_dit_to_cpu`), `w8a8_dynamic`, batch 1. On the 5090 they're tier unlimited: LM on vllm, no offload, no quantization. `scripts/worker.py` resolves both from ACE-Step's own code each run.
- bitsandbytes isn't installed on either box.

## New box: YuE2 (from 2026-11-25)

A second generator for the new box only, chosen per request on the review page (production log 49). As of
2026-11-25, `~/Code/ACE-Step-1.5` is no longer on this machine (its weights remain in `~/.cache/huggingface`), so
new-box ACE-Step runs are refused until it is reinstalled; kepler's copy is untouched.

- Code: https://github.com/multimodal-art-projection/YuE at `1116bea` (yue2-infer 0.1.6) in `~/Code/YuE`.
- Venv: `uv venv --python 3.12 .venv`, then `uv pip install --python .venv/bin/python torch==2.10.0 --index-url
  https://download.pytorch.org/whl/cu128` and `uv pip install --python .venv/bin/python .` (YuE2's NVIDIA recipe,
  `docs/hardware.md`). `yue2 doctor` passes (`runs_aux/yue2-doctor`).
- Weights (Hugging Face cache, loaded offline at pinned revisions, `[generators.yue2]` in `config/song.toml`):
  `m-a-p/YuE2-3B` @ `8f24312f` (7.3 GB) and decoder `m-a-p/YuE2-Vae` @ `152733a1` (0.53 GB). License: CC BY-NC 4.0
  with an additional creator permission (personal users and creators may monetize outputs; `MODEL_LICENSE`).
- Worker: `scripts/worker_yue2.py`, run by `scripts/gen.py run new <section> --generator yue2` (or a page request).
  Measured: YuE2's own example, 59.4 s of audio in 20.2 s, 9.2 GB peak (`runs_aux/yue2-smoke`).
- Review-page requests run on their own via `scripts/request_runner.py`; `config/systemd/` has user units to keep the
  page and runner up between sessions (not installed).

## Logging

- GPU: `nvidia-smi --query-gpu=timestamp,utilization.gpu,memory.used,power.draw --format=csv -l 1`. This works on both boxes.
- Terminal: `terminal.cast` in each run folder (asciinema v2, timestamped), since the screen can't be filmed.
- UPS: `scripts/ups_log.py`. It covers the new box only; kepler is on another circuit with no UPS. The APC UPS is plugged into the VM host, so the VM can't see it over USB. The script reads it over the network from apcupsd (NIS, port 3551) or NUT (port 3493) on the host, `192.168.122.1` by default.

## New box: stem separation (from 2026-11-25)

- `python-audio-separator` 0.48.0 (MIT) in `~/Code/audio-separator/.venv` (Python 3.12, torch 2.10.0+cu128, `audio-separator[gpu]`, plus `audioread`, which 0.48.0 needs but doesn't install). Models in `~/Code/audio-separator/models` (`--model_file_dir`), downloaded by the tool on first use.
- Used: `vocals_mel_band_roformer.ckpt` (MelBand RoFormer, vocals, by Kimberley Jensen, via UVR's model repository; sha256 `87201f4d…`; license not stated in what was downloaded). Run through `scripts/logged.py`; stems into `audio/stems/…` (MANIFEST), never into run folders.

## New box: Qwen3-TTS for the voice-overs (from 2026-11-25)

- https://github.com/QwenLM/Qwen3-TTS at `022e286` (qwen-tts 0.1.1, Apache 2.0) in `~/Code/Qwen3-TTS`, Python 3.12 venv, torch 2.10.0+cu128 and torchaudio 2.10.0+cu128, then `uv pip install .`. No FlashAttention (PyTorch SDPA instead).
- Models (Apache 2.0, Hugging Face cache, loaded offline at pinned revisions; each bundles its speech tokenizer): `Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign` @ `5ecdb673` (4.5 GB) and `Qwen/Qwen3-TTS-12Hz-1.7B-Base` @ `fd4b2543` (4.5 GB). `[generators.qwen3tts]` in `config/song.toml`.
- Worker `scripts/worker_tts.py`, via `gen.py run new vo_intro|vo_tag` (sections `vo_intro`, `vo_tag`).
