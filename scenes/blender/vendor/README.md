# Vendored from the earlier videos (read-only copies)

The probes in S18 are the series' probe, "imported unchanged" as Not Yet did: the chassis is built by Sandbox
Rhapsody's kit, and its LED colours are each video's own. Both projects are the user's, MIT-licensed (LICENSE in
each folder). The files sit at their upstream paths, so `sr_kit.py` finds its `config/look.json` as it does upstream.

| File | From | Commit |
| --- | --- | --- |
| `sandbox_rhapsody/scenes/blender/lib/sr_kit.py` | `~/Projects/sandbox-rhapsody/scenes/blender/lib/sr_kit.py` | 798000c27d96 |
| `sandbox_rhapsody/config/look.json` | `~/Projects/sandbox-rhapsody/config/look.json` (the amber LED, chrome, lens) | 798000c27d96 |
| `not_yet/config/look.json` | `~/Projects/not-yet/config/look.json` (the crib probe's `standby` green, #5fe39a) | 68e0c9b1b0dd |

Not Yet's own copy of `sr_kit.py` differs from Sandbox Rhapsody's elsewhere, but its `probe()` is identical, so the
original is used. Don't edit these files; `scenes/blender/lib/ryr_kit.py` adds what this video needs.
