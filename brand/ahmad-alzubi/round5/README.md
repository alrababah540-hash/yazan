# Round 5: platinum and gold on black

Solid, chiselled capitals. Lead: **hand** (gold handwritten A, solid platinum letters), with a matching profile picture and a 4-second film, `ahmad-alzubi-metal.mp4`. Others: ingot, pillar, signed, stride, roman.

- `png/`: rendered metal, transparent for all six; also on black for hand, ingot and pillar
- `svg/`: flat vector versions (platinum `#D3D8DE`, gold `#D6A548`; on light: `#0B0B0C`, `#9C6F14`), plus black and white. Use these for print, foil, engraving and very small sizes

Letterforms start from fonts under the SIL Open Font License (Archivo Black, Anton, Kanit, Big Shoulders Display, Syne, Cinzel, Nothing You Could Do), then re-spaced and recut.

Rebuild, in `source/` (needs `TMPD` and `FONTS` folders): `python3 shots.py <name>`, `python3 shots.py film 0 1`, then `python3 boards5.py <board folder> <canvas.json without round 5> - <stills folder>`
