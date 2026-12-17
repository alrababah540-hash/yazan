# Final Quality Report — Seed Residences Reel

## Technical

| Check | Target | Result |
|---|---|---|
| Resolution / aspect | 1080×1920, 9:16 | ✅ 1080×1920 |
| Frame rate | 30 fps | ✅ 30/1 (Higgsfield 24 fps clips frame-blended to 30) |
| Duration | 30–35 s | ✅ 35.00 s |
| Codec | H.264 High, yuv420p, AAC | ✅ ~16 Mb/s, AAC 320k, faststart |
| File size | Instagram-friendly | ✅ 67 MB |
| Loudness | −14 LUFS (Instagram/Reels norm) | ✅ −14.3 LUFS integrated, LRA 2.2 LU, true-peak limited −1 dBTP |
| VO vs music | VO intelligible | ✅ music ducked ~−7 dB under every VO line |
| Safe zones | Key text clear of Reels UI (top 220 px, bottom 330 px, right rail) | ✅ all headline text sits between y≈250 and y≈1720. The 19 px footnote and credit line are at y≈1760–1810 and may sit under the caption overlay: they're legal small print, not messaging |
| Cover | 1080×1920 + 4:5 grid-safe | ✅ all text inside the central 1080×1350 crop (checked with `_4x5_grid.jpg`) |

## Content accuracy (verified against Modon's own CMS text on world.modon.com)

| Claim in video | Source wording | Status |
|---|---|---|
| "Seed Residences, by Modon" | Project listed under Modon / AlMarkaz ADGM | ✅ |
| "In the heart of AlMarkaz ADGM" / "Central district" | "homes in the central district" | ✅ |
| "A short walk from L'IMAD Towers" | "a short walk from L'IMAD Towers and AlMarkaz Station" | ✅ |
| "1.3M m² masterplan · three districts" | "1.3 million square metres across three districts" | ✅ |
| "1.5 km Green Spine, an elevated park" | "a 1.5-kilometre elevated park" | ✅ |
| "Luxury and ultra-luxury homes" | "luxury and ultra-luxury homes" | ✅ |
| "Terrace pools, a sky deck, open views of the water" | Official renders titled *Terrace Pool*, *Podium Pool*, *Sky Deck View*, *Balcony View* (waterfront) | ✅ (render-based) |
| "AlMarkaz Station, Etihad Rail's planned high-speed line" / "30 minutes to DIFC*" | "AlMarkaz Station, on Etihad Rail's planned high-speed line, will connect to DIFC in 30 minutes" | ✅ footnoted as planned / under development |
| Map | Natural Earth coastline; AlMarkaz pin at city scale (Abu Dhabi), DIFC in Dubai; rail drawn as an illustrative arc, not the real alignment | ⚠️ indicative only, so no distances are shown |
| Prices, payment plans, dates, ROI | Not published by Modon | ✅ deliberately omitted |

## Image integrity

- Every picture is an **official Modon render** from `world.modon.com` (Seed Residences gallery and AlMarkaz ADGM masterplan albums). No stock imagery, and nothing from other developments (the Equinox Residences hero was removed).
- Higgsfield (Seedance 2.5) was given each **official image as the exact first frame**, with prompts that forbid adding or altering buildings. Every clip was reviewed frame by frame:
  - **hf2 (Seed tower):** later in the clip the orbit started to reinterpret the crown and dropped the neighbouring towers. Only the first ~3 s are used (slowed to 0.6×), where the tower matches the render.
  - **hf6 (living room):** only the first ~2 s are used, before the model invents foreground objects.
  - All other clips (skyline, aerial, Green Spine, terrace pool, station, terrace) keep the architecture and only add camera motion, water, foliage and pedestrians.
- Stills shown as stills (roof, lobby diptych, bedroom) use pure 2D camera moves, so nothing was generated.
- The end card credits the visuals: "official Modon renders, motion-enhanced. Artist's impressions."

## Typography and spelling

Every on-screen string was checked: ABU DHABI · The capital's new centre. · SEED RESIDENCES · BY MODON · ALMARKAZ ADGM · 1.3M m² · MASTERPLAN · THREE DISTRICTS · ALMARKAZ ADGM · 1.5 km · THE GREEN SPINE · AN ELEVATED PARK · CENTRAL DISTRICT · A short walk from L'IMAD Towers · AMENITIES Terrace pool · ARRIVAL The lobby · RESIDENCES Light-filled living · Luxury & ultra-luxury homes · LOCATION Abu Dhabi — Dubai · 30 MINUTES TO DIFC* · ALMARKAZ STATION On Etihad Rail's planned high-speed line · Where the capital's next chapter begins. · Yazan Aljalamneh · ABU DHABI REAL ESTATE · INVESTMENT OPPORTUNITIES · OFF-PLAN PROPERTIES.

The developer's own spelling is kept: **AlMarkaz** (one word), **L'IMAD**. Typographic apostrophes are used throughout.

## Fixed during QC

1. A missing "↔" glyph in the serif font rendered as a box, so it was replaced with an em-dash.
2. Gold labels on bright renders were hard to read, so they got a soft shadow halo, brighter champagne colour and a deeper lower gradient.
3. Two labels collided with their headlines (CENTRAL DISTRICT, ALMARKAZ STATION), so they were re-spaced.
4. The map's rail arc crossed the sea, so it now bends inland.
5. Map text spilled into the next shot, so the map timing was tightened.
6. A black band showed at the top of the cover, so it was reframed.
7. The 130 MB master was re-encoded to a 67 MB delivery file at the same resolution and frame rate.

## Known limitations

- The voiceover is synthetic (Kokoro `bm_george`). For a personal-brand piece, recording the six lines yourself (script in `production_notes.md`) and re-running `score.py` + `build.sh` will make it more authentic.
- Higgsfield shows people in some shots (station, Green Spine). These come from the renders themselves; no real person is depicted.
- Some Modon source renders are 1080 px tall, so they're upscaled about 1.8× for the full-bleed vertical frame. The Higgsfield 1080p re-render restores detail on the animated shots; the three still shots look slightly softer.
