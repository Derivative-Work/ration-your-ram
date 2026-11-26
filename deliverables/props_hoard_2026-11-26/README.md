# The hoarder's ration books, for S38 (2026-11-26)

S38, the final chorus: the hoarder's drawer, packed with full ration books. Printables in the same style as the S11/S14 book (`../props_2026-11-26/`), made in Remotion (`video/src/props/Props.jsx`, compositions `PropHoardOutside`, 24 frames, and `PropHoardInside`), US Letter landscape at 300 dpi.

| File | What | Print |
| --- | --- | --- |
| `hoard-books_duplex_letter_300dpi.pdf` | All 24 books, 48 pages: cover sheet, then inside sheet, for each book. The same pages are split in two for sending: `hoard-books_01-12_…` and `hoard-books_13-24_…` (24 pages each) | Duplex, flip on the short edge, card stock; fold each sheet in half |
| `covers/hoard-book_1-outside_book-01.png` … `-24.png` | The outside of each book. Back: "I've got plenty, but I'm doing the best that I can." Front: MEMORY RATION BOOK, HOME BUILDERS' ISSUE, with the fields typed in red (Machine: THE NEW BOX; Memory on hand: 4 GB; From: SYSTEM MEMORY or GRAPHICS CARD) and a red BOOK n OF 24 stamp | Letter landscape |
| `hoard-book_2-inside.png` | The inside, the same for every book. Rules ("When the stamps are gone, open the next book." "Keep the other books hush-hush.") and eight 512 MB stamps, none of them black | Print on the back of each cover |

- **The count is real.** Each book is the size of the 970's book: its whole 4 GB in 512 MB stamps. The new box has 64 GB of RAM (the receipt's line, "64GB DDR5-6000 CL30") and a 32 GB graphics card (`docs/setup.md`, "RTX 5090, 32 GB"). That is 96 GB, or 24 books. Books 1–16 are the system memory and books 17–24 the graphics card (`video/src/data/facts.json` `newbox_memory`).
- **Printing fewer is fine.** You can print only the books the drawer shows. The numbers stay true, since each says which of the 24 it is.
- **The torn stamp.** For "but I'm doing the best that I can", the hand tears one stamp out of one book. Cut its dotted lines part way so it tears cleanly. Print a spare inside sheet for retakes.
- **The bin.** On "The server needs it more than you", the stamp drops into S18's scrap bin (`../props_2026-11-26/scrap-bin-label.png`).
- **Wording and colour.** The issuer is invented, as on the other props, and the wording is the song's. The red shows as red if S38 is graded in colour, and as a dark grey in black-and-white.
