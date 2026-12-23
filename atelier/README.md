# Atelier: the number is the picture

Each slide is one full-bleed composition. The subject itself forms the number (moored yachts, a wake, bronze on wet sand); a short line of type sits in its calm area. No panels.

1. `node atelier/guides.js`: places each number in the project typeface over the render or a tone (`guide/`)
2. Higgsfield turns the guide into the scene (`gen/<id>.png`)
3. `slides.js` holds every layout and all copy; `node atelier/render.js` writes 1080x1350 PNG and 2160x2700 JPG
4. `node atelier/boards.js`: concept board and before/after sheet

Type: Marsa in Antic Didone and Jost, Fahid in Viaoda Libre and Hanken Grotesk (all SIL Open Font License). 
Colour (Marsa): Sand #E6D5B8 lettering, Slate #4B5563 pulled through every picture, Dark #1F2937 text and night backgrounds.
Real renders: Marsa 1, 3, 4, 5, 6, 7, 9 (sky extended and lettering added on 1, 3, 4, 5, 6; buildings and people compared with the originals). Marsa 2 and 8 are symbolic scenes and show no project design.
Fahid is about the island, not one project. Pictures: Aldar island renders (1, 2, 4, 5, 6, 8, 9) and the kayak photo from the Aldar brochure (3; everything below the lettering is the original photo). 7 is symbolic. Lettering added to 1 to 6 and 8, skies extended in 1, 2 and 9.
Fahid facts: aldar.com/properties/en/Fahid-Island (read 23 December 2026), the masterplan page of the Fahid Beach Terraces brochure (12 places), Aldar 2 June 2025 (4.6 km of beach), Visit Abu Dhabi (kayaking and water sports open now). Left out: Aldar health claims without a named study.
Marsa facts: Aldar, 22 July and 17 September 2026. The AED 100 billion value is dated on the slide because Aldar's results release of 27 October 2026 gives AED 60 billion.
Renders, generated scenes and finished slides are not committed: the repo is public and the pictures belong to Aldar and DCT Abu Dhabi.
Contact details live in `contact.js`, which is not committed: `const ME={name:'...',company:'...',phone:'...'};`
