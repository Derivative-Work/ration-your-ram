# From All Systems Operational (read-only copies)

S39's people (user, Nov 27: "Find a suitable group of people from the Ever Present/All Systems Operational kit").
All Systems Operational's generic Ever Present people kit was relicensed MIT for that repository by its author
(`blender/ep/README.md`, copied here); its built figure library is covered by its `LICENSE-media.md` (CC BY-NC-SA
4.0, as this series). Nothing else from Ever Present came across.

| File | From | Commit |
| --- | --- | --- |
| `blender/ep/figlib.py`, `blender/ep/README.md` | `~/Projects/all-systems-operational/blender/ep/` | 701009f |
| `LICENSE`, `LICENSE-media.md` | `~/Projects/all-systems-operational/` | 701009f |
| `assets/vendor/aso/figures/figures.blend` (repository root; sha256 `a587ce45…`, out of git, in `MANIFEST.sha256`) | `~/Projects/all-systems-operational/assets/figures/figures.blend` | file of 2026-11-14 |
| `assets/vendor/aso/mpfb/assets_pack/`, `clean/` (its textures, 426 files, out of git) | `~/Projects/all-systems-operational/assets/mpfb/` | — |

`scenes/blender/lib/ryr_people.py` links the library (it is never copied into a saved scene) and makes the pose it
lacks the way All Systems Operational's `blender/poses.py` `variant()` does. Don't edit these files.
