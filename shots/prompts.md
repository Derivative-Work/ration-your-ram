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

## Clips: LTX-2.3

ComfyUI template `video_ltx2_3_i2v` (`ltx-2.3-22b-dev-fp8` + distilled LoRA, Gemma 3 12B fp4 encoder, x2 spatial upscaler), prompt enhancer off, negatives from `config/clips.json`. Prompts verbatim in `shots/prompts/<shot>_clip.txt`.

| Shot | Keyframe | Seed | Output | Seconds | When |
| --- | --- | --- | --- | --- | --- |
| S07 | `assets/gen/stills/kf_S07_fab/kf_S07_fab_s1101.png` | 1201 | `assets/gen/clips/S07/S07_s1201.mp4` | 43.7 | 2026-11-25T23:52:22-05:00 |
| S07 | `assets/gen/stills/kf_S07_fab/kf_S07_fab_s1101.png` | 1202 | `assets/gen/clips/S07/S07_s1202.mp4` | 20.1 | 2026-11-25T23:52:42-05:00 |
| S07 | `assets/gen/stills/kf_S07_fab/kf_S07_fab_s1101.png` | 1203 | `assets/gen/clips/S07/S07_s1203.mp4` | 17.0 | 2026-11-25T23:52:59-05:00 |
| S07 | `assets/gen/stills/kf_S07_fab/kf_S07_fab_s1101.png` | 1204 | `assets/gen/clips/S07/S07_s1204.mp4` | 17.1 | 2026-11-25T23:53:17-05:00 |
| S25 | `assets/gen/stills/kf_S25_queue/kf_S25_queue_s1101.png` | 1201 | `assets/gen/clips/S25/S25_s1201.mp4` | 13.2 | 2026-11-25T23:53:30-05:00 |
| S25 | `assets/gen/stills/kf_S25_queue/kf_S25_queue_s1101.png` | 1202 | `assets/gen/clips/S25/S25_s1202.mp4` | 9.0 | 2026-11-25T23:53:39-05:00 |
| S25 | `assets/gen/stills/kf_S25_queue/kf_S25_queue_s1101.png` | 1203 | `assets/gen/clips/S25/S25_s1203.mp4` | 10.0 | 2026-11-25T23:53:49-05:00 |
| S25 | `assets/gen/stills/kf_S25_queue/kf_S25_queue_s1101.png` | 1204 | `assets/gen/clips/S25/S25_s1204.mp4` | 10.0 | 2026-11-25T23:53:59-05:00 |
| kf_S06_ship | 1101 | 1280×960 | `assets/gen/stills/kf_S06_ship/kf_S06_ship_s1101.png` | 48.4 | 2026-11-25T23:55:20-05:00 |
| kf_S06_ship | 1102 | 1280×960 | `assets/gen/stills/kf_S06_ship/kf_S06_ship_s1102.png` | 29.0 | 2026-11-25T23:55:49-05:00 |
| kf_S06_ship | 1103 | 1280×960 | `assets/gen/stills/kf_S06_ship/kf_S06_ship_s1103.png` | 29.2 | 2026-11-25T23:56:18-05:00 |
| kf_S06_ship | 1104 | 1280×960 | `assets/gen/stills/kf_S06_ship/kf_S06_ship_s1104.png` | 29.1 | 2026-11-25T23:56:47-05:00 |
| S06 | `assets/gen/stills/kf_S06_ship/kf_S06_ship_s1104.png` | 1201 | `assets/gen/clips/S06/S06_s1201.mp4` | 46.4 | 2026-11-26T00:01:56-05:00 |
| S06 | `assets/gen/stills/kf_S06_ship/kf_S06_ship_s1104.png` | 1202 | `assets/gen/clips/S06/S06_s1202.mp4` | 23.5 | 2026-11-26T00:02:20-05:00 |
| S06 | `assets/gen/stills/kf_S06_ship/kf_S06_ship_s1104.png` | 1203 | `assets/gen/clips/S06/S06_s1203.mp4` | 20.1 | 2026-11-26T00:02:40-05:00 |
| S06 | `assets/gen/stills/kf_S06_ship/kf_S06_ship_s1104.png` | 1204 | `assets/gen/clips/S06/S06_s1204.mp4` | 20.0 | 2026-11-26T00:03:00-05:00 |
| S07 | `assets/gen/stills/kf_S07_fab/kf_S07_fab_s1101.png` | 1205 | `assets/gen/clips/S07/S07_s1205.mp4` | 39.3 | 2026-11-26T00:03:42-05:00 |
| S07 | `assets/gen/stills/kf_S07_fab/kf_S07_fab_s1101.png` | 1206 | `assets/gen/clips/S07/S07_s1206.mp4` | 20.1 | 2026-11-26T00:04:02-05:00 |
| S07 | `assets/gen/stills/kf_S07_fab/kf_S07_fab_s1101.png` | 1207 | `assets/gen/clips/S07/S07_s1207.mp4` | 17.0 | 2026-11-26T00:04:19-05:00 |
| S07 | `assets/gen/stills/kf_S07_fab/kf_S07_fab_s1101.png` | 1208 | `assets/gen/clips/S07/S07_s1208.mp4` | 17.5 | 2026-11-26T00:04:37-05:00 |
