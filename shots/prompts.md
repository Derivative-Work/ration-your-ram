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
| kf_S06_freight | 1101 | 1280×960 | `assets/gen/stills/kf_S06_freight/kf_S06_freight_s1101.png` | 49.8 | 2026-11-25T23:33:34-05:00 |
| kf_S06_freight | 1102 | 1280×960 | `assets/gen/stills/kf_S06_freight/kf_S06_freight_s1102.png` | 28.1 | 2026-11-25T23:34:02-05:00 |
| kf_S06_freight | 1103 | 1280×960 | `assets/gen/stills/kf_S06_freight/kf_S06_freight_s1103.png` | 29.1 | 2026-11-25T23:34:31-05:00 |
| kf_S06_freight | 1104 | 1280×960 | `assets/gen/stills/kf_S06_freight/kf_S06_freight_s1104.png` | 29.0 | 2026-11-25T23:35:00-05:00 |
| kf_S07_fab | 1101 | 1280×960 | `assets/gen/stills/kf_S07_fab/kf_S07_fab_s1101.png` | 32.1 | 2026-11-25T23:35:32-05:00 |
| kf_S07_fab | 1102 | 1280×960 | `assets/gen/stills/kf_S07_fab/kf_S07_fab_s1102.png` | 29.1 | 2026-11-25T23:36:01-05:00 |
| kf_S07_fab | 1103 | 1280×960 | `assets/gen/stills/kf_S07_fab/kf_S07_fab_s1103.png` | 29.0 | 2026-11-25T23:36:30-05:00 |
| kf_S07_fab | 1104 | 1280×960 | `assets/gen/stills/kf_S07_fab/kf_S07_fab_s1104.png` | 29.1 | 2026-11-25T23:37:00-05:00 |
| kf_S25_queue | 1101 | 1280×960 | `assets/gen/stills/kf_S25_queue/kf_S25_queue_s1101.png` | 31.1 | 2026-11-25T23:37:31-05:00 |
| kf_S25_queue | 1102 | 1280×960 | `assets/gen/stills/kf_S25_queue/kf_S25_queue_s1102.png` | 29.1 | 2026-11-25T23:38:00-05:00 |
| kf_S25_queue | 1103 | 1280×960 | `assets/gen/stills/kf_S25_queue/kf_S25_queue_s1103.png` | 29.2 | 2026-11-25T23:38:29-05:00 |
| kf_S25_queue | 1104 | 1280×960 | `assets/gen/stills/kf_S25_queue/kf_S25_queue_s1104.png` | 29.0 | 2026-11-25T23:38:58-05:00 |
