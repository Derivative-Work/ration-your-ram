# 3D-printed filler for the S18 scrap bin (2026-11-26)

User: "I have 4 sticks of dead DDR4 to put in the box live, but it looks a little empty. Make me models of DDR3, 4, 5,
and NVMe and 2.5" SSDs for me to 3D print. I have gray, black, clear, white, and yellow filament, and can switch
colors at layer boundaries."

Made in Blender by `scripts/props3d.py` (rerun it to regenerate). Each STL is one closed solid in millimetres that
prints flat, top face up, with no supports. `preview.png` and `preview_connectors.png` render these exact solids,
coloured by height the way the filament changes will colour them.

## No supports

Every build checks each STL for faces above the bed that face down more steeply than 45° (`models.json`,
`overhangs_over_45deg`):

- **The three sticks and the M.2: none.** Each label sits on a black backing exactly its own size, at chip height,
  so it never bridges the gap between two chips. Seen from above, the label covers the backing; from the side it
  reads as one long chip under the sticker.
- **The 2.5" SSD: only the tops of the four side screw holes** (36.9 mm² in all, 4.1–4.5 mm up), which print fine
  as 3 mm holes. The four holes underneath end in 53° cones, so they have no flat ceiling. There is no SATA
  connector: its recess needed support.

## Slicing

- **Layer height 0.2 mm, first layer included.** The colour bands are whole multiples of 0.2 mm.
- **Colour changes:** add a filament change (M600) before the layer that starts at each Z below. In PrusaSlicer, Orca
  or Bambu Studio, that is the "+" on the layer slider at the layer shown as Z + 0.2 (the layer's top), as listed.
- **Infill:** any; the sticks and the M.2 are solid at these thicknesses. The SSD prints fine at 15–20%.

| File | What | Size (mm) | Colours, bottom to top |
| --- | --- | --- | --- |
| `ddr3_dimm.stl` | DDR3 DIMM | 133.35 × 30 × 2.6 | start in **gray** (board); **yellow** at Z 1.2 → layer 1.4 (contacts (and each chip's first layer)); **black** at Z 1.4 → layer 1.6 (chips); **white** at Z 2.2 → layer 2.4 (label); **black** at Z 2.4 → layer 2.6 (label text) |
| `ddr4_dimm.stl` | DDR4 DIMM | 133.35 × 31.7 × 2.6 | start in **gray** (board); **yellow** at Z 1.2 → layer 1.4 (contacts (and each chip's first layer)); **black** at Z 1.4 → layer 1.6 (chips); **white** at Z 2.2 → layer 2.4 (label); **black** at Z 2.4 → layer 2.6 (label text) |
| `ddr5_dimm.stl` | DDR5 DIMM | 133.35 × 31.25 × 2.6 | start in **gray** (board); **yellow** at Z 1.2 → layer 1.4 (contacts (and each chip's first layer)); **black** at Z 1.4 → layer 1.6 (chips); **white** at Z 2.2 → layer 2.4 (label); **black** at Z 2.4 → layer 2.6 (label text) |
| `nvme_m2_2280.stl` | M.2 NVMe SSD (2280) | 22 × 80 × 2.2 | start in **black** (board); **yellow** at Z 0.8 → layer 1.0 (contacts (and each chip's first layer)); **black** at Z 1.0 → layer 1.2 (chips); **white** at Z 1.8 → layer 2.0 (label); **black** at Z 2.0 → layer 2.2 (label text) |
| `ssd_2_5in.stl` | 2.5" SATA SSD | 69.85 × 100 × 7.4 | start in **black or gray** (body); **white** at Z 7.0 → layer 7.2 (label); **black** at Z 7.2 → layer 7.4 (label text) |

- **The yellow band** is one layer. It makes the gold contacts, and it also gives every chip a yellow first layer,
  a hairline at its foot that reads like solder. The SSD uses no yellow.
- **The SSD's body** can be black or gray. Black against the white label has the most contrast.
- **Clear isn't used.**
- **On screen:** S18 is in Act 1, which is graded black-and-white, so the colours read as tones. The gray board is a
  mid tone, the chips dark, the contacts and labels light.

## What's real and what's approximate

- **Real outlines:**
  - DIMMs 133.35 mm long; DDR3 30.0 mm tall, DDR4 and DDR5 31.25 mm.
  - DDR4 has its slightly bowed contact edge.
  - M.2 is 22 × 80 mm with the M key and the screw half-hole.
  - The 2.5" SSD is 100 × 69.85 × 7 mm, with M3 holes on the sides and underneath (no SATA connector).
- **Approximate, for looks:**
  - The key-notch positions: DDR3's at 54.675 mm from the pin-1 end is close; DDR4's and DDR5's are approximations.
  - The contact pitch, coarsened to print (1.27 mm on the DIMMs, 1.0 mm on the M.2).
  - The chip sizes and layouts. DDR5 has four chips each side of its power chip.
  - The SSD's hole positions.
- **Text is generic:** "DDR3", "DDR4", "DDR5", "NVMe", "SOLID STATE DRIVE". No brands and no capacities, so the
  props make no claims.
- **Props only.** Don't put them in a real slot: they're thicker than the real boards and could damage a socket.
