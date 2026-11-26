# Prompts and takes

Append-only: every generated still and clip, kept or rejected. The user picks.

## Stills: FLUX.2 [dev]

Model `flux2_dev_fp8mixed.safetensors`, text encoder `mistral_3_small_flux2_fp4_mixed.safetensors`, VAE `flux2-vae.safetensors`; 28 steps, euler, guidance 4.0; no negative prompt (FLUX.2 [dev] is guidance-distilled). Prompts verbatim in `shots/prompts/<item>.txt`.

| Item | Seed | Size | Output | Seconds | When |
| --- | --- | --- | --- | --- | --- |
| monitor_cabinet | 1101 | 1024×1344 | `assets/gen/stills/monitor_cabinet/monitor_cabinet_s1101.png` | 52.4 | 2026-11-25T23:01:06-05:00 |
| monitor_cabinet | 1102 | 1024×1344 | `assets/gen/stills/monitor_cabinet/monitor_cabinet_s1102.png` | 29.4 | 2026-11-25T23:01:35-05:00 |
| monitor_cabinet | 1103 | 1024×1344 | `assets/gen/stills/monitor_cabinet/monitor_cabinet_s1103.png` | 30.0 | 2026-11-25T23:02:05-05:00 |
| monitor_cabinet | 1104 | 1024×1344 | `assets/gen/stills/monitor_cabinet/monitor_cabinet_s1104.png` | 30.2 | 2026-11-25T23:02:35-05:00 |
