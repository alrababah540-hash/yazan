# Atelier: the number is the picture

Each slide is one full-bleed composition. The subject itself forms the number (moored yachts, a wake, bronze on wet sand); a short line of type sits in its calm area. No panels.

1. `node atelier/guides.js`: places each number in the project typeface over the render or a tone (`guide/`)
2. Higgsfield turns the guide into the scene (`gen/<id>.png`)
3. `slides.js` holds every layout and all copy; `node atelier/render.js` writes 1080x1350 PNG and 2160x2700 JPG
4. `node atelier/boards.js`: concept board and before/after sheet

Type: Marsa in Antic Didone and Jost, Fahid in Viaoda Libre and Hanken Grotesk (all SIL Open Font License). 
Colour (Marsa): Sand #E6D5B8 lettering, Slate #4B5563 pulled through every picture, Dark #1F2937 text and night backgrounds.
Real renders: Marsa 1, 3, 4, 5, 6, 7, 9 (sky extended and lettering added on 1, 3, 4, 5, 6; buildings and people compared with the originals). Marsa 2 and 8 are symbolic scenes and show no project design.
Real renders in Fahid: 1, 3, 4, 5, 7, 9 (Fahid Beach Terraces brochure) and 8 (Aldar aerial). Lettering added to 1, 3, 4, 5, 8; sky and sea adjusted in 1, 3 and 8. 1, 3, 4, 5 and 8 compared with the originals. 2 and 6 are symbolic.
Fahid facts: Aldar, 2 June 2025, and the Fahid Beach Terraces brochure (towers, bedrooms, spa, architect). Only apartments have launched there so far.
Marsa facts: Aldar, 22 July and 17 September 2026. The AED 100 billion value is dated on the slide because Aldar's results release of 27 October 2026 gives AED 60 billion.
Renders, generated scenes and finished slides are not committed: the repo is public and the pictures belong to Aldar and DCT Abu Dhabi.
Contact details live in `contact.js`, which is not committed: `const ME={name:'...',company:'...',phone:'...'};`
