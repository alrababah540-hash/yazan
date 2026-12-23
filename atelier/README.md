# Atelier: the number is the picture

Each slide is one full-bleed composition. The subject itself forms the number (moored yachts, a wake, bronze on wet sand); a short line of type sits in its calm area. No panels.

1. `node atelier/guides.js`: places each number in the project typeface over the render or a tone (`guide/`)
2. Higgsfield turns the guide into the scene (`gen/<id>.png`)
3. `slides.js` holds every layout and all copy; `node atelier/render.js` writes 1080x1350 PNG and 2160x2700 JPG
4. `node atelier/boards.js`: concept board and before/after sheet

Type: Marsa in Antic Didone and Jost, Fahid in Viaoda Libre and Hanken Grotesk (all SIL Open Font License). 
Colour (Marsa): Sand #E6D5B8 lettering, Slate #4B5563 pulled through every picture, Dark #1F2937 text and night backgrounds.
Real renders: Marsa 1, 3, 4, 5, 6, 7, 9 (sky extended and lettering added on 1, 3, 4, 5, 6; buildings and people compared with the originals). Marsa 2 and 8 are symbolic scenes and show no project design.
Fahid is about wellness, in 12 slides: promise (1, 2), the Vision panorama cut in two (3, 4), a day on the island (5 breathe, 6 walk, 7 swim, 8 ride, 9 learn), proof (10, 11), contact (12). Aldar island renders: 1 to 4, 7, 12. Symbolic AI scenes: 5, 6, 8 to 11. Lettering added to 1 to 4 and 7; skies changed in 1, 3, 4, 7 and 12; birds added to 1, 3, 4 and 5. Slide 11 names are from Aldar's well-being advocates page; names only, no likenesses.

Slides 1, 5, 6, 7 and 8 also move: `vid/<id>.mp4` is the picture animated with its lettering held still, `python3 steady.py vid/<id>.mp4` locks the camera (used on 6 and 8), `node motion.js` adds the grade and type. Look at every clip afterwards. `gen/fwVa.png` and `gen/fwVb.png` are the two halves of `gen/fwV.png`, cut between the s and the second i.
Fahid facts: aldar.com Fahid Island page (read 23 December 2026) and press release (2 June 2025), CNN July 2026 (three stars, shade, school date), Fitwel blog December 2026 (first island, planned first school), The Lancet Public Health 2025 (7,000 steps against 2,000). 60% and 13% are Aldar claims with no published method, so the slides say so. No oxygen figure was found.
Marsa facts: Aldar, 22 July and 17 September 2026. The AED 100 billion value is dated on the slide because Aldar's results release of 27 October 2026 gives AED 60 billion.
Renders, generated scenes and finished slides are not committed: the repo is public and the pictures belong to Aldar and DCT Abu Dhabi.
Contact details live in `contact.js`, which is not committed: `const ME={name:'...',company:'...',phone:'...'};`

`fitwel.html` + `node fitwel.js` make the twelve-page Fitwel guide PDF, one idea per 4:5 page so it reads on a phone. Its pictures are lightly graded copies of `gen/fwA.png`, `gen/f8.png`, a crop of `gen/fiA.png` and the park, aerial, boardwalk, beach, villa and beachfront renders, in `out/fitwel/`. The two brand pages separate confirmed, planned and merely fitting names; keep them apart. Requirements come from the Fitwel Community v2.1 guide; the match to Fahid is our own reading of Aldar's published facts, not the official scorecard.
